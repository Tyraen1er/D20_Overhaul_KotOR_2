"""Diagnostic et correction des descriptions d'objets d'une copie de sauvegarde."""

from __future__ import annotations

import argparse
from pathlib import Path

from kotor2_utilitaire.saves.upgrade_descriptions import repair_upgrade_descriptions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save_dir", type=Path, help="Dossier contenant SAVEGAME.sav")
    parser.add_argument(
        "--apply", action="store_true",
        help="Applique la correction sur le dossier indiqué après une copie de sécurité complète.",
    )
    args = parser.parse_args()
    try:
        result = repair_upgrade_descriptions(args.save_dir, apply=args.apply)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Réparation interrompue — {exc}\n")
    for change in result.changes:
        print(f"{change.location}  {change.resref} ({change.locales} locale(s))")
    for skipped in result.skipped:
        print(f"À examiner — {skipped.location}  {skipped.resref} — {skipped.reason}")
    action = "réparée(s)" if result.backup else "à réparer"
    print(f"{len(result.changes)} description(s) {action} · {len(result.skipped)} à examiner")
    if result.backup:
        print(f"Copie de sécurité complète — {result.backup}")
    return int(bool(result.skipped))


if __name__ == "__main__":
    raise SystemExit(main())
