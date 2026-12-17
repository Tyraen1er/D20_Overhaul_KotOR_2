# Rapport — Compagnons D20-Overhaul : efficacité Early / Mid / Late (avec retard de niveau)

> Généré le 2026-12-11 par `tools/rapports_inbox.py`. Compagnons avec **les stats `.utc` du document `spec_dons_compagnons_organiques.md`** (§1) mais **sans aucun de ses dons** (séries exclusives et dons innés ignorés). Droïdes : stats de la refonte droïdes déjà validée.

## 0. Méthode & hypothèses

- **Ennemis** : calés sur le niveau de l'**Exilé** (`autobalance.2da` ; `Ov_RefreshPassives` lit `GetHitDice(GetFirstPC())`). Boss étalons de `tools/dpr_data.json` : Early Niv. 8 (120 PV, CA 20, RD 2) · Mid Niv. 16 (400 PV, CA 29, RD 5) · Late Niv. 26 (650 PV, CA 44, RD 8).
- **Retard de niveau** : compagnons à `100%` de l'XP de l'Exilé depuis son niveau `4` (courbe d20 `500·L·(L−1)`) → niveaux compagnon Early **8** (Exilé 8) / Mid **16** (Exilé 16) / Late **26** (Exilé 26). Le taux de 80 % vient de l'inbox ; le niveau d'arrivée est une hypothèse.
- **Dons du document `spec_dons_compagnons_organiques.md`** : **ignorés** (aucune série exclusive, aucun don inné Bao-Dur / Mandalore / Servante).
- **Builds** : les 39 builds de `content/companion_builds.json` (Mono, Multi précoce `6/20`, Multi tardif `17/9`), moteur `dpr_check.py`, sans Cristal personnel de l'Exilé, équipement optimal limité par le niveau du compagnon. Les listes de dons sont celles calibrées pour le Niv. 26 : le simulateur ne retire pas les dons en surplus à plus bas niveau (DPR légèrement optimiste).
- `*` : inclut la sournoise à 40 % d'uptime (Atton, HK-47). **Droïdes** : seul le DPR de l'arme est mesuré ; leur valeur réelle (capacités, auras) n'est pas simulée.
- **Référence Exilé** (`dpr_review.run_matrix`, moyenne des builds de la matrice) : Early **27.5** DPR (max 39.7, TTL moy. 9.3r) · Mid **52.8** DPR (max 76.9, TTL moy. 5.6r) · Late **60.1** DPR (max 96.0, TTL moy. 7.7r).

## Early — Exilé Niv. 8 / compagnons Niv. 8

| Compagnon | Build | Split | Niv. | Archétype | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc. | TTL×DPR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Atton Rand | `atton_mono_gunslinger` | `SCD7` | 7 | ASS/DPS-D | +6 (35%) | **19.2*** (70%) | 6.3r | 24 | 99 | 4.8r | 4.4r | 0.77× |
| Atton Rand | `atton_mono_sniper_gand` | `SCD7` | 7 | ASS/CC | +8 (45%) | **15.2*** (55%) | 7.9r | 20 | 99 | 3.7r | 3.0r | 0.46× |
| Atton Rand | `atton_late_multi_tire_premier` | `SCD7` | 7 | DPS-D/ASS | +7 (40%) | **19.3*** (70%) | 6.2r | 26 | 99 | 5.5r | 5.3r | 0.89× |
| Atton Rand | `atton_multi_jedi_gunslinger` | `SCD7` | 7 | DPS-D/ASS | +7 (40%) | **20.2*** (73%) | 5.9r | 26 | 99 | 6.4r | 6.5r | 1.08× |
| Atton Rand | `atton_multi_shadow_saber` | `SCD7` | 7 | ASS/DPS-M | +10 (55%) | **25.7*** (94%) | 4.7r | 24 | 99 | 4.8r | 4.4r | 1.03× |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | `TEC7` | 7 | TANK/BRU | +12 (65%) | **11.2** (41%) | 10.7r | 19 | 120 | 6.0r | 5.1r | 0.56× |
| Bao-Dur | `baodur_mono_sapeur_gand` | `TEC7` | 7 | CC/SUP | +10 (55%) | **4.4** (16%) | 27.3r | 18 | 120 | 5.5r | 4.2r | 0.20× |
| Bao-Dur | `baodur_late_multi_veteran` | `TEC7` | 7 | TANK/BRU | +10 (55%) | **32.5** (118%) | 3.7r | 17 | 120 | 7.4r | 6.4r | 2.01× |
| Bao-Dur | `baodur_multi_juggernaut_saber` | `TEC6/JGD1` | 7 | TANK/BRU | +10 (55%) | **32.5** (118%) | 3.7r | 23 | 131 | 11.9r | 17.4r | 3.21× |
| Bao-Dur | `baodur_multi_tactical_monk` | `TEC6/JGD1` | 7 | BRU/CC | +15 (80%) | **15.0** (55%) | 8.0r | 21 | 131 | 8.1r | 8.9r | 1.01× |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | `SOL7` | 7 | BRU/CC | +14 (75%) | **16.8** (61%) | 7.1r | 12 | 148 | 6.0r | 4.3r | 0.84× |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | `SOL7` | 7 | TANK/DPS-M | +12 (65%) | **14.7** (54%) | 8.2r | 23 | 148 | 15.8r | 30.0r | 1.94× |
| La Servante (Brianna) | `handmaiden_late_multi_yusanis` | `SOL7` | 7 | BRU/CC | +14 (75%) | **16.8** (61%) | 7.1r | 14 | 148 | 7.1r | 5.6r | 0.99× |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | `SOL6/JGD1` | 7 | DPS-M/BRU | +12 (65%) | **29.6** (108%) | 4.1r | 22 | 148 | 8.9r | 9.1r | 2.20× |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | `SOL6/JGD1` | 7 | TANK/SUP | +15 (80%) | **25.9** (94%) | 4.6r | 25 | 148 | 17.9r | 35.4r | 3.87× |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | `SOL7` | 7 | TANK/DPS-M | +12 (65%) | **14.7** (54%) | 8.2r | 21 | 155 | 12.6r | 17.8r | 1.54× |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | `SOL7` | 7 | TANK/SUP | +12 (65%) | **14.7** (54%) | 8.2r | 21 | 155 | 12.6r | 17.8r | 1.54× |
| Le Disciple (Mical) | `disciple_late_multi_archiviste` | `SOL7` | 7 | SUP/TANK | +11 (60%) | **7.4** (27%) | 16.2r | 19 | 162 | 18.9r | 52.9r | 1.17× |
| Le Disciple (Mical) | `disciple_multi_force_controller` | `SOL6/JCN1` | 7 | CC/SUP | +13 (70%) | **10.2** (37%) | 11.8r | 14 | 151 | 6.1r | 4.4r | 0.52× |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | `SOL6/JCN1` | 7 | SUP/TANK | +11 (60%) | **7.4** (27%) | 16.2r | 23 | 158 | 20.7r | 67.5r | 1.27× |
| Mira | `mira_mono_rocket_gand` | `SCT7` | 7 | CC/SUP | +9 (50%) | **9.4** (34%) | 12.8r | 23 | 113 | 5.2r | 4.6r | 0.41× |
| Mira | `mira_mono_sharpshooter` | `SCT7` | 7 | DPS-D/ASS | +14 (75%) | **24.1** (88%) | 5.0r | 18 | 113 | 5.7r | 4.5r | 1.14× |
| Mira | `mira_late_multi_mandalorienne` | `SCT7` | 7 | DPS-D/ASS | +7 (40%) | **15.7** (57%) | 7.6r | 24 | 113 | 5.5r | 5.0r | 0.72× |
| Mira | `mira_multi_jedi_gunslinger` | `SCT6/JSN1` | 7 | DPS-D/CC | +6 (35%) | **12.0** (44%) | 10.0r | 27 | 113 | 7.9r | 8.3r | 0.79× |
| Mira | `mira_multi_echani_sentinel` | `SCT6/JSN1` | 7 | DPS-M/ASS | +10 (55%) | **16.5** (60%) | 7.3r | 26 | 113 | 6.3r | 6.0r | 0.87× |
| Kreia | `kreia_mono_force_sage` | `JCN7` | 7 | CC/SUP | +13 (70%) | **5.2** (19%) | 23.1r | 18 | 113 | 4.6r | 3.5r | 0.20× |
| Kreia | `kreia_mono_bond_support` | `JCN7` | 7 | SUP/CC | +14 (75%) | **8.1** (29%) | 14.8r | 18 | 99 | 4.0r | 3.1r | 0.27× |
| Visas Marr | `visas_mono_sith_assassin` | `JSN7` | 7 | DPS-M/ASS | +11 (60%) | **19.7** (72%) | 6.1r | 27 | 113 | 7.9r | 8.3r | 1.29× |
| Visas Marr | `visas_mono_tactical_duelist` | `JSN7` | 7 | BRU/CC | +16 (85%) | **14.7** (54%) | 8.2r | 22 | 113 | 7.4r | 8.2r | 0.90× |
| Mandalore | `mandalore_mono_heavy_gunner` | `SOL7` | 7 | TANK/DPS-D | +7 (40%) | **17.6** (64%) | 6.8r | 20 | 162 | 35.6r | 162.0r | 5.22× |
| Mandalore | `mandalore_mono_melee_juggernaut` | `SOL7` | 7 | TANK/SUP | +13 (70%) | **17.8** (65%) | 6.7r | 22 | 162 | 21.0r | 39.3r | 3.12× |
| Hanharr | `hanharr_mono_berserker_2h` | `SCT7` | 7 | BRU/DPS-M | +16 (85%) | **31.0** (113%) | 3.9r | 13 | 169 | 6.8r | 4.9r | 1.77× |
| Hanharr | `hanharr_mono_zabrak_bruiser` | `SCT7` | 7 | ASS/CC | +13 (70%) | **24.4** (89%) | 4.9r | 15 | 176 | 11.6r | 11.6r | 2.35× |
| T3-M4 | `t3m4_mono_tactical_support` | `DRX7` | 7 | SKM/SUP | +16 (85%) | **12.6** (46%) | 9.5r | 22 | 134 | 9.0r | 10.8r | 0.95× |
| T3-M4 | `t3m4_mono_turret_controller` | `DRX7` | 7 | CC/DPS-D | +10 (55%) | **11.6** (42%) | 10.3r | 25 | 134 | 9.4r | 10.3r | 0.91× |
| G0-T0 | `g0t0_mono_aegis_controller` | `DRX7` | 7 | SUP/CC | +16 (85%) | **12.6** (46%) | 9.5r | 21 | 141 | 6.1r | 5.6r | 0.64× |
| G0-T0 | `g0t0_mono_saboteur_gunner` | `DRX7` | 7 | CC/DPS-D | +6 (35%) | **7.0** (25%) | 17.1r | 28 | 141 | 12.4r | 14.9r | 0.72× |
| HK-47 | `hk47_mono_crit_assassin` | `DRC7` | 7 | ASS/DPS-D | +16 (85%) | **32.0*** (116%) | 3.8r | 18 | 162 | 9.0r | 7.6r | 2.39× |
| HK-47 | `hk47_mono_heavy_repeater` | `DRC7` | 7 | DPS-D/BRU | +14 (75%) | **23.4*** (85%) | 5.1r | 22 | 162 | 10.9r | 13.0r | 2.13× |

## Mid — Exilé Niv. 16 / compagnons Niv. 16

| Compagnon | Build | Split | Niv. | Archétype | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc. | TTL×DPR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Atton Rand | `atton_mono_gunslinger` | `SCD14` | 14 | ASS/DPS-D | +19 (55%) | **35.0*** (66%) | 11.4r | 31 | 148 | 2.7r | 3.3r | 0.24× |
| Atton Rand | `atton_mono_sniper_gand` | `SCD14` | 14 | ASS/CC | +21 (65%) | **39.3*** (75%) | 10.2r | 28 | 148 | 2.3r | 2.4r | 0.23× |
| Atton Rand | `atton_late_multi_tire_premier` | `SCD14` | 14 | DPS-D/ASS | +20 (60%) | **50.8*** (96%) | 7.9r | 34 | 148 | 3.7r | 4.8r | 0.46× |
| Atton Rand | `atton_multi_jedi_gunslinger` | `SCD7/JSN7` | 14 | DPS-D/ASS | +20 (60%) | **54.6*** (103%) | 7.3r | 36 | 162 | 5.6r | 9.0r | 0.77× |
| Atton Rand | `atton_multi_shadow_saber` | `SCD11/JSN3` | 14 | ASS/DPS-M | +25 (85%) | **81.5*** (154%) | 4.9r | 34 | 154 | 3.4r | 4.5r | 0.69× |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | `TEC14` | 14 | TANK/BRU | +25 (85%) | **21.8** (41%) | 18.3r | 22 | 201 | 4.5r | 4.4r | 0.25× |
| Bao-Dur | `baodur_mono_sapeur_gand` | `TEC14` | 14 | CC/SUP | +29 (95%) | **22.4** (42%) | 17.9r | 20 | 176 | 3.5r | 3.2r | 0.20× |
| Bao-Dur | `baodur_late_multi_veteran` | `TEC14` | 14 | TANK/BRU | +24 (80%) | **65.6** (124%) | 6.1r | 21 | 201 | 5.9r | 7.6r | 0.96× |
| Bao-Dur | `baodur_multi_juggernaut_saber` | `TEC6/JGD8` | 14 | TANK/BRU | +25 (85%) | **71.6** (136%) | 5.6r | 26 | 236 | 7.7r | 11.0r | 1.38× |
| Bao-Dur | `baodur_multi_tactical_monk` | `TEC6/JGD8` | 14 | BRU/CC | +30 (95%) | **26.1** (49%) | 15.3r | 27 | 247 | 7.4r | 10.4r | 0.48× |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | `SOL14` | 14 | BRU/CC | +28 (95%) | **40.4** (77%) | 9.9r | 19 | 260 | 4.3r | 3.6r | 0.43× |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | `SOL14` | 14 | TANK/DPS-M | +26 (90%) | **36.2** (69%) | 11.0r | 23 | 274 | 11.2r | 21.0r | 1.01× |
| La Servante (Brianna) | `handmaiden_late_multi_yusanis` | `SOL14` | 14 | BRU/CC | +28 (95%) | **60.6** (115%) | 6.6r | 23 | 260 | 5.4r | 5.0r | 0.81× |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | `SOL6/JGD8` | 14 | DPS-M/BRU | +27 (95%) | **83.7** (159%) | 4.8r | 32 | 260 | 7.7r | 11.6r | 1.62× |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | `SOL6/JGD8` | 14 | TANK/SUP | +33 (95%) | **49.4** (94%) | 8.1r | 28 | 274 | 11.0r | 24.9r | 1.36× |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | `SOL14` | 14 | TANK/DPS-M | +27 (95%) | **41.0** (78%) | 9.8r | 21 | 260 | 8.6r | 11.5r | 0.88× |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | `SOL14` | 14 | TANK/SUP | +22 (70%) | **19.7** (37%) | 20.3r | 22 | 260 | 8.6r | 11.5r | 0.42× |
| Le Disciple (Mical) | `disciple_late_multi_archiviste` | `SOL14` | 14 | SUP/TANK | +22 (70%) | **9.2** (17%) | 43.5r | 22 | 355 | 20.8r | infr | 0.48× |
| Le Disciple (Mical) | `disciple_multi_force_controller` | `SOL6/JCN8` | 14 | CC/SUP | +25 (85%) | **14.8** (28%) | 27.0r | 18 | 214 | 3.3r | 3.0r | 0.12× |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | `SOL6/JCN8` | 14 | SUP/TANK | +22 (70%) | **9.2** (17%) | 43.5r | 28 | 323 | 18.9r | infr | 0.43× |
| Mira | `mira_mono_rocket_gand` | `SCT14` | 14 | CC/SUP | +24 (80%) | **17.8** (34%) | 22.5r | 27 | 190 | 3.7r | 3.7r | 0.16× |
| Mira | `mira_mono_sharpshooter` | `SCT14` | 14 | DPS-D/ASS | +26 (90%) | **35.9** (68%) | 11.1r | 23 | 201 | 4.4r | 4.4r | 0.40× |
| Mira | `mira_late_multi_mandalorienne` | `SCT14` | 14 | DPS-D/ASS | +20 (60%) | **44.5** (84%) | 9.0r | 30 | 176 | 3.4r | 4.1r | 0.38× |
| Mira | `mira_multi_jedi_gunslinger` | `SCT6/JSN8` | 14 | DPS-D/CC | +21 (65%) | **46.3** (88%) | 8.6r | 33 | 190 | 5.3r | 7.6r | 0.62× |
| Mira | `mira_multi_echani_sentinel` | `SCT6/JSN8` | 14 | DPS-M/ASS | +26 (90%) | **56.1** (106%) | 7.1r | 36 | 176 | 5.0r | 7.2r | 0.70× |
| Kreia | `kreia_mono_force_sage` | `JCN14` | 14 | CC/SUP | +28 (95%) | **18.2** (34%) | 22.0r | 24 | 190 | 2.9r | 2.7r | 0.13× |
| Kreia | `kreia_mono_bond_support` | `JCN14` | 14 | SUP/CC | +28 (95%) | **26.4** (50%) | 15.2r | 24 | 148 | 2.5r | 2.4r | 0.16× |
| Visas Marr | `visas_mono_sith_assassin` | `JSN14` | 14 | DPS-M/ASS | +27 (95%) | **63.2** (120%) | 6.3r | 37 | 176 | 6.6r | 11.1r | 1.04× |
| Visas Marr | `visas_mono_tactical_duelist` | `JSN14` | 14 | BRU/CC | +29 (95%) | **19.1** (36%) | 20.9r | 27 | 201 | 5.9r | 8.4r | 0.28× |
| Mandalore | `mandalore_mono_heavy_gunner` | `SOL14` | 14 | TANK/DPS-D | +17 (45%) | **21.0** (40%) | 19.0r | 21 | 288 | 13.8r | 31.8r | 0.72× |
| Mandalore | `mandalore_mono_melee_juggernaut` | `SOL14` | 14 | TANK/SUP | +28 (95%) | **43.9** (83%) | 9.1r | 22 | 274 | 10.6r | 14.8r | 1.16× |
| Hanharr | `hanharr_mono_berserker_2h` | `SCT14` | 14 | BRU/DPS-M | +31 (95%) | **53.6** (102%) | 7.5r | 15 | 274 | 4.2r | 3.8r | 0.56× |
| Hanharr | `hanharr_mono_zabrak_bruiser` | `SCT14` | 14 | ASS/CC | +28 (95%) | **44.5** (84%) | 9.0r | 19 | 302 | 6.6r | 6.4r | 0.73× |
| T3-M4 | `t3m4_mono_tactical_support` | `DRX14` | 14 | SKM/SUP | +28 (95%) | **10.2** (19%) | 39.2r | 24 | 246 | 5.7r | 6.1r | 0.15× |
| T3-M4 | `t3m4_mono_turret_controller` | `DRX14` | 14 | CC/DPS-D | +22 (70%) | **12.5** (24%) | 32.0r | 29 | 246 | 5.4r | 6.8r | 0.17× |
| G0-T0 | `g0t0_mono_aegis_controller` | `DRX14` | 14 | SUP/CC | +28 (95%) | **10.2** (19%) | 39.2r | 24 | 260 | 4.5r | 4.1r | 0.11× |
| G0-T0 | `g0t0_mono_saboteur_gunner` | `DRX14` | 14 | CC/DPS-D | +18 (50%) | **7.9** (15%) | 50.6r | 32 | 260 | 6.4r | 9.0r | 0.13× |
| HK-47 | `hk47_mono_crit_assassin` | `DRC14` | 14 | ASS/DPS-D | +29 (95%) | **46.9*** (89%) | 8.5r | 21 | 302 | 6.6r | 6.6r | 0.78× |
| HK-47 | `hk47_mono_heavy_repeater` | `DRC14` | 14 | DPS-D/BRU | +28 (95%) | **36.1*** (68%) | 11.1r | 24 | 302 | 6.9r | 7.5r | 0.63× |

## Late — Exilé Niv. 26 / compagnons Niv. 26

| Compagnon | Build | Split | Niv. | Archétype | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc. | TTL×DPR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Atton Rand | `atton_mono_gunslinger` | `SCD23` | 23 | ASS/DPS-D | +33 (50%) | **43.7*** (73%) | 14.9r | 37 | 261 | 3.0r | 2.8r | 0.20× |
| Atton Rand | `atton_mono_sniper_gand` | `SCD23` | 23 | ASS/CC | +35 (60%) | **49.8*** (83%) | 13.1r | 33 | 261 | 2.7r | 2.2r | 0.21× |
| Atton Rand | `atton_late_multi_tire_premier` | `SCD17/JSN6` | 23 | DPS-D/ASS | +34 (55%) | **71.5*** (119%) | 9.1r | 44 | 273 | 4.2r | 5.9r | 0.46× |
| Atton Rand | `atton_multi_jedi_gunslinger` | `SCD7/JSN16` | 23 | DPS-D/ASS | +34 (55%) | **69.9*** (116%) | 9.3r | 44 | 293 | 5.5r | 8.9r | 0.59× |
| Atton Rand | `atton_multi_shadow_saber` | `SCD11/JSN12` | 23 | ASS/DPS-M | +40 (85%) | **90.2*** (150%) | 7.2r | 41 | 285 | 3.3r | 4.1r | 0.45× |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | `TEC23` | 23 | TANK/BRU | +37 (70%) | **20.6** (34%) | 31.6r | 24 | 357 | 5.6r | 5.3r | 0.18× |
| Bao-Dur | `baodur_mono_sapeur_gand` | `TEC23` | 23 | CC/SUP | +41 (90%) | **24.5** (41%) | 26.5r | 20 | 307 | 4.4r | 3.9r | 0.17× |
| Bao-Dur | `baodur_late_multi_veteran` | `TEC17/JGD6` | 23 | TANK/BRU | +38 (75%) | **62.6** (104%) | 10.4r | 34 | 431 | 9.5r | 15.9r | 0.91× |
| Bao-Dur | `baodur_multi_juggernaut_saber` | `TEC6/JGD17` | 23 | TANK/BRU | +39 (80%) | **68.5** (114%) | 9.5r | 33 | 421 | 10.6r | 17.4r | 1.11× |
| Bao-Dur | `baodur_multi_tactical_monk` | `TEC6/JGD17` | 23 | BRU/CC | +40 (85%) | **21.8** (36%) | 29.8r | 39 | 498 | 11.4r | 25.0r | 0.38× |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | `SOL23` | 23 | BRU/CC | +40 (85%) | **42.9** (71%) | 15.2r | 20 | 445 | 4.5r | 3.4r | 0.30× |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | `SOL23` | 23 | TANK/DPS-M | +39 (80%) | **36.6** (61%) | 17.8r | 26 | 468 | 13.9r | 36.5r | 0.78× |
| La Servante (Brianna) | `handmaiden_late_multi_yusanis` | `SOL17/JGD6` | 23 | BRU/CC | +40 (85%) | **64.4** (107%) | 10.1r | 34 | 445 | 5.6r | 4.6r | 0.55× |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | `SOL6/JGD17` | 23 | DPS-M/BRU | +42 (95%) | **96.0** (160%) | 6.8r | 39 | 445 | 8.0r | 10.7r | 1.18× |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | `SOL6/JGD17` | 23 | TANK/SUP | +47 (95%) | **54.3** (90%) | 12.0r | 35 | 468 | 13.7r | 38.5r | 1.14× |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | `SOL23` | 23 | TANK/DPS-M | +40 (85%) | **41.4** (69%) | 15.7r | 24 | 445 | 11.3r | 18.4r | 0.72× |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | `SOL23` | 23 | TANK/SUP | +33 (50%) | **13.3** (22%) | 48.9r | 32 | 445 | 11.3r | 18.4r | 0.23× |
| Le Disciple (Mical) | `disciple_late_multi_archiviste` | `SOL17/JCN6` | 23 | SUP/TANK | +34 (55%) | **6.5** (11%) | 100.0r | 35 | 659 | 23.1r | infr | 0.23× |
| Le Disciple (Mical) | `disciple_multi_force_controller` | `SOL6/JCN17` | 23 | CC/SUP | +36 (65%) | **9.3** (15%) | 69.9r | 28 | 354 | 3.3r | 2.7r | 0.05× |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | `SOL6/JCN17` | 23 | SUP/TANK | +34 (55%) | **6.5** (11%) | 100.0r | 35 | 615 | 21.6r | infr | 0.22× |
| Mira | `mira_mono_rocket_gand` | `SCT23` | 23 | CC/SUP | +36 (65%) | **22.3** (37%) | 29.1r | 27 | 330 | 4.3r | 3.4r | 0.15× |
| Mira | `mira_mono_sharpshooter` | `SCT23` | 23 | DPS-D/ASS | +39 (80%) | **48.6** (81%) | 13.4r | 25 | 407 | 6.5r | 6.6r | 0.49× |
| Mira | `mira_late_multi_mandalorienne` | `SCT17/JSN6` | 23 | DPS-D/ASS | +34 (55%) | **57.6** (96%) | 11.3r | 44 | 307 | 4.7r | 6.7r | 0.42× |
| Mira | `mira_multi_jedi_gunslinger` | `SCT6/JSN17` | 23 | DPS-D/CC | +33 (50%) | **48.0** (80%) | 13.5r | 37 | 330 | 5.2r | 5.6r | 0.38× |
| Mira | `mira_multi_echani_sentinel` | `SCT6/JSN17` | 23 | DPS-M/ASS | +41 (90%) | **65.3** (109%) | 10.0r | 43 | 307 | 4.4r | 6.0r | 0.44× |
| Kreia | `kreia_mono_force_sage` | `JCN23` | 23 | CC/SUP | +40 (85%) | **22.5** (37%) | 28.9r | 36 | 330 | 3.0r | 2.8r | 0.11× |
| Kreia | `kreia_mono_bond_support` | `JCN23` | 23 | SUP/CC | +39 (80%) | **24.8** (41%) | 26.2r | 29 | 261 | 2.7r | 2.4r | 0.10× |
| Visas Marr | `visas_mono_sith_assassin` | `JSN23` | 23 | DPS-M/ASS | +42 (95%) | **72.9** (121%) | 8.9r | 45 | 307 | 6.5r | 11.2r | 0.73× |
| Visas Marr | `visas_mono_tactical_duelist` | `JSN23` | 23 | BRU/CC | +41 (90%) | **16.3** (27%) | 39.9r | 41 | 407 | 8.9r | 23.8r | 0.22× |
| Mandalore | `mandalore_mono_heavy_gunner` | `SOL23` | 23 | TANK/DPS-D | +28 (25%) | **15.0** (25%) | 43.3r | 24 | 491 | 16.3r | 55.6r | 0.38× |
| Mandalore | `mandalore_mono_melee_juggernaut` | `SOL23` | 23 | TANK/SUP | +41 (90%) | **46.5** (77%) | 14.0r | 25 | 468 | 13.5r | 23.1r | 0.97× |
| Hanharr | `hanharr_mono_berserker_2h` | `SCT23` | 23 | BRU/DPS-M | +43 (95%) | **53.7** (89%) | 12.1r | 16 | 468 | 4.3r | 3.6r | 0.36× |
| Hanharr | `hanharr_mono_zabrak_bruiser` | `SCT23` | 23 | ASS/CC | +40 (85%) | **40.4** (67%) | 16.1r | 20 | 514 | 5.9r | 5.0r | 0.37× |
| T3-M4 | `t3m4_mono_tactical_support` | `DRX23` | 23 | SKM/SUP | +39 (80%) | **6.2** (10%) | 104.8r | 26 | 422 | 6.6r | 6.7r | 0.06× |
| T3-M4 | `t3m4_mono_turret_controller` | `DRX23` | 23 | CC/DPS-D | +33 (50%) | **8.9** (15%) | 73.0r | 30 | 422 | 6.4r | 6.3r | 0.09× |
| G0-T0 | `g0t0_mono_aegis_controller` | `DRX23` | 23 | SUP/CC | +39 (80%) | **6.2** (10%) | 104.8r | 27 | 445 | 5.0r | 4.1r | 0.05× |
| G0-T0 | `g0t0_mono_saboteur_gunner` | `DRX23` | 23 | CC/DPS-D | +29 (30%) | **4.9** (8%) | 132.7r | 33 | 445 | 6.8r | 6.6r | 0.05× |
| HK-47 | `hk47_mono_crit_assassin` | `DRC23` | 23 | ASS/DPS-D | +42 (95%) | **75.1*** (125%) | 8.7r | 22 | 514 | 7.8r | 7.7r | 0.91× |
| HK-47 | `hk47_mono_heavy_repeater` | `DRC23` | 23 | DPS-D/BRU | +41 (90%) | **47.5*** (79%) | 13.7r | 26 | 514 | 7.8r | 8.2r | 0.57× |

## Synthèse par compagnon (meilleurs builds par phase)

| Compagnon | Early : max DPR (%Ex) · max TTL | Mid : max DPR (%Ex) · max TTL | Late : max DPR (%Ex) · max TTL | Late : meilleur TTL×DPR |
| :--- | :---: | :---: | :---: | :---: |
| Atton Rand | 26 (94%) · 6.4r | 81 (154%) · 5.6r | 90 (150%) · 5.5r | 0.59× |
| Bao-Dur | 32 (118%) · 11.9r | 72 (136%) · 7.7r | 68 (114%) · 11.4r | 1.11× |
| La Servante (Brianna) | 30 (108%) · 17.9r | 84 (159%) · 11.2r | 96 (160%) · 13.9r | 1.18× |
| Le Disciple (Mical) | 15 (54%) · 20.7r | 41 (78%) · 20.8r | 41 (69%) · 23.1r | 0.72× |
| Mira | 24 (88%) · 7.9r | 56 (106%) · 5.3r | 65 (109%) · 6.5r | 0.49× |
| Kreia | 8 (29%) · 4.6r | 26 (50%) · 2.9r | 25 (41%) · 3.0r | 0.11× |
| Visas Marr | 20 (72%) · 7.9r | 63 (120%) · 6.6r | 73 (121%) · 8.9r | 0.73× |
| Mandalore | 18 (65%) · 35.6r | 44 (83%) · 13.8r | 46 (77%) · 16.3r | 0.97× |
| Hanharr | 31 (113%) · 11.6r | 54 (102%) · 6.6r | 54 (89%) · 5.9r | 0.37× |
| T3-M4 | 13 (46%) · 9.4r | 12 (24%) · 5.7r | 9 (15%) · 6.6r | 0.09× |
| G0-T0 | 13 (46%) · 12.4r | 10 (19%) · 6.4r | 6 (10%) · 6.8r | 0.05× |
| HK-47 | 32 (116%) · 10.9r | 47 (89%) · 6.9r | 75 (125%) · 7.8r | 0.91× |

## Effet du retard de niveau (80 % d'XP) sur la moyenne des 39 builds

| Phase | Niveau compagnon | DPR moyen (sans → avec retard) | TTL boss moyen (sans → avec retard) |
| :--- | :---: | :---: | :---: |
| Early | 8 → 8 | 19.3 → 17.1 (-11%) | 11.0 → 9.7 (-12%) |
| Mid | 16 → 16 | 44.5 → 37.1 (-17%) | 7.5 → 6.6 (-12%) |
| Late | 26 → 26 | 46.9 → 40.4 (-14%) | 8.7 → 7.8 (-11%) |

## Écart avec les compagnons vanilla (meilleur DPR par compagnon, avec retard)

| Compagnon | Early vanilla → D20 | Mid vanilla → D20 | Late vanilla → D20 |
| :--- | :---: | :---: | :---: |
| Atton Rand | 27.2 → 25.7 (-1.5) | 90.0 → 81.5 (-8.6) | 99.2 → 90.2 (-9.1) |
| Bao-Dur | 32.5 → 32.5 (+0.0) | 71.6 → 71.6 (+0.0) | 68.5 → 68.5 (+0.0) |
| La Servante (Brianna) | 29.6 → 29.6 (+0.0) | 83.7 → 83.7 (+0.0) | 96.0 → 96.0 (+0.0) |
| Le Disciple (Mical) | 14.7 → 14.7 (+0.0) | 41.0 → 41.0 (+0.0) | 41.4 → 41.4 (+0.0) |
| Mira | 24.1 → 24.1 (+0.0) | 63.2 → 56.1 (-7.1) | 65.3 → 65.3 (+0.0) |
| Kreia | 10.1 → 8.1 (-2.0) | 30.2 → 26.4 (-3.8) | 31.5 → 24.8 (-6.7) |
| Visas Marr | 19.7 → 19.7 (+0.0) | 67.8 → 63.2 (-4.6) | 72.9 → 72.9 (+0.0) |
| Mandalore | 21.3 → 17.8 (-3.5) | 41.0 → 43.9 (+2.9) | 41.4 → 46.5 (+5.1) |
| Hanharr | 31.0 → 31.0 (+0.0) | 53.6 → 53.6 (+0.0) | 53.7 → 53.7 (+0.0) |
| T3-M4 | 12.6 → 12.6 (+0.0) | 12.5 → 12.5 (+0.0) | 8.9 → 8.9 (+0.0) |
| G0-T0 | 18.6 → 12.6 (-6.0) | 14.5 → 10.2 (-4.3) | 11.0 → 6.2 (-4.8) |
| HK-47 | 32.0 → 32.0 (+0.0) | 46.9 → 46.9 (+0.0) | 75.1 → 75.1 (+0.0) |

## Analyse

**Early** (Exilé réf. 27.5 DPR / 9.3r)
- Plus fort DPR : `baodur_late_multi_veteran` 32 (118%) · `baodur_multi_juggernaut_saber` 32 (118%) · `hk47_mono_crit_assassin` 32 (116%).
- Plus durables : `mandalore_mono_heavy_gunner` 35.6r · `mandalore_mono_melee_juggernaut` 21.0r · `disciple_multi_armored_cleric` 20.7r.
- DPR correct mais fragiles (TTL < 5 r) : `atton_mono_sniper_gand` 15 DPR / 3.7r · `atton_mono_gunslinger` 19 DPR / 4.8r · `atton_multi_shadow_saber` 26 DPR / 4.8r.
- Builds au-dessus du plafond DPR de la matrice Exilé (40) : aucun.
- Builds de combat sous 45 % du DPR Exilé : 2/28.

**Mid** (Exilé réf. 52.8 DPR / 5.6r)
- Plus fort DPR : `handmaiden_multi_jedi_blademaster` 84 (159%) · `atton_multi_shadow_saber` 81 (154%) · `baodur_multi_juggernaut_saber` 72 (136%).
- Plus durables : `disciple_late_multi_archiviste` 20.8r · `disciple_multi_armored_cleric` 18.9r · `mandalore_mono_heavy_gunner` 13.8r.
- DPR correct mais fragiles (TTL < 5 r) : `atton_mono_sniper_gand` 39 DPR / 2.3r · `kreia_mono_bond_support` 26 DPR / 2.5r · `atton_mono_gunslinger` 35 DPR / 2.7r.
- Builds au-dessus du plafond DPR de la matrice Exilé (77) : `atton_multi_shadow_saber` 81 · `handmaiden_multi_jedi_blademaster` 84.
- Builds de combat sous 45 % du DPR Exilé : 4/28.

**Late** (Exilé réf. 60.1 DPR / 7.7r)
- Plus fort DPR : `handmaiden_multi_jedi_blademaster` 96 (160%) · `atton_multi_shadow_saber` 90 (150%) · `hk47_mono_crit_assassin` 75 (125%).
- Plus durables : `disciple_late_multi_archiviste` 23.1r · `disciple_multi_armored_cleric` 21.6r · `mandalore_mono_heavy_gunner` 16.3r.
- DPR correct mais fragiles (TTL < 5 r) : `atton_mono_sniper_gand` 50 DPR / 2.7r · `atton_mono_gunslinger` 44 DPR / 3.0r · `atton_multi_shadow_saber` 90 DPR / 3.3r.
- Builds au-dessus du plafond DPR de la matrice Exilé (96) : aucun.
- Builds de combat sous 45 % du DPR Exilé : 5/28.

