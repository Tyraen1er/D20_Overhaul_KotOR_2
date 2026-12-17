#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KotOR 2 Overhaul — Audit comparatif des 3 actifs de combat.

Compare systématiquement les 3 actifs (Déluge de coups / Tir rapide, Attaque en
puissance / Décharge d'énergie, Coup critique / Tir de sniper) face à l'attaque
de base (none) sur l'ensemble des postures (Duel, Ambidextrie, Arme Lourde,
Haute Cadence), contextes (Armure lourde/légère, Stigmate, Bure + Vitesse) et
phases (early, mid, late), ainsi que leur sensibilité à la CA et la RD ennemies.

Détecte automatiquement :
  - les actifs dominants (> +25 % DPR devant le 2e actif) ;
  - les écarts aux minima du contrat pour la durée du boss et la survie sans soin.

Usage :
  .venv\\Scripts\\python.exe -X utf8 tools\\actives_audit.py
  .venv\\Scripts\\python.exe -X utf8 tools\\actives_audit.py --phase late --sensitivity
  .venv\\Scripts\\python.exe -X utf8 tools\\actives_audit.py --phase late --md
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dpr_check as dc  # noqa: E402
import dpr_review as dr  # noqa: E402

DOMINANCE_THRESHOLD_PCT = 25.0

# (label, mode, main_weapon, off_weapon, preset, armor, buffs_tpl, base_feats_tpl)
# {r} = rang de phase (1 early, 2 mid, 3 late)
SCENARIOS: list[tuple[str, str, str, str | None, str, str, str, str]] = [
    # --- MÊLÉE ARMURE LOURDE (0 Vitesse) ---
    ("Duel 1M | Sabre | Lourde (0 Vit)", "single", "lightsaber", None, "gardien", "lourde", "",
     "Duel {r},Spécialisation Arme Laser {r},Robustesse {r},Juggernaut {r}"),
    ("Duel 1M | Épée courte (18-20) | Lourde", "single", "short_sword", None, "gardien", "lourde", "",
     "Duel {r},Spécialisation Arme Traditionnelle {r},Robustesse {r},Juggernaut {r}"),
    ("Amb 2A | Sabre + Court | Lourde", "dual", "lightsaber", "short_saber", "gardien", "lourde", "",
     "Ambidextrie {r},Spécialisation Arme Laser {r},Robustesse {r},Juggernaut {r}"),
    ("2M | Vibro-épée (19-20/x2) | Lourde", "twohand", "vibrosword", None, "gardien", "lourde", "",
     "Maniement d'Arme Lourde {r},Spécialisation Arme à Résonance {r},Robustesse {r},Juggernaut {r}"),
    ("2M | Hache gam. (20/x3) | Lourde", "twohand", "battleaxe", None, "gardien", "lourde", "",
     "Maniement d'Arme Lourde {r},Spécialisation Arme Traditionnelle {r},Robustesse {r},Juggernaut {r}"),
    ("HC Double | Double sabre | Lourde", "double", "double_saber", None, "gardien", "lourde", "",
     "Maniement d'Arme haute cadence {r},Spécialisation Arme Laser {r},Robustesse {r},Juggernaut {r}"),
    ("HC Double | Lame wookiee (x3) | Lourde", "double", "warblade", None, "gardien", "lourde", "",
     "Maniement d'Arme haute cadence {r},Spécialisation Arme Traditionnelle {r},Robustesse {r},Juggernaut {r}"),

    # --- MÊLÉE ARMURE LOURDE + STIGMATE (+1 atq/rd en mid/late) ---
    ("Duel 1M | Sabre | Lourde+Stigmate", "single", "lightsaber", None, "gardien", "lourde", "Stigmate de Force {r}",
     "Duel {r},Spécialisation Arme Laser {r},Robustesse {r},Juggernaut {r}"),
    ("Amb 2A | Sabre+Court | Lourde+Stigmate", "dual", "lightsaber", "short_saber", "gardien", "lourde", "Stigmate de Force {r}",
     "Ambidextrie {r},Spécialisation Arme Laser {r},Robustesse {r},Juggernaut {r}"),
    ("2M | Hache gam. (x3) | Lourde+Stigmate", "twohand", "battleaxe", None, "gardien", "lourde", "Stigmate de Force {r}",
     "Maniement d'Arme Lourde {r},Spécialisation Arme Traditionnelle {r},Robustesse {r},Juggernaut {r}"),
    ("HC Double | Double sabre | Lourde+Stig", "double", "double_saber", None, "gardien", "lourde", "Stigmate de Force {r}",
     "Maniement d'Arme haute cadence {r},Spécialisation Arme Laser {r},Robustesse {r},Juggernaut {r}"),

    # --- MÊLÉE BURE + VITESSE + TALENT ---
    ("Duel 1M | Sabre | Bure+Vit+Tal", "single", "lightsaber", None, "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Duel {r},Spécialisation Arme Laser {r},Robustesse {r}"),
    ("Duel 1M | Épée courte | Bure+Vit+Tal", "single", "short_sword", None, "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Duel {r},Spécialisation Arme Traditionnelle {r},Robustesse {r}"),
    ("Amb 2A | Sabre+Court | Bure+Vit+Tal", "dual", "lightsaber", "short_saber", "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Ambidextrie {r},Spécialisation Arme Laser {r},Robustesse {r}"),
    ("2M | Vibro-épée | Bure+Vit+Tal", "twohand", "vibrosword", None, "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Maniement d'Arme Lourde {r},Spécialisation Arme à Résonance {r},Robustesse {r}"),
    ("2M | Hache gam. (x3) | Bure+Vit+Tal", "twohand", "battleaxe", None, "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Maniement d'Arme Lourde {r},Spécialisation Arme Traditionnelle {r},Robustesse {r}"),
    ("HC Double | Double sabre | Bure+Vit", "double", "double_saber", None, "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Maniement d'Arme haute cadence {r},Spécialisation Arme Laser {r},Robustesse {r}"),
    ("HC Double | Lame wookiee | Bure+Vit", "double", "warblade", None, "gardien", "sans",
     "Vitesse {r},Talent de Force {r},Armure de Force {r},Barrière {r}",
     "Maniement d'Arme haute cadence {r},Spécialisation Arme Traditionnelle {r},Robustesse {r}"),

    # --- DISTANCE (Sentinelle Légère vs Bure+Vit) ---
    ("Dist Duel | Pist. disr. | Légère", "single", "disruptor_pistol", None, "sentinelle", "legere", "",
     "Duel {r},Spécialisation de Tir Assassin {r},Robustesse {r},Esquive Ballistique {r}"),
    ("Dist Duel | Blaster lourd | Légère", "single", "heavy_blaster", None, "sentinelle", "legere", "",
     "Duel {r},Spécialisation de Tir Pénétrant {r},Robustesse {r},Esquive Ballistique {r}"),
    ("Dist Amb | 2×Pist. blaster | Légère", "dual", "blaster_pistol", "blaster_pistol", "sentinelle", "legere", "",
     "Ambidextrie {r},Spécialisation de Tir d'Assaut {r},Robustesse {r},Esquive Ballistique {r}"),
    ("Dist 2M | Fusil disr. | Légère", "twohand", "disruptor_rifle", None, "sentinelle", "legere", "",
     "Maniement d'Arme Lourde {r},Spécialisation de Tir Assassin {r},Robustesse {r},Esquive Ballistique {r}"),
    ("Dist 2M | Fusil blaster | Légère", "twohand", "blaster_rifle", None, "sentinelle", "legere", "",
     "Maniement d'Arme Lourde {r},Spécialisation de Tir Pénétrant {r},Robustesse {r},Esquive Ballistique {r}"),
    ("Dist HC | Blaster lourd rép. | Légère", "double", "heavy_repeating", None, "sentinelle", "legere", "",
     "Maniement d'Arme haute cadence {r},Spécialisation de Tir Pénétrant {r},Robustesse {r},Esquive Ballistique {r}"),
    ("Dist 2M | Fusil disr. | Bure+Vit", "twohand", "disruptor_rifle", None, "sentinelle", "sans",
     "Vitesse {r},Talent de Force {r}",
     "Maniement d'Arme Lourde {r},Spécialisation de Tir Assassin {r},Robustesse {r}"),
    ("Dist Amb | 2×Pist. blaster | Bure+Vit", "dual", "blaster_pistol", "blaster_pistol", "sentinelle", "sans",
     "Vitesse {r},Talent de Force {r}",
     "Ambidextrie {r},Spécialisation de Tir d'Assaut {r},Robustesse {r}"),
    ("Dist HC | Blaster lourd rép. | Bure+Vit", "double", "heavy_repeating", None, "sentinelle", "sans",
     "Vitesse {r},Talent de Force {r}",
     "Maniement d'Arme haute cadence {r},Spécialisation de Tir Pénétrant {r},Robustesse {r}"),
]

PHASE_RANK = {"early": 1, "mid": 2, "late": 3}
ACTIVE_NAMES = {"flurry": "Déluge", "power": "Puissance", "critstrike": "Critique"}


def eval_scenario(data: dc.Data, phase: str, scen: tuple, enemy: dc.Enemy | None = None) -> dict[str, dict]:
    _label, mode, wkey, offkey, preset, armor, buffs_tpl, feats_tpl = scen
    r = PHASE_RANK[phase]
    buffs = buffs_tpl.format(r=r)
    base_feats = feats_tpl.format(r=r)
    squad = data.raw["squad_enemies"][phase]
    en = enemy or dr.make_enemy(data, phase)
    out: dict[str, dict] = {}
    for ak, af in (
        ("none", ""),
        ("flurry", f"Déluge de coups {r}"),
        ("power", f"Attaque en puissance {r}"),
        ("critstrike", f"Coup critique {r}"),
    ):
        feats = dc.parse_feats(data, base_feats + (f",{af}" if af else ""))
        char = dr.setup_char(data, feats, phase, preset, dc.parse_armor(armor), buffs)
        cfg = dc.Config(wkey, offkey, mode, ak)
        out[ak] = dc.evaluate(cfg, data, feats, char, phase, en, "mod", 0, 0.0, squad=squad)
    return out


def run_phase(data: dc.Data, phase: str, md: bool = False) -> None:
    en = data.enemies[phase]
    lvl = data.phases[phase]["level"]
    wins = {"flurry": 0, "power": 0, "critstrike": 0}
    dom_alerts: list[str] = []
    ttk_alerts: list[str] = []

    if md:
        print(f"\n## {phase.upper()} (Niv. {lvl} — Boss {en['hp']} PV / CA {en['defense']} / RD {en['rd']})\n")
        print("| Scénario | Base | Déluge (TTD) | Puissance (TTD) | Critique (TTD) | Gagnant | Écart 1er/2e | Alerte |")
        print("| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |")
    else:
        print()
        print("=" * 136)
        print(f" AUDIT ACTIFS — {phase.upper()} (Niv. {lvl} — Boss {en['hp']} PV / CA {en['defense']} / RD {en['rd']})")
        print("=" * 136)
        print(f" {'Scénario':<40} | {'Base':>5} | {'Déluge':>6} {'(TTD)':>6} | {'Puiss.':>6} {'(TTD)':>6} | {'Crit.':>6} {'(TTD)':>6} | {'Gagnant':<9} | {'Écart':>6} | Alerte")
        print("-" * 136)

    for scen in SCENARIOS:
        res = eval_scenario(data, phase, scen)
        ranked = sorted(
            [(ak, res[ak]["dpr"], res[ak]["ttk"]) for ak in ("flurry", "power", "critstrike")],
            key=lambda x: x[1],
            reverse=True,
        )
        best_k, best_v, best_ttk = ranked[0]
        sec_k, sec_v, _ = ranked[1]
        wins[best_k] += 1
        pct = (best_v - sec_v) / sec_v * 100.0 if sec_v > 0 else 0.0
        flags: list[str] = []
        if pct >= DOMINANCE_THRESHOLD_PCT:
            flags.append(f"DOM>{DOMINANCE_THRESHOLD_PCT:.0f}%")
            dom_alerts.append(f"{scen[0]} : {ACTIVE_NAMES[best_k]} +{pct:.1f}% vs {ACTIVE_NAMES[sec_k]}")
        if best_ttk < dc.MIN_BOSS_ROUNDS:
            flags.append(f"TTK={best_ttk:.1f}<{dc.MIN_BOSS_ROUNDS}")
            ttk_alerts.append(f"{scen[0]} ({ACTIVE_NAMES[best_k]}) : DPR {best_v:.1f}, TTK {best_ttk:.1f} rds")
        best_ttd = res[best_k]["boss_ttd"]
        if best_ttd < dc.MIN_SURVIVAL_ROUNDS:
            flags.append(f"TTD={best_ttd:.1f}<{dc.MIN_SURVIVAL_ROUNDS}")
        flag_txt = " ; ".join(flags) if flags else "OK"

        if md:
            print(
                f"| {scen[0]} | {res['none']['dpr']:.1f} | {res['flurry']['dpr']:.1f} ({res['flurry']['boss_ttd']:.1f}) "
                f"| {res['power']['dpr']:.1f} ({res['power']['boss_ttd']:.1f}) "
                f"| {res['critstrike']['dpr']:.1f} ({res['critstrike']['boss_ttd']:.1f}) "
                f"| **{ACTIVE_NAMES[best_k]}** | +{pct:.1f}% | {flag_txt} |"
            )
        else:
            print(
                f" {scen[0]:<40} | {res['none']['dpr']:>5.1f} "
                f"| {res['flurry']['dpr']:>6.1f} ({res['flurry']['boss_ttd']:>4.1f}) "
                f"| {res['power']['dpr']:>6.1f} ({res['power']['boss_ttd']:>4.1f}) "
                f"| {res['critstrike']['dpr']:>6.1f} ({res['critstrike']['boss_ttd']:>4.1f}) "
                f"| {ACTIVE_NAMES[best_k]:<9} | +{pct:>4.1f}% | {flag_txt}"
            )

    summary = (
        f"Bilan {phase.upper()} ({len(SCENARIOS)} scénarios) : "
        f"Déluge={wins['flurry']} | Puissance={wins['power']} | Critique={wins['critstrike']} | "
        f"Dominances (>{DOMINANCE_THRESHOLD_PCT:.0f}%)={len(dom_alerts)} | TTK sous {dc.MIN_BOSS_ROUNDS}={len(ttk_alerts)}"
    )
    print(f"\n{summary}")
    if ttk_alerts:
        print(f"  [ALERTE CONTRAT TTK < {dc.MIN_BOSS_ROUNDS} rds]")
        for a in ttk_alerts:
            print(f"   - {a}")


def run_sensitivity(data: dc.Data) -> None:
    print("\n" + "=" * 120)
    print(" SENSIBILITÉ CA / RD EN LATE GAME (Niv. 26)")
    print("=" * 120)
    enemies = [
        ("Mob/Élite (CA 36, RD 4)", dc.Enemy("mob", 650, 36, 4, 36, 32, 25.0, 3, 32, 30)),
        ("Boss étalon (CA 44, RD 8)", dr.make_enemy(data, "late")),
        ("Haute RD / Bête (CA 40, RD 15)", dc.Enemy("beast", 650, 40, 15, 42, 39, 40.0, 3, 28, 32)),
        ("Haute CA (CA 52, RD 8)", dc.Enemy("highca", 650, 52, 8, 36, 39, 40.0, 3, 40, 42)),
    ]
    sample_idx = [11, 13, 15, 16, 2, 4]  # Bure Duel/Amb/2M/HC + Lourde Amb/2M
    for idx in sample_idx:
        scen = SCENARIOS[idx]
        print(f"\n  [{scen[0]}]")
        for ename, en in enemies:
            res = eval_scenario(data, "late", scen, enemy=en)
            best = max(("flurry", "power", "critstrike"), key=lambda k: res[k]["dpr"])
            print(
                f"    {ename:<32} | Déluge {res['flurry']['dpr']:>6.1f} ({res['flurry']['p_hit']*100:>2.0f}%) "
                f"| Puiss. {res['power']['dpr']:>6.1f} ({res['power']['p_hit']*100:>2.0f}%) "
                f"| Crit. {res['critstrike']['dpr']:>6.1f} ({res['critstrike']['p_hit']*100:>2.0f}%) -> {ACTIVE_NAMES[best]}"
            )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Audit comparatif des 3 actifs de combat")
    ap.add_argument("--phase", default="late", help="early, mid, late ou all (défaut : late)")
    ap.add_argument("--sensitivity", action="store_true", help="Afficher la matrice de sensibilité CA/RD en Late")
    ap.add_argument("--md", action="store_true", help="Sortie formatée en Markdown")
    args = ap.parse_args()

    data = dr.load_data()
    phases = ["early", "mid", "late"] if args.phase == "all" else [p.strip() for p in args.phase.split(",")]
    for ph in phases:
        if ph not in PHASE_RANK:
            raise SystemExit(f"Phase inconnue : {ph}")
        run_phase(data, ph, md=args.md)
    if args.sensitivity:
        run_sensitivity(data)


if __name__ == "__main__":
    main()
