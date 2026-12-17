"""Contrôles de réparation sur des copies temporaires de sauvegardes synthétiques."""

from pathlib import Path
from shutil import copytree
from struct import unpack_from
from tempfile import TemporaryDirectory
from unittest import TestCase

from bioware_kaitai_formats.erf import Erf
from bioware_kaitai_formats.gff import Gff
from pykotor.common.language import Gender, Language, LocalizedString
from pykotor.resource.formats.erf import ERF, ERFType, bytes_erf, read_erf
from pykotor.resource.formats.gff import GFF, GFFContent, GFFList, bytes_gff, read_gff
from pykotor.resource.type import ResourceType

from kotor2_utilitaire.saves.upgrade_descriptions import repair_upgrade_descriptions


_MARKERS = ("[D20-Overhaul]", "[Mod D20-Overhaul]")
_MOD_FR = "Bonus d'attaque +2 contre les droïdes."
_MOD_EN = "Attack bonus +2 against droids."
_MOD_DE = "Angriffsbonus +2 gegen Droiden."


def _localized(french: str, english: str) -> LocalizedString:
    description = LocalizedString(123456)
    description.set_data(Language.FRENCH, Gender.FEMALE, french)
    description.set_data(Language.ENGLISH, Gender.MALE, english)
    description.set_data(Language.GERMAN, Gender.MALE, _MOD_DE)
    return description


def _copy_fixture(
    root: Path, name: str, *descriptions: LocalizedString,
    tag: str = "u_m_edge_02", base_item: int = 64, with_properties: bool = True,
) -> tuple[Path, Path]:
    inventory = GFF(GFFContent.INV)
    items = GFFList()
    inventory.root.set_list("ItemList", items)
    for desc in descriptions:
        item = items.add(0)
        item.set_string("Tag", tag)
        item.set_int32("BaseItem", base_item)
        item.set_uint16("StackSize", 7)
        item.set_locstring("DescIdentified", desc)
        item.set_locstring("Description", LocalizedString.from_english(f"{_MARKERS[0]}\nUntouched"))
        props = GFFList()
        prop = props.add(0)
        prop.set_uint16("PropertyName", 56)
        prop.set_uint8("CostValue", 2)
        if with_properties:
            item.set_list("PropertiesList", props)

    archive = ERF(ERFType.MOD)
    archive.set_data("inventory", ResourceType.RES, bytes_gff(inventory))
    archive.set_data("opaque", ResourceType.RES, b"Untouched resource\0\xff")
    original = root / f"{name}-source"
    original.mkdir()
    (original / "SAVEGAME.sav").write_bytes(bytes_erf(archive))
    (original / "PARTYTABLE.res").write_bytes(b"Untouched save file\0\xff")
    copy = root / name
    copytree(original, copy)
    return original, copy


class UpgradeDescriptionRepairTest(TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="d20-description-tests-")))

    def test_repairs_vanilla_prefix_for_each_marker(self) -> None:
        for index, marker in enumerate(_MARKERS):
            with self.subTest(marker=marker):
                original, copy = _copy_fixture(
                    self.root, f"prefix-{index}",
                    _localized(
                        f"Ancienne description vanilla.\r\n\r\n{marker}\r\n\r\n{_MOD_FR}",
                        f"Old vanilla description.\n\n{marker}\n\n{_MOD_EN}",
                    ),
                )
                self._check_repair(original, copy)

    def test_identical_blocks_with_both_markers_are_deduplicated(self) -> None:
        short, long = _MARKERS
        original, copy = _copy_fixture(
            self.root, "repeated",
            _localized(
                f"Description vanilla.\n\n{short}\n{_MOD_FR}\n\n{long}\n{_MOD_FR}",
                f"{long}\n{_MOD_EN}",
            ),
        )
        self._check_repair(original, copy)

    def test_repairs_accessory_with_heading_only(self) -> None:
        original, copy = _copy_fixture(
            self.root, "accessory", _localized(f"{_MARKERS[0]}\n\n{_MOD_FR}", f"{_MARKERS[1]}\n\n{_MOD_EN}"),
            tag="a_belt_13", base_item=47,
        )
        self._check_repair(original, copy)

    def test_keeps_weapon_upgrade_slots_and_category_text(self) -> None:
        prefix_fr = "Améliorable (lame, poignée)\r\n\r\nÉpée traditionnelle.\r\n\r\n"
        prefix_en = "Upgradeable (Edge, Grip)\n\nTraditional sword.\n\n"
        category_fr = "Famille : Arme Traditionnelle\r\nManiement : Une main (1M)"
        category_en = "Family: Traditional\nWielding: One-Handed (1H)"
        original, copy = _copy_fixture(
            self.root, "weapon",
            _localized(
                f"{prefix_fr}{_MARKERS[1]}\r\n{category_fr}",
                f"{prefix_en}{_MARKERS[0]}\n{category_en}\n\n{_MARKERS[1]}\n{category_en}",
            ),
            tag="w_melee_02", base_item=2,
        )
        self._check_repair(original, copy, _localized(prefix_fr + category_fr, prefix_en + category_en))

    def test_repairs_localized_category_headings(self) -> None:
        prefix_fr = "Pleinement améliorable\n\n"
        prefix_en = "Fully Upgradeable\n\n"
        original, copy = _copy_fixture(
            self.root, "category-heading",
            _localized(
                f"{prefix_fr}[Mod D20-Overhaul — Catégories]\n{_MOD_FR}",
                f"{prefix_en}[Mod D20-Overhaul — Categories]\n{_MOD_EN}",
            ),
            tag="w_melee_06", base_item=3,
        )
        self._check_repair(original, copy, _localized(prefix_fr + _MOD_FR, prefix_en + _MOD_EN))

    def test_keeps_structures_without_item_properties_and_inconsistent_upgrades(self) -> None:
        marked = _localized(f"{_MARKERS[0]}\n{_MOD_FR}", f"{_MARKERS[1]}\n{_MOD_EN}")
        cases = (("a_belt_13", 47, False), ("u_m_edge_02", 2, True))
        for tag, base_item, with_properties in cases:
            with self.subTest(tag=tag):
                _, copy = _copy_fixture(
                    self.root, tag, marked, tag=tag, base_item=base_item, with_properties=with_properties,
                )
                path = copy / "SAVEGAME.sav"
                initial = path.read_bytes()
                self.assertFalse(repair_upgrade_descriptions(copy, apply=True).changes)
                self.assertEqual(path.read_bytes(), initial)

    def test_quoted_marker_and_differing_blocks_are_preserved(self) -> None:
        short, long = _MARKERS
        _, copy = _copy_fixture(
            self.root, "ambiguous",
            _localized(f"Le texte cite « {short} ».", f"{long}\n{_MOD_EN}"),
            _localized(f"Le texte cite {long}.\n\n{short}\n{_MOD_FR}", f"{short}\n{_MOD_EN}"),
            _localized(f"Description vanilla.\n\n{short}\n{_MOD_FR}\n\n{long}\nBonus +4.", _MOD_EN),
            _localized(f"Description vanilla.\n\n{long}\n\n", _MOD_EN),
        )
        path = copy / "SAVEGAME.sav"
        initial = path.read_bytes()
        result = repair_upgrade_descriptions(copy, apply=True)
        self.assertEqual(len(result.skipped), 4)
        self.assertFalse(result.changes)
        self.assertIsNone(result.backup)
        self.assertEqual(path.read_bytes(), initial)

    def _check_repair(self, original: Path, copy: Path, expected: LocalizedString | None = None) -> None:
        path = copy / "SAVEGAME.sav"
        initial = path.read_bytes()
        preview = repair_upgrade_descriptions(copy)
        self.assertEqual(len(preview.changes), 1)
        self.assertEqual(preview.changes[0].locales, 2)
        self.assertFalse(preview.skipped)
        self.assertIsNone(preview.backup)
        self.assertEqual(path.read_bytes(), initial)

        result = repair_upgrade_descriptions(copy, apply=True)
        self.assertEqual(result.changes, preview.changes)
        self.assertFalse(result.skipped)
        backup = result.backup
        self.assertIsNotNone(backup)
        self.assertEqual((backup / path.name).read_bytes(), initial)
        self.assertEqual((backup / "PARTYTABLE.res").read_bytes(), (original / "PARTYTABLE.res").read_bytes())
        self.assertEqual((copy / "PARTYTABLE.res").read_bytes(), (original / "PARTYTABLE.res").read_bytes())

        after = path.read_bytes()
        inventory = read_erf(after).get("inventory", ResourceType.RES)
        item = read_gff(inventory).root.get_list("ItemList")[0]
        if expected is None:
            expected = _localized(_MOD_FR, _MOD_EN)
        self.assertEqual(item.get_locstring("DescIdentified"), expected)

        inventory_entry = Erf.from_bytes(initial).resource_list.entries[0]
        inventory_before = read_erf(initial).get("inventory", ResourceType.RES)
        layout = Gff.from_bytes(inventory_before)
        item_layout = layout.root_struct_resolved.single_field.list_structs[0]
        desc = next(field for field in item_layout.fields if field.label.name == "DescIdentified")
        offset = layout.header.field_data_offset + desc.entry.data_or_offset
        size = unpack_from("<I", inventory_before, offset)[0] + 4
        start = inventory_entry.offset_to_data + offset
        end = start + size
        self.assertEqual(after[:start] + initial[start:end] + after[end:], initial)

        timestamp = path.stat().st_mtime_ns
        second_pass = repair_upgrade_descriptions(copy, apply=True)
        self.assertFalse(second_pass.changes or second_pass.skipped)
        self.assertIsNone(second_pass.backup)
        self.assertEqual(path.read_bytes(), after)
        self.assertEqual(path.stat().st_mtime_ns, timestamp)

        path.write_bytes((backup / path.name).read_bytes())
        self.assertEqual(path.read_bytes(), initial)
        self.assertEqual((original / path.name).read_bytes(), initial)
