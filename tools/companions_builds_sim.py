#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KotOR 2 D20-Overhaul — Simulateur comparatif des builds compagnons (Phase 2).

Consomme `nests/Equilibrage/content/companion_builds.json` et le moteur exact de
`tools/dpr_check.py` pour évaluer les 34 builds (12 compagnons, Mono vs Multi)
sur les paliers Early (Niv. 8), Mid (Niv. 16) et Late (Niv. 26) :

  - DPR (Damage Per Round) net + % par rapport à la référence Exilé
  - TTP / TTK (Time To Perish / Time To Kill) contre le boss étalon
  - TTL / TTD (Time To Live / Time To Die) contre le boss étalon et l'escouade (3x Set_3)
  - Ratio de survie TTL / TTP
  - Vérification du budget de dons (dons du build vs dons réels de la classe)
  - Comparatif direct Mono-classe vs Multiclassage (5 compagnons convertibles)
  - Classement par Archétype RPG et contrôle de la règle « Compagnons <= Exilé en moyenne »

Usage :
  .venv\\Scripts\\python.exe -X utf8 tools\\companions_builds_sim.py
  .venv\\Scripts\\python.exe -X utf8 tools\\companions_builds_sim.py --phase all --md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dpr_check as dc  # noqa: E402
import dpr_review as dr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILDS_JSON = ROOT / "nests" / "Equilibrage" / "content" / "companion_builds.json"

# Correspondance clés JSON -> clés exactes de dpr_data.json
WEAPON_MAP = {
    "double_lightsaber": "double_saber",
    "short_lightsaber": "short_saber",
    "heavy_repeating_blaster": "heavy_repeating",
    "wookiee_warblade": "warblade",
    "ion_blaster": "ion_pistol",
}

MODE_MAP = {
    "duel": "single",
    "single": "single",
    "dual": "dual",
    "twohand": "twohand",
    "hc": "double",
    "double": "double",
}

ARMOR_MAP = {
    "bure": "sans",
    "aucune": "sans",
    "sans": "sans",
    "legere": "legere",
    "intermediaire": "moyenne",
    "moyenne": "moyenne",
    "lourde": "lourde",
}

# Tables exactes de classes (classes.2da + featgain.2da + acbonus.2da de l'Overhaul)
CLASS_HD = {
    "SOL": 10, "JGD": 10,
    "SCT": 8,  "JSN": 8,  "DRX": 8,
    "SCD": 6,  "TEC": 6,  "JCN": 6,
    "DRC": 12,
}

# Nombre de dons totaux acquis sur 30 niveaux (featgain.2da vérifié)
CLASS_FEATS_30 = {
    "SOL": 23, "JGD": 22, "JSN": 18, "SCT": 16, "DRC": 16,
    "JCN": 15, "SCD": 11, "TEC": 11, "DRX": 11,
}

# Bonus de CA de classe par palier (acbonus.2da : Jedi + Chance du voyou)
JEDI_CLASSES = {"JGD", "JSN", "JCN"}
CLASS_AC_BY_PHASE = {
    "JGD": {"early": 4, "mid": 6, "late": 10},
    "JSN": {"early": 4, "mid": 6, "late": 10},
    "JCN": {"early": 4, "mid": 6, "late": 10},
    "SCD": {"early": 2, "mid": 4, "late": 6},  # Chance du voyou
}

# Mapping alias noms de dons du JSON -> noms reconnus par dc.parse_feats
FEAT_REWRITE = {
    "Spécialisation Laser": "Spécialisation Arme Laser",
    "Spécialisation Impact": "Spécialisation Arme d'Impact",
    "Spécialisation Résonance": "Spécialisation Arme à Résonance",
    "Spécialisation Traditionnelle": "Spécialisation Arme Traditionnelle",
    "Arme haute cadence": "Maniement d'Arme haute cadence",
    "Raffinement Gamorréen": "Raffinement Gamoréen",
    "Déluge": "Déluge de coups",
    "Tir rapide": "Déluge de coups",
    "Décharge d'énergie": "Attaque en puissance",
}

# Dons purement utilitaires / Force non modélisés par dpr_check (comptés dans le budget de dons uniquement)
NON_DPR_FEATS = (
    "Éveil Pénétrant", "Éveil Amplifié", "Pouvoir Prolongé",
    "Sapeur", "Infiltrateur", "Émissaire", "Esquive Totale",
)

# Paliers max de rang par phase (mincharlevel 1/4/8 pour postures/actifs, 1/8/15 pour grands arbres)
PHASE_MAX_RANK_BASIC = {"early": 2, "mid": 3, "late": 3}
PHASE_MAX_RANK_MAJOR = {"early": 1, "mid": 2, "late": 3}

MAJOR_PATTERNS = (
    "Spécialisation", "Techniques Echanis", "Raffinement Gamor", "Résilience Zabrak",
    "Chasseur de prime Gand", "Sérénité Ithorienne", "Grâce twi'lek",
    "Juggernaut", "Armure Tactique", "Esquive Ballistique", "Tir de précision",
    "Éveil ",
)

# Coût en rangs des dons pour le budget
def parse_feat_entry(entry: str) -> tuple[str, int]:
    parts = entry.rsplit(" ", 1)
    if len(parts) == 2 and parts[1].isdigit():
        return parts[0], int(parts[1])
    return entry, 1


def scale_feats_for_phase(feat_list: list[str], pk: str) -> tuple[str, int]:
    """Adapte les rangs des dons au palier (early/mid/late) et retourne (spec_dpr, cout_dons)."""
    dpr_tokens: list[str] = []
    total_cost = 0
    for raw in feat_list:
        name, target_rank = parse_feat_entry(raw)
        is_major = any(p in name for p in MAJOR_PATTERNS)
        cap = PHASE_MAX_RANK_MAJOR[pk] if is_major else PHASE_MAX_RANK_BASIC[pk]
        rank = min(target_rank, cap)
        if rank <= 0:
            continue
        total_cost += rank
        if any(name.startswith(nd) for nd in NON_DPR_FEATS):
            continue
        mapped = FEAT_REWRITE.get(name, name)
        dpr_tokens.append(f"{mapped} {rank}")
    return ",".join(dpr_tokens), total_cost


def scale_class_split(comp: dict, build: dict, level: int) -> dict[str, int]:
    """Calcule la répartition de niveaux à un niveau cible (8, 16, 26)."""
    split = build["class_split"]
    if len(split) == 1:
        cls = next(iter(split))
        return {cls: level}
    base_cls = comp["base_class"]
    jedi_cls = comp["jedi_class"]
    switch_lvl = split[base_cls]
    if level <= switch_lvl:
        return {base_cls: level}
    return {base_cls: switch_lvl, jedi_cls: level - switch_lvl}


def estimate_feat_budget(split: dict[str, int]) -> int:
    """Estime le nombre de dons sélectionnables disponibles pour une répartition de niveaux."""
    total = 0.0
    for cls, lvls in split.items():
        total += CLASS_FEATS_30.get(cls, 15) * (lvls / 30.0)
    return max(1, round(total))


def build_buff_spec(powers: list[str], pk: str, armor_tier: str, is_droid: bool) -> str:
    """Convertit les pouvoirs du build en buff_spec dpr_check adapté au palier et à l'armure."""
    if is_droid or not powers:
        return ""
    tokens: list[str] = []
    max_r = {"early": 1, "mid": 2, "late": 3}[pk]
    for p in powers:
        name, r = parse_feat_entry(p)
        r = min(r, max_r)
        if name == "Vitesse":
            # Dégradé d'armure : Bure = L3, Légère = L2 max, Interm/Lourde = interdit
            if armor_tier == "sans":
                tokens.append(f"Vitesse {r}")
            elif armor_tier == "legere":
                tokens.append(f"Vitesse {min(r, 2)}")
        elif name == "Barrière":
            if armor_tier in ("sans", "legere", "moyenne"):
                tokens.append(f"Barrière {r}")
        elif name == "Armure de Force":
            if armor_tier == "sans":
                tokens.append(f"Armure de Force {r}")
        elif name == "Talent de Force":
            if armor_tier in ("sans", "legere"):
                tokens.append(f"Talent de Force {r}")
    return ",".join(tokens)


def secondary_stat_for(primary: str, comp: dict) -> str:
    if primary != "CON":
        return "CON"
    return "FOR" if comp["base_stats"]["FOR"] >= comp["base_stats"]["DEX"] else "DEX"


def compute_exile_benchmarks(data: dc.Data, pk: str) -> dict[str, dict]:
    """Calcule la référence officielle Exilé directement depuis `dpr_review.run_matrix`."""
    ex_rows = [r["best"] for r in dr.run_matrix([pk], data) if r.get("best") and not r["best"].get("_extra")]
    dprs = [b["dpr"] for b in ex_rows]
    ttls = [b["boss_ttd"] for b in ex_rows if b.get("boss_ttd", 0) < 90]
    return {
        "_mean": {
            "dpr": sum(dprs) / len(dprs) if dprs else 0.0,
            "ttl": sum(ttls) / len(ttls) if ttls else 0.0,
            "max_dpr": max(dprs) if dprs else 0.0,
            "min_dpr": min(dprs) if dprs else 0.0,
            "count": len(dprs),
        }
    }


def resolve_exclusive_series(comp: dict, build: dict, split: dict[str, int], armor_tier: str, is_melee: bool, w_family: str) -> dict:
    """Calcule le rang actif (0..3) et les bonus mécaniques de la série exclusive du compagnon."""
    sid = build.get("exclusive_series")
    out = {
        "id": sid, "rank": 0, "feat_cost": 0,
        "atk": 0, "dmg_per_hit": 0.0, "ac": 0, "rd": 0, "vp_per_lvl": 0.0,
        "imm_pct": 0.0, "lifesteal_per_hit": 0.0, "extra_att_non_speed": 0,
        "sneak_dice": 0, "ignore_rd": 0, "aura_str": "",
    }
    if not sid:
        return out

    base_cls = comp["base_class"]
    base_lvls = split.get(base_cls, 0)
    is_non_multi = not comp.get("multiclassable", True)
    r2_req, r3_req = (12, 19) if is_non_multi else (17, 23)

    rank = 1
    if base_lvls >= r3_req:
        rank = 3
    elif base_lvls >= r2_req:
        rank = 2

    out["rank"] = rank
    out["feat_cost"] = 1  # Rang I payant, R2/R3 automatiques

    if sid == "mandalore_chef":
        out["atk"] = 1 if rank < 3 else 2
        if rank >= 2:
            out["atk"] += 2
            out["dmg_per_hit"] += 2.0
        out["aura_str"] = f"Chef R{rank}"
    elif sid == "mandalore_veteran":
        out["atk"] = 1 if rank == 1 else 2
        out["dmg_per_hit"] = {1: 2.5, 2: 3.5, 3: 4.5}[rank]  # 1d4 / 1d6 / 1d8
    elif sid == "hanharr_survie":
        out["rd"] = {1: 3, 2: 6, 3: 8}[rank]
        out["imm_pct"] = {1: 0.0, 2: 0.10, 3: 0.15}[rank]
        out["lifesteal_per_hit"] = {1: 3.0, 2: 6.0, 3: 8.0}[rank] if is_melee else 0.0
    elif sid == "hanharr_terreur":
        out["sneak_dice"] = {1: 0, 2: 2, 3: 4}[rank]
    elif sid == "mira_mandalorienne":
        if not is_melee:
            out["dmg_per_hit"] = 3.5 if rank >= 3 else 0.0
            out["ignore_rd"] = 3 if rank >= 2 else 0
    elif sid == "mira_gardienne":
        if rank >= 3:
            out["rd"] = 3
    elif sid == "atton_tire_premier":
        if not is_melee:
            # Burst 1er round uniquement (aucun bonus continu Atq)
            out["dmg_per_hit"] = 0.4 if rank == 1 else 1.2
            if rank >= 3:
                out["extra_att_non_speed"] = 1
                if armor_tier == "legere":
                    out["ac"] = 2
    elif sid == "atton_pazaak":
        if is_melee and rank >= 2:
            out["sneak_dice"] = 2
            out["ac"] = 2
    elif sid == "handmaiden_paria":
        if is_melee and w_family != "laser":
            out["atk"] = 2
            out["dmg_per_hit"] = 1.0 + (2.5 if rank >= 2 else 0.0)
            if rank >= 3:
                out["extra_att_non_speed"] = 1
    elif sid == "handmaiden_yusanis":
        if armor_tier == "sans":
            out["ac"] = 3 if rank == 1 else 6
            if build.get("weapon_main") == "unarmed":
                out["atk"] = 1
                out["dmg_per_hit"] = 3.5 if rank >= 3 else 0.0
                if rank >= 3:
                    out["extra_att_non_speed"] = 1
    elif sid == "disciple_archiviste":
        out["ac"] = {1: 0, 2: 2, 3: 4}[rank]
    elif sid == "disciple_explorateur":
        out["atk"] = 2
        out["dmg_per_hit"] = {1: 1.0, 2: 4.5, 3: 8.0}[rank]  # +1 / +1+1d6 / +1+2d6
        out["ignore_rd"] = {1: 0, 2: 4, 3: 6}[rank]
    elif sid == "baodur_veteran":
        out["vp_per_lvl"] = 2.0 if rank < 3 else 4.0
        if armor_tier == "moyenne":
            out["rd"] = {1: 2, 2: 4, 3: 6}[rank]
            if rank >= 2:
                out["ac"] = 3
                out["dmg_per_hit"] = 3.5
            if rank >= 3:
                out["imm_pct"] = 0.15
                out["extra_att_non_speed"] = 1
    elif sid == "baodur_ingenieur":
        pass  # Aura skills, régén/recharge droïdes, onde IEM
    return out


# ---------------------------------------------------------------------------
# Écart de niveau Exilé / compagnons
# Les ennemis scalent sur le niveau de l'Exilé (autobalance.2da + Ov_RefreshPassives via
# GetHitDice(GetFirstPC())). Les compagnons, eux, gagnent `XP_RATIO` de l'XP de l'Exilé depuis
# leur arrivée dans le groupe : ils ont donc quelques niveaux de retard face aux ennemis.
# Hypothèses modifiables en CLI : --xp-ratio (0,80 : valeur indiquée par l'utilisateur, non lue
# dans les fichiers) et --join-level (niveau de l'Exilé à l'arrivée du compagnon).
# Courbe d'XP d20 : XP(L) = 500 × L × (L - 1).
# ---------------------------------------------------------------------------
XP_RATIO = 0.80
JOIN_PC_LEVEL = 4
# Interrupteur : False = ignorer tous les dons du document spec_dons_compagnons_organiques.md
# (séries exclusives + dons innés Bao-Dur/Mandalore/Servante) ; les stats .utc restent celles du JSON.
MOD_FEATS_ENABLED = True


def companion_level(pc_level: int, xp_ratio: float | None = None, join_level: int | None = None) -> int:
    ratio = XP_RATIO if xp_ratio is None else xp_ratio
    join = JOIN_PC_LEVEL if join_level is None else join_level
    join = max(1, min(join, pc_level))

    def xp(lv: int) -> float:
        return 500.0 * lv * (lv - 1)

    xp_c = xp(join) + ratio * (xp(pc_level) - xp(join))
    lvl = int((1 + (1 + 4 * xp_c / 500.0) ** 0.5) / 2)
    return max(1, min(lvl, pc_level))


def evaluate_companion_build(
    data: dc.Data,
    comp: dict,
    build: dict,
    pk: str,
) -> dict:
    phase = data.phases[pk]
    pc_level = phase["level"]
    if not MOD_FEATS_ENABLED:
        build = {**build, "exclusive_series": None}
    level = companion_level(pc_level)  # niveau réel du compagnon (retard d'XP)
    en = dr.make_enemy(data, pk)  # ennemis calés sur le niveau de l'Exilé
    sq = data.raw["squad_enemies"][pk]

    is_droid = "droid" in comp.get("restrictions", [])
    no_armor = "no_armor" in comp.get("restrictions", [])
    locked_heavy = "locked_heavy_armor" in comp.get("restrictions", [])

    split = scale_class_split(comp, build, level)
    feats_budget = estimate_feat_budget(split)
    feat_spec, feats_cost = scale_feats_for_phase(build["feats"], pk)
    feats = dc.parse_feats(data, feat_spec)

    armor_tier = ARMOR_MAP[build["armor_tier"]]
    if no_armor:
        armor_tier = "sans"
    elif locked_heavy:
        armor_tier = "lourde"

    # Base stats .utc + points de niveau (+1 tous les 4 niveaux)
    scores = dict(comp["base_stats"])
    p_stat = build["primary_stat"]
    s_stat = secondary_stat_for(p_stat, comp)
    lvl_pts = level // 4
    scores[p_stat] += lvl_pts

    # Arme & mode
    w_main = WEAPON_MAP.get(build["weapon_main"], build["weapon_main"])
    w_off = WEAPON_MAP.get(build["weapon_off"], build["weapon_off"]) if build["weapon_off"] else None
    mode = MODE_MAP[build["posture"]]
    active = "none" if build["active"] in (None, "", "basic", "none") else build["active"]
    if active != "none" and feats.rank("actives", active) == 0:
        active = "none"
    w_obj = data.weapon_by_key[w_main]
    is_melee = not w_obj.ranged

    # Série exclusive compagnon (paliers Niv. 12/19 non-multi ou 17/23 classe de base)
    ex_s = resolve_exclusive_series(comp, build, split, armor_tier, is_melee, w_obj.family)
    feats_cost += ex_s["feat_cost"]

    # Preset nominal (pour valeurs de repli)
    top_cls = max(split.items(), key=lambda kv: kv[1])[0]
    preset = "gardien" if top_cls in ("SOL", "JGD", "DRC") else ("consulaire" if top_cls in ("JCN",) else "sentinelle")

    # PV/niveau pondérés par la répartition de classes
    vp_per_lvl = sum(CLASS_HD[c] * n for c, n in split.items()) / level + ex_s["vp_per_lvl"]
    if comp["utc"] == "p_hanharr":
        vp_per_lvl += 2.0  # Robustesse wookiee (+2 PV/niv)

    # CA de classe (Jedi ou Chance du voyou)
    class_ac = 0
    for c in split:
        if c in CLASS_AC_BY_PHASE:
            class_ac = max(class_ac, CLASS_AC_BY_PHASE[c][pk])

    # Équipement (SANS Cristal personnel de l'Exilé !)
    if not is_droid:
        # Le compagnon ne peut équiper que ce que son propre niveau autorise (level_req)
        saved_level = data.phases[pk]["level"]
        data.phases[pk]["level"] = level
        try:
            g = dc.equip_best_gear(
                data, pk, preset, armor_tier, p_stat, s_stat,
                is_melee=is_melee, is_saber=False, base_overrides=scores,
            )
        finally:
            data.phases[pk]["level"] = saved_level
        mods = dict(g["mods"])
        g_scores = dict(g["scores"])
        gear_ac = g["gear_ac"]
        gear_saves = g["gear_saves"]
        gear_save_vig = g.get("gear_save_vig", 0)
        gear_save_ref = g.get("gear_save_ref", 0)
        gear_save_vol = g.get("gear_save_vol", 0)
        gear_atk = g["gear_attack"]
        gear_melee_dmg = g["gear_melee_dmg"]
        gear_rd = g["gear_rd"]
        if no_armor:
            # Hanharr : 0 armure, mais Robustesse wookiee donne RD 2 native
            gear_rd = max(gear_rd, 2)
    else:
        # Droïdes : pas de slots organiques, bonus d'upgrades droïdes réalistes par phase
        droid_stat_bonus = {"early": 2, "mid": 4, "late": 6}[pk]
        scores[p_stat] += droid_stat_bonus
        scores["CON"] += droid_stat_bonus // 2
        mods = {k: (scores[k] - 10) // 2 for k in dc.STAT_KEYS}
        g_scores = dict(scores)
        # Blindages droïdes C3 (baseitems.2da 66/67/68)
        # dpr_check ajoute déjà la CA/RD de base du tier armor_tier ; on ajuste G0-T0 max(INT,DEX)
        gear_ac = {"early": 1, "mid": 2, "late": 3}[pk]  # stabilisateur/module droïde
        gear_saves = {"early": 1, "mid": 2, "late": 3}[pk]
        gear_save_vig = gear_save_ref = gear_save_vol = 0
        gear_atk = {"early": 1, "mid": 2, "late": 3}[pk]
        gear_melee_dmg = 0.0
        gear_rd = 0
        if comp["utc"] == "p_g0t0":
            # Réseau de l'Échange : CA sur max(INT, DEX)
            if mods["INT"] > mods["DEX"]:
                dex_cap = {"legere": 10, "moyenne": 5, "lourde": 1}.get(armor_tier, 10)
                eff_dex = min(mods["DEX"], dex_cap)
                eff_int = min(mods["INT"], dex_cap)
                gear_ac += max(0, eff_int - eff_dex)

    # Buffs Force autorisés par l'armure (jamais de Vitesse implicite si le build n'a pas Vitesse !)
    buff_spec = build_buff_spec(build.get("powers", []), pk, armor_tier, is_droid)
    buff_ranks, _ = dc.parse_buffs(data, buff_spec)
    speed_mode = "auto" if ("vitesse" in buff_ranks or "fureur" in buff_ranks) else "none"
    buffs = dc.resolve_buffs(data, buff_ranks, armor_tier, phase, speed_mode)
    for k in mods:
        mods[k] += buffs["mod_all"]
    mods["FOR"] += buffs["for_add"]
    mods["DEX"] += buffs.get("dex_add", 0)

    # Attaque bonus R3 (strictement non cumulable avec Vitesse/Stigmate)
    eff_speed_att = max(buffs["attacks"], ex_s["extra_att_non_speed"])

    # Intégration bonus statiques de la série exclusive + dons innés spéciaux
    gear_ac += ex_s["ac"]
    gear_atk += ex_s["atk"]
    gear_rd += ex_s["rd"]
    if is_melee:
        gear_melee_dmg += ex_s["dmg_per_hit"]
    # Bao-Dur : Bras cybernétique ajoute +INT aux dégâts des armes d'Impact
    if MOD_FEATS_ENABLED and comp["utc"] == "p_baodur" and w_obj.family == "impact":
        gear_melee_dmg += max(0, mods["INT"])

    # Mandalore : Don inné -> armes HC (mode double) utilisent FOR pour l'attaque et les dégâts
    eval_stats = dict(mods)
    if MOD_FEATS_ENABLED and comp["utc"] == "p_mand" and mode == "double":
        eval_stats["DEX"] = max(mods["DEX"], mods["FOR"])

    char = dc.Char(
        preset=preset,
        level=level,
        bab=level,
        stats=eval_stats,
        speed_attacks=eff_speed_att,
        vp_per_level=vp_per_lvl,
        class_ac=class_ac,
        armor_tier=armor_tier,
        buff_ac=max(buffs["speed_ac"], buffs["armor_ac"]),
        speed_ac=buffs["speed_ac"],
        armor_force_ac=buffs["armor_ac"],
        buff_rd=buffs["barrier_rd"],
        use_gear=True,
        gear_ac=gear_ac,
        gear_saves=gear_saves,
        gear_save_vig=gear_save_vig,
        gear_save_ref=gear_save_ref,
        gear_save_vol=gear_save_vol,
        gear_attack=gear_atk,
        gear_melee_dmg=gear_melee_dmg,
        gear_rd=gear_rd,
    )

    # Ignore RD de la série exclusive (ex: Mira Mandalorienne II, Disciple Explorateur II)
    en_eff = dc.Enemy(
        en.name, en.hp, en.defense, max(0, en.rd - ex_s["ignore_rd"]), en.fort_save,
        attack=en.attack, dmg_hit=en.dmg_hit, attacks=en.attacks,
        will_save=en.will_save, ref_save=en.ref_save,
    )

    cfg = dc.Config(w_main, w_off, mode, active)
    res = dc.evaluate(cfg, data, feats, char, pk, en_eff, "mod", 0, 0.0, squad=sq)

    # Ajustements post-évaluation (dégâts distance série exclusive, crit Servante, sournoise, survie)
    dpr = res["dpr"]
    n_att = max(1.0, res.get("attacks", 1.0))
    if not is_melee and ex_s["dmg_per_hit"] > 0:
        dpr += ex_s["dmg_per_hit"] * res["p_hit"] * n_att

    # La Servante : don inné +1 plage critique en mêlée (sans armure ou armure légère)
    if MOD_FEATS_ENABLED and comp["utc"] == "p_handmaiden" and is_melee and armor_tier in ("sans", "legere"):
        crit_extra = (res["p_hit"] * (1.0 / 20.0) * max(1.0, res.get("dmg_hit_net", 10.0)) * (w_obj.crit_mult - 1) * n_att)
        dpr += crit_extra

    boss_ttd = res["boss_ttd"]
    squad_ttd = res.get("squad_ttd", 0.0)

    # 1. Sournoise (Atton / HK-47 / Hanharr Terreur / Atton Pazaak) : 40% uptime
    sneak_dice = ex_s["sneak_dice"]
    if comp["utc"] == "p_atton":
        scd_lvls = split.get("SCD", 0)
        sneak_dice += min(10, (scd_lvls + 1) // 2)
    elif comp["utc"] == "p_hk47":
        sneak_dice += 1 if level < 11 else (2 if level < 17 else 3)
    if sneak_dice > 0:
        sneak_bonus_dpr = 0.40 * (sneak_dice * 3.5) * res["p_hit"] * n_att
        dpr_with_sneak = dpr + sneak_bonus_dpr
    else:
        dpr_with_sneak = dpr

    # 2. Survie : immunité % série exclusive + esquive mêlée Servante (+10%) + vol de vie + régén Mandalore (+4 PV/rd)
    hp_tot = res["player_hp"] + res["shield_hp"]
    heal_per_rd = (4.0 if comp["utc"] == "p_mand" else 0.0) + ex_s["lifesteal_per_hit"] * res["p_hit"] * n_att
    dodge_extra = 0.10 if (MOD_FEATS_ENABLED and comp["utc"] == "p_handmaiden" and is_melee) else 0.0
    if (ex_s["imm_pct"] > 0 or heal_per_rd > 0 or dodge_extra > 0) and boss_ttd > 0 and boss_ttd < 99:
        base_d = res.get("player_dodge", 0.0)
        dodge_factor = max(0.1, 1.0 - min(0.75, base_d + dodge_extra)) / max(0.1, 1.0 - base_d)
        inc_b = (hp_tot / boss_ttd) * (1.0 - ex_s["imm_pct"]) * dodge_factor
        boss_ttd = hp_tot / max(1.0, inc_b - heal_per_rd)
        if squad_ttd > 0 and squad_ttd < 99:
            inc_s = (hp_tot / squad_ttd) * (1.0 - ex_s["imm_pct"]) * dodge_factor
            squad_ttd = hp_tot / max(1.0, inc_s - heal_per_rd)

    ttk = en.hp / dpr_with_sneak if dpr_with_sneak > 0 else 99.0

    return {
        "id": build["id"],
        "companion": comp["name"],
        "comp_key": build["companion"],
        "mode": build["mode"],
        "split_str": "/".join(f"{c}{n}" for c, n in split.items()),
        "level": level,
        "pc_level": pc_level,
        "archetypes": build["archetypes"],
        "arch_str": "/".join(build["archetypes"][:2]),
        "armor": armor_tier,
        "feats_cost": feats_cost,
        "feats_budget": feats_budget,
        "attack": res["attack_main"],
        "p_hit": res["p_hit"],
        "dpr_raw": dpr,
        "dpr": dpr_with_sneak,
        "sneak_dice": sneak_dice,
        "ttp": ttk,
        "ac": res["player_ac"],
        "hp_sh": res["player_hp"] + res["shield_hp"],
        "ttl_boss": boss_ttd,
        "ttl_squad": squad_ttd,
        "ratio": boss_ttd / ttk if ttk > 0 else 0.0,
        "unknown_feats": feats.unknown,
        "mods": dict(mods),
        "scores": g_scores,
        "rd": res["player_rd"],
        "saves": (res["save_vig"], res["save_ref"], res["save_vol"]),
        "hp": res["player_hp"],
    }


def verdict_for(row: dict, exile_mean_dpr: float, exile_max_dpr: float, pk: str) -> str:
    pct = row["dpr"] / exile_mean_dpr if exile_mean_dpr > 0 else 0.0
    is_support_only = row["archetypes"][0] in ("SUP", "CC", "SKM")
    is_frontline = row["archetypes"][0] in ("TANK", "BRU", "DPS-M")
    flags: list[str] = []

    if row["dpr"] > exile_max_dpr:
        flags.append(">EXILÉ!")
    elif pct > 1.0:
        flags.append(">Moy.Ex")

    if row["feats_cost"] > row["feats_budget"] + 2:
        flags.append(f"Dons({row['feats_cost']}/{row['feats_budget']})")

    min_ttl = {"early": 4.5, "mid": 5.0, "late": 5.5}[pk]
    if row["ttl_boss"] < min_ttl and is_frontline:
        flags.append("FRAGILE")
    elif not is_support_only and pct < 0.45:
        flags.append("DPR_BAS")
    elif not flags:
        flags.append("OK (Util.)" if is_support_only else "OK")

    return " · ".join(flags)


def render_phase(data: dc.Data, catalog: dict, pk: str, md: bool, comp_filter: str | None) -> list[dict]:
    exile = compute_exile_benchmarks(data, pk)
    ex_mean = exile["_mean"]["dpr"]
    ex_max = exile["_mean"]["max_dpr"]
    ex_ttl = exile["_mean"]["ttl"]
    lvl = data.phases[pk]["level"]
    en = data.enemies[pk]

    rows: list[dict] = []
    for b in catalog["builds"]:
        if comp_filter and b["companion"] != comp_filter:
            continue
        comp = catalog["companions"][b["companion"]]
        r = evaluate_companion_build(data, comp, b, pk)
        r["pct_exile"] = (r["dpr"] / ex_mean) * 100.0 if ex_mean > 0 else 0.0
        r["verdict"] = verdict_for(r, ex_mean, ex_max, pk)
        rows.append(r)

    if md:
        print(f"\n## Phase {pk.upper()} — Niv. {lvl} (Boss {en['hp']} PV, CA {en['defense']}, RD {en['rd']})\n")
        print(f"> **Référence Exilé** : DPR moyen **`{ex_mean:.1f}`** (plafond `{ex_max:.1f}`) · TTL moyen **`{ex_ttl:.1f} r`** · Règle : compagnons `<= Exilé` en moyenne.\n")
        print("| Compagnon | Build | Mode | Niv. | Archétype | Dons | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc | TTL/TTP | Verdict |")
        print("| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")
        for r in rows:
            snk = "*" if r["sneak_dice"] > 0 else ""
            print(
                f"| {r['companion']} | `{r['id']}` | {r['mode']} (`{r['split_str']}`) | {r['level']} | {r['arch_str']} "
                f"| {r['feats_cost']}/{r['feats_budget']} | {r['attack']:+d} ({r['p_hit']*100:.0f}%) "
                f"| **{r['dpr']:.1f}**{snk} ({r['pct_exile']:.0f}%) | {r['ttp']:.1f}r | {r['ac']} | {r['hp_sh']:.0f} "
                f"| {r['ttl_boss']:.1f}r | {r['ttl_squad']:.1f}r | {r['ratio']:.2f}× | {r['verdict']} |"
            )
    else:
        print("\n" + "=" * 145)
        print(f" PHASE {pk.upper()} — Niv. {lvl} | Boss {en['hp']} PV / CA {en['defense']} / RD {en['rd']} | Réf. Exilé : DPR moy {ex_mean:.1f} (max {ex_max:.1f}), TTL moy {ex_ttl:.1f}r")
        print("=" * 145)
        print(f" {'Build':<32} | {'Split':<10} | {'Niv':>3} | {'Arch':<10} | {'Dons':>5} | {'Atq':>4} {'%':>3} | {'DPR':>6} {'%Ex':>4} | {'TTP':>5} | {'CA':>2} | {'PV+Sh':>5} | {'TTLb':>5} | {'TTLe':>5} | {'Rat':>5} | {'Verdict'}")
        print("-" * 145)
        for r in rows:
            print(
                f" {r['id']:<32} | {r['split_str']:<10} | {r['level']:>3d} | {r['arch_str']:<10} | {r['feats_cost']:>2}/{r['feats_budget']:<2} "
                f"| {r['attack']:>+4d} {r['p_hit']*100:>2.0f}% | {r['dpr']:>6.1f} {r['pct_exile']:>3.0f}% "
                f"| {r['ttp']:>4.1f}r | {r['ac']:>2d} | {r['hp_sh']:>5.0f} | {r['ttl_boss']:>4.1f}r | {r['ttl_squad']:>4.1f}r "
                f"| {r['ratio']:>4.2f}x | {r['verdict']}"
            )
    return rows


def render_mono_vs_multi(rows_late: list[dict], md: bool) -> None:
    convertibles = ("atton", "baodur", "handmaiden", "disciple", "mira")
    if md:
        print("\n## Comparatif direct Mono-classe vs Multiclassage (Late Niv. 26)\n")
        print("| Compagnon | Meilleur Mono (DPR / TTP / TTL) | Meilleur Multi (DPR / TTP / TTL) | Δ DPR | Δ TTL | Δ Dons dispo |")
        print("| :--- | :--- | :--- | :---: | :---: | :---: |")
    else:
        print("\n" + "=" * 125)
        print(" COMPARATIF DIRECT MONO-CLASSE vs MULTICLASSAGE (LATE NIV. 26)")
        print("=" * 125)

    for ck in convertibles:
        monos = [r for r in rows_late if r["comp_key"] == ck and r["mode"] == "mono"]
        multis = [r for r in rows_late if r["comp_key"] == ck and r["mode"] == "multi"]
        if not monos or not multis:
            continue
        bm = max(monos, key=lambda x: x["dpr"])
        bu = max(multis, key=lambda x: x["dpr"])
        ddpr = bu["dpr"] - bm["dpr"]
        dttl = bu["ttl_boss"] - bm["ttl_boss"]
        dfeat = bu["feats_budget"] - bm["feats_budget"]
        if md:
            print(
                f"| **{bm['companion']}** | `{bm['id']}` ({bm['dpr']:.1f} / {bm['ttp']:.1f}r / {bm['ttl_boss']:.1f}r) "
                f"| `{bu['id']}` ({bu['dpr']:.1f} / {bu['ttp']:.1f}r / {bu['ttl_boss']:.1f}r) "
                f"| {ddpr:+.1f} | {dttl:+.1f}r | {dfeat:+d} |"
            )
        else:
            print(
                f" {bm['companion']:<20} | Mono: {bm['id']:<28} ({bm['dpr']:5.1f} DPR, {bm['ttl_boss']:4.1f}r TTL) "
                f"| Multi: {bu['id']:<30} ({bu['dpr']:5.1f} DPR, {bu['ttl_boss']:4.1f}r TTL) | ΔDPR {ddpr:+5.1f} | ΔTTL {dttl:+4.1f}r"
            )


def render_archetype_summary(rows_late: list[dict], md: bool) -> None:
    archs = ["TANK", "BRU", "DPS-M", "DPS-D", "ASS", "CC", "SUP", "SKM"]
    if md:
        print("\n## Synthèse par Archétype RPG (Late Niv. 26 — Top 3 builds)\n")
        print("| Archétype | Top builds (DPR · %Exilé · TTL Boss · TTL/TTP) |")
        print("| :--- | :--- |")
    else:
        print("\n" + "=" * 125)
        print(" SYNTHÈSE PAR ARCHÉTYPE RPG (LATE NIV. 26)")
        print("=" * 125)

    for a in archs:
        cands = [r for r in rows_late if a in r["archetypes"]]
        if a == "TANK":
            cands.sort(key=lambda x: (x["ttl_boss"], x["ratio"]), reverse=True)
        else:
            cands.sort(key=lambda x: (x["dpr"], x["ttl_boss"]), reverse=True)
        top = cands[:3]
        desc = " · ".join(
            f"`{r['id']}` ({r['dpr']:.1f} DPR / {r['pct_exile']:.0f}%Ex / {r['ttl_boss']:.1f}r TTL)"
            for r in top
        )
        if md:
            print(f"| **{a}** | {desc} |")
        else:
            print(f" {a:<6} | {desc}")


def main() -> None:
    global XP_RATIO, JOIN_PC_LEVEL
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(description="Simulation comparative des 34 builds compagnons (Phase 2)")
    ap.add_argument("--phase", choices=("early", "mid", "late", "all"), default="late", help="Phase(s) à simuler")
    ap.add_argument("--companion", default=None, help="Filtrer sur une clé compagnon (ex: baodur)")
    ap.add_argument("--md", action="store_true", help="Sortie Markdown")
    ap.add_argument("--xp-ratio", type=float, default=XP_RATIO, help="Part de l'XP de l'Exilé gagnée par les compagnons (défaut 0,80 ; 1,0 = aucun retard)")
    ap.add_argument("--join-level", type=int, default=JOIN_PC_LEVEL, help="Niveau de l'Exilé à l'arrivée du compagnon (défaut 4)")
    args = ap.parse_args()

    XP_RATIO, JOIN_PC_LEVEL = args.xp_ratio, args.join_level

    data = dr.load_data()
    catalog = json.loads(BUILDS_JSON.read_text(encoding="utf-8"))
    phases = ["early", "mid", "late"] if args.phase == "all" else [args.phase]

    if args.md:
        print("# Rapport chiffré — Viabilité des Builds Compagnons (DPR / TTP / TTL)")
        print("\n> `*` = inclut l'apport moyen d'*Attaque sournoise* / *Protocole d'Assassinat* estimé à `40 %` d'uptime en combat de groupe (CC/fumigène).")
        print("> Les compagnons sont évalués **sans** le Cristal personnel de l'Exilé et sans bonus de prestige exclusifs PJ.")
        print(f"> **Écart de niveau** : ennemis calés sur le niveau de l'Exilé ; compagnons à `{XP_RATIO:.0%}` de l'XP de l'Exilé depuis son niveau `{JOIN_PC_LEVEL}` (colonne `Niv.` = niveau réel du compagnon : Early `{companion_level(8)}` / Mid `{companion_level(16)}` / Late `{companion_level(26)}`).")

    rows_late: list[dict] = []
    for pk in phases:
        rows = render_phase(data, catalog, pk, args.md, args.companion)
        if pk == "late":
            rows_late = rows

    if rows_late and not args.companion:
        render_mono_vs_multi(rows_late, args.md)
        render_archetype_summary(rows_late, args.md)


if __name__ == "__main__":
    main()
