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
  - [Module de développement installé sur le poste Steam](../Patch-Binaire/documentation.md#module-télémétrie-dev-only-contenttelemetry_dev_patchespy-patch-telemetry_dev) le 24 décembre. `feedback_log.txt` exporte la file Feedback, notamment les verdicts de critiques portables et le Scanner tactique. Les deux journaux sont en CP1252.
  - `game_state.txt` est réécrit en place toutes les 200 ms environ. Une trame complète avec cible contient 25 clés, une trame de chargement peut en contenir quatre. Le pilote déduit `screen` de `ingame`, `hud_visible` et `gui_panels`. Le nombre de panneaux ne permet pas de reconnaître le nom du menu. Vérifier visuellement. La fraîcheur est calculée depuis `tick` et l'horloge Windows, car le moteur garde le fichier ouvert.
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
- **`.venv` du projet** pour les tests hors jeu et les GFF/ERF (`pykotor` + `replace_resources` de `tools/utilitaire/kotor2_utilitaire/editor/archive.py`). Après modification d'un enfant GFF, le réaffecter à la racine avant sérialisation. Vérifier les octets relus du clone.

## Reprise de la phase 0.5

Sur le PC équipé de Steam sur D:, fermer le jeu puis ouvrir [validate_phase05.bat](content/validate_phase05.bat) depuis le bureau Windows. Le lanceur utilise le Python système et le `.venv` du dépôt. Le serveur bureau sur 8081 est facultatif lors d'un lancement interactif. Depuis un shell isolé, lancer d'abord [start_kotor2_driver.bat](content/start_kotor2_driver.bat) sur le bureau. Basalt est facultatif pour ce contrôle du pilote.

Depuis la racine du dépôt, ces commandes permettent respectivement de contrôler les prérequis sans lancer le jeu, puis de faire l'essai complet.

```powershell
python -B nests/Test/content/validate_phase05.py
python -B nests/Test/content/validate_phase05.py --live
```

Le lanceur vérifie l'empreinte de l'EXE déjà patché et refuse une partie ouverte. Il remplace seulement le clone `000099 - TEST_AUTO` depuis `avant-combat` en Solo, prépare sa carte, lance Steam et sélectionne la première sauvegarde. Il contrôle le module, la proximité du point de départ et le mode Solo avant navigation. Ne pas utiliser la souris ou le clavier pendant l'essai. Les menus Charger et Quitter acceptent 1024×768 et 1280×720. Les positions de la ligne et du bouton Charger en 1280×720 sont proportionnelles et restent à confirmer. Les autres macros et le manuel Mistral restent en 1024×768.

Examiner `%TEMP%\kotor2_phase05_<date>_<heure>\rapport.json`, la carte et les captures. Un succès requiert les journaux vides au menu, le heartbeat, une pause confirmée, au moins 0,5 m de déplacement avec nouvelle mesure et secteur connu, une arrivée ou un arrêt de combat/auto-pause et la fermeture de la fenêtre. Si la fermeture échoue, vérifier l'écran et quitter proprement. En cas de résolution inconnue, le lanceur refuse les clics. Il ne modifie ni l'INI ni l'EXE.

Un journal vide peut être normal en l'absence de message. Vérifier séparément un `SendMessageToPC` en jeu et le tour texte de Mistral avec Basalt sur 8080 et le serveur bureau sur 8081. Recréer alors le clone via `prepare_save.py clone avant-combat --solo` pour alimenter la carte par défaut. Le lanceur conserve sa propre carte dans le dossier du rapport. [Résultats et commande des tests hors jeu](content/2026-12-24_phase05/rapport.md).

## 3. Harnais local v2 (`content/`), Carte Sectorisée & Manuel LLM

- **[`content/sector_map.py`](content/sector_map.py)** : sectoriseur de carte et planificateur d'itinéraires Odyssey :
  - Extrait hors-jeu depuis une sauvegarde (`.are` + `.git` + `Module.ifo`) la bijection affine exacte `Monde (X, Y) <-> Carte 2D (U, V)` pour les 4 valeurs de `NorthAxis` (`0..3` : `0/1` axe standard, `2/3` carte pivotée de 90°), découpe la zone en secteurs nommés (`A1..X12`), recense tous les POI (salles `mn_*`, portes avec exclusion des portes verrouillées du transit, établis/terminaux, conteneurs, transitions, ennemis/PNJ, waypoints) dans `%TEMP%\kotor2_area_map.json`.
  - Calibre optionnellement une grille fine `96x48` des couloirs praticables depuis une capture `1024x768` de l'écran Carte (`M`) (`calibrate-image` / macro `calibrate_map`) pour un A\* centré dans les couloirs, avec repli natif sur le graphe Dijkstra des waypoints `.git`.
  - Produit pour Mistral un briefing tactique compact (secteur actuel du PJ, azimuts relatifs à son regard `DEVANT`/`GAUCHE`/`DROITE`/`DERRIÈRE` + distances en mètres, et mini-grille ASCII `11x7`).
- **[`content/prepare_save.py`](content/prepare_save.py)** *(exécuter avec `.venv\Scripts\python.exe`)* : clone `avant-combat` ou `etabli` vers `000099 - TEST_AUTO`, révèle par défaut 100 % du brouillard de guerre de la carte (`AreaMapData = 0xFF...` sauf `--keep-fog`), active à la demande le Mode Solo (`--solo` -> `PT_SOLOMODE=1`), permet la téléportation directe vers un secteur ou POI (`--teleport-to J4` / `--teleport-to workbench` avec `--standoff 2.0` et orientation automatique vers la cible), et exporte `%TEMP%\kotor2_area_map.json`.
- **[`content/kotor2_driver.py`](content/kotor2_driver.py)** *(exécuter avec `python`)* : pilote v2 (`1024x768`, `--backend scan` DirectInput) compatible à chaud avec une instance déjà active de `kotor2_driver_server.py` (`127.0.0.1:8081`) :
  - `state` & `log mark|diff|tail --source combat|feedback|both` : suit en parallèle `combat_log.txt`, `feedback_log.txt` et `game_state.txt`.
  - `step` et `heartbeat` attendent la confirmation de chaque changement de pause par une nouvelle trame. Une pause moteur autre que le bit joueur, un HUD masqué, l'absence du leader ou une trame de plus de 0,8 s bloquent les actions automatiques.
  - `navigate <secteur|poi>` et `advance-scan` avancent par impulsions sans LLM, avec une mesure après chaque touche. La navigation s'arrête sur changement de module ou perte de télémétrie. Seul `advance-scan` peut démarrer sans fichier en utilisant la différence visuelle. Un blocage visuel entraîne alors un arrêt.
  - `combat-rounds` & `macro` (`equip_slot`, `toggle_solo`, `calibrate_map`, `load_first_save`, `quit_clean`) : remplacent 4 à 6 tours vision (~2–3 min) par une exécution déterministe de quelques secondes.
- **[`content/kotor2_driver_server.py`](content/kotor2_driver_server.py)** + **[`content/start_kotor2_driver.bat`](content/start_kotor2_driver.bat)** : serveur HTTP bureau interactif (`127.0.0.1:8081`).
- **[`content/local_player.py`](content/local_player.py)** : orchestrateur autonome v2 (`Mistral-5-Nano`, `--max-width 512`, `--max-tokens 420`) injectant le HUD textuel + la carte sectorisée + le garde-fou *Screen-Diff* (`< 0.9 %`), utilisant des tours rapides **texte-seul** (~3–6 s au lieu de ~30 s) pendant les rounds intermédiaires de combat lorsque la télémétrie est active, et réveillant le superviseur via `[WAKE_SUPERVISOR]`.
- **[`content/basalt_vision.py`](content/basalt_vision.py)** : client HTTP local Basalt Vision.
- **[`documentation/manuel_jeu_llm.md`](documentation/manuel_jeu_llm.md)** : manuel de référence **v1.4 (`1024x768`)** aligné sur `navigate`, `combat_rounds`, `macro` et les 3 fichiers de télémétrie.
- **Rapport Phase 0** : [`content/2026-12-24_phase0_mock_tests/rapport.md`](content/2026-12-24_phase0_mock_tests/rapport.md).

## 4. Protocole inter-nids

- Demandes reçues dans `nests/Test/inbox.md` (10 lignes max : émetteur, cible à vérifier, prérequis, critères de succès).
- Preuves et rapport enregistrés dans `nests/Test/content/<aaaa-mm-jj>_<sujet>/` (sans versionner les captures PNG lourdes dans Git), puis verdict concis (`PASS` / `FAIL` / `BLOQUÉ`) déposé dans l'`inbox.md` du nid demandeur.

## 5. Contraintes moteur Odyssey & pièges connus

- **Tick heartbeat de 6 secondes (`6,8 s` non-pausé)** obligatoire après chargement ou changement d'équipement (intégré à `macro equip_slot` et `macro load_first_save`).
- **Obstruction des portes par les compagnons** : activer systématiquement `--solo` dans `prepare_save.py` (ou `macro toggle_solo`) lors des déplacements hors test de groupe.
- **Walkmesh sans chute (`.wok`)** : impossible de tomber dans le vide en courant ; tout blocage `Δpos ≈ 0` est un contact mur/porte/mobilier traitable par rebond angulaire *whisker*.
- **`slots=1` sur Basalt** : ne jamais paralléliser deux requêtes LLM sur `127.0.0.1:8080` et garder le `SYSTEM_PROMPT` invariant pour préserver le prefix KV cache.
- **Fermeture propre obligatoire** : toujours fermer `swkotor2.exe` (`macro quit_clean`) à la fin des campagnes demandées.
