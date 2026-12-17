#!/usr/bin/env python3
"""Compare les builds et les boss à partir de presets TOML."""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
import tomllib
from dataclasses import replace
from fnmatch import fnmatchcase
from itertools import product
from pathlib import Path

import dpr_check as dc
import dpr_review as dr
import force_audit as force
import k2balance as kb
from companions_builds_sim import CLASS_HD, companion_level
from paths import NESTS_DIR, ROOT

DEFAULT_SCENARIOS = ROOT / "tools" / "balance.toml"
COMPANION_DATA = NESTS_DIR / "Equilibrage" / "content" / "companion_builds.json"
DEFAULT_PRESETS = COMPANION_DATA.with_name("build_presets.toml")
HIT_DICE = {**CLASS_HD, "JWM": 10, "SMA": 10, "SLD": 6, "JMA": 6, "SAS": 8, "JWA": 8}
JEDI_AC_LEVELS = (1, 7, 13, 19, 25)
MARTIAL_AC_LEVELS = (1, 6, 11, 16, 21, 26)
MAGE_AC_LEVELS = (1, 9, 17, 25)
SCOUNDREL_AC_LEVELS = (1, 6, 12, 18, 24, 30)
ARMOR_CLASS_LEVELS = {"SOL": (6, 12, 18, 24, 30), "SCD": SCOUNDREL_AC_LEVELS,
                      "DRX": SCOUNDREL_AC_LEVELS, "DRC": SCOUNDREL_AC_LEVELS,
                      "JGD": JEDI_AC_LEVELS, "JSN": JEDI_AC_LEVELS, "JCN": JEDI_AC_LEVELS,
                      "JWM": MARTIAL_AC_LEVELS, "SMA": MARTIAL_AC_LEVELS, "SAS": MARTIAL_AC_LEVELS,
                      "JWA": MARTIAL_AC_LEVELS, "SLD": MAGE_AC_LEVELS, "JMA": MAGE_AC_LEVELS}
DEFENSE_PRESETS = {"JGD": "gardien", "JWM": "gardien", "SMA": "gardien", "SOL": "gardien",
                   "DRC": "gardien", "JCN": "consulaire", "JMA": "consulaire", "SLD": "consulaire"}
MODES = {"1M": "single", "2M": "twohand", "D": "double"}
BOSS_FIELDS = {"hp": "hp", "ca": "defense", "rd": "rd", "attack": "attack", "hit_damage": "dmg_hit",
               "attacks": "attacks", "fort": "fort_save", "ref": "ref_save", "will": "will_save"}
BOSS_MODELS = {"set4": "Set_4", "set5": "Set_5", **{key: key for key in kb.NAMED_BOSS_PRESETS}}
BOSS_HP_SCOPES = {"sion": "cumul de 4 phases", "traya": "première phase, sans les sabres"}
RUN_DEFAULTS = {"levels": [8, 16, 26], "builds": ["*"], "bosses": ["etalon"], "xp_ratio": 1.0,
                "sneak_uptimes": [0.0], "assassin_crit_bonuses": [1], "upgrades": "mod", "innates": True}
FORCE_POWERS = {power.key: power for powers in force.POWERS_BY_PHASE.values() for power in powers}


def load_toml(path: Path) -> dict:
    with path.open("rb") as stream:
        return tomllib.load(stream)


def phase_at(level: int) -> str:
    return "early" if level < 12 else "mid" if level < 21 else "late"


def at_level(value, level: int, default=None):
    """Valeur permanente, ou dernière valeur atteinte dans une table par niveau."""
    if not isinstance(value, dict):
        return value if value is not None else default
    unlocked = sorted((int(start), choice) for start, choice in value.items() if int(start) <= level)
    return unlocked[-1][1] if unlocked else default


def learned(value, level: int) -> list[str]:
    if not isinstance(value, dict):
        return value or []
    return [name for start, names in sorted(value.items(), key=lambda item: int(item[0]))
            if int(start) <= level for name in names]


def select_builds(catalog: dict, patterns: list[str]) -> dict:
    selected = {}
    for pattern in patterns:
        matches = {key: build for key, build in catalog.items()
                   if fnmatchcase(key, pattern) or build["character"] == pattern}
        if not matches:
            raise ValueError(f"Preset introuvable pour « {pattern} ». Utiliser --list.")
        selected.update(matches)
    return selected


def boss_for(data: dc.Data, level: int, phase: str, name: str, settings: dict,
             coefficients: dict[str, kb.AutobalanceSet]) -> tuple[dc.Enemy, dict]:
    enemy = dr.make_enemy(data, phase)
    model = settings.get("model")
    reference_level = data.phases[phase]["level"]
    source = f"étalon {phase}"
    if model:
        if model in kb.NAMED_BOSS_PRESETS:
            stats = kb.NAMED_BOSS_PRESETS[model]
            reference_level = stats.player_level
            source = f"repère {model}"
            enemy = dr.make_enemy(data, phase_at(reference_level))
        else:
            stats = kb.kotor2_enemy_stats(level, model, coefficients=coefficients.get(model))
            reference_level = None
            source = f"archétype {model}"
        enemy = replace(enemy, hp=stats.hp, defense=stats.defense, rd=stats.rd, attack=stats.attack,
                        dmg_hit=stats.damage_per_hit, fort_save=stats.fort_save, ref_save=stats.ref_save,
                        will_save=stats.will_save)
    overrides = {attr: settings[key] for key, attr in BOSS_FIELDS.items() if key in settings}
    metadata = {"boss_source": source, "boss_reference_level": reference_level,
                "boss_overrides": ", ".join(key for key in BOSS_FIELDS if key in settings),
                "boss_hp_scope": BOSS_HP_SCOPES.get(model, "PV du profil")}
    return replace(enemy, name=name, **overrides), metadata


def class_levels(build: dict, character: dict, level: int) -> dict[str, int]:
    first = build.get("class", character.get("base_class"))
    second = build.get("next_class")
    switch = build.get("switch_level", level)
    if first not in HIT_DICE or (second and (second not in HIT_DICE or second == first or "switch_level" not in build)):
        raise ValueError("Classe ou transition inconnue. Indiquer class, next_class et switch_level au besoin.")
    if second and (type(switch) is not int or not character.get("recruit_level", 1) <= switch < 30):
        raise ValueError("Le niveau de transition doit être compris entre le recrutement et le niveau 29.")
    return {first: switch, second: level - switch} if second and level > switch else {first: level}


def force_cast(build: dict, level: int, armor: str, stats: dict, boss: dc.Enemy, settings: dict) -> dict:
    row = {"force_power": None, "force_damage_per_target": None, "force_points": None, "force_dc": None}
    key = at_level(build.get("force_power"), level)
    if not key:
        return row
    power = FORCE_POWERS[key]
    row["force_power"] = power.name
    if dc.TIER_ORDER[armor] > power.max_armor:
        row["force_power"] += " (bloqué par l’armure)"
        return row
    amplify = at_level(build.get("force_amplify"), level, 0)
    penetrate = at_level(build.get("force_penetrate"), level, 0)
    if amplify not in range(4) or penetrate not in range(4):
        raise ValueError("Les rangs Amplifié et Pénétrant doivent être compris entre 0 et 3.")
    caster = force.CasterProfile("", level, stats["SAG"], stats["CHA"], 0, amplify, penetrate)
    target = force.TargetProfile(boss.name, boss.hp, boss.fort_save, boss.ref_save, boss.will_save,
                                 settings["sr"], settings["evasion"])
    result = force.eval_power(caster, target, power)
    return {**row, "force_damage_per_target": round(result["dpr"], 1), "force_points": result["fp_cost"],
            "force_dc": result["dc"]}


def run_build(data: dc.Data, key: str, build: dict, character: dict, level: int,
              phase: str, boss: dc.Enemy, settings: dict, sneak_uptime: float) -> dict:
    who = build["character"]
    recruit = character.get("recruit_level", 1)
    split = class_levels(build, character, level)
    main_class = next(reversed(split))
    armor = at_level(build.get("armor"), level, "sans")
    if armor not in dc.TIER_ORDER:
        raise ValueError(f"Armure inconnue « {armor} » (sans, legere, moyenne, lourde).")
    weapon = data.weapon_by_key[at_level(build["weapon"], level)]
    offhand = at_level(build.get("offhand"), level) or None
    mode = at_level(build.get("mode"), level, "dual" if offhand else MODES[weapon.wield])
    if mode not in MODES.values() and mode != "dual":
        raise ValueError(f"Mode d'arme inconnu « {mode} ».")
    if offhand and (mode != "dual" or data.weapon_by_key[offhand].ranged != weapon.ranged):
        raise ValueError("La seconde arme exige le mode dual et le même type de portée.")
    if mode == "dual" and not offhand:
        raise ValueError("Le mode dual exige une seconde arme.")

    feat_names = learned(build.get("feats"), level)
    feats = dc.parse_feats(data, ",".join(feat_names))
    if feats.unknown:
        raise ValueError(f"Dons inconnus pour le moteur ({', '.join(feats.unknown)}).")
    if mode != MODES[weapon.wield] and (weapon.wield != "1M" or mode != "dual"):
        if feats.rank("caracs", "gamorrean") < 2 or mode not in ("single", "dual"):
            raise ValueError(f"Le mode {mode} ne correspond pas au maniement de {weapon.name}.")
    if offhand and data.weapon_by_key[offhand].wield != "1M" and feats.rank("caracs", "gamorrean") < 2:
        raise ValueError("La seconde arme doit se manier à une main, sauf avec Raffinement Gamoréen II.")
    active = at_level(build.get("active"), level, "none")
    if active not in (*data.feats["actives"], "none"):
        raise ValueError(f"Attaque active inconnue « {active} ».")
    if not feats.rank("actives", active):
        active = "none"
    config = dc.Config(weapon.key, offhand, mode, active)

    scores = {**character.get("base_stats", {}), **build.get("stats", {})}
    if set(scores) != set(dc.STAT_KEYS) or any(type(score) is not int or score < 1 for score in scores.values()):
        raise ValueError("Les scores de départ doivent couvrir FOR, DEX, CON, INT, SAG et CHA.")
    primary = build.get("primary", "FOR")
    secondary = build.get("secondary", "CON" if primary != "CON" else max(("FOR", "DEX"), key=scores.get))
    if primary not in scores or secondary not in scores:
        raise ValueError("Caractéristique principale ou secondaire inconnue.")
    planned_increases = build.get("stat_increases", {})
    if not isinstance(planned_increases, dict):
        raise ValueError(f"stat_increases doit être une table par niveau dans {key}.")
    increases = {}
    for start, stat in planned_increases.items():
        start = int(start)
        if not recruit < start <= 30 or start % 4 or stat not in scores:
            raise ValueError(f"Hausse de caractéristique invalide dans {key} au niveau {start}.")
        increases[start] = stat
    for start in range((recruit // 4 + 1) * 4, level + 1, 4):
        scores[increases.get(start, primary)] += 1
    preset = DEFENSE_PRESETS.get(main_class, "sentinelle")
    droid = main_class in ("DRX", "DRC")
    equip_gear = not droid and build.get("gear", True)
    crystal = equip_gear and who == "exile" and weapon.family == "laser" and build.get("crystal", True)
    gear = {"mods": {stat: (score - 10) // 2 for stat, score in scores.items()}}
    if equip_gear:
        phase_data = data.phases[phase]
        previous_level = phase_data["level"]
        phase_data["level"] = level
        try:
            gear = dc.equip_best_gear(data, phase, preset, armor, primary, secondary,
                                     is_melee=not weapon.ranged, is_saber=crystal, base_overrides=scores)
        finally:
            phase_data["level"] = previous_level

    buff_names = learned(build.get("buffs"), level) if settings["buffs"] else []
    buff_ranks, unknown = dc.parse_buffs(data, ",".join(buff_names))
    if unknown:
        raise ValueError(f"Buffs inconnus ({', '.join(unknown)}).")
    # Les rangs sont déjà datés dans le preset. Aucun bonus de vitesse implicite.
    buff_phase = {**data.phases[phase], "level": max(19, level), "speed_attacks": 0}
    buffs = dc.resolve_buffs(data, buff_ranks, armor, buff_phase, "auto")
    mods = {stat: value + buffs["mod_all"] for stat, value in gear["mods"].items()}
    mods["FOR"] += buffs["for_add"]
    mods["DEX"] += buffs.get("dex_add", 0)
    innate = settings["innates"]
    gear_fields = {attr: gear.get(attr, 0) for attr in ("gear_ac", "gear_saves", "gear_save_vig",
                   "gear_save_ref", "gear_save_vol", "gear_attack", "gear_melee_dmg", "gear_rd")}
    scout_level = split.get("SCT", 0)
    if weapon.ranged and scout_level:
        # Rang de Visée aux niveaux 1, 5, …, 29 et Tir de précision aux niveaux 4, 8 et 12 d'Éclaireur.
        gear_fields["gear_attack"] += min(8, (scout_level + 3) // 4)
        precise = sum(scout_level >= threshold for threshold in (4, 8, 12))
        if precise > feats.rank("armures", "tir_de_precision"):
            feats.armures["tir_de_precision"] = precise
    if innate and who == "g0t0":
        dex_cap = data.raw["armor_stats"][armor]["max_dex"]
        gear_fields["gear_ac"] += max(0, min(mods["INT"], dex_cap) - min(mods["DEX"], dex_cap))
    hp_per_level = sum(HIT_DICE[code] * count for code, count in split.items()) / level
    if innate and who == "hanharr":
        hp_per_level += 4
    class_ac = 2 * sum(count >= threshold for code, count in split.items()
                      for threshold in ARMOR_CLASS_LEVELS.get(code, ()))
    char = dc.Char(preset, level, level, mods, buffs["attacks"], hp_per_level, class_ac, armor,
                   buff_ac=max(buffs["speed_ac"], buffs["armor_ac"]), speed_ac=buffs["speed_ac"],
                   armor_force_ac=buffs["armor_ac"], buff_rd=buffs["barrier_rd"], use_gear=True,
                   personal_crystal=crystal, gear_equipped=gear.get("equipped", {}), **gear_fields)

    # Les dons natifs de sournoise utilisent le plus haut rang octroyé dans feat.2da.
    watchman = split.get("JWA", 0)
    sneak_dice = max(min(10, (max(split.get("SCD", 0), split.get("SAS", 0)) + 1) // 2),
                     min(7, (watchman + 2) // 3))
    if who == "hk47":
        sneak_dice = 1 + (level >= 11) + (level >= 17)
    assassin_bonus = settings.get("assassin_crit_bonus")
    defense = dc.evaluate(config, data, feats, char, phase, boss, settings["upgrades"],
                          sneak_dice, sneak_uptime, assassin_crit_bonus=assassin_bonus)
    result = defense
    if innate and who == "mandalore" and mode == "double" and weapon.ranged:
        # La FOR pilote ses tirs HC. Sa défense continue à utiliser sa vraie DEX.
        force_mod = dc.effective_stats(data, feats, mods)["FOR"]
        offense = replace(char, stats={**mods, "DEX": force_mod})
        offense_feats = replace(feats, caracs={name: rank for name, rank in feats.caracs.items() if name != "gand"})
        result = dc.evaluate(config, data, offense_feats, offense, phase, boss, settings["upgrades"],
                             sneak_dice, sneak_uptime, assassin_crit_bonus=assassin_bonus)
    ttd = defense["boss_ttd"]
    if droid:
        ttd *= defense["player_hp"] / (defense["player_hp"] + defense["shield_hp"])
    if innate and who == "hanharr":
        ttd /= 0.9
    if innate and who == "handmaiden":
        dodge = defense["player_dodge"]
        extra = min(0.10, max(0.0, 0.75 - dodge))
        ttd /= 1 - settings["melee_fraction"] * extra / (1 - dodge)
    return {
        "build": key, "character": who, "name": build.get("name", key), "role": build.get("role", ""),
        "level": level, "classes": "/".join(f"{code}{count}" for code, count in split.items()),
        "weapon": result["label"], "active": active, "armor": armor, "crystal": crystal,
        "dpr_weapon": result["dpr_weapons"], "attacks": result["attacks"], "attack_bonus": result["attack_main"],
        "target_effective_defense": result["target_effective_defense"],
        "hit_pct": round(result["p_hit"] * 100, 2), "ac": defense["player_ac"], "hp": defense["player_hp"],
        "rd": defense["player_rd"],
        "feats": ", ".join(feat_names), "buffs": ", ".join(buffs["active"]), "blocked_buffs": ", ".join(buffs["blocked"]),
        "upgrades": result["upgrades"], "gear": ", ".join(gear.get("equipped", {}).values()),
        **combat_totals(boss, result["dpr"], result["ttk"], ttd),
        **force_cast(build, level, armor, dc.effective_stats(data, feats, mods), boss, settings),
    }


def combat_totals(boss: dc.Enemy, dpr: float, ttk: float, ttd: float | None = None) -> dict:
    return {
        "dpr": dpr,
        "ttk_rounds": round(ttk, 3) if math.isfinite(ttk) else None,
        "verdict": dc.verdict(ttk),
        "target_rounds_min": dc.MIN_BOSS_ROUNDS,
        "target_rounds_max": None,
        "target_dpr_min": None,
        "target_dpr_max": boss.hp / dc.MIN_BOSS_ROUNDS,
        "ttd_rounds": round(ttd, 3) if ttd is not None and math.isfinite(ttd) else None,
        "ttd_min_rounds": dc.MIN_SURVIVAL_ROUNDS,
        "survival_verdict": dc.verdict_ttd(ttd) if ttd is not None else None,
    }


def validate_run(settings: dict, args, bosses: dict) -> None:
    if not settings["levels"] or any(type(level) is not int or not 1 <= level <= 30 for level in settings["levels"]):
        raise ValueError("Indiquer des niveaux entiers de 1 à 30.")
    if not 0 < settings["xp_ratio"] <= 1:
        raise ValueError("xp_ratio doit être supérieur à 0 et inférieur ou égal à 1.")
    if not settings["sneak_uptimes"] or any(not 0 <= v <= 1 for v in settings["sneak_uptimes"]):
        raise ValueError("Le taux de sournoise doit être entre 0 et 1.")
    if not settings["assassin_crit_bonuses"] or any(v not in (0, 1) for v in settings["assassin_crit_bonuses"]):
        raise ValueError("Le bonus simulé de Tir Assassin III doit être de 0 ou 1 au multiplicateur.")
    if settings["upgrades"] not in ("mod", "vanilla", "none"):
        raise ValueError("Les améliorations doivent être mod, vanilla ou none.")
    if args.top is not None and args.top < 1:
        raise ValueError("--top doit être positif.")
    if args.dpr and any(not math.isfinite(v) or v < 0 for v in args.dpr):
        raise ValueError("Le DPR saisi doit être un nombre positif ou nul.")
    if not bosses:
        raise ValueError("Choisir au moins un boss.")
    for name, profile in bosses.items():
        unknown = set(profile) - BOSS_FIELDS.keys() - {"phase", "melee_fraction", "sr", "evasion", "model"}
        if unknown:
            raise ValueError(f"Boss {name}, champs inconnus ({', '.join(sorted(unknown))}).")
        if profile.get("phase", "late") not in ("early", "mid", "late") or not 0 <= profile.get("melee_fraction", 0) <= 1:
            raise ValueError(f"Boss {name}, phase ou proportion de mêlée invalide.")
        if profile.get("hp", 1) <= 0 or profile.get("ca", 0) < 0 or profile.get("rd", 0) < 0:
            raise ValueError(f"Boss {name}, il faut des PV positifs et une CA/RD positives ou nulles.")
        if profile.get("sr", 0) < 0 or type(profile.get("evasion", False)) is not bool:
            raise ValueError(f"Boss {name}, résistance à la Force ou Esquive Totale invalide.")
        if "model" in profile and profile["model"] not in BOSS_MODELS.values():
            raise ValueError(f"Boss {name}, modèle inconnu « {profile['model']} ».")


def collect(data: dc.Data, bosses: dict, builds: dict, roster: dict, settings: dict, args) -> list[dict]:
    records = []
    coefficients = {}
    if args.autobalance_table:
        for model in {profile.get("model") for profile in bosses.values()} & {"Set_4", "Set_5"}:
            coefficients[model] = kb.read_autobalance_set(args.autobalance_table, model)
        if not coefficients:
            raise ValueError("--autobalance-table s'applique aux archétypes Set_4 ou Set_5.")
    conditions = [(0.0, None)] if args.dpr else list(product(settings["sneak_uptimes"], settings["assassin_crit_bonuses"]))
    for pc_level, (name, profile), (uptime, assassin_bonus) in product(
        settings["levels"], bosses.items(), conditions,
    ):
        phase = profile.get("phase", phase_at(pc_level))
        model = profile.get("model")
        boss, metadata = boss_for(data, pc_level, phase, name, profile, coefficients)
        conditions_at_boss = {"melee_fraction": profile.get("melee_fraction", 0), "sr": profile.get("sr", 0),
                              "evasion": profile.get("evasion", False)}
        if model in ("Set_4", "Set_5"):
            table_source = str(args.autobalance_table) if model in coefficients else "coefficients du mod"
        else:
            table_source = None
        scenario = {"boss": name, **metadata, "autobalance_table": table_source,
                    "phase": phase, "pc_level": pc_level, "boss_hp": boss.hp,
                    "boss_ac": boss.defense, "boss_rd": boss.rd, "boss_attack": boss.attack,
                    "boss_attacks_per_round": boss.attacks, "boss_damage_per_hit": boss.dmg_hit,
                    "boss_fort": boss.fort_save, "boss_ref": boss.ref_save, "boss_will": boss.will_save,
                    "boss_sr": conditions_at_boss["sr"], "sneak_uptime": uptime, "assassin_crit_bonus": assassin_bonus}
        rows = []
        if args.dpr:
            for dpr in args.dpr:
                rows.append({**scenario, "build": "DPR saisi", "level": pc_level,
                             **combat_totals(boss, dpr, boss.hp / dpr if dpr else math.inf)})
        else:
            run_settings = {**settings, **conditions_at_boss, "assassin_crit_bonus": assassin_bonus}
            for key, build in builds.items():
                who = build["character"]
                if who != "exile" and who not in roster:
                    raise ValueError(f"Preset {key}, compagnon inconnu « {who} ».")
                character = roster.get(who, {})
                level = pc_level if who == "exile" else companion_level(pc_level, xp_ratio=settings["xp_ratio"])
                if level < character.get("recruit_level", 1):
                    continue
                try:
                    row = run_build(data, key, build, character, level, phase, boss, run_settings, uptime)
                except (KeyError, OSError, TypeError, ValueError) as error:
                    raise ValueError(f"Preset {key} au niveau {level} ({error}).") from error
                rows.append({**scenario, **row})
        records.extend(sorted(rows, key=lambda row: -row["dpr"])[:args.top])
    return records


def render(rows: list[dict], output_format: str) -> str:
    if output_format == "json":
        return json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if output_format == "csv":
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return stream.getvalue()
    has_force = any(row.get("force_damage_per_target") is not None for row in rows)
    lines = [f"| Boss (PV/CA/RD) | Source | Niv. Exilé | Build | Niv. | Crit. Assassin III | Sournoise | DPR | TTK | Max DPR à {dc.MIN_BOSS_ROUNDS} rds | Durée | TTD sans soin | Survie |"
             + (" Force par lancer et cible |" if has_force else ""),
             "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|---:|---|" + ("---:|" if has_force else "")]
    for row in rows:
        ttk = f"{row['ttk_rounds']:.2f}" if row["ttk_rounds"] is not None else "∞"
        ttd = "—"
        if row["survival_verdict"] is not None:
            ttd = f"{row['ttd_rounds']:.2f}" if row["ttd_rounds"] is not None else "∞"
        crit = "—" if row["assassin_crit_bonus"] is None else f"+{row['assassin_crit_bonus']}"
        source = row["boss_source"]
        if row["boss_reference_level"] is not None:
            source += f" N{row['boss_reference_level']}"
        if row["autobalance_table"] and row["autobalance_table"] != "coefficients du mod":
            source += f", {Path(row['autobalance_table']).name} fournie"
        if row["boss_hp_scope"] != "PV du profil":
            source += f", {row['boss_hp_scope']}"
        if row["boss_overrides"]:
            source += f" ({row['boss_overrides']} modifié)"
        line = (f"| {row['boss']} ({row['boss_hp']}/{row['boss_ac']}/{row['boss_rd']}) | {source} | "
                f"{row['pc_level']} | {row['build']} | {row['level']} | {crit} | "
                f"{row['sneak_uptime']:.0%} | {row['dpr']:.1f} | {ttk} | {row['target_dpr_max']:.1f} | {row['verdict']} | "
                f"{ttd} | {row['survival_verdict'] or 'Non évaluée'} |")
        if has_force:
            spell = row.get("force_damage_per_target")
            line += f" {spell:.1f} ({row['force_points']} PF) |" if spell is not None else " — |"
        lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builds", nargs="*", help="ID, personnage ou motif comme exile_*")
    parser.add_argument("--list", action="store_true", help="Lister les builds disponibles")
    parser.add_argument("--list-bosses", action="store_true", help="Lister les scénarios de boss disponibles")
    parser.add_argument("--config", type=Path, default=DEFAULT_SCENARIOS, help="Scénarios et réglages TOML")
    parser.add_argument("--presets", type=Path, default=DEFAULT_PRESETS, help="Catalogue de builds TOML")
    parser.add_argument("--levels", nargs="+", type=int, help="Niveaux de l'Exilé, utilisés pour les archétypes Set_4/5")
    parser.add_argument("--boss", action="append", help="ID de scénario, répétable. Voir --list-bosses")
    parser.add_argument("--autobalance-table", type=Path, help="2DA après patch pour les archétypes Set_4/5 (PyKotor)")
    parser.add_argument("--hp", type=int, help="Remplacer les PV du boss")
    parser.add_argument("--ca", type=int, help="Remplacer la classe d'armure du boss")
    parser.add_argument("--rd", type=int, help="Remplacer la réduction des dégâts du boss")
    parser.add_argument("--dpr", nargs="+", type=float, help="Calculer le TTK à partir de DPR nets déjà connus")
    parser.add_argument("--xp-ratio", type=float, help="1 = mêmes niveaux, 0.8 = retard d'XP des compagnons")
    parser.add_argument("--sneak", nargs="+", type=float, help="Taux de sournoise, par exemple 0 0.4")
    parser.add_argument("--assassin-crit", nargs="+", type=int, choices=(0, 1),
                        help="Bonus simulé de Tir Assassin III au multiplicateur (+0 ou +1)")
    parser.add_argument("--no-buffs", action="store_true", help="Évaluer les builds sans leurs buffs personnels")
    parser.add_argument("--no-innates", action="store_true", help="Désactiver les effets innés de combat simulés")
    parser.add_argument("--top", type=int, help="Afficher les N premiers par scénario et niveau")
    parser.add_argument("--format", choices=("table", "csv", "json"), help="Format de sortie")
    parser.add_argument("--output", type=Path, help="Enregistrer le résultat en UTF-8")
    args = parser.parse_args()
    try:
        if args.dpr and (args.builds or args.list):
            raise ValueError("--dpr teste des dégâts saisis directement, utiliser cette option seule ou choisir des builds.")
        cfg = load_toml(args.config)
        available_bosses = {"etalon": {}, **{key: {"model": model} for key, model in BOSS_MODELS.items()}}
        for key, profile in cfg.get("bosses", {}).items():
            available_bosses[key] = {**available_bosses.get(key, {}), **profile}
        if args.list_bosses:
            for key, profile in available_bosses.items():
                model = profile.get("model")
                label = (kb.NAMED_BOSS_PRESETS[model].name if model in kb.NAMED_BOSS_PRESETS
                         else f"archétype {model}" if model else "étalon ou variante de l’étalon")
                print(f"{key:20} {label}")
            return
        data = dr.load_data()
        run = cfg.get("run", {})
        unknown = set(run) - RUN_DEFAULTS.keys()
        if unknown:
            raise ValueError(f"Clés inconnues dans [run] ({', '.join(sorted(unknown))}).")
        settings = {**RUN_DEFAULTS, **run, "buffs": not args.no_buffs}
        for field, value in (("levels", args.levels), ("builds", args.builds or None), ("bosses", args.boss),
                             ("xp_ratio", args.xp_ratio), ("sneak_uptimes", args.sneak),
                             ("assassin_crit_bonuses", args.assassin_crit)):
            if value is not None:
                settings[field] = value
        if args.no_innates:
            settings["innates"] = False
        if args.dpr:
            builds, roster = {}, {}
        else:
            presets = load_toml(args.presets)["builds"]
            if args.list:
                for key, build in select_builds(presets, args.builds or ["*"]).items():
                    print(f"{key:30} {build.get('name', key)}")
                return
            builds = select_builds(presets, settings["builds"])
            roster = json.loads(COMPANION_DATA.read_text(encoding="utf-8"))["companions"]
        bosses = {}
        overrides = {attr: getattr(args, attr) for attr in ("hp", "ca", "rd") if getattr(args, attr) is not None}
        for name in settings["bosses"]:
            if name not in available_bosses:
                raise ValueError(f"Boss inconnu « {name} ».")
            bosses[name] = {**available_bosses[name], **overrides}
        validate_run(settings, args, bosses)
        rows = collect(data, bosses, builds, roster, settings, args)
        if not rows:
            raise ValueError("Aucun résultat à ces niveaux. Vérifier les niveaux de recrutement des compagnons.")
        extension = args.output.suffix.lstrip(".") if args.output else ""
        output_format = args.format or (extension if extension in ("csv", "json") else "table")
        payload = render(rows, output_format)
        if args.output:
            args.output.write_bytes(payload.encode("utf-8"))
            print(f"{len(rows)} résultats écrits dans {args.output}")
        else:
            sys.stdout.write(payload)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
