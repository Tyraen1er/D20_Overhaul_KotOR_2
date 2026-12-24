# Handoff — Setup nid Test (Basalt Vision) + git pull + pose D20 Overhaul sur Steam

- **Nid `nests/Test` configuré** :
  - `intent.md`, `documentation.md`, `choices.md` (`D1`, `D2`), `plan.md` créés ; harnais `nests/Test/content/basalt_vision.py` vérifié (`selftest` `[PASS]`, `Mistral-5-Nano-Preview MXFP4`, `9.87s`).
  - `Organisateur/documentation.md` (11 nids) et `Organisateur/intent.md` (9 nids opérationnels) mis à jour.
- **Synchronisation Git** :
  - `git pull --ff-only` effectué (`56a8305` → `44ece44`), règle « Pas touche au binaire » et mises à jour des autres nids intégrées ; nos éditions `Organisateur` réappliquées proprement. Aucun commit effectué.
- **Environnement `.venv` & installation KotOR 2 Steam (`D:\SteamLibrary\steamapps\common\Knights of the Old Republic II`)** :
  - `.venv` recréé sur ce PC (`pykotor==2.3.12` + `pillow`, patchs `.2da` legacy et `reader.py` `[CompileList]` appliqués).
  - Build complet exécuté (`build_overhaul`, `build_items`, `build_scripts`, `build_enemies`, `build_pdf`, `build_installer`) et validé (`verify_overhaul.py` : `331 PASSED, 0 FAILED`).
  - Diagnostic Steam : **TSLRCM 1.8.6** et **K2CP** (FR, 136 329 entrées TLK) étaient déjà présents, mais **D20 Overhaul** était absent.
  - **D20 Overhaul (HEAD `44ece44`, FR)** installé par-dessus TSLRCM + K2CP via `tslpatchdata/changes_fr.ini` (`dialog.tlk` 136 329 → 136 755, 16 `.2da`, 1 072 Override, 158 patchs GFF) + compilation `ov_scan_msg.ncs` (`StrRef 136542`, 38 o via `nwnnsscomp.exe`). Sauvegarde pré-patch dans `dist/KotOR2_D20_Overhaul/backup/2026-12-24_16.02.35/`.
- **Préparation de `nests/Test` & répartition des tâches Phase 0 (mock-tests)** :
  - `swkotor2.ini` configuré (`FullScreen=0`, `1280x720`, `AllowWindowedMode=1`, `End Of Combat Round=1`, `EnableCheats=1`, sauvegarde `swkotor2.ini.bak`).
  - Décisions `D1`/`D2` validées par l'utilisateur → `nests/Test/intent.md` mis à jour (`EDIT` sur slot jetable `000099 - TEST_AUTO` + `swkotor2.ini`, `READ-ONLY` sur `tools/utilitaire/kotor2_utilitaire/**`, ajout de la fonctionnalité durable `manuel_jeu_llm.md`), `nests/Test/choices.md` vidé.
  - Tâches distribuées dans `nests/Patch-Binaire/inbox.md` (terminé le 24/12/2026 : `combat_log_all` SHA-256 `6749BED2…` + `ov_hudfontb.tpc` posés et vérifiés) et `nests/Test/inbox.md` (`Test` a préparé tout le socle Phase 0 : `prepare_save.py`, `kotor2_driver.py`, `manuel_jeu_llm.md` v0.1, slot `000099 - TEST_AUTO` cloné, `combat_log.txt` confirmé au lancement Steam ; mock-tests live en attente de la décision `D3` dans `nests/Test/choices.md` — isolation bureau Windows du shell agent, pont HTTP local `127.0.0.1:8081` proposé). Suivi mis à jour dans `nests/Organisateur/plan.md`.
