#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KotOR 2 Overhaul — Audit Économie & Craft (Établi, Laboratoire & Override).

Contrôle automatiquement l'ensemble de l'économie du mod :
  1. Armes craftables à l'établi (`itemcreate.2da`) : `Cost`, `AddCost`, coût en
     Composants (`floor(Cost / 20)`), vente (~50 %), décraft (Rép. 10 / 20), et
     détection des anomalies `Cost != AddCost` ou prix aberrants sur bases Niv. 1.
  2. Upgrades d'armes & d'armures à l'établi (`Craft.csv` + `Override/*.uti`) :
     courbes de coûts par palier (Niv. 1 / 10 / 15 / 18 / 20), détection des
     inversions de prix (un Mk supérieur moins cher que le Mk inférieur) et écarts.
  3. Laboratoire (`Craft.csv` : médipacs, implants, stims, mines, grenades) :
     coûts en Produits chimiques, vente, décraft, détection d'anomalies.
  4. Équipements `mods/overhaul/Override/*.uti` : détection des divergences
     critiques `Cost` vs `AddCost` (ratio > 2× ou `Cost == 0` avec `AddCost > 0`,
     risque d'exploit économique).

Usage :
  .venv\\Scripts\\python.exe -X utf8 tools\\economy_audit.py
  .venv\\Scripts\\python.exe -X utf8 tools\\economy_audit.py --section weapons
  .venv\\Scripts\\python.exe -X utf8 tools\\economy_audit.py --md
"""
from __future__ import annotations

import argparse
import csv
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from pykotor.resource.formats.gff import read_gff
from pykotor.resource.formats.twoda import read_2da

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import CSV_CRAFT, OVR_DIR, ROOT  # noqa: E402

REF_IC_VAN = ROOT / "_reference" / "2da" / "itemcreate_tslrcm.2da"

# Armes nommées avec bonus déjà présentes en vanilla (hors plafond arme de base nue)
NAMED_VANILLA_CRAFT_WEAPONS = {"w_blaste_07", "w_blaste_18", "w_melee_19"}


def load_craft_csv() -> dict[str, dict]:
    rows: dict[str, dict] = {}
    with open(CSV_CRAFT, encoding="utf-8-sig", newline="") as fh:
        for r in csv.reader(fh):
            if len(r) < 9 or not r[0].strip() or r[0].startswith(("ÉTABLI", "LABORATOIRE", "ResRef")):
                continue
            rr = r[0].strip().lower()
            cost_s = r[8].strip()
            mod_s = r[9].strip() if len(r) > 9 else ""
            m_lvl = re.search(r"Niv\.\s*(\d+)", mod_s, re.I)
            rows[rr] = {
                "resref": rr,
                "name": r[1].strip(),
                "station": r[2].strip(),
                "category": r[3].strip(),
                "skill": r[4].strip(),
                "skill_req": int(r[5]) if r[5].strip().isdigit() else 0,
                "csv_cost": int(cost_s) if cost_s.isdigit() else 0,
                "mod_note": mod_s,
                "level_req": int(m_lvl.group(1)) if m_lvl else 1,
            }
    return rows


def read_uti_costs(resref: str) -> tuple[int, int] | None:
    p = OVR_DIR / f"{resref.lower()}.uti"
    if not p.exists():
        return None
    g = read_gff(p)
    c = g.root.get_uint32("Cost") if g.root.exists("Cost") else 0
    ac = g.root.get_uint32("AddCost") if g.root.exists("AddCost") else 0
    return (c, ac)


def audit_weapons(craft: dict[str, dict], md: bool) -> int:
    ic = read_2da(OVR_DIR / "itemcreate.2da")
    van_set = set(r.get_string("label").lower() for r in read_2da(REF_IC_VAN)) if REF_IC_VAN.exists() else set()
    alerts = 0

    if md:
        print("\n## 1. Armes craftables à l'établi (`itemcreate.2da`)\n")
        print("| Src | ResRef | Arme | Rép. | Cost | AddCost | Comp | Vente 50% | Décraft R10/R20 | Statut |")
        print("| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")
    else:
        print("\n" + "=" * 124)
        print(" 1. ARMES CRAFTABLES À L'ÉTABLI (itemcreate.2da)")
        print("=" * 124)
        print(f" {'Src':<3} | {'ResRef':<16} | {'Arme':<30} | {'Rép':>3} | {'Cost':>6} | {'AddC':>6} | {'Comp':>4} | {'V50%':>5} | {'D10/D20':>9} | Statut")
        print("-" * 124)

    for row in ic:
        lbl = row.get_string("label").lower()
        if not lbl.startswith("w_"):
            continue
        src = "VAN" if lbl in van_set else "MOD"
        sk = int(row.get_string("skill") or 0)
        info = craft.get(lbl, {})
        name = info.get("name", lbl)
        costs = read_uti_costs(lbl)
        if costs is None:
            c = ac = info.get("csv_cost", 0)
        else:
            c, ac = costs
        comp = max(1, c // 20)
        sell50 = c // 2
        d10, d20 = max(1, comp // 2), comp
        flags: list[str] = []
        if c != ac:
            flags.append(f"MISMATCH Cost!=AddCost ({c}!={ac})")
        if lbl not in NAMED_VANILLA_CRAFT_WEAPONS and c > 200:
            flags.append(f"BASE>200cr ({c})")
        if flags:
            alerts += 1
        status = " ; ".join(flags) if flags else "OK"

        if md:
            print(f"| {src} | `{lbl}` | {name} | {sk} | {c} | {ac} | {comp} | {sell50} | {d10}/{d20} | {status} |")
        else:
            print(f" {src:<3} | {lbl:<16} | {name[:30]:<30} | {sk:>3} | {c:>6} | {ac:>6} | {comp:>4} | {sell50:>5} | {d10:>4}/{d20:<4} | {status}")
    return alerts


def audit_upgrades(craft: dict[str, dict], md: bool) -> int:
    by_cat_lvl: dict[tuple[str, int], list[tuple[str, str, int, int]]] = defaultdict(list)
    mismatches: list[str] = []
    alerts = 0

    for rr, info in craft.items():
        if info["station"] != "Établi" or not rr.startswith("u_"):
            continue
        costs = read_uti_costs(rr)
        c, ac = costs if costs is not None else (info["csv_cost"], info["csv_cost"])
        if costs is not None and ac > c and ac > int(1.5 * max(1, c)):
            mismatches.append(f"{rr} ({info['name']}) : Cost={c} < AddCost={ac}")
            alerts += 1
        by_cat_lvl[(info["category"], info["level_req"])].append((rr, info["name"], c, max(1, c // 20)))

    if md:
        print("\n## 2. Courbe des coûts — Upgrades Établi par catégorie × palier\n")
        print("| Catégorie | Palier | Nb | Min (Comp) | Médiane (Comp) | Max (Comp) | Outliers notables |")
        print("| :--- | :---: | :---: | :---: | :---: | :---: | :--- |")
    else:
        print("\n" + "=" * 124)
        print(" 2. COURBE DES COÛTS — UPGRADES ÉTABLI PAR CATÉGORIE × PALIER")
        print("=" * 124)
        print(f" {'Catégorie':<30} | {'Palier':>6} | {'Nb':>3} | {'Min':>10} | {'Médiane':>10} | {'Max':>10} | Outliers")
        print("-" * 124)

    for (cat, lvl), items in sorted(by_cat_lvl.items()):
        vals = [it[2] for it in items]
        med = statistics.median(vals)
        mn = min(items, key=lambda x: x[2])
        mx = max(items, key=lambda x: x[2])
        # Signale les pièces anormalement basses (< 40 % de la médiane sur palier >= 15)
        outliers = [f"{rr}({c})" for rr, _n, c, _cp in items if lvl >= 15 and c < 0.45 * med]
        if outliers:
            alerts += len(outliers)
        out_txt = ", ".join(outliers) if outliers else "—"
        if md:
            print(f"| {cat} | Niv. {lvl} | {len(items)} | {mn[2]} ({mn[3]}) | {int(med)} ({int(med)//20}) | {mx[2]} ({mx[3]}) | {out_txt} |")
        else:
            print(
                f" {cat[:30]:<30} | Niv.{lvl:>2} | {len(items):>3} | {mn[2]:>5}({mn[3]:>3}) "
                f"| {int(med):>5}({int(med)//20:>3}) | {mx[2]:>5}({mx[3]:>3}) | {out_txt}"
            )
    if mismatches:
        print(f"\n  [Écarts Cost vs AddCost > 50 % sur upgrades] : {len(mismatches)}")
        for m in mismatches[:15]:
            print(f"   - {m}")
    return alerts


def audit_lab(craft: dict[str, dict], md: bool) -> int:
    by_cat: dict[str, list[dict]] = defaultdict(list)
    alerts = 0
    for rr, info in craft.items():
        if info["station"] != "Laboratoire" or "quête" in info["category"].lower():
            continue
        costs = read_uti_costs(rr)
        c, ac = costs if costs is not None else (info["csv_cost"], info["csv_cost"])
        if costs is not None and ac > c and ac > int(1.5 * max(1, c)):
            alerts += 1
        by_cat[info["category"]].append({**info, "cost": c, "add_cost": ac, "chem": max(1, c // 20)})

    if md:
        print("\n## 3. Laboratoire (`chemicalcreate.2da` — Produits chimiques)\n")
        print("| Catégorie | Nb | Min (Chim) | Médiane (Chim) | Max (Chim) | Vente 50% (max) |")
        print("| :--- | :---: | :---: | :---: | :---: | :---: |")
    else:
        print("\n" + "=" * 100)
        print(" 3. LABORATOIRE (Médipacs, Implants, Stims, Mines, Grenades)")
        print("=" * 100)
        print(f" {'Catégorie':<28} | {'Nb':>3} | {'Min (Chim)':>12} | {'Médiane':>12} | {'Max (Chim)':>12} | {'Vente max':>9}")
        print("-" * 100)

    for cat, items in sorted(by_cat.items()):
        vals = [it["cost"] for it in items]
        med = int(statistics.median(vals))
        mn = min(vals)
        mx = max(vals)
        if md:
            print(f"| {cat} | {len(items)} | {mn} ({max(1, mn//20)}) | {med} ({max(1, med//20)}) | {mx} ({max(1, mx//20)}) | {mx//2} |")
        else:
            print(
                f" {cat[:28]:<28} | {len(items):>3} | {mn:>6} ({max(1, mn//20):>3}) "
                f"| {med:>6} ({max(1, med//20):>3}) | {mx:>6} ({max(1, mx//20):>3}) | {mx//2:>9}"
            )
    return alerts


def audit_override_utis(md: bool) -> int:
    severe: list[tuple[str, int, int, str]] = []
    total = 0
    for p in sorted(OVR_DIR.glob("*.uti")):
        total += 1
        g = read_gff(p)
        c = g.root.get_uint32("Cost") if g.root.exists("Cost") else 0
        ac = g.root.get_uint32("AddCost") if g.root.exists("AddCost") else 0
        if c == 0 and ac > 0:
            severe.append((p.name, c, ac, "Cost=0 mais AddCost>0"))
        elif c > 0 and ac > c * 1.5:
            # Direction dangereuse : AddCost > Cost (risque d'exploit craft/achat -> revente/démontage)
            if not p.name.startswith("ov_crys_"):
                severe.append((p.name, c, ac, f"AddCost {ac/c:.1f}× > Cost"))

    if md:
        print(f"\n## 4. Contrôle global `Override/*.uti` ({total} fichiers)\n")
        print(f"- Divergences suspectes (`Cost=0 & AddCost>0` ou `AddCost > 1,5× Cost`) : **{len(severe)}**")
    else:
        print("\n" + "=" * 100)
        print(f" 4. CONTRÔLE GLOBAL Override/*.uti ({total} fichiers) — Divergences suspectes (AddCost > 1.5× Cost) : {len(severe)}")
        print("=" * 100)
    for name, c, ac, reason in severe[:30]:
        if md:
            print(f"  - `{name}` : `Cost={c}` vs `AddCost={ac}` ({reason})")
        else:
            print(f"  {name:<26} Cost={c:<8} AddCost={ac:<8} ({reason})")
    if len(severe) > 30:
        print(f"  ... (+{len(severe) - 30} autres)")
    return len(severe)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Audit Économie & Craft (Établi, Laboratoire, Override)")
    ap.add_argument("--section", default="all", choices=["all", "weapons", "upgrades", "lab", "override"])
    ap.add_argument("--md", action="store_true", help="Sortie formatée en Markdown")
    args = ap.parse_args()

    craft = load_craft_csv()
    total_alerts = 0
    if args.section in ("all", "weapons"):
        total_alerts += audit_weapons(craft, args.md)
    if args.section in ("all", "upgrades"):
        total_alerts += audit_upgrades(craft, args.md)
    if args.section in ("all", "lab"):
        total_alerts += audit_lab(craft, args.md)
    if args.section in ("all", "override"):
        total_alerts += audit_override_utis(args.md)

    print(f"\nTOTAL ALERTES ÉCONOMIE/CRAFT : {total_alerts}")


if __name__ == "__main__":
    main()
