# Handoff — Équilibrage

## Session du 2026-12-06 / 07 — 4 chantiers bouclés et transmis à `Organisateur`

1. **BUG-004 / BUG-005** : `documentation/classes_dons_et_pouvoirs.md` (§1) mis à jour (`ligne 1 = 0`, `12/16/24` sur `2..30`, `0` niveau vide), `inbox.md` vidé.
2. **Ports d'armure & 3 arbres d'armures** : zéro cascade `ARMOUR_PROF_*`, ports Niv. 1 (`Soldat` 3 ports, `Gardien` Lourde, `Sentinelle/Technicien` Interm., `Consulaire/Voyou/Éclaireur` Légère), 3 arbres `MOD_ARMOR_*` I–III ouverts à toutes classes organiques (`1/8/15`). Appliqué dans `WIP Feats.csv` + `documentation/classes_dons_et_pouvoirs.md`, transmis à `Organisateur`.
3. **Pouvoirs à armure graduelle (`L1 / L2 / L3`) + fallback scripté + remboursement instantané de PF** : 9 lignées appliquées dans `Spé Pouvoirs.csv` + `documentation/equipement_etabli_et_armures.md` et transmises à `Organisateur`.
4. **Refonte *Méditation de combat* (10e lignée graduelle)** : validée après tests extensifs solo/groupe/Force (`dpr_check.py` + `force_audit.py`) — **R1** (`20 PF`, Lourde, `20 s`, `10 m` : `±½ CHA` Saves + régén. PV), **R2** (`35 PF`, Interm., `20 s`, `15 m` : `+CHA` Atq groupe), **R3** (`50 PF`, Légère, `30 s`, `15 m` : `+½ CHA` Dégâts groupe) avec fallback + remboursement PF (`+15/+30 PF`). Appliqué dans `Spé Pouvoirs.csv` + `documentation/equipement_etabli_et_armures.md`, transmis à `Organisateur`.
- `tools/force_audit.py` étendu (`--armor-tiers`) et resynchronisé sur `Spé Pouvoirs.csv`.
- Aucun chantier ouvert côté `Equilibrage`.
