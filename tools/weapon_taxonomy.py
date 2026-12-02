"""Taxonomie des armes du mod D20-Overhaul — source unique.

Partagée entre `build_scripts.py` (conditions NWScript appliquées en jeu : familles de
spécialisation, postures) et `build_items.py` (bloc « Catégories » des descriptions d'armes).
Les identifiants sont les index de `baseitems.2da` ; `-1` = mains nues.

Tenues (postures) dans l'ordre de priorité des effets en jeu :
  ``1M_HC``    variante 1M Gamorréenne d'une arme Haute Cadence (Duel + bonus Gamorréen II)
  ``1M_ADAPT`` variante 1M Gamorréenne d'une arme 2M (Duel)
  ``HC``       Haute Cadence : armes doubles de mêlée et blasters à répétition
  ``2M``       Arme Lourde : armes à deux mains non doubles
  ``1M``       Duel : une main (ou mains nues)
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

# Familles de spécialisation (1..8) -> baseitems
FAMILY_BASEITEMS: Dict[int, list] = {
    1: [-1, 0, 1, 78, 93],         # Impact (mains nues, bâton, matraque, gaffi, pique)
    2: [2, 4, 6, 79, 80],          # Traditionnelle (épées, hache gamorréenne, lame wookie)
    3: [3, 5, 7],                  # Résonance (vibrolame, vibro-épée, vibro-double)
    4: [8, 9, 10],                 # Laser (sabres)
    5: [12, 20, 23],               # Tir d'Assaut (pistolet, carabine, répétition)
    6: [13, 19, 24, 77],           # Tir Pénétrant (lourd, arbalète, lourd répét., fusil)
    7: [15, 17, 18, 22],           # Tir Tactique (ions, soniques)
    8: [14, 16, 21],               # Tir Assassin (poche, disrupteurs)
}

# Baseitems ajoutés par le mod (libellés `baseitems.2da`) -> famille
MIRROR_LABEL_FAMILY: Dict[str, int] = {
    "Plasma_Torch": 1,
    "Quarter_Staff": 1,
    "Force_Pike": 1,
    "Double_Bladed_Sword": 2,
    "Wookie_Warblade": 2,
    "Gammorean_Battleaxe": 2,
    "Vibro_Sword": 3,
    "Vibro_Double_Blade": 3,
    "Double_Bladed_Lightsaber": 4,
    "Mining_Laser": 5,
    "Blaster_Carbine": 5,
    "Repeating_Blaster": 5,
    "Adv_Mining_Laser": 6,
    "Adv_Mining_Laser_1M": 6,
    "Blaster_Rifle": 6,
    "Heavy_Repeating_Blaster": 6,
    "Bowcaster": 6,
    "Sonic_Rifle": 7,
    "Ion_Rifle": 7,
    "Disrupter_Rifle": 8,
}

# Libellés de baseitems ajoutés qui ne sont PAS des variantes 1M Gamorréennes
NON_MIRROR_KEYS = {"Mining_Laser", "Adv_Mining_Laser", "Plasma_Torch"}

# Variantes 1M d'armes Haute Cadence (Option B : +1 attaque en main principale)
HC_MIRROR_KEYS = {
    "Quarter_Staff", "Double_Bladed_Sword", "Vibro_Double_Blade",
    "Double_Bladed_Lightsaber", "Wookie_Warblade",
    "Repeating_Blaster", "Heavy_Repeating_Blaster",
}

# Armes 2M non doubles (Maniement d'Arme Lourde) ; `Adv_Mining_Laser` ajouté via la mirror map
HEAVY_2H_BASEITEMS = [3, 80, 93, 18, 19, 20, 21, 22, 77]

# Armes Haute Cadence (doubles de mêlée, blasters à répétition)
DOUBLE_BASEITEMS = (0, 6, 7, 9, 23, 24, 78, 79)

# Armes 1M équilibrées (armes.csv : 1M balanced) ; `Plasma_Torch` ajouté via la mirror map
BALANCED_1M_BASEITEMS = (1, 4, 5, 10, 12, 14, 15, 17)

# Textes : famille -> (nom FR, nom EN) — D1 Option A (aucune mention de don ni de posture)
FAMILY_TEXT: Dict[int, Tuple[str, str]] = {
    1: ("Arme d'Impact",        "Impact"),
    2: ("Arme Traditionnelle",  "Traditional"),
    3: ("Arme à Résonance",     "Resonance"),
    4: ("Arme Laser",           "Laser"),
    5: ("Tir d'Assaut",         "Assault Fire"),
    6: ("Tir Pénétrant",        "Penetrating Fire"),
    7: ("Tir Tactique",         "Tactical Fire"),
    8: ("Tir Assassin",         "Assassin Fire"),
}

# Textes : tenue -> (maniement FR, maniement EN) — gabarit minimaliste validé
WIELD_TEXT: Dict[str, Tuple[str, str]] = {
    "HC":       ("Haute Cadence (2M, -5 CA)",                               "High-Rate (2H, -5 AC)"),
    "2M":       ("Arme Lourde (2M)",                                         "Heavy Weapon (2H)"),
    "1M":       ("Une main (1M)",                                            "One-Handed (1H)"),
    "1M_BAL":   ("Une main (1M, équilibrée)",                                "One-Handed (1H, balanced)"),
    "1M_ADAPT": ("Une main (1M - variante 2M)",                              "One-Handed (1H - 2H variant)"),
    "1M_HC":    ("Une main (1M - variante HC, +1 atq main droite, 0 CA)",    "One-Handed (1H - HR variant, +1 main-hand atk, 0 AC)"),
}


def build_taxonomy(mirror_map: Dict[str, int]) -> Dict[str, list]:
    """Résout les index de baseitems (variants 1M compris) depuis `baseitem_1m_map.json`."""
    fam_ids: Dict[int, list] = {fam: list(ids) for fam, ids in FAMILY_BASEITEMS.items()}
    for lbl, bi_idx in sorted(mirror_map.items(), key=lambda kv: kv[1]):
        fam = MIRROR_LABEL_FAMILY.get(lbl)
        if fam is not None and bi_idx not in fam_ids[fam]:
            fam_ids[fam].append(bi_idx)
    heavy_2h_ids = list(HEAVY_2H_BASEITEMS)
    if "Adv_Mining_Laser" in mirror_map:
        heavy_2h_ids.append(mirror_map["Adv_Mining_Laser"])
    balanced_1m_ids = list(BALANCED_1M_BASEITEMS)
    if "Plasma_Torch" in mirror_map:
        balanced_1m_ids.append(mirror_map["Plasma_Torch"])
    mirror_1m_ids = [idx for lbl, idx in sorted(mirror_map.items(), key=lambda kv: kv[1]) if lbl not in NON_MIRROR_KEYS]
    double_1m_ids = [idx for lbl, idx in sorted(mirror_map.items(), key=lambda kv: kv[1]) if lbl in HC_MIRROR_KEYS]
    return {
        "fam_ids": fam_ids,
        "heavy_2h_ids": heavy_2h_ids,
        "balanced_1m_ids": balanced_1m_ids,
        "mirror_1m_ids": mirror_1m_ids,
        "double_1m_ids": double_1m_ids,
    }


def classify(tax: Dict[str, list], base_item: int) -> Optional[Tuple[int, str]]:
    """`(famille, tenue)` d'un baseitem, ou `None` s'il n'appartient à aucune famille d'arme."""
    fam = 0
    for f, ids in tax["fam_ids"].items():
        if base_item in ids:
            fam = f
            break
    if fam == 0:
        return None
    if base_item in tax["mirror_1m_ids"]:
        return fam, ("1M_HC" if base_item in tax["double_1m_ids"] else "1M_ADAPT")
    if base_item in DOUBLE_BASEITEMS:
        return fam, "HC"
    if base_item in tax["heavy_2h_ids"]:
        return fam, "2M"
    if base_item in tax.get("balanced_1m_ids", ()):
        return fam, "1M_BAL"
    return fam, "1M"
