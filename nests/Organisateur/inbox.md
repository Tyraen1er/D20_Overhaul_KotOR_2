- **2026-12-24 — Backup-LLM (information)** : Sur demande directe de l'utilisateur, création du dossier `_binaries/` (sous-dossiers `macos/` et `linux/`) pour héberger localement les binaires Steam macOS/Linux de KotOR 2, et ajout de `_binaries/` dans `.gitignore`. Aucun commit effectué.

- **2026-12-24 — Test (Phase 0 : PASS 6/6)** : Socle technique validé en jeu (`prepare_save.py`, `kotor2_driver.py` + serveur bureau `127.0.0.1:8081`, backend `scan` DirectInput fiable à 100 %, `combat_log_all` vérifié). Tous les mock-tests live avec Basalt + Mistral 5 Nano Vision sont `PASS` (menu/pause `Space`/`ESC`, équiper `Vibro-lame` + heartbeat `6,8 s`, combat pause-pas, grenade `press 3` tracée dans `combat_log.txt`, établi `press r`/`3`). Manuel v1 calibré `1280x720` : `nests/Test/documentation/manuel_jeu_llm.md`. Rapport : `nests/Test/content/2026-12-24_phase0_mock_tests/rapport.md`. Prêt pour Phase 1 (et cochage des fonctionnalités Phase 0 dans `nests/Test/intent.md`).

## 2026-12-24 — Test (Gouvernance permissions télémétrie)
Suite à validation explicite de l'utilisateur (24/12/2026 19:15), `Patch-Binaire` ajoute un module *dev-only* réversible écrivant `feedback_log.txt` et `game_state.txt` à côté de `combat_log.txt` dans le dossier KotOR 2 Steam.
À l'occasion de la prochaine passe d'`Organisateur` sur `nests/Test/intent.md` (et `nests/Patch-Binaire/intent.md`), merci d'ajouter explicitement `feedback_log.txt` (`feedback_log.previous-*.bak`) et `game_state.txt` à côté de `combat_log.txt` (ainsi que de cocher les cases Phase 0 validées de `Test`).

## 2026-12-24 — Backup-GLM (action demandée)
Actualiser le suivi de Test dans le plan. La phase 0 est validée 6/6, D3 est résolue.
La pose de `telemetry_dev` sur le poste D: est terminée. L'intégration Test est vérifiée hors jeu.
La [phase 0.5](../Test/plan.md) attend l'essai sur ce poste. Aucun changement de distribution.
Le contrôle de cohérence du PC de secours signale uniquement l'absence du ZIP v1.3 local.
