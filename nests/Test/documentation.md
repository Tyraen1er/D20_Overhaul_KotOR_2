# Documentation — Tests en jeu (Basalt + Mistral 5 Nano Vision)

## 1. Infrastructure locale (`D:\Basalt`)

- **Dossier** : `D:\Basalt`
- **Moteur** : `Basalt-Ampere v0.10.0-ampere.2-windows-x64` (`D:\Basalt\basalt-v0.10.0-ampere.2-windows-x64\bin\basalt.exe`)
- **Configuration** : `D:\Basalt\basalt_config.json` (`READ-ONLY` pour `Test`)
  - Modèle chargé : `models/Mistral-5-Nano-Preview-MXFP4.basalt` (ID API : `Mistral-5-Nano-Preview MXFP4`)
  - Contexte : `32768` tokens, cache KV `int8`, `vision: "dynamic"`, `spec: 4`, GPU `0`, `vram-reserve-mib: 768`
  - Serveur HTTP : `http://127.0.0.1:8080` (aucune clé API requise)
- **Piège RAM Basalt + KotOR 2 (`2048 MiB guard`)** : en mode `auto` sans plafond, Basalt alloue ~`39–40 Go` de RAM et ne laisse que `~3,6 Go` libres ; l'ouverture de `swkotor2.exe` (`~1,84 Go`) peut alors faire chuter la RAM libre sous le garde-fou `2048 MiB` (HTTP 500 au prefill). Solution validée : démarrer Basalt avec une config temporaire `%TEMP%\basalt_kotor2_config.json` ajoutant `"resident-budget-gib": 33` dans `"engine"` (chemin modèle absolu `D:/Basalt/models/...`, `16,1 Go` libres mesurés avec KotOR 2 ouvert), ou ajouter cette clé dans `D:\Basalt\basalt_config.json` si l'utilisateur le souhaite.
- **Lancement manuel** : `D:\Basalt\start_mistral5_nano.bat` (serveur LLM `:8080`) + `nests\Test\content\start_kotor2_driver.bat` (serveur pilote bureau `:8081`).
- **Endpoints utiles** :
  - `GET http://127.0.0.1:8080/health` → vérifie `"loaded": true` et `"images": true`
  - `GET http://127.0.0.1:8080/v1/models` → ID exact du modèle (`reasoning.supported_efforts`: `["max", "high", "low"]`)
  - `POST http://127.0.0.1:8080/v1/chat/completions` → API compatible OpenAI (latences réelles mesurées sur `slots=1` : ~`123 s` au prefill tour 1, ~`28 s` en mode rapide `TEXT`, ~`50 s` en mode `VISION` chaud).

## 2. Environnement jeu, sauvegardes, télémétrie & Python

- **Installation KotOR 2** : `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (FR, `TSLRCM 1.8.6` + `K2CP` + `D20 Overhaul`), patché `combat_log_all` + `telemetry_dev` v2 (**SHA-256 `23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E`**).
- **Fichiers de télémétrie moteur (dans le dossier de `swkotor2.exe`, CP1252, partage `READ|WRITE`)** :
  - `combat_log.txt` : journal de combat enrichi (`AddCombatMessage`, `PT_COM_MSG_LIST`), vidé au lancement de l'EXE et filtrant la restauration au chargement.
  - `feedback_log.txt` : export continu de la file Feedback (`PT_FB_MSG_LIST` / `SendMessageToPC` action 374 — critiques portables, Scanner tactique, pertes/gains d'objets et d'XP), vidé au lancement et filtrant la restauration.
  - `game_state.txt` : réécrit en place toutes les ~200 ms (**26 clés** en cas complet avec leader et cible : `tick`, `ingame`, `paused`, `pause_mask`, `solo`, `hud_visible`, `hud_bar_active`, `gui_panels`, `module`, `leader_valid`, `combat`, `leader_x_mm`, `leader_y_mm`, `leader_z_mm`, `leader_ox_milli`, `leader_oy_milli`, `leader_hp`, `leader_hp_max`, `leader_fp`, `leader_fp_max`, `target_valid`, `target_x_mm`, `target_y_mm`, `target_hp`, `target_hp_max`, `target_name`).
  - **Comportement réel observé sur `005EBO`** : `gui_panels=2` sur le HUD normal (ainsi que sous `U` et `M`, où `CGuiManager` remplace le panneau actif), `gui_panels=3` quand la bannière `PAUSE` est empilée, `hud_visible=1`, `hud_bar_active=0`. La fraîcheur est calculée depuis `tick` (GetTickCount 32 bits). [Détails `Patch-Binaire`](../Patch-Binaire/documentation.md#module-télémétrie-dev-only-contenttelemetry_dev_patchespy-patch-telemetry_dev).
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

  - `000007 - Game6` (`avant-combat`, `005EBO`) : assaut des Sith sur l'Ebon Hawk, aucun équipement équipé, 98 piles d'inventaire.
  - `000008 - Game7` (`etabli`, `103per`) : à 1,8 m face à un établi (`secteur J3`), aucun équipement équipé.
- **Python système** (`python`, Python 3.11) : pilote fenêtre, vision Basalt et navigation temps réel.
- **`.venv` du projet** : tests hors-jeu (`test_telemetry.py`) et GFF/ERF (`pykotor` + `replace_resources`). Après modification d'un enfant GFF, le réaffecter à la racine avant sérialisation.

## 3. Harnais local v2 (`content/`), Validation & Manuel LLM

- **[`content/sector_map.py`](content/sector_map.py)** : bijection affine exacte `Monde (X, Y) <-> Carte 2D (U, V)` (`NorthAxis 0..3`), sectorisation `A1..X12`, POI (exclusion des portes verrouillées), calibration A\* `96x48` depuis l'écran Carte `M` (`viewport_box_1024 = (136, 213, 888, 589)` mesurée sur les punaises `mn_*`, `walkable_ratio=0.263` sur `005EBO`), repli Dijkstra sur les waypoints `.git`, et briefing relatif au regard + mini-grille ASCII `11x7`.
- **[`content/prepare_save.py`](content/prepare_save.py)** *(exécuter avec `.venv\Scripts\python.exe`)* : clone vers `000099 - TEST_AUTO`, met à jour `TIMESTAMP` (FILETIME Windows 100 ns) et `SAVENUMBER=99` dans `savenfo.res` pour garantir la **ligne 1** du menu Charger, révèle le brouillard (`AreaMapData = 0xFF...` sauf `--keep-fog`), active `--solo`, supporte `--teleport-to <secteur|poi>` (`--standoff 2.0`), et exporte `%TEMP%\kotor2_area_map.json`.
- **[`content/kotor2_driver.py`](content/kotor2_driver.py)** *(exécuter avec `python`)* : pilote v2 (`1024x768`, `--backend scan` DirectInput) compatible `:8081` :
  - Lecteur strict `_snapshot_fields` (25 ou 26 clés), `is_main_menu_image()` (rejette noir, logos intro et écran `Charger`), `control_issue()`, confirmation par tick sur `step` et `heartbeat`.
  - `navigate <secteur|poi>` (couplage caméra `A`/`D` + impulsion `W`, seuil `22°`, `ignore_existing_combat` si aucune cible verrouillée au départ) et `advance-scan` (rebond *whisker* sans danger, repli visuel si pas de fichier).
  - `combat-rounds` & `macro` (`equip_slot`, `toggle_solo`, `calibrate_map`, `load_first_save`, `quit_clean` sécurisé hors-partie).
- **[`content/kotor2_driver_server.py`](content/kotor2_driver_server.py)** + **[`content/start_kotor2_driver.bat`](content/start_kotor2_driver.bat)** : serveur HTTP bureau (`127.0.0.1:8081`).
- **[`content/local_player.py`](content/local_player.py)** : orchestrateur autonome v2 (`Mistral-5-Nano`, `--max-width 512`, `--max-tokens 420`) avec HUD textuel, briefing carte sectorisée, *Screen-Diff* (`< 0.9 %`), bascule automatique `VISION` → `TEXT` en combat actif, et réveil `[WAKE_SUPERVISOR]`.
- **[`content/validate_phase05.py`](content/validate_phase05.py)** + **[`content/validate_phase05.bat`](content/validate_phase05.bat)** : contrôle de bout en bout (prérequis, SHA-256 `23494378...`, clone `TEST_AUTO`, menu principal, journaux vides, chargement, pause, navigation, fermeture propre).
- **[`content/test_telemetry.py`](content/test_telemetry.py)** : 20 tests hors-jeu (avec `--exe <jeu>\swkotor2.exe.orig`).
- **[`content/basalt_vision.py`](content/basalt_vision.py)** : client HTTP local Basalt Vision.
- **[`content/prepare_crit_scenario.py`](content/prepare_crit_scenario.py)** *(exécuter avec `.venv\Scripts\python.exe`)* : constructeur de scénarios déterministes (stats, dons, formes `CurrentForm` `UInt32`, objets `.uti` + modificateurs `+keen`/`+mc:prop:cost`, inventaire épuré, PNJ/CA/HP) strictement cantonné à `000099 - TEST_AUTO` via `_assert_safe_target`.
- **[`content/run_crit_matrix.py`](content/run_crit_matrix.py)** *(exécuter avec `python`)* : orchestrateur batch multi-lots pour campagnes critiques (`005ebo` / `103per`).
- **[`content/run_bug010_echani.py`](content/run_bug010_echani.py)** *(exécuter avec `python`)* : matrice déterministe CA/DEX pour Techniques Échanis II/III et Armure Tactique III (patch `SWVarTable.ByteArray[22] = 0`).
- **[`content/prepare_ataru_scenario.py`](content/prepare_ataru_scenario.py)** *(exécuter avec `.venv\Scripts\python.exe`)* + **[`content/run_ataru_c.py`](content/run_ataru_c.py)** *(exécuter avec `python`)* : scénarios déterministes Ataru C (`Sith A`/`Sith B`, solo/allié/2 porteurs, durée 60 s, retrait sabre).
- **[`content/run_bug011a_ambi.py`](content/run_bug011a_ambi.py)** *(exécuter avec `python`)* : matrice 6 variantes `BUG-011a` (*Ambidextrie I–III*, *Échani II/III*, `FOR -1`).
- **[`documentation/manuel_jeu_llm.md`](documentation/manuel_jeu_llm.md)** : manuel **v1.6 (`1024x768`)** incluant les coordonnées calibrées de l'écran d'amélioration établi (`upgrade_p`) et des sous-onglets `MESSAGES` (`FEEDBACK`, `COMBAT`).
- **Rapports** : [Phase 0 (6/6)](content/2026-12-24_phase0_mock_tests/rapport.md) · [Phase 0.5 (20/20 hors-jeu + PASS complet en jeu)](content/2026-12-24_phase05/rapport.md) · [Refonte portable des critiques (64 critiques confirmés, re-validation `PASS`)](content/2026-12-25_critiques_portables/rapport.md) · [BUG-010 Techniques Échanis III (8/8 variantes, écrêtage `+10` prouvé)](content/2026-12-25_bug010_echani3/rapport.md) · [Ataru C (`PASS` partiel : axes 1, 2, sabre & durée 60 s)](content/2026-12-25_ataru_c/rapport.md) · [Lot 2 (`BUG-011a`, `BUG-007`, reset `combat_log.txt`)](content/2026-12-25_campagnes_lot2/rapport.md).

## 4. Protocole inter-nids

- Demandes reçues dans `nests/Test/inbox.md` (10 lignes max : émetteur, cible, prérequis, critères de succès).
- Rapport dans `nests/Test/content/<aaaa-mm-jj>_<sujet>/` (sans versionner les PNG lourds), puis verdict concis (`PASS` / `FAIL` / `BLOQUÉ`) dans l'`inbox.md` du nid demandeur.

## 5. Contraintes moteur Odyssey & pièges connus

- **Tick heartbeat (`6,8 s` non-pausé)** obligatoire après chargement ou changement d'équipement (intégré à `load_first_save` et `equip_slot`).
- **Caméra `A`/`D`** : pivote la caméra sans mettre à jour `leader_ox/oy` tant que `W` n'est pas pressé ; `navigate_to` couple donc chaque virage à une brève impulsion `W`.
- **Vidéos d'intro Aspyr** : `Disable Intro Movies=1` est ignoré ; toujours attendre `is_main_menu_image()` avec `enter` (et attendre `2,5 s` après `/launch` pour éviter de figer le menu pendant l'init Steam).
- **Mode Solo** : activer systématiquement `--solo` dans `prepare_save.py` (ou `toggle_solo`) pour éviter le blocage de portes par les compagnons.
- **Walkmesh sans chute (`.wok`)** : tout blocage `Δpos ≈ 0` est un contact mur/porte/mobilier traitable par rebond angulaire *whisker*.
- **`slots=1` sur Basalt** : ne jamais paralléliser deux requêtes LLM sur `:8080`, préserver le `SYSTEM_PROMPT` invariant (prefix KV cache), et plafonner la RAM (`resident-budget-gib: 33` sur 64 Go).
- **Fermeture propre obligatoire** : toujours quitter `swkotor2.exe` (`macro quit_clean` → vérifier `"window": null`) en fin de campagne.
- **Recalcul PV PJ au chargement** : Odyssey recalcule `MaxHitPoints` du PJ depuis `LvlStatList` + `Con` + dons (les valeurs `HitPoints`/`MaxHitPoints` brutes écrites dans `Mod_PlayerList[0]` sont écrasées). Pour des mannequins joueurs résistants, modifier `LvlStatHitDie` (`UInt8`) et `Con`.
- **Libellé FR `DAMAGE_TYPE_ACID (16)` & `GetTotalDamageDealt()`** : dans le jeu FR, le type `16` est journalisé `acide` (et non *Inarrêtable*), et `GetTotalDamageDealt()` double-compte le dé d'arme de base (constaté sur 64/64 critiques portables).
- **Sous-préfixe `[CRIT]` de `combat_log_all`** : déclenché sur la sous-chaîne « critique » (ex. `Coup critique utilise.`) — toujours se fier à `Décomposition du critique possible` / `Critique : x` et à `feedback_log.txt`.
- **Arbre actif D20-Overhaul (`SWVarTable.ByteArray[22]`)** : sur `000007 - Game6`, le don `297` (`MOD_GAMORREAN_1`) est présent et `SWVarTable.ByteArray[22]` vaut `1` (Gamorréen). Pour tester un autre arbre de combat sur `000099 - TEST_AUTO`, retirer les arbres concurrents **et** remettre `ByteArray[22]` à `0`.
- **Plafond `+10` sur `modificateur de dons et d'effets`** : les propriétés CA des armures (ex. `+2` sur `a_medium_07`/`a_medium_08`) s'additionnent dans ce poste avec les bonus CA scriptés (*Armure Tactique III* `+3`, compensation *Techniques Échanis III*) et le moteur écrête silencieusement la somme à `+10`.
