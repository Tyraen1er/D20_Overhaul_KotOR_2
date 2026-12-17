# Rapport — Compagnons vanilla : efficacité Early / Mid / Late (avec retard de niveau)

> Généré le 2026-12-11 par `tools/rapports_inbox.py`. Compagnons avec **leurs stats `.utc` vanilla** (lues dans le jeu, archives `chitin` uniquement), évalués dans le système de combat D20-Overhaul (postures, familles d'armes, armures) avec les 39 builds du catalogue. Ce n'est donc pas le jeu vanilla complet, mais le **socle de stats vanilla** dans le moteur du mod.

### Stats vanilla utilisées vs stats du document

| Compagnon | Vanilla (FOR/DEX/CON/INT/SAG/CHA) | Document (FOR/DEX/CON/INT/SAG/CHA) |
| :--- | :---: | :---: |
| Atton Rand | 12 / 16 / 14 / 10 / 10 / 12 | 10 / 15 / 12 / 14 / 10 / 14 |
| Bao-Dur | 14 / 10 / 14 / 15 / 14 / 10 | 13 / 9 / 16 / 17 / 14 / 8 |
| La Servante (Brianna) | 14 / 16 / 14 / 10 / 10 / 14 | 14 / 16 / 14 / 10 / 14 / 10 |
| Le Disciple (Mical) | 14 / 16 / 14 / 10 / 10 / 14 | 14 / 9 / 15 / 12 / 14 / 15 |
| Mira | 10 / 16 / 12 / 14 / 11 / 10 | 11 / 15 / 12 / 14 / 14 / 10 |
| Kreia | 10 / 16 / 16 / 14 / 16 / 12 | 8 / 12 / 12 / 16 / 18 / 14 |
| Visas Marr | 12 / 18 / 12 / 10 / 12 / 15 | 12 / 17 / 12 / 10 / 14 / 14 |
| Mandalore | 15 / 12 / 15 / 12 / 12 / 12 | 15 / 10 / 16 / 12 / 10 / 15 |
| Hanharr | 20 / 13 / 20 / 10 / 12 / 8 | 20 / 14 / 20 / 10 / 10 / 8 |
| T3-M4 | 10 / 15 / 14 / 16 / 10 / 10 | 8 / 14 / 14 / 17 / 12 / 11 |
| G0-T0 | 10 / 18 / 16 / 16 / 10 / 10 | 8 / 14 / 16 / 18 / 12 / 12 |
| HK-47 | 16 / 16 / 10 / 14 / 12 / 10 | 12 / 16 / 14 / 14 / 10 / 14 |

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
| Atton Rand | `atton_mono_gunslinger` | `SCD7` | 7 | ASS/DPS-D | +6 (35%) | **19.2*** (70%) | 6.3r | 24 | 106 | 5.2r | 4.7r | 0.83× |
| Atton Rand | `atton_mono_sniper_gand` | `SCD7` | 7 | ASS/CC | +8 (45%) | **16.5*** (60%) | 7.3r | 20 | 106 | 3.9r | 3.2r | 0.54× |
| Atton Rand | `atton_late_multi_tire_premier` | `SCD7` | 7 | DPS-D/ASS | +7 (40%) | **19.3*** (70%) | 6.2r | 26 | 106 | 5.9r | 5.6r | 0.95× |
| Atton Rand | `atton_multi_jedi_gunslinger` | `SCD7` | 7 | DPS-D/ASS | +7 (40%) | **20.2*** (73%) | 5.9r | 26 | 106 | 6.9r | 7.0r | 1.15× |
| Atton Rand | `atton_multi_shadow_saber` | `SCD7` | 7 | ASS/DPS-M | +10 (55%) | **27.2*** (99%) | 4.4r | 24 | 106 | 5.2r | 4.7r | 1.17× |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | `TEC7` | 7 | TANK/BRU | +12 (65%) | **11.2** (41%) | 10.7r | 20 | 106 | 5.3r | 4.8r | 0.50× |
| Bao-Dur | `baodur_mono_sapeur_gand` | `TEC7` | 7 | CC/SUP | +11 (60%) | **6.4** (23%) | 18.8r | 19 | 106 | 4.9r | 3.9r | 0.26× |
| Bao-Dur | `baodur_late_multi_veteran` | `TEC7` | 7 | TANK/BRU | +10 (55%) | **32.5** (118%) | 3.7r | 18 | 106 | 6.6r | 6.0r | 1.78× |
| Bao-Dur | `baodur_multi_juggernaut_saber` | `TEC6/JGD1` | 7 | TANK/BRU | +10 (55%) | **32.5** (118%) | 3.7r | 24 | 117 | 9.8r | 12.5r | 2.64× |
| Bao-Dur | `baodur_multi_tactical_monk` | `TEC6/JGD1` | 7 | BRU/CC | +16 (85%) | **19.0** (69%) | 6.3r | 22 | 117 | 7.6r | 8.5r | 1.21× |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | `SOL7` | 7 | BRU/CC | +14 (75%) | **16.8** (61%) | 7.1r | 12 | 148 | 6.0r | 4.3r | 0.84× |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | `SOL7` | 7 | TANK/DPS-M | +12 (65%) | **14.7** (54%) | 8.2r | 23 | 148 | 15.8r | 30.0r | 1.94× |
| La Servante (Brianna) | `handmaiden_late_multi_yusanis` | `SOL7` | 7 | BRU/CC | +14 (75%) | **16.8** (61%) | 7.1r | 14 | 148 | 7.1r | 5.6r | 0.99× |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | `SOL6/JGD1` | 7 | DPS-M/BRU | +12 (65%) | **29.6** (108%) | 4.1r | 22 | 148 | 8.9r | 9.1r | 2.20× |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | `SOL6/JGD1` | 7 | TANK/SUP | +15 (80%) | **25.9** (94%) | 4.6r | 25 | 148 | 17.9r | 35.4r | 3.87× |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | `SOL7` | 7 | TANK/DPS-M | +12 (65%) | **14.7** (54%) | 8.2r | 23 | 148 | 13.4r | 19.6r | 1.64× |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | `SOL7` | 7 | TANK/SUP | +12 (65%) | **14.7** (54%) | 8.2r | 23 | 148 | 13.4r | 19.6r | 1.64× |
| Le Disciple (Mical) | `disciple_late_multi_archiviste` | `SOL7` | 7 | SUP/TANK | +11 (60%) | **7.4** (27%) | 16.2r | 23 | 155 | 20.3r | 66.2r | 1.25× |
| Le Disciple (Mical) | `disciple_multi_force_controller` | `SOL6/JCN1` | 7 | CC/SUP | +13 (70%) | **10.2** (37%) | 11.8r | 18 | 144 | 5.8r | 4.4r | 0.50× |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | `SOL6/JCN1` | 7 | SUP/TANK | +11 (60%) | **7.4** (27%) | 16.2r | 27 | 151 | 25.8r | 93.2r | 1.59× |
| Mira | `mira_mono_rocket_gand` | `SCT7` | 7 | CC/SUP | +10 (55%) | **11.6** (42%) | 10.3r | 24 | 113 | 5.5r | 5.0r | 0.53× |
| Mira | `mira_mono_sharpshooter` | `SCT7` | 7 | DPS-D/ASS | +14 (75%) | **24.1** (88%) | 5.0r | 18 | 113 | 5.7r | 4.5r | 1.14× |
| Mira | `mira_late_multi_mandalorienne` | `SCT7` | 7 | DPS-D/ASS | +7 (40%) | **15.7** (57%) | 7.6r | 24 | 113 | 5.5r | 5.0r | 0.72× |
| Mira | `mira_multi_jedi_gunslinger` | `SCT6/JSN1` | 7 | DPS-D/CC | +7 (40%) | **14.8** (54%) | 8.1r | 28 | 113 | 8.5r | 9.3r | 1.05× |
| Mira | `mira_multi_echani_sentinel` | `SCT6/JSN1` | 7 | DPS-M/ASS | +10 (55%) | **16.5** (60%) | 7.3r | 26 | 113 | 6.3r | 6.0r | 0.87× |
| Kreia | `kreia_mono_force_sage` | `JCN7` | 7 | CC/SUP | +13 (70%) | **6.4** (23%) | 18.8r | 20 | 134 | 5.4r | 4.7r | 0.29× |
| Kreia | `kreia_mono_bond_support` | `JCN7` | 7 | SUP/CC | +15 (80%) | **10.1** (37%) | 11.9r | 20 | 113 | 4.6r | 3.9r | 0.39× |
| Visas Marr | `visas_mono_sith_assassin` | `JSN7` | 7 | DPS-M/ASS | +11 (60%) | **19.7** (72%) | 6.1r | 27 | 113 | 7.9r | 8.3r | 1.29× |
| Visas Marr | `visas_mono_tactical_duelist` | `JSN7` | 7 | BRU/CC | +16 (85%) | **14.7** (54%) | 8.2r | 23 | 113 | 7.8r | 8.9r | 0.96× |
| Mandalore | `mandalore_mono_heavy_gunner` | `SOL7` | 7 | TANK/DPS-D | +8 (45%) | **21.3** (78%) | 5.6r | 21 | 155 | 34.1r | 155.0r | 6.05× |
| Mandalore | `mandalore_mono_melee_juggernaut` | `SOL7` | 7 | TANK/SUP | +13 (70%) | **17.8** (65%) | 6.7r | 23 | 155 | 22.0r | 43.8r | 3.26× |
| Hanharr | `hanharr_mono_berserker_2h` | `SCT7` | 7 | BRU/DPS-M | +16 (85%) | **31.0** (113%) | 3.9r | 12 | 169 | 6.8r | 4.9r | 1.77× |
| Hanharr | `hanharr_mono_zabrak_bruiser` | `SCT7` | 7 | ASS/CC | +13 (70%) | **24.4** (89%) | 4.9r | 14 | 176 | 11.6r | 11.6r | 2.35× |
| T3-M4 | `t3m4_mono_tactical_support` | `DRX7` | 7 | SKM/SUP | +16 (85%) | **12.6** (46%) | 9.5r | 22 | 134 | 9.0r | 10.8r | 0.95× |
| T3-M4 | `t3m4_mono_turret_controller` | `DRX7` | 7 | CC/DPS-D | +10 (55%) | **11.6** (42%) | 10.3r | 25 | 134 | 9.4r | 10.3r | 0.91× |
| G0-T0 | `g0t0_mono_aegis_controller` | `DRX7` | 7 | SUP/CC | +18 (95%) | **18.6** (68%) | 6.5r | 20 | 141 | 6.1r | 5.2r | 0.94× |
| G0-T0 | `g0t0_mono_saboteur_gunner` | `DRX7` | 7 | CC/DPS-D | +8 (45%) | **11.4** (41%) | 10.5r | 27 | 141 | 11.4r | 13.3r | 1.08× |
| HK-47 | `hk47_mono_crit_assassin` | `DRC7` | 7 | ASS/DPS-D | +16 (85%) | **32.0*** (116%) | 3.8r | 18 | 148 | 8.2r | 7.0r | 2.19× |
| HK-47 | `hk47_mono_heavy_repeater` | `DRC7` | 7 | DPS-D/BRU | +14 (75%) | **23.4*** (85%) | 5.1r | 22 | 148 | 10.0r | 11.9r | 1.95× |

## Mid — Exilé Niv. 16 / compagnons Niv. 16

| Compagnon | Build | Split | Niv. | Archétype | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc. | TTL×DPR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Atton Rand | `atton_mono_gunslinger` | `SCD14` | 14 | ASS/DPS-D | +20 (60%) | **40.1*** (76%) | 10.0r | 32 | 162 | 3.1r | 3.9r | 0.31× |
| Atton Rand | `atton_mono_sniper_gand` | `SCD14` | 14 | ASS/CC | +22 (70%) | **44.5*** (84%) | 9.0r | 29 | 162 | 2.6r | 2.8r | 0.29× |
| Atton Rand | `atton_late_multi_tire_premier` | `SCD14` | 14 | DPS-D/ASS | +21 (65%) | **57.3*** (109%) | 7.0r | 35 | 162 | 4.3r | 5.9r | 0.61× |
| Atton Rand | `atton_multi_jedi_gunslinger` | `SCD7/JSN7` | 14 | DPS-D/ASS | +21 (65%) | **61.3*** (116%) | 6.5r | 37 | 176 | 6.6r | 11.1r | 1.01× |
| Atton Rand | `atton_multi_shadow_saber` | `SCD11/JSN3` | 14 | ASS/DPS-M | +26 (90%) | **90.0*** (171%) | 4.4r | 35 | 168 | 4.0r | 5.4r | 0.89× |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | `TEC14` | 14 | TANK/BRU | +25 (85%) | **21.8** (41%) | 18.3r | 23 | 187 | 4.2r | 4.1r | 0.23× |
| Bao-Dur | `baodur_mono_sapeur_gand` | `TEC14` | 14 | CC/SUP | +27 (95%) | **20.3** (38%) | 19.7r | 21 | 162 | 3.2r | 2.9r | 0.16× |
| Bao-Dur | `baodur_late_multi_veteran` | `TEC14` | 14 | TANK/BRU | +24 (80%) | **65.6** (124%) | 6.1r | 22 | 187 | 5.5r | 7.0r | 0.90× |
| Bao-Dur | `baodur_multi_juggernaut_saber` | `TEC6/JGD8` | 14 | TANK/BRU | +25 (85%) | **71.6** (136%) | 5.6r | 27 | 222 | 7.2r | 11.0r | 1.30× |
| Bao-Dur | `baodur_multi_tactical_monk` | `TEC6/JGD8` | 14 | BRU/CC | +29 (95%) | **26.1** (49%) | 15.3r | 28 | 233 | 7.0r | 10.4r | 0.46× |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | `SOL14` | 14 | BRU/CC | +28 (95%) | **40.4** (77%) | 9.9r | 19 | 260 | 4.3r | 3.6r | 0.43× |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | `SOL14` | 14 | TANK/DPS-M | +26 (90%) | **36.2** (69%) | 11.0r | 23 | 274 | 11.2r | 21.0r | 1.01× |
| La Servante (Brianna) | `handmaiden_late_multi_yusanis` | `SOL14` | 14 | BRU/CC | +28 (95%) | **60.6** (115%) | 6.6r | 23 | 260 | 5.4r | 5.0r | 0.81× |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | `SOL6/JGD8` | 14 | DPS-M/BRU | +27 (95%) | **83.7** (159%) | 4.8r | 32 | 260 | 7.7r | 11.6r | 1.62× |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | `SOL6/JGD8` | 14 | TANK/SUP | +33 (95%) | **49.4** (94%) | 8.1r | 28 | 274 | 11.0r | 24.9r | 1.36× |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | `SOL14` | 14 | TANK/DPS-M | +27 (95%) | **41.0** (78%) | 9.8r | 23 | 260 | 8.6r | 11.5r | 0.88× |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | `SOL14` | 14 | TANK/SUP | +22 (70%) | **19.7** (37%) | 20.3r | 24 | 260 | 8.6r | 11.5r | 0.42× |
| Le Disciple (Mical) | `disciple_late_multi_archiviste` | `SOL14` | 14 | SUP/TANK | +21 (65%) | **7.4** (14%) | 54.1r | 28 | 327 | 16.4r | 136.2r | 0.30× |
| Le Disciple (Mical) | `disciple_multi_force_controller` | `SOL6/JCN8` | 14 | CC/SUP | +25 (85%) | **14.8** (28%) | 27.0r | 22 | 214 | 3.3r | 3.0r | 0.12× |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | `SOL6/JCN8` | 14 | SUP/TANK | +21 (65%) | **7.4** (14%) | 54.1r | 34 | 295 | 18.7r | 196.7r | 0.35× |
| Mira | `mira_mono_rocket_gand` | `SCT14` | 14 | CC/SUP | +24 (80%) | **17.8** (34%) | 22.5r | 28 | 190 | 3.7r | 3.9r | 0.16× |
| Mira | `mira_mono_sharpshooter` | `SCT14` | 14 | DPS-D/ASS | +26 (90%) | **35.9** (68%) | 11.1r | 23 | 201 | 4.4r | 4.4r | 0.40× |
| Mira | `mira_late_multi_mandalorienne` | `SCT14` | 14 | DPS-D/ASS | +21 (65%) | **50.4** (96%) | 7.9r | 31 | 176 | 3.6r | 4.4r | 0.46× |
| Mira | `mira_multi_jedi_gunslinger` | `SCT6/JSN8` | 14 | DPS-D/CC | +21 (65%) | **46.3** (88%) | 8.6r | 34 | 190 | 5.7r | 8.4r | 0.66× |
| Mira | `mira_multi_echani_sentinel` | `SCT6/JSN8` | 14 | DPS-M/ASS | +27 (95%) | **63.2** (120%) | 6.3r | 37 | 176 | 5.4r | 8.2r | 0.86× |
| Kreia | `kreia_mono_force_sage` | `JCN14` | 14 | CC/SUP | +29 (95%) | **21.7** (41%) | 18.4r | 26 | 218 | 3.3r | 3.2r | 0.18× |
| Kreia | `kreia_mono_bond_support` | `JCN14` | 14 | SUP/CC | +29 (95%) | **30.2** (57%) | 13.2r | 26 | 176 | 2.9r | 3.0r | 0.22× |
| Visas Marr | `visas_mono_sith_assassin` | `JSN14` | 14 | DPS-M/ASS | +28 (95%) | **67.8** (129%) | 5.9r | 38 | 176 | 7.2r | 13.0r | 1.22× |
| Visas Marr | `visas_mono_tactical_duelist` | `JSN14` | 14 | BRU/CC | +29 (95%) | **19.1** (36%) | 20.9r | 28 | 201 | 5.9r | 9.0r | 0.28× |
| Mandalore | `mandalore_mono_heavy_gunner` | `SOL14` | 14 | TANK/DPS-D | +18 (50%) | **24.9** (47%) | 16.1r | 22 | 274 | 13.1r | 30.2r | 0.81× |
| Mandalore | `mandalore_mono_melee_juggernaut` | `SOL14` | 14 | TANK/SUP | +27 (95%) | **41.0** (78%) | 9.8r | 23 | 260 | 9.9r | 14.0r | 1.02× |
| Hanharr | `hanharr_mono_berserker_2h` | `SCT14` | 14 | BRU/DPS-M | +31 (95%) | **53.6** (102%) | 7.5r | 14 | 274 | 4.2r | 3.8r | 0.56× |
| Hanharr | `hanharr_mono_zabrak_bruiser` | `SCT14` | 14 | ASS/CC | +28 (95%) | **44.5** (84%) | 9.0r | 18 | 302 | 6.6r | 6.4r | 0.73× |
| T3-M4 | `t3m4_mono_tactical_support` | `DRX14` | 14 | SKM/SUP | +28 (95%) | **10.2** (19%) | 39.2r | 24 | 246 | 5.7r | 6.1r | 0.15× |
| T3-M4 | `t3m4_mono_turret_controller` | `DRX14` | 14 | CC/DPS-D | +22 (70%) | **12.5** (24%) | 32.0r | 29 | 246 | 5.4r | 6.8r | 0.17× |
| G0-T0 | `g0t0_mono_aegis_controller` | `DRX14` | 14 | SUP/CC | +30 (95%) | **14.5** (27%) | 27.6r | 23 | 260 | 4.5r | 4.1r | 0.16× |
| G0-T0 | `g0t0_mono_saboteur_gunner` | `DRX14` | 14 | CC/DPS-D | +20 (60%) | **12.3** (23%) | 32.5r | 32 | 260 | 6.4r | 9.0r | 0.20× |
| HK-47 | `hk47_mono_crit_assassin` | `DRC14` | 14 | ASS/DPS-D | +29 (95%) | **46.9*** (89%) | 8.5r | 21 | 274 | 6.0r | 6.0r | 0.70× |
| HK-47 | `hk47_mono_heavy_repeater` | `DRC14` | 14 | DPS-D/BRU | +28 (95%) | **36.1*** (68%) | 11.1r | 24 | 274 | 6.3r | 6.8r | 0.57× |

## Late — Exilé Niv. 26 / compagnons Niv. 26

| Compagnon | Build | Split | Niv. | Archétype | Atq (%) | DPR (%Ex) | TTP | CA | PV+Sh | TTL Boss | TTL Esc. | TTL×DPR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Atton Rand | `atton_mono_gunslinger` | `SCD23` | 23 | ASS/DPS-D | +34 (55%) | **50.2*** (84%) | 12.9r | 38 | 284 | 3.3r | 3.3r | 0.25× |
| Atton Rand | `atton_mono_sniper_gand` | `SCD23` | 23 | ASS/CC | +36 (65%) | **56.0*** (93%) | 11.6r | 34 | 284 | 3.0r | 2.3r | 0.25× |
| Atton Rand | `atton_late_multi_tire_premier` | `SCD17/JSN6` | 23 | DPS-D/ASS | +35 (60%) | **80.7*** (134%) | 8.1r | 45 | 296 | 4.8r | 7.3r | 0.60× |
| Atton Rand | `atton_multi_jedi_gunslinger` | `SCD7/JSN16` | 23 | DPS-D/ASS | +35 (60%) | **79.1*** (132%) | 8.2r | 45 | 316 | 6.3r | 10.8r | 0.76× |
| Atton Rand | `atton_multi_shadow_saber` | `SCD11/JSN12` | 23 | ASS/DPS-M | +41 (90%) | **99.2*** (165%) | 6.5r | 42 | 308 | 3.7r | 4.9r | 0.57× |
| Bao-Dur | `baodur_mono_unarmed_bruiser` | `TEC23` | 23 | TANK/BRU | +37 (70%) | **20.6** (34%) | 31.6r | 25 | 334 | 5.3r | 5.0r | 0.17× |
| Bao-Dur | `baodur_mono_sapeur_gand` | `TEC23` | 23 | CC/SUP | +40 (85%) | **21.2** (35%) | 30.7r | 21 | 284 | 4.1r | 3.6r | 0.13× |
| Bao-Dur | `baodur_late_multi_veteran` | `TEC17/JGD6` | 23 | TANK/BRU | +38 (75%) | **62.6** (104%) | 10.4r | 35 | 408 | 8.9r | 15.9r | 0.86× |
| Bao-Dur | `baodur_multi_juggernaut_saber` | `TEC6/JGD17` | 23 | TANK/BRU | +39 (80%) | **68.5** (114%) | 9.5r | 34 | 398 | 10.0r | 16.4r | 1.05× |
| Bao-Dur | `baodur_multi_tactical_monk` | `TEC6/JGD17` | 23 | BRU/CC | +41 (90%) | **26.3** (44%) | 24.7r | 39 | 475 | 10.9r | 23.8r | 0.44× |
| La Servante (Brianna) | `handmaiden_mono_echani_monk` | `SOL23` | 23 | BRU/CC | +40 (85%) | **42.9** (71%) | 15.2r | 20 | 445 | 4.5r | 3.4r | 0.30× |
| La Servante (Brianna) | `handmaiden_mono_juggernaut_2h` | `SOL23` | 23 | TANK/DPS-M | +39 (80%) | **36.6** (61%) | 17.8r | 26 | 468 | 13.9r | 36.5r | 0.78× |
| La Servante (Brianna) | `handmaiden_late_multi_yusanis` | `SOL17/JGD6` | 23 | BRU/CC | +40 (85%) | **64.4** (107%) | 10.1r | 34 | 445 | 5.6r | 4.6r | 0.55× |
| La Servante (Brianna) | `handmaiden_multi_jedi_blademaster` | `SOL6/JGD17` | 23 | DPS-M/BRU | +42 (95%) | **96.0** (160%) | 6.8r | 39 | 445 | 8.0r | 10.7r | 1.18× |
| La Servante (Brianna) | `handmaiden_multi_paladin_tank` | `SOL6/JGD17` | 23 | TANK/SUP | +47 (95%) | **54.3** (90%) | 12.0r | 35 | 468 | 13.7r | 38.5r | 1.14× |
| Le Disciple (Mical) | `disciple_mono_heavy_trooper` | `SOL23` | 23 | TANK/DPS-M | +40 (85%) | **41.4** (69%) | 15.7r | 26 | 445 | 11.3r | 18.4r | 0.72× |
| Le Disciple (Mical) | `disciple_mono_duelist_leader` | `SOL23` | 23 | TANK/SUP | +33 (50%) | **13.3** (22%) | 48.9r | 33 | 445 | 11.3r | 18.4r | 0.23× |
| Le Disciple (Mical) | `disciple_late_multi_archiviste` | `SOL17/JCN6` | 23 | SUP/TANK | +34 (55%) | **6.5** (11%) | 100.0r | 38 | 636 | 22.3r | infr | 0.22× |
| Le Disciple (Mical) | `disciple_multi_force_controller` | `SOL6/JCN17` | 23 | CC/SUP | +36 (65%) | **9.3** (15%) | 69.9r | 31 | 354 | 3.3r | 2.7r | 0.05× |
| Le Disciple (Mical) | `disciple_multi_armored_cleric` | `SOL6/JCN17` | 23 | SUP/TANK | +34 (55%) | **6.5** (11%) | 100.0r | 38 | 592 | 20.8r | infr | 0.21× |
| Mira | `mira_mono_rocket_gand` | `SCT23` | 23 | CC/SUP | +36 (65%) | **22.3** (37%) | 29.1r | 28 | 330 | 4.3r | 3.4r | 0.15× |
| Mira | `mira_mono_sharpshooter` | `SCT23` | 23 | DPS-D/ASS | +39 (80%) | **48.6** (81%) | 13.4r | 25 | 407 | 6.5r | 6.6r | 0.49× |
| Mira | `mira_late_multi_mandalorienne` | `SCT17/JSN6` | 23 | DPS-D/ASS | +34 (55%) | **57.6** (96%) | 11.3r | 44 | 307 | 4.7r | 6.7r | 0.42× |
| Mira | `mira_multi_jedi_gunslinger` | `SCT6/JSN17` | 23 | DPS-D/CC | +33 (50%) | **48.0** (80%) | 13.5r | 38 | 330 | 5.2r | 6.0r | 0.38× |
| Mira | `mira_multi_echani_sentinel` | `SCT6/JSN17` | 23 | DPS-M/ASS | +41 (90%) | **65.3** (109%) | 10.0r | 43 | 307 | 4.4r | 6.0r | 0.44× |
| Kreia | `kreia_mono_force_sage` | `JCN23` | 23 | CC/SUP | +41 (90%) | **28.6** (48%) | 22.7r | 36 | 376 | 3.5r | 3.2r | 0.15× |
| Kreia | `kreia_mono_bond_support` | `JCN23` | 23 | SUP/CC | +40 (85%) | **31.5** (52%) | 20.6r | 29 | 330 | 3.6r | 3.4r | 0.18× |
| Visas Marr | `visas_mono_sith_assassin` | `JSN23` | 23 | DPS-M/ASS | +42 (95%) | **72.9** (121%) | 8.9r | 45 | 307 | 6.5r | 11.2r | 0.73× |
| Visas Marr | `visas_mono_tactical_duelist` | `JSN23` | 23 | BRU/CC | +41 (90%) | **16.3** (27%) | 39.9r | 41 | 407 | 8.9r | 23.8r | 0.22× |
| Mandalore | `mandalore_mono_heavy_gunner` | `SOL23` | 23 | TANK/DPS-D | +29 (30%) | **18.9** (31%) | 34.4r | 25 | 468 | 15.5r | 53.0r | 0.45× |
| Mandalore | `mandalore_mono_melee_juggernaut` | `SOL23` | 23 | TANK/SUP | +40 (85%) | **41.4** (69%) | 15.7r | 26 | 445 | 12.6r | 22.0r | 0.80× |
| Hanharr | `hanharr_mono_berserker_2h` | `SCT23` | 23 | BRU/DPS-M | +43 (95%) | **53.7** (89%) | 12.1r | 15 | 468 | 4.3r | 3.6r | 0.36× |
| Hanharr | `hanharr_mono_zabrak_bruiser` | `SCT23` | 23 | ASS/CC | +40 (85%) | **40.4** (67%) | 16.1r | 19 | 514 | 5.9r | 5.0r | 0.37× |
| T3-M4 | `t3m4_mono_tactical_support` | `DRX23` | 23 | SKM/SUP | +39 (80%) | **6.2** (10%) | 104.8r | 26 | 422 | 6.6r | 6.7r | 0.06× |
| T3-M4 | `t3m4_mono_turret_controller` | `DRX23` | 23 | CC/DPS-D | +33 (50%) | **8.9** (15%) | 73.0r | 30 | 422 | 6.4r | 6.3r | 0.09× |
| G0-T0 | `g0t0_mono_aegis_controller` | `DRX23` | 23 | SUP/CC | +41 (90%) | **11.0** (18%) | 59.1r | 26 | 445 | 5.0r | 4.1r | 0.08× |
| G0-T0 | `g0t0_mono_saboteur_gunner` | `DRX23` | 23 | CC/DPS-D | +31 (40%) | **8.4** (14%) | 77.4r | 33 | 445 | 6.8r | 6.6r | 0.09× |
| HK-47 | `hk47_mono_crit_assassin` | `DRC23` | 23 | ASS/DPS-D | +42 (95%) | **75.1*** (125%) | 8.7r | 22 | 468 | 7.1r | 7.0r | 0.82× |
| HK-47 | `hk47_mono_heavy_repeater` | `DRC23` | 23 | DPS-D/BRU | +41 (90%) | **47.5*** (79%) | 13.7r | 26 | 468 | 7.1r | 7.5r | 0.52× |

## Synthèse par compagnon (meilleurs builds par phase)

| Compagnon | Early : max DPR (%Ex) · max TTL | Mid : max DPR (%Ex) · max TTL | Late : max DPR (%Ex) · max TTL | Late : meilleur TTL×DPR |
| :--- | :---: | :---: | :---: | :---: |
| Atton Rand | 27 (99%) · 6.9r | 90 (171%) · 6.6r | 99 (165%) · 6.3r | 0.76× |
| Bao-Dur | 32 (118%) · 9.8r | 72 (136%) · 7.2r | 68 (114%) · 10.9r | 1.05× |
| La Servante (Brianna) | 30 (108%) · 17.9r | 84 (159%) · 11.2r | 96 (160%) · 13.9r | 1.18× |
| Le Disciple (Mical) | 15 (54%) · 25.8r | 41 (78%) · 18.7r | 41 (69%) · 22.3r | 0.72× |
| Mira | 24 (88%) · 8.5r | 63 (120%) · 5.7r | 65 (109%) · 6.5r | 0.49× |
| Kreia | 10 (37%) · 5.4r | 30 (57%) · 3.3r | 32 (52%) · 3.6r | 0.18× |
| Visas Marr | 20 (72%) · 7.9r | 68 (129%) · 7.2r | 73 (121%) · 8.9r | 0.73× |
| Mandalore | 21 (78%) · 34.1r | 41 (78%) · 13.1r | 41 (69%) · 15.5r | 0.80× |
| Hanharr | 31 (113%) · 11.6r | 54 (102%) · 6.6r | 54 (89%) · 5.9r | 0.37× |
| T3-M4 | 13 (46%) · 9.4r | 12 (24%) · 5.7r | 9 (15%) · 6.6r | 0.09× |
| G0-T0 | 19 (68%) · 11.4r | 14 (27%) · 6.4r | 11 (18%) · 6.8r | 0.09× |
| HK-47 | 32 (116%) · 10.0r | 47 (89%) · 6.3r | 75 (125%) · 7.1r | 0.82× |

## Effet du retard de niveau (80 % d'XP) sur la moyenne des 39 builds

| Phase | Niveau compagnon | DPR moyen (sans → avec retard) | TTL boss moyen (sans → avec retard) |
| :--- | :---: | :---: | :---: |
| Early | 8 → 8 | 21.1 → 17.9 (-15%) | 11.5 → 9.8 (-15%) |
| Mid | 16 → 16 | 45.9 → 38.7 (-16%) | 7.6 → 6.5 (-14%) |
| Late | 26 → 26 | 49.2 → 42.0 (-15%) | 8.7 → 7.7 (-11%) |

## Analyse

**Early** (Exilé réf. 27.5 DPR / 9.3r)
- Plus fort DPR : `baodur_late_multi_veteran` 32 (118%) · `baodur_multi_juggernaut_saber` 32 (118%) · `hk47_mono_crit_assassin` 32 (116%).
- Plus durables : `mandalore_mono_heavy_gunner` 34.1r · `disciple_multi_armored_cleric` 25.8r · `mandalore_mono_melee_juggernaut` 22.0r.
- DPR correct mais fragiles (TTL < 5 r) : `atton_mono_sniper_gand` 16 DPR / 3.9r.
- Builds au-dessus du plafond DPR de la matrice Exilé (40) : aucun.
- Builds de combat sous 45 % du DPR Exilé : 1/28.

**Mid** (Exilé réf. 52.8 DPR / 5.6r)
- Plus fort DPR : `atton_multi_shadow_saber` 90 (171%) · `handmaiden_multi_jedi_blademaster` 84 (159%) · `baodur_multi_juggernaut_saber` 72 (136%).
- Plus durables : `disciple_multi_armored_cleric` 18.7r · `disciple_late_multi_archiviste` 16.4r · `mandalore_mono_heavy_gunner` 13.1r.
- DPR correct mais fragiles (TTL < 5 r) : `atton_mono_sniper_gand` 44 DPR / 2.6r · `kreia_mono_bond_support` 30 DPR / 2.9r · `atton_mono_gunslinger` 40 DPR / 3.1r.
- Builds au-dessus du plafond DPR de la matrice Exilé (77) : `atton_multi_shadow_saber` 90 · `handmaiden_multi_jedi_blademaster` 84.
- Builds de combat sous 45 % du DPR Exilé : 3/28.

**Late** (Exilé réf. 60.1 DPR / 7.7r)
- Plus fort DPR : `atton_multi_shadow_saber` 99 (165%) · `handmaiden_multi_jedi_blademaster` 96 (160%) · `atton_late_multi_tire_premier` 81 (134%).
- Plus durables : `disciple_late_multi_archiviste` 22.3r · `disciple_multi_armored_cleric` 20.8r · `mandalore_mono_heavy_gunner` 15.5r.
- DPR correct mais fragiles (TTL < 5 r) : `atton_mono_sniper_gand` 56 DPR / 3.0r · `atton_mono_gunslinger` 50 DPR / 3.3r · `kreia_mono_bond_support` 32 DPR / 3.6r.
- Builds au-dessus du plafond DPR de la matrice Exilé (96) : `atton_multi_shadow_saber` 99.
- Builds de combat sous 45 % du DPR Exilé : 5/28.

