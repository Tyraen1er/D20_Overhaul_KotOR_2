"""Fenêtre principale de l'utilitaire KotOR 2 D20-Overhaul."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import __version__
from ..i18n import Translator
from ..rules import (
    Ruleset,
    convert_character_build,
    load_ruleset,
    load_swap_map,
    reconstruct_character_build,
    scan_custom_items_for_vanilla,
)
from ..saves import (
    CharacterRecord,
    SaveProfile,
    SaveSummary,
    detect_game_dir,
    discover_save_dirs,
    find_save_roots,
    read_save_summary,
)
from ..saves.discovery import is_valid_game_dir
from .respec_dialog import RespecDialog


class MainWindow(QMainWindow):
    """Fenêtre principale bilingue avec sélection de sauvegarde et de personnage."""

    def __init__(
        self,
        translator: Translator | None = None,
        auto_scan: bool = True,
    ) -> None:
        super().__init__()
        self.tr_mgr = translator or Translator()
        self.base_path: Path | None = detect_game_dir()
        self.saves: list[SaveSummary] = []
        self.current_save: SaveSummary | None = None
        self.current_char: CharacterRecord | None = None
        self._ruleset_cache: dict[SaveProfile, Ruleset] = {}
        self._swap_map: dict[str, str] = load_swap_map()

        self.setMinimumSize(940, 600)
        self._build_ui()
        self._retranslate()
        if auto_scan:
            self.refresh_saves()

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # Barre supérieure : titre + sélecteur de langue
        top_bar = QHBoxLayout()
        title_col = QVBoxLayout()
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setStyleSheet("font-size: 12px;")
        title_col.addWidget(self.lbl_title)
        title_col.addWidget(self.lbl_subtitle)
        top_bar.addLayout(title_col, 1)

        lang_row = QHBoxLayout()
        self.lbl_lang = QLabel()
        self.cmb_lang = QComboBox()
        self.cmb_lang.addItem("English", "en")
        self.cmb_lang.addItem("Français", "fr")
        lang_idx = self.cmb_lang.findData(self.tr_mgr.lang)
        if lang_idx >= 0:
            self.cmb_lang.setCurrentIndex(lang_idx)
        self.cmb_lang.currentIndexChanged.connect(self._on_lang_changed)
        lang_row.addWidget(self.lbl_lang)
        lang_row.addWidget(self.cmb_lang)
        lang_row.setAlignment(Qt.AlignmentFlag.AlignTop)
        top_bar.addLayout(lang_row)
        root.addLayout(top_bar)

        # Barre de dossier KotOR 2 / sauvegardes
        folder_bar = QHBoxLayout()
        self.lbl_folder = QLabel()
        self.txt_folder = QLineEdit()
        self.txt_folder.setReadOnly(True)
        self.btn_browse = QPushButton()
        self.btn_browse.clicked.connect(self._on_browse)
        self.btn_refresh = QPushButton()
        self.btn_refresh.clicked.connect(self.refresh_saves)
        folder_bar.addWidget(self.lbl_folder)
        folder_bar.addWidget(self.txt_folder, 1)
        folder_bar.addWidget(self.btn_browse)
        folder_bar.addWidget(self.btn_refresh)
        root.addLayout(folder_bar)

        # Panneau central : Sauvegardes (gauche) | Personnages (droite)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.grp_saves = QGroupBox()
        saves_layout = QVBoxLayout(self.grp_saves)
        self.tbl_saves = QTableWidget(0, 4)
        self.tbl_saves.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tbl_saves.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tbl_saves.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tbl_saves.verticalHeader().setVisible(False)
        self.tbl_saves.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.tbl_saves.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.tbl_saves.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tbl_saves.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tbl_saves.itemSelectionChanged.connect(self._on_save_selected)
        saves_layout.addWidget(self.tbl_saves)
        splitter.addWidget(self.grp_saves)

        self.grp_chars = QGroupBox()
        chars_layout = QVBoxLayout(self.grp_chars)
        self.tbl_chars = QTableWidget(0, 4)
        self.tbl_chars.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tbl_chars.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tbl_chars.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tbl_chars.verticalHeader().setVisible(False)
        self.tbl_chars.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.tbl_chars.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tbl_chars.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tbl_chars.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tbl_chars.itemSelectionChanged.connect(self._on_char_selected)
        chars_layout.addWidget(self.tbl_chars)
        splitter.addWidget(self.grp_chars)
        splitter.setSizes([540, 380])
        root.addWidget(splitter, 1)

        # Zone des 2 modes d'action (Conversion = toute la save | Respec = personnage sélectionné)
        self.grp_modes = QGroupBox()
        modes_layout = QHBoxLayout(self.grp_modes)
        modes_layout.setSpacing(14)

        self.btn_convert, self.lbl_convert_desc = self._make_mode_card(
            modes_layout, lambda: self._launch_wizard("convert")
        )
        self.btn_respec, self.lbl_respec_desc = self._make_mode_card(
            modes_layout, lambda: self._launch_wizard("respec")
        )
        root.addWidget(self.grp_modes)

        self._update_action_buttons()

    def _make_mode_card(
        self, parent_layout: QHBoxLayout, callback
    ) -> tuple[QPushButton, QLabel]:
        col = QVBoxLayout()
        btn = QPushButton()
        btn.setMinimumHeight(38)
        btn.setStyleSheet("font-size: 13px; font-weight: 600;")
        btn.clicked.connect(callback)

        desc = QLabel()
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 12px;")
        desc.setAlignment(Qt.AlignmentFlag.AlignTop)

        col.addWidget(btn)
        col.addWidget(desc, 1)
        parent_layout.addLayout(col, 1)
        return btn, desc

    def _profile_label(self, profile: SaveProfile) -> str:
        if profile == SaveProfile.OVERHAUL:
            return self.tr_mgr.t("profile_overhaul")
        if profile == SaveProfile.VANILLA:
            return self.tr_mgr.t("profile_vanilla")
        return self.tr_mgr.t("profile_unknown")

    def refresh_saves(self) -> None:
        """Scanne le dossier courant et recharge la table des sauvegardes."""
        self.saves = []
        self.current_save = None
        self.current_char = None

        if self.base_path is not None and self.base_path.is_dir():
            self.txt_folder.setText(str(self.base_path))
            roots = find_save_roots(self.base_path)
            if not roots:
                roots = [self.base_path]
            for sdir in discover_save_dirs(roots):
                try:
                    self.saves.append(read_save_summary(sdir))
                except Exception:
                    continue
        else:
            self.txt_folder.setText(self.tr_mgr.t("folder_not_found"))

        self._populate_saves_table()
        self._populate_chars_table()
        self._update_action_buttons()
        self._update_status_bar()

    def _populate_saves_table(self) -> None:
        self.tbl_saves.setRowCount(len(self.saves))
        for row, sav in enumerate(self.saves):
            self.tbl_saves.setItem(row, 0, QTableWidgetItem(sav.save_name))
            self.tbl_saves.setItem(row, 1, QTableWidgetItem(sav.area_name))
            prof_item = QTableWidgetItem(self._profile_label(sav.profile))
            prof_item.setToolTip("\n".join(sav.profile_reasons))
            self.tbl_saves.setItem(row, 2, prof_item)
            self.tbl_saves.setItem(row, 3, QTableWidgetItem(str(sav.gold)))
        if self.saves:
            self.tbl_saves.selectRow(0)

    def _populate_chars_table(self) -> None:
        chars = self.current_save.characters if self.current_save else []
        self.tbl_chars.setRowCount(len(chars))
        for row, ch in enumerate(chars):
            self.tbl_chars.setItem(row, 0, QTableWidgetItem(ch.name))
            self.tbl_chars.setItem(row, 1, QTableWidgetItem(str(ch.total_level)))
            self.tbl_chars.setItem(row, 2, QTableWidgetItem(str(ch.experience)))
            hist_txt = (
                self.tr_mgr.t("history_yes", n=len(ch.level_history))
                if ch.level_history
                else self.tr_mgr.t("history_no")
            )
            self.tbl_chars.setItem(row, 3, QTableWidgetItem(hist_txt))
        if chars:
            self.tbl_chars.selectRow(0)

    def _on_browse(self) -> None:
        start_dir = str(self.base_path) if self.base_path else ""
        chosen = QFileDialog.getExistingDirectory(
            self, self.tr_mgr.t("browse_dialog_title"), start_dir
        )
        if chosen:
            self.base_path = Path(chosen)
            self.refresh_saves()

    def _on_save_selected(self) -> None:
        row = self.tbl_saves.currentRow()
        if 0 <= row < len(self.saves):
            self.current_save = self.saves[row]
        else:
            self.current_save = None
        self.current_char = None
        self._populate_chars_table()
        self._update_action_buttons()

    def _on_char_selected(self) -> None:
        if self.current_save is None:
            self.current_char = None
        else:
            row = self.tbl_chars.currentRow()
            if 0 <= row < len(self.current_save.characters):
                self.current_char = self.current_save.characters[row]
            else:
                self.current_char = None
        self._update_action_buttons()

    def _update_action_buttons(self) -> None:
        has_save = self.current_save is not None and bool(self.current_save.characters)
        has_char = self.current_save is not None and self.current_char is not None
        self.btn_convert.setEnabled(has_save)
        self.btn_respec.setEnabled(has_char)

    def _on_lang_changed(self, index: int) -> None:
        lang = self.cmb_lang.itemData(index)
        if isinstance(lang, str):
            self.tr_mgr.set_lang(lang)
            self._retranslate()
            self._populate_saves_table()
            self._populate_chars_table()

    def _resolve_game_dir(self) -> Path | None:
        if self.base_path is not None and is_valid_game_dir(self.base_path):
            return self.base_path
        return detect_game_dir()

    def _get_ruleset(self, game_dir: Path, profile: SaveProfile) -> Ruleset:
        if profile not in self._ruleset_cache:
            self._ruleset_cache[profile] = load_ruleset(game_dir, profile)
        return self._ruleset_cache[profile]

    def _launch_wizard(self, mode: str) -> None:
        if self.current_save is None:
            return
        if mode == "respec" and self.current_char is None:
            return
        t = self.tr_mgr.t
        game_dir = self._resolve_game_dir()
        if game_dir is None:
            QMessageBox.warning(self, t("err_title"), t("err_no_game_dir"))
            return

        src_profile = (
            self.current_save.profile
            if self.current_save.profile != SaveProfile.UNKNOWN
            else SaveProfile.OVERHAUL
        )
        dst_profile = (
            src_profile
            if mode == "respec"
            else (
                SaveProfile.VANILLA
                if src_profile == SaveProfile.OVERHAUL
                else SaveProfile.OVERHAUL
            )
        )

        try:
            src_rules = self._get_ruleset(game_dir, src_profile)
            dst_rules = self._get_ruleset(game_dir, dst_profile)
        except Exception as exc:
            QMessageBox.critical(self, t("err_title"), str(exc))
            return

        if mode == "respec":
            assert self.current_char is not None
            builds = [reconstruct_character_build(self.current_char, dst_rules)]
            mode_label = f"{t('mode_respec')} ({self._profile_label(dst_profile)})"
            allow_lvl = True
            conv_items = False
            item_rep = None
        else:
            builds = [
                convert_character_build(ch, src_rules, dst_rules)
                for ch in self.current_save.characters
            ]
            arrow = f"{self._profile_label(src_profile)} → {self._profile_label(dst_profile)}"
            mode_label = f"{t('mode_convert')} ({arrow})"
            allow_lvl = False
            conv_items = dst_profile == SaveProfile.VANILLA
            item_rep = (
                scan_custom_items_for_vanilla(
                    self.current_save.save_dir,
                    self.current_save.last_module,
                    self._swap_map,
                )
                if conv_items
                else None
            )

        dlg = RespecDialog(
            parent=self,
            translator=self.tr_mgr,
            save=self.current_save,
            builds=builds,
            target_ruleset=dst_rules,
            mode_label=mode_label,
            allow_level_change=allow_lvl,
            convert_items_to_vanilla=conv_items,
            item_report=item_rep,
            swap_map=self._swap_map,
        )
        if dlg.exec() == RespecDialog.DialogCode.Accepted:
            self.refresh_saves()

    def _update_status_bar(self) -> None:
        self.statusBar().showMessage(
            self.tr_mgr.t("status_ready", version=__version__, count=len(self.saves))
        )

    def _retranslate(self) -> None:
        t = self.tr_mgr.t
        self.setWindowTitle(t("app_title"))
        self.lbl_title.setText(t("app_title"))
        self.lbl_subtitle.setText(t("header_subtitle"))
        self.lbl_lang.setText(t("lang_label"))
        self.lbl_folder.setText(t("folder_label"))
        self.btn_browse.setText(t("btn_browse"))
        self.btn_refresh.setText(t("btn_refresh"))
        if self.base_path is None:
            self.txt_folder.setText(t("folder_not_found"))

        self.grp_saves.setTitle(t("saves_group_title"))
        self.tbl_saves.setHorizontalHeaderLabels(
            [t("col_save_name"), t("col_area"), t("col_profile"), t("col_gold")]
        )
        self.grp_chars.setTitle(t("chars_group_title"))
        self.tbl_chars.setHorizontalHeaderLabels(
            [t("col_char_name"), t("col_level"), t("col_xp"), t("col_history")]
        )

        self.grp_modes.setTitle(t("mode_section_title"))
        self.btn_convert.setText(t("mode_convert"))
        self.lbl_convert_desc.setText(t("mode_convert_desc"))
        self.btn_respec.setText(t("mode_respec"))
        self.lbl_respec_desc.setText(t("mode_respec_desc"))
        self._update_status_bar()
