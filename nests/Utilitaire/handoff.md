# Handoff — Utilitaire (session du 06/12/2026)

- Audit de compatibilité v1.2 (Refonte Droïdes + BUG-004 `classpowergain.2da`) validé à 100 % sur tous les `.2da`.
- **Utilitaire v1.0.1** finalisé et compilé sur feu vert d'`Organisateur` :
  - Préfixes d'items custom élargis à `("ov1m_", "ov_")` dans `converter.py` et `reader.py` (couvrant les 247 `.uti` `ov*` de la v1.2, y compris `ov_dh_*`, `ov_drd_console`, `ov_smoke_gren`, `ov_a_*_base`, `ov_w_*_t3`), `__version__ = "1.0.1"`.
  - Tests de vérification passés avec succès (détection des 247 `.uti`, non-régression Vanilla, `gamorrean_swap_map`, Respec & Conversion Overhaul → Vanilla avec don unique droïde ID 323, simulation BUG-004 compagnon Jedi niv. 1).
  - Binaire recompilé prêt pour `Distribution` : `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe` (47,0 Mo, `--onefile --windowed`).
- `inbox.md` vidé et `documentation.md` mis à jour.
