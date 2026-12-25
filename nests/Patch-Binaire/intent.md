# Definition

Analyser et éditer le binaire swkotor2.exe (reverse engineering, patchs ciblés d'éléments hardcodés et documentation des offsets) afin de lever les limitations moteur au service du mod D20-Overhaul.

## Lasting features

- [x] Les patchs binaires sur `swkotor2.exe` sont reproductibles par script, réversibles (backup automatique avant écriture) et protégés par vérification de hash SHA-256 ou de signature d'octets exacte (`content/k2_injector.py`, vérifié par `selftest`).
- [x] Les offsets, structures et fonctions identifiés dans `swkotor2.exe` sont documentés de façon claire et vérifiable dans le nid.
- [x] Les 5 modules du journal de combat sont installés et validés en jeu (FR) : historique 512 entrées, export `combat_log.txt`, couleurs par type d'événement, préfixes FR, mini-journal HUD sous la minimap (alternance cyan KotOR / blanc assombli par événement, cadre épousant le texte, fondu 8 s). Toute modification de `content/combat_log_patches.py` passe par `content/emu_hud_test.py` puis `selftest` avant installation.

- [x] `combat_log.txt` repart vide une fois au démarrage de `swkotor2.exe`, après copie de secours du journal existant. L’export exclut les lignes restaurées lors d’un chargement. L’historique reste disponible en jeu et toutes les nouvelles entrées sont exportées. Installé sur Steam local et vérifié en émulation.

## Working rules

- Ne jamais committer `swkotor2.exe` (ni aucun binaire protégé par droit d'auteur du jeu) dans le dépôt Git : ne versionner que des scripts de patch, tables d'offsets et notes d'analyse.
- Toujours vérifier la version exacte de l'exécutable cible (Steam Aspyr Remaster vs Steam Legacy vs GOG, hash SHA-256 et séquence d'octets avant patch) et créer un backup horodaté avant toute écriture sur `swkotor2.exe`.
- Frontière avec `Mod-Moteur` : `Patch-Binaire` intervient exclusivement sur le binaire `swkotor2.exe` et ses outils de patch ; `Mod-Moteur` reste seul responsable des `.2da`, `.uti`, `.utc`, `.dlg`, scripts `.nss`/`.ncs` et `verify_overhaul.py`. Notifier `Mod-Moteur` via `inbox.md` dès qu'un patch lève une limitation afin qu'il puisse simplifier ses contournements.
- Frontière avec `Distribution` : si un outil/script de patch binaire doit être inclus dans la distribution publique, le livrer à `Distribution` via `inbox.md` sans toucher directement à `dist/`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).
- La refonte des critiques est menée en version 100 % portable côté `Mod-Moteur` (aucun patch binaire pour les critiques). Le patch du journal de combat reste indépendant.

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous. Pour tout besoin hors liste, passer par `inbox.md`. Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Patch-Binaire/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - Hors dépôt, uniquement sur validation de l'utilisateur avec backup préalable : `<Steam>/Knights of the Old Republic II/{swkotor2.exe, swkotor2.exe.orig, swkotor2.exe.bak.*, combat_log.txt, combat_log.previous-*.bak, feedback_log.txt, feedback_log.previous-*.bak, game_state.txt, Override/ov_hudfontb.tpc}` et sous-dossiers d'auto-test `%TEMP%/k2_injector_test_*` et `%TEMP%/k2-log-export-test-*`.
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Mod-Moteur/documentation.md`, `nests/Mod-Moteur/documentation/**`, `nests/Mod-Moteur/content/*.md`, `nests/Retours-Utilisateurs/content/bugs.md`.
  - `README.md`, `.gitignore`, `tools/paths.py`, `_reference/**`, `mods/overhaul/**`, `_binaries/**` (strictement ignoré par Git, aucun commit de binaire).
  - Hors dépôt : installation KotOR 2 Steam (`<Steam>/Knights of the Old Republic II/**`, `appmanifest_208580.acf`) et captures HUD désignées par l'utilisateur.
- **Exécution boîte noire** : exécution via `.venv` (`python -B`) des scripts de `nests/Patch-Binaire/content/*.py` (le processus lit ses librairies Python sans autoriser l'agent à inspecter d'autres fichiers).

## One-off tasks
