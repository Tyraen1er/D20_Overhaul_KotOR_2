# Handoff — Distribution

- **2026-12-06 — Assemblage complet de la release v1.2** (avec coordination `Mod-Moteur`, `Rédacteur-en-chef` et `Traducteur-EN` sur les deux ajouts de dernière minute de l'utilisateur) :
  - **Ajustements pré-release coordonnés** :
    - `Mod-Moteur` : 7 boucliers déflecteurs droïdes vanilla rétablis (`d_shield_01..06.uti`, `d_t3m4_03.uti` retirés d'`Override/`), remplacés par 3 exemplaires d'`Interface Tactique Droïde` (`ov_drd_console.uti`, emplacement bouclier droïde, `Plot=1`, `Cost=0`, non vendable/achetable/lootable) remis automatiquement dans l'inventaire (`273 PASSED, 0 FAILED`).
    - `Rédacteur-en-chef` & `Traducteur-EN` : ajout de la présentation de `Kotor2_D20_Overhaul_Utilitaire.exe` et de la recommandation de Respec après mise à jour (dès qu'une classe est modifiée) dans `docs/README.md`, `docs/en/README.md`, `README.md` racine, et mise à jour de `docs/05_*` / `docs/en/05_*` pour `Interface Tactique Droïde` / `Droid Tactical Interface` + blocs changelogs FR/EN prêts à copier.
  - **`tools/build_installer.py`** mis à jour pour **v1.2** :
    - Bump `v1.1` → `v1.2` (`RELEASE_ZIP_NAME`, `generate_info_rtf()`, `generate_usage_readme_txt()` + recommandation Respec EN/FR dans `README.txt`).
    - Ajout des 5 nouvelles tables `.2da` dans `TABLE_NAMES` (`classes.2da`, `skills.2da`, `effecticon.2da`, `placeables.2da`, `chemicalcreate.2da` — **16 tables** au total).
    - Traduction EN complète (**344 chaînes TLK, 0 fallback FR**) : `_load_droid_en_tlk_map()` (90 blocs + 27 écrans composites `TLK_DROID_CONF_*`) + 42 entrées additionnelles v1.2 dans `EN_TLK_FALLBACK_MAP`.
    - Patchs `[GFFList]` dynamiques ajoutés pour `ov_drd_conv.dlg` (14 StrRef), `ov_drd_lvl.dlg` (45 StrRef), `ov_drd_term/lterm/turret.utp` (`LocName(strref)` + `Appearance=2DAMEMORY` sur `placeables.2da`), et `.uti` custom (`LocalizedName(strref)`, `DescIdentified(strref)`, `CastSpell` `2DAMEMORY` sur `spells.2da`).
  - **Livrables générés** :
    - `docs/KotOR2_D20_Overhaul_Guide_Joueur_FR.pdf` (1,88 Mo) et `docs/KotOR2_D20_Overhaul_Player_Guide_EN.pdf` (1,85 Mo).
    - `installer/` + `dist/KotOR2_D20_Overhaul_v1.2.zip` (**51,17 Mo, 1 237 fichiers**, embarquant `Kotor2_D20_Overhaul_Utilitaire.exe` v1.0.1 de 47,00 Mo) ; ancienne archive `dist/KotOR2_D20_Overhaul_v1.1.zip` supprimée.
  - **Double porte de sortie verte** : `tools/verify_overhaul.py` (**`273 PASSED, 0 FAILED`**) et `tools/verify_coherence.py` (**`48 PASSED, 0 FAILED`**, exit 0).
  - `inbox.md` vidé, `documentation.md` et `plan.md` mis à jour. Aucun `git commit` ni `git push` effectué.
