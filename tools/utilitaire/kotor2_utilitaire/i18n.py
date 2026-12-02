"""Textes d'interface bilingues (FR / EN) centralisés.

Les noms de dons, pouvoirs, classes et objets sont lus dynamiquement dans le
dialog.tlk de l'installation du joueur ; ce module ne contient que les libellés
propres à l'outil.
"""

from __future__ import annotations

DEFAULT_LANG = "en"
SUPPORTED_LANGS = ("en", "fr")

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
    "folder_label": {
        "fr": "Dossier KotOR 2 / sauvegardes :",
        "en": "KotOR 2 / saves folder:",
    },
    "folder_not_found": {
        "fr": "Aucune installation détectée — choisissez un dossier manuellement",
        "en": "No installation detected — browse for a folder manually",
    },
    "btn_browse": {
        "fr": "Parcourir…",
        "en": "Browse…",
    },
    "btn_refresh": {
        "fr": "Actualiser",
        "en": "Refresh",
    },
    "browse_dialog_title": {
        "fr": "Sélectionner le dossier KotOR 2 ou un dossier de sauvegardes",
        "en": "Select KotOR 2 folder or a saves folder",
    },
    "saves_group_title": {
        "fr": "Sauvegardes détectées",
        "en": "Detected saves",
    },
    "col_save_name": {
        "fr": "Sauvegarde",
        "en": "Save",
    },
    "col_area": {
        "fr": "Zone",
        "en": "Area",
    },
    "col_profile": {
        "fr": "Profil",
        "en": "Profile",
    },
    "col_gold": {
        "fr": "Crédits",
        "en": "Credits",
    },
    "profile_overhaul": {
        "fr": "D20-Overhaul",
        "en": "D20-Overhaul",
    },
    "profile_vanilla": {
        "fr": "Vanilla",
        "en": "Vanilla",
    },
    "profile_unknown": {
        "fr": "Inconnu",
        "en": "Unknown",
    },
    "chars_group_title": {
        "fr": "Personnages de la sauvegarde",
        "en": "Characters in save",
    },
    "col_char_name": {
        "fr": "Personnage",
        "en": "Character",
    },
    "col_level": {
        "fr": "Niveau",
        "en": "Level",
    },
    "col_xp": {
        "fr": "XP",
        "en": "XP",
    },
    "col_history": {
        "fr": "Historique",
        "en": "History",
    },
    "history_yes": {
        "fr": "Complet ({n} niv.)",
        "en": "Full ({n} lvl)",
    },
    "history_no": {
        "fr": "Repli auto",
        "en": "Auto fallback",
    },
    "mode_section_title": {
        "fr": "Actions",
        "en": "Actions",
    },
    "mode_convert": {
        "fr": "Conversion de sauvegarde (toute la sauvegarde)",
        "en": "Save Conversion (entire save)",
    },
    "mode_convert_desc": {
        "fr": "Convertit toute la sauvegarde (Exilé, tous les compagnons et objets) entre Vanilla (TSLRCM) et D20-Overhaul. Seuls les choix impossibles à automatiser vous seront soumis.",
        "en": "Converts the entire save (Exile, all companions, and items) between Vanilla (TSLRCM) and D20-Overhaul. Only choices that cannot be automated will require your input.",
    },
    "mode_respec": {
        "fr": "Respec (personnage sélectionné)",
        "en": "Respec (selected character)",
    },
    "mode_respec_desc": {
        "fr": "Reconstruit le personnage sélectionné du niveau 1 au niveau souhaité (gain ou perte de niveaux sans modifier l'XP).",
        "en": "Rebuilds the selected character from level 1 to your target level (gain or lose levels without changing XP).",
    },
    "wiz_char_selector": {
        "fr": "Personnage :",
        "en": "Character:",
    },
    "wiz_char_name_label": {
        "fr": "Nom :",
        "en": "Name:",
    },
    "wiz_confirm_pending_chars_warn": {
        "fr": "Attention : des choix non attribués restent en suspens sur : {summary}.\n\n",
        "en": "Warning: unassigned choices remain pending on: {summary}.\n\n",
    },
    "status_ready": {
        "fr": "v{version} — {count} sauvegarde(s) détectée(s) (PySide6 / LGPLv3)",
        "en": "v{version} — {count} save(s) detected (PySide6 / LGPLv3)",
    },
    "err_no_game_dir": {
        "fr": "Impossible de charger les tables .2da : sélectionnez d'abord le dossier d'installation KotOR 2 (contenant swkotor2.exe / chitin.key).",
        "en": "Cannot load .2da tables: please select the KotOR 2 installation folder first (containing swkotor2.exe / chitin.key).",
    },
    "err_title": {
        "fr": "Erreur",
        "en": "Error",
    },
    # Assistant Respec / Conversion
    "wiz_title": {
        "fr": "{mode} — {char}",
        "en": "{mode} — {char}",
    },
    "wiz_target_level": {
        "fr": "Niveau cible :",
        "en": "Target level:",
    },
    "wiz_xp_preserved": {
        "fr": "XP conservée : {xp}",
        "en": "XP preserved: {xp}",
    },
    "wiz_class_label": {
        "fr": "Classe à ce niveau :",
        "en": "Class at this level:",
    },
    "wiz_multiclass_btn": {
        "fr": "Multiclassage (classe de prestige…)",
        "en": "Multiclass (prestige class…)",
    },
    "wiz_multiclass_apply_rest": {
        "fr": "Appliquer cette classe à tous les niveaux suivants ({n} → {max})",
        "en": "Apply this class to all following levels ({n} → {max})",
    },
    "wiz_tab_stats": {
        "fr": "Caractéristiques & Compétences",
        "en": "Abilities & Skills",
    },
    "wiz_tab_feats": {
        "fr": "Dons",
        "en": "Feats",
    },
    "wiz_tab_powers": {
        "fr": "Pouvoirs de la Force",
        "en": "Force Powers",
    },
    "wiz_tab_items": {
        "fr": "Objets & Remboursement",
        "en": "Items & Refund",
    },
    "wiz_base_abil_group": {
        "fr": "Caractéristiques de base (Niveau 1) — Points restants : {rem} / {budget}",
        "en": "Base Abilities (Level 1) — Remaining points: {rem} / {budget}",
    },
    "wiz_abil_inc_label": {
        "fr": "Augmentation de caractéristique (+1 au niveau {lvl}) :",
        "en": "Ability score increase (+1 at level {lvl}):",
    },
    "wiz_skills_group": {
        "fr": "Compétences (Points restants : {pts})",
        "en": "Skills (Remaining points: {pts})",
    },
    "wiz_col_skill": {
        "fr": "Compétence",
        "en": "Skill",
    },
    "wiz_col_type": {
        "fr": "Type",
        "en": "Type",
    },
    "wiz_col_prev": {
        "fr": "Acquis",
        "en": "Prior",
    },
    "wiz_col_add": {
        "fr": "+ Ce niveau",
        "en": "+ This level",
    },
    "wiz_col_total": {
        "fr": "Total",
        "en": "Total",
    },
    "wiz_skill_class": {
        "fr": "Classe (1 pt)",
        "en": "Class (1 pt)",
    },
    "wiz_skill_cross": {
        "fr": "Hors classe (2 pts)",
        "en": "Cross-class (2 pts)",
    },
    "wiz_search_placeholder": {
        "fr": "Filtrer par nom…",
        "en": "Filter by name…",
    },
    "wiz_only_avail": {
        "fr": "Afficher uniquement les choix disponibles",
        "en": "Show available choices only",
    },
    "wiz_feat_slots": {
        "fr": "Dons à choisir à ce niveau : {chosen} / {quota} (restants : {rem})",
        "en": "Feats to pick at this level: {chosen} / {quota} (remaining: {rem})",
    },
    "wiz_power_slots": {
        "fr": "Pouvoirs à choisir à ce niveau : {chosen} / {quota} (restants : {rem})",
        "en": "Powers to pick at this level: {chosen} / {quota} (remaining: {rem})",
    },
    "wiz_pending_notes": {
        "fr": "Choix non convertibles mis en suspens : {notes}",
        "en": "Non-convertible choices put on hold: {notes}",
    },
    "wiz_cascade_notice": {
        "fr": "Cascade : « {name} » était pris au(x) niveau(x) {levels} — un choix supplémentaire y a été libéré.",
        "en": "Cascade: '{name}' was taken at level(s) {levels} — an extra choice was freed there.",
    },
    "wiz_lvl_item_ok": {
        "fr": "Niv. {lvl} — {cls} ✓",
        "en": "Lvl {lvl} — {cls} ✓",
    },
    "wiz_lvl_item_pending": {
        "fr": "Niv. {lvl} — {cls} ⚠ ({n} à choisir)",
        "en": "Lvl {lvl} — {cls} ⚠ ({n} pending)",
    },
    "wiz_btn_prev": {
        "fr": "← Précédent",
        "en": "← Previous",
    },
    "wiz_btn_next": {
        "fr": "Suivant →",
        "en": "Next →",
    },
    "wiz_btn_next_pending": {
        "fr": "Prochain choix en suspens",
        "en": "Next pending choice",
    },
    "wiz_btn_cancel": {
        "fr": "Annuler",
        "en": "Cancel",
    },
    "wiz_btn_apply": {
        "fr": "Appliquer & Sauvegarder (backup auto)",
        "en": "Apply & Save (auto backup)",
    },
    "wiz_items_none": {
        "fr": "Aucun objet exclusif D20-Overhaul détecté dans cette sauvegarde.",
        "en": "No D20-Overhaul exclusive items detected in this save.",
    },
    "wiz_items_converted_hdr": {
        "fr": "Objets convertis vers leur équivalent Vanilla ({n}) :",
        "en": "Items converted to their Vanilla equivalent ({n}):",
    },
    "wiz_items_removed_hdr": {
        "fr": "Objets supprimés et remboursés ({n}) — Total remboursé : {gold} crédits :",
        "en": "Items removed and refunded ({n}) — Total refunded: {gold} credits:",
    },
    "wiz_confirm_title": {
        "fr": "Confirmer l'écriture sur la sauvegarde",
        "en": "Confirm writing to save",
    },
    "wiz_confirm_pending_warn": {
        "fr": "Attention : il reste des choix non attribués au(x) niveau(x) {levels}.\n\n",
        "en": "Warning: unassigned choices remain at level(s) {levels}.\n\n",
    },
    "wiz_confirm_items_summary": {
        "fr": "Objets convertis : {conv} | Objets supprimés : {rem} | Crédits remboursés : +{gold}\n\n",
        "en": "Converted items: {conv} | Removed items: {rem} | Refunded credits: +{gold}\n\n",
    },
    "wiz_confirm_body": {
        "fr": "Un backup complet horodaté sera créé automatiquement avant toute modification.\n\nAppliquer les changements sur « {save} » ?",
        "en": "A full timestamped backup will be created automatically before any modification.\n\nApply changes to '{save}'?",
    },
    "wiz_success_title": {
        "fr": "Sauvegarde mise à jour",
        "en": "Save updated",
    },
    "wiz_success_body": {
        "fr": "Modifications appliquées avec succès !\n\nBackup créé dans :\n{backup}{refund_line}",
        "en": "Changes applied successfully!\n\nBackup created at:\n{backup}{refund_line}",
    },
    "wiz_success_refund": {
        "fr": "\n\nCrédits remboursés dans la sauvegarde : +{gold}",
        "en": "\n\nCredits refunded to save: +{gold}",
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
