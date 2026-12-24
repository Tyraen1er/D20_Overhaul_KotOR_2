"""Inventorie les critiques massifs (propriété 49) dans une sauvegarde KotOR 2."""

from __future__ import annotations

import argparse
from pathlib import Path

from kotor2_utilitaire.saves.discovery import detect_game_dir, discover_save_dirs, find_save_roots
from kotor2_utilitaire.saves.massive_criticals import migrate_massive_criticals
from kotor2_utilitaire.saves.reader import read_save_summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "save_dir", type=Path, nargs="?",
        help="Dossier contenant SAVEGAME.sav. Par défaut : la sauvegarde la plus récente.",
    )
    save_dir = parser.parse_args().save_dir
    if save_dir is None:
        game_dir = detect_game_dir()
        saves = discover_save_dirs(find_save_roots(game_dir)) if game_dir else []
        if not saves:
            parser.error("Aucune sauvegarde détectée. Indiquer son dossier explicitement.")
        save_dir = saves[0]

    try:
        summary = read_save_summary(save_dir)
        result = migrate_massive_criticals(save_dir)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Diagnostic interrompu — {exc}\n")

    print(f"{summary.save_name} — {summary.save_dir}")
    for item in result.items:
        print(f"{item.location}  {item.resref or '(sans identifiant)'} ×{item.stack_size}")
        for prop in item.properties:
            details = ", ".join(f"{label}={value}" for label, value in prop.fields if label != "PropertyName")
            print(f"  PropertiesList[{prop.index}]  {details}")
    print(f"{len(result.items)} enregistrement(s) portant la propriété 49.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
