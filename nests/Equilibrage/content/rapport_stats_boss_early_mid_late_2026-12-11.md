# Rapport — Stats des boss ennemis Early / Mid / Late

> Généré le 2026-12-11 par `tools/rapports_inbox.py`. Sources : `tools/dpr_data.json` (boss étalons), `tools/k2balance.py` (formules `autobalance.2da`, boss nommés), `tools/build_scripts.py` (traits runtime) et `documentation/ennemis_et_boss.md`.

Les tableaux datés du 11 décembre conservent les valeurs des outils à cette date. L’[audit du 13 décembre](#audit-du-13-décembre) vérifie les ressources installées et décrit le correctif des simulateurs.

## 1. Boss étalons du contrat (`dpr_data.json`)

| Phase | Niv. Exilé | PV | CA | RD | Atq | Att./rd | Dég./coup | Dég./rd brut (touche tout) | Vol | Réf | Vig |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Early | 8 | 120 | 20 | 2 | 19 | 2 | 15.0 | 30 | 20 | 16 | 19 |
| Mid | 16 | 400 | 29 | 5 | 28 | 3 | 25.0 | 75 | 29 | 25 | 27 |
| Late | 26 | 650 | 44 | 8 | 39 | 3 | 40.0 | 120 | 40 | 36 | 38 |

### Escouade d'élites (3× Set_3) — test de survie

| Phase | Atq | Att./rd (total) | Dég./coup | Dég./rd brut |
| :--- | :---: | :---: | :---: | :---: |
| Early | 15 | 4 | 11.0 | 44 |
| Mid | 23 | 5 | 17.0 | 85 |
| Late | 32 | 6 | 25.0 | 150 |

### Probabilité que le boss touche selon la CA du joueur

| Phase | Atq boss | CA 20 | CA 25 | CA 30 | CA 35 | CA 40 | CA 45 | CA 50 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Early | 19 | 95% | 75% | 50% | 25% | 5% | 5% | 5% |
| Mid | 28 | 95% | 95% | 95% | 70% | 45% | 20% | 5% |
| Late | 39 | 95% | 95% | 95% | 95% | 95% | 75% | 50% |

## 2. Formules d'autobalance (`k2balance.kotor2_enemy_stats`) au niveau de l'Exilé

### Soldat d'élite (Set_3)

| Niv. Exilé | Niv. effectif | PV | CA | RD | Atq | Dég./coup | Vig | Réf | Vol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 8 | 6 | 72 | 24 | 0 | 15 | 16.0 | 16 | 14 | 14 |
| 12 | 9 | 126 | 27 | 0 | 19 | 22.5 | 20 | 18 | 18 |
| 16 | 12 | 180 | 30 | 0 | 23 | 22.5 | 24 | 22 | 22 |
| 20 | 15 | 216 | 34 | 0 | 27 | 29.0 | 28 | 26 | 26 |
| 26 | 19 | 288 | 38 | 0 | 32 | 29.0 | 34 | 32 | 32 |
| 30 | 22 | 342 | 42 | 0 | 36 | 35.5 | 38 | 36 | 36 |

### Lieutenant / sous-boss (Set_4)

| Niv. Exilé | Niv. effectif | PV | CA | RD | Atq | Dég./coup | Vig | Réf | Vol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 8 | 6 | 120 | 26 | 2 | 17 | 20.0 | 17 | 15 | 15 |
| 12 | 9 | 168 | 29 | 5 | 21 | 28.0 | 21 | 19 | 19 |
| 16 | 12 | 240 | 33 | 5 | 25 | 36.0 | 25 | 23 | 23 |
| 20 | 15 | 312 | 37 | 8 | 29 | 36.0 | 29 | 27 | 27 |
| 26 | 19 | 408 | 42 | 8 | 35 | 44.0 | 35 | 33 | 33 |
| 30 | 22 | 480 | 46 | 8 | 39 | 44.0 | 39 | 37 | 37 |

### Boss majeur (Set_5)

| Niv. Exilé | Niv. effectif | PV | CA | RD | Atq | Dég./coup | Vig | Réf | Vol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 8 | 6 | 294 | 29 | 2 | 19 | 39.0 | 19 | 17 | 21 |
| 12 | 9 | 420 | 33 | 5 | 24 | 39.0 | 23 | 21 | 25 |
| 16 | 12 | 588 | 37 | 5 | 28 | 50.0 | 27 | 25 | 29 |
| 20 | 15 | 756 | 41 | 8 | 33 | 50.0 | 32 | 30 | 34 |
| 26 | 19 | 1008 | 47 | 8 | 39 | 61.0 | 38 | 36 | 40 |
| 30 | 22 | 1134 | 51 | 8 | 44 | 72.0 | 42 | 40 | 44 |

## 3. Boss nommés (presets `k2balance.NAMED_BOSS_PRESETS`)

| Boss | Niv. Exilé | Niv. eff. | PV | CA | RD | Atq | Dég./coup | Vig | Réf | Vol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| La Servante / Brianna (Telos 1v1) | 8 | 8 | 78 | 16 | 2 | 11 | 9.0 | 6 | 7 | 4 |
| Visas Marr (Ebon Hawk 1v1) | 11 | 10 | 110 | 23 | 5 | 15 | 14.0 | 9 | 12 | 11 |
| Kelborn / Bralor (Dxun 1v1 sans Force) | 15 | 14 | 150 | 26 | 5 | 20 | 20.0 | 15 | 12 | 10 |
| Atris (Telos Academie 1v1) | 24 | 21 | 252 | 43 | 8 | 32 | 30.0 | 34 | 33 | 34 |
| Darth Nihilus (Ravager) | 24 | 21 | 420 | 37 | 8 | 33 | 35.0 | 33 | 34 | 32 |
| Grande Bete d'Orage (Malachor Solo) | 26 | 24 | 480 | 30 | 8 | 35 | 45.0 | 36 | 24 | 22 |
| Darth Sion (Trayus 1v1 - 4 phases) | 28 | 26 | 1200 | 48 | 8 | 40 | 48.0 | 44 | 32 | 35 |
| Darth Traya (Noyau de Trayus 1v1) | 28 | 28 | 1180 | 51 | 8 | 42 | 55.0 | 42 | 40 | 58 |

## 4. Traits défensifs runtime (scaling continu sur le niveau de l'Exilé)

Formules du script `Ov_RefreshPassives` / `Ov_BestBossRD` (entières) et de `documentation/ennemis_et_boss.md` :

| Niv. Exilé | RD boss (`1+Niv/4`, max 8) | Vol Sith (`1+Niv/5`, max 6) | Rés. Force Sith (`10+1,4·Niv`) | Rés. Énergie soldats % (`5+Niv`, max 35) | Rés. Énergie Mando % (`30+1,5·Niv`, max 75) | RD bêtes (`1+Niv/2`, max 15) | Esquive assassins % (`10+0,5·Niv`, max 25) | Réf assassins (`1+0,15·Niv`, max 5) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 8 | 3 | 2 | 21 | 13 | 42 | 5 | 14 | 2 |
| 16 | 5 | 4 | 32 | 21 | 54 | 9 | 18 | 3 |
| 26 | 7 | 6 | 46 | 31 | 69 | 14 | 23 | 4 |

## 5. Points d'attention (écarts constatés entre sources)

| Phase | Niv. | PV étalon / Set_5 | CA étalon / Set_5 | RD étalon / k2balance / script | Atq étalon / Set_5 | Dég. étalon / Set_5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Early | 8 | 120 / 294 | 20 / 29 | 2 / 2 / 3 | 19 / 19 | 15 / 39 |
| Mid | 16 | 400 / 588 | 29 / 37 | 5 / 5 / 5 | 28 / 28 | 25 / 50 |
| Late | 26 | 650 / 1008 | 44 / 47 | 8 / 8 / 7 | 39 / 39 | 40 / 61 |

- Les boss étalons du simulateur sont des **valeurs de contrat arrondies**, pas la sortie brute de la formule Set_5 ; les écarts ci-dessus sont à connaître avant de comparer un chiffre simulé à un boss réel.
- La RD de boss diffère selon la source : `k2balance` la fixe par paliers (2 / 5 / 8), le script de jeu calcule `1 + Niv/4` (3 / 5 / 7 à Niv. 8 / 16 / 26, plafond 8 atteint au Niv. 28), l'étalon `dpr_data.json` suit les paliers. À arbitrer.

## Audit du 13 décembre

Les **650 PV, CA 44 et RD 8** proviennent du scénario fixe `late`. Le calcul `650 / 293 = 2,22` mesure ce scénario. Tirer de ce résultat une conclusion sur Sion ou Traya mélangeait le scénario de calibration et les rencontres. [Données de l’étalon](../../../tools/dpr_data.json#L32) · [Guide du lanceur](../documentation/simulations_rapides.md).

### Ressources du jeu

| Rencontre | Module et resref vérifiés | Set | `MaxHitPoints` brut | Repère d’observation |
|---|---|---:|---:|---|
| Sion, duel de Trayus | `903mal.mod` → `n_darthsion002` | 4 | 22 | Au N31, StrategyWiki donne 488 PV pour une barre sans Persuasion. Les réussites réduisent la CON et les PV. Quatre phases. |
| Traya, Noyau de Trayus | `904mal.mod` → `n_darthtraya001` | 5 | 50 | Au N31, StrategyWiki donne 1 180 PV et CA 51 à l’ouverture. Une deuxième phase fait apparaître trois sabres. |
| Sabres flottants | `904mal.mod` → `c_lightsaber001` à `003` | 4 | 39 chacun | Leur contribution dépend de la façon de terminer la seconde phase. |

Les champs `.utc` ont été lus avant exécution du scaling. Le profil de Sion avec 1 200 PV est un scénario cumulé conservé pour comparaison. La référence N31 va jusqu’à `488 × 4` PV de barres avant les seuils de transition et l’effet de Persuasion. Le profil de Traya reprend les 1 180 PV de l’ouverture dans le scénario de comparaison au N28. [Duel de Sion](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Academy_%28Top%29#Darth_Sion) · [Duel de Traya](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Core#Darth_Traya).

L’`autobalance.2da` de l’installation Steam concorde avec celle de l’Override généré. Le paquet TSLPatcher contient la table avant patch et applique deux changements au **Set 5** lors de l’installation. Le multiplicateur de PV passe de **0,80 à 0,95**, celui des dégâts de **0,175 à 0,155**. Le **Set 4** garde **0,70 / 0,135**. Les multiplicateurs d’attaque, CA, sauvegardes et niveau sont identiques à la référence TSLRCM. Ces écarts portent sur les coefficients. Les PV finaux dépendent aussi de la créature et du scaling moteur. [Patch d’installation](../../../installer/tslpatchdata/changes_fr.ini#L14036) · [Générateur de la table](../../../tools/build_overhaul.py#L2051).

Les templates d’Atris (`262tel.mod`, `n_darthtraya001` et `002`, tag `Atris`) et de Nihilus (`852nih.mod`, `n_darthnihilu001`) portent également le Set 5. Une modification de cette ligne affecterait plusieurs rencontres. Le resref `n_darthtraya001` doit être lu dans son module pour identifier la créature.

### Comparaison au niveau 26

La RD passive du modèle Set 4/5 est désormais **3 / 5 / 7** aux niveaux 8 / 16 / 26, conformément à `Ov_BestBossRD`. Les étalons de régression gardent leurs propres valeurs. À partir du même archétype Set 5 N26, la 2DA avant patch donne **840 PV**, contre **1 008** avec les coefficients appliqués par l’installateur. [Modèle d’archétypes](../../../tools/k2balance.py) · [RD passive](../../../tools/build_scripts.py#L732).

| Cible (PV / CA / RD) | Disrupteur avec / sans le bonus de crit. III | Double sabre | Duel |
|---|---:|---:|---:|
| Étalon Late (650 / 44 / 8) | 2,22 / 2,86 | 3,12 | 6,61 |
| Archétype Set 4 (408 / 42 / 7) | 1,38 / 1,77 | 1,92 | 4,07 |
| Archétype Set 5 (1 008 / 47 / 7) | 3,41 / 4,38 | 4,75 | 10,06 |
| Sion, repère cumulé (1 200 / 48 / 8) | 4,10 / 5,28 | 5,76 | 12,20 |
| Traya, repère d’ouverture (1 180 / 51 / 8) | 4,25 / 5,48 | 5,66 | 12,00 |

Temps d’attaque en rounds, avec équipement automatique et buffs de build actifs. Sur l’archétype Set 5, le disrupteur passe de **3,41** à **4,38** si le point de multiplicateur simulé de *Tir Assassin III* est retiré. Sur les repères Sion et Traya, le double sabre passe de **5,76/5,66** à **13,16/12,94** sans ses buffs. Le TTK sur Traya mesure uniquement l’ouverture et le TTK de Sion agrège les quatre phases en une réserve. [Comparaison des builds](rapport_builds_monoclasses_compagnons_2026-12-12.md).

Avec les minima révisés de **10 rounds de combat** et **5 rounds de survie sans soin**, le disrupteur sur le Set 5 N26 manque les deux seuils (4,38 / 2,60 rounds sans le bonus de critique). Duel les atteint (10,06 / 7,20), tout comme Vibro (19,05 / 6,22). Une hausse des PV du boss allongerait le temps pour le vaincre et laisserait le TTD identique à dégâts entrants constants. Relever les PV, la CA et les défenses en jeu par phase avant d’arbitrer un changement. [Contrat actuel](../documentation/contrat_mathematique.md#1-cibles-dpr-nets--durées-de-boss-ttk) · [Scanner tactique](../../../tools/build_scripts.py#L4372).

