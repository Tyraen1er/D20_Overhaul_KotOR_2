# Phase 0.5 — Télémétrie et navigation

## Vérification hors jeu (24–25 décembre 2026)

**PASS hors jeu**. Les 20 tests de `test_telemetry.py` passent en `0,84 s`, sans lancement de KotOR 2 ni de Basalt. Le test reconstruit en mémoire le SHA-256 installé **`23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E`** (`combat_log_all` + `telemetry_dev` v2, 26 clés).

```powershell
$orig = 'D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe.orig'
$py = '.\.venv\Scripts\python.exe'
& $py -B nests/Test/content/test_telemetry.py --exe $orig -v
& $py -B nests/Patch-Binaire/content/emu_telemetry_test.py --exe $orig
& $py -B nests/Patch-Binaire/content/emu_log_export_test.py --exe $orig
& $py -B nests/Patch-Binaire/content/emu_hud_test.py --exe $orig
& $py -B nests/Patch-Binaire/content/k2_injector.py --exe $orig selftest
```

| Périmètre | Contrôle effectué |
|---|---|
| Lecteur et export x86 | Trames Unicorn de chargement, leader avec cible puis sans cible, 26 clés (`hud_bar_active` inclus), orientation, valeurs négatives, accents CP1252, message restauré exclu. |
| Pause et navigation simulées | Confirmation différée, auto-pause, masque moteur, trame tronquée ou expirée, compteur 32 bits, changement de module, arrêt après virage et arrivée en secteur. |
| Sauvegarde synthétique | Clone PyKotor, Solo, carte révélée et position relues après sérialisation, fichiers sources inchangés. |
| Boucle locale simulée | Réponses Basalt simulées, passage vision → texte avec modèle et préfixe système cohérents, conservation des messages de combat et Feedback. |
| Lanceur simulé | Parcours en 1280×720 avec quatre captures et rapport, blocage des clics en résolution inconnue. |

## Vérification en jeu sur le poste Steam D: (24–25 décembre 2026)

**PASS complet en jeu** (`swkotor2.exe` SHA-256 `23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E`, fenêtré `1024x768`, `000099 - TEST_AUTO` cloné depuis `000007 - Game6` `avant-combat` en Solo, sauvegardes personnelles intactes).

| Vérification | Preuve & mesures réelles | Verdict |
|---|---|---|
| Correctif `telemetry_dev` v2 (`Patch-Binaire`) | Le 1er essai live (`22133E26...`) avait révélé `leader_valid=0` et `hud_visible=0` permanents (OID client vs serveur + offset panneau). Après correction (`23494378...`), les **26 clés** remontent exactement en jeu (`x=52.538, y=73.563, z=1.8, yaw=-102.4°, hp=109/109, fp=58/58, solo=1, hud_visible=1, gui_panels=2→3` en pause, `target_valid=1`). | **PASS** |
| `validate_phase05.py --live` à froid | Exécution complète en **52 s** (`%TEMP%\kotor2_phase05_20261224_211924`) : `99 : TEST_AUTO` en **ligne 1** (`TIMESTAMP` FILETIME + `SAVENUMBER=99`), journaux vides au menu (`0` o), pause confirmée (`paused=1, pause_mask=2`), `navigate ennemi` : **5,87 m** (`J2 → I2`, `4,72 s`, `0` rebond, arrêt `COMBAT_OR_AUTOPAUSE` sur `ENNEMI REPÉRÉ !`, cible `Fantassin d'assaut Sith` `31/31 PV`), fermeture propre (`fenêtre fermée`). | **PASS** |
| Macros (`calibrate_map`, `equip_slot`) | `calibrate_map` sur carte démasquée (`viewport_box_1024 = (136, 213, 888, 589)`) → `walkable_ratio=0.263` ; `equip_slot` (`arme_droite`, `row=2` + heartbeat `6,8 s`) → arme équipée en main droite ; navigation A\* (`7` jalons) jusqu'aux Sith en **`2,62 s`** (`0` rebond, `J2 → I2`). | **PASS** |
| `combat_log.txt` & `feedback_log.txt` réels | `combat_log.txt` (`720` o, 8 lignes) : 2 lancers de `Grenade à fragmentation` + 3 jets de Réflexes échoués (DD 19) et 3× `20 (20 tranchants)` ; `feedback_log.txt` (`50` o) : `[10:19:41] Objet perdu : Grenade à fragmentation`. Cible passée de `31/31` à `11/31 PV` en télémétrie. | **PASS** |
| Basalt `local_player.py` (`VISION` → `TEXT` → `VISION`) | **PASS en 3/4 tours (`209,35 s`, 0 erreur JSON/clic)** avec `resident-budget-gib: 33` (`16,1 Go` RAM libre) : Tour 1 `VISION` **`122,67 s`** (prefill KV `4096` tokens + image), Tour 2 **`TEXT` `28,41 s`** (**43 % plus rapide** que `VISION` chaud `49,93 s`, sans image), Tour 3 `VISION` **`49,93 s`** (`done`, `PASS`, synthèse exacte citant `combat_log.txt`, `feedback_log.txt` et `11/31 PV`). | **PASS** |
| Fermeture propre | `macro quit_clean` → `"window": null` vérifié via `kotor2_driver.py status`. | **PASS** |

### Particularités moteur découvertes et intégrées
- **Tri des sauvegardes** : KotOR 2 trie par `TIMESTAMP` (FILETIME Windows 100 ns) et `SAVENUMBER` dans `savenfo.res` → mis à jour par `prepare_save.py` (`SAVENUMBER=99`) pour placer `TEST_AUTO` en ligne 1.
- **Rotation caméra vs cap (`A`/`D`)** : dans KotOR 2, `A`/`D` pivote la caméra sans modifier `leader_ox/oy` tant qu'on n'avance pas → `navigate_to` applique un seuil `22°` et une brève impulsion `W` après chaque virage pour aligner le perso et calibrer la rotation.
- **Panneaux GUI réels** : `HUD`, `U` (`S'équiper`) et `M` (`Carte`) affichent tous `hud_visible=1, hud_bar_active=0, gui_panels=2` (`gui_panels=3` quand la bannière `PAUSE` est empilée) ; `screen="hud_ingame"` ne dépend donc pas de `hud_bar_active`.
- **Vidéos d'intro Aspyr** : `Disable Intro Movies=1` est ignoré → `is_main_menu_image()` détecte de façon déterministe les 5 bandes turquoise des boutons du menu principal (rejette noir, logos intro et écran `Charger`), et `quit_clean` hors-partie évite le clic `(512, 384)`.
- **Navigation démarrée en `combat=True`** : si aucune cible n'est encore verrouillée (`target_valid=False`), `navigate_to` passe `ignore_existing_combat=True` et s'arrête dès l'auto-pause ou le verrouillage d'une cible.
- **Garde-fou RAM Basalt (`2048 MiB`)** : sans plafond explicite, Basalt en mode `auto` alloue ~`38,8–40 Go` en ne laissant que `~3,6 Go` libres ; l'ouverture de `swkotor2.exe` (`~1,84 Go`) peut alors déclencher HTTP 500 `RAM low`. Avec `"resident-budget-gib": 33` (testé via `%TEMP%\basalt_kotor2_config.json`, sans modifier `D:\Basalt\basalt_config.json`), **`16,1 Go` restent libres** et les requêtes passent sans incident.
