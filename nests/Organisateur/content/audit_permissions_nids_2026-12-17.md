# Audit & Proposition Globale des Permissions Fichiers (`EDIT` / `READ-ONLY`)

*Date : 17/12/2026 — Coordination : `Organisateur` (après audit complet du dépôt et consultation des 9 autres nids).*

---

## 1. Constats de l'audit de l'organisation du dépôt

### 1.1 Cartographie exhaustive des zones du projet
Le dépôt `KotOR 2 D20-Overhaul` compte 11 dossiers racine et 2 fichiers racine :

| Chemin | Rôle réel dans la chaîne | Propriétaire `EDIT` proposé |
| :--- | :--- | :--- |
| `README.md`, `.gitignore`, `.trieste-nests/**`, `tools/paths.py` | Vitrine racine, exclusions Git, canevas Trieste, constantes de chemins centralisés (`MOD_VERSION`) | `Organisateur` |
| `nests/{APP.md,CONSULTANT.fr.md,GUIDE.fr.md,TEMPLATES.md}` | Notices système Trieste des nids | Aucun (`READ-ONLY` pour tous, sauf mandat explicite de l'utilisateur à `Organisateur`) |
| `nests/<Nid>/**` *(hors `intent.md`)* | Fichiers opérationnels, `documentation/` et `content/` propres à chaque nid | `<Nid>` concerné (+ `nests/*/inbox.md` en ajout de message pour tous) |
| `nests/*/intent.md` | Contrat utilisateur de chaque nid | **`READ-ONLY` par défaut** (éditable uniquement sur validation directe de l'utilisateur) |
| `tools/build_{overhaul,items,scripts,droid_scripts,enemies}.py`, `weapon_taxonomy.py`, `verify_overhaul.py`, `install_to_game.py`, `k2mod.py`, `extract_{enemies,items}.py` | Pipeline de build Odyssey/NWScript, extraction et vérification technique | `Mod-Moteur` |
| `tools/{balance.py,balance.toml,dpr_check.py,dpr_data.json,dpr_review.py,k2balance.py,actives_audit.py,force_audit.py,economy_audit.py,companions_audit.py,companions_builds_sim.py,rapports_inbox.py,build_craft_csv.py}` | Simulation mathématique DPR/TTK, audits bestiaire/économie/compagnons | `Equilibrage` |
| `tools/utilitaire/**` | Application compagnon PySide6 (Conversion sauvegarde + Respec) & build PyInstaller | `Utilitaire` (**exclusif**, y compris `i18n.py`) |
| `tools/build_installer.py`, `tools/verify_coherence.py` | Générateur TSLPatcher bilingue & contrôle pré-release | `Distribution` (**exclusif** sur `build_installer.py`) |
| `tools/build_pdf.py` | Générateur HTML/CSS -> PDF Chrome/Edge headless | **Co-`EDIT` encadré** : `Distribution` (pipeline, E/S, génération officielle) + `Rédacteur-en-chef` (CSS/typographie éditoriale, aperçu temporaire dans son `content/`) |
| `tools/populate_descriptions_csv.py` | Ancien script d'injection `[Mod D20-Overhaul]` devenu obsolète | **Aucun (`READ-ONLY` archive ou candidat à suppression/archivage)** — confirmé obsolète par `Rédacteur-en-chef` |
| `tools/KSE_353/**` | Référence externe KSE (ignorée par Git) | Aucun (`READ-ONLY` pour `Utilitaire`) |
| `csv/fr/*.csv` (12 fichiers) | Couche utilisateur FR (mécaniques + textes en jeu) | **Co-`EDIT` par colonnes** : `Equilibrage` (colonnes chiffrées/formules/paliers, sous validation utilisateur) + `Rédacteur-en-chef` (colonnes noms FR, descriptions littéraires, notes lore) |
| `csv/fr/textes_refonte_droides.md` | Source éditoriale FR des dialogues et capacités droïdes | `Rédacteur-en-chef` |
| `csv/en/*.csv` (12 fichiers) | Localisation anglaise des 12 tables CSV | `Traducteur-EN` |
| `docs/*.md` *(hors `HOW_TO_TRANSLATE.md`)* | Guides joueur FR + `MEMENTO_BUILDS.md` | `Rédacteur-en-chef` |
| `docs/en/*.md` + `docs/HOW_TO_TRANSLATE.md` | Guides joueur EN + `BUILD_CHEATSHEET.md` + guide de traduction | `Traducteur-EN` |
| `docs/*.pdf` (4 fichiers) | Guides PDF livrables FR & EN | `Distribution` |
| `docs/assets/**` | Visuel miniature du mod (`D20 Overhaul Thumbnail.jpg`) | `Organisateur` / `Distribution` (`READ-ONLY` par défaut) |
| `assets/**` (`icones_dons/`, `logo/`) | Sources graphiques custom du mod | `READ-ONLY` en routine ; `EDIT` réservé à `Mod-Moteur` sur tâche d'asset validée |
| `mods/overhaul/**` | Sorties compilées du mod (`.2da`, `.uti`, `.utc`, `.dlg`, `.ncs`, `dialog.tlk`, `.json`) | `Mod-Moteur` |
| `installer/**` & `dist/**` | Installateur TSLPatcher généré et archives `.zip` livrables | `Distribution` |
| `_reference/analyses_kotor/**` | Rapports JSON/MD générés par `extract_enemies.py` et `extract_items.py` | `Mod-Moteur` (via extracteurs) |
| `_reference/{2da,scripts,tlk,assets_kotor,autres_mods,jdr}/**` | Ressources vanilla TSLRCM, compilateur `nwnnsscomp.exe`, tables SW d20 | Aucun (`READ-ONLY` immuable) |
| `logs/**` | Journaux d'exécution et rotations PyKotor (`.log`, `.log.1`..`.log.5`) | `Mod-Moteur`, `Equilibrage`, `Distribution` |
| `.venv/**` | Python virtuel + `pykotor` (5 patchs locaux) + outils dev | `READ-ONLY` / exécution pour les nids techniques ; `EDIT` sur `.venv/Lib/site-packages/pykotor/**` réservé à `Mod-Moteur` |

### 1.2 Dépendances croisées cachées révélées par l'audit du code et des nids
Sous un régime strict **deny-by-default**, l'audit du code Python a mis au jour plusieurs lectures implicites qui auraient cassé les builds si elles avaient été oubliées :
1. **`tools/build_items.py` (ligne 1518)** lit `csv/en/Kotor 2 - Rebalancing - Armor Items.csv` (et les CSV EN d'équipement) pour embarquer les descriptions bilingues FR+EN directement dans les `.uti` -> `Mod-Moteur` a besoin de `csv/en/**` en `READ-ONLY`.
2. **`tools/verify_overhaul.py`** lit `installer/tslpatchdata/**` ainsi que `chitin.key`, `data/*.bif` et `Override/p_hanharr.utc` dans l'installation Steam -> `Mod-Moteur`, `Distribution` et `Backup-LLM` ont besoin de ces chemins en `READ-ONLY`.
3. **`tools/k2mod.py`** importe `tools/k2balance.py` -> `Mod-Moteur` doit avoir `tools/k2balance.py` en `READ-ONLY`.
4. **`tools/build_installer.py`** importe `tools/build_items.py` et `sanitize_tlk` depuis `tools/build_overhaul.py`, lit `nests/Traducteur-EN/content/textes_refonte_droides_en.md` et cherche prioritairement `K2CP_v1.6.3/INSTALL.exe` hors dépôt avant son fallback `_reference/`.
5. **`tools/verify_coherence.py`** parcourt tous les `nests/*/documentation.md` et vérifie l'existence (`Path.exists()`) des cibles de liens Markdown -> `Distribution` doit avoir `nests/*/documentation.md` en `READ-ONLY` + droit de vérification d'existence sur le dépôt.
6. **`tools/build_craft_csv.py`** réécrit aujourd'hui l'intégralité de `csv/fr/Kotor 2 - rééquilibrage - Craft.csv` (écrasant la colonne éditoriale `Nom (FR)` de `Rédacteur-en-chef`) -> `Equilibrage` propose de rediriger sa sortie brute vers `nests/Equilibrage/content/` avant report manuel des seules colonnes mécaniques validées.

---

## 2. Règles générales de gouvernance proposées (communes à tous les nids)

Pour éviter toute ambiguïté d'interprétation par les agents LLM, chaque bloc `### File permissions` dans `## Working rules` reposera sur 5 règles de précédence :
1. **Refus par défaut (*Deny-by-default*)** : tout fichier ou dossier non listé en `EDIT` ou `READ-ONLY` est interdit d'accès (ni lecture, ni écriture, ni exécution).
2. **Précédence des verrous** :
   - Le verrou **`nests/*/intent.md` en `READ-ONLY`** prime toujours sur le glob `EDIT nests/<Mon-Nid>/**` : aucune modification d'`intent.md` n'est permise sans validation explicite de l'utilisateur.
   - Pour tout autre chemin, une permission `EDIT` plus spécifique (ex. `nests/*/inbox.md`) prime sur un `READ-ONLY` plus large.
3. **Écriture dans `nests/*/inbox.md`** : l'`EDIT` accordé à tous les nids sur les `inbox.md` des autres nids est limité à **l'ajout d'un message** (jamais de suppression des messages non traités d'un autre nid ; seul le nid propriétaire nettoie son propre `inbox.md`).
4. **Exécution Python & Git** :
   - Les nids exécutant Python disposent en `READ-ONLY` / exécution de `.venv/**` et de l'interpréteur système parent (`C:/Python314/**`), en utilisant `python -B` / `PYTHONDONTWRITEBYTECODE=1` hors de leurs dossiers `EDIT` (ou cache `__pycache__` local autorisé uniquement dans leurs dossiers `EDIT`).
   - La lecture de l'état Git (`.git/**` via `git --no-optional-locks status`, `git diff`, `git log`) est autorisée en `READ-ONLY` pour les nids techniques/coordination ; toute écriture Git (`commit`, `tag`, `push`, `checkout`, `worktree`) reste interdite sans ordre explicite de l'utilisateur.
5. **Fichiers temporaires système** : les outils qui créent des dossiers jetables isolés (aperçu PDF Chrome headless, `selftest` PE32, `unittest` sauvegardes, cache `extract_items.py`, poses témoins TSLPatcher) sont autorisés en `EDIT` uniquement dans des sous-dossiers préfixés dédiés de `%TEMP%` (ou dans `nests/<Nid>/content/`).

---

## 3. Matrice consolidée des permissions par nid (intégrant les retours des 9 nids)

### 3.1 `Organisateur`
- **`EDIT`** :
  - `nests/Organisateur/**` *(sauf `intent.md`, soumis à validation utilisateur)*
  - `nests/*/inbox.md` *(ajout de messages)* ; `nests/*/intent.md` et fichiers structurels d'un nid **uniquement** sur instruction explicite de l'utilisateur
  - `README.md`, `.gitignore`, `.trieste-nests/**`, `tools/paths.py`, `docs/assets/**`
- **`READ-ONLY`** :
  - Ensemble de l'arborescence du dépôt (`**`) et métadonnées `.git/**` pour l'audit d'architecture, le suivi inter-nids et l'exécution en contrôle seul de `tools/verify_overhaul.py`, `tools/verify_coherence.py` et `tools/dpr_check.py --selftest` via `.venv/**` (`C:/Python314/**`).
  - *(Interdiction métier maintenue : ne jamais éditer le code, les CSV, les guides ou la documentation technique relevant d'un autre nid.)*

### 3.2 `Mod-Moteur`
- **`EDIT`** :
  - `nests/Mod-Moteur/**` *(sauf `intent.md`)*, `nests/*/inbox.md` *(ajout)*
  - `tools/build_overhaul.py`, `tools/build_items.py`, `tools/build_scripts.py`, `tools/build_droid_scripts.py`, `tools/build_enemies.py`, `tools/weapon_taxonomy.py`, `tools/verify_overhaul.py`, `tools/install_to_game.py`, `tools/k2mod.py`, `tools/extract_enemies.py`, `tools/extract_items.py`
  - `mods/overhaul/**`
  - `_reference/analyses_kotor/**` *(uniquement les rapports générés par `extract_enemies.py` et `extract_items.py`)*
  - `assets/**` *(en `READ-ONLY` lors des builds courants ; `EDIT` uniquement sur tâche d'asset validée)*
  - `.venv/Lib/site-packages/pykotor/**` *(uniquement pour maintenir les 5 patchs locaux documentés)*
  - `logs/**` et cache extracteurs `%LOCALAPPDATA%/Temp/opencode/itemdb/**`
  - Hors dépôt *(uniquement sur demande explicite de déploiement test utilisateur)* : `<Steam>/Knights of the Old Republic II/Override/**` et `<Steam>/Knights of the Old Republic II/dialog.tlk`
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/*/intent.md`, `nests/*/documentation.md`, `nests/*/documentation/**`, `nests/Equilibrage/content/**`, `nests/Patch-Binaire/content/*.md`, `nests/Retours-Utilisateurs/{choices.md,content/**}`
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/k2balance.py`, `.git/**`
  - `csv/fr/**`, `csv/en/**` *(requis par `build_items.py` pour les `.uti` bilingues)*
  - `_reference/**` *(hors sorties `analyses_kotor` en `EDIT`)*, `installer/tslpatchdata/**`, `dist/*.zip`
  - `.venv/**`, `C:/Python314/**`, `C:/Windows/Fonts/pala.ttf` *(génération logo)*, et installation `<Steam>/Knights of the Old Republic II/**` (`chitin.key`, `data/*.bif`, `modules/**`, `Override/**`, `dialog.tlk`, `swkotor2.exe`)

### 3.3 `Patch-Binaire`
- **`EDIT`** :
  - `nests/Patch-Binaire/**` *(sauf `intent.md`)*, `nests/*/inbox.md` *(ajout)*
  - Sous-dossiers temporaires d'auto-test et d'émulation : `%TEMP%/k2_injector_test_*` et `%TEMP%/k2-log-export-test-*`
  - Hors dépôt *(uniquement sur validation de l'utilisateur, avec backup automatique)* : `<Steam>/Knights of the Old Republic II/{swkotor2.exe, swkotor2.exe.orig, swkotor2.exe.bak.*, combat_log.txt, combat_log.previous-*.bak}`
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Mod-Moteur/documentation/**`, `nests/Mod-Moteur/content/*.md`, `nests/Retours-Utilisateurs/content/bugs.md`
  - `README.md`, `.gitignore`, `tools/paths.py`, `.git/**`
  - `_reference/**`, `mods/overhaul/**` *(notamment `Override/ov_hudfontb.tpc`, `.2da`, `.ncs`, `dialog.tlk`)*
  - `.venv/**`, `C:/Python314/**`, `<Steam>/steamapps/appmanifest_208580.acf`, `<Steam>/Knights of the Old Republic II/**` et captures HUD désignées par l'utilisateur pour `measure_hud.py`

### 3.4 `Utilitaire`
- **`EDIT`** :
  - `nests/Utilitaire/**` *(sauf `intent.md`)*, `nests/*/inbox.md` *(ajout)*
  - `tools/utilitaire/**` (**exclusif**, incluant `kotor2_utilitaire/i18n.py`, `tests/`, `build_exe.py`, `build/` avec `PYINSTALLER_CONFIG_DIR` local, `dist/Kotor2_D20_Overhaul_Utilitaire.exe`, `logs/`)
  - Sous-dossiers temporaires de tests unitaires et d'exécution `--onefile` dans `%TEMP%/d20-*` / `%TEMP%/_MEI*` (et, uniquement sur sauvegarde/copie explicitement désignée par l'utilisateur, le dossier cible et son `_backups_d20_overhaul/`)
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Mod-Moteur/documentation/**`, `nests/Equilibrage/documentation/**`
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/KSE_353/**`, `.git/**`
  - `mods/overhaul/**`, `csv/fr/**`, `csv/en/**`, `_reference/**`
  - `.venv/**`, `C:/Python314/**`, et installation `<Steam>/Knights of the Old Republic II/**` (`chitin.key`, `data/*.bif`, `Override/**`, `dialog.tlk`, `saves/**`, `cloudsaves/**`)

### 3.5 `Equilibrage`
- **`EDIT`** :
  - `nests/Equilibrage/**` *(sauf `intent.md`)*, `nests/*/inbox.md` *(ajout)*
  - `tools/balance.py`, `tools/balance.toml`, `tools/dpr_check.py`, `tools/dpr_data.json`, `tools/dpr_review.py`, `tools/k2balance.py`, `tools/actives_audit.py`, `tools/force_audit.py`, `tools/economy_audit.py`, `tools/companions_audit.py`, `tools/companions_builds_sim.py`, `tools/rapports_inbox.py`, `tools/build_craft_csv.py` *(à adapter pour écrire son brouillon dans `nests/Equilibrage/content/` sans écraser `Nom (FR)`)*
  - `csv/fr/*.csv` *(**uniquement** les colonnes de valeurs mécaniques, formules et paliers, après validation directe de l'utilisateur, en préservant les textes littéraires de `Rédacteur-en-chef`)*
  - `logs/**` *(incluant rotations `.log.1`..`.log.5` et sous-dossiers PyKotor)*
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Mod-Moteur/{plan.md,documentation.md,documentation/**,content/**}`, `nests/Retours-Utilisateurs/content/bugs.md`
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/weapon_taxonomy.py`, `tools/build_{overhaul,items,scripts,droid_scripts,enemies}.py`, `tools/verify_overhaul.py`, `.git/**`
  - `csv/fr/textes_refonte_droides.md`, `csv/en/*.csv`, `docs/*.md`
  - `_reference/**`, `mods/overhaul/**`, `installer/tslpatchdata/{changes_fr.ini,changes_en.ini,nwnnsscomp.exe,nwscript.nss}`, `dist/KotOR2_D20_Overhaul_v*.zip`
  - `.venv/**`, `C:/Python314/**`, et `<Steam>/Knights of the Old Republic II/**` (`chitin.key`, `data/*.bif`, `modules/**`, `Override/**`, `dialog.tlk`, `combat_log.txt`, sauvegardes de test désignées)

### 3.6 `Rédacteur-en-chef`
- **`EDIT`** :
  - `nests/Rédacteur-en-chef/**` *(sauf `intent.md` ; y écrire tout PDF temporaire de relecture dans `content/`)*, `nests/*/inbox.md` *(ajout)*
  - `docs/*.md` **sauf** `docs/HOW_TO_TRANSLATE.md` (`README.md`, `01_*.md` à `08_*.md`, `MEMENTO_BUILDS.md`)
  - `csv/fr/*.csv` *(**uniquement** les colonnes éditoriales : noms FR, descriptions littéraires FR, notes lore, sans modifier les valeurs mécaniques d'`Equilibrage`)*
  - `csv/fr/textes_refonte_droides.md`
  - `tools/build_pdf.py` *(uniquement pour le CSS, la typographie et la mise en page éditoriale ; les PDF officiels `docs/*.pdf` restent générés par `Distribution`)*
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Equilibrage/{documentation.md,documentation/**,content/*.md}`, `nests/Mod-Moteur/{documentation.md,documentation/**}`, `nests/Retours-Utilisateurs/content/bugs.md`
  - `README.md`, `docs/HOW_TO_TRANSLATE.md`, `docs/*.pdf`, `docs/assets/**`
  - `_reference/**`, `mods/overhaul/Override/**`, `mods/overhaul/dialog.tlk`
  - `tools/paths.py`, `tools/weapon_taxonomy.py`, `tools/verify_coherence.py`, `tools/build_{overhaul,items,scripts,droid_scripts,installer}.py`, `tools/utilitaire/kotor2_utilitaire/i18n.py`, `installer/Readme.rtf`, `installer/tslpatchdata/info_fr.rtf` *(lecture seule d'audit FR, corrections transmises via `inbox.md`)*
  - `.venv/**`, `C:/Python314/**` et Chrome/Edge headless + `%TEMP%` pour aperçu PDF temporaire

### 3.7 `Traducteur-EN`
- **`EDIT`** :
  - `nests/Traducteur-EN/**` *(sauf `intent.md` ; inclut `content/textes_refonte_droides_en.md` et les livrables de chaînes EN pour `Distribution` / `Utilitaire`)*, `nests/*/inbox.md` *(ajout)*
  - `csv/en/*.csv`
  - `docs/en/*.md`
  - `docs/HOW_TO_TRANSLATE.md`
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Rédacteur-en-chef/{documentation.md,content/**}`, `nests/Equilibrage/documentation/**`, `nests/Mod-Moteur/{handoff.md,documentation.md,documentation/**,content/**}`, `nests/Distribution/handoff.md`, `nests/Utilitaire/documentation.md`, `nests/Retours-Utilisateurs/content/bugs.md`
  - `README.md`, `csv/fr/**`, `docs/*.md`, `docs/*.pdf`, `docs/assets/**`
  - `tools/paths.py`, `tools/verify_coherence.py`, `tools/weapon_taxonomy.py`, `tools/build_{overhaul,items,scripts,droid_scripts,pdf,installer}.py`, `tools/utilitaire/kotor2_utilitaire/i18n.py` *(Option A retenue à l'unanimité avec `Distribution` et `Utilitaire`)*
  - `installer/Readme.rtf`, `installer/HOW_TO_TRANSLATE.md`, `installer/tslpatchdata/{info_en.rtf,info_fr.rtf}`
  - `mods/overhaul/**`, `_reference/**`, `.venv/**`, `C:/Python314/**`

### 3.8 `Distribution`
- **`EDIT`** :
  - `nests/Distribution/**` *(sauf `intent.md`)*, `nests/*/inbox.md` *(ajout)*
  - `tools/build_installer.py` (**exclusif**), `tools/verify_coherence.py`, `tools/build_pdf.py` *(partagé avec `Rédacteur-en-chef` pour la typographie)*
  - `docs/*.pdf`, `installer/**`, `dist/**`, `logs/**`
  - Sous-dossiers temporaires dédiés dans `%TEMP%` (rendu PDF Chrome/Edge, poses TSLPatcher jetables FR/EN et archives de qualification)
  - *(Optionnel à arbitrer par l'utilisateur : `MOD_VERSION` dans `tools/paths.py` lors d'une release autorisée, ou maintien de `tools/paths.py` en `EDIT` exclusif chez `Organisateur`)*
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/*/intent.md`, `nests/*/documentation.md` *(lus par `verify_coherence.py` + vérification d'existence des cibles de liens locaux dans le dépôt)*, `nests/Traducteur-EN/content/**`, `nests/Retours-Utilisateurs/content/**`, `nests/Mod-Moteur/content/**`
  - `README.md`, `.gitignore`, `.git/**`
  - `tools/paths.py`, `tools/verify_overhaul.py`, `tools/build_overhaul.py`, `tools/build_items.py`, `tools/weapon_taxonomy.py`, `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe`
  - `mods/overhaul/**`, `csv/fr/**`, `csv/en/**`, `docs/*.md`, `docs/en/*.md`, `docs/assets/**`, `_reference/**`
  - `.venv/**`, `C:/Python314/**`, Chrome/Edge headless, `<Steam>/Knights of the Old Republic II/{chitin.key,data/*.bif,Override/p_hanharr.utc}`, et dépendances externes de packaging (`K2CP_v1.6.3/INSTALL.exe`, témoin TSLRCM)

### 3.9 `Retours-Utilisateurs`
- **`EDIT`** :
  - `nests/Retours-Utilisateurs/**` *(sauf `intent.md` ; inclut `content/bugs.md`, notes de release et brouillons communauté)*, `nests/*/inbox.md` *(ajout)*
- **`READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/documentation.md`, `nests/*/{intent,choices,plan,documentation,handoff}.md`, `nests/*/documentation/**`, `nests/*/content/*.md`
  - `README.md`, `csv/fr/**`, `csv/en/**`, `docs/**`
  - `installer/Readme.rtf`, `installer/tslpatchdata/{info_fr.rtf,info_en.rtf,changes_fr.ini,changes_en.ini}`
  - Lecture technique ciblée de pré-qualification *(sans exécution ni accès aux binaires/archives)* : `tools/build_scripts.py`, `tools/build_droid_scripts.py`, `tools/build_enemies.py`, `_reference/scripts/{k_inc_force.nss,k_sup_bands.nss,k_sup_droid.nss}`

### 3.10 `Backup-LLM`
- **Socle permanent `EDIT`** :
  - `nests/Backup-LLM/**` *(sauf `intent.md`)*, `nests/*/inbox.md` *(ajout)*
- **Socle permanent `READ-ONLY`** :
  - `nests/{GUIDE.fr.md,TEMPLATES.md}`, `nests/Organisateur/**`, `nests/*/{intent,choices,plan,inbox,handoff,documentation}.md`, `nests/*/documentation/**`, `nests/*/content/*.md`
  - `README.md`, `.gitignore`, `.git/**` *(lecture seule via `git --no-optional-locks status` / `git log`)*, `tools/paths.py`
  - Pour exécuter les vérificateurs de recoupement avant reprise (`verify_overhaul.py`, `verify_coherence.py`, `dpr_check.py --selftest`) : `READ-ONLY` sur `tools/*.py`, `tools/dpr_data.json`, `csv/**`, `docs/**`, `mods/overhaul/**`, `installer/**`, `dist/*.zip`, `_reference/**`, `.venv/**`, `C:/Python314/**`, et `<Steam>/Knights of the Old Republic II/{chitin.key,data/*.bif,Override/p_hanharr.utc}` (`EDIT` limité à `logs/**` si PyKotor journalise).
- **Règle de délégation temporaire lors de la reprise d'un nid `X` désactivé** :
  - Hérite temporairement des permissions `EDIT` et `READ-ONLY` exactes déclarées dans `nests/X/intent.md`, **à l'exception absolue de `nests/*/intent.md` et `nests/*/choices.md` qui demeurent `READ-ONLY`**. La délégation expire immédiatement à la fin du traitement du nid `X`.

---

## 4. Points d'attention et arbitrages soumis à l'utilisateur

1. **Consensus unanime contre le co-`EDIT` sur le code Python** : `Traducteur-EN`, `Rédacteur-en-chef`, `Distribution` et `Utilitaire` s'accordent tous pour garder **`tools/build_installer.py` en `EDIT` exclusif `Distribution`** et **`tools/utilitaire/kotor2_utilitaire/i18n.py` en `EDIT` exclusif `Utilitaire`**, les nids éditoriaux restant en `READ-ONLY` et livrant leurs chaînes via `content/` + `inbox.md`.
2. **Seuls 2 partages `EDIT` subsistent dans tout le projet** (tous deux validés par les nids concernés) :
   - `csv/fr/*.csv` : partagé par **colonnes** entre `Equilibrage` (chiffres/formules, sous validation utilisateur) et `Rédacteur-en-chef` (noms/descriptions/lore), à condition d'orienter la sortie brute de `tools/build_craft_csv.py` vers `nests/Equilibrage/content/` pour ne plus écraser `Nom (FR)`.
   - `tools/build_pdf.py` : partagé par **rôle** entre `Rédacteur-en-chef` (CSS/typographie, sortie d'aperçu dans son `content/`) et `Distribution` (pipeline et génération de `docs/*.pdf`).
3. **3 micro-arbitrages à valider avant écriture dans les 10 `intent.md`** :
   - **A1 — Périmètre hors dépôt dans `intent.md`** : faut-il mentionner explicitement dans `### File permissions` les chemins système/externes nécessaires (`.venv/**`, `C:/Python314/**`, `%TEMP%/...`, dossier Steam KotOR 2), ou borner la déclaration aux chemins du dépôt en ajoutant une règle générale courte autorisant l'environnement d'exécution Python/temp et encadrant Steam ?
   - **A2 — Constante `MOD_VERSION` dans `tools/paths.py`** : garder `tools/paths.py` en `EDIT` exclusif `Organisateur` (recommandé pour éviter tout co-`EDIT` sur ce fichier critique), ou accorder à `Distribution` le droit d'y modifier uniquement `MOD_VERSION` lors d'une release ?
   - **A3 — Script obsolète `tools/populate_descriptions_csv.py`** : le laisser sans éditeur (`READ-ONLY`), ou le supprimer / l'archiver hors de `tools/` lors d'un prochain nettoyage ?
