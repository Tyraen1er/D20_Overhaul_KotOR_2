"""Chemins centralisés du dépôt KotOR 2 D20-Overhaul.

Évite la duplication de chemins relatifs en dur dans les scripts de `tools/`.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Couche utilisateur : tables CSV FR et traductions EN
CSV_DIR = ROOT / "csv"
CSV_FR_DIR = CSV_DIR / "fr"
CSV_EN_DIR = CSV_DIR / "en"

CSV_FEATS = CSV_FR_DIR / "Kotor 2 - rééquilibrage - Feats.csv"
CSV_WEAPONS = CSV_FR_DIR / "Kotor 2 - rééquilibrage - armes.csv"
CSV_ARMORS = CSV_FR_DIR / "Kotor 2 - rééquilibrage - Armures.csv"
CSV_POWERS = CSV_FR_DIR / "Kotor 2 - rééquilibrage - Spé Pouvoirs.csv"
CSV_CRAFT = CSV_FR_DIR / "Kotor 2 - rééquilibrage - Craft.csv"
CSV_UPGRADES = CSV_FR_DIR / "Kotor 2 - rééquilibrage - Améliorations.csv"
DROID_TEXTS_MD = CSV_FR_DIR / "textes_refonte_droides.md"

GEAR_CSV_NAMES = [
    "Kotor 2 - rééquilibrage - Casques.csv",
    "Kotor 2 - rééquilibrage - Implants.csv",
    "Kotor 2 - rééquilibrage - Gants.csv",
    "Kotor 2 - rééquilibrage - Ceintures.csv",
    "Kotor 2 - rééquilibrage - Brassards.csv",
    "Kotor 2 - rééquilibrage - Armures items.csv",
]
GEAR_CSVS = [CSV_FR_DIR / name for name in GEAR_CSV_NAMES]

# Ressources de référence et analyses extraites
REF_DIR = ROOT / "_reference"
REF_2DA = REF_DIR / "2da"
REF_SCRIPTS = REF_DIR / "scripts"
REF_TLK_DIR = REF_DIR / "tlk"
BASE_TLK = REF_TLK_DIR / "dialog.tlk.bak"
REF_ANALYSES_KOTOR = REF_DIR / "analyses_kotor"
REF_ASSETS_KOTOR = REF_DIR / "assets_kotor"
REF_JDR = REF_DIR / "jdr"

# Version courante du mod (utilisée par le logo d'écran d'accueil kotor2logo.tga)
MOD_VERSION = "1.3"

# Assets personnels du mod (sources graphiques custom)
ASSETS_DIR = ROOT / "assets"
ASSETS_FEAT_ICONS_DIR = ASSETS_DIR / "icones_dons"
ASSETS_LOGO_BASE = ASSETS_DIR / "logo" / "kotor2logo_tslrcm_base.tga"

# Sorties de build, documentation et distribution (tous les fichiers générés vivent dans dist/ ou mods/overhaul/)
OUT_MOD = ROOT / "mods" / "overhaul"
OVR_DIR = OUT_MOD / "Override"
DOCS_DIR = ROOT / "docs"
DIST_DIR = ROOT / "dist"
DIST_UNPACKED_DIR = DIST_DIR / "KotOR2_D20_Overhaul"
INSTALLER_DIR = DIST_UNPACKED_DIR

# Nids Trieste et documents de conception
NESTS_DIR = ROOT / "nests"
TABLEAU_ENNEMIS_MD = REF_ANALYSES_KOTOR / "tableau_ennemis.md"
