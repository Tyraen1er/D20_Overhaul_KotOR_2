# Handoff — Équilibrage

## Session du 2026-12-06 — 3 chantiers bouclés et transmis à `Organisateur`

1. **BUG-004 / BUG-005** : `documentation/classes_dons_et_pouvoirs.md` (§1) mis à jour (`ligne 1 = 0`, `12/16/24` sur `2..30`, `0` niveau vide), `inbox.md` vidé.
2. **Ports d'armure & 3 arbres d'armures** : zéro cascade `ARMOUR_PROF_*`, ports Niv. 1 (`Soldat` 3 ports, `Gardien` Lourde, `Sentinelle/Technicien` Interm., `Consulaire/Voyou/Éclaireur` Légère), 3 arbres `MOD_ARMOR_*` I–III ouverts à toutes classes organiques (`1/8/15`). Appliqué dans `WIP Feats.csv` + `documentation/classes_dons_et_pouvoirs.md`, transmis à `Organisateur` (Phase 1 lancée).
3. **Pouvoirs à armure graduelle (`L1 / L2 / L3`) + fallback scripté + remboursement instantané de PF** : finalement validé pour implémentation immédiate (9 lignées, statu quo sur buffs défensifs/groupe/soin, descriptions explicites armures autorisées/interdites par rang). Appliqué dans `Spé Pouvoirs.csv` + `documentation/equipement_etabli_et_armures.md` + `content/audit_degrade_pouvoirs_armures_2026-12-06.md`, `choices.md` vidé, transmis à `Organisateur`.
- `tools/force_audit.py` étendu (`--armor-tiers`) et resynchronisé sur `Spé Pouvoirs.csv`.
- Aucun chantier ouvert côté `Equilibrage`.
