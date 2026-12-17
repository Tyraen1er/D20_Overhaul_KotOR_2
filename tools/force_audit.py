#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KotOR 2 Overhaul — Audit d'équilibrage des pouvoirs de la Force.

Évalue les pouvoirs offensifs et de contrôle (DD, pénétration de Résistance à la
Force, DPR, TTK, autonomie en PF) contre les grandes familles d'ennemis du mod :
  - Boss étalon
  - Sith / Jedi obscur (SR 10 + 1,4×Niv, Volonté bonus, Esquive Totale Niv. 20+)
  - Mandalorien (0 SR, Volonté basse, armure lourde)
  - Bête apex (0 SR, Volonté très basse, Vigueur haute)
  - Élite standard (Set_3)

Modélise les dons d'Éveil de Force (Pouvoir Amplifié I–III : +15/+30/+50 % dég,
+2/+4/+6 PF ; Pouvoir Pénétrant I–III : +2/+4/+6 DD & pénétration SR).

Usage :
  .venv\\Scripts\\python.exe -X utf8 tools\\force_audit.py
  .venv\\Scripts\\python.exe -X utf8 tools\\force_audit.py --phase all
  .venv\\Scripts\\python.exe -X utf8 tools\\force_audit.py --phase late --md
  .venv\\Scripts\\python.exe -X utf8 tools\\force_audit.py --armor-tiers --phase late
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass

from dpr_check import MIN_BOSS_ROUNDS

# ---------------------------------------------------------------------------
# Utilitaires d20
# ---------------------------------------------------------------------------

def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def p_fail_save(dc: float, save_bonus: float) -> float:
    """Probabilité qu'une cible échoue un jet de sauvegarde (1 auto-échec, 20 auto-réussite)."""
    return clamp((dc - save_bonus - 1.0) / 20.0, 0.05, 0.95)


def p_pen_sr(caster_level: int, pen_bonus: int, sr: int) -> float:
    """Probabilité de franchir la Résistance à la Force (1d20 + Niv + Pénétrant >= SR)."""
    if sr <= 0:
        return 1.0
    needed = sr - (caster_level + pen_bonus)
    return clamp((21.0 - needed) / 20.0, 0.05, 0.95)


# ---------------------------------------------------------------------------
# Modèles de lanceurs, ennemis & pouvoirs (synchronisés sur Spé Pouvoirs.csv & ennemis_et_boss.md)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CasterProfile:
    name: str
    level: int
    wis_mod: int
    cha_mod: int
    fp_pool: int
    amp_rank: int       # Pouvoir Amplifié 0..3
    pen_rank: int       # Pouvoir Pénétrant 0..3
    prestige_dc: int = 0   # +2 DD (Cristal Maître Jedi / Seigneur Sith)
    body_dc: int = 0       # +2/+4/+6 DD (Corps de Force I–III sous armure)
    will_debuff: int = 0   # -4 Volonté cible (Bris de volonté — Spé Laser II/III)
    armor_tier: int = 0    # 0=Bure, 1=Légère, 2=Intermédiaire, 3=Lourde

    @property
    def dc_base(self) -> int:
        # KotOR 2 : DD = 5 + Niveau + Mod. SAG + Mod. CHA + Pénétrant (+2/+4/+6) + Cristal (+2) + Corps de Force
        return 5 + self.level + self.wis_mod + self.cha_mod + 2 * self.pen_rank + self.prestige_dc + self.body_dc

    @property
    def amp_mult(self) -> float:
        return {0: 1.0, 1: 1.15, 2: 1.30, 3: 1.50}[self.amp_rank]

    @property
    def amp_fp(self) -> int:
        return 2 * self.amp_rank


@dataclass(frozen=True)
class TargetProfile:
    name: str
    hp: int
    fort: int
    ref: int
    will: int
    sr: int = 0
    evasion: bool = False  # Esquive Totale : réussite AoE Réf -> 0 dégât, échec -> /2
    is_boss: bool = False


@dataclass(frozen=True)
class ForcePower:
    key: str
    name: str
    tier: int              # 1, 2, 3
    fp_cost: int
    save_type: str         # "fort" | "ref" | "will" | "none"
    avg_per_level: float   # 0 si contrôle pur
    aoe: bool
    save_effect: str       # "half" | "negate" | "none"
    is_control: bool = False
    dc_bonus: int = 0      # ex. Affliction +4, Peste +8
    max_dice_lvl: int = 0  # 0 = sans cap (ex. Foudre L2 cap 10)
    max_armor: int = 0     # 0=Bure, 1=Légère, 2=Intermédiaire, 3=Lourde (proposition dégradée)
    note: str = ""


POWERS_BY_PHASE: dict[str, list[ForcePower]] = {
    "early": [
        ForcePower("shock", "Choc (L1)", 1, 15, "ref", 3.5, False, "half", max_armor=2, note="1d6/Niv, Réf ½"),
        ForcePower("push", "Poussée de Force (L1)", 1, 15, "ref", 1.0, False, "half", True, max_armor=3, note="Niv dég + stun 3 s"),
        ForcePower("wound", "Blessure (L1)", 1, 15, "fort", 2.5, False, "half", max_armor=3, note="1d4/Niv, Vig ½"),
        ForcePower("fear", "Terreur (L1)", 1, 15, "will", 1.0, False, "negate", True, max_armor=3, note="DoT Niv/rd + -4 Atq, Vol"),
        ForcePower("stun", "Étourdissement (L1)", 1, 15, "fort", 0.0, False, "negate", True, max_armor=3, note="Stun 9 s Vig"),
        ForcePower("scream1", "Cri de Force (L1)", 1, 15, "will", 2.0, True, "half", True, max_armor=2, note="1d3/Niv cône + -2 caracs"),
        ForcePower("slow", "Lenteur (L1)", 1, 15, "fort", 0.5, False, "negate", True, max_armor=3, note="½ Niv/tick + -3 caracs"),
        ForcePower("throw1", "Lancer de sabre (L1)", 1, 15, "none", 2.5, False, "none", True, max_armor=3, note="1d4/Niv auto + Renversement"),
        ForcePower("stundroid", "Étourdissement droïde (L1)", 1, 10, "fort", 1.0, False, "half", True, max_armor=3, note="Niv dég + immo 12 s"),
    ],
    "mid": [
        ForcePower("lightning2", "Foudre (L2)", 2, 30, "ref", 3.5, True, "half", max_dice_lvl=10, max_armor=1, note="1d6/Niv (cap 10d6) cône, Réf ½"),
        ForcePower("whirlwind", "Tourbillon de Force (L2)", 2, 25, "ref", 2.0, False, "half", True, max_armor=2, note="Immo 12 s + 2×Niv, Réf ½"),
        ForcePower("choke", "Étouffement (L2)", 2, 30, "fort", 3.5, False, "half", True, max_armor=3, note="1d6/Niv + stun 6 s, Vig ½"),
        ForcePower("horror", "Horreur (L2)", 2, 25, "will", 1.0, True, "negate", True, max_armor=2, note="DoT Niv/rd + -6 Atq (5 m)"),
        ForcePower("stasis", "Stase (L2)", 2, 30, "fort", 0.0, False, "negate", True, max_armor=2, note="Stase 12 s Vig"),
        ForcePower("scream2", "Cri amélioré (L2)", 2, 25, "will", 2.5, True, "half", True, max_armor=1, note="1d4/Niv cône + -4 caracs"),
        ForcePower("affliction", "Affliction (L2)", 2, 25, "fort", 0.5, False, "negate", True, dc_bonus=4, max_armor=2, note="½ Niv/tick + -6 caracs (DD+4)"),
        ForcePower("drain1", "Absorption de vie (L1)", 1, 20, "fort", 2.0, False, "half", max_armor=0, note="1d3/Niv + 100 % soin"),
        ForcePower("throw2", "Lancer de sabre amél. (L2)", 2, 30, "none", 2.5, True, "none", max_armor=3, note="1d4/Niv auto 3 cibles, ignore RD"),
    ],
    "late": [
        ForcePower("storm", "Tempête de Force (L3)", 3, 50, "ref", 3.5, True, "half", max_armor=0, note="1d6/Niv sans cap, Réf ½"),
        ForcePower("kill", "Mise à mort (L3)", 3, 45, "fort", 4.5, False, "half", True, max_armor=0, note="1d8/Niv sans cap + stun 6 s, Vig ½"),
        ForcePower("wave", "Vague de Force (L3)", 3, 40, "ref", 2.0, True, "half", True, max_armor=2, note="Tourbillon AoE 6 m (2×Niv), Réf ½"),
        ForcePower("crush", "Écrasement de Force (Ultime)", 3, 60, "fort", 4.5, False, "half", True, max_armor=1, note="1d8/Niv purs + immo, Vig ½"),
        ForcePower("insanity", "Insanité (L3)", 3, 45, "will", 1.0, True, "negate", True, max_armor=1, note="DoT Niv/rd + -8 Atq (10 m), Vol"),
        ForcePower("stasis_field", "Champ de stase (L3)", 3, 50, "fort", 0.0, True, "negate", True, max_armor=0, note="36 s DD -3/rd, Vig"),
        ForcePower("destroy_droid", "Destruction de droïde (L3)", 3, 35, "fort", 3.5, True, "half", True, max_armor=2, note="1d6/Niv vs droïdes, Vig ½"),
        ForcePower("scream3", "Cri de maître (L3)", 3, 40, "will", 2.5, True, "half", True, max_armor=1, note="1d4/Niv sans cap cône + -6 caracs"),
        ForcePower("plague", "Peste (L3)", 3, 35, "fort", 0.5, False, "negate", True, dc_bonus=8, max_armor=2, note="½ Niv/tick + -9 caracs (DD+8)"),
        ForcePower("feast", "Festin de mort (L3)", 3, 55, "fort", 2.0, True, "half", max_armor=0, note="1d3/Niv AoE + soin & PV temp."),
        ForcePower("throw2", "Lancer de sabre amél. (L2)", 2, 30, "none", 2.5, True, "none", max_armor=3, note="1d4/Niv auto 3 cibles, ignore RD"),
    ],
}

# Pouvoirs accessibles en Armure Lourde / Intermédiaire selon la proposition de dégradé (incluant fallback PF L3)
ARMOR_TIER_POWERS: list[ForcePower] = [
    ForcePower("throw2", "Lancer de sabre L2 [Lourde]", 2, 30, "none", 2.5, True, "none", max_armor=3),
    ForcePower("push1", "Poussée L1 [Lourde, fb 40 PF]", 1, 40, "ref", 1.0, False, "half", True, max_armor=3),
    ForcePower("fear1", "Terreur L1 [Lourde, fb 45 PF]", 1, 45, "will", 1.0, False, "negate", True, max_armor=3),
    ForcePower("wound1", "Blessure L1 [Lourde, fb 45 PF]", 1, 45, "fort", 2.5, False, "half", max_armor=3),
    ForcePower("choke2", "Étouffement L2 [Lourde, fb 45 PF]", 2, 45, "fort", 3.5, False, "half", True, max_armor=3),
    ForcePower("stun1", "Étourdissement L1 [Lourde, fb 50]", 1, 50, "fort", 0.0, False, "negate", True, max_armor=3),
    ForcePower("slow1", "Lenteur L1 [Lourde, fb 35 PF]", 1, 35, "fort", 0.5, False, "negate", True, max_armor=3),
    ForcePower("shock1", "Choc L1 [Interm., fb 50 PF]", 1, 50, "ref", 3.5, False, "half", max_armor=2),
    ForcePower("scream1", "Cri L1 [Interm., fb 40 PF]", 1, 40, "will", 2.0, True, "half", True, max_armor=2),
    ForcePower("horror2", "Horreur L2 [Interm., fb 45 PF]", 2, 45, "will", 1.0, True, "negate", True, max_armor=2),
    ForcePower("stasis2", "Stase L2 [Interm., fb 50 PF]", 2, 50, "fort", 0.0, False, "negate", True, max_armor=2),
]


def make_casters(phase: str) -> list[CasterProfile]:
    if phase == "early":
        return [
            CasterProfile("Consulaire (Niv. 8, Éveil R1)", 8, 5, 3, 140, amp_rank=1, pen_rank=1),
            CasterProfile("Sentinelle hybride (Niv. 8)", 8, 2, 1, 90, amp_rank=0, pen_rank=0),
        ]
    if phase == "mid":
        return [
            CasterProfile("Consulaire (Niv. 16, Éveil R2)", 16, 7, 5, 290, amp_rank=2, pen_rank=2),
            CasterProfile("Sentinelle hybride (Niv. 16)", 16, 4, 2, 190, amp_rank=1, pen_rank=0),
        ]
    return [
        CasterProfile("Consulaire / Maître (Niv. 26, Éveil R3)", 26, 11, 7, 500, amp_rank=3, pen_rank=3, prestige_dc=2),
        CasterProfile("Sentinelle / Hybride (Niv. 26, Éveil R1)", 26, 6, 3, 300, amp_rank=1, pen_rank=1),
    ]


def make_targets(phase: str) -> list[TargetProfile]:
    lvl = {"early": 8, "mid": 16, "late": 26}[phase]
    hp_boss = {"early": 120, "mid": 400, "late": 650}[phase]
    hp_elite = {"early": 70, "mid": 180, "late": 310}[phase]
    # Autobalance Set_5 (savemult 1.05) & Set_3 (savemult 1.00)
    b_fort = int(9 + math.floor(lvl * 1.05) + 2)
    b_ref = int(8 + math.floor(lvl * 1.05))
    b_will = int(9 + math.floor(lvl * 1.05) + 1)
    e_save = int(7 + lvl)
    sith_sr = int(10 + round(1.40 * lvl))
    sith_will_bonus = min(6, int(1 + 0.20 * lvl))
    return [
        TargetProfile("Boss étalon", hp_boss, b_fort, b_ref, b_will, is_boss=True),
        TargetProfile("Boss Sith (SR + Vol + Esq.Tot)", hp_boss, b_fort, b_ref, b_will + sith_will_bonus,
                      sr=sith_sr, evasion=(lvl >= 20), is_boss=True),
        TargetProfile("Élite Mandalorien (0 SR)", hp_elite, e_save + 2, e_save, e_save - 3, sr=0, evasion=False),
        TargetProfile("Bête apex (Vig+, Vol-)", hp_elite, e_save + 5, e_save, e_save - 6, sr=0, evasion=False),
    ]


def eval_power(caster: CasterProfile, target: TargetProfile, power: ForcePower) -> dict:
    dc = caster.dc_base + power.dc_bonus
    eff_lvl = min(caster.level, power.max_dice_lvl) if power.max_dice_lvl > 0 else caster.level
    p_sr = 1.0 if power.save_type == "none" else p_pen_sr(caster.level, 2 * caster.pen_rank, target.sr)
    if power.save_type == "none":
        p_fail = 1.0
    else:
        save_val = {"fort": target.fort, "ref": target.ref, "will": target.will - caster.will_debuff}[power.save_type]
        p_fail = p_fail_save(dc, save_val)
    p_eff_fail = p_sr * p_fail

    raw_dmg = power.avg_per_level * eff_lvl * (caster.amp_mult if power.avg_per_level > 0 else 1.0)
    if power.avg_per_level > 0:
        if power.save_effect == "none":
            dmg_fail = raw_dmg
            dmg_succ = raw_dmg
        elif power.aoe and power.save_type == "ref" and target.evasion:
            # Esquive Totale : échec -> /2, réussite -> 0
            dmg_fail = raw_dmg * 0.5
            dmg_succ = 0.0
        elif power.save_effect == "half":
            dmg_fail = raw_dmg
            dmg_succ = raw_dmg * 0.5
        else:
            dmg_fail = raw_dmg
            dmg_succ = 0.0
        dpr = p_sr * (p_fail * dmg_fail + (1.0 - p_fail) * dmg_succ)
    else:
        dpr = 0.0

    fp_total = power.fp_cost + (caster.amp_fp if power.avg_per_level > 0 else 0)
    casts = caster.fp_pool // fp_total if fp_total > 0 else 999
    ttk = target.hp / dpr if dpr > 0 else float("inf")
    return {
        "dc": dc,
        "p_sr": p_sr,
        "p_fail": p_fail,
        "p_eff_fail": p_eff_fail,
        "dpr": dpr,
        "ttk": ttk,
        "fp_cost": fp_total,
        "casts": casts,
        "can_kill_pool": (casts >= math.ceil(ttk)) if dpr > 0 else True,
    }


def make_armor_casters(phase: str) -> list[CasterProfile]:
    if phase == "early":
        return [
            CasterProfile("Gardien Lourde (N8, Corps I + Bris Vol)", 8, 1, 1, 70, amp_rank=0, pen_rank=0, body_dc=2, will_debuff=4, armor_tier=3),
            CasterProfile("Sentinelle Interm. (N8, Corps I)", 8, 2, 1, 90, amp_rank=0, pen_rank=0, body_dc=2, armor_tier=2),
        ]
    if phase == "mid":
        return [
            CasterProfile("Gardien Lourde (N16, Corps II + Bris Vol)", 16, 2, 2, 140, amp_rank=1, pen_rank=1, body_dc=4, will_debuff=4, armor_tier=3),
            CasterProfile("Sentinelle Interm. (N16, Corps II)", 16, 4, 2, 190, amp_rank=1, pen_rank=1, body_dc=4, armor_tier=2),
        ]
    return [
        CasterProfile("Gardien / Maître Armes Lourde (N26, Corps III + Bris Vol)", 26, 3, 3, 200, amp_rank=1, pen_rank=1, body_dc=6, will_debuff=4, armor_tier=3),
        CasterProfile("Sentinelle Interm. (N26, Corps III + Éveil R1)", 26, 6, 3, 300, amp_rank=1, pen_rank=1, body_dc=6, armor_tier=2),
    ]


def run_armor_tiers(phase: str, md: bool = False) -> None:
    casters = make_armor_casters(phase)
    targets = make_targets(phase)
    lvl = {"early": 8, "mid": 16, "late": 26}[phase]

    for caster in casters:
        powers = [p for p in ARMOR_TIER_POWERS if p.max_armor >= caster.armor_tier]
        if md:
            print(f"\n## DÉGRADÉ ARMURES {phase.upper()} — {caster.name} (DD {caster.dc_base} | {caster.fp_pool} PF)\n")
            print("| Pouvoir (PF / Lancers) | Cible | Pén. SR | Échec Save | DPR | TTK | Réserve OK ? |")
            print("| :--- | :--- | :---: | :---: | :---: | :---: | :---: |")
        else:
            print()
            print("=" * 120)
            print(f" FORCE AUDIT DÉGRADÉ ARMURES — {phase.upper()} (Niv. {lvl}) | {caster.name} | DD {caster.dc_base} | {caster.fp_pool} PF")
            print("=" * 120)
            print(f" {'Pouvoir':<34} | {'PF (nb)':>9} | {'Cible':<30} | {'SR':>4} | {'Fail':>4} | {'DPR':>6} | {'TTK':>5} | PF OK")
            print("-" * 120)

        for pw in powers:
            for tgt in targets:
                r = eval_power(caster, tgt, pw)
                ttk_s = "  —" if r["ttk"] == float("inf") else f"{r['ttk']:>5.1f}"
                pf_ok = "OUI" if r["can_kill_pool"] else "NON (OOM)"
                threshold = MIN_BOSS_ROUNDS if tgt.is_boss else 4
                flag = f" [<{threshold}!]" if r["ttk"] < threshold else ""
                if md:
                    print(
                        f"| {pw.name} ({r['fp_cost']} PF / {r['casts']}×) | {tgt.name} "
                        f"| {r['p_sr']*100:.0f}% | {r['p_fail']*100:.0f}% | {r['dpr']:.1f} | {ttk_s.strip()}{flag} | {pf_ok} |"
                    )
                else:
                    print(
                        f" {pw.name:<34} | {r['fp_cost']:>3} ({r['casts']:>2}x) | {tgt.name:<30} "
                        f"| {r['p_sr']*100:>3.0f}% | {r['p_fail']*100:>3.0f}% | {r['dpr']:>6.1f} | {ttk_s} | {pf_ok}{flag}"
                    )


def run_phase(phase: str, md: bool = False) -> None:
    casters = make_casters(phase)
    targets = make_targets(phase)
    powers = POWERS_BY_PHASE[phase]
    lvl = {"early": 8, "mid": 16, "late": 26}[phase]

    for caster in casters:
        if md:
            print(f"\n## {phase.upper()} — {caster.name} (DD {caster.dc_base} | Réserve {caster.fp_pool} PF | Amp ×{caster.amp_mult:.2f})\n")
            print("| Pouvoir (PF / Lancers) | Cible | Pén. SR | Échec Save | DPR | TTK | Réserve OK ? |")
            print("| :--- | :--- | :---: | :---: | :---: | :---: | :---: |")
        else:
            print()
            print("=" * 116)
            print(f" FORCE AUDIT — {phase.upper()} (Niv. {lvl}) | {caster.name} | DD {caster.dc_base} | {caster.fp_pool} PF | Amp ×{caster.amp_mult:.2f}")
            print("=" * 116)
            print(f" {'Pouvoir':<30} | {'PF (nb)':>9} | {'Cible':<30} | {'SR':>4} | {'Fail':>4} | {'DPR':>6} | {'TTK':>5} | PF OK")
            print("-" * 116)

        for pw in powers:
            for tgt in targets:
                r = eval_power(caster, tgt, pw)
                ttk_s = "  —" if r["ttk"] == float("inf") else f"{r['ttk']:>5.1f}"
                pf_ok = "OUI" if r["can_kill_pool"] else "NON (OOM)"
                threshold = MIN_BOSS_ROUNDS if tgt.is_boss else 4
                flag = f" [<{threshold}!]" if r["ttk"] < threshold else ""
                if md:
                    print(
                        f"| {pw.name} ({r['fp_cost']} PF / {r['casts']}×) | {tgt.name} "
                        f"| {r['p_sr']*100:.0f}% | {r['p_fail']*100:.0f}% | {r['dpr']:.1f} | {ttk_s.strip()}{flag} | {pf_ok} |"
                    )
                else:
                    print(
                        f" {pw.name:<30} | {r['fp_cost']:>3} ({r['casts']:>2}x) | {tgt.name:<30} "
                        f"| {r['p_sr']*100:>3.0f}% | {r['p_fail']*100:>3.0f}% | {r['dpr']:>6.1f} | {ttk_s} | {pf_ok}{flag}"
                    )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Audit d'équilibrage des pouvoirs de la Force (DD, SR, DPR, PF)")
    ap.add_argument("--phase", default="late", help="early, mid, late ou all (défaut : late)")
    ap.add_argument("--armor-tiers", action="store_true", help="Simule les profils Armure Lourde / Intermédiaire avec le dégradé L1/L2 + fallback")
    ap.add_argument("--md", action="store_true", help="Sortie formatée en Markdown")
    args = ap.parse_args()

    phases = ["early", "mid", "late"] if args.phase == "all" else [p.strip() for p in args.phase.split(",")]
    for ph in phases:
        if ph not in POWERS_BY_PHASE:
            raise SystemExit(f"Phase inconnue : {ph}")
        if args.armor_tiers:
            run_armor_tiers(ph, md=args.md)
        else:
            run_phase(ph, md=args.md)


if __name__ == "__main__":
    main()
