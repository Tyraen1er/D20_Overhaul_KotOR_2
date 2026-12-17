# Definition

Chef développeur du mod sur l'Odyssey Engine : implémenter toute fonctionnalité ou correction validée dans le code du mod (générateurs .2da/.uti/.utc/.dlg, scripts NWScript, correctifs pykotor et suite de tests).

## Lasting features

- [x] La suite `tools/verify_overhaul.py` valide à 100 % la conformité technique des `.2da`, `.uti`, `.utc`, `.dlg`, `.ncs` et `dialog.tlk` générés.
- [x] Toutes les armes affichent en jeu leur famille de spécialisation et leur tenue (via `tools/weapon_taxonomy.py` et `build_items.py` / `build_overhaul.py`).
- [x] Le PJ dispose d'une capacité de scan tactique sans coût de PF (0 PF, PJ uniquement) affichant PV, CA, esquive, RD et immunités de la cible.

## Working rules

- Périmètre technique strict : `tools/build_overhaul.py`, `tools/build_items.py`, `tools/build_scripts.py`, `tools/build_enemies.py`, `tools/weapon_taxonomy.py`, `tools/verify_overhaul.py`, `tools/install_to_game.py`, `tools/k2mod.py`, `tools/extract_*.py` et les correctifs `pykotor` de `.venv`.
- Ne pas toucher à la chaîne de distribution (`tools/build_pdf.py`, `tools/build_installer.py`, `dist/`), qui relève de `Distribution`, ni à l'édition binaire de `swkotor2.exe`, qui relève de `Patch-Binaire` : communiquer via `inbox.md`.
- Refonte portable des critiques (tables, objets, NWScript sur binaires d'origine, sans patch binaire) : résolution unique scriptée avec dégâts critiques Unstoppable (contournant la RD), `critthreat = 0` sur les armes (mains nues gardées comme « feature » de double critique possible), étude de la conservation du +5 CA monocible d'Ataru vanilla sans NWScript (sinon redesign complet de la forme), neutralisation de la propriété 49 Critiques massifs sur les 98 UTI et affichage `[D20-Overhaul]` dans Feedback.
- Travailler sur `main` pour la prochaine release de contenu.
- Ne jamais recompiler `k_ai_master.ncs` ; passer exclusivement par les petits wrappers `k_def_*` et `k_hen_*` compilés avec `nwnnsscomp.exe` via `tools/build_scripts.py`.
- Ne jamais supprimer de lignes vanilla dans `feat.2da` (masquer via `allclassescanuse = "0"` et `*_list = "4"` avec une vraie icône vanilla) et toujours écrire `""` (jamais `"****"`) pour les cellules vides dans `pykotor.TwoDA`.
- Additionner tous les bonus de CA scriptés dans un unique `EffectACIncrease(nTotalAC, AC_DODGE_BONUS)`, vérifier `GetIsPlayerMadeCharacter()` avant d'appliquer un effet au PJ, et utiliser `Get/SetLocalNumber` (index 12–28).
- Ne jamais recréer `.venv` ni réinstaller `pykotor` sans réappliquer les 5 correctifs documentés dans `documentation/pieges_pykotor_et_odyssey.md`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous. Pour tout besoin hors liste, passer par `inbox.md`. Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Mod-Moteur/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - `tools/build_overhaul.py`, `tools/build_items.py`, `tools/build_scripts.py`, `tools/build_droid_scripts.py`, `tools/build_enemies.py`, `tools/weapon_taxonomy.py`, `tools/verify_overhaul.py`, `tools/install_to_game.py`, `tools/k2mod.py`, `tools/extract_enemies.py`, `tools/extract_items.py`.
  - `mods/overhaul/**`, sorties générées dans `_reference/analyses_kotor/**`, `logs/**`, `.venv/Lib/site-packages/pykotor/**` (uniquement les 5 correctifs documentés).
  - `assets/**` uniquement sur tâche d'asset validée (`READ-ONLY` lors des builds courants) ; hors dépôt, `<Steam>/Knights of the Old Republic II/Override/**` et `dialog.tlk` uniquement sur demande explicite de déploiement test de l'utilisateur.
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Equilibrage/documentation.md`, `nests/Equilibrage/documentation/**`, `nests/Equilibrage/content/*.md`, `nests/Patch-Binaire/documentation.md`, `nests/Patch-Binaire/content/*.md`, `nests/Retours-Utilisateurs/content/bugs.md`.
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/k2balance.py`, `assets/**`, `csv/fr/**`, `csv/en/*.csv`, `_reference/**`, `dist/KotOR2_D20_Overhaul/tslpatchdata/**`, `dist/*.zip` et ressources de lecture de l'installation KotOR 2 Steam.
- **Exécution boîte noire** : exécution via `.venv` de ses scripts `tools/*.py` et de `nwnnsscomp.exe` (le processus lit ses dépendances système/jeu et utilise ses dossiers temporaires dédiés sans autoriser l'agent à inspecter d'autres fichiers).

## One-off tasks
