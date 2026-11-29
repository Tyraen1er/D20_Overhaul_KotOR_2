# Handoff — Équilibrage

## Session du 2026-11-28/29 — 2 audits, harmonisation craft livrée + 3 nouveaux outils d'audit créés

1. **Rapport Late Game sur les 3 actifs de combat** ([`content/rapport_actifs_combat_late_2026-11-28.md`](content/rapport_actifs_combat_late_2026-11-28.md)) :
   - Rééquilibrage réussi en Bure + Vitesse sur 1M/2M (0–8 %) et synergies contrôle (*Impact* / *Tir Tactique*). Déséquilibres restants : *Déluge* en Armure 1M/2M (`+37–56 %`), *Puissance* en 2A/Double mêlée (`+14–52 %`), pic *Fusil disrupteur ×4 + Bure/Vit3* (`261,1 DPR`, TTK `2,5 rds`).
2. **Audit et harmonisation économique des armes craftables** ([`content/audit_prix_armes_craftables_2026-11-29.md`](content/audit_prix_armes_craftables_2026-11-29.md)) — **terminé** :
   - Grille appliquée dans `csv/fr/Kotor 2 - rééquilibrage - Craft.csv` ; `Mod-Moteur` a corrigé `uti.additional_cost` → `uti.add_cost`, harmonisé les 13 armes de base (et jumeaux `ov1m_*.uti`), vérifié (`192 PASSED, 0 FAILED`) et notifié `Distribution` via `nests/Distribution/inbox.md`.
3. **3 nouveaux outils d'audit d'équilibrage créés et testés** (consignés dans `documentation.md`) :
   - `tools/actives_audit.py` : comparateur 3 actifs × 27 scénarios × phases + sensibilité CA/RD, alertes dominances `> 25 %` et `TTK < 4` rds.
   - `tools/force_audit.py` : simulation pouvoirs de Force (SR, saves, DPR/TTK avec *Éveil de Force*, autonomie PF) face aux familles d'ennemis.
   - `tools/economy_audit.py` : audit Établi (28 armes + courbes upgrades par palier), Laboratoire (médipacs, implants, stims, mines, grenades) et 643 `.uti` d'`Override/` (détection `AddCost > 1,5× Cost` et outliers).
4. **Rapport transmis à `Organisateur` & périmètre officialisé** : `Organisateur` valide le maintien dans `Equilibrage` (pas de 9e nid) et a actualisé son inventaire `tools/`. Avec accord utilisateur, `intent.md` (`Working rules`) a été mis à jour pour inclure `actives_audit.py`, `force_audit.py` et `economy_audit.py`.
5. **Avis game design (« scanner d'ennemis ») & renommage des 3 Spé Carac (Étape 2/4)** :
   - Avis remis à `Retours-Utilisateurs` : recommandation d'un pouvoir gratuit HUD (`0 PF`, toutes armures/compagnons) avec sélection tactique chiffrée (PV, CA, catégorie d'armure, RD/résistances/esquive, SR, Vig/Réf/Vol, immunités clés).
   - Renommage appliqué dans `documentation/classes_dons_et_pouvoirs.md`, `documentation/contrat_mathematique.md`, `tools/dpr_data.json` (labels + alias FR/EN + compatibilité anciens alias), `tools/dpr_check.py` et `tools/dpr_review.py` : *Résilience Zabrak* (`CON`), *Sérénité Ithorienne* (`SAG`), *Grâce twi'lek* (`CHA`). `tools/dpr_check.py --selftest` + `dpr_review.py --phase late` validés.
