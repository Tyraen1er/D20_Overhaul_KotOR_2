"""Règle et contrôle du build des Critiques massifs portables de l'Overhaul."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from pykotor.resource.formats.gff import GFFFieldType, read_gff
from pykotor.resource.formats.twoda import read_2da

from .massive_criticals import CriticalItem, CriticalProperty, CriticalPropertyEdit, CriticalRuleError


_FIRST_PROPERTY = 70
_COST_COUNT = 15
_GROUP_COUNT = 19


@dataclass(frozen=True)
class PortableCriticals:
    upgrade_types: dict[str, int]
    weapon_types: frozenset[int]
    property_count: int = 0
    model_count: int = 0

    def marker(self, ref: str, base_item: int, slot: int | None, cost: int | None) -> int:
        if type(cost) is not int or not 0 <= cost < _COST_COUNT:
            raise CriticalRuleError(f"CostValue hors plage 0–14 ({cost}).")
        if ref in self.upgrade_types:
            group = 7 + self.upgrade_types[ref]
            if not 7 <= group < _GROUP_COUNT:
                raise CriticalRuleError(f"upgradetype inconnu pour {ref} ({group - 7}).")
        elif base_item not in self.weapon_types:
            raise CriticalRuleError(f"Ni arme ni amélioration reconnue dans le build ({ref or 'sans ResRef'}, BaseItem={base_item}).")
        elif slot is None or slot == 255:
            group = 0
        elif 0 <= slot <= 5:
            group = 1 + slot
        else:
            raise CriticalRuleError(f"Emplacement physique UpgradeType inconnu ({slot}).")
        return _FIRST_PROPERTY + _COST_COUNT * group + cost

    def __call__(self, item: CriticalItem, prop: CriticalProperty) -> CriticalPropertyEdit:
        if prop.name_type != GFFFieldType.UInt16:
            raise CriticalRuleError("PropertyName doit être un WORD GFF (UInt16).")
        cost = prop.get("CostValue")
        new_id = self.marker(item.resref, item.base_item, prop.get("UpgradeType"), cost)
        if new_id in item.property_ids:
            raise CriticalRuleError(f"Marqueur {new_id} déjà présent sur cet objet avec la propriété native correspondante.")
        for other in item.properties[:item.properties.index(prop)]:
            if other.get("CostValue") == cost:
                try:
                    other_id = self.marker(item.resref, item.base_item, other.get("UpgradeType"), cost)
                except CriticalRuleError:
                    continue
                if other_id == new_id:
                    raise CriticalRuleError(f"Deux propriétés donnent le même marqueur {new_id} sur cet objet.")
        return CriticalPropertyEdit(values=(("PropertyName", new_id),))


def load_portable_criticals(overhaul_dir: Path) -> PortableCriticals:
    """Vérifie le manifeste contre les tables et les propriétés des modèles générés."""
    override = overhaul_dir / "Override"
    config = json.loads((overhaul_dir / "critical_properties.json").read_text(encoding="utf-8"))
    if (config["first_property"], config["groups"], len(config["costs"])) != (_FIRST_PROPERTY, _GROUP_COUNT, _COST_COUNT):
        raise ValueError(f"Plage des marqueurs du build incompatible avec la migration ({overhaul_dir}).")

    defs = read_2da(override / "itempropdef.2da")
    for group in range(_GROUP_COUNT):
        for cost in range(_COST_COUNT):
            index = _FIRST_PROPERTY + _COST_COUNT * group + cost
            if index >= defs.get_height() or defs.get_row(index).get_string("label") != f"OV_Massive_Criticals_{group}_{cost}":
                raise ValueError(f"itempropdef.2da : marqueur {index} absent ou incompatible.")

    upgrade = read_2da(override / "upgrade.2da")
    upgrade_types = {}
    for row_index in range(upgrade.get_height()):
        row = upgrade.get_row(row_index)
        ref = row.get_string("template").strip().lower()
        if ref in {"", "****"}:
            continue
        upgrade_type = row.get_integer("upgradetype", -1)
        if ref in upgrade_types and upgrade_types[ref] != upgrade_type:
            raise ValueError(f"upgrade.2da : upgradetype ambigu pour {ref}.")
        upgrade_types[ref] = upgrade_type

    baseitems = read_2da(override / "baseitems.2da")
    weapon_types = frozenset(index for index in range(baseitems.get_height())
                             if baseitems.get_row(index).get_integer("weapontype", 0) > 0)
    manifest = json.loads((overhaul_dir / "critical_migration.json").read_text(encoding="utf-8"))
    rule = PortableCriticals(upgrade_types, weapon_types, len(manifest), len({row["resref"] for row in manifest}))
    if not manifest:
        raise ValueError("Manifeste des critiques massifs vide.")
    by_ref: dict[str, dict[int, int]] = {}
    for row in manifest:
        ref = row["resref"]
        index = row["index"]
        if not ref.isascii() or not ref.replace("_", "").isalnum() or not 0 <= index:
            raise ValueError(f"Entrée du manifeste invalide ({ref}, {index}).")
        expected = by_ref.setdefault(ref, {})
        if index in expected or row["property_name"] in expected.values():
            raise ValueError(f"Manifeste : entrée ou marqueur en double pour {ref}.")
        expected[index] = row["property_name"]

    models = {ref: read_gff(override / f"{ref}.uti").root for ref in by_ref}
    marker_end = _FIRST_PROPERTY + _GROUP_COUNT * _COST_COUNT
    for row in manifest:
        ref = row["resref"]
        model = models[ref]
        entries = model.get_list("PropertiesList")
        index = row["index"]
        if entries is None or index >= len(entries):
            raise ValueError(f"Manifeste : ligne {index} absente de {ref}.uti.")
        prop = entries[index]
        cost = prop.acquire("CostValue", -1)
        slot = prop.acquire("UpgradeType", 255)
        name = rule.marker(ref, model.get_int32("BaseItem"), slot, cost)
        if (
            not prop.exists("PropertyName") or prop.what_type("PropertyName") != GFFFieldType.UInt16
            or (name, cost, slot) != (row["property_name"], row["cost_value"], row["upgrade_type"])
        ):
            raise ValueError(f"Manifeste : {ref}.uti/PropertiesList[{index}] diverge de la règle.")

    for ref, model in models.items():
        found = {}
        for index, prop in enumerate(model.get_list("PropertiesList")):
            name = prop.acquire("PropertyName", -1)
            if name == 49:
                raise ValueError(f"Propriété 49 subsistante dans {ref}.uti/PropertiesList[{index}].")
            if _FIRST_PROPERTY <= name < marker_end:
                found[index] = name
        if found != by_ref[ref]:
            raise ValueError(f"Manifeste : marqueurs divergents dans {ref}.uti.")
    return rule
