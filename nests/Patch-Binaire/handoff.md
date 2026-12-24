# Handoff — Patch-Binaire

- **Session du 24 décembre 2026** :
  1. Pose initiale de `combat_log_all` + `Override/ov_hudfontb.tpc` sur `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\` (dépendances `capstone 5.0.9` + `unicorn 2.1.4` installées dans `.venv`).
  2. Conception, rétro-ingénierie Capstone, implémentation et pose du module dev-only **`telemetry_dev`** (`content/telemetry_dev_patches.py`, enregistré dans `content/k2_injector.py`, séparé de `combat_log_all` et chaînable) :
     - `feedback_log.txt` (hook `AddFeedbackMessage` `0x007BE139`, exclusion chargement `LoadCombatMsgList` retour `0x005FCB8C`).
     - `game_state.txt` (hook `CSWGuiInGame::Update` `0x0074C320` chaîné avec `combat_log_hud`, 200 ms, réécriture en place, 25 clés `key=value`, vérifications nulles complètes).
  3. Validation complète : `selftest` (25 stubs x86 Capstone 100 %), `emu_telemetry_test.py`, `emu_log_export_test.py`, `emu_hud_test.py`.
  4. Pose combinée `combat_log_all` + `telemetry_dev` sur `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` → SHA-256 `22133E260E732C987355970CCAA99951B2B72F7785E9D65AF8B993A565FC67F3` (backups `swkotor2.exe.orig` et `swkotor2.exe.bak.20261224_192855` vérifiés).
  5. `documentation.md` mis à jour, confirmation détaillée déposée dans `nests/Test/inbox.md`. Aucun `git commit`.
