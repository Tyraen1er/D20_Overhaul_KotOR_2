# Handoff — Implémentation, documentation et préparation release d'Ataru C (2026-12-25)

- **Boucle complète exécutée sur autorisation utilisateur** :
  1. `Equilibrage` : contrôle CSV FR terminé (aucun CSV ne mentionne Ataru), audit des chaînes vanilla transmis à `Rédacteur-en-chef`.
  2. `Mod-Moteur` : traces `[D20-Ataru]` supprimées des 6 scripts Ataru (`tools/build_scripts.py`), garde de non-régression ajoutée dans `tools/verify_overhaul.py`, texte FR définitif (`678` o CP1252) appliqué sur `TLK_ATARU_DESC` (`136748`) et `111626` (`tools/build_overhaul.py`) ; `verify_overhaul.py` **`333 PASSED, 0 FAILED`**, `verifier_critiques.py` `10 scenarios valides`.
  3. `Rédacteur-en-chef` & `Traducteur-EN` : infobulle FR/EN définitive (CP1252) et guides FR/EN mis à jour (`docs/README.md`, `docs/02_dons_postures_et_specialisations.md`, `docs/MEMENTO_BUILDS.md` et leurs équivalents `docs/en/`).
  4. `Distribution` : intégration dans `tools/build_installer.py` des 6 `.ncs` Ataru C, de `spells.2da` (`ChangeRow` 261 + `AddRow` 300 `OV_FORM_SABER_IV_ATARU`), de `TLK_ATARU_DESC` FR/EN (427 chaînes TLK, 0 fallback), ainsi que de `ov_scan_grant.nss`, `ov_crit_msg.nss`, `ov_crit_fail.nss` ; 4 PDF régénérés (Mémentos FR/EN toujours 6 pages A4) et `dist/KotOR2_D20_Overhaul_v1.3.zip` reconstruit.
- **Seul point restant sur Ataru C** : vérification en jeu sur sauvegarde niv. 11+ du retrait de la marque au changement de forme via le sélecteur HUD (`Test`).
- **Point d'attention préexistant** : `verify_coherence.py` remonte 1 lien cassé dans `nests/Utilitaire/documentation.md` (`Kotor2_Save_Editor.exe`, absent sur disque — déjà signalé dans `nests/Utilitaire/inbox.md`).
- **Git** : commit & push effectués sur `main` à la demande explicite de l'utilisateur.
