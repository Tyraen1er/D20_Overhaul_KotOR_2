# Handoff — Patch-Binaire

- **`telemetry_dev` v3 développé, validé et posé localement (26 déc. 2026)** pour compatibilité `Kotor2-autoplay` (outil local dev-only, aucun `git commit`/`git push`).
- **Modifications** : `content/telemetry_dev_patches.py` (tampon `GS_BUF_CAPACITY` `1024 -> 4096` o, ajout des groupes `party*` via `CSWPartyTable::GetCreatureByIndex` `0x5FF2C0` et `dlg_*` via `CSWGuiDialog`/`CSWGuiComputer` `CSWGuiManager+0x40/+0x44`), `content/k2_injector.py` (`.ovpatch` `0x4000 -> 0x8000`), `content/emu_telemetry_test.py` (couverture complète v3).
- **Validation** : `k2_injector.py selftest` (Capstone 26 stubs à 100 %), `emu_telemetry_test.py`, `emu_log_export_test.py` et `emu_hud_test.py` tous verts.
- **Pose locale Steam** : `swkotor2.exe` (`6 621 184` o), SHA-256 `8773379564F223F433909E5A763BE19C6AAA3E49EDFDD57ABEFD12E90FE2FE35` (`.ovpatch` 16 808 / 32 768 o, backup `swkotor2.exe.bak.20261226_191846`). Rapport déposé dans `nests/Organisateur/inbox.md`.
