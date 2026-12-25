# Definition

Superviser les tests en jeu de KotOR 2 D20-Overhaul à la demande des autres nids, en pilotant le serveur local Basalt + Mistral 5 Nano avec vision (D:\Basalt) pour exécuter, observer et documenter les vérifications visuelles et fonctionnelles.

## Lasting features

- [x] Le serveur local Basalt (`D:\Basalt`, modèle `Mistral-5-Nano-Preview MXFP4` avec vision dynamique sur `http://127.0.0.1:8080`) est configuré, documenté et vérifié fonctionnel en vision.
- [x] Un harnais de test reproductible dans `nests/Test/content/` permet de cloner/préparer une sauvegarde jetable (`000099 - TEST_AUTO`), de piloter KotOR 2 en boucle pause-pas (`Space` + auto-pause + timer heartbeat 6 s + diff `combat_log.txt`) et de produire des rapports horodatés (captures + verdict).
- [x] Le LLM local dispose d'un manuel de référence vivant (`nests/Test/documentation/manuel_jeu_llm.md`) expliquant comment jouer à KotOR 2 (boutons, raccourcis, menu principal, inventaire, combat, grenades, établi) et mis à jour au fil des essais.
- [ ] Toute demande de test en jeu déposée par un autre nid (via `inbox.md` ou réveil Trieste autorisé) reçoit un protocole exécuté et un verdict clair (`PASS` / `FAIL` / `BLOQUÉ`) renvoyé dans son `inbox.md`.

## Working rules

- `Test` supervise le testeur local `Basalt + Mistral 5 Nano` (`D:\Basalt`, API OpenAI-compatible `http://127.0.0.1:8080`) : il conçoit les scénarios, pilote la boucle pause-pas vision-action, croise les captures avec `combat_log.txt` et rédige le verdict.
- **Autonomie maximale de Mistral (un test à la fois)** : pour chaque campagne, `Test` prépare la liste ordonnée des tests et les envoie **un par un** à `Mistral` (via `local_player.py` / Basalt), sans contrainte de temps. `Test` n'intervient directement dans l'exécution d'un test qu'en cas d'**échecs répétés de Mistral**. En revanche, `Test` conserve la responsabilité de l'**édition du clone de sauvegarde jetable (`000099 - TEST_AUTO`)** afin que les personnages disposent de l'équipement, des dons, formes Jedi ou autres prérequis nécessaires avant chaque test.
- Ne jamais modifier le code du mod (`tools/build_*.py`, `mods/overhaul/`), les CSV (`csv/`), les guides (`docs/`), le packaging (`dist/`), `Override/`, `dialog.tlk` ni l'exécutable du jeu (`swkotor2.exe`) : toute anomalie observée est transmise avec preuves dans l'`inbox.md` du nid responsable.
- **Protection des sauvegardes** : ne jamais modifier en place les sauvegardes personnelles ni les sauvegardes de référence (`000007 - Game6` `avant-combat`, `000008 - Game7` `etabli`). Toute préparation de personnage/équipement se fait exclusivement sur un clone dans le slot jetable dédié (`000099 - TEST_AUTO`).
- **Règles moteur Odyssey** : toujours respecter le tick heartbeat de 6 s non-pausé (`6,5–7 s`) après chargement ou changement d'équipement, et fonctionner en mode pause-pas (`Space` + auto-pause fin de manche) pendant les combats.
- Protocole inter-nids : les demandes de test arrivent dans `nests/Test/inbox.md` ; chaque campagne laisse un rapport dans `nests/Test/content/` et renvoie un verdict concis dans l'`inbox.md` du nid demandeur (dix lignes au plus).
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination relève d'`Organisateur`, sur demande explicite de l'utilisateur).

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous. Pour tout besoin hors liste, passer par `inbox.md`. Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Test/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - `logs/**` (journaux de sessions de test) et sous-dossiers temporaires dédiés dans `%TEMP%` (captures intermédiaires jetables).
  - Hors dépôt (validé par l'utilisateur le 24/12/2026) : uniquement le slot de sauvegarde jetable `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\cloudsaves\50430446\000099 - TEST_AUTO\**` et `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.ini` (avec conservation de `swkotor2.ini.bak`).
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/*/documentation.md`, `nests/Mod-Moteur/plan.md`, `nests/Mod-Moteur/documentation/**`, `nests/Mod-Moteur/content/**`, `nests/Equilibrage/documentation/**`, `nests/Equilibrage/content/*.md`, `nests/Patch-Binaire/content/*.md`, `nests/Distribution/content/*.md`, `nests/Utilitaire/content/*.md`, `nests/Retours-Utilisateurs/content/bugs.md`.
  - `README.md`, `tools/paths.py`, `tools/utilitaire/**`, `csv/fr/**`, `mods/overhaul/**`, `D:\Basalt\basalt_config.json`, `D:\Basalt\start_mistral5_nano.bat`.
  - Installation KotOR 2 (`D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\`) en lecture seule (`combat_log.txt`, `feedback_log.txt`, `feedback_log.previous-*.bak`, `game_state.txt`, `swkotor2.ini.bak`, sauvegardes de référence `000007 - Game6` et `000008 - Game7`, état d'`Override/` et `dialog.tlk`).
- **Exécution boîte noire** :
  - Requêtes HTTP locales vers `http://127.0.0.1:8080` (Basalt Vision) et `http://127.0.0.1:8081` (`kotor2_driver_server.py` bureau interactif), ainsi que démarrage des démons locaux si inactifs.
  - Exécution des scripts de `nests/Test/content/` via le Python système (`PIL`, `mss`, `win32gui`, `pyautogui`/`pydirectinput`, `requests`/`openai`) pour piloter la fenêtre KotOR 2 et interroger Basalt Vision, ainsi que `.venv` pour le clonage/édition de la sauvegarde jetable (`pykotor`).

## One-off tasks

- Exécuter de façon autonome la campagne Phase 1 de validation en jeu de la refonte portable des critiques sur `000099 - TEST_AUTO` et déposer le rapport complet + verdict dans `nests/Mod-Moteur/inbox.md`.
