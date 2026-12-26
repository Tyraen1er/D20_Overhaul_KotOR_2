# Documentation — Chaîne de Fabrication & Distribution

## Périmètre du nid

`Distribution` assemble les artefacts de `Mod-Moteur` (`mods/overhaul/`), les guides de `Rédacteur-en-chef` (`docs/*.md`) et de `Traducteur-EN` (`docs/en/*.md`), les textes EN et le binaire d’`Utilitaire` dans `dist/`.

## Livrables locaux

- `DIST_UNPACKED_DIR` et `INSTALLER_DIR` désignent `dist/KotOR2_D20_Overhaul/` dans `tools/paths.py`. Le dossier contient les quatre PDF, `INSTALL.exe`, `Readme.rtf`, `README.txt`, `HOW_TO_TRANSLATE.md`, l’exécutable de l’utilitaire si disponible et `tslpatchdata/`.
- `dist/KotOR2_D20_Overhaul_v<MOD_VERSION>.zip` reprend les fichiers de ce dossier sous `KotOR2_D20_Overhaul/`. Le zippage et le contrôle de synchronisation excluent les artefacts TSLPatcher à la racine du dossier décompressé (`backup/`, `uninstall/`, `installlog.txt`).
- Les livrables sont régénérables et `dist/` est ignoré par Git. `docs/` contient les sources des guides et les ressources éditoriales.
- `KotOR2_D20_Overhaul_v1.3.1.zip` est réservé au candidat BUG-007. Le générateur protège l’archive existante et le contrôle de cohérence sélectionne l’archive définie par `MOD_VERSION`.

## Chaîne de fabrication

1. **Montée de version (`MOD_VERSION` dans `tools/paths.py`)** :
   - Organisateur met à jour `MOD_VERSION` dans `tools/paths.py`. Mod-Moteur régénère le logo `mods/overhaul/Override/kotor2logo.tga` (`D20 OVERHAUL  V. {MOD_VERSION}`). Distribution relance ensuite `build_pdf.py` et `build_installer.py -z`. L’assembleur lit `MOD_VERSION` pour le nom du ZIP, `info_en/fr.rtf`, `Readme.rtf` et `README.txt`.
2. **Guides PDF FR & EN (`tools/build_pdf.py`)** :
   - Commande : `.\.venv\Scripts\python.exe tools\build_pdf.py`
   - Convertisseur Markdown → HTML autonome (stdlib Python uniquement, HTML temporaire purgé après rendu) puis impression A4 via Chrome/Edge headless (`--headless=new --print-to-pdf`).
   - Crée `DIST_UNPACKED_DIR` au besoin et y écrit les deux guides complets (`KotOR2_D20_Overhaul_Guide_Joueur_FR.pdf`, `KotOR2_D20_Overhaul_Player_Guide_EN.pdf`) et les deux mémentos (`KotOR2_D20_Overhaul_Memento_Builds_FR.pdf`, `KotOR2_D20_Overhaul_Build_Cheatsheet_EN.pdf`).
3. **Installateur TSLPatcher & archive de release (`tools/build_installer.py`)** :
   - Commande : `.\.venv\Scripts\python.exe tools\build_installer.py -z` *(ne pas passer `-f` : la reconstruction de `mods/overhaul/` relève de `Mod-Moteur`)*.
   - Nettoie et régénère `INSTALLER_DIR/tslpatchdata/` :
     - `namespaces.ini` (EN par défaut + FR), `changes_en.ini`, `changes_fr.ini`,
     - `append_en.tlk` & `append_fr.tlk` (CSV, fiches individuelles par rang issues de `Force Powers.csv`, textes de la refonte des droïdes, écrans `TLK_DROID_CONF_*` et `EN_TLK_FALLBACK_MAP`),
     - **16 tables `.2da` TSLRCM** (`feat`, `featgain`, `classpowergain`, `baseitems`, `spells`, `itemcreate`, `itemcreatemira`, `forceshields`, `iprp_resistcost`, `autobalance`, `upgrade` [append-only avec `ExclusiveColumn=template`], `classes`, `skills`, `effecticon`, `placeables`, `chemicalcreate`),
     - `itempropdef.2da`, lorsqu’elle est fournie par le build, est livrée entière via `Replace` dans les deux langues. Les scripts et les UTI utilisent les mêmes numéros de propriétés, dont les marqueurs 355 et 356 des sous-couches D3.
     - dialogues localisés (`kreia.dlg`, `ov_gam_conv.dlg` en `*_fr.dlg` / `*_en.dlg` + `!SaveAs`) et dialogues 100 % TLK (`ov_drd_conv.dlg`, `ov_drd_lvl.dlg` patchés dynamiquement dans `[GFFList]` via `EntryList\*\Text(strref)` / `ReplyList\*\Text(strref)`),
     - résultat du Scanner tactique (`ov_scan_use_en.ncs` en EN avec `!SaveAs=ov_scan_use.ncs`, `ov_scan_use.ncs` directement en FR),
     - patchs `[GFFList]` dynamiques (`2DAMEMORY` sur `baseitems.2da`, `MOD_GAMORREAN_2`, `spells.2da` et `placeables.2da`, et `LocalizedName(strref)` / `DescIdentified(strref)` / `LocName(strref)` sur les `.uti` et `.utp` à StrRef custom),
     - `.uti` bilingues EN+FR (378 `.uti`), 6 boutiques `.utm`, icônes `.tga` + logo menu principal **`kotor2logo.tga`**, `[CompileList]` (`ov_scan_msg.nss`, `ov_scan_grant.nss`, `ov_crit_msg.nss`, `ov_crit_fail.nss` résolus depuis `mods/overhaul/spell_ids.json` / `spell_row_to_mem` + `nwnnsscomp.exe` + `nwscript.nss`), validations structurelles automatiques (y compris les 6 `.ncs` et `spells.2da` 261/300 d’Ataru C).
   - Copie TSLPatcher en `INSTALL.exe` et le tutoriel `HOW_TO_TRANSLATE.md`, puis génère `Readme.rtf` et `README.txt` dans `INSTALLER_DIR`. L’option `-z` archive les fichiers présents après vérification des livrables requis, dont les quatre PDF. Le ZIP final remplace l’ancien une fois l’écriture terminée.
   - Copie `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe` dans `INSTALLER_DIR` lorsque le binaire existe. Le ZIP le stocke sans recompression (`ZIP_STORED`). Son usage figure dans `README.txt` (EN/FR, Respec et LGPLv3).
   - `ov_scan_msg.ncs` statique est exclu de `[install_folder0]` pour laisser `[CompileList]` compiler le bon `#StrRef...#` dynamique sur tout `dialog.tlk` FR/EN/moddé.
   - Quand les sources mécaniques fournissent le lot des neuf compagnons, leurs UTC passent par `FileN` dans `[GFFList]`. TSLPatcher sauvegarde l’UTC présent dans `Override` et modifie seulement ses six caractéristiques. Si le fichier est absent, il utilise le modèle fourni. Ce lot reste hors du paquet BUG-007.
   - Pour un test hors publication, rediriger `build_installer.INSTALLER_DIR` et `build_installer.TSL_DATA_DIR` vers un dossier temporaire avant d’appeler `build_installer()`. Exécuter chaque langue sur sa propre copie de TSLRCM et lire les UTC, 2DA et UTI installés.
   - Les textes de distribution sont définis dans `tools/build_installer.py` (`generate_info_rtf()`, `generate_usage_readme_txt()`, `EN_TLK_FALLBACK_MAP` et `EN_DLG_MAP`).
   - **Garde CP1252** : les chaînes anglaises de `append_en.tlk` passent par `sanitize_tlk` (importé de `build_overhaul.py`) afin qu'aucun caractère hors Windows-1252 (`≤`, `≥`, `→`) n'apparaisse en `?` en jeu.
   - Miniature de présentation : `docs/assets/D20 Overhaul Thumbnail.jpg`.
4. **Double contrôle final obligatoire avant publication** :
   - Exécuter `.\.venv\Scripts\python.exe tools\verify_overhaul.py` et exiger zéro échec.
   - Exécuter `.\.venv\Scripts\python.exe tools\verify_coherence.py` et exiger un code de sortie `0`. Ce contrôle couvre la parité des CSV FR/EN, l’encodage CP1252 des descriptions `.uti` EN, les noms de Spé Carac, la fraîcheur des quatre PDF, le tutoriel de traduction, les icônes, le logo et les liens Markdown relatifs. Il compare l’inventaire et les octets de chaque fichier entre le dossier décompressé et le ZIP de la version courante.
   - Pour les liens Markdown, le vérificateur retire les chevrons éventuels et le fragment d’ancre avant de vérifier l’existence du fichier cible.

## Dépendances de packaging

- **Rendu PDF** : Google Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe`, présent) ou fallback Microsoft Edge (`msedge.exe`, présent) ; aucune dépendance Python externe.
- **`TSLPatcher.exe`** : source prioritaire `C:\Users\emman\Desktop\kotor 2 updates\K2CP_v1.6.3\INSTALL.exe` (présente), repli dans `_reference/autres_mods/Content Pack-57-1-67-1616632489/TSLPatcher.exe` (présent).
- **Compilateur TSLPatcher `[CompileList]`**. `nwnnsscomp.exe` (tk102/stoffe v0.03b) et `nwscript.nss` viennent de `_reference/autres_mods/Content Pack-57-1-67-1616632489/tslpatchdata/`.
- **Environnement `.venv` partagé** : utilisé par `build_installer.py` (`pykotor`) et `verify_overhaul.py` (attention : contient 5 patchs locaux sur `pykotor`, gérés par `Mod-Moteur` — ne jamais réinstaller `pykotor` ni recréer `.venv`).
