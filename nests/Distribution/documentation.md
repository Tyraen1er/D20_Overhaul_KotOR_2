# Documentation — Chaîne de Fabrication & Distribution

## Périmètre du nid

`Distribution` est le **responsable du produit fini** : il transforme les sources produites par `Mod-Moteur` (`mods/overhaul/`), `Rédacteur-en-chef` (`docs/*.md`), `Traducteur-EN` (`docs/en/*.md`, `csv/en/`, `HOW_TO_TRANSLATE.md`) et `Utilitaire` (`.exe`) en livrables prêts à publier (`docs/*.pdf`, `installer/`, `dist/`), sans toucher au code interne du mod.

## Chaîne de fabrication

1. **Montée de version (`MOD_VERSION` dans `tools/paths.py`)** :
   - Source de vérité unique : `MOD_VERSION` dans `tools/paths.py` (actuellement `"1.3"`).
   - À chaque montée de version, mettre à jour `MOD_VERSION` dans `tools/paths.py`, laisser `Mod-Moteur` (ou relancer `tools/build_overhaul.py`) régénérer le logo menu principal `mods/overhaul/Override/kotor2logo.tga` (`D20 OVERHAUL  V. {MOD_VERSION}`), puis lancer `build_pdf.py` et `build_installer.py -z` (qui lit `MOD_VERSION` directement pour `RELEASE_ZIP_NAME`, `info_en/fr.rtf`, `Readme.rtf` et `README.txt`).
2. **Guides PDF FR & EN (`tools/build_pdf.py`)** :
   - Commande : `.\.venv\Scripts\python.exe tools\build_pdf.py`
   - Convertisseur Markdown → HTML autonome (stdlib Python uniquement, HTML temporaire purgé après rendu) puis impression A4 via Chrome/Edge headless (`--headless=new --print-to-pdf`).
   - Produit **4 PDF** dans `docs/` :
     - `KotOR2_D20_Overhaul_Guide_Joueur_FR.pdf` & `KotOR2_D20_Overhaul_Player_Guide_EN.pdf` (Guides complets),
     - `KotOR2_D20_Overhaul_Memento_Builds_FR.pdf` & `KotOR2_D20_Overhaul_Build_Cheatsheet_EN.pdf` (Mémento Builds 6 pages A4).
3. **Installateur TSLPatcher & archive de release (`tools/build_installer.py`)** :
   - Commande : `.\.venv\Scripts\python.exe tools\build_installer.py -z` *(ne pas passer `-f` : la reconstruction de `mods/overhaul/` relève de `Mod-Moteur`)*.
   - Nettoie et régénère `installer/tslpatchdata/` :
     - `namespaces.ini` (EN par défaut + FR), `changes_en.ini`, `changes_fr.ini`,
     - `append_en.tlk` & `append_fr.tlk` (**402 chaînes, 0 fallback FR** : CSV EN + 95 fiches individuelles par rang `Force Powers.csv` splittées sur `\n---\n` + 90 blocs `textes_refonte_droides_en.md` + 27 écrans composites `TLK_DROID_CONF_*` + `EN_TLK_FALLBACK_MAP` sans balise `[Mod D20-Overhaul]`),
     - **16 tables `.2da` TSLRCM** (`feat`, `featgain`, `classpowergain`, `baseitems`, `spells`, `itemcreate`, `itemcreatemira`, `forceshields`, `iprp_resistcost`, `autobalance`, `upgrade` [append-only avec `ExclusiveColumn=template`], `classes`, `skills`, `effecticon`, `placeables`, `chemicalcreate`),
     - dialogues localisés (`kreia.dlg`, `ov_gam_conv.dlg` en `*_fr.dlg` / `*_en.dlg` + `!SaveAs`) et dialogues 100 % TLK (`ov_drd_conv.dlg`, `ov_drd_lvl.dlg` patchés dynamiquement dans `[GFFList]` via `EntryList\*\Text(strref)` / `ReplyList\*\Text(strref)`),
     - patchs `[GFFList]` dynamiques (146 patchs) : `2DAMEMORY` sur `baseitems.2da`, `MOD_GAMORREAN_2`, `spells.2da` et `placeables.2da`, ainsi que `LocalizedName(strref)` / `DescIdentified(strref)` / `LocName(strref)` sur les `.uti` et `.utp` à StrRef custom,
     - `.uti` bilingues EN+FR (378 `.uti`), 6 boutiques `.utm`, icônes `.tga` + logo menu principal **`kotor2logo.tga`**, `[CompileList]` `ov_scan_msg.nss` (`#StrRefN#` résolu depuis `mods/overhaul/spell_ids.json` + `nwnnsscomp.exe` + `nwscript.nss`), validations structurelles automatiques.
   - Copie `INSTALL.exe` et `HOW_TO_TRANSLATE.md`, génère `Readme.rtf` et l'archive `dist/KotOR2_D20_Overhaul_v1.3.zip` (**1 240 entrées sous `KotOR2_D20_Overhaul/`, 52,33 Mo** ; politique : ne conserver que la dernière archive dans `dist/`).
   - **Utilitaire compagnon (`Utilitaire` v1.0.1)** : `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe` (47,00 Mo) embarqué à la racine de l'archive (`ZIP_STORED`), documenté dans `README.txt` (EN/FR + recommandation Respec + LGPLv3).
   - `ov_scan_msg.ncs` statique est exclu de `[install_folder0]` pour laisser `[CompileList]` compiler le bon `#StrRef...#` dynamique sur tout `dialog.tlk` FR/EN/moddé.
   - `build_release_zip()` exclut volontairement les artefacts locaux de test présents dans `installer/` (`backup/`, `installlog.txt`).
   - Textes générés à l'assemblage dans `tools/build_installer.py` (jamais éditer `installer/` à la main) : `generate_info_rtf()`, `generate_usage_readme_txt()`, `EN_TLK_FALLBACK_MAP` et `EN_DLG_MAP`.
   - **Garde CP1252** : les chaînes anglaises de `append_en.tlk` passent par `sanitize_tlk` (importé de `build_overhaul.py`) afin qu'aucun caractère hors Windows-1252 (`≤`, `≥`, `→`) n'apparaisse en `?` en jeu.
   - Miniature de présentation : `docs/assets/D20 Overhaul Thumbnail.jpg`.
4. **Double contrôle final obligatoire avant publication** :
   - Exécuter `.\.venv\Scripts\python.exe tools\verify_overhaul.py` (`VERIFICATION SUMMARY: ... 0 FAILED`, code de sortie `0` ; état actuel : **`281 PASSED, 0 FAILED`**).
   - Exécuter `.\.venv\Scripts\python.exe tools\verify_coherence.py` (porte de sortie transverse détenue par `Distribution`, code de sortie `1` en cas d'échec ; état actuel : **`54 PASSED, 0 FAILED`**) : vérifie la parité des 12 paires CSV FR/EN, l'encodage CP1252 des descriptions `.uti` EN, la présence des noms de Spé Carac dans les guides, la fraîcheur des **4 PDF** et de l'archive `dist/` (y compris les icônes `.tga` et `kotor2logo.tga`), et l'intégrité des liens Markdown relatifs.

## Dépendances de packaging

- **Rendu PDF** : Google Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe`, présent) ou fallback Microsoft Edge (`msedge.exe`, présent) ; aucune dépendance Python externe.
- **`TSLPatcher.exe`** : source prioritaire `C:\Users\emman\Desktop\kotor 2 updates\K2CP_v1.6.3\INSTALL.exe` (présente), repli dans `_reference/autres_mods/Content Pack-57-1-67-1616632489/TSLPatcher.exe` (présent).
- **Compilateur TSLPatcher `[CompileList]`** : `nwnnsscomp.exe` (tk102/stoffe v0.03b) et `nwscript.nss` sourcés depuis `_reference/autres_mods/Content Pack-57-1-67-1616632489/tslpatchdata/`.
- **Environnement `.venv` partagé** : utilisé par `build_installer.py` (`pykotor`) et `verify_overhaul.py` (attention : contient 5 patchs locaux sur `pykotor`, gérés par `Mod-Moteur` — ne jamais réinstaller `pykotor` ni recréer `.venv`).
