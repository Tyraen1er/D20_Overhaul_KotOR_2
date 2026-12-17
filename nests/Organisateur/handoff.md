# Handoff — Réorganisation dist/ + nettoyage Git (zéro fichier généré)

- **Commits poussés sur `origin/main`** :
  1. `464d8bb` : sauvegarde globale des travaux précédents (permissions fichiers des 10 nids, renommage `Backup-GLM` → `Backup-LLM`, mise en réserve globale, correctifs BUG-007/008, audits équilibrage, utilitaire, guides FR/EN).
  2. Réorganisation « zéro fichier généré dans Git » + centralisation dans `dist/` sous 2 formes (`dist/KotOR2_D20_Overhaul/` décompressé + archive `dist/KotOR2_D20_Overhaul_v*.zip`) :
     - `.gitignore` ignore `dist/`, `docs/*.pdf` et `mods/overhaul/`.
     - Retirés de Git : 4 `docs/*.pdf`, `installer/`, `dist/KotOR2_D20_Overhaul_v1.3.zip` (`--cached`), 4 `mods/overhaul/*.json` (`--cached`), et 2 mods tiers inutilisés dans `_reference/autres_mods/` (`Multifire and Autofire`, `Improved AI`, ~11,5 Mo). `Ultimate Balancing Mod/dialog.tlk` (utilisé par `build_items.py`), `Content Pack-...` (utilisé par `build_installer.py`) et `nests/Equilibrage/content/audit_rencontres_2026-12-13/` (lié par les fiches `Equilibrage`) ont été conservés.
     - `tools/paths.py` (`DIST_UNPACKED_DIR` / `INSTALLER_DIR = dist/KotOR2_D20_Overhaul`), `build_pdf.py`, `build_installer.py`, `verify_coherence.py`, `README.md`, `Organisateur/documentation.md` et les `intent.md` des nids ont été mis à jour.
     - `dist/KotOR2_D20_Overhaul/` nettoyé localement de ses anciens `backup/` et `installlog.txt`.
- **Validations** : `verify_overhaul.py` (`321 PASSED, 0 FAILED`), `verify_coherence.py` (`53 PASSED, 0 FAILED`), `dpr_check.py --selftest` (`selftest OK`). Dépôt Git propre.
