"""Textes d'interface bilingues (FR / EN) centralisés.

Les noms de dons, pouvoirs, classes et objets sont lus dynamiquement dans le
dialog.tlk de l'installation du joueur ; ce module ne contient que les libellés
propres à l'outil.
"""

from __future__ import annotations

DEFAULT_LANG = "fr"
SUPPORTED_LANGS = ("fr", "en")

STRINGS: dict[str, dict[str, str]] = {
    "app_title": {
        "fr": "KotOR 2 D20-Overhaul — Conversion & Respec",
        "en": "KotOR 2 D20-Overhaul — Save Converter & Respec",
    },
    "header_subtitle": {
        "fr": "Outil externe de conversion de sauvegardes (Vanilla ↔ D20-Overhaul) et de Respec",
        "en": "External save converter (Vanilla ↔ D20-Overhaul) and Respec utility",
    },
    "lang_label": {
        "fr": "Langue :",
        "en": "Language:",
    },
    "mode_section_title": {
        "fr": "Choisir une action",
        "en": "Choose an action",
    },
    "mode_convert": {
        "fr": "Conversion de sauvegarde",
        "en": "Save Conversion",
    },
    "mode_convert_desc": {
        "fr": "Convertir une sauvegarde entre Vanilla (TSLRCM) et D20-Overhaul. Seuls les choix impossibles à automatiser vous seront soumis.",
        "en": "Convert a save between Vanilla (TSLRCM) and D20-Overhaul. Only choices that cannot be automated will require your input.",
    },
    "mode_respec": {
        "fr": "Respec",
        "en": "Respec",
    },
    "mode_respec_desc": {
        "fr": "Reconstruire l'Exilé ou un compagnon du niveau 1 au niveau souhaité (gain ou perte de niveaux sans modifier l'XP).",
        "en": "Rebuild the Exile or a companion from level 1 to your target level (gain or lose levels without changing XP).",
    },
    "mode_both": {
        "fr": "Conversion + Respec",
        "en": "Conversion + Respec",
    },
    "mode_both_desc": {
        "fr": "Convertir le profil de la sauvegarde et lancer immédiatement un Respec complet dans le mode cible.",
        "en": "Convert the save profile and immediately run a full Respec in the target mode.",
    },
    "status_ready": {
        "fr": "Prêt — Socle v{version} (PySide6 / LGPLv3)",
        "en": "Ready — Core v{version} (PySide6 / LGPLv3)",
    },
    "coming_soon_title": {
        "fr": "En cours de développement",
        "en": "Work in progress",
    },
    "coming_soon_body": {
        "fr": "Ce module sera connecté dans les prochaines étapes (lecture des sauvegardes et moteur d20).",
        "en": "This module will be connected in the upcoming steps (save reader and d20 rules engine).",
    },
}


class Translator:
    """Gestionnaire de traduction léger avec bascule dynamique FR/EN."""

    def __init__(self, lang: str = DEFAULT_LANG) -> None:
        self._lang = lang if lang in SUPPORTED_LANGS else DEFAULT_LANG

    @property
    def lang(self) -> str:
        return self._lang

    def set_lang(self, lang: str) -> None:
        if lang in SUPPORTED_LANGS:
            self._lang = lang

    def t(self, key: str, **kwargs: object) -> str:
        entry = STRINGS.get(key)
        if entry is None:
            return key
        text = entry.get(self._lang) or entry.get(DEFAULT_LANG) or key
        return text.format(**kwargs) if kwargs else text
