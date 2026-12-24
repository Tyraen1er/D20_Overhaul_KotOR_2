"""Interface du second programme, l'éditeur de sauvegardes KotOR II."""

from __future__ import annotations

from pathlib import Path

from pykotor.common.misc import ResRef
from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QInputDialog, QLabel, QMainWindow,
    QMessageBox, QPushButton, QTabWidget, QVBoxLayout, QWidget,
)

from ..i18n import Translator
from ..rules.loader import _safe_int, load_ruleset
from ..rules.reconstructor import reconstruct_character_build
from ..saves.discovery import detect_game_dir, discover_save_dirs, find_save_roots, is_valid_game_dir
from ..saves.models import SaveProfile
from ..saves.reader import COMPANION_FALLBACK_NAMES, _parse_character_struct
from ..ui.respec_dialog import RespecDialog
from . import fields
from .catalog import Catalog, item_from_template
from .save import EditorSave, list_field, set_value
from .widgets import Entries, choose


_SAVE_FIELDS = {
    "SAVEGAMENAME": ("Save title", "Titre de la sauvegarde"), "TIMEPLAYED": ("Play time (seconds)", "Temps de jeu (secondes)"),
    "CHEATUSED": ("Cheats used", "Triche utilisée"), "PT_GOLD": ("Credits", "Crédits"),
    "PT_ITEM_COMPONEN": ("Components", "Composants"), "PT_ITEM_CHEMICAL": ("Chemicals", "Substances chimiques"),
    "PT_XP_POOL": ("Party XP pool", "Réserve d’XP du groupe"),
}
_STATS = {
    "Str": ("Strength", "Force"), "Dex": ("Dexterity", "Dextérité"), "Con": ("Constitution", "Constitution"),
    "Int": ("Intelligence", "Intelligence"), "Wis": ("Wisdom", "Sagesse"), "Cha": ("Charisma", "Charisme"),
    "HitPoints": ("Base HP", "PV de base"), "CurrentHitPoints": ("Current HP", "PV actuels"),
    "MaxHitPoints": ("Maximum HP", "PV max."), "ForcePoints": ("Base FP", "PF de base"),
    "CurrentForce": ("Current FP", "PF actuels"), "MaxForcePoints": ("Maximum FP", "PF max."),
    "Experience": ("Experience", "Expérience"), "GoodEvil": ("Alignment (0–100)", "Alignement (0–100)"),
    "Min1HP": ("Minimum 1 HP", "Minimum 1 PV"), "Gender": ("Gender", "Genre"),
    "Appearance_Type": ("Appearance", "Apparence"), "PortraitId": ("Portrait", "Portrait"),
    "SoundSetFile": ("Sound set", "Voix"), "Race": ("Race", "Espèce"),
    "SkillPoints": ("Unspent skill points", "Points de compétence disponibles"),
    "FortSaveThrow": ("Fortitude", "Vigueur"), "RefSaveThrow": ("Reflex", "Réflexes"),
    "WillSaveThrow": ("Will", "Volonté"), "NaturalAC": ("Natural defense", "Défense naturelle"),
}
_STAT_TABLES = {"Appearance_Type": "appearance", "PortraitId": "portraits", "SoundSetFile": "soundset", "Race": "racialtypes"}
_SLOTS = {
    1: ("Head", "Tête"), 2: ("Armor", "Armure"), 8: ("Hands", "Mains"),
    16: ("Main hand", "Main principale"), 32: ("Off hand", "Main secondaire"),
    128: ("Left arm", "Bras gauche"), 256: ("Right arm", "Bras droit"),
    512: ("Implant", "Implant"), 1024: ("Belt", "Ceinture"),
    262144: ("Second set · main hand", "Second ensemble · main principale"),
    524288: ("Second set · off hand", "Second ensemble · main secondaire"),
}
_ITEM_FIELDS = {
    "StackSize": ("Quantity", "Quantité"), "Charges": ("Charges", "Charges"),
    "MaxCharges": ("Maximum charges", "Charges max."), "Identified": ("Identified", "Identifié"),
    "Plot": ("Quest item", "Objet de quête"), "Stolen": ("Stolen", "Volé"),
}


class EditorWindow(QMainWindow):
    def __init__(self, *, auto_open=True):
        super().__init__()
        self.translator = Translator()
        self.catalog: Catalog | None = None
        self.save: EditorSave | None = None
        self.resize(1060, 720)
        self.setMinimumSize(780, 530)
        self.setWindowTitle("KotOR II · Save Editor")
        self._interface()
        if auto_open:
            game = detect_game_dir()
            if game:
                self._run(lambda: self._load_game(game))

    def _l(self, en, fr):
        return fr if self.translator.lang == "fr" else en

    def _run(self, action):
        try:
            action()
            self._refresh()
        except Exception as exc:
            QMessageBox.critical(self, self._l("Save editor", "Éditeur de sauvegardes"), str(exc))

    def _interface(self):
        body = QWidget()
        self.setCentralWidget(body)
        outer = QVBoxLayout(body)
        outer.setContentsMargins(26, 22, 26, 18)
        outer.setSpacing(12)
        header = QHBoxLayout()
        brand = QLabel("KotOR II")
        brand.setObjectName("title")
        header.addWidget(brand)
        header.addWidget(QLabel(self._l("Save editor", "Éditeur de sauvegardes")))
        header.addStretch()
        about = QPushButton(self._l("About", "À propos"))
        about.clicked.connect(lambda: QMessageBox.about(
            self, "KotOR II · Save Editor", self._l(
                "Qt Widgets and PySide6 are distributed under LGPLv3.",
                "Qt Widgets et PySide6 sont distribués sous LGPLv3.",
            ),
        ))
        header.addWidget(about)
        languages = QComboBox()
        languages.addItem("English", "en")
        languages.addItem("Français", "fr")
        languages.setCurrentIndex(languages.findData(self.translator.lang))
        languages.currentIndexChanged.connect(lambda: self._language(languages.currentData()))
        header.addWidget(languages)
        outer.addLayout(header)

        source = QFrame()
        source.setObjectName("source")
        source_layout = QVBoxLayout(source)
        tools = QHBoxLayout()
        self.path_label = QLabel()
        tools.addWidget(self.path_label, 1)
        for label, fn in ((self._l("Game folder…", "Dossier du jeu…"), self._select_game),
                          (self._l("Mod folder…", "Dossier de mod…"), self._select_mod),
                          (self._l("Open save folder…", "Ouvrir une sauvegarde…"), self._select_save)):
            button = QPushButton(label)
            button.clicked.connect(lambda _, action=fn: self._run(action))
            tools.addWidget(button)
        source_layout.addLayout(tools)
        row = QHBoxLayout()
        self.slots = QComboBox()
        self.slots.activated.connect(lambda: self._run(self._open_selected))
        self.characters = QComboBox()
        self.characters.currentIndexChanged.connect(self._refresh_tables)
        row.addWidget(QLabel(self._l("Save", "Sauvegarde")))
        row.addWidget(self.slots, 3)
        row.addWidget(QLabel(self._l("Character", "Personnage")))
        row.addWidget(self.characters, 2)
        source_layout.addLayout(row)
        outer.addWidget(source)

        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, 1)
        self.pages = {}
        for key, label in (
            ("save", self._l("Save", "Sauvegarde")), ("stats", self._l("Character", "Personnage")),
            ("progress", self._l("Progression", "Progression")), ("items", self._l("Inventory", "Inventaire")),
            ("equip", self._l("Equipment", "Équipement")), ("party", self._l("Party", "Groupe")),
            ("world", self._l("Journal & globals", "Journal et variables")),
        ):
            entries = Entries()
            entries.filter.setPlaceholderText(self._l("Filter rows…", "Filtrer les lignes…"))
            self.pages[key] = entries
            self.tabs.addTab(entries, label)
        self.progress = self._section("progress", [self._l("Classes", "Classes"), self._l("Skills", "Compétences"),
                                                     self._l("Feats", "Dons"), self._l("Force powers", "Pouvoirs de Force")])
        self.power_class = QComboBox()
        self.pages["progress"].layout.insertWidget(1, self.power_class)
        self.power_class.currentIndexChanged.connect(self._refresh_progress)
        self.world = self._section("world", [self._l("Journal", "Journal"), self._l("Global numbers", "Variables numériques"),
                                             self._l("Global booleans", "Variables booléennes")])

        self._buttons("save", [(self._l("Edit…", "Modifier…"), self._edit_save)])
        self._buttons("stats", [(self._l("Edit…", "Modifier…"), self._edit_stat), ("Respec…", self._respec)])
        self.progress_buttons = self._buttons("progress", [(self._l("Edit…", "Modifier…"), self._edit_progress),
                                    (self._l("Add…", "Ajouter…"), self._add_progress),
                                    (self._l("Remove", "Retirer"), self._remove_progress)])
        self._buttons("items", [(self._l("Add item…", "Ajouter un objet…"), self._add_item),
                                 (self._l("Edit…", "Modifier…"), lambda: self._edit_item(False)),
                                 (self._l("Remove", "Retirer"), self._remove_item)])
        self._buttons("equip", [(self._l("Equip from inventory…", "Équiper depuis l’inventaire…"), self._equip),
                                 (self._l("Edit…", "Modifier…"), lambda: self._edit_item(True)),
                                 (self._l("Unequip", "Déséquiper"), self._unequip)])
        self._buttons("party", [(self._l("Edit companion…", "Modifier le compagnon…"), self._edit_party),
                                 (self._l("Toggle active party", "Ajouter ou retirer du groupe"), self._toggle_party)])
        self.world_buttons = self._buttons("world", [(self._l("Edit…", "Modifier…"), self._edit_world),
                                 (self._l("Add quest…", "Ajouter une quête…"), self._add_quest),
                                 (self._l("Remove quest", "Retirer la quête"), self._remove_quest)])

        footer = QHBoxLayout()
        self.status = QLabel()
        self.status.setWordWrap(True)
        footer.addWidget(self.status, 1)
        self.revert = QPushButton(self._l("Reload", "Recharger"))
        self.revert.clicked.connect(lambda: self._run(self._reopen))
        footer.addWidget(self.revert)
        self.write = QPushButton(self._l("Save changes…", "Enregistrer…"))
        self.write.setObjectName("primary")
        self.write.clicked.connect(lambda: self._run(self._commit))
        footer.addWidget(self.write)
        outer.addLayout(footer)
        self.setStyleSheet("""
            QMainWindow, QDialog { background: #10191e; }
            QLabel, QPushButton, QComboBox, QLineEdit, QTableWidget, QTabBar { color: #e6eef0; }
            QLabel#title { font-size: 30px; font-weight: 720; color: #e2bf7b; margin-right: 10px; }
            QFrame#source, QLineEdit, QComboBox { background: #1b292e; border: 1px solid #35454b; border-radius: 5px; }
            QLineEdit, QComboBox { padding: 6px 9px; }
            QComboBox QAbstractItemView { background: #203239; color: #e6eef0; selection-background-color: #375862; }
            QPushButton { background: #263b42; border: 1px solid #46616a; border-radius: 5px; padding: 7px 12px; }
            QPushButton:hover { background: #37515a; }
            QPushButton#primary { background: #e2bf7b; color: #172124; font-weight: 650; }
            QPushButton:disabled, QPushButton#primary:disabled { background: #202c31; color: #899a9f; border-color: #35454b; }
            QTabWidget::pane { border: 1px solid #35454b; padding: 10px; }
            QTabBar::tab { background: #1a2a31; padding: 8px 13px; }
            QTabBar::tab:selected { background: #30474e; border-bottom: 2px solid #e2bf7b; }
            QTableWidget { background: #162329; alternate-background-color: #1d2c32; gridline-color: #2a3d45;
                selection-background-color: #375862; border: 1px solid #35454b; }
            QHeaderView::section { background: #25383e; color: #e6eef0; border: 0; padding: 7px; }
        """)
        self._refresh()

    def _language(self, lang):
        tab = self.tabs.currentIndex()
        slot = self.characters.currentData()
        self.translator.set_lang(lang)
        self._interface()
        self._save_choices()
        self.characters.setCurrentIndex(max(0, self.characters.findData(slot)))
        self.tabs.setCurrentIndex(tab)

    def _section(self, key, values):
        widget = QComboBox()
        widget.addItems(values)
        self.pages[key].layout.insertWidget(0, widget)
        widget.currentIndexChanged.connect(self._refresh_tables)
        return widget

    def _buttons(self, key, actions):
        entries = self.pages[key]
        buttons = [entries.button(label, lambda _, fn=action: self._run(fn)) for label, action in actions]
        if actions[0][1].__name__.startswith("_edit"):
            entries.table.cellDoubleClicked.connect(lambda *_: self._run(actions[0][1]))
        return buttons

    def _discard(self):
        return not self.save or not self.save.dirty or QMessageBox.question(
            self, self._l("Pending changes", "Modifications en attente"),
            self._l("Discard the changes in this session?", "Abandonner les modifications de cette session ?"),
        ) == QMessageBox.StandardButton.Yes

    def closeEvent(self, event):
        if not self._discard():
            event.ignore()

    def _load_game(self, path):
        if not is_valid_game_dir(path):
            raise ValueError(self._l("Select a KotOR II installation.", "Sélectionne une installation de KotOR II."))
        catalog = Catalog(path)
        saves = discover_save_dirs(find_save_roots(path))
        new_save = EditorSave(saves[0], catalog.tlk) if saves else None
        self.catalog, self.save = catalog, new_save
        self._save_choices()

    def _select_game(self):
        path = QFileDialog.getExistingDirectory(self, self._l("Game directory", "Dossier du jeu"))
        if path and self._discard():
            self._load_game(Path(path))

    def _select_save(self):
        path = QFileDialog.getExistingDirectory(self, self._l("Save directory", "Dossier de sauvegarde"))
        if path and self._discard():
            self._open(Path(path))

    def _select_mod(self):
        if self.catalog is None:
            return
        if self.catalog.mod_dir and QMessageBox.question(
            self, self._l("Mod folder", "Dossier de mod"),
            self._l("Remove the current mod folder?", "Retirer le dossier de mod actuel ?"),
        ) == QMessageBox.StandardButton.Yes:
            self.catalog = Catalog(self.catalog.path)
            return
        path = QFileDialog.getExistingDirectory(self, self._l("Mod folder or Override", "Dossier de mod ou Override"))
        if path:
            self.catalog = Catalog(self.catalog.path, Path(path))

    def _open_selected(self):
        current = self.slots.currentData()
        if current and self._discard():
            self._open(current)
        else:
            self._save_choices()

    def _open(self, path):
        self.save = EditorSave(path, self.catalog.tlk if self.catalog else None)
        self._save_choices()

    def _reopen(self):
        if self.save and self._discard():
            self._open(self.save.path)

    def _save_choices(self):
        with QSignalBlocker(self.slots):
            self.slots.clear()
            paths = discover_save_dirs(find_save_roots(self.catalog.path)) if self.catalog else []
            if self.save and self.save.path not in paths:
                paths.insert(0, self.save.path)
            for path in paths:
                label = path.name
                if self.save and path == self.save.path:
                    label = f"{self.save.summary.save_name} · {label}"
                self.slots.addItem(label, path)
            if self.save:
                self.slots.setCurrentIndex(self.slots.findData(self.save.path))
        self._refresh()

    def _character(self):
        return self.save.characters.get(self.characters.currentData()) if self.save else None

    def _refresh(self):
        self.path_label.setText(str(self.catalog.path) if self.catalog else self._l("Choose the game installation", "Choisir l’installation du jeu"))
        if self.catalog and self.catalog.mod_dir:
            self.path_label.setText(f"{self.catalog.path}\n{self.catalog.mod_dir}")
        self.tabs.setEnabled(self.save is not None)
        self.revert.setEnabled(self.save is not None)
        self.write.setEnabled(bool(self.save and self.save.dirty))
        if self.save and self.save.dirty:
            self.status.setText(self._l("Unsaved changes", "Modifications en attente"))
        elif self.save:
            self.status.setText(str(self.save.path))
        else:
            self.status.setText(self._l("Open a save folder to begin.", "Ouvre un dossier de sauvegarde pour commencer."))
        slot = self.characters.currentData()
        with QSignalBlocker(self.characters):
            self.characters.clear()
            for char in self.save.characters.values() if self.save else ():
                self.characters.addItem(char.name, char.slot)
            self.characters.setCurrentIndex(max(0, self.characters.findData(slot)))
        self._refresh_tables()

    def _commit(self):
        if not self.save or not self.save.dirty:
            return
        tr = self.translator.t
        name = self.save.files["savenfo.res"].root.get_string("SAVEGAMENAME")
        if QMessageBox.question(self, tr("wiz_confirm_title"), tr("wiz_confirm_body", save=name)) != QMessageBox.StandardButton.Yes:
            return
        backup = self.save.commit()
        if backup:
            QMessageBox.information(self, tr("wiz_success_title"), tr("wiz_success_body", backup=str(backup), refund_line=""))
        slot = self.characters.currentData()
        self._open(self.save.path)
        self.characters.setCurrentIndex(max(0, self.characters.findData(slot)))

    def _heading(self):
        return [self._l("Field", "Champ"), self._l("Value", "Valeur")]

    def _value(self, title, initial, *, low=None, high=None):
        if isinstance(initial, int) and low is not None and high <= 2**31 - 1:
            number, accepted = QInputDialog.getInt(self, title, title, initial, low, high)
            return number if accepted else None
        text, accepted = QInputDialog.getText(self, title, title, text=str(initial))
        return (int(text.strip(), 10) if isinstance(initial, int) else text) if accepted else None

    def _pick(self, title, options):
        return choose(self, title, [self._l("ID", "ID"), self._l("Name", "Nom")],
                      ((key, (key, name)) for key, name in options.items()), self._l("Filter…", "Filtrer…"))

    def _names(self, table):
        return self.catalog.names(table) if self.catalog else {}

    def _named(self, table, value):
        return self._names(table).get(value, str(value))

    def _refresh_tables(self):
        if not self.save:
            for view in self.pages.values():
                view.fill(self._heading(), [])
            return
        self.pages["save"].fill(self._heading(), (
            ((file, field), (self._l(*labels), doc.root.acquire(field, None)))
            for file, doc in self.save.files.items() for field, labels in _SAVE_FIELDS.items() if doc.root.exists(field)
        ))
        character = self._character()
        stats = []
        if character:
            stats = [("name", (self._l("Name", "Nom"), character.name))]
            for key, labels in _STATS.items():
                if character.root.exists(key):
                    value = character.root.acquire(key, None)
                    table = _STAT_TABLES.get(key)
                    stats.append((key, (self._l(*labels), self._named(table, value) if table else value)))
        self.pages["stats"].fill(self._heading(), stats)
        selected = self.power_class.currentIndex()
        with QSignalBlocker(self.power_class):
            self.power_class.clear()
            if character:
                for entry in list_field(character.root, "ClassList"):
                    self.power_class.addItem(self._named("classes", entry.get_int32("Class")))
            self.power_class.setCurrentIndex(min(max(0, selected), self.power_class.count() - 1))
        self._refresh_progress()
        self._refresh_items()
        self._refresh_party()
        self._refresh_world()

    def _edit_save(self):
        key = self.pages["save"].selected()
        if key is None:
            return
        file, field = key
        root = self.save.files[file].root
        before = root.acquire(field, None)
        value = self._value(self._l(*_SAVE_FIELDS[field]), before, **({"low": 0, "high": 1} if field == "CHEATUSED" else {}))
        if value is not None and value != before:
            self.save.update_file(file, field, value)
            party = self.save.files.get("PARTYTABLE.res")
            linked = {"CHEATUSED": "PT_CHEAT_USED", "TIMEPLAYED": "PT_PLAYEDSECONDS"}.get(field)
            if linked and party and party.root.exists(linked):
                self.save.update_file("PARTYTABLE.res", linked, value)

    def _edit_stat(self):
        key = self.pages["stats"].selected()
        character = self._character()
        if key is None or character is None:
            return
        if key == "name":
            value = self._value(self._l("Name", "Nom"), character.name)
            if value is not None and value.strip() != character.name:
                self.save.rename(character, value.strip())
            return
        root = character.root
        before = root.acquire(key, None)
        title = self._l(*_STATS[key])
        options = self._names(_STAT_TABLES[key]) if key in _STAT_TABLES else {}
        if key == "Gender":
            options = {0: self._l("Male", "Masculin"), 1: self._l("Female", "Féminin"),
                       2: self._l("Both", "Les deux"), 3: self._l("Other", "Autre"), 4: self._l("None", "Aucun")}
        bounds = {"GoodEvil": (0, 100), "Min1HP": (0, 1)}.get(key)
        value = self._pick(title, options) if options else self._value(title, before, **({"low": bounds[0], "high": bounds[1]} if bounds else {}))
        if value is not None and value != before:
            set_value(root, key, value)
            if key == "PortraitId" and character.slot == "pc" and self.catalog:
                name = self._names("portraits").get(value)
                if name and len(name) <= 16 and self.save.files["savenfo.res"].root.exists("PORTRAIT0"):
                    self.save.update_file("savenfo.res", "PORTRAIT0", ResRef(name))
            self.save.character_changed(character, key)

    def _respec(self):
        character = self._character()
        if not character or not self.catalog:
            return
        record = _parse_character_struct(character.root, slot_id=character.slot, is_pc=character.slot == "pc",
                                         npc_index=int(character.slot[8:]) if character.slot.startswith("availnpc") else None,
                                         in_party=True, fallback_name=character.name, source_location="", tlk=self.catalog.tlk)
        rules = load_ruleset(self.catalog.path, SaveProfile.OVERHAUL, table_provider=self.catalog.table, talktable=self.catalog.tlk)
        build = reconstruct_character_build(record, rules)
        RespecDialog(parent=self, translator=self.translator, save=self.save.summary, builds=[build], target_ruleset=rules,
                     mode_label="Respec", allow_level_change=True,
                     stage_builds=lambda builds: self.save.respec(character, builds[0], rules)).exec()

    def _refresh_progress(self):
        character = self._character()
        mode = self.progress.currentIndex()
        self.power_class.setVisible(mode == 3)
        for button, visible in zip(self.progress_buttons, (mode <= 1, mode != 1, mode >= 2), strict=True):
            button.setVisible(visible)
        rows = []
        if character:
            root = character.root
            if mode == 0:
                rows = [(i, (self._named("classes", item.get_int32("Class")), item.get_int16("ClassLevel")))
                        for i, item in enumerate(list_field(root, "ClassList"))]
            elif mode == 1:
                rows = [(i, (self._named("skills", i), skill.get_uint8("Rank")))
                        for i, skill in enumerate(list_field(root, "SkillList"))]
            elif mode == 2:
                rows = [(value, (value, self._named("feat", value)))
                        for value in fields.known_ids(root, "FeatList", "Feat")]
            elif self.power_class.currentIndex() >= 0:
                entry = list_field(root, "ClassList")[self.power_class.currentIndex()]
                rows = [(value, (value, self._named("spells", value)))
                        for value in fields.known_ids(entry, "KnownList0", "Spell")]
        self.pages["progress"].fill(self._heading(), rows)

    def _change_class(self, character, index):
        options = self._names("classes")
        current = list_field(character.root, "ClassList")[index] if index is not None else None
        if current is not None and QMessageBox.question(
            self, self._l("Class", "Classe"), self._l("Change the class as well as its level?", "Changer aussi la classe en plus du niveau ?"),
        ) == QMessageBox.StandardButton.No:
            id_value = current.get_int32("Class")
        else:
            id_value = self._pick(self._l("Class", "Classe"), options)
        if id_value is None:
            return
        level = self._value(self._l("Class level", "Niveau de classe"), current.get_int16("ClassLevel") if current else 1, low=1, high=50)
        if level is None:
            return
        row = self.catalog.table("classes").get_row(id_value)
        fields.change_class(character.root, index, id_value, level,
                            hit_die=max(0, _safe_int(row.get_string("hitdie"), 0)),
                            force_die=max(0, _safe_int(row.get_string("forcedie"), 0)))
        self.save.character_changed(character, "ClassList", "LvlStatList")

    def _edit_progress(self):
        character = self._character()
        index = self.pages["progress"].selected()
        if character is None or index is None:
            return
        mode = self.progress.currentIndex()
        if mode == 0:
            self._change_class(character, index)
        elif mode == 1:
            skills = list_field(character.root, "SkillList")
            value = self._value(self._named("skills", index), skills[index].get_uint8("Rank"), low=0, high=255)
            if value is not None:
                skills[index].set_uint8("Rank", value)
                character.root.set_list("SkillList", skills)
                self.save.character_changed(character, "SkillList")

    def _add_progress(self):
        character = self._character()
        mode = self.progress.currentIndex()
        if character is None or not self.catalog:
            return
        if mode == 0:
            self._change_class(character, None)
        elif mode in (2, 3):
            class_index = self.power_class.currentIndex()
            if mode == 3 and class_index < 0:
                return
            options = self._names("feat" if mode == 2 else "spells")
            if mode == 3:
                table = self.catalog.table("spells")
                # Exclure les entrées d'objets et de talents qui partagent spells.2da.
                options = {value: name for value, name in options.items()
                           if table.get_row(value).get_string("usertype") == "1"}
            value = self._pick(self._l("Add a feat or power", "Ajouter un don ou un pouvoir"), options)
            if value is not None:
                self._change_known(character, mode, value, True)

    def _remove_progress(self):
        character = self._character()
        mode = self.progress.currentIndex()
        value = self.pages["progress"].selected()
        if character and mode in (2, 3) and value is not None:
            self._change_known(character, mode, value, False)

    def _change_known(self, char, mode, value, add):
        if mode == 2:
            fields.change_feat(char.root, value, add)
            label = "FeatList"
        else:
            fields.change_power(char.root, self.power_class.currentIndex(), value, add)
            label = "ClassList"
        self.save.character_changed(char, label, "LvlStatList")

    def _inventory(self):
        return list_field(self.save.inventory, "ItemList")

    def _item_label(self, item):
        return self.catalog.item_name(item) if self.catalog else str(item.acquire("Tag", ""))

    def _refresh_items(self):
        self.pages["items"].fill([self._l("Item", "Objet"), "ResRef / Tag", self._l("Quantity", "Quantité")], (
            (i, (self._item_label(it), it.acquire("TemplateResRef", "") or it.acquire("Tag", ""), it.acquire("StackSize", 1)))
            for i, it in enumerate(self._inventory())
        ))
        character = self._character()
        equipped = {it.struct_id: it for it in list_field(character.root, "Equip_ItemList")} if character else {}
        slots = {**_SLOTS, **{slot: (str(slot), str(slot)) for slot in equipped if slot not in _SLOTS}}
        self.pages["equip"].fill([self._l("Slot", "Emplacement"), self._l("Item", "Objet")], (
            (slot, (self._l(*label), self._item_label(equipped[slot]) if slot in equipped else "—"))
            for slot, label in slots.items() if character
        ))

    def _add_item(self):
        if not self.catalog:
            return
        ref = self._pick(self._l("Installed item templates", "Modèles d’objets installés"), self.catalog.templates)
        if ref is None:
            return
        quantity = self._value(self._l("Quantity", "Quantité"), 1, low=1, high=65535)
        if quantity is not None:
            items = self._inventory()
            items.append(item_from_template(self.catalog.template(ref), ref, quantity))
            self.save.set_inventory(items)

    def _remove_item(self):
        index = self.pages["items"].selected()
        if index is not None:
            items = self._inventory()
            if QMessageBox.question(self, self._l("Remove item", "Retirer l’objet"), self._item_label(items[index])) != QMessageBox.StandardButton.Yes:
                return
            items.remove(index)
            self.save.set_inventory(items)

    def _edit_item(self, equipped):
        index = self.pages["equip" if equipped else "items"].selected()
        if index is None:
            return
        character = self._character() if equipped else None
        items = list_field(character.root, "Equip_ItemList") if character else self._inventory()
        item = next((it for it in items if it.struct_id == index), None) if equipped else items[index]
        if item is None:
            return
        options = {key: self._l(*labels) for key, labels in _ITEM_FIELDS.items()
                   if item.exists(key) and (not equipped or key != "StackSize")}
        key = self._pick(self._item_label(item), options)
        if key is None:
            return
        low, high = (1, 65535) if key == "StackSize" else (0, 255) if key in ("Charges", "MaxCharges") else (0, 1)
        value = self._value(options[key], item.acquire(key, None), low=low, high=high)
        if value is not None:
            set_value(item, key, value)
            if character:
                character.root.set_list("Equip_ItemList", items)
                self.save.character_changed(character, "Equip_ItemList")
            else:
                self.save.set_inventory(items)

    def _equip(self):
        character = self._character()
        slot = self.pages["equip"].selected()
        if not character or slot is None or not self.catalog:
            return
        items = self._inventory()
        allowed = {262144: 16, 524288: 32}.get(slot, slot)
        choices = {i: self._item_label(it) for i, it in enumerate(items)
                   if self.catalog.equipment_mask(it.acquire("BaseItem", -1)) & allowed and not it.acquire("NonEquippable", 0)}
        if not choices:
            QMessageBox.information(self, self._l("Equipment", "Équipement"),
                                    self._l("The inventory has no item for this slot.", "L’inventaire ne contient aucun objet pour cet emplacement."))
            return
        index = self._pick(self._l("Equip from inventory", "Équiper depuis l’inventaire"), choices)
        if index is not None:
            fields.equip(character.root, items, index, slot, self.catalog.equipment_mask(items[index].acquire("BaseItem", -1)))
            self.save.set_inventory(items)
            self.save.character_changed(character, "Equip_ItemList")

    def _unequip(self):
        character = self._character()
        slot = self.pages["equip"].selected()
        if character and slot is not None:
            items = self._inventory()
            initial = len(items)
            fields.unequip(character.root, items, slot)
            if len(items) != initial:
                self.save.set_inventory(items)
                self.save.character_changed(character, "Equip_ItemList")

    def _party(self):
        doc = self.save.files.get("PARTYTABLE.res")
        return doc.root if doc else None

    def _refresh_party(self):
        root = self._party()
        rows = []
        if root is not None:
            active = {entry.get_int32("PT_MEMBER_ID") for entry in list_field(root, "PT_MEMBERS")}
            influence = list_field(root, "PT_INFLUENCE")
            for i, companion in enumerate(list_field(root, "PT_AVAIL_NPCS")):
                record = self.save.characters.get(f"availnpc{i}")
                name = record.name if record else COMPANION_FALLBACK_NAMES.get(i, str(i))
                rows.append((i, (name, "✓" if companion.acquire("PT_NPC_AVAIL", 0) else "—",
                                 "✓" if companion.acquire("PT_NPC_SELECT", 0) else "—", "✓" if i in active else "—",
                                 influence[i].acquire("PT_NPC_INFLUENCE", None) if i < len(influence) else "—")))
        self.pages["party"].fill([self._l("Companion", "Compagnon"), self._l("Available", "Disponible"),
                                  self._l("Selectable", "Sélectionnable"), self._l("Active", "Actif"), "Influence"], rows)

    def _edit_party(self):
        index = self.pages["party"].selected()
        root = self._party()
        if root is None or index is None:
            return
        flags = list_field(root, "PT_AVAIL_NPCS")
        influence = list_field(root, "PT_INFLUENCE")
        options = {"PT_NPC_AVAIL": self._l("Available", "Disponible"),
                   "PT_NPC_SELECT": self._l("Selectable", "Sélectionnable")}
        if index < len(influence):
            options["PT_NPC_INFLUENCE"] = "Influence"
        key = self._pick(self._l("Companion", "Compagnon"), options)
        if key is not None:
            is_influence = key == "PT_NPC_INFLUENCE"
            entries = influence if is_influence else flags
            current = entries[index].acquire(key, 0)
            value = self._value(options[key], current, low=0, high=100 if is_influence else 1)
            if value is not None:
                set_value(entries[index], key, value)
                root.set_list("PT_INFLUENCE" if is_influence else "PT_AVAIL_NPCS", entries)
                self.save.pending_files.add("PARTYTABLE.res")

    def _toggle_party(self):
        index = self.pages["party"].selected()
        root = self._party()
        if index is None or root is None:
            return
        active = any(entry.get_int32("PT_MEMBER_ID") == index for entry in list_field(root, "PT_MEMBERS"))
        if not active and f"availnpc{index}" not in self.save.characters:
            raise ValueError(self._l("The save has no character data for this companion.", "La sauvegarde ne contient pas les données de ce compagnon."))
        fields.set_party_member(root, index, not active)
        self.save.pending_files.add("PARTYTABLE.res")

    def _quests(self):
        return self.catalog.quests if self.catalog else {}

    def _refresh_world(self):
        mode = self.world.currentIndex()
        for button in self.world_buttons[1:]:
            button.setVisible(mode == 0)
        party = self._party()
        if mode == 0 and party is not None:
            rows = []
            for i, entry in enumerate(list_field(party, "JNL_Entries")):
                tag = entry.get_string("JNL_PlotID")
                value = entry.get_int32("JNL_State")
                title, stages = self._quests().get(tag, (tag, {}))
                text = stages.get(value, "").splitlines()
                rows.append((i, (title, value, text[0][:130] if text else tag)))
            self.pages["world"].fill([self._l("Quest", "Quête"), self._l("Stage", "Étape"),
                                      self._l("Journal entry", "Entrée du journal")], rows)
            return
        variables = self.save.files.get("GLOBALVARS.res")
        values = fields.globals_values(variables.root, mode == 2) if variables and mode else []
        self.pages["world"].fill(self._heading(), enumerate(values))

    def _edit_world(self):
        index = self.pages["world"].selected()
        if index is None:
            return
        mode = self.world.currentIndex()
        if mode == 0:
            party = self._party()
            journal = list_field(party, "JNL_Entries")
            entry = journal[index]
            tag = entry.get_string("JNL_PlotID")
            stage = self._quest_stage(tag, entry.get_int32("JNL_State"))
            if stage is not None:
                entry.set_int32("JNL_State", stage)
                party.set_list("JNL_Entries", journal)
                self.save.pending_files.add("PARTYTABLE.res")
        else:
            root = self.save.files["GLOBALVARS.res"].root
            name, current = fields.globals_values(root, mode == 2)[index]
            value = self._value(name, current, low=0, high=1 if mode == 2 else 255)
            if value is not None and value != current:
                fields.set_global(root, mode == 2, index, value)
                self.save.pending_files.add("GLOBALVARS.res")

    def _quest_stage(self, tag, initial=0):
        title, stages = self._quests().get(tag, (tag, {}))
        if stages:
            return self._pick(title, {key: (text.splitlines()[0][:130] if text.strip() else str(key)) for key, text in stages.items()})
        return self._value(title, initial, low=0, high=2**31 - 1)

    def _add_quest(self):
        party = self._party()
        if self.world.currentIndex() != 0 or party is None:
            return
        journal = list_field(party, "JNL_Entries")
        existing = {entry.get_string("JNL_PlotID").casefold() for entry in journal}
        tag = self._pick(self._l("Add a quest", "Ajouter une quête"),
                         {key: value[0] for key, value in self._quests().items() if key.casefold() not in existing})
        if tag is not None:
            stage = self._quest_stage(tag)
            if stage is not None:
                date, time = max(((entry.get_uint32("JNL_Date"), entry.get_uint32("JNL_Time")) for entry in journal), default=(0, 0))
                entry = journal.add(journal[0].struct_id if len(journal) else 0)
                entry.set_string("JNL_PlotID", tag)
                entry.set_int32("JNL_State", stage)
                entry.set_uint32("JNL_Date", date)
                entry.set_uint32("JNL_Time", time)
                party.set_list("JNL_Entries", journal)
                self.save.pending_files.add("PARTYTABLE.res")

    def _remove_quest(self):
        index = self.pages["world"].selected()
        party = self._party()
        if self.world.currentIndex() == 0 and party is not None and index is not None:
            journal = list_field(party, "JNL_Entries")
            journal.remove(index)
            party.set_list("JNL_Entries", journal)
            self.save.pending_files.add("PARTYTABLE.res")


def run(*, check_startup=False):
    app = QApplication([])
    app.setApplicationName("KotOR II Save Editor")
    if check_startup:
        window = EditorWindow(auto_open=False)
        game = detect_game_dir()
        if game:
            window._load_game(game)
        window.show()
        app.processEvents()
        window.close()
        return 0
    window = EditorWindow()
    window.show()
    return app.exec()
