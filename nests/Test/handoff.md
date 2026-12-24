# Handoff — Test

## État de la session en cours (2026-12-24)

- **Pleins contrôles reçus de l'utilisateur** pour implémenter toutes nos recommandations (télémétrie binaire + carte sectorisée + navigation Python + accélération Mistral) et réveiller `Patch-Binaire`.
- **Demande transmise à `Patch-Binaire`** (réveil Trieste `tri-msg-e1b1ceeea5d60808` en cours + trace dans `nests/Patch-Binaire/inbox.md` et note de gouvernance dans `nests/Organisateur/inbox.md`) pour poser sur `swkotor2.exe` Steam local un module réversible *dev-only* produisant :
  1. `feedback_log.txt` (export continu de `PT_FB_MSG_LIST` / `SendMessageToPC` action 374, hors restauration de sauvegarde) ;
  2. `game_state.txt` (snapshot `key=value` toutes les ~250 ms : `tick`, `paused`, `combat`, `screen`, `solo`, position/orientation du leader, PV/PF, cible active).
- **Harnais v2 entièrement implémenté, vérifié hors-jeu et documenté dans `nests/Test/`** :
  - `content/sector_map.py` : bijection affine exacte `Monde (X, Y) <-> Carte 2D (U, V)` vérifiée sur les 4 `NorthAxis` (`0..3`), sectorisation `A1..X12`, extraction des POI (avec exclusion des portes verrouillées du transit), calibration A\* optionnelle depuis capture `1024x768` de la Carte (`M`) + graphe Dijkstra des waypoints `.git`, et briefing relatif au regard (`DEVANT`/`GAUCHE`/`DROITE`/`DERRIÈRE`) + mini-grille ASCII.
  - `content/prepare_save.py` : révélation par défaut du brouillard de carte (`AreaMapData`), option `--solo` (`PT_SOLOMODE=1`), téléportation `--teleport-to <secteur|poi>` via `replace_resources`, et export automatique de `%TEMP%\kotor2_area_map.json`.
  - `content/kotor2_driver.py` & `content/kotor2_driver_server.py` (compatibles à chaud avec `:8081` déjà actif) : lecteur tolérant `game_state.txt` + `feedback_log.txt`, `smart_step` anti-inversion `Space`, navigation 10 Hz (`navigate`, `advance-scan` à rebond *whisker*), `combat-rounds` et macros UI (`equip_slot`, `toggle_solo`, `calibrate_map`, `load_first_save`, `quit_clean`).
  - `content/local_player.py` v2 & `documentation/manuel_jeu_llm.md` v1.3 : HUD textuel + briefing carte sectorisée + garde-fou *Screen-Diff* + tours rapides texte-seul en combat + prefix KV cache préservé.
- **Prochaine étape immédiate dès réception de la notification de `Patch-Binaire`** : lire sa réponse (`read_response`), ajuster si besoin une clé dans `read_game_state()`, et valider de bout en bout en jeu la télémétrie + la navigation sectorisée avant de refermer proprement KotOR 2.
