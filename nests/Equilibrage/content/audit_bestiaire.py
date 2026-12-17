"""Inventorie les créatures hostiles placées et projette leurs PV à niveau égal."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

from pykotor.extract.installation import Installation, SearchLocation
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import read_gff
from pykotor.resource.formats.rim import read_rim
from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.type import ResourceType

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import k2balance as kb
import balance as lab
import dpr_review as dr


LEVELS = (6, 12, 16, 20, 24, 26, 28, 30)
ASSUMED_ATTACKS = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3}
AUDIT_BUILDS = ("exile_vibro", "exile_duel", "exile_disrupteur")


def vitality_parts(level: int, set_id: int, coefficients: kb.AutobalanceSet) -> tuple[int, int]:
    """Renvoie le multiplicateur des PV de base et le bonus de niveau au spawn."""
    if set_id == 0:
        return 1, 0
    if set_id <= 3:
        hp_scale = math.floor((level + 1) * coefficients.vpmult)
    else:
        hp_scale = math.floor(level * coefficients.vpmult + 0.5)
    return max(1, hp_scale - 1), math.floor(level * coefficients.levelmult) - 1


def creature_fields(root, toughness: dict[int, int]) -> dict:
    return {
        "tag": root.acquire("Tag", ""),
        "faction_utc": root.acquire("FactionID", -1),
        "set_id": root.acquire("MultiplierSet", 0),
        "class_level_utc": sum(c.acquire("ClassLevel", 0) for c in root.acquire("ClassList", ())),
        "hit_points_utc": root.acquire("HitPoints", 0),
        "max_hit_points_utc": root.acquire("MaxHitPoints", 0),
        "con_utc": root.acquire("Con", 10),
        "toughness_per_level": max((toughness.get(f.acquire("Feat", -1), 0)
                                   for f in root.acquire("FeatList", ())), default=0),
    }


def projected_hp(fields: dict, level: int, coefficients: dict[int, kb.AutobalanceSet]) -> int:
    set_id = fields["set_id"]
    if set_id == 0:
        return fields["max_hit_points_utc"]
    multiplier, bonus = vitality_parts(level, set_id, coefficients[set_id])
    constitution = (fields["con_utc"] - 10) // 2
    per_level = constitution + fields["toughness_per_level"]
    return max(1, fields["hit_points_utc"] * multiplier + (fields["class_level_utc"] + bonus) * per_level)


def coefficients_from_game(game: Path) -> dict[int, kb.AutobalanceSet]:
    table_path = game / "Override" / "autobalance.2da"
    return {i: kb.read_autobalance_set(table_path, f"Set_{i}") for i in range(1, 6)}


def scan_installation(game: Path) -> tuple[list[dict], Counter]:
    modules = game / "Modules"
    override = game / "Override"
    coefficients = coefficients_from_game(game)
    feat_table = read_2da(override / "feat.2da")
    toughness_ids = {"TOUGHNESS": 1, "MASTER_TOUGHNESS": 2}
    toughness = {i: toughness_ids[feat_table.get_row(i).get_string("label")] for i in range(feat_table.get_height())
                 if feat_table.get_row(i).get_string("label") in toughness_ids}
    install = Installation(game)

    @lru_cache(maxsize=None)
    def outside_module(resref: str) -> tuple[bytes | None, str]:
        resource = install.resource(resref, ResourceType.UTC, order=[SearchLocation.CHITIN])
        return (resource.data, resource.filepath.name) if resource else (None, "")

    rows = []
    stats = Counter()
    areas = {p.stem.removesuffix("_s").lower() for p in modules.iterdir() if p.suffix.lower() in (".rim", ".mod")}
    for area in sorted(areas):
        local = {}
        placement = None
        for path in (modules / f"{area}.rim", modules / f"{area}_s.rim", modules / f"{area}.mod"):
            if not path.is_file():
                continue
            archive = read_erf(path) if path.suffix == ".mod" else read_rim(path)
            for entry in archive:
                if entry.restype == ResourceType.UTC:
                    local[str(entry.resref).lower()] = (entry.data, path.name)
                elif entry.restype == ResourceType.GIT:
                    placement = read_gff(entry.data).root
        if placement is None:
            continue
        stats["areas"] += 1
        counts = Counter(str(e.acquire("TemplateResRef", "")).lower()
                         for e in placement.acquire("Creature List", ()))
        stats["placements"] += sum(counts.values())
        for resref, count in sorted(counts.items()):
            override_path = override / f"{resref}.utc"
            if resref and override_path.is_file():
                data, source = override_path.read_bytes(), "Override"
            elif resref in local:
                data, source = local[resref]
            else:
                data, source = outside_module(resref)
            if data is None:
                stats["unresolved"] += count
                continue
            fields = creature_fields(read_gff(data).root, toughness)
            if fields["faction_utc"] != 1:
                continue
            rows.append({"module": area, "resref": resref, "source_utc": source, "placements_git": count,
                         **fields, **{f"projected_hp_n{level}": projected_hp(fields, level, coefficients)
                                      for level in LEVELS}})
    return rows, stats


def simulate_archetypes(game: Path) -> list[dict]:
    coefficients = coefficients_from_game(game)
    data = dr.load_data()
    data.feats["familles"]["assassin"]["rank3"]["crit_mult"] = 0
    presets = lab.load_toml(lab.DEFAULT_PRESETS)["builds"]
    settings = {**lab.RUN_DEFAULTS, "buffs": True, "melee_fraction": 0, "sr": 0, "evasion": False}
    rows = []
    for level in LEVELS:
        for set_id, attacks in ASSUMED_ATTACKS.items():
            key = f"Set_{set_id}"
            ab = coefficients[set_id]
            stats = kb.kotor2_enemy_stats(level, key, coefficients=ab)
            base = kb.BASE_ARCHETYPES[key]
            damage_multiplier = max(1, math.ceil((level - 1) * ab.damagemult))
            hit_damage = base["dmg"] * damage_multiplier + base["str_dmg"]
            enemy = lab.dc.Enemy(key, stats.hp, stats.defense, stats.rd, stats.fort_save, stats.attack,
                                 hit_damage, attacks, will_save=stats.will_save, ref_save=stats.ref_save)
            for build in AUDIT_BUILDS:
                result = lab.run_build(data, build, presets[build], {}, level, lab.phase_at(level), enemy, settings, 0.0)
                rows.append({"level": level, "set": key, "build": build, "hp": enemy.hp, "ca": enemy.defense,
                             "rd": enemy.rd, "attack": enemy.attack, "attacks_assumed": attacks,
                             "damage_per_hit": hit_damage, "dpr": result["dpr"], "ttk_rounds": result["ttk_rounds"],
                             "ttd_rounds": result["ttd_rounds"], "survival_verdict": result["survival_verdict"]})
    return rows


def write_rows(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, help="Dossier du jeu avec l’Override installé")
    parser.add_argument("output", type=Path, help="CSV à produire")
    parser.add_argument("--combat", type=Path, help="CSV de comparaison des trois builds sur les cinq archétypes")
    args = parser.parse_args()
    rows, stats = scan_installation(args.game)
    if not rows:
        parser.error("Aucun placement hostile résolu.")
    write_rows(args.output, rows)
    if args.combat:
        write_rows(args.combat, simulate_archetypes(args.game))
    print(f"{stats['areas']} modules, {stats['placements']} placements, {stats['unresolved']} non résolus, "
          f"{sum(r['placements_git'] for r in rows)} hostiles pour {len(rows)} couples module/template.")


if __name__ == "__main__":
    main()
