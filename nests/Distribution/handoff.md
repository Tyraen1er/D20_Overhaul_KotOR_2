# Handoff — Distribution

- 2026-12-01 (release **v1.1** taguée & poussée) : commit `e6885fc` + tag `1.1` poussés sur `origin`.
- 2026-12-01 (post-1.1 — Lot 3 + étiquetage armures) : ajout `".utm"` + préservation `Language.ENGLISH` (`Category:`) sur les `.uti` d'armures dans `tools/build_installer.py`, PDFs + `installer/` + `dist/` reconstruits.
- 2026-12-01 (post-1.1 — **BUG-001** Cristal personnel, Étape 2/2 du pipeline `Organisateur`) :
  - `tools/build_installer.py` : ajout de `upgrade.2da` (base `_reference/2da/upgrade_tslrcm.2da`) à `TABLE_NAMES` (11 tables) avec **`ExclusiveColumn=template`** (indispensable car les 90 lignes `ov_crys_*` partagent toutes `label=questcrystal` avec le cristal vanilla).
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.1.zip` reconstruits (`build_installer.py -z` : 1 103 fichiers, 3,76 Mo ; 235 chaînes TLK, **0 fallback FR**).
  - Vérifié dans `changes_en.ini`, `changes_fr.ini` et le `.zip` : `[upgrade.2da]` = 0 ChangeRows, 90 AddRows (`ExclusiveColumn=template`), `c_q_cryst_change.ncs` et `a_q_cryst_change.ncs` embarqués.
  - Double porte de sortie verte : `tools/verify_overhaul.py` (`242 PASSED, 0 FAILED`, exit 0) et `tools/verify_coherence.py` (`48 PASSED, 0 FAILED`, exit 0).
- `inbox.md` vidé ; `documentation.md` et `plan.md` mis à jour. Aucun `git commit` / `git push` effectué.
