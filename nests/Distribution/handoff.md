# Handoff — Distribution

- 2026-12-01 (passes 1–2) : catégories d'armes + *Tactical Scan* (3 traductions EN ajoutées dans `EN_TLK_FALLBACK_MAP`, `[CompileList]` `ov_scan_msg.nss` `#StrRef176#` + `nwnnsscomp.exe` + `nwscript.nss`, `ov_scan_msg.ncs` statique exclu).
- 2026-12-01 (passe 3 — Variante C3 Recalibrage global des armures, Étape 3/3 du pipeline `Organisateur`) :
  - Guides PDF FR/EN régénérés (`build_pdf.py` : 1 501 868 o FR / 1 475 847 o EN).
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.0.zip` reconstruits (`build_installer.py -z` : 1 070 fichiers, 3,64 Mo ; 235 chaînes TLK, **0 fallback FR** sur `append_en.tlk`).
  - Double porte de sortie verte : `tools/verify_overhaul.py` (`226 PASSED, 0 FAILED`, exit 0) et `tools/verify_coherence.py` (`48 PASSED, 0 FAILED`, exit 0).
- `inbox.md` vidé ; `documentation.md` et `plan.md` mis à jour. Aucun `git commit` / `git push` effectué.
