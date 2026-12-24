"""Lanceur indépendant de l'éditeur de sauvegardes KotOR II."""

import sys

from kotor2_utilitaire.editor.window import run


if __name__ == "__main__":
    raise SystemExit(run(check_startup=sys.argv[1:] == ["--check-startup"]))
