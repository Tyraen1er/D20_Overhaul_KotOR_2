#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KotOR 2 Overhaul — Audit des classes de compagnons (focus Droïdes : T3-M4 / G0-T0 / HK-47).

Compare les classes droïdes (`Expert_Droid` / DRX, `Combat_Droid` / DRC) aux classes
organiques et Jedi sur les 5 axes demandés :
  1. Progression de classe (`classes.2da`, `featgain.2da`, `skills.2da`) : DV, BAB,
     points de compétence, compétences de classe, sauvegardes, budget de dons Niv. 30.
  2. Accès aux dons du mod (`feat.2da`) : Postures, 8 Spé d'armes, 6 Spé Carac,
     Armures, dons de classe auto (`drx_list` / `drc_list` / `*_granted`).
  3. Blindages & gadgets droïdes (`baseitems.2da`, `d_tool_*`, `d_shield_*`, `d_hk47_*`).
  4. Simulation combat & survie Late Game (Niv. 26) de T3-M4 (DRX) et HK-47 (DRC)
     vs Sentinelle distance (via `dpr_check.py`).

Usage :
  .venv\\Scripts\\python.exe -X utf8 tools\\companions_audit.py
  .venv\\Scripts\\python.exe -X utf8 tools\\companions_audit.py --md
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pykotor.extract.installation import Installation
from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.type import ResourceType

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dpr_check as dc  # noqa: E402
import dpr_review as dr  # noqa: E402
from paths import OVR_DIR  # noqa: E402

GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II")

# (classes.2da label, featgain col, feat.2da prefix, skills.2da col, display name)
CLASS_SPECS = [
    ("Jedi_Guardian",   "jgd_reg", "jgd", "jgd_class", "Gardien Jedi"),
    ("Jedi_Sentinel",   "jsn_reg", "jsn", "jsn_class", "Sentinelle Jedi"),
    ("Jedi_Consular",   "jcn_reg", "jcn", "jcn_class", "Consulaire Jedi"),
    ("Soldier",         "sol_reg", "sol", "sol_class", "Soldat (SOL)"),
    ("Scout",           "sct_reg", "sct", "sct_class", "Éclaireur (SCT)"),
    ("Scoundrel",       "scd_reg", "scd", "scd_class", "Voyou (SCD)"),
    ("Tech_Specialist", "tec_reg", "tec", "tec_class", "Technicien (TEC)"),
    ("Combat_Droid",    "drc_reg", "drc", "drc_class", "Droïde Combat (DRC — HK-47)"),
    ("Expert_Droid",    "drx_reg", "drx", "drx_class", "Droïde Expert (DRX — T3-M4/G0-T0)"),
]


def load_2da(inst: Installation, name: str):
    p = OVR_DIR / f"{name}.2da"
    if p.exists():
        return read_2da(p), "OVR"
    res = inst.resource(name, ResourceType.TwoDA)
    return (read_2da(res.data), "VAN") if res else (None, "MISS")


def audit_classes(inst: Installation, md: bool) -> None:
    cls, csrc = load_2da(inst, "classes")
    fg, fsrc = load_2da(inst, "featgain")
    sk, ssrc = load_2da(inst, "skills")

    cls_by_lbl = {r.get_string("label").lower().replace("_", ""): r for r in cls}
    fg_headers = set(fg.get_headers())
    sk_headers = set(sk.get_headers())

    if md:
        print(f"\n## 1. Comparatif des classes (`classes.2da` [{csrc}], `featgain.2da` [{fsrc}], `skills.2da` [{ssrc}])\n")
        print("| Classe | DV | BAB | Pts Comp/niv | Comp. de classe | Saves | Dons Niv. 1–30 |")
        print("| :--- | :---: | :---: | :---: | :---: | :--- | :---: |")
    else:
        print("=" * 124)
        print(f" 1. COMPARATIF DES CLASSES (classes.2da [{csrc}], featgain.2da [{fsrc}], skills.2da [{ssrc}])")
        print("=" * 124)
        print(f" {'Classe':<34} | {'DV':>3} | {'BAB':<9} | {'Comp/n':>6} | {'NbClsSk':>7} | {'Saves':<14} | {'Dons N30':>8}")
        print("-" * 124)

    for lbl, fg_col, _fp, sk_col, disp in CLASS_SPECS:
        r = cls_by_lbl.get(lbl.lower().replace("_", ""))
        if not r:
            # fallback partial match (e.g., DroidExpert / DroidCombat)
            for k, v in cls_by_lbl.items():
                if all(tok in k for tok in lbl.lower().split("_")):
                    r = v
                    break
        if not r:
            continue
        hd = r.get_string("hitdie")
        bab = r.get_string("attackbonustable")
        sp = r.get_string("skillpointbase")
        sv = r.get_string("savingthrowtable")
        # Count feats gained levels 1..30 (rows 0..29)
        feats_30 = 0
        if fg_col in fg_headers:
            for i in range(min(30, len(fg))):
                val = fg.get_row(i).get_string(fg_col)
                if val.isdigit():
                    feats_30 += int(val)
        # Count class skills
        n_sk = 0
        if sk_col in sk_headers:
            for row in sk:
                if row.get_string(sk_col) == "1":
                    n_sk += 1
        if md:
            print(f"| {disp} | d{hd} | `{bab}` | {sp} | {n_sk}/8 | `{sv}` | **{feats_30}** |")
        else:
            print(f" {disp:<34} | d{hd:<2} | {bab:<9} | {sp:>6} | {n_sk:>4}/8  | {sv:<14} | {feats_30:>8}")


def audit_droid_feats(inst: Installation, md: bool) -> None:
    ft, fsrc = load_2da(inst, "feat")
    print()
    if md:
        print(f"## 2. Accès aux dons du mod (`feat.2da` [{fsrc}]) — DRX (T3-M4/G0-T0) vs DRC (HK-47)\n")
    else:
        print("=" * 124)
        print(f" 2. ACCÈS AUX DONS DU MOD (feat.2da [{fsrc}]) — DRX (T3-M4 / G0-T0) vs DRC (HK-47)")
        print("=" * 124)

    # Check MOD_* feats and notable vanilla/droid feats
    groups = {
        "Postures (MOD_)": [],
        "Spé d'armes (MOD_SPEC_)": [],
        "Spé Carac (MOD_*)": [],
        "Armures (MOD_ARMOR_)": [],
        "Dons Droïdes / Auto": [],
    }
    for row in ft:
        lbl = row.get_string("label")
        drx_l = row.get_string("drx_list")
        drc_l = row.get_string("drc_list")
        drx_g = row.get_string("drx_granted")
        drc_g = row.get_string("drc_granted")
        min_atk = row.get_string("minattackbonus")
        if lbl.startswith(("MOD_DUEL", "MOD_AMBIDEXTRY", "MOD_HEAVY_WEAPON", "MOD_DOUBLE_WEAPON")):
            groups["Postures (MOD_)"].append((lbl, drx_l, drc_l, min_atk))
        elif lbl.startswith("MOD_SPEC_"):
            groups["Spé d'armes (MOD_SPEC_)"].append((lbl, drx_l, drc_l, min_atk))
        elif lbl.startswith(("MOD_GAMOR", "MOD_ECHANI", "MOD_KRAITH", "MOD_GAND", "MOD_MATUKAI", "MOD_NOMI")):
            groups["Spé Carac (MOD_*)"].append((lbl, drx_l, drc_l, min_atk))
        elif lbl.startswith("MOD_ARMOR_"):
            groups["Armures (MOD_ARMOR_)"].append((lbl, drx_l, drc_l, min_atk))
        elif any(k in lbl for k in ("DROID", "LOGIC_UPGRADE", "ASSASSIN_PROTOCOL", "SHIELD_BREAKER", "REPULSOR", "ELECTRICAL_STRIKE", "GRAVITONIC", "PRECISE_SHOT", "TOUGHNESS", "FLURRY", "RAPID_SHOT", "POWER_BLAST", "SNIPER_SHOT")):
            if not lbl.startswith("XXX"):
                groups["Dons Droïdes / Auto"].append((lbl, f"{drx_l}(g:{drx_g})", f"{drc_l}(g:{drc_g})", min_atk))

    def fmt_code(v: str) -> str:
        return {"0": "OK(0)", "1": "OK(1)", "3": "AUTO(3)", "4": "BLOQUÉ(4)"}.get(v, v)

    for gname, rows in groups.items():
        if not rows:
            continue
        print(f"\n  [{gname}] ({len(rows)} dons)")
        for lbl, xl, cl, ma in rows:
            if "(" not in xl:
                print(f"    {lbl:<32} | DRX: {fmt_code(xl):<10} | DRC: {fmt_code(cl):<10} | minBAB: {ma or '—'}")
            else:
                print(f"    {lbl:<32} | DRX: {xl:<14} | DRC: {cl:<14} | minBAB: {ma or '—'}")


def audit_droid_platings(inst: Installation) -> None:
    bi, bsrc = load_2da(inst, "baseitems")
    print("\n" + "=" * 124)
    print(f" 3. BLINDAGES DROÏDES vs ARMURES ORGANIQUES C3 (baseitems.2da [{bsrc}])")
    print("=" * 124)
    for bid in (66, 67, 68, 38, 39, 40, 41, 42, 43):
        r = bi.get_row(bid)
        lbl = r.get_string("label")
        ac = r.get_string("baseac")
        dex = r.get_string("dexbonus")
        print(f"  ID {bid:>2} | {lbl:<26} | CA base: {ac:<3} | DEX max: {dex:<4}")


def audit_droid_combat_sim() -> None:
    print("\n" + "=" * 124)
    print(" 4. SIMULATION COMBAT & SURVIE LATE GAME (Niv. 26 — Boss 650 PV / CA 44 / RD 8 / Atq +39 3×40)")
    print("=" * 124)
    data = dr.load_data()
    en = dr.make_enemy(data, "late")
    sq = data.raw["squad_enemies"]["late"]

    # Référence : Sentinelle distance Légère + Vitesse L2
    f_ref = dc.parse_feats(data, "Ambidextrie 3,Spécialisation de Tir d'Assaut 3,Décharge d'énergie 3,Robustesse 3,Esquive Ballistique 3")
    c_ref = dr.setup_char(data, f_ref, "late", "sentinelle", "legere", "Vitesse 2,Talent de Force 3")
    r_ref = dc.evaluate(dc.Config("blaster_pistol", "blaster_pistol", "dual", "power"), data, f_ref, c_ref, "late", en, "mod", 0, 0.0, squad=sq)

    # T3-M4 (DRX) : BAB 1.0 (CLS_ATK_1 = 26), d8 PV/niv (8), 0 Force, 0 Vitesse, 0 class_ac,
    # BLOQUÉ sur Actifs R2/R3 et Spé d'armes R3 dans feat.2da ! Blindage droïde lourd (CA 9+1, 0 RD native, 0 arbre armure).
    f_t3 = dc.parse_feats(data, "Ambidextrie 3,Spécialisation de Tir d'Assaut 2,Décharge d'énergie 1,Chasseur de prime Gand 3,Robustesse 3")
    c_t3 = dc.Char(
        preset="sentinelle", level=26, bab=26,
        stats={"FOR": 0, "DEX": 7, "CON": 4, "INT": 9, "SAG": 0, "CHA": 0},
        speed_attacks=0, vp_per_level=8, class_ac=0, armor_tier="lourde",
    )
    r_t3 = dc.evaluate(dc.Config("blaster_pistol", "blaster_pistol", "dual", "power"), data, f_t3, c_t3, "late", en, "mod", 0, 0.0, squad=sq)

    # T3-M4 sans Gand (build classique DEX seul, 2 pistolets, Tir rapide 1 seul autorisé!)
    f_t3_dex = dc.parse_feats(data, "Ambidextrie 3,Spécialisation de Tir d'Assaut 2,Tir rapide 1,Robustesse 3")
    r_t3_dex = dc.evaluate(dc.Config("blaster_pistol", "blaster_pistol", "dual", "flurry"), data, f_t3_dex, c_t3, "late", en, "mod", 0, 0.0, squad=sq)

    # HK-47 (DRC) : BAB 1.0 (26), d12 PV/niv (12), 0 Force, 0 Vitesse, 0 class_ac, accès R3 armes + actifs R3
    f_hk = dc.parse_feats(data, "Maniement d'Arme Lourde 3,Spécialisation de Tir Assassin 3,Coup critique 3,Robustesse 3")
    c_hk = dc.Char(
        preset="gardien", level=26, bab=26,
        stats={"FOR": 4, "DEX": 8, "CON": 4, "INT": 3, "SAG": 1, "CHA": 0},
        speed_attacks=0, vp_per_level=12, class_ac=0, armor_tier="lourde",
    )
    r_hk = dc.evaluate(dc.Config("disruptor_rifle", None, "twohand", "critstrike"), data, f_hk, c_hk, "late", en, "mod", 0, 0.0, squad=sq)

    print(f" {'Build (Late Niv. 26)':<44} | {'BAB':>3} | {'Atq':>4} | {'%':>4} | {'DPR':>6} | {'TTK':>5} | {'CA':>2} | {'PV+Sh':>5} | {'TTD':>5} | {'TTD/TTK'}")
    print("-" * 124)
    for name, ch, r in [
        ("REF: Sentinelle Amb 2×Pist (Lég+Vit2)", c_ref, r_ref),
        ("T3-M4 (DRX) Amb 2×Pist + Gand III (R1/R2!)", c_t3, r_t3),
        ("T3-M4 (DRX) Amb 2×Pist DEX (R1/R2!)", c_t3, r_t3_dex),
        ("HK-47 (DRC) 2M Fusil Disr. + Assassin III", c_hk, r_hk),
    ]:
        print(
            f" {name:<44} | {ch.bab:>3d} | {r['attack_main']:>+4d} | {r['p_hit']*100:>3.0f}% "
            f"| {r['dpr']:>6.1f} | {r['ttk']:>5.1f} | {r['player_ac']:>2d} | {r['player_hp']+r['shield_hp']:>5.0f} "
            f"| {r['boss_ttd']:>5.1f} | {r['boss_ttd']/r['ttk']:.2f}x"
        )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Audit des classes de compagnons & droïdes (T3-M4 / G0-T0 / HK-47)")
    ap.add_argument("--md", action="store_true", help="Sortie Markdown")
    args = ap.parse_args()

    inst = Installation(GAME)
    audit_classes(inst, args.md)
    audit_droid_feats(inst, args.md)
    audit_droid_platings(inst)
    audit_droid_combat_sim()


if __name__ == "__main__":
    main()
