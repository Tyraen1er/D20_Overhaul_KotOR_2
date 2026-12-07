# Handoff — Équilibrage

## Session du 2026-12-07 — Scaling Mines + Refonte Dons secondaires/utilitaires validés et transmis à `Organisateur`

1. **Scaling du DD des Mines** (`k_trp_generic.nss`) : `DD = (15 + Tier) + Niv + mod. INT` (`16..20 + Niv + INT`), bug `DD 15` Aveuglante corrigé, Vigueur initiale sur Gaz, garde-fou explicite de ne pas toucher au bug XP récupération mines. Appliqué (`Craft.csv`, `contrat_mathematique.md`), transmis à `Organisateur`.
2. **Implants à verrou CON** : état des lieux complet réalisé → statu quo conservé dans `choices.md` (`## Projects on hold`).
3. **Refonte des dons secondaires / utilitaires** validée et transmise à `Organisateur` :
   - ***Tir de précision I–III*** (`Niv. 1/8/15`, `+1/+2/+4` dégâts distance, `-2/-4/-6` parade ; R4–R5 supprimés) intégré dans [`tools/dpr_data.json`](../../tools/dpr_data.json) et [`tools/dpr_check.py`](../../tools/dpr_check.py) (`--selftest OK`, Sentinelle 2×Pist `137,8 DPR / 4,72 rds`).
   - **Don QoL hors combat** (ID `196`, fusion *Régén PV + PF* + vitesse `×2` non cumulable, strictement hors combat, `Niv. 4+`, organiques).
   - **3 arbres utilitaires R1–R2 (`Niv. 1 / 10`)** remplaçant 19 vieux dons (*Conditionnement*, *7× Class Skills*, *Prudence / Empathie / Bricoleur*) : *Infiltrateur I–II* (Info/Sécu/Discr + Réf + Cellule déflectrice `10+(3×Niv)/2` cd `60 s`), *Sapeur I–II* (Rép/Vig/Démo + Vig + Grenade tactique `(Niv/2)d4` + `-2` Réf cd `45 s`), *Émissaire I–II* (Pers/Prem.sec + Vol + Injecteur de terrain `+(1+Niv/10)` aux 6 caracs, 0 soin, cd `60 s`).
   - Appliqué dans [`csv/fr/Kotor 2 - rééquilibrage - WIP Feats.csv`](../../csv/fr/Kotor%202%20-%20r%C3%A9%C3%A9quilibrage%20-%20WIP%20Feats.csv), [`documentation/classes_dons_et_pouvoirs.md`](documentation/classes_dons_et_pouvoirs.md), [`documentation/equipement_etabli_et_armures.md`](documentation/equipement_etabli_et_armures.md).
- Projets en réserve dans `choices.md` : Refonte compagnons non-Jedi (Bao-Dur / Mandalore / Hanharr) et Implants à verrou CON.
