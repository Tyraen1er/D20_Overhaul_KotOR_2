# Handoff — Équilibrage

## Session du 2026-12-06 — BUG-004/005 documenté, `force_audit.py` étendu & dégradé armures mis en réserve

- **BUG-004 / BUG-005** : `documentation/classes_dons_et_pouvoirs.md` (§1) mis à jour (`ligne 1 = 0`, `12/16/24` sur `2..30`, `0` niveau vide), `inbox.md` vidé.
- **[`tools/force_audit.py`](../../tools/force_audit.py)** étendu et resynchronisé sur `Spé Pouvoirs.csv` (ajout pouvoirs manquants + mode `--armor-tiers` Gardien Lourde / Sentinelle Interm.).
- **Pouvoirs à armure graduelle (`L1 / L2 / L3`) + fallback scripté** : design des 9 lignées **approuvé** par l'utilisateur ([`content/audit_degrade_pouvoirs_armures_2026-12-06.md`](content/audit_degrade_pouvoirs_armures_2026-12-06.md)) et **placé en réserve** dans [`choices.md`](choices.md) (`## Projects on hold`) en attente de retours d'autres joueurs. Aucun CSV modifié.
