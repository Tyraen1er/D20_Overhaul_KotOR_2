# Documentation — Tests en jeu (Basalt + Mistral 5 Nano Vision)

## 1. Infrastructure locale (`D:\Basalt`)

- **Dossier** : `D:\Basalt`
- **Moteur** : `Basalt-Ampere v0.10.0-ampere.2-windows-x64` (`D:\Basalt\basalt-v0.10.0-ampere.2-windows-x64\bin\basalt.exe`)
- **Configuration** : `D:\Basalt\basalt_config.json`
  - Modèle chargé : `models/Mistral-5-Nano-Preview-MXFP4.basalt` (ID API : `Mistral-5-Nano-Preview MXFP4`)
  - Contexte : `32768` tokens, cache KV `int8`, `vision: "dynamic"`, `spec: 4`, GPU `0`
  - Serveur HTTP : `http://127.0.0.1:8080` (aucune clé API requise)
- **Lancement manuel** : `D:\Basalt\start_mistral5_nano.bat`
- **Endpoints utiles** :
  - `GET http://127.0.0.1:8080/health` → vérifie `"loaded": true` et `"images": true`
  - `GET http://127.0.0.1:8080/v1/models` → retourne l'ID exact du modèle et ses capacités (`reasoning.supported_efforts`: `["max", "high", "low"]`)
  - `POST http://127.0.0.1:8080/v1/chat/completions` → API compatible OpenAI acceptant aussi bien des requêtes texte-seul rapides (~3–6 s) que des images encodées en `data:image/png;base64,...` (`type: "image_url"`)

## 2. Environnement jeu, sauvegardes, télémétrie & Python

- **Installation KotOR 2** : `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (FR, `TSLRCM 1.8.6` + `K2CP` + `D20 Overhaul` installés).
- **Fichiers de télémétrie moteur (dans le dossier de `swkotor2.exe`)** :
  - `combat_log.txt` : journal de combat enrichi (`AddCombatMessage`, `PT_COM_MSG_LIST`), vidé au lancement de l'EXE et filtrant la restauration au chargement.
  - `feedback_log.txt` *(module dev-only demandé à `Patch-Binaire` le 2026-12-24)* : journal continu de la file Feedback (`PT_FB_MSG_LIST` / `SendMessageToPC` action 374 — verdicts des critiques portables, Scanner tactique, gains XP/objets).
  - `game_state.txt` *(module dev-only demandé à `Patch-Binaire` le 2026-12-24)* : snapshot `key=value` réécrit en place ~4 fois/s (`tick`, `paused`, `combat`, `screen`, `solo`, position `(x, y, z)` et orientation `(ox, oy)` du leader contrôlé, PV/PF et cible active). Lu avec tolérance de format (`float` ou millièmes/millimètres entiers `_mm`/`_milli`) par `kotor2_driver.read_game_state()`.
- **Sauvegardes (Cloud Steam : `cloudsaves\50430446\`)** — *ne jamais les écraser, toujours les cloner vers le slot jetable `000099 - TEST_AUTO`* :

  | Dossier | Nom (`SAVEGAMENAME`) | Module | PJ | Dernière modif. |
  |---|---|---|---|---|
  | `000000 - QUICKSAVE` | `QUICKSAVE` | `005EBO` | Ilmiane | 2026-11-27 |
  | `000001 - AUTOSAVE` | *(auto, `LOAD_003EBO`)* | `003EBO` | Ilmiane | 2026-12-24 16:15 |
  | `000002 - Game1` | `Ilmiane` | `103per` | Ilmiane | 2026-11-27 |
  | `000003 - Game2` | `Ilmiane2` | `005EBO` | Ilmiane | 2026-11-27 |
  | `000004 - Game3` | `Ilmiane - Descriptions corrigées` | `005EBO` | Ilmiane | 2026-11-27 |
  | `000005 - Game4` | `tremor + ossus` | `202tel` | Tyraen | 2026-11-27 |
  | `000006 - Game5` | `test etabli` | `103per` | Tyraen | 2026-11-27 |
  | `000007 - Game6` | `avant-combat` | `005EBO` | Ilmiane | 2026-12-24 16:17 |
  | `000008 - Game7` | `etabli` | `103per` | Ilmiane | 2026-12-24 16:16 |

  - **Sauvegardes de référence** :
    - `000007 - Game6` (`avant-combat`, `005EBO` — Ebon Hawk) : juste avant l'assaut des Sith sur l'Ebon Hawk à la fin de Péragus ; aucun équipement équipé, 98 piles d'objets en inventaire (armes mêlée/blasters et grenades variées).
    - `000008 - Game7` (`etabli`, `103per` — Dépôt carburant de Péragus) : à 1,8 m face à un établi (`secteur J3`) ; aucun équipement équipé.
- **Python système** (`python`, Python 3.11) : pilote la fenêtre KotOR 2, la vision Basalt et la navigation temps réel (`PIL`, `mss`, `win32gui`, `pyautogui`, `requests`).
- **`.venv` du projet** : utilisé uniquement par `prepare_save.py` et `sector_map.py extract` pour lire/cloner les GFF/ERF (`pykotor` + `replace_resources` de `tools/utilitaire/kotor2_utilitaire/editor/archive.py`).

## 3. Harnais local v2 (`content/`), Carte Sectorisée & Manuel LLM

- **[`content/sector_map.py`](content/sector_map.py)** : sectoriseur de carte et planificateur d'itinéraires Odyssey :
  - Extrait hors-jeu depuis une sauvegarde (`.are` + `.git` + `Module.ifo`) la bijection affine exacte `Monde (X, Y) <-> Carte 2D (U, V)` pour les 4 valeurs de `NorthAxis` (`0..3` : `0/1` axe standard, `2/3` carte pivotée de 90°), découpe la zone en secteurs nommés (`A1..X12`), recense tous les POI (salles `mn_*`, portes avec exclusion des portes verrouillées du transit, établis/terminaux, conteneurs, transitions, ennemis/PNJ, waypoints) dans `%TEMP%\kotor2_area_map.json`.
  - Calibre optionnellement une grille fine `96x48` des couloirs praticables depuis une capture `1024x768` de l'écran Carte (`M`) (`calibrate-image` / macro `calibrate_map`) pour un A\* centré dans les couloirs, avec repli natif sur le graphe Dijkstra des waypoints `.git`.
  - Produit pour Mistral un briefing tactique compact (secteur actuel du PJ, azimuts relatifs à son regard `DEVANT`/`GAUCHE`/`DROITE`/`DERRIÈRE` + distances en mètres, et mini-grille ASCII `11x7`).
- **[`content/prepare_save.py`](content/prepare_save.py)** *(exécuter avec `.venv\Scripts\python.exe`)* : clone `avant-combat` ou `etabli` vers `000099 - TEST_AUTO`, révèle par défaut 100 % du brouillard de guerre de la carte (`AreaMapData = 0xFF...` sauf `--keep-fog`), active à la demande le Mode Solo (`--solo` -> `PT_SOLOMODE=1`), permet la téléportation directe vers un secteur ou POI (`--teleport-to J4` / `--teleport-to workbench` avec `--standoff 2.0` et orientation automatique vers la cible), et exporte `%TEMP%\kotor2_area_map.json`.
- **[`content/kotor2_driver.py`](content/kotor2_driver.py)** *(exécuter avec `python`)* : pilote v2 (`1024x768`, `--backend scan` DirectInput) compatible à chaud avec une instance déjà active de `kotor2_driver_server.py` (`127.0.0.1:8081`) :
  - `state` & `log mark|diff|tail --source combat|feedback|both` : suit en parallèle `combat_log.txt`, `feedback_log.txt` et `game_state.txt`.
  - `step` (`smart_step`) : exploite `paused=0|1` de `game_state.txt` pour éliminer toute inversion accidentelle de la barre `Space` et détecter une auto-pause survenue avant la fin du délai.
  - `navigate <secteur|poi>` & `advance-scan` : pilotage continu à 10 Hz côté Python (0 appel LLM), avec auto-calibration du taux de virage, détection instantanée des murs (`Δ(x,y) < 0.14 m` ou `screen_diff < 1.25 %`), ouverture auto des portes (`e`+`r`) et rebond angulaire *whisker* sans danger (le walkmesh Odyssey interdit les chutes).
  - `combat-rounds` & `macro` (`equip_slot`, `toggle_solo`, `calibrate_map`, `load_first_save`, `quit_clean`) : remplacent 4 à 6 tours vision (~2–3 min) par une exécution déterministe de quelques secondes.
- **[`content/kotor2_driver_server.py`](content/kotor2_driver_server.py)** + **[`content/start_kotor2_driver.bat`](content/start_kotor2_driver.bat)** : serveur HTTP bureau interactif (`127.0.0.1:8081`).
- **[`content/local_player.py`](content/local_player.py)** : orchestrateur autonome v2 (`Mistral-5-Nano`, `--max-width 512`, `--max-tokens 420`) injectant le HUD textuel + la carte sectorisée + le garde-fou *Screen-Diff* (`< 0.9 %`), utilisant des tours rapides **texte-seul** (~3–6 s au lieu de ~30 s) pendant les rounds intermédiaires de combat lorsque la télémétrie est active, et réveillant le superviseur via `[WAKE_SUPERVISOR]`.
- **[`content/basalt_vision.py`](content/basalt_vision.py)** : client HTTP local Basalt Vision.
- **[`documentation/manuel_jeu_llm.md`](documentation/manuel_jeu_llm.md)** : manuel de référence **v1.3 générique (`1024x768`)** aligné sur `navigate`, `combat_rounds`, `macro` et les 3 fichiers de télémétrie.
- **Rapport Phase 0** : [`content/2026-12-24_phase0_mock_tests/rapport.md`](content/2026-12-24_phase0_mock_tests/rapport.md).

## 4. Protocole inter-nids

- Demandes reçues dans `nests/Test/inbox.md` (10 lignes max : émetteur, cible à vérifier, prérequis, critères de succès).
- Preuves et rapport enregistrés dans `nests/Test/content/<aaaa-mm-jj>_<sujet>/` (sans versionner les captures PNG lourdes dans Git), puis verdict concis (`PASS` / `FAIL` / `BLOQUÉ`) déposé dans l'`inbox.md` du nid demandeur.

## 5. Contraintes moteur Odyssey & pièges connus

- **Tick heartbeat de 6 secondes (`6,8 s` non-pausé)** obligatoire après chargement ou changement d'équipement (intégré d'office dans `macro equip_slot`).
- **Obstruction des portes par les compagnons** : activer systématiquement `--solo` dans `prepare_save.py` (ou `macro toggle_solo`) lors des déplacements hors test de groupe.
- **Walkmesh sans chute (`.wok`)** : impossible de tomber dans le vide en courant ; tout blocage `Δpos ≈ 0` est un contact mur/porte/mobilier traitable par rebond angulaire *whisker*.
- **`slots=1` sur Basalt** : ne jamais paralléliser deux requêtes LLM sur `127.0.0.1:8080` et garder le `SYSTEM_PROMPT` invariant pour préserver le prefix KV cache.
- **Fermeture propre obligatoire** : toujours fermer `swkotor2.exe` (`macro quit_clean`) à la fin des campagnes demandées.
