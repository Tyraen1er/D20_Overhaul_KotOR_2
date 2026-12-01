# Handoff — Distribution

- 2026-12-01 (passe 1) : régénération PDF + `installer/` + `dist/` suite aux catégories d'armes et au *Scanner tactique* ; remontée des 3 chaînes TLK EN manquantes à `Rédacteur-en-chef`.
- 2026-12-01 (passe 2 — suite D1 Option A + messages `inbox.md` de `Rédacteur-en-chef` et `Mod-Moteur`) :
  - Ajout des 3 traductions EN validées de *Tactical Scan* (`StrRef174..176`) dans `EN_TLK_FALLBACK_MAP` de `tools/build_installer.py` (0 fallback FR sur `append_en.tlk`).
  - Branchement de `[CompileList]` dans `tools/build_installer.py` : `Replace0=ov_scan_msg.nss` avec substitution du jeton global `#StrRef176#` (résolu depuis `mods/overhaul/spell_ids.json` → `TLK_TACTICAL_SCAN_MSG`), embarquement de `nwnnsscomp.exe` (tk102/stoffe v0.03b) et `nwscript.nss`, exclusion de `ov_scan_msg.ncs` statique de `[install_folder0]`, et validation automatique dans `_validate_installer()`. Compilation réelle testée OK (`nwnnsscomp -c` → 38 o).
  - Guides PDF FR/EN régénérés (`build_pdf.py` : 1 497 267 o FR / 1 470 668 o EN).
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.0.zip` reconstruits (`build_installer.py -z` : 1 070 fichiers, 3,63 Mo).
  - Double porte de sortie verte : `tools/verify_overhaul.py` (`222 PASSED, 0 FAILED`, exit 0) et `tools/verify_coherence.py` (`48 PASSED, 0 FAILED`, exit 0).
- `inbox.md` vidé ; `documentation.md` et `plan.md` mis à jour. Aucun `git commit` / `git push` effectué.
