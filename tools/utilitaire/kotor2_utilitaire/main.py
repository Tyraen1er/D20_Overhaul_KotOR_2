"""Point d'entrée de l'application Qt."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from .ui.main_window import MainWindow


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("KotOR 2 D20-Overhaul Utilitaire")
    window = MainWindow()
    window.show()
    return app.exec()
