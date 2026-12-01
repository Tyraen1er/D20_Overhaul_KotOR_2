# Handoff — Distribution

- 2026-12-01 (passes 1–5) : catégories d'armes + *Tactical Scan* (`EN_TLK_FALLBACK_MAP` + `[CompileList]` `ov_scan_msg.nss` `#StrRef176#`) + Variante C3 armures + Lot `Armures items.csv` + Tenue de danse.
- 2026-12-01 (release **v1.1** publiée) :
  - Bump `1.0` → `1.1` dans `tools/build_installer.py` (`RELEASE_ZIP_NAME`, `generate_info_rtf()`, `generate_usage_readme_txt()`).
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.1.zip` générés (`build_installer.py -z` : 1 070 fichiers, 3,66 Mo ; 235 chaînes TLK, **0 fallback FR**).
  - Nettoyage de `dist/` : suppression de `dist/KotOR2_D20_Overhaul_v1.0.zip` et du dossier décompressé `dist/KotOR2_D20_Overhaul/`.
  - Double porte de sortie verte : `tools/verify_overhaul.py` (`229 PASSED, 0 FAILED`, exit 0) et `tools/verify_coherence.py` (`48 PASSED, 0 FAILED`, exit 0).
  - Commit `release(v1.1)` + tag annoté `1.1` créés et poussés sur `origin` (`main` + tag `1.1`).
