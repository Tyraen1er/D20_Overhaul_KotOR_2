"""Fenêtre principale de l'utilitaire KotOR 2 D20-Overhaul."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import __version__
from ..i18n import Translator


class MainWindow(QMainWindow):
    """Fenêtre principale bilingue (socle v0.1)."""

    def __init__(self, translator: Translator | None = None) -> None:
        super().__init__()
        self.tr_mgr = translator or Translator()
        self.setMinimumSize(720, 480)
        self._build_ui()
        self._retranslate()

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(14)

        # Barre supérieure : titre + sélecteur de langue
        top_bar = QHBoxLayout()
        title_col = QVBoxLayout()
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setStyleSheet("color: #555;")
        title_col.addWidget(self.lbl_title)
        title_col.addWidget(self.lbl_subtitle)
        top_bar.addLayout(title_col, 1)

        lang_row = QHBoxLayout()
        self.lbl_lang = QLabel()
        self.cmb_lang = QComboBox()
        self.cmb_lang.addItem("Français", "fr")
        self.cmb_lang.addItem("English", "en")
        self.cmb_lang.currentIndexChanged.connect(self._on_lang_changed)
        lang_row.addWidget(self.lbl_lang)
        lang_row.addWidget(self.cmb_lang)
        lang_row.setAlignment(Qt.AlignmentFlag.AlignTop)
        top_bar.addLayout(lang_row)

        root.addLayout(top_bar)

        # Zone des 3 modes
        self.grp_modes = QGroupBox()
        modes_layout = QVBoxLayout(self.grp_modes)
        modes_layout.setSpacing(12)

        self.btn_convert, self.lbl_convert_desc = self._make_mode_row(modes_layout)
        self.btn_respec, self.lbl_respec_desc = self._make_mode_row(modes_layout)
        self.btn_both, self.lbl_both_desc = self._make_mode_row(modes_layout)

        root.addWidget(self.grp_modes, 1)

    def _make_mode_row(self, parent_layout: QVBoxLayout) -> tuple[QPushButton, QLabel]:
        row = QVBoxLayout()
        btn = QPushButton()
        btn.setMinimumHeight(40)
        btn.setStyleSheet("font-size: 14px; font-weight: 600; text-align: left; padding-left: 12px;")
        btn.clicked.connect(self._on_mode_placeholder)

        desc = QLabel()
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #444; padding-left: 4px;")

        row.addWidget(btn)
        row.addWidget(desc)
        parent_layout.addLayout(row)
        return btn, desc

    def _on_lang_changed(self, index: int) -> None:
        lang = self.cmb_lang.itemData(index)
        if isinstance(lang, str):
            self.tr_mgr.set_lang(lang)
            self._retranslate()

    def _on_mode_placeholder(self) -> None:
        QMessageBox.information(
            self,
            self.tr_mgr.t("coming_soon_title"),
            self.tr_mgr.t("coming_soon_body"),
        )

    def _retranslate(self) -> None:
        t = self.tr_mgr.t
        self.setWindowTitle(t("app_title"))
        self.lbl_title.setText(t("app_title"))
        self.lbl_subtitle.setText(t("header_subtitle"))
        self.lbl_lang.setText(t("lang_label"))
        self.grp_modes.setTitle(t("mode_section_title"))

        self.btn_convert.setText(t("mode_convert"))
        self.lbl_convert_desc.setText(t("mode_convert_desc"))
        self.btn_respec.setText(t("mode_respec"))
        self.lbl_respec_desc.setText(t("mode_respec_desc"))
        self.btn_both.setText(t("mode_both"))
        self.lbl_both_desc.setText(t("mode_both_desc"))

        self.statusBar().showMessage(t("status_ready", version=__version__))
