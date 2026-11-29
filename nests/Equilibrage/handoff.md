# Handoff — Équilibrage

## Session du 2026-11-28/29 — 2 audits + harmonisation des prix des armes craftables livrée par `Mod-Moteur`

1. **Rapport Late Game sur les 3 actifs de combat** ([`content/rapport_actifs_combat_late_2026-11-28.md`](content/rapport_actifs_combat_late_2026-11-28.md)) :
   - Rééquilibrage réussi en Bure + Vitesse sur 1M/2M (écart 0–8 %) et sur les synergies contrôle de Coup critique (*Impact* / *Tir Tactique*).
   - Déséquilibres restants : *Déluge* en Armure 1M/2M (`+37–56 %`), *Attaque en puissance* en 2A/Double mêlée (`+14–52 %`, `+80 %` Consulaire), pic *Fusil disrupteur 2M + Tir Assassin III + Coup critique III + Bure/Vit3* (`261,1 DPR`, TTK `2,5 rds`). Aucun changement engagé sur ce sujet.
2. **Audit et harmonisation économique des armes craftables** ([`content/audit_prix_armes_craftables_2026-11-29.md`](content/audit_prix_armes_craftables_2026-11-29.md)) — **terminé côté `Equilibrage` & `Mod-Moteur`** :
   - Grille appliquée dans `csv/fr/Kotor 2 - rééquilibrage - Craft.csv` et consignée dans `documentation/equipement_etabli_et_armures.md`.
   - `Mod-Moteur` a corrigé `uti.additional_cost` → `uti.add_cost` (`ov_gam_adapt.uti` `0/0`, `w_melee_ww_base` `150/150`, `w_brifle_hr_base` `200/200`), harmonisé les 13 armes de base (y compris leurs jumeaux `ov1m_*.uti`), régénéré `mods/overhaul/Override/`, ajouté 3 contrôles à `verify_overhaul.py` (`192 PASSED, 0 FAILED`) et notifié `Distribution` via `nests/Distribution/inbox.md` pour l'empaquetage de la prochaine version.
