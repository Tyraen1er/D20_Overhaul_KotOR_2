#!/usr/bin/env python3
"""KotOR 2 Overhaul — Jalon 1 : Générateur des tables .2da + dialog.tlk.

Génère dans `mods/overhaul/` (sans jamais modifier le jeu directement) :
  - `dialog.tlk` (copie du backup FR + entrées ajoutées pour dons & pouvoirs)
  - `Override/feat.2da` (245 lignes TSLRCM intactes + 73 nouveaux dons + 5 marqueurs internes, 33 supprimés masqués)
  - `Override/featgain.2da` (budgets Niv. 30 : 22 / 18 / 15 dons)
  - `Override/classpowergain.2da` (budgets Niv. 30 : 12 / 16 / 24 pouvoirs, Gardien +2 au Niv. 1)
  - `Override/baseitems.2da` (armes d20, armures CA/DEX, variantes 1M Gamoréen II)
  - `Override/spells.2da` (forbiditemmask, coûts PF, descriptions VF, noms prestige, Festin de mort L3, Cicatrice de Force I–III)
  - `Override/itemcreate.2da` & `Override/itemcreatemira.2da` (verrous 1/10/15/20, armes base onglet 4, roquettes Mira)
  - `Override/forceshields.2da` (paliers ×1,25 / ×2 / ×2,5 / ×3 / ×3,75 pour Armure Tactique II–III & Affranchi II)
  - `Override/autobalance.2da` (calibrage boss Set_5)
  - `feat_ids.json`, `spell_ids.json` & `baseitem_1m_map.json` (index pour Jalons 2, 3 & 4)

Règles strictes (README.md §2–§3) :
  - Cellules vides `pykotor.TwoDA` = `""` (JAMAIS `"****"`).
  - Base TSLRCM depuis `_reference/2da/*_tslrcm.2da` et `mods/04-engine-tests/backup/dialog.tlk.bak`.
  - Aucune ligne vanilla supprimée dans `feat.2da` ni `spells.2da` (compatibilité sauvegardes).
"""

from __future__ import annotations

import csv
import json
import re
import struct
import unicodedata
import zlib
from pathlib import Path

from pykotor.resource.formats.tlk import read_tlk, write_tlk
from pykotor.resource.formats.twoda import TwoDA, read_2da, write_2da

from paths import (
    ASSETS_FEAT_ICONS_DIR,
    ASSETS_LOGO_BASE,
    BASE_TLK,
    CSV_ARMORS,
    CSV_CRAFT,
    CSV_FEATS,
    CSV_POWERS,
    CSV_WEAPONS,
    DROID_TEXTS_MD,
    MOD_VERSION,
    OUT_MOD as OUT_DIR,
    OVR_DIR,
    REF_2DA,
    ROOT,
)

_CP1252_FALLBACKS = str.maketrans({
    "\u2192": "->",   # →
    "\u2194": "<->",  # ↔
    "\u2264": "<=",   # ≤
    "\u2265": ">=",   # ≥
    "\u2212": "-",    # −
})


def sanitize_tlk(text: str) -> str:
    """Remplace les caractères Unicode absents de CP1252 pour éviter les '?' en jeu."""
    return text.translate(_CP1252_FALLBACKS)


def load_droid_texts() -> dict:
    """Lit `csv/fr/textes_refonte_droides.md` (source unique D2/D3) et retourne tous les blocs structurés."""
    assert DROID_TEXTS_MD.exists(), f"Fichier textes droïdes introuvable : {DROID_TEXTS_MD}"
    md = DROID_TEXTS_MD.read_text(encoding="utf-8").replace("\r\n", "\n")
    bt3 = "`" * 3

    def _section(header: str) -> str:
        m = re.search(rf"^{re.escape(header)}[^\n]*\n(.*?)(?=^## |\Z)", md, re.M | re.S)
        assert m, f"Section introuvable dans {DROID_TEXTS_MD.name} : {header}"
        return m.group(1)

    def _sub_blocks(parent_md: str, sub_prefix: str, expected: int) -> list[str]:
        m = re.search(rf"^{re.escape(sub_prefix)}[^\n]*\n(.*?)(?=^### |\Z)", parent_md, re.M | re.S)
        assert m, f"Sous-section introuvable dans {DROID_TEXTS_MD.name} : {sub_prefix}"
        blocks = [sanitize_tlk(b.strip()) for b in re.findall(bt3 + r"text\n(.*?)\n" + bt3, m.group(1), re.S)]
        assert len(blocks) == expected, f"{sub_prefix}: attendu {expected} blocs text, trouvé {len(blocks)}"
        return blocks

    # §1 : 9 dons uniques
    s1 = _section("## 1.")
    unique_feats = {
        name.strip(): sanitize_tlk(body.strip())
        for name, body in re.findall(r"^#### ([^\n]+)\n" + bt3 + r"text\n(.*?)\n" + bt3, s1, re.M | re.S)
    }
    assert len(unique_feats) == 9, f"Attendu 9 dons uniques droïdes, trouvé {len(unique_feats)}"

    # §2 : 27 tiers de capacités
    s2 = _section("## 2.")
    tier_blocks = [
        (sanitize_tlk(sn.strip()), sanitize_tlk(desc.strip()))
        for _rom, sn, desc in re.findall(
            r"#### Tier (I+)[^\n]*\n- \*\*Nom court \(bouton\)\*\* :\n" + bt3 + r"text\n(.*?)\n" + bt3
            + r"\n- \*\*Description en jeu\*\* :\n" + bt3 + r"text\n(.*?)\n" + bt3,
            s2,
            re.S,
        )
    ]
    assert len(tier_blocks) == 27, f"Attendu 27 blocs de Tier droïdes, trouvé {len(tier_blocks)}"

    # §3 : Consoles Tactiques (normal, charges insuffisantes, fermeture) x 3 droïdes
    s3 = _section("## 3.")
    conv = {}
    for key, sub in (("T3", "### 3.1"), ("G0T0", "### 3.2"), ("HK47", "### 3.3")):
        b_norm, b_nochg, b_quit = _sub_blocks(s3, sub, 3)
        conv[f"TLK_DROID_CONV_{key}"] = b_norm
        conv[f"TLK_DROID_NOCHG_{key}"] = b_nochg
        conv[f"TLK_DROID_QUIT_{key}"] = b_quit

    # §4 : Mise à jour (4.0 commun + 4.1..4.3 en-tête Étape 1 & confirmation + 4.4 boutons [Voir détail] 1..9)
    s4 = _section("## 4.")
    lvl_invite, lvl_btn_conf, lvl_btn_back = _sub_blocks(s4, "### 4.0", 3)
    lvl = {
        "TLK_DROID_R_CONFIRM": lvl_btn_conf,
        "TLK_DROID_R_BACK": lvl_btn_back,
    }
    for key, sub in (("T3", "### 4.1"), ("G0T0", "### 4.2"), ("HK47", "### 4.3")):
        b_hdr, b_ok = _sub_blocks(s4, sub, 2)
        lvl[f"TLK_DROID_LVL_{key}"] = b_hdr
        lvl[f"TLK_DROID_LOK_{key}"] = b_ok
    lvl_btns = _sub_blocks(s4, "### 4.4", 9)
    for idx_btn, btn_txt in enumerate(lvl_btns, start=1):
        lvl[f"TLK_DROID_L{idx_btn}"] = btn_txt

    return {
        "unique_feats": unique_feats,
        "tier_blocks": tier_blocks,
        "conv": conv,
        "lvl": lvl,
        "lvl_invite": lvl_invite,
    }


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("'", " ").replace("\u2019", " ")
    return re.sub(r"\s+", " ", s.lower()).strip()


def read_csv_rows(path: Path) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.reader(fh))


def assert_no_literal_stars(table: TwoDA, name: str) -> None:
    """Vérifie la règle Bug #6 : aucune cellule ne doit contenir la chaîne littérale '****'."""
    for i, row in enumerate(table):
        for h in table.get_headers():
            if row.get_string(h) == "****":
                raise ValueError(f"{name} row {i} col '{h}' contains literal '****' (must be '')")


# ============================================================================
# 1. featgain.2da (budgets 22 / 18 / 15 sur 30 niveaux)
# ============================================================================

def _distribute_points(total_15: int, total_30: int, n_rows: int = 50, lvl1_val: int = 1) -> list[int]:
    """Répartit `total_15` points sur les niveaux 1..15 et `total_30 - total_15` sur 16..30
    (avec `lvl1_val` points garantis au niv. 1, puis cadence régulière)."""
    vals = [0] * n_rows
    vals[0] = lvl1_val
    rem15 = total_15 - lvl1_val
    for k in range(rem15):
        idx = 1 + int(round((k + 0.5) * 14 / rem15)) - 1
        idx = max(1, min(14, idx))
        while vals[idx] > 0 and idx < 14:
            idx += 1
        vals[idx] += 1
    rem30 = total_30 - total_15
    for k in range(rem30):
        idx = 15 + int(round((k + 0.5) * 15 / rem30)) - 1
        idx = max(15, min(29, idx))
        while vals[idx] > 0 and idx < 29:
            idx += 1
        vals[idx] += 1
    for idx in range(30, n_rows):
        vals[idx] = 1 if (idx % 2 == 0) else 0
    assert sum(vals[:15]) == total_15, (sum(vals[:15]), total_15)
    assert sum(vals[:30]) == total_30, (sum(vals[:30]), total_30)
    return vals


def build_featgain() -> TwoDA:
    fg = read_2da(REF_2DA / "featgain_tslrcm.2da")
    n = len(fg)
    # Budgets actés (§6) : Gardien/Maître/Maraudeur = 22 (11+11), Sentinelle/Prot./Assassin = 18 (9+9), Consulaire/MaîtreJedi/Seigneur = 15 (8+7)
    plan = {
        "jgd_reg": (11, 22),
        "jwm_reg": (11, 22),
        "sma_reg": (11, 22),
        "jsn_reg": (9, 18),
        "jwa_reg": (9, 18),
        "sas_reg": (9, 18),
        "jcn_reg": (8, 15),
        "jma_reg": (7, 15),
        "sld_reg": (7, 15),
    }
    for col, (t15, t30) in plan.items():
        if col in fg.get_headers():
            dist = _distribute_points(t15, t30, n)
            for i in range(n):
                fg.get_row(i).set_string(col, str(dist[i]))
    assert_no_literal_stars(fg, "featgain.2da")
    write_2da(fg, OVR_DIR / "featgain.2da")
    return fg


# ============================================================================
# 2. classpowergain.2da (budgets 12 / 16 / 24 sur 30 niveaux)
# ============================================================================

def _distribute_powers_no_empty_levels(
    total_15: int, total_30: int, feat_dist: list[int], n_rows: int = 50
) -> list[int]:
    """Répartit `total_15` pouvoirs sur les niveaux 2..15 et `total_30 - total_15` sur 16..30,
    avec strictement 0 pouvoir au niveau 1 (BUG-004 : ignoré par le moteur pour le PJ)
    et au moins 1 don ou 1 pouvoir à chaque niveau 2..30 (BUG-005 : évite le blocage level-up
    lors de la notification automatique des formes de sabre aux niveaux 11..14)."""
    vals = [0] * n_rows
    for start, end, budget in ((1, 15, total_15), (15, 30, total_30 - total_15)):
        # 1. Couvrir en priorité tous les niveaux sans don (feat_dist[i] == 0)
        empty_lvls = [i for i in range(start, end) if feat_dist[i] == 0]
        assert len(empty_lvls) <= budget, (
            f"Budget pouvoirs ({budget}) insuffisant pour couvrir {len(empty_lvls)} niveaux sans don ({start + 1}..{end})"
        )
        for i in empty_lvls:
            vals[i] = 1
        # 2. Répartir régulièrement les pouvoirs restants sur les autres niveaux du bloc
        rem = budget - len(empty_lvls)
        free_lvls = [i for i in range(start, end) if vals[i] == 0]
        for k in range(rem):
            pos = int(round((k + 0.5) * len(free_lvls) / rem)) - 1
            pos = max(0, min(len(free_lvls) - 1, pos))
            while vals[free_lvls[pos]] > 0 and pos < len(free_lvls) - 1:
                pos += 1
            vals[free_lvls[pos]] += 1
    for idx in range(30, n_rows):
        vals[idx] = 1 if (idx % 2 == 0) else 0
    assert vals[0] == 0, vals[0]
    assert sum(vals[:15]) == total_15, (sum(vals[:15]), total_15)
    assert sum(vals[:30]) == total_30, (sum(vals[:30]), total_30)
    assert all(feat_dist[i] + vals[i] >= 1 for i in range(1, 30)), "Niveau vide détecté en 2..30"
    return vals


def build_classpowergain(fg: TwoDA) -> TwoDA:
    pg = read_2da(REF_2DA / "classpowergain_tslrcm.2da")
    n = len(pg)
    # Classes Jedi de base : ligne 1 = 0 (BUG-004), quotas 12/16/24 sur 2..30 et 0 niveau vide 2..30 (BUG-005)
    base_jedi_plan = {
        "jgd": ("jgd_reg", 6, 12),
        "jsn": ("jsn_reg", 8, 16),
        "jcn": ("jcn_reg", 12, 24),
    }
    for col, (fg_col, t15, t30) in base_jedi_plan.items():
        if col in pg.get_headers():
            feat_dist = [int(fg.get_row(i).get_string(fg_col)) for i in range(n)]
            dist = _distribute_powers_no_empty_levels(t15, t30, feat_dist, n)
            for i in range(n):
                pg.get_row(i).set_string(col, str(dist[i]))
    # Classes de prestige : ligne 1 normale (= 1), car choisies en cours de partie
    prestige_plan = {
        "jwm": (6, 12, 1),
        "sma": (6, 12, 1),
        "jwa": (8, 16, 1),
        "sas": (8, 16, 1),
        "jma": (12, 24, 1),
        "sld": (12, 24, 1),
    }
    for col, (t15, t30, l1) in prestige_plan.items():
        if col in pg.get_headers():
            dist = _distribute_points(t15, t30, n, lvl1_val=l1)
            for i in range(n):
                pg.get_row(i).set_string(col, str(dist[i]))
    assert_no_literal_stars(pg, "classpowergain.2da")
    write_2da(pg, OVR_DIR / "classpowergain.2da")
    return pg


# ============================================================================
# 3. feat.2da + dialog.tlk (245 lignes TSLRCM intactes + 73 dons + 5 marqueurs)
# ============================================================================

ALL_LIST_COLS = [
    "scd_list", "sol_list", "sct_list",
    "jcn_list", "jgd_list", "jsn_list",
    "sas_list", "sld_list", "sma_list",
    "jwa_list", "jma_list", "jwm_list",
    "tec_list", "drx_list", "drc_list",
]
ALL_GRANT_COLS = [c.replace("_list", "_granted") for c in ALL_LIST_COLS] + [
    "jcn_pc_granted", "jgd_pc_granted", "jsn_pc_granted",
    "handmaiden", "baodur",
]

MARTIAL_PRESTIGE = ["jwm_list", "sma_list"]
HYBRID_PRESTIGE = ["jwa_list", "sas_list"]
CASTER_PRESTIGE = ["jma_list", "sld_list"]
ALL_JEDI_BASE = ["jgd_list", "jsn_list", "jcn_list"]
ALL_NON_MAGE = [
    "jgd_list", "jsn_list", "jwm_list", "sma_list", "jwa_list", "sas_list",
    "sol_list", "sct_list", "scd_list", "tec_list", "drc_list", "drx_list",
]
ALL_NON_DROID = [c for c in ALL_LIST_COLS if c not in ("drc_list", "drx_list")]
ALL_NON_MAGE_NON_DROID = [c for c in ALL_NON_MAGE if c not in ("drc_list", "drx_list")]


def _parse_min_level(prereq_txt: str) -> int:
    m = re.search(r"Niv\.\s*(\d+)\+", prereq_txt, re.I)
    return int(m.group(1)) if m else 0


def _allowed_classes_for_new_feat(label: str, cat: str, prereq_txt: str) -> tuple[list[str], int]:
    """Détermine les colonnes `*_list` autorisées et `minattackbonus` selon decisions_finales.md §6."""
    lbl = label.upper()
    c_n = norm(cat)
    p_n = norm(prereq_txt)
    rank = 3 if lbl.endswith("_3") else (2 if lbl.endswith("_2") else 1)

    # Affranchi de la Force : accordé automatiquement aux niv. 1/5/9 du Jedi Protecteur (jamais sélectionnable)
    if "UNBOUND_FORCE" in lbl:
        return [], 0

    # Spécialisations de caractéristique : réservées aux organiques (Option 3A Refonte Droïdes)
    if "caracteristique" in c_n:
        return ALL_NON_DROID, 0

    # Postures (Styles de combat)
    if "styles de combat" in c_n:
        if rank <= 2 or "DUEL" in lbl:
            return ALL_LIST_COLS, 0
        return ALL_NON_MAGE, 0

    # Éveil de Force (R3 : JMA/SLD + JCN bloqué par orreqfeat0=MOD_PRESTIGE_MAGE pour Kreia Niv. 15+)
    if "metamagie" in c_n or "eveil de force" in c_n:
        if "PROLONG" in lbl or rank == 1:
            return ALL_JEDI_BASE + MARTIAL_PRESTIGE + HYBRID_PRESTIGE + CASTER_PRESTIGE, 0
        if rank == 2:
            return ["jcn_list"] + CASTER_PRESTIGE, 0
        return CASTER_PRESTIGE + ["jcn_list"], 0

    # Spécialisations d'arme (8 familles) — gating strict Sabres / Mêlée / Distance / Droïdes
    if "specialisations" in c_n and "arme" in c_n or "spec_" in lbl.lower():
        if "SPEC_LASER" in lbl:
            if rank == 1:
                return ALL_JEDI_BASE + MARTIAL_PRESTIGE + HYBRID_PRESTIGE + CASTER_PRESTIGE, 0
            if rank == 2:
                return ["jgd_list", "jsn_list"] + MARTIAL_PRESTIGE + HYBRID_PRESTIGE, 0
            return MARTIAL_PRESTIGE, 0
        if any(k in lbl for k in ("SPEC_BLUNT", "SPEC_PRIM", "SPEC_VIBRO")):
            if rank == 1:
                return ALL_NON_DROID, 0
            if rank == 2:
                return ALL_NON_MAGE_NON_DROID, 0
            return MARTIAL_PRESTIGE + ["sol_list", "sct_list", "scd_list", "tec_list"], 0
        # 4 familles Distance (ASSAULT, HEAVY, TAC, ASSASSIN) : drx jusqu'à R2, drc jusqu'à R3
        if rank == 1:
            return ALL_LIST_COLS, 0
        if rank == 2:
            return ALL_NON_MAGE, 0
        return MARTIAL_PRESTIGE + ["sol_list", "sct_list", "scd_list", "tec_list", "drc_list"], 0

    # Armures (Juggernaut, Armure Tactique, Esquive Balistique) : ouverts I–III à toutes les classes organiques (droïdes exclus)
    if "armure" in c_n or "ARMOR_" in lbl:
        return ALL_NON_DROID, 0

    # Nouveaux dons utilitaires : Émissaire I–II réservé aux organiques, Infiltrateur/Sapeur à toutes les classes
    if "EMISSARY" in lbl:
        return ALL_NON_DROID, 0
    if "INFILTRATOR" in lbl or "SAPPER" in lbl:
        return ALL_LIST_COLS, 0

    if "tous sauf mages" in p_n:
        return ALL_NON_MAGE, 0
    return ALL_LIST_COLS, 0


# Icônes custom (assets/icones_dons/*.png -> Override/<resref>.tga, <= 16 car.)
CUSTOM_FEAT_ICONS: dict[str, tuple[str, str]] = {
    "MOD_GAMORREAN_1":   ("gamorrean01.png", "if_gamorrean01"),
    "MOD_GAMORREAN_2":   ("gamorrean02.png", "if_gamorrean02"),
    "MOD_GAMORREAN_3":   ("gamorrean03.png", "if_gamorrean03"),
    "MOD_ECHANI_1":      ("echani01.png",    "if_echani01"),
    "MOD_ECHANI_2":      ("echani02.png",    "if_echani02"),
    "MOD_ECHANI_3":      ("echani03.png",    "if_echani03"),
    "MOD_KRAITH_CON_1":  ("zabrak01.png",    "if_zabrak01"),
    "MOD_KRAITH_CON_2":  ("zabrak02.png",    "if_zabrak02"),
    "MOD_KRAITH_CON_3":  ("zabrak03.png",    "if_zabrak03"),
    "MOD_GAND_1":        ("gand01.png",      "if_gand01"),
    "MOD_GAND_2":        ("gand02.png",      "if_gand02"),
    "MOD_GAND_3":        ("gand03.png",      "if_gand03"),
    "MOD_MATUKAI_SAG_1": ("ithorian01.png",  "if_ithorian01"),
    "MOD_MATUKAI_SAG_2": ("ithorian02.png",  "if_ithorian02"),
    "MOD_MATUKAI_SAG_3": ("ithorian03.png",  "if_ithorian03"),
    "MOD_NOMI_1":        ("twilek01.png",    "if_twilek01"),
    "MOD_NOMI_2":        ("twilek02.png",    "if_twilek02"),
    "MOD_NOMI_3":        ("twilek03.png",    "if_twilek03"),
}


def _read_png_rgba(path: Path) -> tuple[int, int, bytes]:
    """Décode un PNG 8-bit RGB/RGBA non entrelacé en buffer RGBA top-to-bottom (stdlib uniquement)."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Fichier PNG invalide : {path}")
    pos = 8
    idat = bytearray()
    w = h = bd = ct = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            w, h, bd, ct, comp, flt, inter = struct.unpack(">IIBBBBB", chunk)
            if bd != 8 or ct not in (2, 6) or comp != 0 or flt != 0 or inter != 0:
                raise ValueError(f"Format PNG non supporté ({w}x{h}, bd={bd}, ct={ct}) : {path}")
        elif tag == b"IDAT":
            idat.extend(chunk)
        elif tag == b"IEND":
            break
    bpp = 4 if ct == 6 else 3
    stride = w * bpp
    raw = zlib.decompress(bytes(idat))
    out = bytearray(w * h * 4)
    prev = bytearray(stride)
    idx = 0
    for y in range(h):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx:idx + stride])
        idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        prev = row
        if bpp == 4:
            out[y * w * 4:(y + 1) * w * 4] = row
        else:
            for x in range(w):
                dst = (y * w + x) * 4
                out[dst:dst + 3] = row[x * 3:x * 3 + 3]
                out[dst + 3] = 255
    return w, h, bytes(out)


def _write_tga_bgra32(path: Path, width: int, height: int, rgba_top_to_bottom: bytes) -> None:
    """Écrit un TGA 32-bit BGRA non compressé (origine bas-gauche, desc=0x08) compatible KotOR 2 & KSE."""
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, width, height, 32, 0x08)
    stride = width * 4
    bgra = bytearray(width * height * 4)
    dst = 0
    for y in range(height - 1, -1, -1):
        row_start = y * stride
        for x in range(0, stride, 4):
            r, g, b, a = rgba_top_to_bottom[row_start + x:row_start + x + 4]
            bgra[dst] = b
            bgra[dst + 1] = g
            bgra[dst + 2] = r
            bgra[dst + 3] = a
            dst += 4
    path.write_bytes(header + bytes(bgra))


def build_custom_feat_icons() -> list[str]:
    """Convertit les icônes PNG de `assets/icones_dons/` en `.tga` 32-bit dans `Override/`."""
    generated: list[str] = []
    for feat_lbl, (png_name, resref) in CUSTOM_FEAT_ICONS.items():
        if len(resref) > 16:
            raise ValueError(f"ResRef d'icône > 16 caractères : {resref} ({feat_lbl})")
        src_png = ASSETS_FEAT_ICONS_DIR / png_name
        if not src_png.exists():
            raise FileNotFoundError(f"Icône custom introuvable : {src_png}")
        w, h, rgba = _read_png_rgba(src_png)
        _write_tga_bgra32(OVR_DIR / f"{resref}.tga", w, h, rgba)
        generated.append(f"{resref}.tga")
    print(f"[OK] {len(generated)} icônes custom converties en .tga -> Override/ ({', '.join(generated)})")
    return generated


def _pick_real_icon(label: str, cat: str) -> str:
    """Choisit une icône custom (si fournie) ou une vraie icône vanilla existante (évite carré gris et crash KSE)."""
    lbl = label.upper()
    if lbl in CUSTOM_FEAT_ICONS:
        return CUSTOM_FEAT_ICONS[lbl][1]
    rank = "03" if lbl.endswith("_3") else ("02" if lbl.endswith("_2") else "01")
    if "AMBIDEXTRY" in lbl:
        return f"if_2weap{rank}"
    if "DOUBLE_WEAPON" in lbl:
        return f"if_sfoc2wep{rank}"
    if "DUEL" in lbl:
        return f"if_duel{rank}"
    if "HEAVY_WEAPON" in lbl:
        return f"if_pattack{rank}"
    if "SPEC_LASER" in lbl:
        return f"if_sfoclsab{rank}"
    if "SPEC_PRIM" in lbl:
        return f"if_mcraftwp{rank}"
    if any(k in lbl for k in ("SPEC_ASSAULT", "SPEC_HEAVY", "SPEC_TAC", "SPEC_ASSASSIN")):
        return f"if_preshot{rank}"
    if "SPEC_" in lbl:
        return f"if_pattack{rank}"
    if "ARMOR_MED" in lbl:
        return f"if_mcraftar{rank}"
    if "ARMOR_" in lbl:
        return f"if_armprof{rank}"
    if "META_EMPOWER" in lbl:
        return "if_focalter"
    if "META_PENETRATE" in lbl:
        return "if_focmaster"
    if "META_EXTEND" in lbl:
        return "if_foccontr"
    if "ECHANI" in lbl:
        return "if_finesse02" if rank != "01" else "if_finesse01"
    if "GAMORREAN" in lbl:
        return f"if_pattack{rank}"
    if "KRAITH" in lbl:
        return "if_focboost"
    if "GAND" in lbl:
        return "if_focdemo"
    if "MATUKAI" in lbl:
        return "if_focsense"
    if "NOMI" in lbl:
        return "if_battlemed"
    if "UNBOUND_FORCE" in lbl:
        return "if_focaware"
    if "INFILTRATOR" in lbl:
        return f"if_cautious{rank}"
    if "SAPPER" in lbl:
        return f"if_gearhead{rank}"
    if "EMISSARY" in lbl:
        return f"if_empathy{rank}"
    return f"if_duel{rank}"


# 5 dons marqueurs internes (ajoutés APRÈS les 73 dons CSV pour préserver tous les index 245..317)
INTERNAL_MARKER_FEATS: list[tuple[str, str, str, str, dict[str, str]]] = [
    (
        "MOD_PRESTIGE_MAGE",
        "Voie des Arcanes",
        "Maîtrise avancée de la Force ouvrant l'accès au Rang III d'Éveil de Force (Maître Jedi, Seigneur Sith et Kreia Niv. 15+).",
        "if_focmaster",
        {"jma_granted": "1", "sld_granted": "1"},
    ),
    (
        "MOD_PRESTIGE_HYBRID",
        "Voie de l'Ombre",
        "Maîtrise tactique et furtive ouvrant l'accès aux dons de prestige hybrides (Protecteur, Assassin, Visas Niv. 15+ et spécialistes).",
        "if_focaware",
        {"jwa_granted": "1", "sas_granted": "1", "sct_granted": "1", "scd_granted": "1", "tec_granted": "1"},
    ),
    (
        "MOD_PRESTIGE_MARTIAL",
        "Voie Martiale",
        "Maîtrise martiale avancée ouvrant l'accès aux spécialisations d'armure de Rang III (Maître d'Armes, Maraudeur et Soldat).",
        "if_pattack03",
        {"jwm_granted": "1", "sma_granted": "1", "sol_granted": "1"},
    ),
    (
        "MOD_BOSS_RD",
        "Endurance d'Élite",
        "Résistance aux dégâts passive de sous-boss et de boss (RD 2 / 5 / 8 selon le palier de niveau).",
        "if_armprof03",
        {},
    ),
    (
        "MOD_BATTLE_PRECOG",
        "Prémonition du combat (Echani)",
        "Enseignement de la Servante : accorde passivement +10 % d'esquive au corps à corps (remplace le bonus SAG à la CA).",
        "if_finesse02",
        {},
    ),
]


def build_feats_and_tlk() -> tuple[TwoDA, dict[str, int]]:
    feat = read_2da(REF_2DA / "feat_tslrcm.2da")
    tlk = read_tlk(BASE_TLK)
    rows = read_csv_rows(CSV_FEATS)
    unarmed_schedule = {
        212: (4, 1),   # UNARMED_SPECIALIST_I (+1d4)
        213: (12, 1),  # UNARMED_SPECIALIST_II (+2d4)
        214: (19, 4),  # UNARMED_SPECIALIST_III (+3d4)
    }

    tmpl = {h: "" for h in feat.get_headers()}
    tmpl["icon"] = "if_duel01"
    tmpl["gainmultiple"] = "0"
    tmpl["effectsstack"] = "0"
    tmpl["allclassescanuse"] = "0"
    tmpl["toolscategories"] = "6"
    tmpl["hostilefeat"] = "0"
    tmpl["exclusion"] = "0x00"
    tmpl["pips"] = "1"
    for c in ALL_LIST_COLS:
        tmpl[c] = "4"

    # 1. Masquer les 28/29 dons supprimés SANS supprimer leurs lignes (compatibilité sauvegardes !)
    hidden_count = 0
    desc_col_idx = rows[0].index("Description (mod)") if rows and "Description (mod)" in rows[0] else -1
    vanilla_desc_updated = 0
    for r in rows[1:]:
        if len(r) < 7 or not r[0].strip().isdigit():
            continue
        fid = int(r[0].strip())
        mod_txt = r[6].strip().lower()
        if "supprim" in mod_txt and fid < len(feat):
            frow = feat.get_row(fid)
            for c in ALL_LIST_COLS:
                if c in feat.get_headers():
                    frow.set_string(c, "4")
            for c in ALL_GRANT_COLS:
                if c in feat.get_headers():
                    frow.set_string(c, "")
            frow.set_string("allclassescanuse", "0")
            hidden_count += 1
        elif desc_col_idx >= 0 and len(r) > desc_col_idx and r[desc_col_idx].strip() and fid < len(feat):
            desc_ref = len(tlk)
            description = r[desc_col_idx].strip()
            if fid in unarmed_schedule:
                description += (
                    "\n\nSans arme ni gants, un 20 naturel confirmé sur une attaque ordinaire peut donner "
                    "un double critique si le critique du mod se déclenche sur la même frappe."
                )
            tlk.add(sanitize_tlk(description))
            feat.get_row(fid).set_string("description", str(desc_ref))
            vanilla_desc_updated += 1

    # 1b. Calibrage B4-1 : Spécialiste combat à mains nues plafonné au Rang III (+3d4) et harmonisé Prestige
    base_jedi_grants = ("jcn_granted", "jgd_granted", "jsn_granted", "handmaiden", "baodur")
    prestige_grants = ("sas_granted", "sld_granted", "sma_granted", "jwa_granted", "jma_granted", "jwm_granted")
    for fid, (base_lvl, prest_lvl) in unarmed_schedule.items():
        if fid < len(feat):
            frow = feat.get_row(fid)
            for c in base_jedi_grants:
                if c in feat.get_headers():
                    frow.set_string(c, str(base_lvl))
            for c in prestige_grants:
                if c in feat.get_headers():
                    frow.set_string(c, str(prest_lvl))

    # 1c. Renommer les anciens dons XXXFORCE_CAMOFLAGE (97, 141, 142) en Spectre de la Force I-III par cohérence TLK
    for fid, nm in ((97, "Spectre de la Force I"), (141, "Spectre de la Force II"), (142, "Spectre de la Force III")):
        if fid < len(feat):
            nref = len(tlk)
            tlk.add(nm)
            feat.get_row(fid).set_string("name", str(nref))

    # 1d. Ports d'armure indépendants (0 cascade, 1 seul don) & gratuits Niv. 1 par classe (décision 06/12) :
    #     Soldat = Légère + Interm. + Lourde | Gardien = Lourde | Sentinelle/Tech = Interm. | Consulaire/Voyou/Éclaireur = Légère
    armor_prof_specs = {
        5: (
            ("sol", "jcn", "scd", "sct"),
            "Conditions :\nAucune\n\nCe don permet de porter une armure légère, ce qui est impossible quand on ne l'a pas. Wookies et droïdes n'ont pas droit à l'armure.",
        ),  # ARMOUR_PROF_LIGHT
        6: (
            ("sol", "jsn", "tec"),
            "Conditions :\nAucune\n\nCe don permet de porter une armure intermédiaire, ce qui est impossible quand on ne l'a pas. Wookies et droïdes n'ont pas droit à l'armure.",
        ),  # ARMOUR_PROF_MEDIUM
        4: (
            ("sol", "jgd"),
            "Conditions :\nAucune\n\nCe don permet de porter une armure lourde, ce qui est impossible quand on ne l'a pas. Wookies et droïdes n'ont pas droit à l'armure.",
        ),  # ARMOUR_PROF_HEAVY
    }
    feat_headers = set(feat.get_headers())
    for fid, (grant_prefixes, desc_txt) in armor_prof_specs.items():
        if fid < len(feat):
            frow = feat.get_row(fid)
            # Supprimer la cascade (3 dons autonomes)
            frow.set_string("prereqfeat1", "")
            frow.set_string("prereqfeat2", "")
            frow.set_string("successor", "")
            frow.set_string("pips", "1")
            # Mettre à jour la description TLK (sans mention de prérequis/cascade)
            dref = len(tlk)
            tlk.add(sanitize_tlk(desc_txt))
            frow.set_string("description", str(dref))
            # Réinitialiser toutes les classes : 1 pour organiques, 4 pour droïdes, -1 pour tous les *_granted
            for col in ALL_LIST_COLS:
                if col in feat_headers:
                    frow.set_string(col, "4" if col in ("drx_list", "drc_list") else "1")
            for gcol in ALL_GRANT_COLS:
                if gcol in feat_headers and gcol not in ("handmaiden", "baodur"):
                    frow.set_string(gcol, "-1")
            # Appliquer les octrois gratuits Niv. 1 exacts (incluant *_pc_granted pour jgd/jsn/jcn)
            for pref in grant_prefixes:
                if f"{pref}_list" in feat_headers:
                    frow.set_string(f"{pref}_list", "3")
                if f"{pref}_granted" in feat_headers:
                    frow.set_string(f"{pref}_granted", "1")
                if f"{pref}_pc_granted" in feat_headers:
                    frow.set_string(f"{pref}_pc_granted", "1")

    # 1e. Refonte dons secondaires / utilitaires (07/12) :
    #     - PRECISE_SHOT_I..III (240..242) : mincharlevel = 1 / 8 / 15, successor retiré sur 242
    #     - PRECISE_SHOT_IV..V (243..244), REGENERATE_FORCE_POINTS (143) & 19 vieux dons masqués (*_list=4, *_granted="")
    #     - REGENERATE_VITALITY_POINTS (196, Don QoL hors combat) : organiques seuls dès Niv. 4 (drx/drc=4)
    for fid, mlvl in ((240, "1"), (241, "8"), (242, "15")):
        if fid < len(feat):
            feat.get_row(fid).set_string("mincharlevel", mlvl)
    if len(feat) > 242:
        feat.get_row(242).set_string("successor", "")

    explicit_hide_ids = (
        7, 10, 12, 13, 21, 22, 117, 118, 119, 120, 121, 122,
        143, 183, 184, 185, 186, 187, 188, 189, 243, 244,
    )
    for fid in explicit_hide_ids:
        if fid < len(feat):
            frow = feat.get_row(fid)
            for col in ALL_LIST_COLS:
                if col in feat_headers:
                    frow.set_string(col, "4")
            for gcol in ALL_GRANT_COLS:
                if gcol in feat_headers:
                    frow.set_string(gcol, "")
            frow.set_string("allclassescanuse", "0")

    if len(feat) > 196:
        r_qol = feat.get_row(196)
        r_qol.set_string("mincharlevel", "4")
        r_qol.set_string("allclassescanuse", "0")
        for col in ALL_LIST_COLS:
            if col in feat_headers:
                r_qol.set_string(col, "4" if col in ("drx_list", "drc_list") else "1")

    # 2. Recenser les 73 dons CSV historiques + 5 marqueurs internes + 9 dons droïdes + 6 dons utilitaires
    #    (les 6 dons utilitaires sont placés APRÈS les 9 dons droïdes -> index 332..337, 0 décalage sur 0..331 !)
    UTILITY_NEW_FEATS = {
        "MOD_INFILTRATOR_1", "MOD_INFILTRATOR_2",
        "MOD_SAPPER_1", "MOD_SAPPER_2",
        "MOD_EMISSARY_1", "MOD_EMISSARY_2",
    }
    feat_ids: dict[str, int] = {}
    new_rows_data: list[tuple[int, list[str]]] = []
    utility_raw_rows: list[list[str]] = []
    next_id = len(feat)
    for r in rows[1:]:
        if not r or not r[0].startswith("nouveau"):
            continue
        label = r[1].strip()
        if label in UTILITY_NEW_FEATS:
            utility_raw_rows.append(r)
            continue
        feat_ids[label] = next_id
        new_rows_data.append((next_id, r))
        next_id += 1

    marker_rows_data: list[tuple[int, tuple[str, str, str, str, dict[str, str]]]] = []
    for mspec in INTERNAL_MARKER_FEATS:
        feat_ids[mspec[0]] = next_id
        marker_rows_data.append((next_id, mspec))
        next_id += 1

    # Réserver les 9 index des dons uniques droïdes (323..331) puis assigner les 6 dons utilitaires (332..337)
    utility_start_id = next_id + 9
    utility_rows_data: list[tuple[int, list[str]]] = []
    for idx_u, r in enumerate(utility_raw_rows):
        ufid = utility_start_id + idx_u
        feat_ids[r[1].strip()] = ufid
        utility_rows_data.append((ufid, r))

    id_prest_mage = feat_ids["MOD_PRESTIGE_MAGE"]
    id_prest_hyb = feat_ids["MOD_PRESTIGE_HYBRID"]
    id_prest_mart = feat_ids["MOD_PRESTIGE_MARTIAL"]

    # 2b. Esquive Totale (FEAT_EVASION, ligne 125) :
    #     Sélectionnable dès Niv. 15 pour JWA, SAS et Visas (jsn_list=1 verrouillé par MOD_PRESTIGE_HYBRID).
    #     Mira conserve sct_granted="6".
    if len(feat) > 125:
        ev_row = feat.get_row(125)
        ev_row.set_string("jwa_list", "1")
        ev_row.set_string("sas_list", "1")
        ev_row.set_string("jsn_list", "1")
        ev_row.set_string("mincharlevel", "15")
        ev_row.set_string("prereqfeat2", str(id_prest_hyb))

    # Prérequis Rang I (port d'armure 4/5/6 & maîtrise d'arme 39/40/43/44)
    r1_prereq_exact: dict[str, str] = {
        "MOD_ARMOR_LIGHT_1": "5",   # ARMOUR_PROF_LIGHT
        "MOD_ARMOR_MED_1":   "6",   # ARMOUR_PROF_MEDIUM
        "MOD_ARMOR_HEAVY_1": "4",   # ARMOUR_PROF_HEAVY
        "MOD_SPEC_BLUNT_1":  "44",  # WEAPON_PROF_MELEE_WEAPONS
        "MOD_SPEC_PRIM_1":   "44",  # WEAPON_PROF_MELEE_WEAPONS
        "MOD_SPEC_VIBRO_1":  "44",  # WEAPON_PROF_MELEE_WEAPONS
        "MOD_SPEC_LASER_1":  "43",  # WEAPON_PROF_LIGHTSABER
    }
    r1_prereq_or_ranged = {
        "MOD_SPEC_ASSAULT_1", "MOD_SPEC_HEAVY_1", "MOD_SPEC_TAC_1", "MOD_SPEC_ASSASSIN_1",
    }
    unbound_grant_lvls = {
        "MOD_UNBOUND_FORCE_1": "1",
        "MOD_UNBOUND_FORCE_2": "5",
        "MOD_UNBOUND_FORCE_3": "9",
    }

    for fid, r in new_rows_data:
        label = r[1].strip()
        nom = r[2].strip()
        cat = r[3].strip()
        prereq = r[4].strip()
        desc_mod = (
            r[desc_col_idx].strip()
            if desc_col_idx >= 0 and len(r) > desc_col_idx and r[desc_col_idx].strip()
            else (r[6].strip() or r[5].strip())
        )

        name_ref = len(tlk)
        tlk.add(sanitize_tlk(nom))
        desc_ref = len(tlk)
        tlk.add(sanitize_tlk(desc_mod))

        entry = dict(tmpl)
        entry["label"] = label
        entry["name"] = str(name_ref)
        entry["description"] = str(desc_ref)
        entry["icon"] = _pick_real_icon(label, cat)

        min_lvl = _parse_min_level(prereq)
        if min_lvl > 1 and label not in unbound_grant_lvls:
            entry["mincharlevel"] = str(min_lvl)

        # Chaînage exact vanilla KotOR 2
        if label.endswith("_1") and (label[:-2] + "_2") in feat_ids:
            entry["successor"] = str(feat_ids[label[:-2] + "_2"])
            entry["pips"] = "1"
        elif label.endswith("_2") and (label[:-2] + "_1") in feat_ids:
            entry["prereqfeat1"] = str(feat_ids[label[:-2] + "_1"])
            if (label[:-2] + "_3") in feat_ids:
                entry["successor"] = str(feat_ids[label[:-2] + "_3"])
            entry["pips"] = "2"
        elif label.endswith("_3") and (label[:-2] + "_2") in feat_ids:
            if (label[:-2] + "_1") in feat_ids:
                entry["prereqfeat1"] = str(feat_ids[label[:-2] + "_1"])
                entry["prereqfeat2"] = str(feat_ids[label[:-2] + "_2"])
            else:
                entry["prereqfeat1"] = str(feat_ids[label[:-2] + "_2"])
            entry["pips"] = "3"
        else:
            entry["pips"] = "1"

        # Prérequis R1 (armures & armes) : placés dans prereqfeat2 (JAMAIS prereqfeat1),
        # car le GUI de montée de niveau KotOR 2 utilise prereqfeat1 pour grouper les rangs sur une même ligne
        # (convention vanilla : SUPER_WEAPON_FOCUS_LIGHTSABER_I, PRECISE_SHOT_IV).
        if label in r1_prereq_exact:
            entry["prereqfeat2"] = r1_prereq_exact[label]
        elif label in r1_prereq_or_ranged:
            entry["orreqfeat0"] = "39"  # WEAPON_PROF_BLASTER
            entry["orreqfeat1"] = "40"  # WEAPON_PROF_BLASTER_RIFLE

        # Verrous prestige compagnons Kreia (via orreqfeat0 ; les 3 arbres d'armures sont ouverts à tous les organiques)
        if label in ("MOD_META_EMPOWER_3", "MOD_META_PENETRATE_3"):
            entry["orreqfeat0"] = str(id_prest_mage)

        # Affranchi de la Force I–III : octroyé automatiquement au Jedi Protecteur aux niv. 1 / 5 / 9
        if label in unbound_grant_lvls:
            entry["jwa_granted"] = unbound_grant_lvls[label]

        allowed_cols, min_bab = _allowed_classes_for_new_feat(label, cat, prereq)
        for c in allowed_cols:
            if c in entry:
                entry[c] = "1"
        if min_bab > 0:
            entry["minattackbonus"] = str(min_bab)

        feat.add_row(str(fid), entry)

    # 3. Ajouter les 5 dons marqueurs internes
    for fid, (mlbl, mname, mdesc, micon, mgrants) in marker_rows_data:
        name_ref = len(tlk)
        tlk.add(mname)
        desc_ref = len(tlk)
        tlk.add(mdesc)
        entry = dict(tmpl)
        entry["label"] = mlbl
        entry["name"] = str(name_ref)
        entry["description"] = str(desc_ref)
        entry["icon"] = micon
        for gcol, glvl in mgrants.items():
            if gcol in entry:
                entry[gcol] = glvl
        feat.add_row(str(fid), entry)

    # 4. Refonte Droïdes : masquer CLASS_SKILL_DEMOLITIONS (185) pour drx/drc + ajouter les 3×3 Dons uniques droïdes
    r_csd = feat.get_row(185)
    if r_csd.get_string("label") == "CLASS_SKILL_DEMOLITIONS":
        r_csd.set_string("drx_list", "4")
        r_csd.set_string("drc_list", "4")

    drd_texts = load_droid_texts()
    uf = drd_texts["unique_feats"]
    droid_unique_specs = [
        ("MOD_T3_UNIQUE_1", "Surcharge Astromécano I", uf["Surcharge Astromécano I"], "if_droidupg01", "1"),
        ("MOD_T3_UNIQUE_2", "Surcharge Astromécano II", uf["Surcharge Astromécano II"], "if_droidupg02", "2"),
        ("MOD_T3_UNIQUE_3", "Surcharge Astromécano III", uf["Surcharge Astromécano III"], "if_droidupg03", "3"),
        ("MOD_G0T0_UNIQUE_1", "Réseau de l'Échange I", uf["Réseau de l'Échange I"], "if_focsense", "1"),
        ("MOD_G0T0_UNIQUE_2", "Réseau de l'Échange II", uf["Réseau de l'Échange II"], "if_focaware", "2"),
        ("MOD_G0T0_UNIQUE_3", "Réseau de l'Échange III", uf["Réseau de l'Échange III"], "if_focmaster", "3"),
        ("MOD_HK47_UNIQUE_1", "Protocole d'Assassinat I", uf["Protocole d'Assassinat I"], "if_sniper01", "1"),
        ("MOD_HK47_UNIQUE_2", "Protocole d'Assassinat II", uf["Protocole d'Assassinat II"], "if_sniper02", "2"),
        ("MOD_HK47_UNIQUE_3", "Protocole d'Assassinat III", uf["Protocole d'Assassinat III"], "if_sniper03", "3"),
    ]
    for dlbl, dname, ddesc, dicon, dpips in droid_unique_specs:
        fid = len(feat)
        feat_ids[dlbl] = fid
        name_ref = len(tlk)
        tlk.add(dname)
        desc_ref = len(tlk)
        tlk.add(ddesc)
        entry = dict(tmpl)
        entry["label"] = dlbl
        entry["name"] = str(name_ref)
        entry["description"] = str(desc_ref)
        entry["icon"] = dicon
        entry["pips"] = dpips
        feat.add_row(str(fid), entry)

    # 5. Ajouter les 6 nouveaux dons utilitaires (Infiltrateur I–II, Sapeur I–II, Émissaire I–II -> index 332..337)
    for fid, r in utility_rows_data:
        label = r[1].strip()
        nom = r[2].strip()
        cat = r[3].strip()
        prereq = r[4].strip()
        desc_mod = (
            r[desc_col_idx].strip()
            if desc_col_idx >= 0 and len(r) > desc_col_idx and r[desc_col_idx].strip()
            else (r[6].strip() or r[5].strip())
        )
        name_ref = len(tlk)
        tlk.add(sanitize_tlk(nom))
        desc_ref = len(tlk)
        tlk.add(sanitize_tlk(desc_mod))
        entry = dict(tmpl)
        entry["label"] = label
        entry["name"] = str(name_ref)
        entry["description"] = str(desc_ref)
        entry["icon"] = _pick_real_icon(label, cat)
        min_lvl = _parse_min_level(prereq)
        if min_lvl > 1:
            entry["mincharlevel"] = str(min_lvl)
        if label.endswith("_1") and (label[:-2] + "_2") in feat_ids:
            entry["successor"] = str(feat_ids[label[:-2] + "_2"])
            entry["pips"] = "1"
        elif label.endswith("_2") and (label[:-2] + "_1") in feat_ids:
            entry["prereqfeat1"] = str(feat_ids[label[:-2] + "_1"])
            entry["pips"] = "2"
        allowed_cols, _ = _allowed_classes_for_new_feat(label, cat, prereq)
        for c in allowed_cols:
            if c in entry:
                entry[c] = "1"
        feat.add_row(str(fid), entry)

    assert_no_literal_stars(feat, "feat.2da")
    write_2da(feat, OVR_DIR / "feat.2da")
    write_tlk(tlk, OUT_DIR / "dialog.tlk")
    (OUT_DIR / "feat_ids.json").write_text(json.dumps(feat_ids, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"[OK] feat.2da ({len(feat)} rows: {hidden_count} masqués, {len(new_rows_data) + len(utility_rows_data)} dons + "
        f"{len(marker_rows_data)} marqueurs ajoutés) + dialog.tlk ({len(tlk)} entrées)"
    )
    return feat, feat_ids


# ============================================================================
# 4. baseitems.2da (Armes.csv + Armures.csv + Variantes 1M Gamoréen II)
# ============================================================================

ARMOR_BASEITEM_MAP = {
    "Armor_Class_4": (5, 10),
    "Armor_Class_5": (6, 8),
    "Armor_Class_6": (7, 5),
    "Armor_Class_7": (8, 4),
    "Armor_Class_8": (10, 1),
    "Armor_Class_9": (11, 0),
    # Blindages droïdes (baseitems 66/67/68) alignés Variante C3 (Refonte Droïdes)
    "Droid_Light_Plating": (5, 10),
    "Droid_Medium_Plating": (7, 5),
    "Droid_Heavy_Plating": (10, 1),
    "Armor_Armd_Flight_Suit": (6, 8),
    "Armor_Zeison_Sha": (5, 10),
}

GAMORREAN_MIRROR_LABELS = [
    "Quarter_Staff",
    "Double_Bladed_Sword",
    "Vibro_Double_Blade",
    "Double_Bladed_Lightsaber",
    "Blaster_Rifle",
    "Blaster_Carbine",
    "Repeating_Blaster",
    "Heavy_Repeating_Blaster",
    "Disrupter_Rifle",
    "Sonic_Rifle",
    "Ion_Rifle",
    "Bowcaster",
    "Vibro_Sword",
    "Gammorean_Battleaxe",
    "Force_Pike",
    "Wookie_Warblade",
]

MELEE_2H_BASEITEMS = (
    "Vibro_Sword",
    "Gammorean_Battleaxe",
    "Force_Pike",
)

WEAPON_CSV_TO_BASEITEM = {
    "blaster carbines": "Blaster_Carbine",
    "blaster rifles": "Blaster_Rifle",
    "bowcasters": "Bowcaster",
    "repeating blasters": "Repeating_Blaster",
    "heavy repeating blasters": "Heavy_Repeating_Blaster",
    "disruptor rifles": "Disrupter_Rifle",
    "ion rifles": "Ion_Rifle",
    "sonic rifles": "Sonic_Rifle",
    "blaster pistols": "Blaster_Pistol",
    "heavy blasters": "Heavy_Blaster",
    "hold out blasters": "Hold_Out_Blaster",
    "disruptor pistols": "Disrupter_Pistol",
    "ion blasters": "Ion_Blaster",
    "sonic pistols": "Sonic_Pistol",
    "stun batons": "Stun_Baton",
    "short swords (craftable)": "Short_Sword",
    "vibroblades": "Vibro_Blade",
    "long swords (craftable)": "Long_Sword",
    "gamorrean battleaxes": "Gammorean_Battleaxe",
    "vibroswords (craftable)": "Vibro_Sword",
    "quarterstaffs": "Quarter_Staff",
    "force pikes": "Force_Pike",
    "double-bladed sword": "Double_Bladed_Sword",
    "vibro double-blades (craftable)": "Vibro_Double_Blade",
    "wookiee warblades": "Wookie_Warblade",
    "short light saber": "Short_Lightsaber",
    "light saber": "Lightsaber",
    "double light saber": "Double_Bladed_Lightsaber",
}


def build_baseitems(feat_ids: dict[str, int]) -> TwoDA:
    bi = read_2da(REF_2DA / "baseitems_tslrcm.2da")
    by_label = {bi.get_row(i).get_string("label"): i for i in range(len(bi))}

    # Les armures intermédiaires et lourdes exigent seulement le don de leur catégorie.
    armor_proficiencies = {
        "Armor_Class_6": "6",
        "Armor_Class_7": "6",
        "Armor_Class_8": "4",
        "Armor_Class_9": "4",
    }
    arm_updated = 0
    for lbl, (ac, max_dex) in ARMOR_BASEITEM_MAP.items():
        if lbl in by_label:
            r = bi.get_row(by_label[lbl])
            r.set_string("baseac", str(ac))
            r.set_string("dexbonus", str(max_dex))
            if lbl == "Armor_Zeison_Sha":
                r.set_string("itemtype", "31")
            if lbl in armor_proficiencies:
                r.set_string("reqfeat0", armor_proficiencies[lbl])
                for col in ("reqfeat1", "reqfeat2", "reqfeat3", "reqfeat4"):
                    r.set_string(col, "")
            arm_updated += 1

    weap_rows = read_csv_rows(CSV_WEAPONS)
    weap_updated = 0
    for r in weap_rows[1:]:
        if len(r) < 4:
            continue
        key = r[0].strip().lower()
        lbl = WEAPON_CSV_TO_BASEITEM.get(key)
        if not lbl or lbl not in by_label:
            continue
        m_dice = re.search(r"(\d+)d(\d+)", r[1])
        m_crit = re.search(r"(\d+)-20\s*,\s*x(\d+)", r[3])
        brow = bi.get_row(by_label[lbl])
        if m_dice:
            brow.set_string("numdice", m_dice.group(1))
            brow.set_string("dietoroll", m_dice.group(2))
        if m_crit:
            threat = 21 - int(m_crit.group(1))
            brow.set_string("critthreat", str(threat))
            brow.set_string("crithitmult", m_crit.group(2))
        weap_updated += 1

    for lbl in MELEE_2H_BASEITEMS:
        if lbl in by_label:
            brow = bi.get_row(by_label[lbl])
            brow.set_string("equipableslots", "0x00010")
            brow.set_string("weaponwield", "2")
            brow.set_string("weaponsize", "4")

    if len(bi) > 81:
        bi.get_row(81).set_string("droidorhuman", "0")

    mirror_map: dict[str, int] = {}
    if "Blaster_Pistol" in by_label:
        src_row = bi.get_row(by_label["Blaster_Pistol"])
        ml_dict = {h: src_row.get_string(h) for h in bi.get_headers()}
        ml_dict.update({
            "name": "74505",
            "label": "Mining_Laser",
            "defaulticon": "iw_gun",
            "numdice": "1",
            "dietoroll": "7",
            "critthreat": "1",
            "crithitmult": "2",
            "basecost": "0.2",
            "storepanelsort": "40",
        })
        ml_idx = len(bi)
        bi.add_row(str(ml_idx), ml_dict)
        mirror_map["Mining_Laser"] = ml_idx

    if "Blaster_Rifle" in by_label:
        src_row = bi.get_row(by_label["Blaster_Rifle"])
        aml_dict = {h: src_row.get_string(h) for h in bi.get_headers()}
        aml_dict.update({
            "name": "74333",
            "label": "Adv_Mining_Laser",
            "defaulticon": "iw_gun",
            "numdice": "1",
            "dietoroll": "11",
            "critthreat": "2",
            "crithitmult": "2",
            "basecost": "0.2",
            "storepanelsort": "45",
        })
        aml_idx = len(bi)
        bi.add_row(str(aml_idx), aml_dict)
        mirror_map["Adv_Mining_Laser"] = aml_idx

    gam2_id = feat_ids.get("MOD_GAMORREAN_2") or feat_ids.get("MOD_GAMORRAN_2")
    assert gam2_id is not None, f"MOD_GAMORREAN_2 introuvable dans {list(feat_ids.keys())[:10]}"
    for lbl in GAMORREAN_MIRROR_LABELS:
        if lbl not in by_label:
            continue
        src_idx = by_label[lbl]
        src_row = bi.get_row(src_idx)
        new_dict = {h: src_row.get_string(h) for h in bi.get_headers()}
        new_lbl = f"{lbl}_1M"
        new_dict["label"] = new_lbl
        new_dict["equipableslots"] = "0x00030"
        is_ranged = new_dict.get("rangedweapon") == "1"
        new_dict["weaponwield"] = "4" if is_ranged else "2"  # 4 = pistolet 1M (distance), 2 = lame 1M (mêlée)
        new_dict["weaponsize"] = "3"
        new_dict["reqfeat0"] = str(gam2_id)
        for rf_col in ("reqfeat1", "reqfeat2", "reqfeat3", "reqfeat4"):
            if rf_col in new_dict:
                new_dict[rf_col] = ""
        new_idx = len(bi)
        bi.add_row(str(new_idx), new_dict)
        mirror_map[lbl] = new_idx

    # Variante 1M dédiée pour Adv_Mining_Laser (Laser de forage évolué, 101per.mod)
    if "Adv_Mining_Laser" in mirror_map:
        aml_src = bi.get_row(mirror_map["Adv_Mining_Laser"])
        aml_1m = {h: aml_src.get_string(h) for h in bi.get_headers()}
        aml_1m["label"] = "Adv_Mining_Laser_1M"
        aml_1m["equipableslots"] = "0x00030"
        aml_1m["weaponwield"] = "4"
        aml_1m["weaponsize"] = "3"
        aml_1m["reqfeat0"] = str(gam2_id)
        for rf_col in ("reqfeat1", "reqfeat2", "reqfeat3", "reqfeat4"):
            if rf_col in aml_1m:
                aml_1m[rf_col] = ""
        aml_1m_idx = len(bi)
        bi.add_row(str(aml_1m_idx), aml_1m)
        mirror_map["Adv_Mining_Laser_1M"] = aml_1m_idx

    if "Stun_Baton" in by_label:
        src_row = bi.get_row(by_label["Stun_Baton"])
        pt_dict = {h: src_row.get_string(h) for h in bi.get_headers()}
        pt_dict["label"] = "Plasma_Torch"
        pt_dict["numdice"] = "1"
        pt_dict["dietoroll"] = "1"
        pt_dict["critthreat"] = "1"
        pt_dict["crithitmult"] = "2"
        pt_idx = len(bi)
        bi.add_row(str(pt_idx), pt_dict)
        mirror_map["Plasma_Torch"] = pt_idx

    critical_profiles = {}
    for index in range(len(bi)):
        row = bi.get_row(index)
        damage_type = int(row.get_string("damageflags") or "0")
        if not damage_type:
            continue
        critical_profiles[index] = {
            "threat": int(row.get_string("critthreat") or "0"),
            "multiplier": int(row.get_string("crithitmult") or "2"),
            "damage_type": damage_type,
        }
        row.set_string("critthreat", "0")
    critical_profiles[-1] = {"threat": 2, "multiplier": 2, "damage_type": 1}
    (OUT_DIR / "critical_profiles.json").write_text(json.dumps(critical_profiles, indent=2) + "\n", encoding="utf-8")

    assert_no_literal_stars(bi, "baseitems.2da")
    write_2da(bi, OVR_DIR / "baseitems.2da")
    (OUT_DIR / "baseitem_1m_map.json").write_text(json.dumps(mirror_map, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] baseitems.2da ({len(bi)} rows: {arm_updated} armures, {weap_updated} armes, {len(mirror_map)} variantes 1M Gamoréen II reqfeat0={gam2_id})")
    return bi


# ============================================================================
# 5. spells.2da (forbiditemmask + coûts PF + Festin de mort L3 + Cicatrice I–III)
# ============================================================================

ARMOR_MASK_MAP = [
    (("armure interdite", "interdite", "robe"), "0x003f"),
    (("armure legere", "legere"), "0x003c"),
    (("armure moyenne", "intermediaire", "moyenne"), "0x0030"),
    (("armure lourde", "lourde"), "0x0000"),
]

# Overrides de masque par rang (Restriction d'armure graduelle 06/12 — 9 lignées avec fallback scripté) :
# Tous les rangs L1/L2/L3 de chaque lignée sont ouverts jusqu'à l'armure max du Rang 1 dans spells.2da,
# puis k_sp1_generic rétrograde l'effet et rembourse la différence de PF selon Ov_GetArmorTier(oCaster).
PER_SPELL_ARMOR_MASK: dict[str, str] = {
    # 1. Vitesse (L1-L2 Légère, L3 Bure -> max L1 = Légère 0x003c)
    "FORCE_POWER_SPEED_BURST":         "0x003c",
    "FORCE_POWER_KNIGHT_SPEED":        "0x003c",
    "FORCE_POWER_SPEED_MASTERY":       "0x003c",
    # 2. Poussée / Tourbillon / Vague (L1 Lourde, L2-L3 Interm. -> max L1 = Lourde 0x0000)
    "FORCE_POWER_FORCE_PUSH":          "0x0000",
    "FORCE_POWER_FORCE_WHIRLWIND":     "0x0000",
    "FORCE_POWER_FORCE_WAVE":          "0x0000",
    # 3. Terreur / Horreur / Insanité (L1 Lourde, L2 Interm., L3 Légère -> max L1 = Lourde 0x0000)
    "FORCE_POWER_FEAR":                "0x0000",
    "FORCE_POWER_HORROR":              "0x0000",
    "FORCE_POWER_INSANITY":            "0x0000",
    # 4. Blessure / Étouffement / Mise à mort (L1-L2 Lourde, L3 Bure -> max L1 = Lourde 0x0000)
    "FORCE_POWER_WOUND":               "0x0000",
    "FORCE_POWER_CHOKE":               "0x0000",
    "FORCE_POWER_KILL":                "0x0000",
    # 5. Étourdissement / Stase / Champ de stase (L1 Lourde, L2 Interm., L3 Bure -> max L1 = Lourde 0x0000)
    "FORCE_POWER_STUN":                "0x0000",
    "FORCE_POWER_STASIS":              "0x0000",
    "FORCE_POWER_MASS_STASIS":         "0x0000",
    # 6. Choc / Foudre / Tempête de Force (L1 Interm., L2 Légère, L3 Bure -> max L1 = Interm. 0x0030)
    "FORCE_POWER_SHOCK":               "0x0030",
    "FORCE_POWER_LIGHTNING":           "0x0030",
    "FORCE_POWER_FORCE_STORM":         "0x0030",
    # 7. Étourdissement / Désact. / Destr. droïde (L1 Lourde, L2-L3 Interm. -> max L1 = Lourde 0x0000)
    "FORCE_POWER_DROID_STUN":          "0x0000",
    "FORCE_POWER_DROID_DISABLE":       "0x0000",
    "FORCE_POWER_DROID_DESTROY":       "0x0000",
    # 8. Lenteur / Affliction / Peste (L1 Lourde, L2-L3 Interm. -> max L1 = Lourde 0x0000)
    "FORCE_POWER_SLOW":                "0x0000",
    "FORCE_POWER_AFFLICTION":          "0x0000",
    "FORCE_POWER_PLAGUE":              "0x0000",
    # 9. Cri de Force I-III (L1 Interm., L2-L3 Légère -> max L1 = Interm. 0x0030)
    "FORCE_POWER_FORCE_SCREAM":          "0x0030",
    "FORCE_POWER_IMPROVED_FORCE_SCREAM": "0x0030",
    "FORCE_POWER_MASTER_FORCE_SCREAM":   "0x0030",
    # 10. Méditation de combat I-III (L1 Lourde, L2 Interm., L3 Légère -> max L1 = Lourde 0x0000)
    "FORCE_POWER_BATTLE_MEDITATION_PC":          "0x0000",
    "FORCE_POWER_IMPROVED_BATTLE_MEDITATION_PC": "0x0000",
    "FORCE_POWER_MASTER_BATTLE_MEDITATION_PC":   "0x0000",
}

ALL_SPELL_CLASS_COLS = (
    "guardian", "consular", "sentinel",
    "weapmstr", "jedimaster", "watchman",
    "marauder", "sithlord", "assassin",
)

# Mapping exhaustif & vérifié : clé VO normalisée (Spé Pouvoirs.csv) -> labels EXACTS dans spells.2da
POWER_FAMILY_SPELLS: list[tuple[str, list[str]]] = [
    ("force aura",            ["FORCE_POWER_FORCE_AURA", "FORCE_POWER_FORCE_SHIELD", "FORCE_POWER_FORCE_ARMOR"]),
    ("force barrier",         ["FORCE_POWER_FORCE_BARRIER", "FORCE_POWER_IMPROVED_FORCE_BARRIER", "FORCE_POWER_MASTER_FORCE_BARRIER"]),
    ("force valor",           ["FORCE_POWER_FORCE_VALOR", "FORCE_POWER_KNIGHT_VALOR", "FORCE_POWER_MASTER_VALOR"]),
    ("cure / heal",           ["FORCE_POWER_CURE", "FORCE_POWER_HEAL", "FORCE_POWER_MASTER_HEAL"]),
    ("revitalize",            ["FORCE_POWER_REVITALIZE", "FORCE_POWER_IMPROVED_REVITALIZE", "FORCE_POWER_MASTER_REVITALIZE"]),
    ("stun / stasis",         ["FORCE_POWER_STUN", "FORCE_POWER_STASIS", "FORCE_POWER_MASS_STASIS"]),
    ("stun droid",            ["FORCE_POWER_DROID_STUN", "FORCE_POWER_DROID_DISABLE", "FORCE_POWER_DROID_DESTROY"]),
    ("battle precognition",   ["FORCE_POWER_BATTLE_PRECOGNITION"]),
    ("force enlightenment",   ["FORCE_POWER_FORCE_ENLIGHTENMENT"]),
    ("inspire followers",     ["FORCE_POWER_INSPIRE_FOLLOWERS_I", "FORCE_POWER_INSPIRE_FOLLOWERS_II", "FORCE_POWER_INSPIRE_FOLLOWERS_III"]),
    ("affect mind",           ["FORCE_POWER_AFFECT_MIND", "FORCE_POWER_DOMINATE"]),
    ("battle meditation",     ["FORCE_POWER_BATTLE_MEDITATION_PC", "FORCE_POWER_IMPROVED_BATTLE_MEDITATION_PC", "FORCE_POWER_MASTER_BATTLE_MEDITATION_PC"]),
    ("burst of speed",        ["FORCE_POWER_SPEED_BURST", "FORCE_POWER_KNIGHT_SPEED", "FORCE_POWER_SPEED_MASTERY"]),
    ("energy resistance",     ["FORCE_POWER_RESIST_ENERGY_1", "FORCE_POWER_RESIST_ENERGY_2", "FORCE_POWER_MASTER_ENERGY_RESISTANCE"]),
    ("force body",            ["FORCE_POWER_FORCE_BODY", "FORCE_POWER_IMPROVED_FORCE_BODY", "FORCE_POWER_MASTER_FORCE_BODY"]),
    ("force deflection",      ["FORCE_POWER_FORCE_REPULSION", "FORCE_POWER_FORCE_REDIRECTION"]),
    ("force push",            ["FORCE_POWER_FORCE_PUSH", "FORCE_POWER_FORCE_WHIRLWIND", "FORCE_POWER_FORCE_WAVE"]),
    ("force resistance",      ["FORCE_POWER_RESIST_FORCE", "FORCE_POWER_FORCE_IMMUNITY"]),
    ("force suppression",     ["FORCE_POWER_SUPRESS_FORCE", "FORCE_POWER_FORCE_BREACH"]),
    ("mind trick / confusion",["FORCE_POWER_MIND_TRICK", "FORCE_POWER_CONFUSION"]),
    ("throw lightsaber",      ["FORCE_POWER_LIGHT_SABER_THROW", "FORCE_POWER_LIGHT_SABER_THROW_ADVANCED"]),
    ("beast trick",           ["FORCE_POWER_BEAST_TRICK", "FORCE_POWER_BEAST_CONFUSION"]),
    ("breath control",        ["FORCE_POWER_BREATH_CONTROL"]),
    ("force camouflage",      ["FORCE_POWER_FORCE_CAMOUFLAGE", "FORCE_POWER_IMPROVED_FORCE_CAMOUFLAGE", "FORCE_POWER_MASTER_FORCE_CAMOUFLAGE"]),
    ("force sight",           ["FORCE_POWER_FORCE_SIGHT"]),
    ("precognition (",        ["FORCE_POWER_PRECOGNITION"]),
    ("drain force",           ["FORCE_POWER_DRAIN_FORCE", "FORCE_POWER_IMPROVED_DRAIN_FORCE", "FORCE_POWER_MASTER_DRAIN_FORCE"]),
    ("drain life",            ["FORCE_POWER_DRAIN_LIFE", "FORCE_POWER_DEATH_FIELD", "FORCE_POWER_DEATH_FEAST"]),
    ("fear / horror",         ["FORCE_POWER_FEAR", "FORCE_POWER_HORROR", "FORCE_POWER_INSANITY"]),
    ("force scream",          ["FORCE_POWER_FORCE_SCREAM", "FORCE_POWER_IMPROVED_FORCE_SCREAM", "FORCE_POWER_MASTER_FORCE_SCREAM"]),
    ("shock / force",         ["FORCE_POWER_SHOCK", "FORCE_POWER_LIGHTNING", "FORCE_POWER_FORCE_STORM"]),
    ("slow / affliction",     ["FORCE_POWER_SLOW", "FORCE_POWER_AFFLICTION", "FORCE_POWER_PLAGUE"]),
    ("wound / choke",         ["FORCE_POWER_WOUND", "FORCE_POWER_CHOKE", "FORCE_POWER_KILL"]),
    ("crush opposition",      ["FORCE_POWER_CRUSH_OPPOSITION_I", "FORCE_POWER_CRUSH_OPPOSITION_II", "FORCE_POWER_CRUSH_OPPOSITION_III"]),
    ("force crush",           ["FORCE_POWER_FORCE_CRUSH"]),
    ("fury / improved",       ["FORCE_POWER_FURY", "FORCE_POWER_IMPROVED_FURY", "FORCE_POWER_MASTER_FURY"]),
    ("force scar",            ["FORCE_POWER_FORCE_SCAR_I", "FORCE_POWER_FORCE_SCAR_II", "FORCE_POWER_FORCE_SCAR_III"]),
]

SPELL_RENAME_FR: dict[str, str] = {
    "FORCE_POWER_INSPIRE_FOLLOWERS_I":       "Écho des Liens I",
    "FORCE_POWER_INSPIRE_FOLLOWERS_II":      "Écho des Liens II",
    "FORCE_POWER_INSPIRE_FOLLOWERS_III":     "Écho des Liens III",
    "FORCE_POWER_CRUSH_OPPOSITION_I":        "Déchirure de la Force I",
    "FORCE_POWER_CRUSH_OPPOSITION_II":       "Déchirure de la Force II",
    "FORCE_POWER_CRUSH_OPPOSITION_III":      "Déchirure de la Force III",
    "FORCE_POWER_FURY":                      "Stigmate de Force I",
    "FORCE_POWER_IMPROVED_FURY":             "Stigmate de Force II",
    "FORCE_POWER_MASTER_FURY":               "Stigmate de Force III",
    "FORCE_POWER_FORCE_CAMOUFLAGE":          "Spectre de la Force I",
    "FORCE_POWER_IMPROVED_FORCE_CAMOUFLAGE": "Spectre de la Force II",
    "FORCE_POWER_MASTER_FORCE_CAMOUFLAGE":   "Spectre de la Force III",
    "FORCE_POWER_FORCE_SCAR_I":              "Cicatrice de Force I",
    "FORCE_POWER_FORCE_SCAR_II":             "Cicatrice de Force II",
    "FORCE_POWER_FORCE_SCAR_III":            "Cicatrice de Force III",
    "FORCE_POWER_DEATH_FEAST":               "Festin de mort",
}


def build_spells() -> tuple[TwoDA, dict[str, int]]:
    sp = read_2da(REF_2DA / "spells_tslrcm.2da")
    tlk = read_tlk(OUT_DIR / "dialog.tlk")
    headers = sp.get_headers()
    spell_ids: dict[str, int] = {}

    # 1. Ajouter Festin de mort (L3 de Absorption de vie / Champ de mort)
    df_row = sp.get_row(11)  # FORCE_POWER_DEATH_FIELD
    for col in ALL_SPELL_CLASS_COLS + ("inate",):
        if col in headers:
            df_row.set_string(col, "15")  # L2 Niv. 15 (Spé Pouvoirs.csv)
    df_row.set_string("pips", "2")

    feast_dict = {h: df_row.get_string(h) for h in headers}
    feast_dict["label"] = "FORCE_POWER_DEATH_FEAST"
    feast_dict["prerequisites"] = "15_11"
    feast_dict["pips"] = "3"
    feast_dict["forcepoints"] = "55"
    feast_dict["forbiditemmask"] = "0x003f"
    for col in ALL_SPELL_CLASS_COLS + ("inate",):
        if col in feast_dict:
            feast_dict[col] = "18"
    feast_idx = len(sp)
    sp.add_row(str(feast_idx), feast_dict)
    spell_ids["FORCE_POWER_DEATH_FEAST"] = feast_idx

    # 2. Ajouter Cicatrice de Force I–III (miroir LS Maître d'Armes de Stigmate de Force / Fury)
    scar_icons = [
        sp.get_row(135).get_string("iconresref") or "ip_forcebar01",
        sp.get_row(136).get_string("iconresref") or "ip_forcebar02",
        sp.get_row(137).get_string("iconresref") or "ip_forcebar03",
    ]
    scar_lvls = ("1", "5", "9")
    scar_fps = ("20", "30", "40")
    scar_src_rows = (164, 165, 166)
    scar_created: list[int] = []
    for i, (src_r, slbl) in enumerate(zip(scar_src_rows, ("FORCE_POWER_FORCE_SCAR_I", "FORCE_POWER_FORCE_SCAR_II", "FORCE_POWER_FORCE_SCAR_III"))):
        base_r = sp.get_row(src_r)
        sdict = {h: base_r.get_string(h) for h in headers}
        sdict["label"] = slbl
        sdict["goodevil"] = "G"
        sdict["forbiditemmask"] = "0x0000"
        sdict["forcepoints"] = scar_fps[i]
        sdict["iconresref"] = scar_icons[i]
        sdict["pips"] = str(i + 1)
        for col in ALL_SPELL_CLASS_COLS:
            if col in sdict:
                sdict[col] = scar_lvls[i] if col == "weapmstr" else "-1"
        if i == 0:
            sdict["prerequisites"] = ""
        elif i == 1:
            sdict["prerequisites"] = str(scar_created[0])
        else:
            sdict["prerequisites"] = f"{scar_created[0]}_{scar_created[1]}"
        new_idx = len(sp)
        sp.add_row(str(new_idx), sdict)
        scar_created.append(new_idx)
        spell_ids[slbl] = new_idx

    # 2b. Ajouter le sort utilitaire ITEM_ABILITY_GAMORREAN_ADAPT (bascule 2M / 1M Gamorréen II)
    # Cloné de row 75 (ITEM_ABILITY_COMBAT_SHOT_1, category=0x1808) — JAMAIS d'un medpac (bloqué à 100% PV) !
    gam_src = sp.get_row(75)
    gam_dict = {h: gam_src.get_string(h) for h in headers}
    gam_name_ref = len(tlk)
    tlk.add("Adaptation Gamorréenne (2M / 1M)")
    gam_desc_ref = len(tlk)
    tlk.add(
        "Permet à un personnage possédant Raffinement Gamorréen II d'ouvrir en posture "
        "hors combat l'établi d'amélioration portatif à tout moment (indépendamment de l'arme équipée) ou de "
        "convertir l'arme 2M / Double tenue en main droite vers son équivalent à une main (1M), et inversement."
    )
    gam_dict["label"] = "ITEM_ABILITY_GAMORREAN_ADAPT"
    gam_dict["name"] = str(gam_name_ref)
    gam_dict["spelldesc"] = str(gam_desc_ref)
    gam_dict["impactscript"] = "ov_gam_use"
    gam_dict["conjtime"] = "100"
    gam_dict["casttime"] = "200"
    gam_dict["forbiditemmask"] = "0x0000"
    gam_dict["hostilesetting"] = "0"
    gam_idx = len(sp)
    sp.add_row(str(gam_idx), gam_dict)
    spell_ids["ITEM_ABILITY_GAMORREAN_ADAPT"] = gam_idx

    # 2c. Scanner tactique : pouvoir hostile a 0 PF, reserve au personnage joueur (toutes classes).
    # Les colonnes de classe restent a -1 : aucune classe ne l'apprend au level-up ; il est accorde au
    # seul PJ par Ov_EnsureAutoGrants (GrantSpell) dans ov_inc_core. Pouvoir hostile (hostilesetting=1,
    # forcehostile=25 obligatoire pour l'affichage HUD dans le 3e slot au-dessus d'un ennemi, portee L,
    # exclusion=0x00 pour scanner organiques ET droides). L'impactscript ov_scan_use affiche PV, CA,
    # esquive, RD et immunites de la cible via DisplayMessageBox sur le StrRef TLK_TACTICAL_SCAN_MSG.
    by_label0 = {sp.get_row(i).get_string("label"): i for i in range(len(sp))}
    scan_src = sp.get_row(by_label0["FORCE_POWER_FORCE_PUSH"])
    scan_dict = {h: scan_src.get_string(h) for h in headers}
    scan_name_ref = len(tlk)
    tlk.add("Scanner tactique")
    scan_desc_ref = len(tlk)
    tlk.add(
        "Affiche les points de vie, la classe d'armure, l'esquive, la réduction de dégâts, les résistances "
        "et les immunités de l'ennemi ciblé (organique ou droïde). Sans coût de points "
        "de Force. Réservé au personnage joueur."
    )
    scan_msg_ref = len(tlk)
    tlk.add("Scanner tactique\n<CUSTOM9010>\n<CUSTOM9011>\n<CUSTOM9012>\n<CUSTOM9013>")
    scan_dict["label"] = "FORCE_POWER_TACTICAL_SCAN"
    scan_dict["name"] = str(scan_name_ref)
    scan_dict["spelldesc"] = str(scan_desc_ref)
    scan_dict["forcepoints"] = "0"
    scan_dict["goodevil"] = "-"
    scan_dict["usertype"] = "1"
    scan_dict["prerequisites"] = ""
    for col in ALL_SPELL_CLASS_COLS + ("inate",):
        if col in scan_dict:
            scan_dict[col] = "-1"
    scan_dict["category"] = "0x1201"
    scan_dict["range"] = "L"
    scan_dict["iconresref"] = "ip_focsense"
    scan_dict["impactscript"] = "ov_scan_use"
    scan_dict["conjtime"] = "170"
    scan_dict["conjanim"] = "hand"
    scan_dict["casttime"] = "1330"
    scan_dict["castanim"] = "self"
    for col in ("forcefriendly", "forcepassive", "forcepriority", "dark_recom", "light_recom"):
        if col in scan_dict:
            scan_dict[col] = ""
    scan_dict["forcehostile"] = "25"
    scan_dict["exclusion"] = "0x00"
    scan_dict["requireitemmask"] = "0x0000"
    scan_dict["forbiditemmask"] = "0x0000"
    scan_dict["pips"] = "1"
    scan_dict["hostilesetting"] = "1"
    scan_dict["formmask"] = "0x00"
    scan_idx = len(sp)
    sp.add_row(str(scan_idx), scan_dict)
    spell_ids["FORCE_POWER_TACTICAL_SCAN"] = scan_idx
    spell_ids["TLK_TACTICAL_SCAN_MSG"] = scan_msg_ref

    # 2d. Console Tactique Droïdes (Refonte Droïdes — T3-M4, G0-T0, HK-47)
    # Capacité illimitée sur bouclier droïde (base_item=75) ouvrant ov_drd_conv.dlg (CONVERSATION_TYPE_COMPUTER).
    drd_src = sp.get_row(by_label0["DROID_ITEM_ENERGY_SHIELD_1"])
    drd_dict = {h: drd_src.get_string(h) for h in headers}
    drd_name_ref = len(tlk)
    tlk.add("Console Tactique Droïde")
    drd_desc_ref = len(tlk)
    tlk.add(
        "Ouvre la Console Tactique du droïde actif (accessible en combat et hors combat) pour déclencher "
        "ses sous-programmes tactiques, activer son bouclier déflecteur ou installer ses modules de niveau."
    )
    drd_dict["label"] = "ITEM_ABILITY_DROID_CONSOLE"
    drd_dict["name"] = str(drd_name_ref)
    drd_dict["spelldesc"] = str(drd_desc_ref)
    drd_dict["forcepoints"] = "0"
    drd_dict["goodevil"] = "-"
    drd_dict["usertype"] = "4"
    drd_dict["category"] = "0x1808"
    drd_dict["hostilesetting"] = "0"
    drd_dict["range"] = "T"
    drd_dict["exclusion"] = "0x00"
    drd_dict["itemtargeting"] = "1"
    drd_dict["iconresref"] = "ip_focsense"
    drd_dict["impactscript"] = "ov_drd_menu"
    drd_idx = len(sp)
    sp.add_row(str(drd_idx), drd_dict)
    spell_ids["ITEM_ABILITY_DROID_CONSOLE"] = drd_idx

    # 2e. 6 capacités droïdes hostiles (2e slot HUD au-dessus d'un ennemi, défilant avec le bras électrique de T3-M4)
    # Portées par des peaux invisibles ov_dh_01..63.uti (INVENTORY_SLOT_CARMOUR, base_item=84, Unlimited_Use).
    hostile_src = sp.get_row(by_label0["DROID_ITEM_STUN_RAY_1"])
    hostile_caps = [
        (
            "DROID_CAP_IEM",
            "Impulsion IEM",
            "Surcharge et brise instantanément les boucliers ennemis tout en infligeant des dégâts ioniques. Coût : 1 charge.",
            "ov_drd_u1",
            "M",
            "ip_droidstun",
        ),
        (
            "DROID_CAP_BALISE",
            "Balise de Ciblage",
            "Marque la cible ennemie (-2/-3/-4 CA) et expose ses points faibles pour tout le groupe. Coût : 1 charge.",
            "ov_drd_u2",
            "L",
            "ip_focsense",
        ),
        (
            "DROID_CAP_ANCRE",
            "Ancre Magnétique",
            "Attraction gravitationnelle groupant les ennemis en zone tout en les ralentissant ou les immobilisant. Coût : 1 charge.",
            "ov_drd_u5",
            "M",
            "ip_push",
        ),
        (
            "DROID_CAP_OPTIQUE",
            "Surcharge Optique",
            "Flash aveuglant prenant les ennemis au dépourvu (déclenche les Attaques sournoises) et pénalisant leur attaque. Coût : 1 charge.",
            "ov_drd_u6",
            "M",
            "ip_affectmind",
        ),
        (
            "DROID_CAP_CHAINE",
            "Décharge en Chaîne",
            "Arc électrique rebondissant sur plusieurs ennemis (+50 % sur droïdes et armures lourdes). Coût : 1 charge.",
            "ov_drd_u7",
            "M",
            "ip_lightning",
        ),
        (
            "DROID_CAP_RAYON",
            "Rayon Découpeur",
            "Faisceau plasma canalisé sur 3 rounds sans jet de sauvegarde (le droïde s'immobilise et subit -4 CA). Coût : 1 charge.",
            "ov_drd_u9",
            "M",
            "ip_droiddestroy",
        ),
    ]
    for h_label, h_name, h_desc, h_script, h_range, h_icon in hostile_caps:
        hd = {h: hostile_src.get_string(h) for h in headers}
        n_ref = len(tlk)
        tlk.add(h_name)
        d_ref = len(tlk)
        tlk.add(h_desc)
        hd["label"] = h_label
        hd["name"] = str(n_ref)
        hd["spelldesc"] = str(d_ref)
        hd["forcepoints"] = "0"
        hd["goodevil"] = "-"
        hd["usertype"] = "4"
        hd["category"] = "0x8000"
        hd["hostilesetting"] = "1"
        hd["range"] = h_range
        hd["exclusion"] = "0x00"
        hd["iconresref"] = h_icon
        hd["impactscript"] = h_script
        h_idx = len(sp)
        sp.add_row(str(h_idx), hd)
        spell_ids[h_label] = h_idx

    # 2e-bis. Sort projectile interne OV_TURRET_BOLT (tir laser rouge w_laserfire_r pour ActionCastFakeSpellAtObject)
    tb = {h: sp.get_row(185).get_string(h) for h in headers}
    tb["label"] = "OV_TURRET_BOLT"
    tb["name"] = ""
    tb["spelldesc"] = ""
    tb["forcepoints"] = "0"
    tb["goodevil"] = "-"
    tb["usertype"] = "4"
    tb["range"] = "L"
    tb["impactscript"] = ""
    tb["conjtime"] = "0"
    tb["casttime"] = "0"
    tb["proj"] = "1"
    tb["projmodel"] = "w_laserfire_r"
    tb["projtype"] = "homing"
    tb["projspwnpoint"] = "throw"
    tb["projsound"] = "cb_sh_blast1"
    tb["projorientation"] = "target"
    for col in ALL_SPELL_CLASS_COLS + ("inate",):
        if col in tb:
            tb[col] = "-1"
    tb_idx = len(sp)
    sp.add_row(str(tb_idx), tb)
    spell_ids["OV_TURRET_BOLT"] = tb_idx

    # 2e-ter. Sort consommable sur soi OV_SP_SMOKE_GREN (Capsule fumigène tactique, ov_smoke_gren.uti)
    sm_name_ref = len(tlk)
    tlk.add(sanitize_tlk("Capsule fumigène tactique"))
    spell_ids["TLK_SMOKE_GREN_NAME"] = sm_name_ref
    sm_desc_ref = len(tlk)
    # Description FR validée par Rédacteur-en-chef (CP1252 strict)
    tlk.add(sanitize_tlk(
        "Consommable sur soi (recharge : 30 s par personnage).\n"
        "Déploie un nuage de fumée dense pendant 6 s : confère l'invisibilité, rompt le ciblage des ennemis "
        "qui vous poursuivent et ouvre la cible aux attaques sournoises (l'invisibilité se dissipe dès votre première attaque).\n"
        "Bonus furtivité : si vous portez un générateur de furtivité ou pouvez vous camoufler sans ceinture grâce à la Force, "
        "déclenche également l'Embuscade furtive pendant 6 s (+50 à l'attaque, coup critique confirmé garanti).\n\n"
        "Prisée des éclaireurs de la République comme des agents clandestins de la Bordure Extérieure, cette capsule libère "
        "instantanément un écran d'aérosols opaques et de paillettes thermiques qui aveugle les capteurs comme les regards. "
        "En une fraction de seconde, l'utilisateur s'efface du champ de bataille pour rompre le contact ou préparer une frappe décisive."
    ))
    spell_ids["TLK_SMOKE_GREN_DESC"] = sm_desc_ref

    sm = {h: sp.get_row(110).get_string(h) for h in headers}
    sm["label"] = "OV_SP_SMOKE_GREN"
    sm["name"] = str(sm_name_ref)
    sm["spelldesc"] = str(sm_desc_ref)
    sm["forcepoints"] = "0"
    sm["goodevil"] = "-"
    sm["usertype"] = "4"
    sm["hostilesetting"] = "0"
    sm["range"] = "T"
    sm["conjtime"] = "0"
    sm["casttime"] = "0"
    sm["iconresref"] = "iw_stungren_001"
    sm["impactscript"] = "ov_smoke_use"
    for col in ALL_SPELL_CLASS_COLS + ("inate",):
        if col in sm:
            sm[col] = "-1"
    sm_idx = len(sp)
    sp.add_row(str(sm_idx), sm)
    spell_ids["OV_SP_SMOKE_GREN"] = sm_idx

    # 2e-quater. 3 sorts d'objets infinis R2 (Infiltrateur II, Sapeur II, Émissaire II)
    util_spell_specs = [
        (
            "OV_SP_INFIL_SHIELD", "TLK_U_SHIELD_NAME", "TLK_U_SHIELD_DESC",
            "Cellule déflectrice portable",
            "Objet utilisable à l'infini (recharge : 60 s).\n"
            "Effets : confère pendant 24 s un écran d'énergie personnel absorbant 10 + (3 x Niveau)/2 dégâts d'Énergie.\n\n"
            "Conçu pour les agents d'infiltration pris sous un feu nourri, ce condensateur portatif déploie brièvement "
            "un champ déflecteur capable d'encaisser les tirs de blaster le temps de rompre le contact.",
            110, "0", "T", "0", "0", "ii_armband_005", "ov_u_shield",
        ),
        (
            "OV_SP_SAPPER_GREN", "TLK_U_GREN_NAME", "TLK_U_GREN_DESC",
            "Grenade tactique rechargeable",
            "Objet utilisable à l'infini (recharge : 45 s).\n"
            "Effets : explose dans un rayon de 4 m et inflige (Niveau/2)d4 dégâts perforants. Un jet de Réflexes réussi "
            "(DD 10 + Niveau + mod. INT) réduit les dégâts de moitié ; en cas d'échec, la cible subit -2 aux Réflexes pendant 6 s.\n\n"
            "Cette charge à fragmentation à amorçage rapide projette une nuée d'éclats d'acier perce-blindage avant de se "
            "reconditionner automatiquement dans son étui tactique.",
            88, "1", "M", None, None, "iw_fraggren_001", "ov_u_gren",
        ),
        (
            "OV_SP_EMISS_STIM", "TLK_U_STIM_NAME", "TLK_U_STIM_DESC",
            "Injecteur de terrain",
            "Objet utilisable à l'infini (recharge : 60 s).\n"
            "Effets : personnel, durée 24 s, aucun soin. Augmente les 6 caractéristiques de +(1 + Niveau/10).\n\n"
            "Un auto-injecteur militaire dosé pour stimuler simultanément les réflexes, la vigueur et la lucidité de "
            "l'utilisateur lors des interventions prolongées en territoire hostile.",
            110, "0", "T", "0", "0", "ii_adrnaline_001", "ov_u_stim",
        ),
    ]
    for s_lbl, k_nm, k_ds, s_nm, s_ds, base_row, host, rng, cjt, cst, icn, imp in util_spell_specs:
        nref = len(tlk)
        tlk.add(sanitize_tlk(s_nm))
        spell_ids[k_nm] = nref
        dref = len(tlk)
        tlk.add(sanitize_tlk(s_ds))
        spell_ids[k_ds] = dref
        sd = {h: sp.get_row(base_row).get_string(h) for h in headers}
        sd["label"] = s_lbl
        sd["name"] = str(nref)
        sd["spelldesc"] = str(dref)
        sd["forcepoints"] = "0"
        sd["goodevil"] = "-"
        sd["usertype"] = "4"
        sd["hostilesetting"] = host
        sd["range"] = rng
        if cjt is not None:
            sd["conjtime"] = cjt
        if cst is not None:
            sd["casttime"] = cst
        sd["iconresref"] = icn
        sd["impactscript"] = imp
        for col in ALL_SPELL_CLASS_COLS + ("inate",):
            if col in sd:
                sd[col] = "-1"
        sidx = len(sp)
        sp.add_row(str(sidx), sd)
        spell_ids[s_lbl] = sidx

    # 2f. effecticon.2da : 6 icônes dédiées (flèche verte portrait + Effets positifs / négatifs dans le journal)
    eic = read_2da(REF_2DA / "effecticon_tslrcm.2da")
    eic_specs = [
        ("DROID_CAP_DOME", "ii_DrdShld_001", "1", "5", "Dôme de Déflection"),
        ("DROID_CAP_NANOBOTS", "ip_breath", "1", "5", "Essaim de Nanobots"),
        ("DROID_CAP_BALISE", "ip_focsense", "0", "51", "Balise de Ciblage"),
        ("DROID_CAP_ANCRE", "ii_DrdUtlDev_010", "0", "51", "Ancre Magnétique"),
        ("DROID_CAP_OPTIQUE", "iw_StunGren_001", "0", "51", "Surcharge Optique"),
        ("DROID_CAP_RAYON", "ip_droiddestroy", "0", "51", "Rayon Découpeur"),
    ]
    for e_label, e_icon, e_good, e_prio, e_name in eic_specs:
        e_ref = len(tlk)
        tlk.add(e_name)
        e_idx = len(eic)
        eic.add_row(str(e_idx), {
            "label": e_label,
            "iconresref": e_icon,
            "good": e_good,
            "description": "",
            "priority": e_prio,
            "namestrref": str(e_ref),
        })
        spell_ids[f"EICON_{e_label}"] = e_idx
    assert_no_literal_stars(eic, "effecticon.2da")
    write_2da(eic, OVR_DIR / "effecticon.2da")
    print(f"[OK] effecticon.2da ({len(eic)} rows: +6 icônes portrait/journal Refonte Droïdes 114..119)")

    # placeables.2da : ajout d'une ligne compacte OV_Droid_Turret (C_Turret01, trépied blaster 0,56 m au sol)
    plc = read_2da(REF_2DA / "placeables_tslrcm.2da")
    plc_idx = len(plc)
    plc.add_row(str(plc_idx), {
        "label": "OV_Droid_Turret",
        "strref": "",
        "modelname": "C_Turret01",
        "lightcolor": "",
        "lightoffsetx": "",
        "lightoffsety": "",
        "lightoffsetz": "",
        "soundapptype": "",
        "shadowsize": "1",
        "bodybag": "0",
        "lowgore": "",
        "preciseuse": "0",
        "hitcheck": "0",
        "canseeheight": "1",
        "hostile": "0",
        "noncull": "0",
        "ignorestatichitcheck": "0",
        "usesearch": "0",
    })
    assert_no_literal_stars(plc, "placeables.2da")
    write_2da(plc, OVR_DIR / "placeables.2da")
    spell_ids["PLC_DROID_TURRET"] = plc_idx
    print(f"[OK] placeables.2da ({len(plc)} rows: +OV_Droid_Turret #{plc_idx} -> C_Turret01)")

    # StrRefs dialog.tlk dédiés aux terminaux CONVERSATION_TYPE_COMPUTER (ov_drd_conv.dlg & ov_drd_lvl.dlg)
    # Lus depuis `csv/fr/textes_refonte_droides.md` (D2 Option B + D3 Option A).
    drd_texts = load_droid_texts()
    droid_tlk_entries = {
        "TLK_DROID_TERM_NAME": "Console Tactique Droïde",
        "TLK_DROID_TURRET_NAME": "Tourelle d'appui tactique",
        "TLK_DROID_CONSOLE_ITEM": "Interface Tactique Droïde",
        "TLK_DROID_CONSOLE_DESC": (
            "Module d'interface tactique dédié (emplacement de bouclier droïde, non vendable). "
            "Permet d'ouvrir la Console Tactique du droïde pour activer ses capacités de soutien "
            "et gérer ses modules, en combat comme hors combat.\n\n"
            "Trois exemplaires sont fournis automatiquement dans l'inventaire (un pour T3-M4, G0-T0 et HK-47). "
            "Les boucliers déflecteurs droïdes classiques restent pleinement utilisables dans leur rôle normal."
        ),
        **drd_texts["conv"],
        **drd_texts["lvl"],
        "TLK_DROID_R_OPENLVL": "[Mise à jour] Attribuer mes points de module en attente",
        "TLK_DROID_R_WB": "[T3-M4] Ouvrir l'établi portatif (Surcharge Astromécano)",
        "TLK_DROID_R_CONT": "[Continuer]",
        "TLK_DROID_U1": "[1 chg] Impulsion IEM / Brise-Bouclier (15 m, détruit boucliers + ion)",
        "TLK_DROID_U2": "[1 chg] Balise de Ciblage (18 m, +Atq groupe / ignore RD / crit)",
        "TLK_DROID_U3": "[1 chg] Essaim de Nanobots (12 s, soin/réparation + purge / poison T3)",
        "TLK_DROID_U4": "[1 chg] Déploiement de Tourelle (18 s, 0 tir allié, salves auto)",
        "TLK_DROID_U5": "[1 chg] Ancre Magnétique (15 m, attraction zone + immobilisation)",
        "TLK_DROID_U6": "[1 chg] Surcharge Optique (12 m, zone 6 m, Pris au dépourvu + malus Atq)",
        "TLK_DROID_U7": "[1 chg] Décharge en Chaîne (15 m, rebonds élec. +50 % droïdes/lourd)",
        "TLK_DROID_U8": "[1 chg] Dôme de Déflection (bouclier d'énergie allié + renvoi T3)",
        "TLK_DROID_U9": "[1 chg] Rayon Découpeur (12 m, canalisé 9 s, plasma + fusion armure T3)",
    }
    for k, txt in droid_tlk_entries.items():
        ref = len(tlk)
        tlk.add(sanitize_tlk(txt))
        spell_ids[k] = ref

    # 27 écrans de confirmation (Étape 2 du dialogue de mise à jour) lus depuis csv/fr/textes_refonte_droides.md
    for idx_b, (short_name, desc_txt) in enumerate(drd_texts["tier_blocks"]):
        cap_i = (idx_b // 3) + 1
        tier_i = (idx_b % 3) + 1
        conf_txt = f"[{short_name}]\n\n{desc_txt}\n\n{drd_texts['lvl_invite']}"
        ref = len(tlk)
        tlk.add(conf_txt)
        spell_ids[f"TLK_DROID_CONF_{cap_i}_{tier_i}"] = ref

    # 3. Harmoniser les paliers 1/5/9 des pouvoirs de prestige & masquer les rangs IV–VI obsolètes
    prestige_schedules = [
        ((167, 168, 169), "jedimaster"),  # Écho des Liens I–III
        ((144, 145, 146), "sithlord"),    # Déchirure de la Force I–III
        ((164, 165, 166), "marauder"),    # Stigmate de Force I–III
        ((156, 157, 158), "assassin"),    # Spectre de la Force I–III (retiré à watchman)
    ]
    for r_ids, target_col in prestige_schedules:
        for idx_i, rid in enumerate(r_ids):
            srow = sp.get_row(rid)
            for col in ALL_SPELL_CLASS_COLS:
                if col in headers:
                    srow.set_string(col, ("1", "5", "9")[idx_i] if col == target_col else "-1")
            srow.set_string("pips", str(idx_i + 1))

    # Masquer rangs IV–VI (147–149 Crush Opposition IV–VI, 170–172 Inspire Followers IV–VI)
    for dead_rid in (147, 148, 149, 170, 171, 172):
        if dead_rid < len(sp):
            drow = sp.get_row(dead_rid)
            drow.set_string("prerequisites", "")
            for col in ALL_SPELL_CLASS_COLS + ("inate",):
                if col in headers:
                    drow.set_string(col, "-1")

    # Grâce du côté Lumineux (180) : lancer instantané (conjtime=0, casttime=0)
    if len(sp) > 180:
        enl = sp.get_row(180)
        enl.set_string("conjtime", "0")
        enl.set_string("casttime", "0")

    # 4. Synchroniser 100 % des lignes de Spé Pouvoirs.csv (vérification stricte d'existence de chaque label)
    by_label = {sp.get_row(i).get_string("label"): i for i in range(len(sp))}
    for _, slbls in POWER_FAMILY_SPELLS:
        for slbl in slbls:
            assert slbl in by_label, f"Label spells.2da introuvable : {slbl}"

    # Renommage TLK VF des pouvoirs de prestige et nouveaux sorts
    renamed = 0
    for slbl, fr_name in SPELL_RENAME_FR.items():
        if slbl in by_label:
            nref = len(tlk)
            tlk.add(fr_name)
            sp.get_row(by_label[slbl]).set_string("name", str(nref))
            renamed += 1

    rows = read_csv_rows(CSV_POWERS)
    desc_idx = rows[0].index("Description (mod)") if rows and "Description (mod)" in rows[0] else -1
    updated = 0
    desc_updated = 0
    matched_families: set[str] = set()
    for r in rows[1:]:
        if len(r) < 3:
            continue
        name_n = norm(r[0])
        armor_n = norm(r[1])
        pf_col = r[2].strip()
        desc_mod = r[desc_idx].strip() if desc_idx >= 0 and len(r) > desc_idx else ""

        mask = None
        for needles, m_hex in ARMOR_MASK_MAP:
            if any(n in armor_n for n in needles):
                mask = m_hex
                break

        pf_vals = [int(x) for x in re.findall(r"\d+", pf_col)]

        for needle, spell_labels in POWER_FAMILY_SPELLS:
            if needle in name_n:
                matched_families.add(needle)
                desc_parts: list[str] = []
                if desc_mod:
                    desc_parts = [p.strip() for p in desc_mod.replace("\r\n", "\n").split("\n---\n") if p.strip()]
                    assert len(desc_parts) in (1, len(spell_labels)), (
                        f"Famille {needle!r}: {len(desc_parts)} blocs dans Description (mod) "
                        f"vs {len(spell_labels)} rangs ({spell_labels})"
                    )
                shared_desc_ref: int | None = None
                if len(desc_parts) == 1:
                    shared_desc_ref = len(tlk)
                    tlk.add(sanitize_tlk(desc_parts[0]))
                for tier_i, slbl in enumerate(spell_labels):
                    srow = sp.get_row(by_label[slbl])
                    eff_mask = PER_SPELL_ARMOR_MASK.get(slbl, mask)
                    if eff_mask is not None:
                        srow.set_string("forbiditemmask", eff_mask)
                    if pf_vals:
                        cost = pf_vals[min(tier_i, len(pf_vals) - 1)]
                        srow.set_string("forcepoints", str(cost))
                    if desc_parts and "spelldesc" in headers:
                        if shared_desc_ref is not None:
                            tier_ref = shared_desc_ref
                        else:
                            tier_ref = len(tlk)
                            tlk.add(sanitize_tlk(desc_parts[tier_i]))
                        srow.set_string("spelldesc", str(tier_ref))
                        desc_updated += 1
                    updated += 1
                break

    missing_fam = {n for n, _ in POWER_FAMILY_SPELLS} - matched_families
    assert not missing_fam, f"Familles Spé Pouvoirs non matchées : {missing_fam}"

    # Ataru C (remplacement portable de la forme native 261) :
    # nouvelle ligne 300 OV_FORM_SABER_IV_ATARU (usertype=6, formmask=0x40, impactscript=ov_ataru_use)
    # et masquage de la ligne native 261 (conservee pour compatibilite/migration des sauvegardes).
    ataru_desc_fr = sanitize_tlk(
        "La manœuvre d'Agressivité (Ataru, Forme IV) est une escrime acrobatique redoutable en duel, "
        "mais vulnérable face aux tirs de blaster et aux ennemis en surnombre. Ses effets sont les suivants :\n\n"
        "Défense : -2\n"
        "Parade de tirs de blaster : -4\n"
        "Plage de critique : +1\n"
        "Duel acharné : votre cible subit -5 en Attaque pendant 10 rounds (60 s), sans jet de sauvegarde.\n\n"
        "(Une seule cible active à la fois, tous porteurs d'Ataru confondus, y compris lorsqu'elle attaque un allié. "
        "La marque est transférée sur tout changement de cible et disparaît aussitôt si vous changez de forme "
        "ou rangez votre sabre laser. Le premier tir d'un adversaire qui ouvre le combat à distance n'est pas affecté.)"
    )
    ataru_desc_ref = len(tlk)
    tlk.add(ataru_desc_fr)
    if len(tlk) > 111626:
        tlk.replace(111626, ataru_desc_fr)
    spell_ids["TLK_ATARU_DESC"] = ataru_desc_ref
    src_261 = sp.get_row(261)
    ataru_cells = {h: src_261.get_string(h) for h in headers}
    ataru_cells["label"] = "OV_FORM_SABER_IV_ATARU"
    ataru_cells["spelldesc"] = str(ataru_desc_ref)
    ataru_cells["usertype"] = "6"
    ataru_cells["formmask"] = "0x40"
    ataru_cells["impactscript"] = "ov_ataru_use"
    ataru_idx = len(sp)
    sp.add_row(str(ataru_idx), ataru_cells)
    spell_ids["OV_FORM_SABER_IV_ATARU"] = ataru_idx
    src_261.set_string("usertype", "0")
    src_261.set_string("formmask", "")
    src_261.set_string("forcefriendly", "")

    for key, text in (
        ("TLK_CRIT_HIT", "[D20-Overhaul] Critique !"),
        ("TLK_CRIT_FAILED", "[D20-Overhaul] Critique non confirmé."),
    ):
        spell_ids[key] = len(tlk)
        tlk.add(text)

    assert_no_literal_stars(sp, "spells.2da")
    write_2da(sp, OVR_DIR / "spells.2da")
    write_tlk(tlk, OUT_DIR / "dialog.tlk")
    (OUT_DIR / "spell_ids.json").write_text(json.dumps(spell_ids, indent=2) + "\n", encoding="utf-8")
    n_new_spells = sum(1 for k in spell_ids if k.startswith(("FORCE_", "ITEM_")))
    print(
        f"[OK] spells.2da ({len(sp)} rows, {updated} pouvoirs synchronisés sur {len(matched_families)} familles, "
        f"{renamed} renommés, {desc_updated} descriptions, {n_new_spells} nouveaux sorts)"
    )
    return sp, spell_ids


# ============================================================================
# 6. itemcreate.2da & itemcreatemira.2da (verrous 1/10/15/20 + armes onglet 4)
# ============================================================================

def _apply_craft_csv_to_table(ic: TwoDA, include_mira_rockets: bool) -> tuple[int, int]:
    by_label = {ic.get_row(i).get_string("label").lower(): i for i in range(len(ic))}
    rows = read_csv_rows(CSV_CRAFT)
    mod_idx = rows[0].index("Changement (mod)") if rows and "Changement (mod)" in rows[0] else 9
    updated = 0
    added = 0
    seen_new: set[str] = set()
    for r in rows[1:]:
        if len(r) < 6:
            continue
        resref = r[0].strip().lower()
        if not resref or resref.startswith("—"):
            continue
        if "_c0" in resref or "_c1" in resref:
            continue
        station = r[2].strip().lower()
        is_mira_only = "mira" in station
        if is_mira_only and not include_mira_rockets:
            continue

        lvl_txt = r[mod_idx].strip() if len(r) > mod_idx else ""
        m_lvl = re.search(r"Niv\.\s*(\d+)", lvl_txt, re.I)
        lvl = int(m_lvl.group(1)) if m_lvl else 0
        if lvl == 1:
            lvl = 0

        if resref in by_label:
            ic.get_row(by_label[resref]).set_string("level", str(lvl))
            updated += 1
        elif resref not in seen_new and resref.startswith(("w_", "ov_w_", "ov_a_")) and not is_mira_only:
            seen_new.add(resref)
            skill_txt = r[5].strip()
            skill_val = skill_txt if skill_txt.isdigit() else "4"
            ic.add_row(str(len(ic)), {
                "label": resref,
                "skill": skill_val,
                "group": "4",      # Onglet 4 : Armes, Armures de base & Utilitaires
                "level": str(lvl),
                "align": "0",
                "base_skill": "5", # Réparation
                "dunno": "0",
                "overridetag": "",
            })
            added += 1
    return updated, added


def build_itemcreate() -> TwoDA:
    ic = read_2da(REF_2DA / "itemcreate_tslrcm.2da")
    updated, added = _apply_craft_csv_to_table(ic, include_mira_rockets=False)
    assert_no_literal_stars(ic, "itemcreate.2da")
    write_2da(ic, OVR_DIR / "itemcreate.2da")
    print(f"[OK] itemcreate.2da ({len(ic)} rows: {updated} paliers mis à jour, {added} armes base onglet 4 ajoutées)")
    return ic


def build_itemcreatemira() -> TwoDA:
    icm = read_2da(REF_2DA / "itemcreatemira_tslrcm.2da")
    updated, added = _apply_craft_csv_to_table(icm, include_mira_rockets=True)
    assert_no_literal_stars(icm, "itemcreatemira.2da")
    write_2da(icm, OVR_DIR / "itemcreatemira.2da")
    print(f"[OK] itemcreatemira.2da ({len(icm)} rows: {updated} paliers dont roquettes Mira, {added} armes base ajoutées)")
    return icm


# ============================================================================
# 7. forceshields.2da (paliers ×1,25 / ×2 / ×2,5 / ×3 / ×3,75 pour boucliers)
# ============================================================================

def build_forceshields() -> TwoDA:
    """Duplique les 21 boucliers vanilla en 5 blocs (+21 chacun) pour Armure Tactique II–III
    (Variante C3 : ×1,5 / ×2) et Affranchi de la Force II (+25 %) :
      - rows   0..20 : base (×1.00)
      - rows  21..41 : Affranchi II (+25 % -> ×1.25)
      - rows  42..62 : Armure Tactique II (×1.50)
      - rows  63..83 : Armure Tactique II + Affranchi II (×1.875)
      - rows  84..104 : Armure Tactique III (×2.00)
      - rows 105..125 : Armure Tactique III + Affranchi II (×2.50)"""
    fs = read_2da(REF_2DA / "forceshields_tslrcm.2da")
    base_len = len(fs)
    assert base_len == 21, f"forceshields_tslrcm.2da attendu 21 lignes, trouvé {base_len}"
    headers = fs.get_headers()
    base_rows = [{h: fs.get_row(i).get_string(h) for h in headers} for i in range(base_len)]

    tiers = [
        ("OV_UNB2_",       1.25),
        ("OV_TACT2_",      1.50),
        ("OV_TACT2_UNB2_", 1.875),
        ("OV_TACT3_",      2.00),
        ("OV_TACT3_UNB2_", 2.50),
    ]
    for prefix, mult in tiers:
        for base_d in base_rows:
            d = dict(base_d)
            d["label"] = prefix + base_d["label"]
            amt = int(base_d["amount"]) if base_d["amount"].isdigit() else 0
            d["amount"] = str(int(round(amt * mult)))
            fs.add_row(str(len(fs)), d)

    assert_no_literal_stars(fs, "forceshields.2da")
    write_2da(fs, OVR_DIR / "forceshields.2da")
    print(f"[OK] forceshields.2da ({len(fs)} rows: 21 base + 5 blocs ×1.25/×1.5/×1.875/×2/×2.5)")
    return fs


# ============================================================================
# 8. iprp_resistcost.2da (paliers RD exacts +2/-, +3/-, +4/-, +6/-, +12/-)
# ============================================================================

def build_iprp_resistcost() -> TwoDA:
    """Étend iprp_resistcost.2da (lignes vanilla 0..6 intactes) avec les paliers exacts :
      - row  7 : Resist_2/-  (amount=2)
      - row  8 : Resist_3/-  (amount=3)
      - row  9 : Resist_4/-  (amount=4, bêtes Mid)
      - row 10 : Resist_6/-  (amount=6, bêtes Late)
      - row 11 : Resist_12/- (amount=12, armures élémentaires)"""
    rc = read_2da(REF_2DA / "iprp_resistcost_tslrcm.2da")
    tlk = read_tlk(OUT_DIR / "dialog.tlk")
    extra_rows = [
        ("Resist_2/-",  "2",  "0.3",  "Résistance 2/-"),
        ("Resist_3/-",  "3",  "0.45", "Résistance 3/-"),
        ("Resist_4/-",  "4",  "0.6",  "Résistance 4/-"),
        ("Resist_6/-",  "6",  "0.9",  "Résistance 6/-"),
        ("Resist_12/-", "12", "1.6",  "Résistance 12/-"),
    ]
    for lbl, amt, cost, fr_name in extra_rows:
        nref = len(tlk)
        tlk.add(fr_name)
        rc.add_row(str(len(rc)), {
            "name": str(nref),
            "label": lbl,
            "amount": amt,
            "cost": cost,
        })
    assert_no_literal_stars(rc, "iprp_resistcost.2da")
    write_2da(rc, OVR_DIR / "iprp_resistcost.2da")
    write_tlk(tlk, OUT_DIR / "dialog.tlk")
    print(f"[OK] iprp_resistcost.2da ({len(rc)} rows: +2/-, +3/-, +4/-, +6/-, +12/- ajoutés)")
    return rc


# ============================================================================
# 9. autobalance.2da (calibrage boss Set_5)
# ============================================================================

def build_autobalance() -> TwoDA:
    ab = read_2da(REF_2DA / "autobalance_tslrcm.2da")
    r5 = ab.get_row(5)
    r5.set_string("vpmult", "0.95")
    r5.set_string("damagemult", "0.155")
    assert_no_literal_stars(ab, "autobalance.2da")
    write_2da(ab, OVR_DIR / "autobalance.2da")
    print("[OK] autobalance.2da (Set_5 vpmult=0.95, damagemult=0.155)")
    return ab


# ============================================================================
# 10. upgrade.2da (enregistrement des 90 cristaux personnels ov_crys_* — BUG-001)
# ============================================================================

def build_upgrade_2da() -> TwoDA:
    """Enregistre les 90 variantes `ov_crys_<tier>_<s1><s2>` (3 paliers × 30 paires) dans
    `upgrade.2da` (label='questcrystal', upgradetype='0', identique aux `qcrystal_*_*` vanilla)
    afin que l'établi de sabre laser reconnaisse et permette d'équiper le Cristal personnel."""
    up = read_2da(REF_2DA / "upgrade_tslrcm.2da")
    existing = {up.get_row(i).get_string("template").strip().lower() for i in range(len(up))}
    added = 0
    for tier in (1, 2, 3):
        for s1 in range(6):
            for s2 in range(6):
                if s1 == s2:
                    continue
                rr = f"ov_crys_{tier}_{s1}{s2}"
                if rr in existing:
                    continue
                up.add_row(str(len(up)), {
                    "label": "questcrystal",
                    "template": rr,
                    "upgradetype": "0",
                })
                existing.add(rr)
                added += 1
    assert_no_literal_stars(up, "upgrade.2da")
    write_2da(up, OVR_DIR / "upgrade.2da")
    print(f"[OK] upgrade.2da ({len(up)} rows: +{added} cristaux personnels ov_crys_* enregistrés)")
    return up


# ============================================================================
# 11. classes.2da & skills.2da (Refonte Droïdes : skillpointbase & compétences)
# ============================================================================

def build_classes_2da() -> TwoDA:
    """Aligne `skillpointbase` des classes droïdes dans `classes.2da` :
      - `CombatDroid` (6, HK-47) : `skillpointbase = 2` (3 pts/niv avec INT 14)
      - `ExpertDroid` (7, T3-M4 & G0-T0) : `skillpointbase = 3` (T3-M4 : 4 puis 5 à INT 18 ; G0-T0 : 5/5 sans pt mort)."""
    cl = read_2da(REF_2DA / "classes_tslrcm.2da")
    r_drc = cl.get_row(6)
    r_drx = cl.get_row(7)
    assert r_drc.get_string("label") == "CombatDroid"
    assert r_drx.get_string("label") == "ExpertDroid"
    r_drc.set_string("skillpointbase", "2")
    r_drx.set_string("skillpointbase", "3")
    assert_no_literal_stars(cl, "classes.2da")
    write_2da(cl, OVR_DIR / "classes.2da")
    print(f"[OK] classes.2da ({len(cl)} rows: CombatDroid skillpointbase=2, ExpertDroid skillpointbase=3)")
    return cl


def build_skills_2da() -> TwoDA:
    """Aligne les compétences de classe des droïdes dans `skills.2da` :
      - `drx_class` (ExpertDroid) : 5/5 (ComputerUse, Demolitions, Awareness, Repair, Security = 1)
      - `drc_class` (CombatDroid) : 3/5 (Demolitions, Awareness, Repair = 1 ; ComputerUse, Security = 0)
      - `Stealth` (2), `Persuade` (4), `TreatInjury` (7) : `droidcanuse = 0` inchangé."""
    sk = read_2da(REF_2DA / "skills_tslrcm.2da")
    drx_class_rows = {0, 1, 3, 5, 6}
    drc_class_rows = {1, 3, 5}
    for i in range(len(sk)):
        r = sk.get_row(i)
        r.set_string("drx_class", "1" if i in drx_class_rows else "0")
        r.set_string("drc_class", "1" if i in drc_class_rows else "0")
    assert_no_literal_stars(sk, "skills.2da")
    write_2da(sk, OVR_DIR / "skills.2da")
    print(f"[OK] skills.2da ({len(sk)} rows: drx_class=5/5, drc_class=3/5, droidcanuse=0 conservé sur Stealth/Persuade/TreatInjury)")
    return sk


def build_chemicalcreate_2da() -> TwoDA:
    """Ajoute la recette Laboratoire `ov_smoke_gren` (Grenades group=3, Démolition base_skill=1, seuil 8) dans `chemicalcreate.2da`."""
    ch = read_2da(REF_2DA / "chemicalcreate_tslrcm.2da")
    existing = {ch.get_row(i).get_string("label").lower() for i in range(len(ch))}
    if "ov_smoke_gren" not in existing:
        ch.add_row(str(len(ch)), {
            "label": "ov_smoke_gren",
            "skilllevel": "8",
            "group": "3",
            "base_skill": "1",
        })
    assert_no_literal_stars(ch, "chemicalcreate.2da")
    write_2da(ch, OVR_DIR / "chemicalcreate.2da")
    print(f"[OK] chemicalcreate.2da ({len(ch)} rows: +ov_smoke_gren Grenades/Démolition 8)")
    return ch


def build_mainmenu_logo() -> None:
    """Incruste la mention `D20 OVERHAUL  V. {MOD_VERSION}` sous le texte TSLRCM dans `kotor2logo.tga`."""
    if not ASSETS_LOGO_BASE.exists():
        print(f"[WARN] Logo source introuvable : {ASSETS_LOGO_BASE}")
        return
    from PIL import Image, ImageDraw, ImageFont

    im = Image.open(ASSETS_LOGO_BASE).convert("RGBA")
    font = ImageFont.truetype(r"C:\Windows\Fonts\pala.ttf", 38)
    text = f"D20 OVERHAUL  V. {MOD_VERSION}"
    tracking = 3
    color = (242, 206, 118, 255)  # Doré chaud assorti au titre KotOR II

    dummy = ImageDraw.Draw(im)
    widths = [dummy.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + tracking * (len(text) - 1)
    cur_x = (im.width - total_w) / 2.0
    y = 768

    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for ch, cw in zip(text, widths):
        draw.text((cur_x, y), ch, font=font, fill=color)
        cur_x += cw + tracking

    out = Image.alpha_composite(im, overlay)
    dst = OVR_DIR / "kotor2logo.tga"
    out.save(dst, format="TGA", compression=None)
    print(f"[OK] kotor2logo.tga ({im.width}x{im.height} RGBA, badge {text!r})")


def main() -> None:
    OVR_DIR.mkdir(parents=True, exist_ok=True)
    print(f"=== Build Jalon 1 (.2da + dialog.tlk) -> {OUT_DIR} ===")
    fg = build_featgain()
    build_classpowergain(fg)
    _, feat_ids = build_feats_and_tlk()
    build_custom_feat_icons()
    build_mainmenu_logo()
    build_baseitems(feat_ids)
    build_spells()
    build_itemcreate()
    build_itemcreatemira()
    build_forceshields()
    build_iprp_resistcost()
    build_autobalance()
    build_upgrade_2da()
    build_classes_2da()
    build_skills_2da()
    build_chemicalcreate_2da()
    print("=== Jalon 1 BUILD OK ===")


if __name__ == "__main__":
    main()
