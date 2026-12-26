"""Diagnostic et préparation de la migration des critiques massifs sérialisés."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from struct import pack_into

from bioware_kaitai_formats.gff import Gff
from pykotor.resource.formats.gff import GFFBinaryReader, GFFFieldType, GFFStruct, bytes_gff, read_gff

from .item_resources import item_structs, map_item_resources
from .writer import _replace_savegame


_PROPERTY_ID = 49
_REWRITABLE_TYPES = {
    GFFFieldType.UInt8: ("<B", 0xFF, GFFStruct.set_uint8),
    GFFFieldType.UInt16: ("<H", 0xFFFF, GFFStruct.set_uint16),
}


@dataclass(frozen=True)
class CriticalProperty:
    index: int
    fields: tuple[tuple[str, int], ...]
    name_type: GFFFieldType

    def get(self, label: str) -> int | None:
        return dict(self.fields).get(label)


@dataclass(frozen=True)
class CriticalItem:
    location: str
    template_resref: str
    tag: str
    base_item: int
    stack_size: int
    upgrade_slots: tuple[int, ...]
    properties: tuple[CriticalProperty, ...]
    property_ids: tuple[int, ...]

    @property
    def resref(self) -> str:
        return self.template_resref or self.tag


@dataclass(frozen=True)
class CriticalPropertyEdit:
    values: tuple[tuple[str, int], ...] = ()
    remove: bool = False

    def __post_init__(self) -> None:
        if self.remove and self.values:
            raise ValueError("La suppression et le remplacement d'une propriété sont incompatibles.")
        if len(dict(self.values)) != len(self.values):
            raise ValueError("Un champ de propriété figure plusieurs fois dans le remplacement.")


CriticalRule = Callable[[CriticalItem, CriticalProperty], CriticalPropertyEdit | None]


class CriticalRuleError(ValueError):
    """Une propriété sérialisée ne peut pas être migrée sans ambiguïté."""


@dataclass(frozen=True)
class CriticalChange:
    location: str
    property_index: int
    edit: CriticalPropertyEdit


@dataclass(frozen=True)
class CriticalIssue:
    location: str
    property_index: int
    reason: str


@dataclass(frozen=True)
class CriticalMigration:
    items: tuple[CriticalItem, ...]
    changes: tuple[CriticalChange, ...]
    backup: Path | None
    issues: tuple[CriticalIssue, ...]


class _ItemReader(GFFBinaryReader):
    def __init__(self, data: bytes):
        super().__init__(data)
        self.struct_indices: dict[int, int] = {}

    def _load_struct(self, gff_struct: GFFStruct, struct_index: int) -> None:
        self.struct_indices[id(gff_struct)] = struct_index
        super()._load_struct(gff_struct, struct_index)


def _acquired_items(root: GFFStruct, location: str) -> Iterator[tuple[GFFStruct, str]]:
    if location.endswith(".ifo"):
        if root.exists("Mod_PlayerList"):
            for index, player in enumerate(root.get_list("Mod_PlayerList")):
                yield from item_structs(player, f"{location}/Mod_PlayerList[{index}]")
    else:
        yield from item_structs(root, location)


def _report_item(item: GFFStruct, location: str) -> CriticalItem | None:
    rows = item.get_list("PropertiesList")
    properties = tuple(
        CriticalProperty(index, tuple((label, value) for label, _, value in prop if isinstance(value, int)),
                         prop.what_type("PropertyName"))
        for index, prop in enumerate(rows)
        if prop.acquire("PropertyName", -1) == _PROPERTY_ID
    )
    if not properties:
        return None
    return CriticalItem(
        location=location,
        template_resref=str(item.acquire("TemplateResRef", "")).strip().lower(),
        tag=str(item.acquire("Tag", "")).strip().lower(),
        base_item=item.get_int32("BaseItem"),
        stack_size=item.acquire("StackSize", 1),
        upgrade_slots=tuple(item.acquire(f"UpgradeSlot{index}", -1) for index in range(6)),
        properties=properties,
        property_ids=tuple(prop.acquire("PropertyName", -1) for prop in rows),
    )


def _field(struct: Gff.ResolvedStruct, label: str) -> Gff.ResolvedField:
    fields = struct.fields if struct.entry.field_count > 1 else [struct.single_field]
    matches = [field for field in fields if field is not None and field.label.name == label]
    if len(matches) != 1:
        raise ValueError(f"Champ GFF introuvable ou ambigu : {label}.")
    return matches[0]


def _apply_item_edits(
    data: bytearray, layout: Gff, struct_index: int, item: GFFStruct,
    edits: list[CriticalChange],
) -> None:
    struct = Gff.ResolvedStruct(struct_index, layout._io, _root=layout)
    field = _field(struct, "PropertiesList")
    properties = item.get_list("PropertiesList")
    if len(field.list_structs) != len(properties):
        raise ValueError("Les lecteurs GFF divergent sur la liste des propriétés.")

    removed = []
    for change in edits:
        index = change.property_index
        if change.edit.remove:
            removed.append(index)
            continue
        prop = properties[index]
        physical_prop = field.list_structs[index]
        for label, value in change.edit.values:
            record = _field(physical_prop, label)
            kind = prop.what_type(label)
            if kind not in _REWRITABLE_TYPES or record.entry.field_type.value != kind.value:
                raise ValueError(f"Type GFF incompatible avec la migration : {label}.")
            encoding, max_value, setter = _REWRITABLE_TYPES[kind]
            if type(value) is not int or not 0 <= value <= max_value:
                raise ValueError(f"Valeur GFF hors limites : {label} = {value}.")
            pack_into(encoding, data, record.field_entry_pos + 8, value)
            setter(prop, label, value)

    if removed:
        indices = field.list_entry.struct_indices.copy()
        for index in sorted(removed, reverse=True):
            del indices[index]
            properties.remove(index)
        item.set_list("PropertiesList", properties)
        start = layout.header.list_indices_offset + field.entry.data_or_offset
        # Le nombre d'entrées délimite la liste. Les octets de fin restent en place.
        pack_into(f"<{len(indices) + 1}I", data, start, len(indices), *indices)


def _edit_gff(
    data: bytes, location: str, rule: CriticalRule | None,
    items: list[CriticalItem], changes: list[CriticalChange], issues: list[CriticalIssue],
) -> bytes:
    reader = _ItemReader(data)
    gff = reader.load()
    layout = None
    updated = None
    for item, path in _acquired_items(gff.root, location):
        report = _report_item(item, path)
        if report is None:
            continue
        items.append(report)
        if rule is None:
            continue
        edits = []
        for prop in report.properties:
            try:
                edit = rule(report, prop)
            except CriticalRuleError as exc:
                issues.append(CriticalIssue(path, prop.index, str(exc)))
                continue
            if edit is not None and (edit.remove or any(prop.get(key) != value for key, value in edit.values)):
                edits.append(CriticalChange(path, prop.index, edit))
        if edits:
            if layout is None:
                layout = Gff.from_bytes(data)
                updated = bytearray(data)
            _apply_item_edits(updated, layout, reader.struct_indices[id(item)], item, edits)
            changes.extend(edits)

    if updated is None:
        return data
    replacement = bytes(updated)
    # Une liste ou un champ partagé pourrait propager une édition à un autre objet.
    # Comparer la structure relue à la structure attendue avant d'accepter les octets.
    if bytes_gff(read_gff(replacement)) != bytes_gff(gff):
        raise ValueError(f"Effets inattendus de la migration dans {location}.")
    return replacement


def migrate_massive_criticals(
    save_dir: Path, *, rule: CriticalRule | None = None, apply: bool = False,
) -> CriticalMigration:
    """Inventorie la propriété 49. Une écriture exige une règle de migration explicite."""
    if apply and rule is None:
        raise ValueError("Une règle de migration est requise pour écrire la sauvegarde.")
    save_dir = save_dir.resolve()
    original = (save_dir / "SAVEGAME.sav").read_bytes()
    items: list[CriticalItem] = []
    changes: list[CriticalChange] = []
    issues: list[CriticalIssue] = []
    updated = map_item_resources(original, lambda data, path: _edit_gff(data, path, rule, items, changes, issues))
    backup = _replace_savegame(save_dir, original, updated) if apply and changes and not issues else None
    return CriticalMigration(tuple(items), tuple(changes), backup, tuple(issues))
