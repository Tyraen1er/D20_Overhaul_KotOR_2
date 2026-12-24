"""Noms et modèles provenant de l'installation sélectionnée."""

from __future__ import annotations

from copy import deepcopy
from functools import cached_property, lru_cache
from pathlib import Path

from pykotor.common.language import LocalizedString
from pykotor.extract.installation import Installation, SearchLocation
from pykotor.resource.formats.gff import GFFFieldType, GFFStruct, read_gff
from pykotor.resource.formats.tlk import read_tlk
from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.type import ResourceType

from ..rules.loader import _read_2da_from_inst, _safe_int, _tlk_text


_TABLE_COLUMNS = {
    "appearance": ("label", "string_ref"), "portraits": ("baseresref", ""),
    "soundset": ("label", "strref"), "racialtypes": ("label", "name"),
    "classes": ("label", "name"), "skills": ("label", "name"),
    "feat": ("label", "name"), "spells": ("label", "name"),
    "baseitems": ("label", "name"),
}


class Catalog:
    def __init__(self, path: Path, mod_dir: Path | None = None):
        self.path = path
        self.mod_dir = mod_dir
        self.installation = Installation(path)
        self.order = [SearchLocation.OVERRIDE, SearchLocation.CHITIN]
        self.overrides: dict[tuple[str, str], Path] = {}
        if mod_dir is not None:
            override = mod_dir / "Override"
            root = override if override.is_dir() else mod_dir
            files = sorted(root.rglob("*"), key=lambda entry: (len(entry.parts), str(entry).casefold()))
            for file in files:
                extension = file.suffix.lower()
                if extension in {".2da", ".uti", ".jrl"} and file.is_file():
                    self.overrides.setdefault((file.stem.lower(), extension), file)
        mod_tlk = self.mod_dir / "dialog.tlk" if self.mod_dir else None
        tlk_path = mod_tlk if mod_tlk and mod_tlk.is_file() else path / "dialog.tlk"
        self.tlk = read_tlk(tlk_path) if tlk_path.is_file() else None

    @lru_cache(maxsize=32)
    def table(self, name: str):
        file = self.overrides.get((name.lower(), ".2da"))
        return read_2da(file) if file else _read_2da_from_inst(self.installation, name, self.order)

    @lru_cache(maxsize=32)
    def names(self, name: str) -> dict[int, str]:
        table = self.table(name)
        if table is None:
            return {}
        label_column, ref_column = _TABLE_COLUMNS[name]
        names = {}
        for index in range(table.get_height()):
            row = table.get_row(index)
            label = row.get_string(label_column).strip()
            label = label if label and label != "****" else str(index)
            ref = _safe_int(row.get_string(ref_column)) if ref_column else -1
            names[index] = _tlk_text(self.tlk, ref, label)
        return names

    def localized(self, value: LocalizedString | None, fallback: str) -> str:
        if value is None:
            return fallback
        for _, _, text in value:
            if text.strip():
                fallback = text.strip()
                break
        return _tlk_text(self.tlk, value.stringref, fallback)

    def item_name(self, item: GFFStruct) -> str:
        ref = str(item.acquire("TemplateResRef", "") or item.acquire("Tag", ""))
        return self.localized(item.get_locstring("LocalizedName"), ref or str(item.acquire("BaseItem", -1)))

    @cached_property
    def templates(self) -> dict[str, str]:
        # Résoudre chaque doublon selon la priorité ordinaire de l'installation.
        refs = {res.resname().lower() for resources in (
            self.installation.chitin_resources(), self.installation.override_resources(),
        ) for res in resources if res.restype() == ResourceType.UTI}
        refs.update(ref for ref, extension in self.overrides if extension == ".uti")
        names = {}
        for ref in sorted(refs):
            try:
                names[ref] = self.item_name(self.template(ref))
            except (OSError, ValueError, RuntimeError):
                names[ref] = ref
        return names

    def template(self, ref: str) -> GFFStruct:
        file = self.overrides.get((ref.lower(), ".uti"))
        if file:
            return read_gff(file).root
        resource = self.installation.resource(ref, ResourceType.UTI, self.order)
        if resource is None:
            raise ValueError(f"UTI · {ref}")
        return read_gff(resource.data).root

    def equipment_mask(self, base_item: int) -> int:
        table = self.table("baseitems")
        if table is None or not 0 <= base_item < table.get_height():
            return 0
        value = table.get_row(base_item).get_string("equipableslots")
        try:
            return int(value, 16)
        except ValueError:
            return 0

    @cached_property
    def quests(self) -> dict[str, tuple[str, dict[int, str]]]:
        file = self.overrides.get(("global", ".jrl"))
        if not file:
            resource = self.installation.resource("global", ResourceType.JRL, self.order)
            if resource is None:
                return {}
        doc = read_gff(file if file else resource.data)
        output = {}
        for entry in doc.root.get_list("Categories"):
            tag = entry.get_string("Tag")
            output[tag] = (
                self.localized(entry.get_locstring("Name"), tag),
                {stage.get_uint32("ID"): self.localized(stage.get_locstring("Text"), str(stage.get_uint32("ID")))
                 for stage in entry.get_list("EntryList")},
            )
        return output


def item_from_template(template: GFFStruct, ref: str, quantity: int) -> GFFStruct:
    """Construit une instance TSL en gardant les propriétés et textes du modèle installé."""
    from pykotor.common.misc import ResRef

    from .save import set_value

    if not 1 <= quantity <= 65535 or not template.exists("BaseItem"):
        raise ValueError(ref)
    item = deepcopy(template)
    item.struct_id = 0
    item.set_resref("TemplateResRef", ResRef(ref))
    if not item.acquire("Tag", ""):
        item.set_string("Tag", ref)
    item.set_uint16("StackSize", quantity)
    item.set_uint8("Identified", 1)
    item.set_uint32("Upgrades", 0)
    item.set_uint8("MaxCharges", item.acquire("Charges", 0))
    for label in ("Dropable", "Pickpocketable"):
        set_value(item, label, 1, GFFFieldType.UInt8)
    for slot in range(6):
        item.set_int32(f"UpgradeSlot{slot}", -1)
    return item
