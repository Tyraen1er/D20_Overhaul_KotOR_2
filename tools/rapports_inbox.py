#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KotOR 2 D20-Overhaul — Génère les 5 rapports demandés dans l'inbox du nid Equilibrage.

  1. Compagnons vanilla (stats .utc vanilla) — efficacité Early/Mid/Late avec retard de niveau.
  2. Compagnons D20-Overhaul (stats du document spec_dons_compagnons_organiques.md, SANS ses dons).
  3. Exilé : multitude de builds avec / sans Spé Caractéristique.
  4. Stats des boss ennemis Early/Mid/Late.
  5. Estimation des plafonds de stats atteints en Late par l'Exilé et les compagnons.

Règle de l'inbox : aucun don (séries exclusives, dons innés) du document spec_dons_compagnons_organiques.md
n'est pris en compte (`companions_builds_sim.MOD_FEATS_ENABLED = False`).

Usage : .venv\\Scripts\\python.exe -X utf8 tools\\rapports_inbox.py [--only 1,2,3,4,5]
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dpr_check as dc  # noqa: E402
import dpr_review as dr  # noqa: E402
import k2balance as kb  # noqa: E402
import companions_builds_sim as s  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "nests" / "Equilibrage" / "content"
DATE = "2026-12-11"
PHASES = ("early", "mid", "late")
PLABEL = {"early": "Early", "mid": "Mid", "late": "Late"}
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II")


def write(name: str, text: str) -> None:
    p = OUT / name
    p.write_bytes(text.replace("\r\n", "\n").encode("utf-8"))
    print("écrit", p.relative_to(ROOT), len(text), "car.")


def table(headers: list[str], rows: list[list], align: list[str] | None = None) -> str:
    align = align or [":---"] + [":---:"] * (len(headers) - 1)
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(align) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Compagnons : exécution du simulateur
# ---------------------------------------------------------------------------
def load_catalog() -> dict:
    return json.loads(s.BUILDS_JSON.read_text(encoding="utf-8"))


def vanilla_stats(cat: dict) -> tuple[dict, list[str]]:
    from pykotor.extract.installation import Installation, SearchLocation
    from pykotor.resource.generics.utc import read_utc
    from pykotor.resource.type import ResourceType
    inst = Installation(GAME)
    out, missing = {}, []
    for ck, c in cat["companions"].items():
        res = inst.resource(c["utc"], ResourceType.UTC, order=[SearchLocation.CHITIN])
        if res is None:
            missing.append(c["name"])
            out[ck] = dict(c["base_stats"])
            continue
        u = read_utc(res.data)
        out[ck] = {"FOR": u.strength, "DEX": u.dexterity, "CON": u.constitution,
                   "INT": u.intelligence, "SAG": u.wisdom, "CHA": u.charisma}
    return out, missing


def run_companions(data, cat, ratio: float) -> dict[str, list[dict]]:
    s.XP_RATIO = ratio
    s.MOD_FEATS_ENABLED = False
    res: dict[str, list[dict]] = {}
    for pk in PHASES:
        res[pk] = [s.evaluate_companion_build(data, cat["companions"][b["companion"]], b, pk) for b in cat["builds"]]
    return res


def fmt_row(r: dict, ex_mean: float) -> list:
    pct = r["dpr"] / ex_mean * 100 if ex_mean else 0
    sn = "*" if r["sneak_dice"] > 0 else ""
    return [r["companion"], f"`{r['id']}`", f"`{r['split_str']}`", r["level"], r["arch_str"],
            f"{r['attack']:+d} ({r['p_hit']*100:.0f}%)", f"**{r['dpr']:.1f}**{sn} ({pct:.0f}%)", f"{r['ttp']:.1f}r",
            r["ac"], f"{r['hp_sh']:.0f}", f"{r['ttl_boss']:.1f}r", f"{r['ttl_squad']:.1f}r", f"{r['ratio']:.2f}×"]


COMP_HEAD = ["Compagnon", "Build", "Split", "Niv.", "Archétype", "Atq (%)", "DPR (%Ex)", "TTP", "CA", "PV+Sh", "TTL Boss", "TTL Esc.", "TTL×DPR"]


def companion_report(title: str, intro: str, data, cat, rows_lag, rows_nolag, ex, compare: dict | None = None) -> str:
    L: list[str] = [f"# {title}", "", intro, ""]
    L += ["## 0. Méthode & hypothèses", "",
          "- **Ennemis** : calés sur le niveau de l'**Exilé** (`autobalance.2da` ; `Ov_RefreshPassives` lit `GetHitDice(GetFirstPC())`). Boss étalons de `tools/dpr_data.json` : "
          + " · ".join(f"{PLABEL[p]} Niv. {data.phases[p]['level']} ({data.enemies[p]['hp']} PV, CA {data.enemies[p]['defense']}, RD {data.enemies[p]['rd']})" for p in PHASES) + ".",
          f"- **Retard de niveau** : compagnons à `{s.XP_RATIO:.0%}` de l'XP de l'Exilé depuis son niveau `{s.JOIN_PC_LEVEL}` (courbe d20 `500·L·(L−1)`) → niveaux compagnon "
          + " / ".join(f"{PLABEL[p]} **{s.companion_level(data.phases[p]['level'])}** (Exilé {data.phases[p]['level']})" for p in PHASES)
          + ". Le taux de 80 % vient de l'inbox ; le niveau d'arrivée est une hypothèse.",
          "- **Dons du document `spec_dons_compagnons_organiques.md`** : **ignorés** (aucune série exclusive, aucun don inné Bao-Dur / Mandalore / Servante).",
          "- **Builds** : les 39 builds de `content/companion_builds.json` (Mono, Multi précoce `6/20`, Multi tardif `17/9`), moteur `dpr_check.py`, sans Cristal personnel de l'Exilé, équipement optimal limité par le niveau du compagnon. Les listes de dons sont celles calibrées pour le Niv. 26 : le simulateur ne retire pas les dons en surplus à plus bas niveau (DPR légèrement optimiste).",
          "- `*` : inclut la sournoise à 40 % d'uptime (Atton, HK-47). **Droïdes** : seul le DPR de l'arme est mesuré ; leur valeur réelle (capacités, auras) n'est pas simulée.",
          "- **Référence Exilé** (`dpr_review.run_matrix`, moyenne des builds de la matrice) : "
          + " · ".join(f"{PLABEL[p]} **{ex[p]['dpr']:.1f}** DPR (max {ex[p]['max_dpr']:.1f}, TTL moy. {ex[p]['ttl']:.1f}r)" for p in PHASES) + ".", ""]

    for pk in PHASES:
        L += [f"## {PLABEL[pk]} — Exilé Niv. {data.phases[pk]['level']} / compagnons Niv. {s.companion_level(data.phases[pk]['level'])}", ""]
        L.append(table(COMP_HEAD, [fmt_row(r, ex[pk]["dpr"]) for r in rows_lag[pk]]))
        L.append("")

    # --- Synthèse par compagnon
    L += ["## Synthèse par compagnon (meilleurs builds par phase)", ""]
    comp_keys = list(cat["companions"].keys())
    srows = []
    for ck in comp_keys:
        name = cat["companions"][ck]["name"]
        cells = [name]
        for pk in PHASES:
            rs = [r for r in rows_lag[pk] if r["comp_key"] == ck]
            bd = max(rs, key=lambda r: r["dpr"])
            bs = max(rs, key=lambda r: r["ttl_boss"])
            cells.append(f"{bd['dpr']:.0f} ({bd['dpr']/ex[pk]['dpr']*100:.0f}%) · {bs['ttl_boss']:.1f}r")
        rs = [r for r in rows_lag["late"] if r["comp_key"] == ck]
        cells.append(f"{max(r['ratio'] for r in rs):.2f}×")
        srows.append(cells)
    L.append(table(["Compagnon", "Early : max DPR (%Ex) · max TTL", "Mid : max DPR (%Ex) · max TTL", "Late : max DPR (%Ex) · max TTL", "Late : meilleur TTL×DPR"], srows))
    L.append("")

    # --- Effet du retard
    L += ["## Effet du retard de niveau (80 % d'XP) sur la moyenne des 39 builds", ""]
    erows = []
    for pk in PHASES:
        a = rows_nolag[pk]; b = rows_lag[pk]
        da, db = st.mean(r["dpr"] for r in a), st.mean(r["dpr"] for r in b)
        ta, tb = st.mean(r["ttl_boss"] for r in a), st.mean(r["ttl_boss"] for r in b)
        erows.append([PLABEL[pk], f"{data.phases[pk]['level']} → {s.companion_level(data.phases[pk]['level'])}", f"{da:.1f} → {db:.1f} ({(db/da-1)*100:+.0f}%)", f"{ta:.1f} → {tb:.1f} ({(tb/ta-1)*100:+.0f}%)"])
    L.append(table(["Phase", "Niveau compagnon", "DPR moyen (sans → avec retard)", "TTL boss moyen (sans → avec retard)"], erows))
    L.append("")

    if compare:
        L += ["## Écart avec les compagnons vanilla (meilleur DPR par compagnon, avec retard)", ""]
        crow = []
        for ck in comp_keys:
            cells = [cat["companions"][ck]["name"]]
            for pk in PHASES:
                v = max(r["dpr"] for r in compare[pk] if r["comp_key"] == ck)
                m = max(r["dpr"] for r in rows_lag[pk] if r["comp_key"] == ck)
                cells.append(f"{v:.1f} → {m:.1f} ({m-v:+.1f})")
            crow.append(cells)
        L.append(table(["Compagnon", "Early vanilla → D20", "Mid vanilla → D20", "Late vanilla → D20"], crow))
        L.append("")

    # --- Analyse
    L += ["## Analyse", ""]
    for pk in PHASES:
        rs = rows_lag[pk]
        combat = [r for r in rs if r["arch_str"].split("/")[0] not in ("CC", "SUP", "SKM")]
        top = sorted(rs, key=lambda r: -r["dpr"])[:3]
        frag = sorted([r for r in rs if r["ttl_boss"] < 5.0 and r["dpr"] > 0.5 * ex[pk]["dpr"]], key=lambda r: r["ttl_boss"])[:3]
        tank = sorted(rs, key=lambda r: -r["ttl_boss"])[:3]
        L.append(f"**{PLABEL[pk]}** (Exilé réf. {ex[pk]['dpr']:.1f} DPR / {ex[pk]['ttl']:.1f}r)")
        L.append(f"- Plus fort DPR : " + " · ".join(f"`{r['id']}` {r['dpr']:.0f} ({r['dpr']/ex[pk]['dpr']*100:.0f}%)" for r in top) + ".")
        L.append(f"- Plus durables : " + " · ".join(f"`{r['id']}` {r['ttl_boss']:.1f}r" for r in tank) + ".")
        if frag:
            L.append(f"- DPR correct mais fragiles (TTL < 5 r) : " + " · ".join(f"`{r['id']}` {r['dpr']:.0f} DPR / {r['ttl_boss']:.1f}r" for r in frag) + ".")
        over = [r for r in rs if r["dpr"] > ex[pk]["max_dpr"]]
        L.append(f"- Builds au-dessus du plafond DPR de la matrice Exilé ({ex[pk]['max_dpr']:.0f}) : " + (" · ".join(f"`{r['id']}` {r['dpr']:.0f}" for r in over) if over else "aucun") + ".")
        n_support_low = len([r for r in combat if r["dpr"] < 0.45 * ex[pk]["dpr"]])
        L.append(f"- Builds de combat sous 45 % du DPR Exilé : {n_support_low}/{len(combat)}.")
        L.append("")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Rapport 3 : Exilé — matrice de builds avec / sans Spé Caractéristique
# ---------------------------------------------------------------------------
POSTURES = {
    "single": ("Duel", "Coup critique", "Duel (1M)"),
    "dual": ("Ambidextrie", "Déluge de coups", "Ambidextrie"),
    "twohand": ("Maniement d'Arme Lourde", "Attaque en puissance", "Arme Lourde (2M)"),
    "double": ("Maniement d'Arme haute cadence", "Déluge de coups", "Haute Cadence"),
}
MELEE_FAM = [("laser", "Spécialisation Arme Laser"), ("traditionnelle", "Spécialisation Arme Traditionnelle"),
             ("resonance", "Spécialisation Arme à Résonance"), ("impact", "Spécialisation Arme d'Impact")]
RANGED_FAM = [("assaut", "Spécialisation de Tir d'Assaut"), ("penetrant", "Spécialisation de Tir Pénétrant"),
              ("assassin", "Spécialisation de Tir Assassin"), ("tactique", "Spécialisation de Tir Tactique")]
CARACS = [(None, "Sans spé"), ("Raffinement Gamoréen", "Gamorréen (FOR)"), ("Techniques Echanis", "Echanis (DEX)"),
          ("Résilience Zabrak", "Zabrak (CON)"), ("Chasseur de prime Gand", "Gand (INT)"),
          ("Sérénité Ithorienne", "Ithorienne (SAG)"), ("Grâce twi'lek", "Twi'lek (CHA)")]
RANKS = {"early": dict(post=2, spec=1, act=1, rob=0, car=1), "mid": dict(post=3, spec=2, act=2, rob=1, car=2),
         "late": dict(post=3, spec=3, act=3, rob=3, car=3)}
EX_PRESETS = {
    "gardien": ("Gardien (lourde)", "lourde", {"early": "", "mid": "", "late": ""}),
    "sentinelle": ("Sentinelle (légère + Vitesse)", "legere", {"early": "Vitesse 1", "mid": "Vitesse 2", "late": "Vitesse 2"}),
    "consulaire": ("Consulaire (bure + buffs)", "sans", {"early": "Vitesse 1,Talent de Force 1", "mid": "Vitesse 2,Talent de Force 2,Barrière 2",
                                                         "late": "Vitesse 3,Talent de Force 3,Armure de Force 3,Barrière 3"}),
}


def exile_matrix(data) -> list[dict]:
    rows: list[dict] = []
    for pk in PHASES:
        rk = RANKS[pk]
        enemy = dr.make_enemy(data, pk)
        squad = data.raw["squad_enemies"][pk]
        for preset, (plabel, armor, buffs_by) in EX_PRESETS.items():
            for mode, (pname, aname, mlabel) in POSTURES.items():
                for ranged, fams in ((False, MELEE_FAM), (True, RANGED_FAM)):
                    for fam, fname in fams:
                        for carac, clabel in CARACS:
                            spec = f"{pname} {rk['post']},{fname} {rk['spec']},{aname} {rk['act']}"
                            if rk["rob"]:
                                spec += f",Robustesse {rk['rob']}"
                            if carac:
                                spec += f",{carac} {rk['car']}"
                            feats = dc.parse_feats(data, spec)
                            if feats.unknown:
                                continue
                            cfgs = [c for c in dc.enumerate_configs(data, feats, None)
                                    if c.mode == mode and data.weapon_by_key[c.main].ranged == ranged
                                    and data.weapon_by_key[c.main].family == fam]
                            if not cfgs:
                                continue
                            char = dr.setup_char(data, feats, pk, preset, armor, buffs_by[pk])
                            best = None
                            for c in cfgs:
                                r = dc.evaluate(c, data, feats, char, pk, enemy, "mod", 0, 0.0, squad=squad)
                                if best is None or r["dpr"] > best["dpr"]:
                                    best = r
                            rows.append({"phase": pk, "preset": preset, "plabel": plabel, "mode": mode, "mlabel": mlabel,
                                         "ranged": ranged, "family": fam, "carac": carac, "clabel": clabel, "res": best,
                                         "ratio": best["boss_ttd"] / best["ttk"] if best["ttk"] else 0})
    return rows


def exile_report(data, rows: list[dict]) -> str:
    L = [f"# Rapport — Efficacité de l'Exilé sur une multitude de builds (avec / sans Spé Caractéristique)", "",
         f"> Généré le {DATE} par `tools/rapports_inbox.py` · {len(rows)} builds évalués (3 phases × 3 archétypes × 4 postures × 8 familles d'armes × 7 options de Spé Carac, combinaisons légales uniquement).", "",
         "## 0. Méthode", "",
         "- **Exilé** au niveau de la phase (Early 8 / Mid 16 / Late 26), équipement optimal (6 CSV + **Cristal personnel** actif sur sabre), boss étalon `dpr_data.json`, moteur `dpr_check.py`.",
         "- **Archétypes** : Gardien (armure lourde, pas de buff) · Sentinelle (armure légère, *Vitesse* plafonnée par palier) · Consulaire (bure, buffs de Force du palier).",
         "- **Dons** (budget comparable avec et sans spé) : posture / spécialisation d'arme / actif de combat aux rangs du palier (Early 2-1-1, Mid 3-2-2, Late 3-3-3) + *Robustesse* (0 / 1 / 3). Variante « avec spé » = mêmes dons **+ 1 arbre de Spé Carac** au rang du palier (1 / 2 / 3) ; « sans spé » = ce don en moins.",
         "- Pour chaque combinaison, retenu : la meilleure arme de la famille dans la posture (par DPR). `TTL×DPR` = `TTD boss / TTK` (indice de combat long, plafond de design compagnon : 1,55×).",
         "- **Contrat §9** : plages DPR par posture et phase de `dpr_review.CONTRACT` (documentation/contrat_mathematique.md).",
         "- **Point d'attention** : `dpr_review.run_matrix` applique `effective_stats` avant `evaluate`, qui le ré-applique : le bonus de Spé Carac y est compté deux fois. Le présent rapport l'applique **une seule fois**.", ""]
    base = {}
    for r in rows:
        if r["carac"] is None:
            key = (r["phase"], r["preset"], r["mode"], r["ranged"], r["family"])
            base[key] = r
    for pk in PHASES:
        pr = [r for r in rows if r["phase"] == pk]
        L += [f"## {PLABEL[pk]} (Niv. {data.phases[pk]['level']})", ""]
        # 1. matrice meilleure sans spé / avec spé
        mrows = []
        for preset, (plabel, _, _) in EX_PRESETS.items():
            for mode, (_, _, mlabel) in POSTURES.items():
                sub = [r for r in pr if r["preset"] == preset and r["mode"] == mode]
                ns = [r for r in sub if r["carac"] is None]
                ws = [r for r in sub if r["carac"] is not None]
                if not ns or not ws:
                    continue
                bn = max(ns, key=lambda r: r["res"]["dpr"])
                bw = max(ws, key=lambda r: r["res"]["dpr"])
                bws = max(ws, key=lambda r: r["ratio"])
                lo, hi = dr.CONTRACT[pk][mode]
                mrows.append([plabel, mlabel,
                              f"{bn['family']}{' (dist.)' if bn['ranged'] else ''} · **{bn['res']['dpr']:.1f}** · {bn['res']['ttk']:.1f}r · TTD {bn['res']['boss_ttd']:.1f}r",
                              f"{bw['clabel']} / {bw['family']} · **{bw['res']['dpr']:.1f}** · TTD {bw['res']['boss_ttd']:.1f}r ({(bw['res']['dpr']/bn['res']['dpr']-1)*100:+.0f}% DPR)",
                              f"{bws['clabel']} / {bws['family']} · {bws['ratio']:.2f}×",
                              f"{lo}–{hi}"])
        L += ["### Meilleur DPR par archétype × posture", "",
              table(["Archétype", "Posture", "Sans spé : famille · DPR · TTK · TTD", "Avec spé (meilleur DPR)", "Avec spé (meilleur TTL×DPR)", "Contrat DPR"], mrows,
                    [":---", ":---", ":---", ":---", ":---", ":---:"]), ""]
        # 2. effet moyen de chaque spé
        erows = []
        for carac, clabel in CARACS[1:]:
            d_dpr, d_ttd, d_ac, n = [], [], [], 0
            for r in pr:
                if r["carac"] != carac:
                    continue
                b = base.get((pk, r["preset"], r["mode"], r["ranged"], r["family"]))
                if not b:
                    continue
                d_dpr.append(r["res"]["dpr"] / b["res"]["dpr"] - 1)
                d_ttd.append(r["res"]["boss_ttd"] / b["res"]["boss_ttd"] - 1)
                d_ac.append(r["res"]["player_ac"] - b["res"]["player_ac"])
            if d_dpr:
                erows.append([clabel, len(d_dpr), f"{st.mean(d_dpr)*100:+.1f}%", f"{st.mean(d_ttd)*100:+.1f}%", f"{st.mean(d_ac):+.1f}",
                              f"{max(d_dpr)*100:+.0f}% / {min(d_dpr)*100:+.0f}%"])
        L += ["### Effet moyen d'une Spé Carac (à build d'armes identique)", "",
              table(["Spé Carac", "Builds", "Δ DPR moyen", "Δ TTD boss moyen", "Δ CA moyen", "Δ DPR max / min"], erows), ""]
        # 3. top
        top_dpr = sorted(pr, key=lambda r: -r["res"]["dpr"])[:10]
        top_rat = sorted(pr, key=lambda r: -r["ratio"])[:10]

        def line(r):
            x = r["res"]
            return [r["plabel"], r["mlabel"], f"{r['family']}{' (dist.)' if r['ranged'] else ''}", r["clabel"], f"{x['attack_main']:+d}", f"{x['dpr']:.1f}",
                    f"{x['ttk']:.1f}r", x["player_ac"], f"{x['boss_ttd']:.1f}r", f"{r['ratio']:.2f}×"]
        hd = ["Archétype", "Posture", "Famille", "Spé", "Atq", "DPR", "TTK", "CA", "TTD boss", "TTD/TTK"]
        L += ["### Top 10 DPR", "", table(hd, [line(r) for r in top_dpr]), "", "### Top 10 TTD/TTK (valeur de combat long)", "", table(hd, [line(r) for r in top_rat]), ""]
        # 4. contrat
        crow = []
        for mode, (_, _, mlabel) in POSTURES.items():
            lo, hi = dr.CONTRACT[pk][mode]
            ns = [r for r in pr if r["mode"] == mode and r["carac"] is None]
            ws = [r for r in pr if r["mode"] == mode and r["carac"] is not None]

            def inr(xs):
                return f"{sum(1 for r in xs if lo <= r['res']['dpr'] <= hi)}/{len(xs)}" if xs else "—"
            crow.append([mlabel, f"{lo}–{hi}", inr(ns), inr(ws),
                         f"{min(r['res']['dpr'] for r in pr if r['mode']==mode):.0f}–{max(r['res']['dpr'] for r in pr if r['mode']==mode):.0f}" if any(r['mode']==mode for r in pr) else "—"])
        L += ["### Conformité au contrat §9 (builds dans la plage DPR)", "",
              table(["Posture", "Plage contrat", "Sans spé", "Avec spé", "Min–max observé"], crow), ""]
    # Synthèse
    L += ["## Synthèse", ""]
    for pk in PHASES:
        pr = [r for r in rows if r["phase"] == pk]
        ns = [r["res"]["dpr"] for r in pr if r["carac"] is None]
        ws = [r["res"]["dpr"] for r in pr if r["carac"] is not None]
        nt = [r["res"]["boss_ttd"] for r in pr if r["carac"] is None]
        wt = [r["res"]["boss_ttd"] for r in pr if r["carac"] is not None]
        L.append(f"- **{PLABEL[pk]}** : DPR moyen sans spé `{st.mean(ns):.1f}` / avec spé `{st.mean(ws):.1f}` ({(st.mean(ws)/st.mean(ns)-1)*100:+.1f} %) ; TTD boss moyen `{st.mean(nt):.1f}r` → `{st.mean(wt):.1f}r` ({(st.mean(wt)/st.mean(nt)-1)*100:+.1f} %) ; "
                 f"DPR max `{max(ns+ws):.1f}`, builds ≥ 96 DPR : {sum(1 for x in ns+ws if x>=96)}.")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Rapport 4 : boss
# ---------------------------------------------------------------------------
def boss_report(data) -> str:
    hp = dc.hit_probability
    L = [f"# Rapport — Stats des boss ennemis Early / Mid / Late", "",
         f"> Généré le {DATE} par `tools/rapports_inbox.py`. Sources : `tools/dpr_data.json` (boss étalons), `tools/k2balance.py` (formules `autobalance.2da`, boss nommés), `tools/build_scripts.py` (traits runtime) et `documentation/ennemis_et_boss.md`.", "",
         "## 1. Boss étalons du contrat (`dpr_data.json`)", ""]
    rows = []
    for pk in PHASES:
        e = data.enemies[pk]
        rows.append([PLABEL[pk], data.phases[pk]["level"], e["hp"], e["defense"], e["rd"], e["attack"], e["attacks"], e["dmg_hit"],
                     f"{e['attacks']*e['dmg_hit']:.0f}", e["will_save"], e["ref_save"], dc.enemy_fort_save(data, data.phases[pk]["level"])])
    L += [table(["Phase", "Niv. Exilé", "PV", "CA", "RD", "Atq", "Att./rd", "Dég./coup", "Dég./rd brut (touche tout)", "Vol", "Réf", "Vig"], rows), ""]
    L += ["### Escouade d'élites (3× Set_3) — test de survie", ""]
    rows = []
    for pk in PHASES:
        q = data.raw["squad_enemies"][pk]
        rows.append([PLABEL[pk], q["attack"], q["attacks"], q["dmg_hit"], f"{q['attacks']*q['dmg_hit']:.0f}"])
    L += [table(["Phase", "Atq", "Att./rd (total)", "Dég./coup", "Dég./rd brut"], rows), ""]

    L += ["### Probabilité que le boss touche selon la CA du joueur", ""]
    rows = []
    for pk in PHASES:
        e = data.enemies[pk]
        rows.append([PLABEL[pk], e["attack"]] + [f"{hp(e['attack'], ac)*100:.0f}%" for ac in (20, 25, 30, 35, 40, 45, 50)])
    L += [table(["Phase", "Atq boss", "CA 20", "CA 25", "CA 30", "CA 35", "CA 40", "CA 45", "CA 50"], rows), ""]

    L += ["## 2. Formules d'autobalance (`k2balance.kotor2_enemy_stats`) au niveau de l'Exilé", ""]
    for sk, label in (("Set_3", "Soldat d'élite (Set_3)"), ("Set_4", "Lieutenant / sous-boss (Set_4)"), ("Set_5", "Boss majeur (Set_5)")):
        L += [f"### {label}", ""]
        rows = []
        for lv in (8, 12, 16, 20, 26, 30):
            x = kb.kotor2_enemy_stats(lv, sk)
            rows.append([lv, x.effective_level, x.hp, x.defense, x.rd, x.attack, x.damage_per_hit, x.fort_save, x.ref_save, x.will_save])
        L += [table(["Niv. Exilé", "Niv. effectif", "PV", "CA", "RD", "Atq", "Dég./coup", "Vig", "Réf", "Vol"], rows), ""]

    L += ["## 3. Boss nommés (presets `k2balance.NAMED_BOSS_PRESETS`)", ""]
    rows = []
    for k, x in kb.NAMED_BOSS_PRESETS.items():
        rows.append([x.name, x.player_level, x.effective_level, x.hp, x.defense, x.rd, x.attack, x.damage_per_hit, x.fort_save, x.ref_save, x.will_save])
    L += [table(["Boss", "Niv. Exilé", "Niv. eff.", "PV", "CA", "RD", "Atq", "Dég./coup", "Vig", "Réf", "Vol"], rows), ""]

    L += ["## 4. Traits défensifs runtime (scaling continu sur le niveau de l'Exilé)", "",
          "Formules du script `Ov_RefreshPassives` / `Ov_BestBossRD` (entières) et de `documentation/ennemis_et_boss.md` :", ""]

    def boss_rd(n):
        return min(8, 1 + n // 4)
    rows = []
    for lv in (8, 16, 26):
        rows.append([lv, boss_rd(lv), min(6, 1 + lv // 5), 10 + int(1.4 * lv), min(35, 5 + lv), min(75, int(30 + 1.5 * lv)),
                     min(15, 1 + lv // 2), min(25, int(10 + 0.5 * lv)), min(5, int(1 + 0.15 * lv))])
    L += [table(["Niv. Exilé", "RD boss (`1+Niv/4`, max 8)", "Vol Sith (`1+Niv/5`, max 6)", "Rés. Force Sith (`10+1,4·Niv`)", "Rés. Énergie soldats % (`5+Niv`, max 35)",
                 "Rés. Énergie Mando % (`30+1,5·Niv`, max 75)", "RD bêtes (`1+Niv/2`, max 15)", "Esquive assassins % (`10+0,5·Niv`, max 25)", "Réf assassins (`1+0,15·Niv`, max 5)"], rows), ""]

    L += ["## 5. Points d'attention (écarts constatés entre sources)", ""]
    diffs = []
    for pk in PHASES:
        lv = data.phases[pk]["level"]
        k5 = kb.kotor2_enemy_stats(lv, "Set_5")
        e = data.enemies[pk]
        diffs.append([PLABEL[pk], lv, f"{e['hp']} / {k5.hp}", f"{e['defense']} / {k5.defense}", f"{e['rd']} / {k5.rd} / {boss_rd(lv)}", f"{e['attack']} / {k5.attack}", f"{e['dmg_hit']:.0f} / {k5.damage_per_hit:.0f}"])
    L += [table(["Phase", "Niv.", "PV étalon / Set_5", "CA étalon / Set_5", "RD étalon / k2balance / script", "Atq étalon / Set_5", "Dég. étalon / Set_5"], diffs), "",
          "- Les boss étalons du simulateur sont des **valeurs de contrat arrondies**, pas la sortie brute de la formule Set_5 ; les écarts ci-dessus sont à connaître avant de comparer un chiffre simulé à un boss réel.",
          "- La RD de boss diffère selon la source : `k2balance` la fixe par paliers (2 / 5 / 8), le script de jeu calcule `1 + Niv/4` (3 / 5 / 7 à Niv. 8 / 16 / 26, plafond 8 atteint au Niv. 28), l'étalon `dpr_data.json` suit les paliers. À arbitrer.", ""]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Rapport 5 : plafonds de stats Late
# ---------------------------------------------------------------------------
def caps_report(data, cat, exile_rows: list[dict], comp_rows_late: list[dict]) -> str:
    pools = data.raw.get("gear_pools", {})
    level = data.phases["late"]["level"]
    STATS = dc.STAT_KEYS
    L = [f"# Rapport — Plafonds de stats atteints en Late game (Exilé et compagnons)", "",
         f"> Généré le {DATE} par `tools/rapports_inbox.py`. Niveau Exilé {level} ; compagnons au niveau {s.companion_level(level)} (80 % d'XP). Dons du document `spec_dons_compagnons_organiques.md` ignorés.", "",
         "## 0. Méthode", "",
         "- **Plafond théorique d'équipement** : somme, sur les 6 slots (casque, implant, gants, ceinture, brassard, armure), du meilleur bonus de la caractéristique parmi les objets de `gear_pools` accessibles au niveau.",
         "- **Exilé** : score de base Late de la matrice (`base_char_scores` : 22 sur la caractéristique principale, points de niveau inclus) + équipement optimal pour cette caractéristique + Cristal personnel (`+6` principale) + Spé Carac Rang III (`+3` modélisé) + Talent de Force III en bure.",
         "- **Compagnons** : score `.utc` du document + 1 point par 4 niveaux sur la caractéristique principale + équipement optimal (sans Cristal) ; valeurs lues dans les sorties du simulateur.",
         "- Valeurs de combat (attaque, CA, RD, PV, sauvegardes) : **maxima observés** sur les builds simulés.", ""]

    # 1. plafond théorique par slot
    L += ["## 1. Plafond théorique d'équipement par caractéristique (Late)", ""]
    rows = []
    totals = {k: 0 for k in STATS}
    slots = ("helmet", "implant", "gloves", "belt", "bracer", "armor")
    for sl in slots:
        cells = [sl]
        for k in STATS:
            best = max([it.get("stats", {}).get(k, 0) for it in pools.get(sl, []) if it.get("level_req", 99) <= level] or [0])
            totals[k] += best
            cells.append(f"+{best}" if best else "—")
        rows.append(cells)
    rows.append(["**Somme**"] + [f"**+{totals[k]}**" for k in STATS])
    L += [table(["Slot"] + list(STATS), rows), "",
          "_(Somme théorique : aucun objet ne cumule forcément tous ces maxima ; l'optimiseur de gear d'une build donne la valeur réaliste ci-dessous.)_", ""]

    # 2. Exilé par caractéristique principale
    L += ["## 2. Exilé — score atteint par caractéristique principale (Late)", ""]
    rows = []
    for k in STATS:
        base = {"FOR": 10, "DEX": 10, "CON": 10, "INT": 10, "SAG": 10, "CHA": 10}
        base.update({"FOR": 12, "DEX": 14, "CON": 14, "INT": 12, "SAG": 12, "CHA": 10})
        base[k] = 22
        sec = "CON" if k != "CON" else "FOR"
        g = dc.equip_best_gear(data, "late", "gardien", "lourde", k, sec, is_melee=True, is_saber=True, base_overrides=base)
        pc = data.raw["personal_crystal"]["late"]
        crystal = pc["primary"]
        base_score = 22
        gear_gain = g["scores"][k] - base_score - crystal
        spe = 3
        total = g["scores"][k] + spe
        talent = 0
        rows.append([k, base_score, f"+{gear_gain}", f"+{crystal}", f"+{spe}", f"**{total}** (mod +{(total-10)//2})",
                     f"{total + 2*3} (mod +{(total+6-10)//2})", ", ".join(f"{x}={g['scores'][x]}" for x in STATS if x != k)])
    L += [table(["Caractéristique principale", "Base Late", "Équipement", "Cristal", "Spé Carac III", "Total (sans buff)", "Avec Talent de Force III (+3 mod.)", "Autres scores (hors spé)"], rows), "",
          "_Le Cristal personnel ne s'applique qu'avec un sabre laser ; hors sabre, retirer 6 points._", ""]

    # 3. compagnons
    L += ["## 3. Compagnons — caractéristiques Late (niveau lagué, sans dons du document)", ""]
    rows = []
    for ck, c in cat["companions"].items():
        rs = [r for r in comp_rows_late if r["comp_key"] == ck]
        best = max(rs, key=lambda r: max(r["scores"].values()))
        sc = best["scores"]
        top = max(sc, key=sc.get)
        rows.append([c["name"], best["level"], " / ".join(str(c["base_stats"][k]) for k in STATS), " / ".join(str(sc[k]) for k in STATS),
                     f"{top} **{sc[top]}** (mod +{(sc[top]-10)//2})", f"`{best['id']}`"])
    L += [table(["Compagnon", "Niv.", f"Base .utc ({'/'.join(STATS)})", f"Score final Late ({'/'.join(STATS)})", "Plus haute carac.", "Build"], rows), ""]

    # 4. plafonds de combat
    ex_late = [r for r in exile_rows if r["phase"] == "late"]

    def mx(xs, f):
        return max(f(x) for x in xs)

    def md(xs, f):
        return st.median(f(x) for x in xs)
    L += ["## 4. Plafonds de combat Late observés", "",
          "Exilé : les builds de la matrice (rapport Exilé). Compagnons : les 39 builds simulés (sans Cristal, sans dons du document).", ""]
    exv = [r["res"] for r in ex_late]
    compv = comp_rows_late
    rows = [
        ["Bonus d'attaque (principal)", f"{mx(exv, lambda x: x['attack_main']):+d}", f"{md(exv, lambda x: x['attack_main']):+.0f}", f"{mx(compv, lambda x: x['attack']):+d}", f"{md(compv, lambda x: x['attack']):+.0f}"],
        ["CA", mx(exv, lambda x: x["player_ac"]), f"{md(exv, lambda x: x['player_ac']):.0f}", mx(compv, lambda x: x["ac"]), f"{md(compv, lambda x: x['ac']):.0f}"],
        ["RD totale", mx(exv, lambda x: x["player_rd"]), f"{md(exv, lambda x: x['player_rd']):.0f}", mx(compv, lambda x: x["rd"]), f"{md(compv, lambda x: x['rd']):.0f}"],
        ["PV (+ bouclier)", f"{mx(exv, lambda x: x['player_hp']+x['shield_hp']):.0f}", f"{md(exv, lambda x: x['player_hp']+x['shield_hp']):.0f}", f"{mx(compv, lambda x: x['hp_sh']):.0f}", f"{md(compv, lambda x: x['hp_sh']):.0f}"],
        ["Vigueur", mx(exv, lambda x: x["save_vig"]), f"{md(exv, lambda x: x['save_vig']):.0f}", mx(compv, lambda x: x["saves"][0]), f"{md(compv, lambda x: x['saves'][0]):.0f}"],
        ["Réflexes", mx(exv, lambda x: x["save_ref"]), f"{md(exv, lambda x: x['save_ref']):.0f}", mx(compv, lambda x: x["saves"][1]), f"{md(compv, lambda x: x['saves'][1]):.0f}"],
        ["Volonté", mx(exv, lambda x: x["save_vol"]), f"{md(exv, lambda x: x['save_vol']):.0f}", mx(compv, lambda x: x["saves"][2]), f"{md(compv, lambda x: x['saves'][2]):.0f}"],
        ["DPR boss étalon", f"{mx(exv, lambda x: x['dpr']):.1f}", f"{md(exv, lambda x: x['dpr']):.1f}", f"{mx(compv, lambda x: x['dpr']):.1f}", f"{md(compv, lambda x: x['dpr']):.1f}"],
    ]
    L += [table(["Statistique", "Exilé max", "Exilé médiane", "Compagnons max", "Compagnons médiane"], rows), ""]

    en = data.enemies["late"]
    L += ["### Lecture face au boss Late", "",
          f"- Boss Late : Atq +{en['attack']}, CA {en['defense']}, RD {en['rd']}, Vig/Réf/Vol {dc.enemy_fort_save(data, level)}/{en['ref_save']}/{en['will_save']}.",
          f"- CA maximale Exilé {mx(exv, lambda x: x['player_ac'])} → le boss touche encore {dc.hit_probability(en['attack'], mx(exv, lambda x: x['player_ac']))*100:.0f} % ; CA maximale compagnons {mx(compv, lambda x: x['ac'])} → {dc.hit_probability(en['attack'], mx(compv, lambda x: x['ac']))*100:.0f} %.",
          f"- Sauvegarde max Exilé (Réf) {mx(exv, lambda x: x['save_ref'])} contre DD boss usuel `10 + Niv + mod` ≈ {10+level+5} : réussite plafonnée par le d20 (jet naturel 1 toujours raté, 20 toujours réussi).",
          f"- Attaque max Exilé {mx(exv, lambda x: x['attack_main']):+d} vs CA boss {en['defense']} : touche ≥ {dc.hit_probability(mx(exv, lambda x: x['attack_main']), en['defense'])*100:.0f} % ; compagnons max {mx(compv, lambda x: x['attack']):+d} → {dc.hit_probability(mx(compv, lambda x: x['attack']), en['defense'])*100:.0f} %.", ""]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="1,2,3,4,5")
    args = ap.parse_args()
    only = {int(x) for x in args.only.split(",")}

    data = dr.load_data()
    cat = load_catalog()
    s.XP_RATIO, s.JOIN_PC_LEVEL = 0.80, 4
    ex = {pk: s.compute_exile_benchmarks(data, pk)["_mean"] for pk in PHASES}

    comp_mod_lag = comp_mod_nolag = None
    if only & {1, 2, 5}:
        comp_mod_lag = run_companions(data, cat, 0.80)
    if only & {1, 2}:
        comp_mod_nolag = run_companions(data, cat, 1.0)

    vanilla_lag = None
    if 1 in only or 2 in only:
        vstats, missing = vanilla_stats(cat)
        vcat = json.loads(json.dumps(cat))
        for ck in vcat["companions"]:
            vcat["companions"][ck]["base_stats"] = vstats[ck]
        vanilla_lag = run_companions(data, vcat, 0.80)
        vanilla_nolag = run_companions(data, vcat, 1.0)
        if 1 in only:
            stats_rows = [[c["name"], " / ".join(str(vstats[k][x]) for x in dc.STAT_KEYS), " / ".join(str(c["base_stats"][x]) for x in dc.STAT_KEYS)] for k, c in cat["companions"].items()]
            intro = ("> Généré le " + DATE + " par `tools/rapports_inbox.py`. Compagnons avec **leurs stats `.utc` vanilla** (lues dans le jeu, archives `chitin` uniquement"
                     + (f" ; stats du JSON utilisées faute de fichier vanilla pour : {', '.join(missing)}" if missing else "") + "), évalués dans le système de combat D20-Overhaul "
                     "(postures, familles d'armes, armures) avec les 39 builds du catalogue. Ce n'est donc pas le jeu vanilla complet, mais le **socle de stats vanilla** dans le moteur du mod.\n\n"
                     "### Stats vanilla utilisées vs stats du document\n\n" + table(["Compagnon", f"Vanilla ({'/'.join(dc.STAT_KEYS)})", f"Document ({'/'.join(dc.STAT_KEYS)})"], stats_rows))
            write(f"rapport_compagnons_vanilla_efficacite_{DATE}.md",
                  companion_report("Rapport — Compagnons vanilla : efficacité Early / Mid / Late (avec retard de niveau)", intro, data, vcat, vanilla_lag, vanilla_nolag, ex))
        if 2 in only:
            intro = ("> Généré le " + DATE + " par `tools/rapports_inbox.py`. Compagnons avec **les stats `.utc` du document `spec_dons_compagnons_organiques.md`** (§1) mais **sans aucun de ses dons** "
                     "(séries exclusives et dons innés ignorés). Droïdes : stats de la refonte droïdes déjà validée.")
            write(f"rapport_compagnons_d20_overhaul_efficacite_{DATE}.md",
                  companion_report("Rapport — Compagnons D20-Overhaul : efficacité Early / Mid / Late (avec retard de niveau)", intro, data, cat, comp_mod_lag, comp_mod_nolag, ex, compare=vanilla_lag))

    ex_rows = None
    if only & {3, 5}:
        ex_rows = exile_matrix(data)
    if 3 in only:
        write(f"rapport_exile_builds_spe_carac_{DATE}.md", exile_report(data, ex_rows))
    if 4 in only:
        write(f"rapport_stats_boss_early_mid_late_{DATE}.md", boss_report(data))
    if 5 in only:
        write(f"rapport_caps_stats_late_game_{DATE}.md", caps_report(data, cat, ex_rows, comp_mod_lag["late"]))


if __name__ == "__main__":
    main()
