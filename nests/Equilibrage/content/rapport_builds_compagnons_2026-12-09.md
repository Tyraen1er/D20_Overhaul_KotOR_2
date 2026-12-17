# Rapport chiffré — Viabilité des Builds Compagnons (DPR / TTP / TTL)

> `*` = inclut l'apport moyen d'*Attaque sournoise* / *Protocole d'Assassinat* estimé à `40 %` d'uptime en combat de groupe (CC/fumigène).
> Les compagnons sont évalués **sans** le Cristal personnel de l'Exilé et sans bonus de prestige exclusifs PJ.

## Phase EARLY — Niv. 8 (Boss 120 PV, CA 20, RD 2)

> **Référence Exilé** : DPR moyen **`27.5`** (plafond `39.7`) · TTL moyen **`9.3 r`** · Règle : compagnons `<= Exilé` en moyenne.

| Compagnon | Build | Mode | Archétype | Dons | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc | TTL/TTP | Verdict |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Atton Rand | `atton_mono_gunslinger` | mono (`SCD8`) | ASS/DPS-D | 6/3 | +7 (40%) | **21.9*** (80%) | 5.5r | 24 | 114 | 5.6r | 5.1r | 1.01× | Dons(6/3) |
| Atton Rand | `atton_mono_sniper_gand` | mono (`SCD8`) | ASS/CC | 6/3 | +16 (85%) | **19.1*** (69%) | 6.3r | 14 | 114 | 4.2r | 2.9r | 0.67× | Dons(6/3) |
| Atton Rand | `atton_multi_jedi_gunslinger` | multi (`SCD7/JSN1`) | DPS-D/ASS | 7/3 | +8 (45%) | **22.9*** (84%) | 5.2r | 28 | 116 | 8.8r | 9.5r | 1.68× | Dons(7/3) |
| Atton Rand | `atton_multi_shadow_saber` | multi (`SCD8`) | ASS/DPS-M | 7/3 | +11 (60%) | **28.2*** (103%) | 4.3r | 24 | 114 | 5.6r | 5.1r | 1.30× | >Moy.Ex · Dons(7/3) |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | mono (`TEC8`) | BRU/CC | 6/3 | +14 (75%) | **16.1** (59%) | 7.5r | 20 | 122 | 6.1r | 5.5r | 0.82× | Dons(6/3) |
| Bao-Dur | `baodur_mono_sapeur_gand` | mono (`TEC8`) | CC/DPS-D | 6/3 | +12 (65%) | **6.9** (25%) | 17.4r | 19 | 122 | 5.6r | 4.5r | 0.32× | Dons(6/3) |
| Bao-Dur | `baodur_multi_juggernaut_saber` | multi (`TEC6/JGD2`) | TANK/BRU | 9/4 | +12 (65%) | **39.8** (145%) | 3.0r | 24 | 146 | 20.3r | 67.6r | 6.73× | >EXILÉ! · Dons(9/4) |
| Bao-Dur | `baodur_multi_tactical_monk` | multi (`TEC6/JGD2`) | BRU/CC | 9/4 | +17 (90%) | **20.2** (74%) | 5.9r | 22 | 146 | 12.5r | 18.0r | 2.10× | Dons(9/4) |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | mono (`SOL8`) | BRU/CC | 9/6 | +16 (85%) | **19.0** (69%) | 6.3r | 19 | 170 | 8.1r | 6.6r | 1.28× | Dons(9/6) |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | mono (`SOL8`) | TANK/DPS-M | 9/6 | +14 (75%) | **19.0** (69%) | 6.3r | 23 | 170 | 22.2r | 72.6r | 3.52× | Dons(9/6) |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | multi (`SOL6/JGD2`) | DPS-M/BRU | 9/6 | +14 (75%) | **34.2** (124%) | 3.5r | 23 | 170 | 10.8r | 11.3r | 3.09× | >Moy.Ex · Dons(9/6) |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | multi (`SOL6/JGD2`) | TANK/SUP | 9/6 | +16 (85%) | **27.5** (100%) | 4.4r | 25 | 162 | 16.6r | 25.4r | 3.81× | >Moy.Ex · Dons(9/6) |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | mono (`SCT8`) | TANK/DPS-D | 7/4 | +11 (60%) | **13.2** (48%) | 9.1r | 23 | 138 | 9.6r | 10.8r | 1.05× | Dons(7/4) |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | mono (`SCT8`) | BRU/SUP | 7/4 | +15 (80%) | **14.2** (52%) | 8.5r | 19 | 130 | 6.5r | 5.5r | 0.77× | Dons(7/4) |
| Le Disciple (Mical) | `disciple_multi_force_controller` | multi (`SCT6/JCN2`) | CC/SUP | 7/4 | +13 (70%) | **9.1** (33%) | 13.2r | 16 | 142 | 5.7r | 4.2r | 0.44× | Dons(7/4) |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | multi (`SCT6/JCN2`) | SUP/TANK | 6/4 | +11 (60%) | **6.5** (24%) | 18.5r | 25 | 158 | 23.4r | 79.8r | 1.27× | OK (Util.) |
| Mira | `mira_mono_rocket_gand` | mono (`SCT8`) | CC/DPS-D | 7/4 | +11 (60%) | **12.8** (47%) | 9.4r | 24 | 130 | 6.3r | 5.8r | 0.68× | Dons(7/4) |
| Mira | `mira_mono_sharpshooter` | mono (`SCT8`) | DPS-D/ASS | 7/4 | +16 (85%) | **30.8** (112%) | 3.9r | 16 | 130 | 5.3r | 3.6r | 1.37× | >Moy.Ex · Dons(7/4) |
| Mira | `mira_multi_jedi_gunslinger` | multi (`SCT6/JSN2`) | DPS-D/CC | 7/4 | +8 (45%) | **17.0** (62%) | 7.1r | 28 | 130 | 9.8r | 10.7r | 1.39× | Dons(7/4) |
| Mira | `mira_multi_echani_sentinel` | multi (`SCT6/JSN2`) | DPS-M/ASS | 7/4 | +12 (65%) | **19.7** (72%) | 6.1r | 27 | 130 | 7.8r | 7.7r | 1.28× | Dons(7/4) |
| Kreia | `kreia_mono_force_sage` | mono (`JCN8`) | CC/SUP | 6/4 | +15 (80%) | **6.0** (22%) | 20.0r | 18 | 130 | 5.3r | 4.0r | 0.26× | OK (Util.) |
| Kreia | `kreia_mono_bond_support` | mono (`JCN8`) | SUP/CC | 8/4 | +15 (80%) | **8.6** (31%) | 14.0r | 18 | 106 | 4.3r | 3.3r | 0.31× | Dons(8/4) |
| Visas Marr | `visas_mono_sith_assassin` | mono (`JSN8`) | DPS-M/ASS | 10/5 | +12 (65%) | **21.4** (78%) | 5.6r | 27 | 146 | 12.2r | 14.0r | 2.17× | Dons(10/5) |
| Visas Marr | `visas_mono_tactical_duelist` | mono (`JSN8`) | BRU/CC | 10/5 | +17 (90%) | **15.6** (57%) | 7.7r | 22 | 138 | 11.8r | 17.0r | 1.53× | Dons(10/5) |
| Mandalore | `mandalore_mono_heavy_gunner` | mono (`SOL8`) | TANK/DPS-D | 10/6 | +11 (60%) | **32.3** (118%) | 3.7r | 21 | 170 | 37.4r | 170.0r | 10.06× | >Moy.Ex · Dons(10/6) |
| Mandalore | `mandalore_mono_melee_juggernaut` | mono (`SOL8`) | TANK/BRU | 9/6 | +15 (80%) | **22.5** (82%) | 5.3r | 23 | 178 | 25.2r | 50.3r | 4.73× | Dons(9/6) |
| Hanharr | `hanharr_mono_berserker_2h` | mono (`SCT8`) | DPS-M/CC | 8/4 | +17 (90%) | **32.9** (120%) | 3.6r | 13 | 194 | 9.3r | 7.3r | 2.54× | >Moy.Ex · Dons(8/4) |
| Hanharr | `hanharr_mono_zabrak_bruiser` | mono (`SCT8`) | BRU/DPS-M | 8/4 | +13 (70%) | **22.4** (82%) | 5.4r | 15 | 202 | 15.2r | 17.7r | 2.84× | Dons(8/4) |
| T3-M4 | `t3m4_mono_tactical_support` | mono (`DRX8`) | SKM/SUP | 7/3 | +17 (90%) | **13.3** (48%) | 9.0r | 22 | 146 | 9.8r | 11.7r | 1.09× | Dons(7/3) |
| T3-M4 | `t3m4_mono_turret_controller` | mono (`DRX8`) | CC/DPS-D | 6/3 | +11 (60%) | **12.8** (47%) | 9.4r | 25 | 146 | 10.2r | 11.2r | 1.09× | Dons(6/3) |
| G0-T0 | `g0t0_mono_aegis_controller` | mono (`DRX8`) | SUP/CC | 7/3 | +17 (90%) | **13.3** (48%) | 9.0r | 22 | 154 | 7.0r | 6.5r | 0.77× | Dons(7/3) |
| G0-T0 | `g0t0_mono_saboteur_gunner` | mono (`DRX8`) | CC/DPS-D | 7/3 | +7 (40%) | **8.0** (29%) | 15.0r | 28 | 154 | 13.5r | 16.3r | 0.90× | Dons(7/3) |
| HK-47 | `hk47_mono_crit_assassin` | mono (`DRC8`) | ASS/DPS-D | 8/4 | +18 (95%) | **39.5*** (144%) | 3.0r | 19 | 178 | 9.9r | 8.9r | 3.25× | >Moy.Ex · Dons(8/4) |
| HK-47 | `hk47_mono_heavy_repeater` | mono (`DRC8`) | DPS-D/BRU | 8/4 | +16 (85%) | **28.5*** (104%) | 4.2r | 22 | 178 | 12.0r | 14.3r | 2.85× | >Moy.Ex · Dons(8/4) |

## Phase MID — Niv. 16 (Boss 400 PV, CA 29, RD 5)

> **Référence Exilé** : DPR moyen **`52.8`** (plafond `76.9`) · TTL moyen **`5.6 r`** · Règle : compagnons `<= Exilé` en moyenne.

| Compagnon | Build | Mode | Archétype | Dons | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc | TTL/TTP | Verdict |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Atton Rand | `atton_mono_gunslinger` | mono (`SCD16`) | ASS/DPS-D | 10/6 | +25 (85%) | **63.1*** (120%) | 6.3r | 34 | 162 | 4.0r | 5.3r | 0.63× | >Moy.Ex · Dons(10/6) |
| Atton Rand | `atton_mono_sniper_gand` | mono (`SCD16`) | ASS/CC | 10/6 | +34 (95%) | **38.6*** (73%) | 10.4r | 17 | 178 | 2.8r | 2.4r | 0.27× | Dons(10/6) |
| Atton Rand | `atton_multi_jedi_gunslinger` | multi (`SCD7/JSN9`) | DPS-D/ASS | 12/8 | +25 (85%) | **83.5*** (158%) | 4.8r | 37 | 180 | 6.8r | 11.4r | 1.41× | >EXILÉ! · Dons(12/8) |
| Atton Rand | `atton_multi_shadow_saber` | multi (`SCD11/JSN5`) | ASS/DPS-M | 12/7 | +30 (95%) | **99.7*** (189%) | 4.0r | 37 | 172 | 5.3r | 8.0r | 1.32× | >EXILÉ! · Dons(12/7) |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | mono (`TEC16`) | BRU/CC | 10/6 | +29 (95%) | **32.1** (61%) | 12.5r | 24 | 203 | 4.7r | 4.5r | 0.38× | Dons(10/6) · FRAGILE |
| Bao-Dur | `baodur_mono_sapeur_gand` | mono (`TEC16`) | CC/DPS-D | 9/6 | +32 (95%) | **23.8** (45%) | 16.8r | 21 | 194 | 3.9r | 3.5r | 0.23× | Dons(9/6) |
| Bao-Dur | `baodur_multi_juggernaut_saber` | multi (`TEC6/JGD10`) | TANK/BRU | 15/10 | +28 (95%) | **80.8** (153%) | 5.0r | 30 | 282 | 11.3r | 29.3r | 2.28× | >EXILÉ! · Dons(15/10) |
| Bao-Dur | `baodur_multi_tactical_monk` | multi (`TEC6/JGD10`) | BRU/CC | 15/10 | +31 (95%) | **22.6** (43%) | 17.7r | 29 | 307 | 11.0r | 22.7r | 0.62× | Dons(15/10) · DPR_BAS |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | mono (`SOL16`) | BRU/CC | 15/12 | +32 (95%) | **43.9** (83%) | 9.1r | 26 | 290 | 7.2r | 6.1r | 0.79× | Dons(15/12) |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | mono (`SOL16`) | TANK/DPS-M | 15/12 | +29 (95%) | **40.0** (76%) | 10.0r | 26 | 306 | 12.7r | 24.7r | 1.27× | Dons(15/12) |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | multi (`SOL6/JGD10`) | DPS-M/BRU | 15/12 | +31 (95%) | **90.6** (172%) | 4.4r | 33 | 290 | 9.2r | 14.2r | 2.07× | >EXILÉ! · Dons(15/12) |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | multi (`SOL6/JGD10`) | TANK/SUP | 15/12 | +31 (95%) | **33.2** (63%) | 12.0r | 31 | 290 | 10.0r | 18.8r | 0.83× | Dons(15/12) |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | mono (`SCT16`) | TANK/DPS-D | 12/9 | +30 (95%) | **34.4** (65%) | 11.6r | 25 | 210 | 5.8r | 6.5r | 0.50× | Dons(12/9) |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | mono (`SCT16`) | BRU/SUP | 11/9 | +27 (95%) | **20.4** (39%) | 19.6r | 23 | 235 | 5.3r | 5.2r | 0.27× | DPR_BAS |
| Le Disciple (Mical) | `disciple_multi_force_controller` | multi (`SCT6/JCN10`) | CC/SUP | 12/8 | +26 (90%) | **13.2** (25%) | 30.3r | 21 | 238 | 3.6r | 3.3r | 0.12× | Dons(12/8) |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | multi (`SCT6/JCN10`) | SUP/TANK | 10/8 | +25 (85%) | **12.0** (23%) | 33.3r | 31 | 343 | 21.2r | infr | 0.64× | OK (Util.) |
| Mira | `mira_mono_rocket_gand` | mono (`SCT16`) | CC/DPS-D | 11/9 | +28 (95%) | **25.8** (49%) | 15.5r | 28 | 210 | 4.1r | 4.3r | 0.26× | OK (Util.) |
| Mira | `mira_mono_sharpshooter` | mono (`SCT16`) | DPS-D/ASS | 12/9 | +31 (95%) | **45.1** (85%) | 8.9r | 20 | 194 | 3.8r | 3.3r | 0.43× | Dons(12/9) |
| Mira | `mira_multi_jedi_gunslinger` | multi (`SCT6/JSN10`) | DPS-D/CC | 12/9 | +25 (85%) | **66.5** (126%) | 6.0r | 34 | 210 | 6.3r | 9.3r | 1.05× | >Moy.Ex · Dons(12/9) |
| Mira | `mira_multi_echani_sentinel` | multi (`SCT6/JSN10`) | DPS-M/ASS | 12/9 | +30 (95%) | **67.8** (129%) | 5.9r | 37 | 194 | 6.0r | 9.1r | 1.01× | >Moy.Ex · Dons(12/9) |
| Kreia | `kreia_mono_force_sage` | mono (`JCN16`) | CC/SUP | 10/8 | +30 (95%) | **16.5** (31%) | 24.2r | 25 | 210 | 3.2r | 2.9r | 0.13× | OK (Util.) |
| Kreia | `kreia_mono_bond_support` | mono (`JCN16`) | SUP/CC | 12/8 | +30 (95%) | **25.5** (48%) | 15.7r | 25 | 162 | 2.7r | 2.6r | 0.17× | Dons(12/8) |
| Visas Marr | `visas_mono_sith_assassin` | mono (`JSN16`) | DPS-M/ASS | 16/10 | +31 (95%) | **71.8** (136%) | 5.6r | 38 | 242 | 11.1r | 21.7r | 1.99× | >Moy.Ex · Dons(16/10) |
| Visas Marr | `visas_mono_tactical_duelist` | mono (`JSN16`) | BRU/CC | 16/10 | +31 (95%) | **19.5** (37%) | 20.5r | 28 | 267 | 9.4r | 18.5r | 0.46× | Dons(16/10) · DPR_BAS |
| Mandalore | `mandalore_mono_heavy_gunner` | mono (`SOL16`) | TANK/DPS-D | 17/12 | +26 (90%) | **59.9** (114%) | 6.7r | 24 | 322 | 15.4r | 35.5r | 2.30× | >Moy.Ex · Dons(17/12) |
| Mandalore | `mandalore_mono_melee_juggernaut` | mono (`SOL16`) | TANK/BRU | 15/12 | +32 (95%) | **48.5** (92%) | 8.2r | 26 | 306 | 12.4r | 17.6r | 1.51× | Dons(15/12) |
| Hanharr | `hanharr_mono_berserker_2h` | mono (`SCT16`) | DPS-M/CC | 13/9 | +35 (95%) | **56.6** (107%) | 7.1r | 16 | 338 | 5.6r | 5.5r | 0.80× | >Moy.Ex · Dons(13/9) |
| Hanharr | `hanharr_mono_zabrak_bruiser` | mono (`SCT16`) | BRU/DPS-M | 13/9 | +29 (95%) | **41.9** (79%) | 9.5r | 21 | 418 | 10.1r | 11.0r | 1.06× | Dons(13/9) |
| T3-M4 | `t3m4_mono_tactical_support` | mono (`DRX16`) | SKM/SUP | 10/6 | +31 (95%) | **10.2** (19%) | 39.2r | 24 | 274 | 6.4r | 6.8r | 0.16× | Dons(10/6) |
| T3-M4 | `t3m4_mono_turret_controller` | mono (`DRX16`) | CC/DPS-D | 10/6 | +25 (85%) | **17.0** (32%) | 23.5r | 29 | 274 | 6.0r | 7.6r | 0.26× | Dons(10/6) |
| G0-T0 | `g0t0_mono_aegis_controller` | mono (`DRX16`) | SUP/CC | 10/6 | +31 (95%) | **10.2** (19%) | 39.2r | 25 | 290 | 5.0r | 4.6r | 0.13× | Dons(10/6) |
| G0-T0 | `g0t0_mono_saboteur_gunner` | mono (`DRX16`) | CC/DPS-D | 10/6 | +21 (65%) | **11.6** (22%) | 34.5r | 32 | 290 | 7.1r | 10.1r | 0.21× | Dons(10/6) |
| HK-47 | `hk47_mono_crit_assassin` | mono (`DRC16`) | ASS/DPS-D | 13/9 | +33 (95%) | **52.0*** (98%) | 7.7r | 21 | 338 | 7.4r | 7.4r | 0.96× | Dons(13/9) |
| HK-47 | `hk47_mono_heavy_repeater` | mono (`DRC16`) | DPS-D/BRU | 13/9 | +32 (95%) | **39.2*** (74%) | 10.2r | 24 | 338 | 7.8r | 8.4r | 0.76× | Dons(13/9) |

## Phase LATE — Niv. 26 (Boss 650 PV, CA 44, RD 8)

> **Référence Exilé** : DPR moyen **`60.1`** (plafond `96.0`) · TTL moyen **`7.7 r`** · Règle : compagnons `<= Exilé` en moyenne.

| Compagnon | Build | Mode | Archétype | Dons | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc | TTL/TTP | Verdict |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Atton Rand | `atton_mono_gunslinger` | mono (`SCD26`) | ASS/DPS-D | 12/10 | +37 (70%) | **61.2*** (102%) | 10.6r | 40 | 282 | 3.9r | 4.5r | 0.37× | >Moy.Ex |
| Atton Rand | `atton_mono_sniper_gand` | mono (`SCD26`) | ASS/CC | 12/10 | +47 (95%) | **62.0*** (103%) | 10.5r | 20 | 282 | 2.9r | 2.3r | 0.28× | >Moy.Ex |
| Atton Rand | `atton_multi_jedi_gunslinger` | multi (`SCD7/JSN19`) | DPS-D/ASS | 15/14 | +37 (70%) | **95.8*** (159%) | 6.8r | 45 | 320 | 6.8r | 11.7r | 1.00× | >Moy.Ex |
| Atton Rand | `atton_multi_shadow_saber` | multi (`SCD11/JSN15`) | ASS/DPS-M | 15/13 | +46 (95%) | **95.5*** (159%) | 6.8r | 44 | 312 | 5.1r | 7.3r | 0.75× | >Moy.Ex |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | mono (`TEC26`) | BRU/CC | 12/10 | +40 (85%) | **30.4** (51%) | 21.4r | 28 | 434 | 7.7r | 7.1r | 0.36× | OK |
| Bao-Dur | `baodur_mono_sapeur_gand` | mono (`TEC26`) | CC/DPS-D | 11/10 | +45 (95%) | **27.7** (46%) | 23.5r | 21 | 308 | 4.7r | 3.9r | 0.20× | OK (Util.) |
| Bao-Dur | `baodur_multi_juggernaut_saber` | multi (`TEC6/JGD20`) | TANK/BRU | 18/17 | +44 (95%) | **77.2** (128%) | 8.4r | 35 | 518 | 15.1r | 42.6r | 1.80× | >Moy.Ex |
| Bao-Dur | `baodur_multi_tactical_monk` | multi (`TEC6/JGD20`) | BRU/CC | 18/17 | +44 (95%) | **27.7** (46%) | 23.5r | 39 | 566 | 14.9r | 49.0r | 0.63× | OK |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | mono (`SOL26`) | BRU/CC | 18/20 | +44 (95%) | **51.5** (86%) | 12.6r | 29 | 490 | 9.6r | 6.0r | 0.76× | OK |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | mono (`SOL26`) | TANK/DPS-M | 18/20 | +42 (95%) | **43.4** (72%) | 15.0r | 26 | 516 | 16.1r | 40.2r | 1.07× | OK |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | multi (`SOL6/JGD20`) | DPS-M/BRU | 18/19 | +47 (95%) | **91.2** (152%) | 7.1r | 39 | 490 | 8.8r | 11.7r | 1.24× | >Moy.Ex |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | multi (`SOL6/JGD20`) | TANK/SUP | 18/19 | +47 (95%) | **32.1** (53%) | 20.2r | 40 | 490 | 12.3r | 29.6r | 0.61× | OK |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | mono (`SCT26`) | TANK/DPS-D | 14/14 | +43 (95%) | **46.1** (77%) | 14.1r | 26 | 360 | 6.6r | 7.4r | 0.47× | OK |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | mono (`SCT26`) | BRU/SUP | 14/14 | +40 (85%) | **19.9** (33%) | 32.7r | 32 | 460 | 7.5r | 7.5r | 0.23× | DPR_BAS |
| Le Disciple (Mical) | `disciple_multi_force_controller` | multi (`SCT6/JCN20`) | CC/SUP | 14/13 | +41 (90%) | **11.6** (19%) | 56.0r | 30 | 398 | 3.7r | 3.0r | 0.07× | OK (Util.) |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | multi (`SCT6/JCN20`) | SUP/TANK | 12/13 | +39 (80%) | **8.6** (14%) | 75.6r | 39 | 628 | 22.0r | infr | 0.29× | OK (Util.) |
| Mira | `mira_mono_rocket_gand` | mono (`SCT26`) | CC/DPS-D | 14/14 | +41 (90%) | **37.0** (62%) | 17.6r | 30 | 334 | 4.6r | 3.7r | 0.26× | OK (Util.) |
| Mira | `mira_mono_sharpshooter` | mono (`SCT26`) | DPS-D/ASS | 14/14 | +44 (95%) | **71.1** (118%) | 9.1r | 25 | 334 | 4.6r | 3.7r | 0.50× | >Moy.Ex |
| Mira | `mira_multi_jedi_gunslinger` | multi (`SCT6/JSN20`) | DPS-D/CC | 15/15 | +38 (75%) | **79.6** (132%) | 8.2r | 40 | 334 | 5.6r | 7.5r | 0.68× | >Moy.Ex |
| Mira | `mira_multi_echani_sentinel` | multi (`SCT6/JSN20`) | DPS-M/ASS | 15/15 | +47 (95%) | **67.3** (112%) | 9.7r | 45 | 334 | 5.8r | 8.7r | 0.60× | >Moy.Ex |
| Kreia | `kreia_mono_force_sage` | mono (`JCN26`) | CC/SUP | 13/13 | +45 (95%) | **22.4** (37%) | 29.0r | 36 | 360 | 3.3r | 3.1r | 0.11× | OK (Util.) |
| Kreia | `kreia_mono_bond_support` | mono (`JCN26`) | SUP/CC | 15/13 | +44 (95%) | **26.7** (44%) | 24.3r | 29 | 282 | 2.9r | 2.6r | 0.12× | OK (Util.) |
| Visas Marr | `visas_mono_sith_assassin` | mono (`JSN26`) | DPS-M/ASS | 19/16 | +47 (95%) | **67.3** (112%) | 9.7r | 45 | 412 | 9.4r | 17.3r | 0.97× | >Moy.Ex · Dons(19/16) |
| Visas Marr | `visas_mono_tactical_duelist` | mono (`JSN26`) | BRU/CC | 19/16 | +46 (95%) | **16.0** (27%) | 40.6r | 41 | 512 | 12.8r | 51.7r | 0.32× | Dons(19/16) · DPR_BAS |
| Mandalore | `mandalore_mono_heavy_gunner` | mono (`SOL26`) | TANK/DPS-D | 21/20 | +38 (75%) | **66.3** (110%) | 9.8r | 25 | 542 | 17.9r | 61.4r | 1.83× | >Moy.Ex |
| Mandalore | `mandalore_mono_melee_juggernaut` | mono (`SOL26`) | TANK/BRU | 18/20 | +45 (95%) | **52.0** (87%) | 12.5r | 26 | 516 | 16.3r | 25.5r | 1.30× | OK |
| Hanharr | `hanharr_mono_berserker_2h` | mono (`SCT26`) | DPS-M/CC | 15/14 | +46 (95%) | **53.7** (89%) | 12.1r | 17 | 594 | 5.8r | 5.0r | 0.48× | OK |
| Hanharr | `hanharr_mono_zabrak_bruiser` | mono (`SCT26`) | BRU/DPS-M | 15/14 | +40 (85%) | **32.9** (55%) | 19.8r | 22 | 698 | 8.1r | 7.7r | 0.41× | OK |
| T3-M4 | `t3m4_mono_tactical_support` | mono (`DRX26`) | SKM/SUP | 11/10 | +42 (95%) | **7.4** (12%) | 87.8r | 26 | 464 | 7.2r | 7.4r | 0.08× | OK (Util.) |
| T3-M4 | `t3m4_mono_turret_controller` | mono (`DRX26`) | CC/DPS-D | 11/10 | +36 (65%) | **11.8** (20%) | 55.1r | 30 | 464 | 7.1r | 6.9r | 0.13× | OK (Util.) |
| G0-T0 | `g0t0_mono_aegis_controller` | mono (`DRX26`) | SUP/CC | 11/10 | +42 (95%) | **7.4** (12%) | 87.8r | 28 | 490 | 5.5r | 4.5r | 0.06× | OK (Util.) |
| G0-T0 | `g0t0_mono_saboteur_gunner` | mono (`DRX26`) | CC/DPS-D | 11/10 | +32 (45%) | **7.4** (12%) | 87.8r | 33 | 490 | 7.5r | 7.3r | 0.09× | OK (Util.) |
| HK-47 | `hk47_mono_crit_assassin` | mono (`DRC26`) | ASS/DPS-D | 15/14 | +46 (95%) | **80.4*** (134%) | 8.1r | 22 | 568 | 8.7r | 8.5r | 1.07× | >Moy.Ex |
| HK-47 | `hk47_mono_heavy_repeater` | mono (`DRC26`) | DPS-D/BRU | 15/14 | +45 (95%) | **52.2*** (87%) | 12.5r | 26 | 568 | 8.7r | 9.1r | 0.70× | OK |

## Comparatif direct Mono-classe vs Multiclassage (Late Niv. 26)

| Compagnon | Meilleur Mono (DPR / TTP / TTL) | Meilleur Multi (DPR / TTP / TTL) | Δ DPR | Δ TTL | Δ Dons dispo |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Atton Rand** | `atton_mono_sniper_gand` (62.0 / 10.5r / 2.9r) | `atton_multi_jedi_gunslinger` (95.8 / 6.8r / 6.8r) | +33.8 | +3.9r | +4 |
| **Bao-Dur** | `baodur_mono_unarmed_bruiser` (30.4 / 21.4r / 7.7r) | `baodur_multi_juggernaut_saber` (77.2 / 8.4r / 15.1r) | +46.8 | +7.4r | +7 |
| **La Servante (Brianna)** | `handmaiden_mono_echani_monk` (51.5 / 12.6r / 9.6r) | `handmaiden_multi_jedi_blademaster` (91.2 / 7.1r / 8.8r) | +39.7 | -0.8r | -1 |
| **Le Disciple (Mical)** | `disciple_mono_heavy_trooper` (46.1 / 14.1r / 6.6r) | `disciple_multi_force_controller` (11.6 / 56.0r / 3.7r) | -34.5 | -3.0r | -1 |
| **Mira** | `mira_mono_sharpshooter` (71.1 / 9.1r / 4.6r) | `mira_multi_jedi_gunslinger` (79.6 / 8.2r / 5.6r) | +8.5 | +1.0r | +1 |

## Synthèse par Archétype RPG (Late Niv. 26 — Top 3 builds)

| Archétype | Top builds (DPR · %Exilé · TTL Boss · TTL/TTP) |
| :--- | :--- |
| **TANK** | `disciple_multi_armored_cleric` (8.6 DPR / 14%Ex / 22.0r TTL) · `mandalore_mono_heavy_gunner` (66.3 DPR / 110%Ex / 17.9r TTL) · `mandalore_mono_melee_juggernaut` (52.0 DPR / 87%Ex / 16.3r TTL) |
| **BRU** | `handmaiden_multi_jedi_blademaster` (91.2 DPR / 152%Ex / 8.8r TTL) · `baodur_multi_juggernaut_saber` (77.2 DPR / 128%Ex / 15.1r TTL) · `hk47_mono_heavy_repeater` (52.2 DPR / 87%Ex / 8.7r TTL) |
| **DPS-M** | `atton_multi_shadow_saber` (95.5 DPR / 159%Ex / 5.1r TTL) · `handmaiden_multi_jedi_blademaster` (91.2 DPR / 152%Ex / 8.8r TTL) · `visas_mono_sith_assassin` (67.3 DPR / 112%Ex / 9.4r TTL) |
| **DPS-D** | `atton_multi_jedi_gunslinger` (95.8 DPR / 159%Ex / 6.8r TTL) · `hk47_mono_crit_assassin` (80.4 DPR / 134%Ex / 8.7r TTL) · `mira_multi_jedi_gunslinger` (79.6 DPR / 132%Ex / 5.6r TTL) |
| **ASS** | `atton_multi_jedi_gunslinger` (95.8 DPR / 159%Ex / 6.8r TTL) · `atton_multi_shadow_saber` (95.5 DPR / 159%Ex / 5.1r TTL) · `hk47_mono_crit_assassin` (80.4 DPR / 134%Ex / 8.7r TTL) |
| **CC** | `atton_multi_jedi_gunslinger` (95.8 DPR / 159%Ex / 6.8r TTL) · `mira_multi_jedi_gunslinger` (79.6 DPR / 132%Ex / 5.6r TTL) · `atton_mono_sniper_gand` (62.0 DPR / 103%Ex / 2.9r TTL) |
| **SUP** | `handmaiden_multi_paladin_tank` (32.1 DPR / 53%Ex / 12.3r TTL) · `kreia_mono_bond_support` (26.7 DPR / 44%Ex / 2.9r TTL) · `kreia_mono_force_sage` (22.4 DPR / 37%Ex / 3.3r TTL) |
| **SKM** | `atton_multi_shadow_saber` (95.5 DPR / 159%Ex / 5.1r TTL) · `mira_multi_jedi_gunslinger` (79.6 DPR / 132%Ex / 5.6r TTL) · `baodur_multi_juggernaut_saber` (77.2 DPR / 128%Ex / 15.1r TTL) |
