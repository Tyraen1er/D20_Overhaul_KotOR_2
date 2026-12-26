"""Essais de migration sur des sauvegardes synthétiques isolées."""

from pathlib import Path
from struct import pack_into
from tempfile import TemporaryDirectory
from unittest import TestCase

from bioware_kaitai_formats.erf import Erf
from bioware_kaitai_formats.gff import Gff
from pykotor.common.misc import ResRef
from pykotor.resource.formats.erf import ERF, ERFType, bytes_erf, read_erf
from pykotor.resource.formats.gff import GFF, GFFContent, GFFList, GFFStruct, bytes_gff, read_gff
from pykotor.resource.type import ResourceType

from kotor2_utilitaire.saves.massive_criticals import CriticalPropertyEdit, migrate_massive_criticals
from kotor2_utilitaire.saves.portable_criticals import PortableCriticals
from kotor2_utilitaire.saves.writer import BACKUP_ROOT_NAME


def _items(*items: tuple[str, str, tuple[int, ...]]) -> GFFList:
    result = GFFList()
    for template, tag, property_ids in items:
        item = result.add(0)
        item.set_int32("BaseItem", 64)
        item.set_resref("TemplateResRef", ResRef(template))
        item.set_string("Tag", tag)
        item.set_uint16("StackSize", 2)
        item.set_int32("UpgradeSlot0", 8)
        props = GFFList()
        for property_id in property_ids:
            prop = props.add(0)
            prop.set_uint16("PropertyName", property_id)
            prop.set_uint16("CostValue", 6)
            prop.set_uint8("UpgradeType", 255)
        item.set_list("PropertiesList", props)
    return result


def _properties(item: GFFStruct) -> list[tuple[int, int]]:
    return [(prop.get_uint16("PropertyName"), prop.get_uint16("CostValue")) for prop in item.get_list("PropertiesList")]


class MassiveCriticalMigrationTest(TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="d20-critical-tests-")))
        self.save = self.root / "test-save"
        self.save.mkdir()
        self.path = self.save / "SAVEGAME.sav"
        (self.save / "PARTYTABLE.res").write_bytes(b"Save metadata\x00\xff")

    def _fixture(self, *, shared_property_list: bool = False) -> bytes:
        inventory = GFF(GFFContent.INV)
        inventory.root.set_list("ItemList", _items(
            ("", "U_Test", (49, 56, 49)),
            ("u_keep", "U_Test", (49, 56, 49)),
            ("", "u_other", (56,)),
        ))
        inventory_data = bytes_gff(inventory)
        if shared_property_list:
            inventory_data = bytearray(inventory_data)
            layout = Gff.from_bytes(bytes(inventory_data))
            physical_items = layout.root_struct_resolved.single_field.list_structs
            first, second = [
                next(field for field in item.fields if field.label.name == "PropertiesList")
                for item in physical_items[:2]
            ]
            pack_into("<I", inventory_data, second.field_entry_pos + 8, first.entry.data_or_offset)

        pc = GFF(GFFContent.UTC)
        pc.root.set_list("Equip_ItemList", _items(("w_pc", "", (49,))))
        companion = GFF(GFFContent.UTC)
        companion.root.set_list("Equip_ItemList", _items(("w_companion", "", (49,))))

        module = ERF(ERFType.MOD)
        ifo = GFF(GFFContent.IFO)
        players = GFFList()
        players.add(0).set_list("Equip_ItemList", _items(("w_live", "", (49,))))
        ifo.root.set_list("Mod_PlayerList", players)
        ifo.root.set_list("OtherItemList", _items(("w_module", "", (49,))))
        module.set_data("module", ResourceType.IFO, bytes_gff(ifo))
        area = GFF(GFFContent.GIT)
        area.root.set_list("ItemList", _items(("w_area", "", (49,))))
        module.set_data("test_module", ResourceType.GIT, bytes_gff(area))

        archive = ERF(ERFType.MOD)
        archive.set_data("inventory", ResourceType.RES, bytes(inventory_data))
        archive.set_data("pc", ResourceType.UTC, bytes_gff(pc))
        archive.set_data("availnpc0", ResourceType.UTC, bytes_gff(companion))
        archive.set_data("test_module", ResourceType.SAV, bytes_erf(module))
        archive.set_data("opaque", ResourceType.RES, b"Untouched ERF resource\0\xff")
        data = bytes_erf(archive)
        self.path.write_bytes(data)
        return data

    def test_diagnostic_covers_inventory_companion_and_player_copies(self) -> None:
        original = self._fixture()
        report = migrate_massive_criticals(self.save)
        self.assertEqual({item.resref for item in report.items}, {"u_test", "u_keep", "w_pc", "w_companion", "w_live"})
        upgrade = next(item for item in report.items if item.resref == "u_test")
        self.assertEqual(upgrade.template_resref, "")
        self.assertEqual(upgrade.tag, "u_test")
        self.assertEqual(upgrade.stack_size, 2)
        self.assertEqual(upgrade.upgrade_slots, (8, -1, -1, -1, -1, -1))
        self.assertEqual([prop.index for prop in upgrade.properties], [0, 2])
        self.assertEqual(upgrade.properties[0].get("CostValue"), 6)
        self.assertFalse(report.changes)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse((self.root / BACKUP_ROOT_NAME).exists())
        with self.assertRaisesRegex(ValueError, "règle de migration"):
            migrate_massive_criticals(self.save, apply=True)

    def test_preview_removal_backup_atomic_replacement_and_repeat(self) -> None:
        original = self._fixture()

        def remove_test_upgrade(item, prop):
            return CriticalPropertyEdit(remove=True) if item.resref == "u_test" else None

        preview = migrate_massive_criticals(self.save, rule=remove_test_upgrade)
        self.assertEqual(len(preview.changes), 2)
        self.assertIsNone(preview.backup)
        self.assertEqual(self.path.read_bytes(), original)
        result = migrate_massive_criticals(self.save, rule=remove_test_upgrade, apply=True)
        self.assertEqual(result.changes, preview.changes)
        self.assertEqual(result.backup.parent.name, BACKUP_ROOT_NAME)
        self.assertRegex(result.backup.name, r"test-save_\d{8}_\d{6}")
        self.assertEqual((result.backup / self.path.name).read_bytes(), original)
        metadata = self.save / "PARTYTABLE.res"
        self.assertEqual((result.backup / metadata.name).read_bytes(), metadata.read_bytes())

        after = self.path.read_bytes()
        inventory = read_erf(after).get("inventory", ResourceType.RES)
        items = read_gff(inventory).root.get_list("ItemList")
        self.assertEqual(_properties(items[0]), [(56, 6)])
        self.assertEqual(_properties(items[1]), [(49, 6), (56, 6), (49, 6)])
        self.assertEqual(items[0].get_uint16("StackSize"), 2)
        self.assertEqual(items[0].get_int32("UpgradeSlot0"), 8)
        layout = Gff.from_bytes(inventory)
        first = layout.root_struct_resolved.single_field.list_structs[0]
        props = next(field for field in first.fields if field.label.name == "PropertiesList")
        entry = Erf.from_bytes(after).resource_list.entries[0]
        start = entry.offset_to_data + layout.header.list_indices_offset + props.entry.data_or_offset
        end = start + 8
        self.assertEqual(after[:start] + original[start:end] + after[end:], original)

        timestamp = self.path.stat().st_mtime_ns
        repeat = migrate_massive_criticals(self.save, rule=remove_test_upgrade, apply=True)
        self.assertFalse(repeat.changes)
        self.assertIsNone(repeat.backup)
        self.assertEqual(self.path.read_bytes(), after)
        self.assertEqual(self.path.stat().st_mtime_ns, timestamp)

    def test_field_update_in_nested_player_resource(self) -> None:
        original = self._fixture()

        def update_test_weapon(item, prop):
            return CriticalPropertyEdit(values=(("CostValue", 321),)) if item.resref == "w_live" else None

        result = migrate_massive_criticals(self.save, rule=update_test_weapon, apply=True)
        self.assertEqual(len(result.changes), 1)
        self.assertIn("test_module.sav/module.ifo/Mod_PlayerList[0]", result.changes[0].location)
        after = self.path.read_bytes()
        module = read_erf(read_erf(after).get("test_module", ResourceType.SAV))
        ifo = read_gff(module.get("module", ResourceType.IFO)).root
        self.assertEqual(_properties(ifo.get_list("Mod_PlayerList")[0].get_list("Equip_ItemList")[0]), [(49, 321)])
        self.assertEqual(_properties(ifo.get_list("OtherItemList")[0]), [(49, 6)])
        self.assertEqual(sum(old != new for old, new in zip(original, after, strict=True)), 2)
        self.assertFalse(migrate_massive_criticals(self.save, rule=update_test_weapon, apply=True).changes)

    def test_shared_property_list_is_rejected_before_backup(self) -> None:
        original = self._fixture(shared_property_list=True)

        def remove_test_upgrade(item, prop):
            return CriticalPropertyEdit(remove=True) if item.resref == "u_test" else None

        with self.assertRaisesRegex(ValueError, "Effets inattendus"):
            migrate_massive_criticals(self.save, rule=remove_test_upgrade, apply=True)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse((self.root / BACKUP_ROOT_NAME).exists())

    def test_out_of_range_field_update_is_rejected_before_backup(self) -> None:
        original = self._fixture()

        def invalid_edit(item, prop):
            return CriticalPropertyEdit(values=(("CostValue", 65536),))

        with self.assertRaisesRegex(ValueError, "hors limites"):
            migrate_massive_criticals(self.save, rule=invalid_edit, apply=True)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse((self.root / BACKUP_ROOT_NAME).exists())

    def _inventory_archive(self, items: GFFList) -> bytes:
        inventory = GFF(GFFContent.INV)
        inventory.root.set_list("ItemList", items)
        archive = ERF(ERFType.MOD)
        archive.set_data("inventory", ResourceType.RES, bytes_gff(inventory))
        data = bytes_erf(archive)
        self.path.write_bytes(data)
        return data

    def test_portable_rule_every_group_preserves_all_other_bytes_and_is_idempotent(self) -> None:
        upgrades = {f"upg_{number}": number for number in range(12)}
        rule = PortableCriticals(upgrades, frozenset({21, 114}))
        items = _items(("ov1m_002", "", (49, 56, 49)), *(("", ref, (49,)) for ref in upgrades))
        weapon = items[0]
        weapon.set_int32("BaseItem", 114)
        props = weapon.get_list("PropertiesList")
        props[0].remove("UpgradeType")
        for slot in range(6):
            prop = props[2] if slot == 0 else props.add(0)
            prop.set_uint16("PropertyName", 49)
            prop.set_uint16("CostValue", slot)
            prop.set_uint8("UpgradeType", slot)
            prop.set_uint16("PropUpgrade", 255)
        weapon.set_list("PropertiesList", props)
        items[len(items) - 1].get_list("PropertiesList")[0].set_uint16("CostValue", 14)
        original = self._inventory_archive(items)

        preview = migrate_massive_criticals(self.save, rule=rule)
        self.assertEqual(len(preview.changes), 19)
        self.assertFalse(preview.issues)
        self.assertEqual(self.path.read_bytes(), original)
        result = migrate_massive_criticals(self.save, rule=rule, apply=True)
        self.assertEqual(result.changes, preview.changes)
        self.assertEqual((result.backup / self.path.name).read_bytes(), original)
        after = self.path.read_bytes()
        inventory = read_erf(after).get("inventory", ResourceType.RES)
        migrated = read_gff(inventory).root.get_list("ItemList")
        self.assertEqual(_properties(migrated[0]), [(76, 6), (56, 6), (85, 0), (101, 1), (117, 2),
                                                    (133, 3), (149, 4), (165, 5)])
        self.assertEqual([_properties(item)[0][0] for item in list(migrated)[1:]],
                         [181, 196, 211, 226, 241, 256, 271, 286, 301, 316, 331, 354])
        layout = Gff.from_bytes(inventory)
        start = Erf.from_bytes(after).resource_list.entries[0].offset_to_data
        restored = bytearray(after)
        for item, physical in zip(migrated, layout.root_struct_resolved.single_field.list_structs, strict=True):
            prop_list = next(field for field in physical.fields if field.label.name == "PropertiesList")
            for property_id, row in zip((p[0] for p in _properties(item)), prop_list.list_structs, strict=True):
                if property_id != 56:
                    name = next(field for field in row.fields if field.label.name == "PropertyName")
                    pack_into("<H", restored, start + name.field_entry_pos + 8, 49)
        self.assertEqual(restored, original)
        timestamp = self.path.stat().st_mtime_ns
        repeat = migrate_massive_criticals(self.save, rule=rule, apply=True)
        self.assertFalse(repeat.changes or repeat.issues)
        self.assertIsNone(repeat.backup)
        self.assertEqual(self.path.stat().st_mtime_ns, timestamp)

    def test_portable_rule_blocks_write_on_ambiguities_and_bad_fields(self) -> None:
        rule = PortableCriticals({}, frozenset({21}))
        items = _items(("w_valid", "", (49,)), ("w_cost", "", (49,)), ("w_slot", "", (49,)),
                       ("u_unknown", "", (49,)), ("w_duplicate", "", (49, 49)),
                       ("w_already", "", (49, 76)), ("w_byte", "", (49,)))
        for index, item in enumerate(items):
            if index != 3:
                item.set_int32("BaseItem", 21)
        items[1].get_list("PropertiesList")[0].set_uint16("CostValue", 15)
        items[2].get_list("PropertiesList")[0].set_uint8("UpgradeType", 6)
        items[6].get_list("PropertiesList")[0].set_uint8("PropertyName", 49)
        original = self._inventory_archive(items)
        result = migrate_massive_criticals(self.save, rule=rule, apply=True)
        self.assertEqual(len(result.issues), 6)
        for message, issue in zip(("CostValue hors plage", "Emplacement physique", "Ni arme ni amélioration",
                                   "même marqueur", "déjà présent", "WORD GFF"), result.issues, strict=True):
            self.assertIn(message, issue.reason)
        self.assertIsNone(result.backup)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse((self.root / BACKUP_ROOT_NAME).exists())
