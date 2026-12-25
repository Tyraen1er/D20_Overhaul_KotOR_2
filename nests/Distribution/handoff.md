# Handoff — Distribution

- **Ataru C + mises à jour récentes de `main` (dont BUG-010, `ov_scan_grant.nss`, feedback critiques)** intégrés dans `tools/build_installer.py` :
  - `EN_TLK_FALLBACK_MAP` complété avec `TLK_ATARU_DESC` (EN définitif CP1252 strict) et `TLK_CRIT_HIT` / `TLK_CRIT_FAILED` (`0` fallback FR dans `append_en.tlk`, 427 chaînes EN/FR).
  - `[CompileList]` étendu à `ov_scan_msg.nss`, `ov_scan_grant.nss` (`#2DAMEMORY...#`), `ov_crit_msg.nss` et `ov_crit_fail.nss` (leurs `.ncs` statiques exclus de `[install_folder0]`).
  - `_validate_installer` vérifie explicitement les 6 `.ncs` d’Ataru C (`ov_ataru_use.ncs`, `a_give_form.ncs`, `a_set_form.ncs`, `c_chkform.ncs`, `c_chkform_next.ncs`, `c_pc_form.ncs`) ainsi que `spells.2da` (`ChangeRow` ligne `261` et `AddRow` `OV_FORM_SABER_IV_ATARU` ligne `300`).
- **4 PDF régénérés** dans `dist/KotOR2_D20_Overhaul/` (guides complets FR 36 p. / EN 34 p., mémentos FR 6 p. / EN 6 p., passages Ataru C et BUG-010 vérifiés) et **installateur + archive** `dist/KotOR2_D20_Overhaul_v1.3.zip` reconstruits (5,52 Mo, 1 272 fichiers ; `Kotor2_D20_Overhaul_Utilitaire.exe` absent de `tools/utilitaire/dist/`).
- **Contrôles** :
  - `verify_overhaul.py` : `333 PASSED, 0 FAILED`.
  - `verify_coherence.py` : `52 PASSED, 1 FAILED` — unique échec hors périmètre `Distribution` : lien Markdown cassé `nests/Utilitaire/documentation.md -> ../../tools/utilitaire/dist/Kotor2_Save_Editor.exe`. Nid `Utilitaire` notifié via `nests/Utilitaire/inbox.md`.
- `inbox.md` nettoyé des 7 messages traités (seul le chantier en cours `2026-06-22` critiques portables / `itempropdef.2da` reste). Aucun `git commit`, `git tag` ni `git push` effectué.
