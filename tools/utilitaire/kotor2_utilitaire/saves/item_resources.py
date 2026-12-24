"""Parcours des objets sérialisés et remplacement ERF à taille constante."""

from __future__ import annotations

from collections.abc import Callable, Iterator

from bioware_kaitai_formats.erf import Erf
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFFFieldType, GFFStruct


def item_structs(root: GFFStruct, location: str) -> Iterator[tuple[GFFStruct, str]]:
    if (
        root.exists("BaseItem") and root.what_type("BaseItem") == GFFFieldType.Int32
        and root.get_int32("BaseItem") >= 0
        and root.exists("PropertiesList") and root.what_type("PropertiesList") == GFFFieldType.List
    ):
        yield root, location
    for label, kind, value in root:
        if kind == GFFFieldType.Struct:
            yield from item_structs(value, f"{location}/{label}")
        elif kind == GFFFieldType.List and label != "PropertiesList":
            for index, child in enumerate(value):
                yield from item_structs(child, f"{location}/{label}[{index}]")


def map_item_resources(
    data: bytes,
    edit: Callable[[bytes, str], bytes],
    *,
    include_area_items: bool = False,
    may_contain_items: Callable[[bytes], object] = bool,
    prefix: str = "",
) -> bytes:
    """Passe les ressources d'objets à edit, en conservant la disposition de l'archive."""
    if not may_contain_items(data):
        return data
    archive = read_erf(data)
    # read_erf charge les ressources, mais ne conserve pas leurs positions physiques.
    layout = Erf.from_bytes(data)
    header = layout.header
    if header.entry_count == 0:
        return data
    entries = layout.resource_list.entries
    ranges = sorted((entry.offset_to_data, entry.resource_size) for entry in entries if entry.resource_size)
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
        if not may_contain_items(resource.data):
            continue
        if extension == "sav":
            replacement = map_item_resources(
                resource.data, edit, include_area_items=include_area_items,
                may_contain_items=may_contain_items, prefix=path + "/",
            )
        elif (
            (prefix and (extension == "ifo" or (include_area_items and extension == "git")))
            or (not prefix and (resref, extension) == ("inventory", "res"))
            or (not prefix and extension == "utc" and (resref == "pc" or resref.startswith("availnpc")))
        ):
            replacement = edit(resource.data, path)
        else:
            continue

        if replacement == resource.data:
            continue
        start = entry.offset_to_data
        end = start + entry.resource_size
        if len(replacement) != entry.resource_size or data[start:end] != resource.data:
            raise ValueError(f"Position de la ressource ERF incohérente pour {path}.")
        if updated is None:
            updated = bytearray(data)
        updated[start:end] = replacement
    return data if updated is None else bytes(updated)
