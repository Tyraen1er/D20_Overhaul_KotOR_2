# Handoff — Distribution

- **2026-12-06 — Assemblage complet de la release v1.3** :
  - **`tools/build_installer.py`** mis à jour :
    - Lecture dynamique de `MOD_VERSION` (`"1.3"`) depuis `tools/paths.py` pour `RELEASE_ZIP_NAME`, `generate_info_rtf()` et `generate_usage_readme_txt()`.
    - Alignement de toutes les clés FR→EN de `EN_TLK_FALLBACK_MAP` suite au retrait de `[Mod D20-Overhaul]` (d'après `droides_extra_tlk_en.md` et `dialog.tlk`) : **347 chaînes TLK, 0 fallback FR**.
    - Intégration des **2 nouveaux PDF Mémento Builds** (`KotOR2_D20_Overhaul_Memento_Builds_FR.pdf` & `KotOR2_D20_Overhaul_Build_Cheatsheet_EN.pdf`) dans `PDF_GUIDES` et `README.txt`.
    - Vérification de l'inclusion de `kotor2logo.tga` (`V. 1.3`) dans `tslpatchdata/`, `changes_en/fr.ini` (`Replace423=kotor2logo.tga`) et le `.zip`.
  - **`tools/verify_coherence.py`** enrichi : contrôle désormais les **4 PDF FR/EN** (fraîcheur + présence/taille dans le `.zip`) et la synchronisation de **`kotor2logo.tga`** (`Override/` / `tslpatchdata/` / `.zip`).
  - **Livrables régénérés** :
    - 4 PDF dans `docs/` (`Guide_Joueur_FR.pdf` 1,89 Mo, `Player_Guide_EN.pdf` 1,86 Mo, `Memento_Builds_FR.pdf` 762 Ko, `Build_Cheatsheet_EN.pdf` 755 Ko).
    - `installer/` + `dist/KotOR2_D20_Overhaul_v1.3.zip` (**52,33 Mo, 1 240 fichiers**, embarquant `Kotor2_D20_Overhaul_Utilitaire.exe` v1.0.1 de 47,00 Mo) ; ancienne archive `dist/KotOR2_D20_Overhaul_v1.2.zip` supprimée.
  - **Double porte de sortie verte** : `tools/verify_overhaul.py` (**`280 PASSED, 0 FAILED`**) et `tools/verify_coherence.py` (**`54 PASSED, 0 FAILED`**, exit 0).
  - **Notes de version v1.3 (FR & EN)** créées dans `nests/Distribution/content/CHANGELOG_v1.3.md`.
- **2026-12-06 (resync v1.3 — `\n` CSV FR restaurés + 95 fiches individuelles par rang `Spé Pouvoirs.csv` / `Force Powers.csv`)** :
  - `tools/build_installer.py` : mapping `fr_to_en_spell_desc` adapté pour splitter `Description (mod)` sur `\n---\n` (1:1 par rang, normalisation `\r\n` → `\n` + `sanitize_tlk`).
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.3.zip` reconstruits (**52,33 Mo, 1 240 fichiers**, **402 chaînes TLK EN/FR, 0 fallback FR**, 16 tables, 1 057 fichiers Override, 146 patchs GFF).
  - Double porte de sortie verte : `tools/verify_overhaul.py` (**`281 PASSED, 0 FAILED`**) et `tools/verify_coherence.py` (**`54 PASSED, 0 FAILED`**, exit 0).
  - `inbox.md` vidé, `documentation.md` et `plan.md` mis à jour. Aucun `git commit` ni `git push` effectué.
