"""Contrôle automatisé de cohérence transverse avant toute release (nid Distribution).

Vérifie :
1. Parité structurelle des 12 paires CSV FR <-> CSV EN (`csv/fr/` <-> `csv/en/`).
2. Cohérence des noms des spécialisations de caractéristique entre CSV et guides Markdown FR/EN.
3. Absence de caractères hors Windows-1252 non couverts dans `csv/en/` (textes `.uti` / descriptions).
4. Fraîcheur des PDF dans la distribution décompressée, présence des icônes et
   synchronisation de tous les fichiers livrables avec le ZIP de la version courante.
5. Validité des liens Markdown relatifs dans `docs/` et `nests/*/{intent,documentation}.md`.

Code de sortie : 0 si 100 % réussi, 1 si au moins un contrôle échoue.
"""
from __future__ import annotations

import csv
import filecmp
import re
import sys
import zipfile
import zlib
from pathlib import Path

from paths import (
    CSV_EN_DIR,
    CSV_FEATS,
    CSV_FR_DIR,
    DIST_DIR,
    DIST_UNPACKED_DIR,
    DOCS_DIR,
    MOD_VERSION,
    NESTS_DIR,
    OVR_DIR,
    ROOT,
)

CSV_PAIRS = [
    ("Kotor 2 - rééquilibrage - Améliorations.csv", "Kotor 2 - Rebalancing - Upgrades.csv"),
    ("Kotor 2 - rééquilibrage - Armures items.csv", "Kotor 2 - Rebalancing - Armor Items.csv"),
    ("Kotor 2 - rééquilibrage - Armures.csv", "Kotor 2 - Rebalancing - Armor.csv"),
    ("Kotor 2 - rééquilibrage - Brassards.csv", "Kotor 2 - Rebalancing - Armbands.csv"),
    ("Kotor 2 - rééquilibrage - Casques.csv", "Kotor 2 - Rebalancing - Headgear.csv"),
    ("Kotor 2 - rééquilibrage - Ceintures.csv", "Kotor 2 - Rebalancing - Belts.csv"),
    ("Kotor 2 - rééquilibrage - Craft.csv", "Kotor 2 - Rebalancing - Craft.csv"),
    ("Kotor 2 - rééquilibrage - Gants.csv", "Kotor 2 - Rebalancing - Gloves.csv"),
    ("Kotor 2 - rééquilibrage - Implants.csv", "Kotor 2 - Rebalancing - Implants.csv"),
    ("Kotor 2 - rééquilibrage - Spé Pouvoirs.csv", "Kotor 2 - Rebalancing - Force Powers.csv"),
    (CSV_FEATS.name, "Kotor 2 - Rebalancing - Feats.csv"),
    ("Kotor 2 - rééquilibrage - armes.csv", "Kotor 2 - Rebalancing - Weapons.csv"),
]

# Caractères hors CP1252 connus pour produire '?' en jeu si non assainis
FORBIDDEN_NON_CP1252 = ("\u2264", "\u2265", "\u2192", "\u2194", "\u2212")

passed: list[str] = []
failed: list[str] = []


def check(cond: bool, msg: str) -> None:
    if cond:
        passed.append(msg)
    else:
        failed.append(msg)


def count_non_empty_rows(path: Path) -> int:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return sum(1 for row in csv.reader(fh) if any(cell.strip() for cell in row))


def check_csv_parity() -> None:
    for fr_name, en_name in CSV_PAIRS:
        fr_p = CSV_FR_DIR / fr_name
        en_p = CSV_EN_DIR / en_name
        check(fr_p.exists() and en_p.exists(), f"Paire CSV présente : {fr_name} <-> {en_name}")
        if fr_p.exists() and en_p.exists():
            n_fr = count_non_empty_rows(fr_p)
            n_en = count_non_empty_rows(en_p)
            check(n_fr == n_en, f"Parité lignes CSV ({n_fr} vs {n_en}) : {fr_name}")


def check_spec_names_in_guides() -> None:
    spec_labels = [
        "MOD_GAMORREAN_1",
        "MOD_ECHANI_1",
        "MOD_KRAITH_CON_1",
        "MOD_GAND_1",
        "MOD_MATUKAI_SAG_1",
        "MOD_NOMI_1",
    ]
    fr_guide = (DOCS_DIR / "02_dons_postures_et_specialisations.md").read_text(encoding="utf-8").lower()
    en_guide = (DOCS_DIR / "en" / "02_feats_stances_and_specializations.md").read_text(encoding="utf-8").lower()

    fr_names: dict[str, str] = {}
    with CSV_FEATS.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.reader(fh):
            if len(row) >= 3 and row[1].strip() in spec_labels:
                fr_names[row[1].strip()] = re.sub(r"\s+I$", "", row[2].strip())

    en_names: dict[str, str] = {}
    with open(CSV_EN_DIR / "Kotor 2 - Rebalancing - Feats.csv", encoding="utf-8-sig", newline="") as fh:
        for row in csv.reader(fh):
            if len(row) >= 3 and row[1].strip() in spec_labels:
                en_names[row[1].strip()] = re.sub(r"\s+I$", "", row[2].strip())

    for lbl in spec_labels:
        fr_n = fr_names.get(lbl, "")
        en_n = en_names.get(lbl, "")
        check(bool(fr_n) and fr_n.lower() in fr_guide, f"Nom Spé Carac FR présent dans docs/02 : {fr_n} ({lbl})")
        # Echani Precision (CSV) / Echani Techniques (Guide EN) : vérifier le mot-clé d'arbre si besoin
        en_ok = bool(en_n) and (en_n.lower() in en_guide or en_n.split()[0].lower() in en_guide)
        check(en_ok, f"Nom Spé Carac EN présent dans docs/en/02 : {en_n} ({lbl})")


def check_cp1252_in_en_descriptions() -> None:
    # Les descriptions .uti (Upgrades + 6 CSV d'équipement) ne passent pas par sanitize_tlk :
    # tout caractère hors CP1252 s'afficherait en '?' en jeu.
    uti_en_csvs = [
        "Kotor 2 - Rebalancing - Upgrades.csv",
        "Kotor 2 - Rebalancing - Armbands.csv",
        "Kotor 2 - Rebalancing - Armor Items.csv",
        "Kotor 2 - Rebalancing - Belts.csv",
        "Kotor 2 - Rebalancing - Gloves.csv",
        "Kotor 2 - Rebalancing - Headgear.csv",
        "Kotor 2 - Rebalancing - Implants.csv",
    ]
    bad_hits: list[str] = []
    for name in uti_en_csvs:
        p = CSV_EN_DIR / name
        if not p.exists():
            continue
        with open(p, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh))
        if not rows:
            continue
        desc_cols = [i for i, h in enumerate(rows[0]) if "description" in h.lower() or "in-game" in h.lower()]
        for r_idx, row in enumerate(rows[1:], start=2):
            for c_idx in desc_cols:
                if c_idx < len(row):
                    val = row[c_idx]
                    bad_chars = [ch for ch in FORBIDDEN_NON_CP1252 if ch in val]
                    if bad_chars:
                        bad_hits.append(f"{p.name}:{r_idx} ({''.join(bad_chars)})")
    check(not bad_hits, f"Zéro caractère hors CP1252 dans les descriptions EN .uti ({bad_hits[:5]})")


def check_release_freshness_and_zip() -> None:
    pdf_fr = DIST_UNPACKED_DIR / "KotOR2_D20_Overhaul_Guide_Joueur_FR.pdf"
    pdf_en = DIST_UNPACKED_DIR / "KotOR2_D20_Overhaul_Player_Guide_EN.pdf"
    pdf_mem_fr = DIST_UNPACKED_DIR / "KotOR2_D20_Overhaul_Memento_Builds_FR.pdf"
    pdf_mem_en = DIST_UNPACKED_DIR / "KotOR2_D20_Overhaul_Build_Cheatsheet_EN.pdf"
    check(pdf_fr.is_file() and pdf_en.is_file(), "Les 2 guides PDF FR et EN sont dans la distribution décompressée")
    check(pdf_mem_fr.is_file() and pdf_mem_en.is_file(), "Les 2 mémentos PDF FR et EN sont dans la distribution décompressée")

    if pdf_fr.is_file():
        newest_md_fr = max(
            p.stat().st_mtime
            for p in DOCS_DIR.glob("*.md")
            if p.name not in ("HOW_TO_TRANSLATE.md", "MEMENTO_BUILDS.md")
        )
        check(pdf_fr.stat().st_mtime + 2.0 >= newest_md_fr, "Guide PDF FR à jour par rapport aux Markdown FR")
    if pdf_en.is_file():
        newest_md_en = max(
            p.stat().st_mtime
            for p in (DOCS_DIR / "en").glob("*.md")
            if p.name != "BUILD_CHEATSHEET.md"
        )
        check(pdf_en.stat().st_mtime + 2.0 >= newest_md_en, "Guide PDF EN à jour par rapport aux Markdown EN")
    if pdf_mem_fr.is_file() and (DOCS_DIR / "MEMENTO_BUILDS.md").is_file():
        check(
            pdf_mem_fr.stat().st_mtime + 2.0 >= (DOCS_DIR / "MEMENTO_BUILDS.md").stat().st_mtime,
            "Mémento Builds PDF FR à jour par rapport à docs/MEMENTO_BUILDS.md",
        )
    if pdf_mem_en.is_file() and (DOCS_DIR / "en" / "BUILD_CHEATSHEET.md").is_file():
        check(
            pdf_mem_en.stat().st_mtime + 2.0 >= (DOCS_DIR / "en" / "BUILD_CHEATSHEET.md").stat().st_mtime,
            "Build Cheatsheet PDF EN à jour par rapport à docs/en/BUILD_CHEATSHEET.md",
        )

    required_files = ("INSTALL.exe", "Readme.rtf", "README.txt", "HOW_TO_TRANSLATE.md", "tslpatchdata/namespaces.ini")
    missing = [name for name in required_files if not (DIST_UNPACKED_DIR / name).is_file()]
    check(not missing, f"Fichiers requis dans la distribution décompressée (manquants={missing})")
    how_to_translate = DIST_UNPACKED_DIR / "HOW_TO_TRANSLATE.md"
    source_how_to_translate = DOCS_DIR / how_to_translate.name
    check(
        how_to_translate.is_file() and source_how_to_translate.is_file()
        and filecmp.cmp(source_how_to_translate, how_to_translate, shallow=False),
        "HOW_TO_TRANSLATE.md synchronisé avec sa source Markdown",
    )

    tsl_dir = DIST_UNPACKED_DIR / "tslpatchdata"
    ovr_tgas = sorted(OVR_DIR.glob("if_*.tga"))
    check(len(ovr_tgas) >= 18, f"Au moins 18 icônes custom .tga dans mods/overhaul/Override ({len(ovr_tgas)})")
    missing_tgas = [path.name for path in ovr_tgas if not (tsl_dir / path.name).is_file()]
    check(not missing_tgas, f"Icônes .tga présentes dans tslpatchdata/ (manquantes={missing_tgas})")

    logo_ovr = OVR_DIR / "kotor2logo.tga"
    logo_tsl = tsl_dir / logo_ovr.name
    check(
        logo_ovr.is_file() and logo_tsl.is_file() and filecmp.cmp(logo_ovr, logo_tsl, shallow=False),
        "Logo menu principal kotor2logo.tga synchronisé entre Override et tslpatchdata/",
    )

    zip_path = DIST_DIR / f"KotOR2_D20_Overhaul_v{MOD_VERSION}.zip"
    check(zip_path.is_file(), f"Archive de la version courante présente dans dist/ ({zip_path.name})")
    if zip_path.is_file():
        check_release_zip(zip_path)


def zip_member_matches(archive: zipfile.ZipFile, member: zipfile.ZipInfo, path: Path) -> bool:
    if member.file_size != path.stat().st_size:
        return False
    with archive.open(member) as zipped, path.open("rb") as local:
        while chunk := local.read(1024 * 1024):
            if chunk != zipped.read(len(chunk)):
                return False
        return not zipped.read(1)


def check_release_zip(zip_path: Path) -> None:
    excluded = {"backup", "uninstall", "installlog.txt"}
    expected: dict[str, Path] = {}
    for path in DIST_UNPACKED_DIR.rglob("*"):
        relative = path.relative_to(DIST_UNPACKED_DIR)
        if path.is_file() and relative.parts[0].lower() not in excluded:
            expected[f"{DIST_UNPACKED_DIR.name}/{relative.as_posix()}"] = path

    try:
        with zipfile.ZipFile(zip_path) as archive:
            members = archive.infolist()
            by_name = {member.filename: member for member in members}
            check(len(by_name) == len(members), f"Entrées ZIP uniques dans {zip_path.name}")

            missing = sorted(expected.keys() - by_name.keys())
            extra = sorted(by_name.keys() - expected.keys())
            check(not missing and not extra, f"Inventaire de {zip_path.name} (manquants={missing[:5]}, en trop={extra[:5]})")

            different = [
                name for name in sorted(expected.keys() & by_name.keys())
                if not zip_member_matches(archive, by_name[name], expected[name])
            ]
            check(not different, f"Contenu de {zip_path.name} identique au dossier décompressé (différences={different[:5]})")
    except (OSError, EOFError, RuntimeError, zipfile.BadZipFile, zlib.error) as error:
        check(False, f"Lecture de {zip_path.name} impossible ({error})")


def check_markdown_links() -> None:
    link_re = re.compile(r"\[[^\]]+\]\([ \t]*(?:<([^<>\r\n]*)>|([^)#]+)(?:#[^)]*)?)[ \t]*\)")
    md_files = (
        list(DOCS_DIR.glob("*.md"))
        + list((DOCS_DIR / "en").glob("*.md"))
        + list(NESTS_DIR.glob("*/intent.md"))
        + list(NESTS_DIR.glob("*/documentation.md"))
    )
    broken: list[str] = []
    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for m in link_re.finditer(txt):
            destination = m.group(1) or m.group(2) or ""
            target = destination.partition("#")[0].strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")
    check(not broken, f"Zéro lien Markdown relatif cassé dans docs/ et nests/ ({broken[:5]})")


def main() -> int:
    check_csv_parity()
    check_spec_names_in_guides()
    check_cp1252_in_en_descriptions()
    check_release_freshness_and_zip()
    check_markdown_links()

    print(f"=== COHERENCE SUMMARY: {len(passed)} PASSED, {len(failed)} FAILED ===")
    if failed:
        print("FAILURES:")
        for msg in failed:
            print(f"  [FAIL] {msg}")
        return 1
    print("ALL COHERENCE CHECKS PASSED 100%!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
