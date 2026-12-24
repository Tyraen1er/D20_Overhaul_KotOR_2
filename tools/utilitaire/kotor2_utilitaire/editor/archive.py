"""Remplacement ciblé de ressources ERF, avec recalage de la table des offsets."""

from __future__ import annotations

from struct import pack_into

from bioware_kaitai_formats.erf import Erf
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.type import ResourceType


ResourceKey = tuple[str, ResourceType]


def replace_resources(data: bytes, replacements: dict[ResourceKey, bytes]) -> bytes:
    if not replacements:
        return data
    archive = read_erf(data)
    layout = Erf.from_bytes(data)
    header = layout.header
    table = header.offset_to_resource_list
    first_data = max(
        160, header.offset_to_key_list + header.entry_count * 24,
        table + header.entry_count * 8,
        header.offset_to_localized_string_list + header.localized_string_size,
    )
    records = []
    found = set()
    for index, (resource, entry) in enumerate(zip(archive, layout.resource_list.entries, strict=True)):
        key = (str(resource.resref).lower(), resource.restype)
        value = replacements.get(key)
        start = entry.offset_to_data
        end = start + entry.resource_size
        if value is not None:
            found.add(key)
        if not entry.resource_size and value is None:
            continue
        if data[start:end] != resource.data:
            raise ValueError(f"ERF · {key[0]}")
        records.append((start, end, index, value))
    if found != replacements.keys():
        raise ValueError("ERF · resource missing")

    output = bytearray(data[:first_data])
    position = first_data
    for start, end, index, value in sorted(records):
        if not position <= start <= end <= len(data):
            raise ValueError("ERF · overlapping resource")
        output.extend(data[position:start])
        payload = data[start:end] if value is None else value
        pack_into("<II", output, table + index * 8, len(output), len(payload))
        output.extend(payload)
        position = end
    output.extend(data[position:])
    return bytes(output)
