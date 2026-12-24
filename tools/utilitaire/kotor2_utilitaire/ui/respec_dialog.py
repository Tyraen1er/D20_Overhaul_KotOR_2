"""Assistant graphique de Respec (1 personnage) et de Conversion (toute la sauvegarde)."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ..i18n import Translator
from ..rules import (
    ABILITY_NAMES,
    SELECTABLE_CLASS_IDS,
    CharacterBuild,
    ItemConversionReport,
    Ruleset,
)
from ..saves import SaveSummary, apply_builds_to_save


class RespecDialog(QDialog):
    """Assistant pas-à-pas pour Respec (mono-personnage) ou Conversion (toute la sauvegarde)."""

    def __init__(
        self,
        *,
        parent: QWidget | None,
        translator: Translator,
        save: SaveSummary,
        builds: list[CharacterBuild],
        target_ruleset: Ruleset,
        mode_label: str,
        allow_level_change: bool,
        convert_items_to_vanilla: bool = False,
        item_report: ItemConversionReport | None = None,
        swap_map: dict[str, str] | None = None,
        stage_builds: Callable[[list[CharacterBuild]], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self.tr_mgr = translator
        self.save = save
        self.builds = builds
        self.current_build_idx = 0
        self.ruleset = target_ruleset
        self.mode_label = mode_label
        self.allow_level_change = allow_level_change
        self.convert_items_to_vanilla = convert_items_to_vanilla
        self.item_report = item_report
        self.swap_map = swap_map or {}
        self.stage_builds = stage_builds
        self.current_idx = 0
        self._updating_ui = False

        title_target = save.save_name if len(builds) > 1 else builds[0].name
        self.setWindowTitle(
            self.tr_mgr.t("wiz_title", mode=mode_label, char=title_target)
        )
        self.resize(1040, 690)
        self._build_ui()

        # En mode conversion, se placer directement sur le premier personnage/niveau en suspens
        for b_idx, b in enumerate(self.builds):
            pending = b.levels_with_pending_choices(self.ruleset)
            if pending:
                self.current_build_idx = b_idx
                self.current_idx = pending[0]
                break
        self._refresh_all()

    @property
    def build(self) -> CharacterBuild:
        return self.builds[self.current_build_idx]

    def _build_ui(self) -> None:
        t = self.tr_mgr.t
        root = QVBoxLayout(self)
        root.setSpacing(10)

        # Barre supérieure : sélecteur de personnage (si multi) + niveau cible + XP conservée
        top = QHBoxLayout()
        self.lbl_header = QLabel()
        self.lbl_header.setStyleSheet("font-size: 15px; font-weight: bold;")
        top.addWidget(self.lbl_header, 1)

        self.cmb_char_container = QWidget()
        char_lay = QHBoxLayout(self.cmb_char_container)
        char_lay.setContentsMargins(0, 0, 12, 0)
        char_lay.addWidget(QLabel(t("wiz_char_selector")))
        self.cmb_char = QComboBox()
        self.cmb_char.setMinimumWidth(210)
        self.cmb_char.currentIndexChanged.connect(self._on_char_changed)
        char_lay.addWidget(self.cmb_char)
        self.cmb_char_container.setVisible(len(self.builds) > 1)
        top.addWidget(self.cmb_char_container)

        self.name_edit_container = QWidget()
        name_lay = QHBoxLayout(self.name_edit_container)
        name_lay.setContentsMargins(0, 0, 12, 0)
        name_lay.addWidget(QLabel(t("wiz_char_name_label")))
        self.txt_char_name = QLineEdit()
        self.txt_char_name.setMaximumWidth(180)
        self.txt_char_name.setText(self.build.name)
        self.txt_char_name.textEdited.connect(self._on_char_name_edited)
        name_lay.addWidget(self.txt_char_name)
        self.name_edit_container.setVisible(len(self.builds) == 1)
        top.addWidget(self.name_edit_container)

        top.addWidget(QLabel(t("wiz_target_level")))
        self.spn_target_lvl = QSpinBox()
        self.spn_target_lvl.setRange(1, 50)
        self.spn_target_lvl.setValue(self.build.total_level)
        self.spn_target_lvl.setEnabled(self.allow_level_change)
        self.spn_target_lvl.valueChanged.connect(self._on_target_level_changed)
        top.addWidget(self.spn_target_lvl)

        self.lbl_xp = QLabel()
        self.lbl_xp.setStyleSheet("font-weight: 600; margin-left: 12px;")
        top.addWidget(self.lbl_xp)
        root.addLayout(top)

        # Zone principale : liste des niveaux à gauche | onglets du niveau à droite
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.lst_levels = QListWidget()
        self.lst_levels.setMinimumWidth(230)
        self.lst_levels.currentRowChanged.connect(self._on_level_row_changed)
        splitter.addWidget(self.lst_levels)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Barre classe & multiclassage pour le niveau courant
        cls_bar = QHBoxLayout()
        cls_bar.addWidget(QLabel(t("wiz_class_label")))
        self.cmb_class = QComboBox()
        for cid in SELECTABLE_CLASS_IDS:
            if cid in self.ruleset.classes:
                cdef = self.ruleset.classes[cid]
                suffix = " ★" if cdef.is_prestige else ""
                self.cmb_class.addItem(f"{cdef.name}{suffix}", cid)
        self.cmb_class.currentIndexChanged.connect(self._on_class_changed)
        cls_bar.addWidget(self.cmb_class, 1)

        self.btn_apply_class_rest = QPushButton()
        self.btn_apply_class_rest.clicked.connect(self._on_apply_class_to_rest)
        cls_bar.addWidget(self.btn_apply_class_rest)
        right_layout.addLayout(cls_bar)

        # Onglets
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_stats_tab(), t("wiz_tab_stats"))
        self.tabs.addTab(self._build_feats_tab(), t("wiz_tab_feats"))
        self.tabs.addTab(self._build_powers_tab(), t("wiz_tab_powers"))
        if self.convert_items_to_vanilla:
            self.tabs.addTab(self._build_items_tab(), t("wiz_tab_items"))
        right_layout.addWidget(self.tabs, 1)

        self.lbl_notice = QLabel()
        self.lbl_notice.setWordWrap(True)
        self.lbl_notice.setStyleSheet("color: #e09100; font-weight: 600;")
        right_layout.addWidget(self.lbl_notice)

        splitter.addWidget(right_panel)
        splitter.setSizes([240, 780])
        root.addWidget(splitter, 1)

        # Barre inférieure : navigation + validation
        footer = QHBoxLayout()
        self.btn_prev = QPushButton(t("wiz_btn_prev"))
        self.btn_prev.clicked.connect(self._on_prev_level)
        self.btn_next = QPushButton(t("wiz_btn_next"))
        self.btn_next.clicked.connect(self._on_next_level)
        self.btn_next_pending = QPushButton(t("wiz_btn_next_pending"))
        self.btn_next_pending.clicked.connect(self._on_next_pending)

        self.btn_cancel = QPushButton(t("wiz_btn_cancel"))
        self.btn_cancel.clicked.connect(self.reject)
        label = ("Préparer le respec" if self.tr_mgr.lang == "fr" else "Stage respec") if self.stage_builds else t("wiz_btn_apply")
        self.btn_apply = QPushButton(label)
        self.btn_apply.setStyleSheet("font-weight: bold; padding: 6px 14px;")
        self.btn_apply.clicked.connect(self._on_apply)

        footer.addWidget(self.btn_prev)
        footer.addWidget(self.btn_next)
        footer.addWidget(self.btn_next_pending)
        footer.addStretch(1)
        footer.addWidget(self.btn_cancel)
        footer.addWidget(self.btn_apply)
        root.addLayout(footer)

    def _build_stats_tab(self) -> QWidget:
        t = self.tr_mgr.t
        w = QWidget()
        lay = QVBoxLayout(w)

        self.grp_base_abil = QGroupBox()
        abil_row = QHBoxLayout(self.grp_base_abil)
        self.abil_spinboxes: dict[str, QSpinBox] = {}
        for key in ABILITY_NAMES:
            col = QVBoxLayout()
            col.addWidget(QLabel(f"<b>{key}</b>"))
            sp = QSpinBox()
            sp.setRange(3, 30)
            sp.valueChanged.connect(lambda val, k=key: self._on_base_abil_changed(k, val))
            self.abil_spinboxes[key] = sp
            col.addWidget(sp)
            abil_row.addLayout(col)
        lay.addWidget(self.grp_base_abil)

        self.abil_inc_container = QWidget()
        inc_lay = QHBoxLayout(self.abil_inc_container)
        inc_lay.setContentsMargins(0, 0, 0, 0)
        self.lbl_abil_inc = QLabel()
        self.cmb_abil_inc = QComboBox()
        for idx, key in enumerate(ABILITY_NAMES):
            self.cmb_abil_inc.addItem(key, idx)
        self.cmb_abil_inc.currentIndexChanged.connect(self._on_abil_inc_changed)
        inc_lay.addWidget(self.lbl_abil_inc)
        inc_lay.addWidget(self.cmb_abil_inc)
        inc_lay.addStretch(1)
        lay.addWidget(self.abil_inc_container)

        self.grp_skills = QGroupBox()
        sk_lay = QVBoxLayout(self.grp_skills)
        self.tbl_skills = QTableWidget(len(self.ruleset.skills), 5)
        self.tbl_skills.setHorizontalHeaderLabels(
            [
                t("wiz_col_skill"),
                t("wiz_col_type"),
                t("wiz_col_prev"),
                t("wiz_col_add"),
                t("wiz_col_total"),
            ]
        )
        self.tbl_skills.verticalHeader().setVisible(False)
        self.tbl_skills.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        for col in (1, 2, 3, 4):
            self.tbl_skills.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.ResizeToContents
            )
        self.skill_spinboxes: list[QSpinBox] = []
        for s_idx, sdef in enumerate(self.ruleset.skills):
            self.tbl_skills.setItem(s_idx, 0, QTableWidgetItem(sdef.name))
            self.tbl_skills.setItem(s_idx, 1, QTableWidgetItem(""))
            self.tbl_skills.setItem(s_idx, 2, QTableWidgetItem("0"))
            sp = QSpinBox()
            sp.setRange(0, 50)
            sp.valueChanged.connect(lambda val, idx=s_idx: self._on_skill_changed(idx, val))
            self.skill_spinboxes.append(sp)
            self.tbl_skills.setCellWidget(s_idx, 3, sp)
            self.tbl_skills.setItem(s_idx, 4, QTableWidgetItem("0"))
        sk_lay.addWidget(self.tbl_skills)
        lay.addWidget(self.grp_skills, 1)

        return w

    def _build_feats_tab(self) -> QWidget:
        t = self.tr_mgr.t
        w = QWidget()
        lay = QVBoxLayout(w)

        self.lbl_feat_quota = QLabel()
        self.lbl_feat_quota.setStyleSheet("font-weight: 600;")
        lay.addWidget(self.lbl_feat_quota)

        self.lbl_feat_pending_notes = QLabel()
        self.lbl_feat_pending_notes.setWordWrap(True)
        self.lbl_feat_pending_notes.setStyleSheet("color: #e09100; font-weight: 600;")
        lay.addWidget(self.lbl_feat_pending_notes)

        flt = QHBoxLayout()
        self.txt_feat_filter = QLineEdit()
        self.txt_feat_filter.setPlaceholderText(t("wiz_search_placeholder"))
        self.txt_feat_filter.textChanged.connect(self._populate_feats_list)
        self.chk_feat_avail = QCheckBox(t("wiz_only_avail"))
        self.chk_feat_avail.setChecked(True)
        self.chk_feat_avail.toggled.connect(self._populate_feats_list)
        flt.addWidget(self.txt_feat_filter, 1)
        flt.addWidget(self.chk_feat_avail)
        lay.addLayout(flt)

        self.lst_feats = QListWidget()
        self.lst_feats.itemChanged.connect(self._on_feat_item_changed)
        lay.addWidget(self.lst_feats, 1)
        return w

    def _build_powers_tab(self) -> QWidget:
        t = self.tr_mgr.t
        w = QWidget()
        lay = QVBoxLayout(w)

        self.lbl_power_quota = QLabel()
        self.lbl_power_quota.setStyleSheet("font-weight: 600;")
        lay.addWidget(self.lbl_power_quota)

        self.lbl_power_pending_notes = QLabel()
        self.lbl_power_pending_notes.setWordWrap(True)
        self.lbl_power_pending_notes.setStyleSheet("color: #e09100; font-weight: 600;")
        lay.addWidget(self.lbl_power_pending_notes)

        flt = QHBoxLayout()
        self.txt_power_filter = QLineEdit()
        self.txt_power_filter.setPlaceholderText(t("wiz_search_placeholder"))
        self.txt_power_filter.textChanged.connect(self._populate_powers_list)
        self.chk_power_avail = QCheckBox(t("wiz_only_avail"))
        self.chk_power_avail.setChecked(True)
        self.chk_power_avail.toggled.connect(self._populate_powers_list)
        flt.addWidget(self.txt_power_filter, 1)
        flt.addWidget(self.chk_power_avail)
        lay.addLayout(flt)

        self.lst_powers = QListWidget()
        self.lst_powers.itemChanged.connect(self._on_power_item_changed)
        lay.addWidget(self.lst_powers, 1)
        return w

    def _build_items_tab(self) -> QWidget:
        t = self.tr_mgr.t
        w = QWidget()
        lay = QVBoxLayout(w)

        txt = QPlainTextEdit()
        txt.setReadOnly(True)
        rep = self.item_report
        if rep is None or not rep.has_changes:
            txt.setPlainText(t("wiz_items_none"))
        else:
            lines: list[str] = []
            lines.append(t("wiz_items_converted_hdr", n=len(rep.converted)))
            for c in rep.converted:
                lines.append(f"  • [{c.location}] {c.item_name} ({c.old_resref} → {c.new_resref})")
            lines.append("")
            lines.append(
                t("wiz_items_removed_hdr", n=len(rep.removed), gold=rep.total_gold_refund)
            )
            for r in rep.removed:
                lines.append(f"  • [{r.location}] {r.item_name} ({r.resref}) : +{r.refund_gold}")
            txt.setPlainText("\n".join(lines))
        lay.addWidget(txt)
        return w

    # --- Rafraîchissement ---

    def _all_pending_positions(self) -> list[tuple[int, int]]:
        """Retourne toutes les paires `(build_idx, level_idx)` ayant des choix en suspens."""
        out: list[tuple[int, int]] = []
        for b_idx, b in enumerate(self.builds):
            for lvl_idx in b.levels_with_pending_choices(self.ruleset):
                out.append((b_idx, lvl_idx))
        return out

    def _refresh_all(self) -> None:
        self._updating_ui = True
        try:
            if self.current_idx >= self.build.total_level:
                self.current_idx = self.build.total_level - 1
            self.lbl_header.setText(f"{self.build.name} — {self.mode_label}")
            self.spn_target_lvl.setValue(self.build.total_level)
            self.lbl_xp.setText(
                self.tr_mgr.t("wiz_xp_preserved", xp=self.build.experience)
            )
            self._populate_char_selector()
            self._populate_level_sidebar()
            self._refresh_current_level_view()
        finally:
            self._updating_ui = False

    def _populate_char_selector(self) -> None:
        if len(self.builds) <= 1:
            return
        self.cmb_char.blockSignals(True)
        self.cmb_char.clear()
        for b in self.builds:
            rem = sum(
                b.remaining_feat_slots(i, self.ruleset) + b.remaining_power_slots(i, self.ruleset)
                for i in range(b.total_level)
            )
            badge = f" ⚠ ({rem})" if rem > 0 else " ✓"
            self.cmb_char.addItem(f"{b.name} (Lv.{b.total_level}){badge}")
        self.cmb_char.setCurrentIndex(self.current_build_idx)
        self.cmb_char.blockSignals(False)

    def _populate_level_sidebar(self) -> None:
        t = self.tr_mgr.t
        self.lst_levels.blockSignals(True)
        self.lst_levels.clear()
        for i, lb in enumerate(self.build.levels):
            cdef = self.ruleset.get_class(lb.class_id)
            rem = self.build.remaining_feat_slots(i, self.ruleset) + self.build.remaining_power_slots(i, self.ruleset)
            if rem > 0:
                label = t("wiz_lvl_item_pending", lvl=lb.level, cls=cdef.name, n=rem)
            else:
                label = t("wiz_lvl_item_ok", lvl=lb.level, cls=cdef.name)
            self.lst_levels.addItem(label)
        self.lst_levels.setCurrentRow(self.current_idx)
        self.lst_levels.blockSignals(False)

        self.btn_next_pending.setEnabled(bool(self._all_pending_positions()))
        self.btn_prev.setEnabled(self.current_idx > 0)
        self.btn_next.setEnabled(self.current_idx < self.build.total_level - 1)

    def _refresh_current_level_view(self) -> None:
        t = self.tr_mgr.t
        idx = self.current_idx
        lb = self.build.levels[idx]

        self.cmb_class.blockSignals(True)
        pos = self.cmb_class.findData(lb.class_id)
        if pos >= 0:
            self.cmb_class.setCurrentIndex(pos)
        self.cmb_class.blockSignals(False)

        self.btn_apply_class_rest.setText(
            t("wiz_multiclass_apply_rest", n=lb.level, max=self.build.total_level)
        )
        self.btn_apply_class_rest.setVisible(lb.level < self.build.total_level)

        self.grp_base_abil.setVisible(idx == 0)
        if idx == 0:
            rem_abil = self.build.remaining_ability_points()
            self.grp_base_abil.setTitle(
                t(
                    "wiz_base_abil_group",
                    rem=rem_abil,
                    budget=self.build.ability_budget,
                )
            )
            for key, sp in self.abil_spinboxes.items():
                sp.blockSignals(True)
                sp.setValue(self.build.base_abilities.get(key, 10))
                sp.blockSignals(False)

        is_abil_lvl = lb.level % 4 == 0
        self.abil_inc_container.setVisible(is_abil_lvl)
        if is_abil_lvl:
            self.lbl_abil_inc.setText(t("wiz_abil_inc_label", lvl=lb.level))
            self.cmb_abil_inc.blockSignals(True)
            self.cmb_abil_inc.setCurrentIndex(lb.ability_inc if lb.ability_inc is not None else 0)
            self.cmb_abil_inc.blockSignals(False)

        rem_sp = self.build.skill_budget_at(idx, self.ruleset)
        self.grp_skills.setTitle(t("wiz_skills_group", pts=rem_sp))
        prev_totals = self.build.cumulative_skills_up_to(idx - 1) if idx > 0 else [0] * len(self.ruleset.skills)
        owned_before = self.build.owned_feats_before(idx, self.ruleset)
        for s_idx in range(len(self.ruleset.skills)):
            is_cs = self.ruleset.is_class_skill(lb.class_id, s_idx, owned_before)
            self.tbl_skills.item(s_idx, 1).setText(
                t("wiz_skill_class") if is_cs else t("wiz_skill_cross")
            )
            self.tbl_skills.item(s_idx, 2).setText(str(prev_totals[s_idx]))
            sp = self.skill_spinboxes[s_idx]
            sp.blockSignals(True)
            sp.setValue(lb.skill_ranks[s_idx])
            sp.blockSignals(False)
            self.tbl_skills.item(s_idx, 4).setText(str(prev_totals[s_idx] + lb.skill_ranks[s_idx]))

        self._populate_feats_list()
        self._populate_powers_list()

    def _populate_feats_list(self) -> None:
        t = self.tr_mgr.t
        idx = self.current_idx
        lb = self.build.levels[idx]
        quota = self.build.feat_quota(idx, self.ruleset)
        rem = self.build.remaining_feat_slots(idx, self.ruleset)
        self.lbl_feat_quota.setText(
            t("wiz_feat_slots", chosen=len(lb.chosen_feats), quota=quota, rem=rem)
        )
        if lb.pending_feat_notes:
            self.lbl_feat_pending_notes.setText(
                t("wiz_pending_notes", notes=" ; ".join(lb.pending_feat_notes))
            )
            self.lbl_feat_pending_notes.setVisible(True)
        else:
            self.lbl_feat_pending_notes.setVisible(False)

        owned_before = self.build.owned_feats_before(idx, self.ruleset)
        bab = self.ruleset.compute_bab(self.build.class_levels_up_to(idx))
        abil = self.build.abilities_at(idx)
        flt = self.txt_feat_filter.text().strip().lower()
        only_avail = self.chk_feat_avail.isChecked()

        self.lst_feats.blockSignals(True)
        self.lst_feats.clear()
        for fid, fdef in sorted(self.ruleset.feats.items(), key=lambda p: p[1].name.lower()):
            if flt and flt not in fdef.name.lower() and flt not in fdef.label.lower():
                continue
            is_checked = fid in lb.chosen_feats
            ok, reason = self.ruleset.is_feat_selectable(
                fid,
                class_id=lb.class_id,
                char_level=lb.level,
                bab=bab,
                abilities=abil,
                owned_feats=owned_before | (set(lb.chosen_feats) - {fid}),
            )
            if only_avail and not ok and not is_checked:
                continue
            text = fdef.name if (ok or is_checked) else f"{fdef.name}  [{reason}]"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, fid)
            item.setToolTip(f"{fdef.name} (ID {fid})\n{fdef.description[:400]}")
            flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable
            if (not ok and not is_checked) or (rem <= 0 and not is_checked):
                flags = Qt.ItemFlag.ItemIsUserCheckable
            item.setFlags(flags)
            item.setCheckState(
                Qt.CheckState.Checked if is_checked else Qt.CheckState.Unchecked
            )
            self.lst_feats.addItem(item)
        self.lst_feats.blockSignals(False)

    def _populate_powers_list(self) -> None:
        t = self.tr_mgr.t
        idx = self.current_idx
        lb = self.build.levels[idx]
        quota = self.build.power_quota(idx, self.ruleset)
        rem = self.build.remaining_power_slots(idx, self.ruleset)
        self.lbl_power_quota.setText(
            t("wiz_power_slots", chosen=len(lb.chosen_spells), quota=quota, rem=rem)
        )
        if lb.pending_spell_notes:
            self.lbl_power_pending_notes.setText(
                t("wiz_pending_notes", notes=" ; ".join(lb.pending_spell_notes))
            )
            self.lbl_power_pending_notes.setVisible(True)
        else:
            self.lbl_power_pending_notes.setVisible(False)

        owned_before = self.build.owned_spells_before(idx)
        flt = self.txt_power_filter.text().strip().lower()
        only_avail = self.chk_power_avail.isChecked()

        self.lst_powers.blockSignals(True)
        self.lst_powers.clear()
        for sid, sdef in sorted(self.ruleset.spells.items(), key=lambda p: p[1].name.lower()):
            if not sdef.is_force_power:
                continue
            if flt and flt not in sdef.name.lower() and flt not in sdef.label.lower():
                continue
            is_checked = sid in lb.chosen_spells
            ok, reason = self.ruleset.is_spell_selectable(
                sid,
                class_id=lb.class_id,
                char_level=lb.level,
                owned_spells=owned_before | (set(lb.chosen_spells) - {sid}),
            )
            if only_avail and not ok and not is_checked:
                continue
            text = sdef.name if (ok or is_checked) else f"{sdef.name}  [{reason}]"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, sid)
            item.setToolTip(f"{sdef.name} (ID {sid})\n{sdef.description[:400]}")
            flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable
            if (not ok and not is_checked) or (rem <= 0 and not is_checked):
                flags = Qt.ItemFlag.ItemIsUserCheckable
            item.setFlags(flags)
            item.setCheckState(
                Qt.CheckState.Checked if is_checked else Qt.CheckState.Unchecked
            )
            self.lst_powers.addItem(item)
        self.lst_powers.blockSignals(False)

    # --- Gestionnaires d'événements ---

    def _on_char_name_edited(self, text: str) -> None:
        if self._updating_ui:
            return
        self.build.name = text
        self.lbl_header.setText(f"{self.build.name or self.build.original_name} — {self.mode_label}")

    def _on_char_changed(self, index: int) -> None:
        if self._updating_ui or not (0 <= index < len(self.builds)):
            return
        self.current_build_idx = index
        pending = self.build.levels_with_pending_choices(self.ruleset)
        self.current_idx = pending[0] if pending else 0
        self.lbl_notice.clear()
        self._refresh_all()

    def _on_target_level_changed(self, new_lvl: int) -> None:
        if self._updating_ui:
            return
        self.build.set_target_level(new_lvl)
        self._refresh_all()

    def _on_level_row_changed(self, row: int) -> None:
        if self._updating_ui or row < 0 or row >= self.build.total_level:
            return
        self.current_idx = row
        self.lbl_notice.clear()
        self._refresh_all()

    def _on_class_changed(self, _index: int) -> None:
        if self._updating_ui:
            return
        cid = self.cmb_class.currentData()
        if isinstance(cid, int):
            self.build.levels[self.current_idx].class_id = cid
            self._refresh_all()

    def _on_apply_class_to_rest(self) -> None:
        cid = self.build.levels[self.current_idx].class_id
        for i in range(self.current_idx, self.build.total_level):
            self.build.levels[i].class_id = cid
        self._refresh_all()

    def _on_base_abil_changed(self, key: str, val: int) -> None:
        if self._updating_ui:
            return
        self.build.base_abilities[key] = val
        self._refresh_current_level_view()

    def _on_abil_inc_changed(self, index: int) -> None:
        if self._updating_ui:
            return
        self.build.levels[self.current_idx].ability_inc = index
        self._refresh_current_level_view()

    def _on_skill_changed(self, skill_idx: int, val: int) -> None:
        if self._updating_ui:
            return
        self.build.levels[self.current_idx].skill_ranks[skill_idx] = val
        self._refresh_current_level_view()

    def _on_feat_item_changed(self, item: QListWidgetItem) -> None:
        if self._updating_ui:
            return
        fid = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(fid, int):
            return
        if item.checkState() == Qt.CheckState.Checked:
            cascaded = self.build.select_feat(self.current_idx, fid)
            if cascaded:
                fname = self.ruleset.feats[fid].name if fid in self.ruleset.feats else f"#{fid}"
                self.lbl_notice.setText(
                    self.tr_mgr.t(
                        "wiz_cascade_notice",
                        name=fname,
                        levels=", ".join(str(x) for x in cascaded),
                    )
                )
        else:
            self.build.unselect_feat(self.current_idx, fid)
        self._refresh_all()

    def _on_power_item_changed(self, item: QListWidgetItem) -> None:
        if self._updating_ui:
            return
        sid = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(sid, int):
            return
        if item.checkState() == Qt.CheckState.Checked:
            cascaded = self.build.select_spell(self.current_idx, sid)
            if cascaded:
                sname = self.ruleset.spells[sid].name if sid in self.ruleset.spells else f"#{sid}"
                self.lbl_notice.setText(
                    self.tr_mgr.t(
                        "wiz_cascade_notice",
                        name=sname,
                        levels=", ".join(str(x) for x in cascaded),
                    )
                )
        else:
            self.build.unselect_spell(self.current_idx, sid)
        self._refresh_all()

    def _on_prev_level(self) -> None:
        if self.current_idx > 0:
            self.current_idx -= 1
            self._refresh_all()

    def _on_next_level(self) -> None:
        if self.current_idx < self.build.total_level - 1:
            self.current_idx += 1
            self._refresh_all()

    def _on_next_pending(self) -> None:
        positions = self._all_pending_positions()
        if not positions:
            return
        cur = (self.current_build_idx, self.current_idx)
        after = [p for p in positions if p > cur]
        target_b, target_l = after[0] if after else positions[0]
        self.current_build_idx = target_b
        self.current_idx = target_l
        self._refresh_all()

    def _on_apply(self) -> None:
        t = self.tr_mgr.t
        msg = ""
        if len(self.builds) == 1:
            pending = self.build.levels_with_pending_choices(self.ruleset)
            if pending:
                msg += t(
                    "wiz_confirm_pending_warn",
                    levels=", ".join(str(i + 1) for i in pending),
                )
        else:
            parts: list[str] = []
            for b in self.builds:
                p = b.levels_with_pending_choices(self.ruleset)
                if p:
                    parts.append(f"{b.name} (Lv. {', '.join(str(i + 1) for i in p)})")
            if parts:
                msg += t("wiz_confirm_pending_chars_warn", summary=" ; ".join(parts))

        if self.convert_items_to_vanilla and self.item_report and self.item_report.has_changes:
            msg += t(
                "wiz_confirm_items_summary",
                conv=len(self.item_report.converted),
                rem=len(self.item_report.removed),
                gold=self.item_report.total_gold_refund,
            )
        if self.stage_builds is not None:
            if msg and QMessageBox.question(self, self.windowTitle(), msg.strip()) != QMessageBox.StandardButton.Yes:
                return
            try:
                self.stage_builds(self.builds)
            except Exception as exc:
                QMessageBox.critical(self, t("err_title"), str(exc))
                return
            self.accept()
            return
        msg += t("wiz_confirm_body", save=self.save.save_name)

        reply = QMessageBox.question(
            self,
            t("wiz_confirm_title"),
            msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            backup_path, refunded = apply_builds_to_save(
                self.save.save_dir,
                self.save.last_module,
                self.builds,
                self.ruleset,
                convert_items_to_vanilla=self.convert_items_to_vanilla,
                swap_map=self.swap_map,
            )
        except Exception as exc:
            QMessageBox.critical(self, t("err_title"), str(exc))
            return

        refund_line = t("wiz_success_refund", gold=refunded) if refunded > 0 else ""
        QMessageBox.information(
            self,
            t("wiz_success_title"),
            t("wiz_success_body", backup=str(backup_path), refund_line=refund_line),
        )
        self.accept()
