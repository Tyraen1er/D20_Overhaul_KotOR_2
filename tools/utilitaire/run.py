"""Lanceur direct et cible PyInstaller pour l'utilitaire KotOR 2 D20-Overhaul."""

from __future__ import annotations

import sys

from kotor2_utilitaire.main import run

if __name__ == "__main__":
    sys.exit(run())
