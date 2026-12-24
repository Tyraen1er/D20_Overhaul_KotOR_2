"""Opérations structurées sur les listes et valeurs propres à KotOR II."""

from __future__ import annotations

from copy import deepcopy

from pykotor.resource.formats.gff import GFFFieldType as Field, GFFList, GFFStruct

from .save import list_field, set_value


def known_ids(root: GFFStruct, label: str, field: str) -> list[int]:
    return [entry.get_uint16(field) for entry in list_field(root, label)]


def change_known(root: GFFStruct, label: str, field: str, id_value: int, add: bool) -> None:
    entries = list_field(root, label)
    ids = known_ids(root, label, field)
    if add and id_value not in ids:
        entry = entries.add(entries[0].struct_id if len(entries) else (1 if field == "Feat" else 3))
        entry.set_uint16(field, id_value)
        if field == "Spell":
            entry.set_uint8("SpellFlags", 1)
            entry.set_uint8("SpellMetaMagic", 0)
    elif not add:
        for index in reversed(range(len(ids))):
            if ids[index] == id_value:
                entries.remove(index)
    root.set_list(label, entries)


def change_feat(root: GFFStruct, feat: int, add: bool) -> None:
    change_known(root, "FeatList", "Feat", feat, add)
    history = list_field(root, "LvlStatList")
    if len(history):
        for entry in ([history[len(history) - 1]] if add else history):
            if add or entry.exists("FeatList"):
                change_known(entry, "FeatList", "Feat", feat, add)
        root.set_list("LvlStatList", history)


def change_power(root: GFFStruct, class_index: int, power: int, add: bool) -> None:
    classes = list_field(root, "ClassList")
    klass = classes[class_index]
    change_known(klass, "KnownList0", "Spell", power, add)
    root.set_list("ClassList", classes)
    history = list_field(root, "LvlStatList")
    matching = [entry for entry in history if entry.acquire("LvlStatClass", -1) == klass.get_int32("Class")]
    for entry in (matching[-1:] if add else matching):
        if add or entry.exists("KnownList0"):
            change_known(entry, "KnownList0", "Spell", power, add)
    if len(history):
        root.set_list("LvlStatList", history)


def change_class(root: GFFStruct, index: int | None, class_id: int, level: int, *, hit_die=0, force_die=0) -> None:
    classes = list_field(root, "ClassList")
    others = [entry for i, entry in enumerate(classes) if i != index]
    if not 0 <= class_id <= 255 or not 1 <= level <= 50 or sum(entry.get_int16("ClassLevel") for entry in others) + level > 50:
        raise ValueError("Class level / Niveau de classe · 1–50")
    if any(entry.get_int32("Class") == class_id for entry in others):
        raise ValueError("Class already present / Classe déjà présente")
    if index is None and len(classes) >= 2:
        raise ValueError("Two classes maximum / Deux classes au maximum")
    entry = classes[index] if index is not None else classes.add(2)
    old_id = entry.acquire("Class", -1)
    entry.set_int32("Class", class_id)
    entry.set_int16("ClassLevel", level)
    root.set_list("ClassList", classes)
    history = list_field(root, "LvlStatList")
    if not len(history):
        return
    found = []
    for i, step in enumerate(history):
        if step.acquire("LvlStatClass", -1) == old_id:
            found.append(i)
            set_value(step, "LvlStatClass", class_id, Field.UInt8)
    for i in reversed(found[level:]):
        history.remove(i)
    for _ in range(max(0, level - len(found))):
        step = history.add(0)
        step.set_uint8("LvlStatClass", class_id)
        step.set_uint8("LvlStatHitDie", hit_die)
        step.set_uint8("LvlStatForce", force_die)
        step.set_uint16("SkillPoints", 0)
    root.set_list("LvlStatList", history)


def globals_values(root: GFFStruct, boolean: bool) -> list[tuple[str, int]]:
    suffix = "Boolean" if boolean else "Number"
    raw = root.get_binary(f"Val{suffix}")
    names = list_field(root, f"Cat{suffix}")
    if len(names) > len(raw) * (8 if boolean else 1):
        raise ValueError(f"GLOBALVARS · Val{suffix}")
    return [(entry.get_string("Name"), (raw[i // 8] >> (7 - i % 8)) & 1 if boolean else raw[i])
            for i, entry in enumerate(names)]


def set_global(root: GFFStruct, boolean: bool, index: int, value: int) -> None:
    suffix = "Boolean" if boolean else "Number"
    if not 0 <= index < len(list_field(root, f"Cat{suffix}")) or not 0 <= value <= (1 if boolean else 255):
        raise ValueError(f"GLOBALVARS · Val{suffix}")
    raw = bytearray(root.get_binary(f"Val{suffix}"))
    if boolean:
        byte, bit = divmod(index, 8)
        mask = 1 << (7 - bit)
        raw[byte] = (raw[byte] & ~mask) | (value * mask)
    else:
        raw[index] = value
    root.set_binary(f"Val{suffix}", bytes(raw))


def set_party_member(root: GFFStruct, slot: int, enabled: bool) -> None:
    members = list_field(root, "PT_MEMBERS")
    ids = [member.get_int32("PT_MEMBER_ID") for member in members]
    if enabled and slot not in ids:
        if len(members) >= 2:
            raise ValueError("Party is full / Groupe complet")
        entry = members.add(members[0].struct_id if len(members) else 0)
        entry.set_int32("PT_MEMBER_ID", slot)
        entry.set_uint8("PT_IS_LEADER", 0)
    elif not enabled and slot in ids:
        if root.acquire("PT_CONTROLLED_NP", -1) == slot:
            set_value(root, "PT_CONTROLLED_NP", -1)
        members.remove(ids.index(slot))
    root.set_list("PT_MEMBERS", members)
    set_value(root, "PT_NUM_MEMBERS", len(members), Field.UInt8)
    flags = list_field(root, "PT_AVAIL_NPCS")
    if enabled and 0 <= slot < len(flags):
        set_value(flags[slot], "PT_NPC_AVAIL", 1)
        set_value(flags[slot], "PT_NPC_SELECT", 1)
        root.set_list("PT_AVAIL_NPCS", flags)


def unequip(creature: GFFStruct, inventory: GFFList, slot: int) -> None:
    equipment = list_field(creature, "Equip_ItemList")
    for index, item in enumerate(equipment):
        if item.struct_id == slot:
            carried = deepcopy(item)
            carried.struct_id = 0
            if carried.exists("ObjectId"):
                carried.remove("ObjectId")
            inventory.append(carried)
            equipment.remove(index)
            creature.set_list("Equip_ItemList", equipment)
            return


def equip(creature: GFFStruct, inventory: GFFList, index: int, slot: int, mask: int) -> None:
    allowed = 16 if slot == 262144 else 32 if slot == 524288 else slot
    if mask & allowed == 0:
        raise ValueError("Incompatible slot / Emplacement incompatible")
    item = deepcopy(inventory[index])
    if item.acquire("NonEquippable", 0):
        raise ValueError("Item cannot be equipped / Objet non équipable")
    if item.acquire("StackSize", 1) > 1:
        inventory[index].set_uint16("StackSize", item.get_uint16("StackSize") - 1)
    else:
        inventory.remove(index)
    previous = next((entry for entry in list_field(creature, "Equip_ItemList") if entry.struct_id == slot), None)
    if previous is not None and previous.exists("ObjectId"):
        item.set_uint32("ObjectId", previous.get_uint32("ObjectId"))
    unequip(creature, inventory, slot)
    item.struct_id = slot
    item.set_uint16("StackSize", 1)
    equipment = list_field(creature, "Equip_ItemList")
    equipment.append(item)
    creature.set_list("Equip_ItemList", equipment)
