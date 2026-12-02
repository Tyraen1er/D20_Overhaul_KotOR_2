# Handoff — Distribution

- 2026-12-01 : release v1.1 taguée (`e6885fc` + tag `1.1`), puis post-1.1 Lot 3 (`".utm"`, préservation `Language.ENGLISH` armures) et fix **BUG-001** (`upgrade.2da` append-only avec `ExclusiveColumn=template`).
- 2026-12-02 (passe 1) : intégration des 4 armures de base Niv. 1 (`ov_a_*_base`), fix **BUG-003** (`k_sp1_generic.ncs`), PDFs FR/EN régénérés, et **`Utilitaire` v1.0.0** (`Kotor2_D20_Overhaul_Utilitaire.exe` + notice EN/FR + LGPLv3 dans `README.txt`).
- 2026-12-02 (passe 2 — Fix **BUG-002** + **BUG-003**, Étape 1/2 `Organisateur`) :
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.1.zip` reconstruits (`build_installer.py -z` : **1 108 fichiers, 50,79 Mo** ; 11 tables, 548 ChangeRows, 358 AddRows, 1 003 fichiers Override + 75 patchs GFF + `[CompileList]` `ov_scan_msg.nss`, 235 chaînes TLK, **0 fallback FR**, 378 `.uti` bilingues EN+FR).
  - 10 `.ncs` recompilés (`k_sp1_generic.ncs`, `a_addcombatpre.ncs`, `ov_gam_a_ref.ncs`, `k_def_*`, `k_hen_*`, horodatés `2026-12-02 17:36`) vérifiés identiques par SHA-256 entre `mods/overhaul/Override/`, `installer/tslpatchdata/` et le `.zip` ; 4 armures de base Niv. 1, 2 PDF et `Kotor2_D20_Overhaul_Utilitaire.exe` conservés.
  - Double porte de sortie verte : `tools/verify_overhaul.py` (`246 PASSED, 0 FAILED`, exit 0) et `tools/verify_coherence.py` (`48 PASSED, 0 FAILED`, exit 0).
- `documentation.md` et `plan.md` mis à jour (`inbox.md` vide). Aucun `git commit` / `git push` effectué.
