"""Construit l'exécutable Windows autonome (.exe) via PyInstaller."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRY = ROOT / "run.py"
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"
EXE_NAME = "Kotor2_D20_Overhaul_Utilitaire"

# Modules Qt inutilisés exclus pour réduire la taille de l'exécutable
EXCLUDED_MODULES = [
    "PySide6.QtDBus",
    "PySide6.QtNetwork",
    "PySide6.QtOpenGL",
    "PySide6.QtOpenGLWidgets",
    "PySide6.QtPrintSupport",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtSql",
    "PySide6.QtSvg",
    "PySide6.QtSvgWidgets",
    "PySide6.QtTest",
    "PySide6.QtXml",
    "tkinter",
    "unittest",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save-editor", action="store_true", help="Construit le second programme, l'éditeur de sauvegardes.")
    is_editor = parser.parse_args().save_editor
    name = "Kotor2_Save_Editor" if is_editor else EXE_NAME
    entry = ROOT / "run_save_editor.py" if is_editor else ENTRY
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        name,
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(BUILD_DIR),
        "--specpath",
        str(BUILD_DIR),
        "--add-data",
        f"{ROOT / 'kotor2_utilitaire' / 'data' / 'gamorrean_swap_map.json'};kotor2_utilitaire/data",
    ]
    for mod in EXCLUDED_MODULES:
        cmd.extend(["--exclude-module", mod])
    cmd.append(str(entry))

    print("Exécution :", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(ROOT), env={**os.environ, "PYINSTALLER_CONFIG_DIR": str(BUILD_DIR / "cache")})
    if res.returncode == 0:
        exe_path = DIST_DIR / f"{name}.exe"
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"OK : {exe_path} ({size_mb:.1f} Mo)")
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
