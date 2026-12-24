# Plan d'exécution — Test

## Phase 0.5 — Télémétrie binaire, sectorisation de carte & accélération Mistral (en cours)

1. Coordonner avec `Patch-Binaire` la pose locale d'un module réversible *dev-only* (`feedback_log.txt` + `game_state.txt`).
2. Implémenter `content/sector_map.py` : extraction topologique `.are`/`.git`/`Module.ifo` depuis les sauvegardes, projection affine `World (X, Y) <-> Map UV`, sectorisation alphanumérique (`A1..R9`), recensement des POI (salles `mn_*`, portes, établis, ennemis, transitions), extraction A\* des couloirs depuis la carte 2D et résumé compact pour Mistral.
3. Enrichir `content/prepare_save.py` : démasquage optionnel du brouillard de carte (`AreaMapData`), téléportation `(X, Y, Z)` dans `000099 - TEST_AUTO` et génération automatique de `area_map.json`.
4. Mettre à niveau `content/kotor2_driver.py` et `content/kotor2_driver_server.py` : lecture `feedback_log.txt` + `game_state.txt`, parité `Space` déterministe, macros de déplacement 15 Hz sans LLM (`advance_scan`, `navigate` par secteur/POI/coordonnées avec rebond *whisker* et Mode Solo) et macros UI.
5. Optimiser `content/local_player.py` et `documentation/manuel_jeu_llm.md` (v1.3) : HUD textuel pré-digéré, briefing carte sectorisée, garde-fou *screen-diff*, macro `combat_rounds` / tours rapides et préservation du cache KV Basalt.

## Phase 1 — Campagnes de test demandées par les autres nids (prêt après Phase 0.5)

1. **Refonte portable des critiques** (`Mod-Moteur`) sur clone d'`avant-combat` (`000099 - TEST_AUTO`) : blaster, sabre, ambidextrie/Déluge, mains nues vs gants, vérification `feedback_log.txt` + onglet Combat + `combat_log.txt`.
2. **BUG-008** (Choc/Foudre/Tempête), **BUG-007** (Console Tactique droïdes) et vérification du reset de **`combat_log.txt`** au redémarrage de `swkotor2.exe`.
