"""Réparation ciblée des descriptions identifiées d'objets sérialisés."""

from __future__ import annotations

import re
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from struct import pack, unpack_from
from typing import Iterator

from bioware_kaitai_formats.erf import Erf
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFFBinaryReader, GFFFieldType, GFFStruct

from .writer import _replace_savegame


_MARKER_TEXT = re.compile(r"\[(?:Mod )?D20-Overhaul(?: — Cat[ée]gories)?\]")
_MARKER = re.compile(_MARKER_TEXT.pattern.encode("cp1252"))
_HEADER = re.compile(rb"(?m)^[ \t]*" + _MARKER.pattern + rb"[ \t]*(?:\r?\n(?:[ \t]*\r?\n)*|$)")
_UPGRADE_BASE_ITEMS = {11, 64, 101}  # Cristaux, améliorations d'armes et d'armures.
_DESCRIPTION = "DescIdentified"
_FIELD_DATA_TYPES = {
    GFFFieldType.UInt64, GFFFieldType.Int64, GFFFieldType.Double, GFFFieldType.String,
    GFFFieldType.ResRef, GFFFieldType.LocalizedString, GFFFieldType.Binary,
    GFFFieldType.Vector3, GFFFieldType.Vector4,
}


@dataclass(frozen=True)
class UpgradeDescriptionChange:
    location: str
    resref: str
    locales: int
    reason: str = ""


@dataclass(frozen=True)
class UpgradeDescriptionRepair:
    changes: tuple[UpgradeDescriptionChange, ...]
    skipped: tuple[UpgradeDescriptionChange, ...]
    backup: Path | None


class _DescriptionReader(GFFBinaryReader):
    """Retient les positions physiques que le lecteur GFF résout déjà."""

    def __init__(self, data: bytes):
        super().__init__(data)
        self.descriptions: dict[int, int] = {}
        self.references: Counter[int] = Counter()

    def _load_field_value_by_id(
        self, gff_struct: GFFStruct, field_type_id: int, label: str, data_or_offset: int,
    ) -> None:
        if field_type_id in _FIELD_DATA_TYPES:
            start = self._field_data_offset + data_or_offset
            self.references[start] += 1
            if field_type_id == GFFFieldType.LocalizedString and label == _DESCRIPTION:
                self.descriptions[id(gff_struct)] = start
        super()._load_field_value_by_id(gff_struct, field_type_id, label, data_or_offset)


def _item_structs(root: GFFStruct, location: str) -> Iterator[tuple[GFFStruct, str]]:
    if (
        root.exists("BaseItem") and root.what_type("BaseItem") == GFFFieldType.Int32
        and root.get_int32("BaseItem") >= 0
        and root.exists("PropertiesList") and root.what_type("PropertiesList") == GFFFieldType.List
    ):
        yield root, location
    for label, kind, value in root:
        if kind == GFFFieldType.Struct:
            yield from _item_structs(value, f"{location}/{label}")
        elif kind == GFFFieldType.List and label != "PropertiesList":
            for index, child in enumerate(value):
                yield from _item_structs(child, f"{location}/{label}[{index}]")


def _clean_substring(text: bytes, *, keep_prefix: bool) -> bytes:
    if not _MARKER.search(text):
        return text

    prefix, *blocks = _HEADER.split(text)
    if _MARKER.search(prefix) or any(_MARKER.search(block) for block in blocks):
        raise ValueError("Marqueur historique cité dans le texte ou hors du format reconnu.")
    bodies = [block for block in blocks if block.strip()]
    if not bodies:
        raise ValueError("En-tête historique sans description.")
    if any(body.rstrip() != bodies[-1].rstrip() for body in bodies[:-1]):
        raise ValueError("Plusieurs versions historiques différentes dans la même locale.")
    # Les catégories d'équipement complètent le préambule, qui peut décrire ses slots.
    return prefix + bodies[-1] if keep_prefix and prefix.strip() else bodies[-1]


def _clean_locstring(data: bytes, start: int, limit: int, *, keep_prefix: bool) -> tuple[bytes, int]:
    if start + 12 > limit:
        raise ValueError("Champ localisé tronqué.")
    size, _, count = unpack_from("<III", data, start)
    end = start + 4 + size
    offset = start + 12
    if not offset <= end <= limit or count > (end - offset) // 8:
        raise ValueError("Taille du champ localisé incohérente.")

    # Les identifiants de locale et le StrRef sont recopiés tels quels. Le texte est édité
    # en octets pour conserver aussi les caractères et les encodages des anciennes copies.
    payload = bytearray(data[start + 4:offset])
    changed = 0
    for _ in range(count):
        if offset + 8 > end:
            raise ValueError("En-tête de locale tronqué.")
        locale, length = unpack_from("<II", data, offset)
        offset += 8
        if offset + length > end:
            raise ValueError("Texte localisé tronqué.")
        original = data[offset:offset + length]
        cleaned = _clean_substring(original, keep_prefix=keep_prefix)
        changed += cleaned != original
        payload.extend(pack("<II", locale, len(cleaned)))
        payload.extend(cleaned)
        offset += length
    if offset != end:
        raise ValueError("Données supplémentaires dans le champ localisé.")

    # Les champs GFF sont adressés par offset. Garder la taille du créneau conserve tous
    # les offsets et les octets voisins. Le remplissage est hors de la nouvelle valeur.
    record = (pack("<I", len(payload)) + payload).ljust(end - start, b"\0")
    return record, changed


def _repair_gff(
    data: bytes, location: str,
    changes: list[UpgradeDescriptionChange], skipped: list[UpgradeDescriptionChange],
) -> bytes:
    reader = _DescriptionReader(data)
    root = reader.load().root
    field_data_start, field_data_size = unpack_from("<II", data, 32)
    field_data_end = field_data_start + field_data_size
    offsets = sorted(reader.references)
    updated = None
    for item, path in _item_structs(root, location):
        template = item.acquire("TemplateResRef", "")
        ref = template.strip() if isinstance(template, str) else ""
        ref = ref or item.acquire("Tag", "")
        if not isinstance(ref, str) or not ref.strip() or id(item) not in reader.descriptions:
            continue
        resref = ref.strip().lower()
        is_upgrade = resref.startswith("u_")
        if is_upgrade and item.get_int32("BaseItem") not in _UPGRADE_BASE_ITEMS:
            continue
        loc = item.get_locstring(_DESCRIPTION)
        if not any(_MARKER_TEXT.search(text) for _, _, text in loc):
            continue

        start = reader.descriptions[id(item)]
        following = bisect_right(offsets, start)
        limit = offsets[following] if following < len(offsets) else field_data_end
        try:
            if reader.references[start] != 1 or not field_data_start <= start < limit <= field_data_end <= len(data):
                raise ValueError("Champ localisé partagé ou hors de la zone de données GFF.")
            record, count = _clean_locstring(data, start, limit, keep_prefix=not is_upgrade)
        except ValueError as exc:
            skipped.append(UpgradeDescriptionChange(path, resref, 0, str(exc)))
            continue
        if count:
            if updated is None:
                updated = bytearray(data)
            updated[start:start + len(record)] = record
            changes.append(UpgradeDescriptionChange(path, resref, count))
    return data if updated is None else bytes(updated)


def _repair_archive(
    data: bytes, prefix: str,
    changes: list[UpgradeDescriptionChange], skipped: list[UpgradeDescriptionChange],
) -> bytes:
    if not _MARKER.search(data):
        return data
    archive = read_erf(data)
    # read_erf charge les ressources, mais ne conserve pas leurs positions physiques.
    layout = Erf.from_bytes(data)
    if layout.header.entry_count == 0:
        return data
    entries = layout.resource_list.entries
    ranges = sorted((entry.offset_to_data, entry.resource_size) for entry in entries if entry.resource_size)
    header = layout.header
    end = max(
        160,
        header.offset_to_key_list + header.entry_count * 24,
        header.offset_to_resource_list + header.entry_count * 8,
        header.offset_to_localized_string_list + header.localized_string_size,
    )
    for start, size in ranges:
        if start < end or start + size > len(data):
            raise ValueError(f"Ressources ERF hors limites ou superposées dans {prefix or 'SAVEGAME.sav'}.")
        end = start + size

    updated = None
    for resource, entry in zip(archive, entries, strict=True):
        extension = resource.restype.extension
        resref = str(resource.resref).lower()
        path = f"{prefix}{resref}.{extension}"
        if not _MARKER.search(resource.data):
            continue
        if extension == "sav":
            repaired = _repair_archive(resource.data, path + "/", changes, skipped)
        elif (
            (prefix and extension in {"git", "ifo"})
            or (not prefix and (resref, extension) == ("inventory", "res"))
            or (not prefix and extension == "utc" and (resref == "pc" or resref.startswith("availnpc")))
        ):
            repaired = _repair_gff(resource.data, path, changes, skipped)
        else:
            continue

        if repaired == resource.data:
            continue
        start = entry.offset_to_data
        end = start + entry.resource_size
        if len(repaired) != entry.resource_size or data[start:end] != resource.data:
            raise ValueError(f"Position de la ressource ERF incohérente pour {path}.")
        if updated is None:
            updated = bytearray(data)
        updated[start:end] = repaired
    return data if updated is None else bytes(updated)


def repair_upgrade_descriptions(save_dir: Path, *, apply: bool = False) -> UpgradeDescriptionRepair:
    """Inspecte une sauvegarde et, sur demande, applique la correction avec copie de sécurité."""
    save_dir = save_dir.resolve()
    path = save_dir / "SAVEGAME.sav"
    original = path.read_bytes()
    changes: list[UpgradeDescriptionChange] = []
    skipped: list[UpgradeDescriptionChange] = []
    updated = _repair_archive(original, "", changes, skipped)
    backup = _replace_savegame(save_dir, original, updated) if apply and changes else None
    return UpgradeDescriptionRepair(tuple(changes), tuple(skipped), backup)
