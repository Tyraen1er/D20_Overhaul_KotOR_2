"""Édition, réouverture et récupération sur sauvegardes synthétiques."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from pykotor.resource.formats.erf import ERF, ERFType, bytes_erf, read_erf
from pykotor.resource.formats.gff import GFF, GFFContent, GFFList, bytes_gff, read_gff
from pykotor.resource.formats.twoda import TwoDA, bytes_2da
from pykotor.resource.type import ResourceType as R

from kotor2_utilitaire.editor import fields
from kotor2_utilitaire.editor.catalog import Catalog, item_from_template
from kotor2_utilitaire.editor.save import EditorSave, list_field


def _creature(root, health):
    root.set_int16("CurrentHitPoints", health)
    root.set_int16("CurrentForce", 5)
    root.set_uint32("Experience", 900)
    classes = GFFList()
    classes.add(2).set_int32("Class", 3)
    classes[0].set_int16("ClassLevel", 2)
    root.set_list("ClassList", classes)


class SaveEditorTest(TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(TemporaryDirectory(prefix="d20-save-editor-"))) / "slot"
        self.path.mkdir()
        nfo = GFF(GFFContent.NFO)
        nfo.root.set_string("SAVEGAMENAME", "Test")
        nfo.root.set_string("PCNAME", "Exile")
        nfo.root.set_string("LASTMODULE", "testmodule")
        party = GFF(GFFContent.PT)
        party.root.set_string("PT_PCNAME", "Exile")
        party.root.set_uint32("PT_GOLD", 22)
        party.root.set_uint8("PT_NUM_MEMBERS", 0)
        variables = GFF(GFFContent.GVT)
        booleans = GFFList()
        for i in range(10):
            booleans.add(0).set_string("Name", f"Boolean{i}")
        variables.root.set_list("CatBoolean", booleans)
        variables.root.set_binary("ValBoolean", bytes((0x01, 0x40)))
        numbers = GFFList()
        numbers.add(0).set_string("Name", "Number")
        variables.root.set_list("CatNumber", numbers)
        variables.root.set_binary("ValNumber", bytes((255,)))
        for name, gff in (("savenfo.res", nfo), ("PARTYTABLE.res", party), ("GLOBALVARS.res", variables)):
            (self.path / name).write_bytes(bytes_gff(gff))
        (self.path / "screen.tga").write_bytes(b"non-edited file")

        pc = GFF(GFFContent.UTC)
        _creature(pc.root, 20)
        companion = GFF(GFFContent.UTC)
        _creature(companion.root, 30)
        ifo = GFF(GFFContent.IFO)
        player = GFFList()
        _creature(player.add(0), 40)
        ifo.root.set_list("Mod_PlayerList", player)
        module = ERF(ERFType.MOD)
        module.set_data("module", R.IFO, bytes_gff(ifo))
        module.set_data("opaque", R.RES, b"Opaque module data\x00\xff")
        inventory = GFF(GFFContent.INV)
        inventory.root.set_list("ItemList", GFFList())
        archive = ERF(ERFType.MOD)
        archive.set_data("testmodule", R.SAV, bytes_erf(module))
        archive.set_data("pc", R.UTC, bytes_gff(pc))
        archive.set_data("availnpc0", R.UTC, bytes_gff(companion))
        archive.set_data("inventory", R.RES, bytes_gff(inventory))
        archive.set_data("opaque", R.RES, b"Opaque top-level data\xff")
        (self.path / "SAVEGAME.sav").write_bytes(bytes_erf(archive))

    def test_roundtrip_keeps_unedited_archive_resources_and_full_backup(self):
        editor = EditorSave(self.path)
        character = editor.characters["pc"]
        self.assertEqual(character.root.get_int16("CurrentHitPoints"), 40)
        before = (self.path / "SAVEGAME.sav").read_bytes()
        character.root.set_int16("CurrentHitPoints", 38)
        character.root.set_int16("CurrentForce", 4)
        fields.change_feat(character.root, 323, True)
        fields.change_power(character.root, 0, 282, True)
        editor.character_changed(character, "CurrentHitPoints", "CurrentForce", "FeatList", "ClassList")
        editor.rename(character, "Exilée")
        editor.update_file("PARTYTABLE.res", "PT_GOLD", 120)
        variables = editor.files["GLOBALVARS.res"].root
        fields.set_global(variables, True, 8, 1)
        fields.set_global(variables, False, 0, 17)
        editor.pending_files.add("GLOBALVARS.res")

        template = GFF(GFFContent.UTI).root
        template.set_int32("BaseItem", 123)
        template.set_string("Tag", "mod_item")
        props = GFFList()
        props.add(0).set_uint16("PropertyName", 109)
        template.set_list("PropertiesList", props)
        inventory = list_field(editor.inventory, "ItemList")
        inventory.append(item_from_template(template, "mod_item", 3))
        fields.equip(character.root, inventory, 0, 16, 16)
        editor.set_inventory(inventory)
        editor.character_changed(character, "Equip_ItemList")

        self.assertEqual((self.path / "SAVEGAME.sav").read_bytes(), before)
        backup = editor.commit()
        self.assertIsNotNone(backup)
        self.assertEqual((backup / "SAVEGAME.sav").read_bytes(), before)
        self.assertEqual((backup / "screen.tga").read_bytes(), b"non-edited file")
        self.assertEqual(read_gff(backup / "PARTYTABLE.res").root.get_uint32("PT_GOLD"), 22)

        updated = EditorSave(self.path)
        player = updated.characters["pc"].root
        self.assertEqual(updated.characters["pc"].name, "Exilée")
        self.assertEqual(player.get_uint32("Experience"), 900)
        self.assertEqual(player.get_int16("CurrentHitPoints"), 38)
        self.assertEqual(player.get_int16("CurrentForce"), 4)
        self.assertEqual(fields.known_ids(player, "FeatList", "Feat"), [323])
        self.assertEqual(fields.known_ids(list_field(player, "ClassList")[0], "KnownList0", "Spell"), [282])
        self.assertEqual(read_gff(updated.archive.get("pc", R.UTC)).root.get_int16("CurrentHitPoints"), 38)
        self.assertEqual(list_field(updated.inventory, "ItemList")[0].get_uint16("StackSize"), 2)
        weapon = list_field(player, "Equip_ItemList")[0]
        self.assertEqual(weapon.struct_id, 16)
        self.assertEqual(fields.known_ids(weapon, "PropertiesList", "PropertyName"), [109])
        self.assertEqual(updated.archive.get("opaque", R.RES), b"Opaque top-level data\xff")
        self.assertEqual(read_erf(updated.archive.get("testmodule", R.SAV)).get("opaque", R.RES), b"Opaque module data\x00\xff")
        self.assertEqual(updated.files["GLOBALVARS.res"].root.get_binary("ValBoolean"), bytes((0x01, 0xC0)))
        self.assertEqual(fields.globals_values(updated.files["GLOBALVARS.res"].root, False), [("Number", 17)])
        self.assertIsNone(editor.commit())

    def test_detects_external_edit(self):
        editor = EditorSave(self.path)
        editor.update_file("PARTYTABLE.res", "PT_GOLD", 100)
        target = self.path / "PARTYTABLE.res"
        target.write_bytes(b"external change")
        with self.assertRaisesRegex(RuntimeError, "changed on disk"):
            editor.commit()
        self.assertEqual(target.read_bytes(), b"external change")

    def test_explicit_mod_catalog_prioritizes_uti_and_2da(self):
        game = self.path.parent / "game"
        mod = self.path.parent / "workshop"
        override = mod / "Override" / "nested"
        override.mkdir(parents=True)
        template = GFF(GFFContent.UTI)
        template.root.set_int32("BaseItem", 123)
        template.root.set_string("Tag", "mod_weapon")
        (override / "MOD_WEAPON.UTI").write_bytes(bytes_gff(template))
        feats = TwoDA(["label", "name"])
        feats.add_row("0", {"label": "MOD_FEAT", "name": "****"})
        (override / "feat.2da").write_bytes(bytes_2da(feats))
        with patch("kotor2_utilitaire.editor.catalog.Installation") as installation:
            catalog = Catalog(game, mod)
            self.assertEqual(catalog.template("mod_weapon").get_int32("BaseItem"), 123)
            self.assertEqual(catalog.templates, {"mod_weapon": "mod_weapon"})
            self.assertEqual(catalog.names("feat"), {0: "MOD_FEAT"})
            installation.return_value.resource.assert_not_called()

    def test_reverts_files_already_replaced_if_later_replace_fails(self):
        editor = EditorSave(self.path)
        editor.update_file("PARTYTABLE.res", "PT_GOLD", 120)
        editor.update_file("savenfo.res", "SAVEGAMENAME", "Updated")
        actual_replace = Path.replace
        calls = []

        def fail_second(pending, target):
            calls.append(target)
            if len(calls) == 2:
                raise PermissionError("simulated lock")
            return actual_replace(pending, target)

        with patch.object(Path, "replace", fail_second), self.assertRaisesRegex(PermissionError, "simulated lock"):
            editor.commit()
        for name in ("savenfo.res", "PARTYTABLE.res"):
            self.assertEqual((self.path / name).read_bytes(), editor.originals[name])
        self.assertTrue(editor.dirty)
        self.assertEqual(list(self.path.glob("*.tmp")), [])
