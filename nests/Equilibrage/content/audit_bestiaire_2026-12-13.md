# Audit des ennemis du début à la fin de KotOR II

**Les gros écarts se concentrent sur des rencontres précises.** Les ennemis standards et les élites se recouvrent en PV, mais la CA, les attaques et le nombre d’adversaires les distinguent. Parmi les boss Set 5 ramenés au même niveau 28, on passe de **297 PV projetés pour Atris** à **2 768 pour Nihilus**. Traya est à **1 200 PV à l’ouverture**. Ces différences sont déjà présentes dans les templates et sont amplifiées par l’autobalance. La Grande Bête d’Orage pose un problème différent, avec des coups qui peuvent faire tomber l’Exilé avant le seuil de cinq rounds.

L’[audit des scripts de boss](audit_scripts_boss_2026-12-13.md) prolonge ces projections de barre avec les remises à plein d’Atris, Sion et Traya, ainsi que l’effet du sacrifice de Visas sur Nihilus.

L’[audit des rencontres](audit_rencontres_2026-12-13.md) couvre aussi les hostiles déclenchés par script, les soins, les contrôles et les rôles imposés au joueur. Il inclut **cinq Maalraas de Dxun de faction hostile 3** en plus des 872 placements de faction 1 étudiés ici.

## Données et méthode

- **Installé.** Lecture de `Modules/*.mod`, des RIM de base, de l’Override et de l’`autobalance.2da` effective. Pour chaque placement `.git`, le CSV indique le module, le resref, la source du `.utc`, la faction, le Set et les champs bruts. Le scan trouve **1 902 placements** sur **91 modules**, dont **872 hostiles par défaut**, sur **182 couples module/template**. Trois placements restent non résolus. Les créatures qui deviennent hostiles sur événement, dont plusieurs grands boss, sont traitées dans l’échantillon nommé. [Inventaire CSV](audit_bestiaire_2026-12-13.csv).
- **PV projetés.** Les PV de base du calcul sont le champ `HitPoints` du `.utc`. Pour les Set 1 à 3, le multiplicateur de base est `max(1, floor((N + 1) × vpmult) − 1)`. Pour les Set 4 et 5, il est `max(1, round(N × vpmult) − 1)`. On ajoute le modificateur de CON et le bonus éventuel de Robustesse par niveau effectif de la créature. Le niveau d’entrée reste une hypothèse puisque l’ordre des planètes et le moment du spawn varient. Le modèle reconstitue exactement 12 relevés sélectionnés avec leurs données de base correspondantes, dont Atris, Vrook, Sion, Traya et Nihilus vanilla. [Formules de référence](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Autobalance).
- **Pression de combat.** Les simulations traitent séparément les archétypes et les exemples nommés. Le critère de boss est **10 rounds minimum pour vaincre et 5 rounds de survie de l’Exilé sans soin**. À partir de ces seuils, une durée longue reste admissible. Les phases, soins, dialogues, comportements d’IA, alliés et équipements spécifiques demandent une mesure en jeu. [Contrat actuel](../documentation/contrat_mathematique.md#1-cibles-dpr-nets--durées-de-boss-ttk).

## Standards et élites

| Set des templates hostiles placés | Placements | PV médians au N12 | PV médians au N20 | PV au N28, 10e–90e percentile | Médiane N28 |
|---|---:|---:|---:|---:|---:|
| 0, fixes | 69 | 9 | 9 | 6–10 | 9 |
| 1, faibles | 171 | 63 | 108 | 103–209 | 153 |
| 2, standards | 322 | 63 | 108 | 120–216 | 153 |
| 3, élites | 257 | 72 | 123 | 153–267 | 174 |
| 4, lieutenants et sous-boss | 52 | 99 | 177 | 129–297 | 255 |
| 5, boss majeurs | 1 | 171 | 297 | 423 | 423 |

Les mêmes placements sont projetés à chaque niveau pour isoler la montée de niveau. Les valeurs sont pondérées par le nombre de placements. À N28 le Set 3 n’a que **14 % de PV médians de plus** que le Set 2 et le Set 4 chevauche les deux. Le seul Set 5 hostile dès le placement est le Zakkeg. L’échantillon nommé ci-dessous élargit la couverture aux changements de faction et apparitions scénarisées.

| Zone et niveau de comparaison | Set 2, médiane PV | Set 3 | Set 4 |
|---|---:|---:|---:|
| Péragus / Harbinger, N6 | 23 | 19 | — |
| Telos, N12 | 27 | 72 | — |
| Nar Shaddaa, N16 | 90 | 102 | 66 |
| Dantooine, N20 | 93 | 138 | 207 |
| Dxun / Onderon, N20 | 105 | 123 | 132 |
| Korriban, N24 | — | 153 | — |
| Ravageur, N28 | 174 | 174 | 255 |
| Malachor, N30 | 237 | 215 | 290 |

Ces niveaux servent de points de comparaison. Le préfixe de module regroupe les placements d’une zone, quelle que soit la branche de quête. Les inversions existent jusque dans une seule zone. Sur le Ravageur, Set 2 et Set 3 ont la même médiane de PV. À Trayus N30, le relevé de l’assassin Set 2 donne **237 PV, CA 35 et +27/+25 d’attaque**, contre **246 PV, CA 41 et +32/+30** pour l’élite Set 4. Ses dégâts listés avant critique sont aussi environ triples. Pour les standards et élites, le budget de rencontre doit donc suivre le nombre d’adversaires actifs, leur précision et leurs attaques. Les défenses familiales changent encore le résultat. À N28, un Mandalorien qui reçoit la résistance Énergie/Feu du mod réduit ces dégâts de **72 %**, ce qui équivaut à multiplier par **3,57** les PV à retirer avec ce type de dégâts avant les autres défenses. [Relevé de Trayus](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Academy) · [Prédicats du bestiaire](../../../tools/build_scripts.py#L740).

## Pression des archétypes à chaque étape

Chaque cellule donne les rounds pour tuer un adversaire seul avec `exile_vibro`, équipement optimisé et buffs personnels disponibles. Les chiffres de dégâts entrants utilisent les bases synthétiques de `k2balance`, 1 attaque pour les Set 1/2, 2 pour les Set 3/4, 3 pour le Set 5. Le multiplicateur de dégâts du banc d’essai suit `max(1, ceil((N − 1) × damagemult))`, avec les facteurs installés. Le modèle générique historique de `k2balance` ajoute un point à ce multiplicateur. C’est une source d’écart entre ses TTD et ceux de cet audit, indépendante des PV. [Matrice des trois builds](audit_bestiaire_combat_2026-12-13.csv) · [Formule des dégâts](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Autobalance#Damage).

| Niv. Exilé | Set 1 | Set 2 | Set 3 | Set 4 | Set 5 | Survie sans soin face au Set 5 |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 1,44 | 2,52 | 3,89 | 6,98 | 32,58 | 4,55 |
| 12 | 1,53 | 2,14 | 2,75 | 4,47 | 14,62 | 3,35 |
| 16 | 1,88 | 2,63 | 3,38 | 4,94 | 14,38 | 3,73 |
| 20 | 2,23 | 3,12 | 4,01 | 6,48 | 17,54 | 4,45 |
| 24 | 2,52 | 3,53 | 4,53 | 7,26 | 17,46 | 8,04 |
| 26 | 2,69 | 3,76 | 4,84 | 7,71 | 19,05 | 8,56 |
| 28 | 2,85 | 4,00 | 5,14 | 8,78 | 21,01 | 6,60 |
| 30 | 2,83 | 3,96 | 5,09 | 8,06 | 19,04 | 7,11 |

Le saut Set 4 → Set 5 dans ce banc d’essai est en partie construit par les bases choisies. Au N28, **456 → 1 092 PV**, **CA 44 → 49**, RD 8 dans les deux cas, **2 → 3 ripostes**. Sur ce même Set 5 au N28, Duel donne **10,63 / 7,20** rounds (TTK / TTD) et le disrupteur **4,56 / 2,77**, sans le point de multiplicateur simulé de *Tir Assassin III*. Le modèle donne des écarts de survie importants entre builds sur les mêmes ennemis. Les attaques, critiques et défenses spécifiques des rencontres restent à relever avant de déduire un changement de stats du seul modèle.

## Rencontres nommées

La colonne « sans patch Overhaul » applique la 2DA TSLRCM de référence au `.utc` indiqué, en conservant ses attributs bruts. La colonne « installé » applique celle lue dans l’Override. Les CA relevées viennent des fiches de rencontre et servent de contexte. Les PV sont ceux de la barre projetée au spawn, avant les actions scénarisées.

| Rencontre et niveau | Module, template | Set | PV sans patch Overhaul → installé | CA relevée et facteur de combat |
|---|---|---:|---:|---|
| HK-50 de Telos, N12 | `261tel` · `n_hk50_002` | 4 | 117 → **117** par droïde | CA 27. Trois HK-50 font 351 PV cumulés avant réparations. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Polar_Plateau) |
| Visas, N12 | `003ebo` · `visascut`, profil de comparaison | 3 | 182 → **182** | CA 27. Le relevé du duel indique une fin à mi-barre. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Visas) |
| Zakkeg, N19 | `402dxn` · `c_zakkeg002` | 5 | 252 → **279** | CA 38. Défenses physiques d’apex. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Jungle) |
| Matriarche kinrath, N23 | `604dan` · `g_kinrath_mom` | 5 | 306 → **342** | Bête avec des créatures alentour. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Crystal_Cave) |
| Vrook, N24 | `602dan` · `npc_vrook` | 5 | 324 → **360** | CA 47 et forme évolutive. Le relevé indique des soins de 70 PV après la mi-vie. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Defense_of_Khoonda#Lost_Jedi) |
| Azkul, N24 | `602dan` · `npc_azkul` | 5 | 324 → **360** | CA 44 dans le relevé. Affrontement de groupe à Khoonda. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Defense_of_Khoonda) |
| Kavar, N25 | `506ond` · `npc_kavar` | 4 | 225 → **225** | CA 41. Le relevé donne 261 PV et CON 22, contre CON 18 dans le `.utc`. Recalculer avec CON 22 donne bien 261. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Royal_Palace) |
| Atris, N28 | `262tel` · `n_darthtraya002` | 5 | 252 → **297** | CA 43. Le contexte du duel sur Telos prime sur le nom du resref. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Telos) |
| Nihilus, N29 | `852nih.mod` · `n_darthnihilu001` | 5 | 2 368 → **2 868** | CA 48 dans le relevé vanilla. La ressource Vanilla `852nih_s.rim` donne **1 004 PV avant patch de table**. Le `.mod` TSLRCM monte `HitPoints` de **38 à 100**. Le sacrifice de Visas réduit les PV restants en cours de combat. [Scripts du duel](audit_scripts_boss_2026-12-13.md#nihilus-ravageur-852nih) |
| Grande Bête d’Orage, N29 | `902mal` · `c_stormbeast004` | 5 | 387 → **432** | CA 38. Le relevé vanilla présente une moyenne de **181 dégâts physiques** par coup et un cri affaiblissant. Le multiplicateur de dégâts reste **5** à ce niveau dans les deux tables. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Depths#Storm_Beast_Pen) |
| Sion, N28 | `903mal` · `n_darthsion002` | 4 | 444 → **444** | Quatre phases. **1 335 à 1 776 PV de barres cumulées** selon Persuasion, avant les seuils de transition. Au N26, la projection est **1 201 à 1 600**. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Academy_%28Top%29#Darth_Sion) |
| Traya, N28 | `904mal` · `n_darthtraya001` | 5 | 1 050 → **1 200** | Première barre. Au N31 du relevé CA 51, le calcul donne **1 180 → 1 300 PV**. Les trois sabres sont Set 4, **743 PV projetés chacun au N28**. La sortie de phase peut emprunter plusieurs voies. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Core) |

Le `.utc` d’Azkul de `602dan.mod` reproduit le relevé de stats publié. Le `npc_azkul` de `601dan.mod` correspond à une autre variante, Set 3 et 100 PV de base. Comme pour Nihilus, le module et l’étape de quête font partie de l’identité de la cible. Les presets manuels actuels de `balance.py` peuvent servir à reproduire une comparaison historique. Pour Nihilus en particulier, le preset à **420 PV** est à écarter des analyses de la rencontre installée.

## Diagnostic et ordre de vérification

| Priorité | Test à faire et effet à mesurer |
|---|---|
| **Atris et duels courts** | Au N28, le test avec CA 43 et RD 8 donne **2,89 rounds** pour une barre de 297 PV. Les [scripts d’Atris](audit_scripts_boss_2026-12-13.md#atris-académie-secrète-de-telos-262tel) montrent deux segments joués par l’Exilé, soit environ **5,61 rounds d’attaque** à 102,7 DPR nets avant les transitions. C’est la durée de ces deux segments qu’il faut vérifier. |
| **Grande Bête et survie** | Une sensibilité avec deux coups à 181 avant défenses donne **4,37 rounds** de survie au build Duel N29, sans compter le cri. Le chantier est [en réserve](../choices.md#grande-bête-dorage). |
| **Nihilus, Sion, Traya** | Mesurer par phase. Nihilus cumule une grosse base TSLRCM et le gain Set 5. Sion dépend de la Persuasion et Traya des voies de la phase des sabres. À N28, un point de multiplicateur entier de PV donne **+100 PV à Nihilus pour +9 à Atris**. Une hausse uniforme du Set 5 accentuerait donc cet écart absolu. |
| **Standards et élites** | Vérifier les groupes du Ravageur et de Malachor, puis un échantillon de Telos et Dxun. Mesurer le TTK de la première cible, le temps pour vider le groupe et le TTD sans soin sur les dégâts de tous les attaquants encore actifs. Des PV similaires peuvent convenir si la pression et les réponses tactiques diffèrent. |

**Priorité de design.** Traiter séparément les duels trop courts et les pics qui font tomber l’Exilé sous cinq rounds. À PV, CA et RD identiques, une hausse de PV prolonge le TTK sans améliorer l’autonomie. Les projections justifient des vérifications ciblées avant un changement de la table globale. [Plan de validation](../plan.md#durées-des-combats-de-boss).

## Rejouer l’inventaire et le banc d’essai

Depuis la racine du dépôt, avec PyKotor dans la `.venv`.

```powershell
.\.venv\Scripts\python.exe nests\Equilibrage\content\audit_bestiaire.py `
  'C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II' `
  nests\Equilibrage\content\audit_bestiaire_2026-12-13.csv `
  --combat nests\Equilibrage\content\audit_bestiaire_combat_2026-12-13.csv
```
