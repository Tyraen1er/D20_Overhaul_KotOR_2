"""Diagnostique ou migre les critiques massifs d'une sauvegarde KotOR 2."""

from __future__ import annotations

import argparse
from pathlib import Path

from kotor2_utilitaire.saves.discovery import detect_game_dir, discover_save_dirs, find_save_roots
from kotor2_utilitaire.saves.massive_criticals import migrate_massive_criticals
from kotor2_utilitaire.saves.portable_criticals import load_portable_criticals


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "save_dir", type=Path, nargs="?",
        help="Dossier contenant SAVEGAME.sav. Par défaut : la sauvegarde la plus récente.",
    )
    parser.add_argument("--overhaul-dir", type=Path, help="Build généré contenant le manifeste et Override.")
    parser.add_argument("--verify-build", action="store_true", help="Contrôle uniquement le build généré.")
    parser.add_argument("--apply", action="store_true", help="Applique la migration après une copie complète horodatée.")
    args = parser.parse_args()
    if args.apply and (args.save_dir is None or args.overhaul_dir is None or args.verify_build):
        parser.error("--apply exige un dossier de sauvegarde explicite et --overhaul-dir, sans --verify-build.")
    if args.verify_build and args.overhaul_dir is None:
        parser.error("--verify-build exige --overhaul-dir.")

    try:
        rule = load_portable_criticals(args.overhaul_dir) if args.overhaul_dir else None
    except (OSError, ValueError, RuntimeError, TypeError, KeyError) as exc:
        parser.exit(1, f"Build incompatible — {exc}\n")
    if rule:
        print(f"Build vérifié · {rule.property_count} propriétés / {rule.model_count} modèles.")
    if args.verify_build:
        return 0

    save_dir = args.save_dir
    if save_dir is None:
        game_dir = detect_game_dir()
        saves = discover_save_dirs(find_save_roots(game_dir)) if game_dir else []
        if not saves:
            parser.error("Aucune sauvegarde détectée. Indiquer son dossier explicitement.")
        save_dir = saves[0]

    try:
        result = migrate_massive_criticals(save_dir, rule=rule, apply=args.apply)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Diagnostic interrompu — {exc}\n")

    print(save_dir.resolve())
    markers = {(change.location, change.property_index): dict(change.edit.values)["PropertyName"] for change in result.changes}
    for item in result.items:
        print(f"{item.location}  {item.resref or '(sans identifiant)'} ×{item.stack_size}")
        for prop in item.properties:
            details = ", ".join(f"{label}={value}" for label, value in prop.fields if label != "PropertyName")
            marker = markers.get((item.location, prop.index))
            change = f" · 49 → {marker}" if marker is not None else ""
            print(f"  PropertiesList[{prop.index}]  {details}{change}")
    for issue in result.issues:
        print(f"À examiner · {issue.location}/PropertiesList[{issue.property_index}] · {issue.reason}")
    print(f"{len(result.items)} enregistrement(s) portant la propriété 49.")
    if result.backup:
        print(f"{len(result.changes)} propriété(s) migrée(s) · Copie de sécurité complète : {result.backup}")
    elif rule:
        print(f"{len(result.changes)} propriété(s) candidate(s) · {len(result.issues)} anomalie(s). Aucune écriture.")
    return int(bool(result.issues))


if __name__ == "__main__":
    raise SystemExit(main())
