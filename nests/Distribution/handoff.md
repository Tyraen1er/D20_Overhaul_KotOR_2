# Handoff — Distribution

- Initialisation du nid et audit complet de la chaîne (`build_pdf.py`, `build_installer.py`, `paths.py`, `docs/`, `installer/`, `dist/`).
- Piste d'auto-update GitHub discutée puis écartée par l'utilisateur.
- 2026-11-28 (inbox `Mod-Moteur`) : ajout de `".tga"` au filtre de `tools/build_installer.py` et reconstruction `installer/` + `dist/` avec les 6 icônes `.tga`.
- 2026-11-29 (inbox `Mod-Moteur`) : reconstruction `installer/` et `dist/` embarquant les correctifs `.uti` (`add_cost` + harmonisation `Cost == AddCost`).
- 2026-11-29 (Étape 3/4 pipeline `Organisateur` — renommage spécialisations de caractéristique + 18 icônes `.tga`) :
  - Aucune ancienne mention (`Krayt` / `Matukai` / `Nomi`) dans `tools/build_installer.py` ni `tools/build_pdf.py`.
  - 2 guides PDF FR/EN régénérés (`build_pdf.py`).
  - `installer/` et `dist/KotOR2_D20_Overhaul_v1.0.zip` reconstruits (`build_installer.py -z` : 1 026 fichiers, 3,33 Mo) avec les 18 `.tga`, les 2 PDF à jour et les nouveaux noms vérifiés dans `append_fr.tlk` & `append_en.tlk` (0 fallback EN, 0 ancienne mention).
  - Contrôle `tools/verify_overhaul.py` validé à 100 % (`193 PASSED, 0 FAILED`).
- `documentation.md` et `plan.md` mis à jour (`1 026` entrées, 18 `.tga`, `193 PASSED, 0 FAILED`). Aucun `git commit` / `git push` effectué.
