# Handoff — Équilibrage

## Session du 2026-12-01 — 3 lots d'équilibrage validés, appliqués côté `Equilibrage` et transmis à `Organisateur`

1. **Lot 1 — Variante C3 (Armures CA/DEX, dons d'armure & pouvoirs)** : validé, appliqué dans `Armures.csv`, `WIP Feats.csv`, `Spé Pouvoirs.csv`, `dpr_data.json`, `dpr_check.py`, `documentation/` et transmis à `Organisateur`.
2. **Lot 2 — `Armures items.csv` (20 ajouts/ajustements 6 caracs Bures + Tiers supérieur Paliers 9–15+ & 54 prix harmonisés `Cost == AddCost`)** : validé, appliqué dans `Armures items.csv`, réingéré (`dpr_check.py --reingest-gear`) et transmis à `Organisateur`. `choices.md` vidé (0 projet en attente).
3. **Lot 3 — 5 armes T3 de maître + Blaster de Freedon Nadd + Bure de Crado** :
   - Simulations validées (`dpr_check.py`) : *Blaster de Freedon Nadd* (`115,8 → 130,1 DPR`, `5,0 rds`), 5 armes T3 toutes dans le contrat (`4,2–6,0 rds` en Légère+Vit2).
   - Appliqué dans `Craft.csv` (`ov_w_dbl_t3`, `ov_w_ssw_t3`, `ov_w_vsw_t3`, `ov_w_bow_t3`, `ov_w_ion_t3`, Niv. 20, Réparation 22–24, `6 000–7 500` cr), `Armures items.csv` (`a_robe_29` Bure de Crado → `FOR +3, CON +2, CA +3`, retrait malus `-2`) et `documentation/equipement_etabli_et_armures.md`.
   - Transmis à `Organisateur` pour orchestration de `Rédacteur-en-chef`, `Mod-Moteur` et `Distribution`.
4. **Audit des classes Droïdes (`DRX` T3-M4/G0-T0 & `DRC` HK-47)** :
   - Nouvel outil créé et testé : `tools/companions_audit.py` (documenté dans `documentation.md`).
   - Rapport complet : [`content/audit_classes_droides_2026-12-01.md`](content/audit_classes_droides_2026-12-01.md).
   - Constat : `DRX` est la classe la plus faible du jeu (`skillpointbase = 1`, `4/8` skills, `11` dons Niv. 30, actifs distance R2–R3 et Spé d'armes R3 **bloqués** en `feat.2da`, DPR Late `17–28` / `TTK 24–38 rds`, `TTD 7,5 rds`) ; blindages droïdes `66/67/68` restés vanilla (`CA 3/4/9`, `0 RD`, `0` arbre d'armure).
   - Proposition de refonte rédigée dans [`content/proposition_refonte_droides_2026-12-01.md`](content/proposition_refonte_droides_2026-12-01.md) : interdiction des 6 Spé Carac organiques aux droïdes, 3 arbres de Spé Droïde (*Protocole Tactique*, *Châssis Forteresse*, *Processeur de Combat*), 1 don unique par droïde (T3-M4, HK-47, G0-T0), socle `DRX` corrigé (`4` pts comp, `6/8` skills, `16` dons, actifs/Spé R3 débloqués) et blindages alignés C3. En attente d'arbitrage utilisateur.
5. **Étape 1/4 (`Organisateur`) — 4 armures de base craftables Niv. 1 (`ov_a_robe_base`, `ov_a_light_base`, `ov_a_med_base`, `ov_a_heavy_base`)** :
   - Spécifications définies (sobres, `-1 CA` sous le loot T1 propre, `Cost == AddCost = 60/80/120/160` cr, `3/4/6/8` comp, Rép. `2/3/4/5`, `ulvl = 0/1/6/2`), ajoutées dans `Craft.csv`, `Armures items.csv` et `documentation/equipement_etabli_et_armures.md` ; `dpr_data.json` réingéré et `--selftest` validé. Tableau récapitulatif renvoyé à `Organisateur` pour orchestrer `Rédacteur-en-chef` → `Mod-Moteur` → `Distribution`.
