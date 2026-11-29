# Handoff — Distribution

- Initialisation du nid et audit complet de la chaîne (`build_pdf.py`, `build_installer.py`, `paths.py`, `docs/`, `installer/`, `dist/`).
- Piste d'auto-update GitHub discutée puis écartée par l'utilisateur.
- 2026-11-28 (inbox `Mod-Moteur`) : ajout de `".tga"` au filtre de `tools/build_installer.py` et reconstruction `installer/` + `dist/` avec les 6 icônes `.tga`.
- 2026-11-29 (inbox `Mod-Moteur`) : reconstruction `installer/` et `dist/KotOR2_D20_Overhaul_v1.0.zip` (`build_installer.py -z`, 1 014 fichiers, 3,30 Mo) embarquant les correctifs `.uti` (`add_cost` + harmonisation `Cost == AddCost` des 13 armes de base craftables et leurs jumeaux `ov1m_*.uti`).
- Contrôle `tools/verify_overhaul.py` validé à 100 % (`192 PASSED, 0 FAILED`).
- `documentation.md` et `plan.md` mis à jour ; `inbox.md` vidé.
