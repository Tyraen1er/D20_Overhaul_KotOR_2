# Tester rapidement les builds

Depuis la racine du dépôt, lance `tools/balance.py` avec Python 3.11 ou plus. Le lanceur utilise les données du dépôt et la bibliothèque standard de Python.

```powershell
.\.venv\Scripts\python.exe tools\balance.py --list
.\.venv\Scripts\python.exe tools\balance.py --list-bosses
.\.venv\Scripts\python.exe tools\balance.py exile_disrupteur atton_disrupteur --levels 26 --assassin-crit 1 0
.\.venv\Scripts\python.exe tools\balance.py --levels 26 --boss etalon --dpr 293 227.1
```

`--assassin-crit 1 0` teste +1 puis +0 au multiplicateur pour *Tir Assassin III*. Ce réglage compare deux hypothèses du simulateur historique. `--dpr` utilise des dégâts nets déjà calculés pour obtenir le temps d’attaque. Les valeurs historiques 293 et 227,1 donnent **2,22** et **2,86 rounds** sur les 650 PV de l’étalon Late. Sélectionne un build pour recalculer son DPR avec la CA et la RD de chaque cible.

Le simulateur applique désormais la RD physique et blaster main par main. Les armes à dégâts imparables, ioniques et soniques la traversent. Les études chiffrées historiques ci-dessous incluent des essais qui appliquaient une RD uniforme. [Comparaison des pistolets et fusils](../content/rapport_mono_vs_jedi_2026-12-13.md#duel-ambidextrie-et-fusils)

Le lanceur compte Visée et Tir de précision selon les niveaux d’Éclaireur dans le build. Les rangs automatiques s’ajoutent au calcul du tir et occupent zéro choix de don. [Comparaison de Mira et Atton](../content/rapport_mono_vs_jedi_2026-12-13.md#mira-et-atton-avec-les-mêmes-familles-darmes)

## D’où venaient les 293 DPR du disrupteur

Le calcul historique utilisait un fusil à 18–20 ×3 et une RD uniforme sur toutes les armes. Le catalogue de travail utilise le fusil validé à 20 ×3 et applique la RD par type de dégâts. Avec le preset actuel au N26 face à CA 44/RD 8, le modèle estime **154,2 DPR** à +0 et **175,0 DPR** à +1 pour Tir Assassin III.

Le preset au **N26**, Sentinelle 15 / Maître d’armes 11, se calculait sur l’étalon **CA 44, RD 8**, avec équipement optimisé, buffs actifs et **0 % d’attaque sournoise**. Vitesse III donnait **3 tirs par round** et le bonus d’attaque **+48** atteignait **95 % de touches**. Maniement d’Arme Lourde III ajoutait `2 × 13 = 26` dégâts via la DEX. L’ancien calcul multipliait ces 26 dégâts, les 6,5 du fusil, les +2 de spécialisation et les +4 de Tir de précision III. Le chargeur d’ions ajoutait 3 dégâts hors multiplicateur. [Preset](../content/build_presets.toml#L346)

Dans cet essai historique, le fusil partait de **18–20 ×3**. Tir de sniper III passe la plage de 3 à **12 faces sur 20 (9–20)**. La lunette choisie est **Précision T3 (+3 attaque)**. Avec le **×4** donné par le réglage de Tir Assassin III, un tir normal vaut `38,5 + 3 − 8 = 33,5` dégâts nets et un critique `4 × 38,5 + 3 − 8 = 149`. Cela donne `3 × 0,95 × (0,40 × 33,5 + 0,60 × 149) = 293,0`. [Calcul critique](../../../tools/dpr_check.py#L1281).

| Réglage ou build au N26 | Tirs ou coups/round | DPR | Survie sans soin sur l’étalon |
|---|---:|---:|---:|
| Fusil disrupteur, ×4 simulé | 3 | 293,0 | 4,21 rds |
| Fusil disrupteur, ×3 natif seul | 3 | 227,1 | 4,21 rds |
| Sabre double, Maître d’armes | 4 | 208,3 | 5,90 rds |
| Répéteur lourd | 4 | 173,8 | 7,20 rds |
| Sabre de duel | 2 | 98,3 | 12,14 rds |

Avec les autres paramètres du premier scénario identiques, retirer Vitesse III ramène le fusil à **97,7 DPR** et employer le tir normal à la place du Tir de sniper donne **144,9 DPR**. Le quatrième point de multiplicateur explique **65,9 des 84,7 DPR** d’avance sur le sabre double.

Le script antérieur à la refonte pouvait ajouter un effet perforant après un impact avec dégâts. Dans la situation isolée du preset historique, son jet utilise les **3 faces de base** du fusil, soit **15 % de déclenchement par impact éligible** hors embuscade ou autre déclenchement forcé. Le calcul à 293 applique pour sa part le point supplémentaire de multiplicateur aux critiques élargis par Tir de sniper III. Les 293 DPR sont une estimation du simulateur historique.

### Comparaison avec les armes lourdes de mêlée

Le Maniement d’Arme Lourde III applique `2,5 × mod. FOR` en mêlée et `2 × mod. DEX` à distance. Le multiplicateur de critique reste celui de l’arme. Avec Coup critique III et Acéré, la hache gamorréenne atteint **16–20 ×3**, la vibro-épée **11–20 ×2**. Le disrupteur atteint **9–20 ×3** avec Tir de sniper III et sa lunette de précision. [Coefficients de caractéristique et de critique](../../../tools/dpr_check.py#L1224).

Sur l’étalon N26, les variantes FOR de Gardien 15 / Maître d’armes 11 en bure avec Vitesse III et Talent de Force III, dérivées de `exile_vibro`, atteignent **185,1 DPR (vibro-épée)**, **180,7 (hache gamorréenne)** et **161,9 (pique de Force)** avec Déluge III. Ce sont les meilleurs résultats de ces variantes parmi les trois attaques actives testées, en prenant les armes de base et leurs améliorations accessibles. En neutralisant les critiques dans le modèle, la vibro-épée conserve **150,1 DPR** et le fusil **95,5 DPR**, hors effets scriptés. La première tire son rendement de **39,5 dégâts nets sur un coup normal et quatre attaques par round**, le second de sa plage et de son multiplicateur de critique.

### Sensibilité à la plage de critique de base

Au N26, sur l’étalon CA 44 et RD 8, j’ai conservé le build du fusil et testé les couples lunette/pack accessibles au niveau dans les données de l’établi. Une lunette de sniper avec **Acéré** laisse le fusil à **95 % de touches** sur cette CA. Pour les plages 18–20 et 19–20, les meilleurs couples testés utilisent `u_r_targ_01` et `u_r_powe_14`. Ce dernier est fabricable à partir de N20 avec **Informatique 30**. [Améliorations et établi](../../../csv/fr/Kotor%202%20-%20rééquilibrage%20-%20Craft.csv).

| Plage de base du fusil | Départ équipé comme dans le test à 293, ×3 natif / ×4 simulé | Meilleur couple testé, ×3 natif / ×4 simulé |
|---|---:|---:|
| 18–20 | 227,1 / 293,0 | 270,8 / 353,0 |
| 19–20 | 183,3 / 227,1 | 209,5 / 264,3 |
| 20 | 139,4 / 161,3 | 150,3 / 177,8 |

Avec Acéré et Tir de sniper III, retirer une face à la plage de base retire cinq faces à la plage finale. Une base **19–20** place le fusil à **209,5 DPR natifs** avec les meilleures pièces testées, au niveau du sabre double à **208,3**. Le résultat avec ×4 sert à mesurer la sensibilité à Tir Assassin III. Le script utilise sa propre plage de déclenchement. À 19–20 avec Acéré et en tir régulier, son jet utilise quatre faces, soit **20 % par impact éligible**. Le DPR obtenu avec ses dégâts perforants reste à relever en jeu.

En mêlée, passer la vibro-épée de 19–20 à 20 ramène sa variante Déluge III de **185,1 à 167,6 DPR**. La hache gamorréenne et la pique de Force commencent déjà à **20**. Une baisse générale de plage retire donc surtout du rendement à la vibro-épée parmi ces trois armes. Le coefficient de caractéristique, les coups normaux et le nombre d’attaques restent identiques dans cet essai.

### Règle proposée pour les armes lourdes

Essai au N26 sur CA 44 et RD 8 avec Vitesse III et Talent de Force III. Pour chaque arme et chaque plage, le tableau retient le meilleur DPR parmi Coup critique/Tir de sniper, Déluge/Tir rapide et Attaque en puissance/Décharge d’énergie, avec les améliorations accessibles. Les colonnes principales utilisent le multiplicateur natif. L’essai touche uniquement la plage de base.

| Arme 2M | Profil actuel, plage × multiplicateur | DPR actuel | DPR avec plage de base 20 |
|---|---|---:|---:|
| Pique de Force | 20 ×3 | 161,9 | 161,9 |
| Hache gamorréenne | 20 ×3 | 180,7 | 180,7 |
| Vibro-épée | 19–20 ×2 | 185,1 | 167,6 |
| Carabine blaster | 19–20 ×2 | 158,5 | 144,1 |
| Fusil blaster | 19–20 ×2 | 198,4 | 181,8 |
| Arbalète wookie | 20 ×3 | 193,8 | 193,8 |
| Fusil disrupteur | 18–20 ×3 | 270,8 | 158,5 |
| Fusil à ions | 19–20 ×3 | 199,5 | 151,6 |
| Fusil sonique | 18–20 ×2 | 171,7 | 137,1 |

La règle viserait les **armes 2M de Maniement d’Arme Lourde**. Un 20 de base donne encore **16–20** avec Acéré et l’attaque critique III. Les répéteurs relèvent de la Haute Cadence, et les pistolets et le blaster lourd de la catégorie 1M. Le laser de forage évolué appartient aux 2M dans la taxonomie installée. Il a sa propre variante de Péragus à 19–20 et reste hors de la matrice des armes génériques. La plage d’une arme retenue doit suivre son type de base et sa variante de maniement à une main. La baisse de plage du fusil blaster touche aussi le fusil d’Azkul `propbr03`. [Taxonomie du mod](../../../tools/weapon_taxonomy.py#L65).

**Les deux fusils Tactique sont des exceptions possibles.** Leur plage alimente le jet d’étourdissement de Tir Tactique II–III. Avec Acéré et à impact éligible, ramener les deux à 20 fait passer le jet préalable à la sauvegarde de **20 % à 10 %** pour le fusil à ions et de **30 % à 10 %** pour le fusil sonique. La chance de jet est distincte de celle du critique natif. [Jet d’étourdissement de Tir Tactique](../../../tools/build_scripts.py#L1860).

Sur le fusil disrupteur à 20, le réglage de multiplicateur de Tir Assassin III donne **177,8 DPR** au lieu de **353,0**. Le **pistolet disrupteur**, en 1M, conserve **168,2 DPR natifs et 247,7 avec le +1 simulé**. Le résultat du pistolet justifie de mesurer le déclenchement réel du rang III sur les deux disrupteurs. [Statistiques de base validées](#proposition-de-statistiques-darmes-de-base).

### Comparaison des postures à N26 avec la règle proposée

Même étalon CA 44 et RD 8, buffs des builds actifs et meilleurs couples d’améliorations pour le DPR parmi les pièces accessibles dans le modèle. Test des trois attaques actives. Le cristal personnel occupe un emplacement sur le sabre principal. La plage à 20 s’applique aux sept armes lourdes courantes hors Tactique dans cet essai. Tir Assassin III est neutralisé pour mesurer les dégâts natifs des disrupteurs.

| Posture ou build | Meilleur DPR à l’arme de la variante testée |
|---|---:|
| Haute Cadence, sabre double en bure | **221,7** |
| Ambidextrie, sabre et sabre court en bure | **199,1** |
| Arme Lourde, arbalète wookie en bure | **193,8** |
| Haute Cadence, répéteur lourd en armure légère | **188,1** |
| Duel offensif, sabre simple en bure | **187,4** |
| Arme Lourde, fusil blaster ou hache gamorréenne en bure | **181,8 / 180,7** |
| Duel à distance, pistolet disrupteur en bure | **168,2** |
| Arme Lourde, vibro-épée, pique de Force, disrupteur ou carabine en bure | **167,6 / 161,9 / 158,5 / 144,1** |
| Duel défensif, sabre simple en armure légère | **134,7** |
| Arme Lourde, vibro-épée en armure lourde | **73,3** |

Les exceptions de Tir Tactique donnent **199,5 DPR au fusil à ions** et **171,7 au sonique** avec leurs plages actuelles. La liste montre l’offensive d’arme. Sur le même étalon, le preset `exile_force` obtient **157,9 dégâts par lancer pour Mise à mort III à 51 PF**, ou **129,7 par cible pour Tempête de Force III à 56 PF**. La réserve de PF détermine combien de temps ces pouvoirs peuvent être lancés à ce rythme.

Le meilleur profil 2M à plage 20, l’arbalète, reste à **environ 13 % sous le sabre double** et à **3 % sous les deux sabres**. Le passage de la vibro-épée de la bure à l’armure lourde la fait passer de **quatre à deux attaques** dans les variantes testées. La survie simulée sur l’étalon passe de **7,19 à 14,21 rounds**. L’écart d’armure et de cadence influence davantage sa position que sa seule plage de critique.

### Ambidextrie avec Raffinement Gamorréen

La comparaison précédente inclut déjà des spécialisations de caractéristique, dont Gamorréen III sur les profils de mêlée et Techniques Echanis III sur les profils de tir. Le profil à deux sabres utilisait un sabre standard et un sabre court. Ce test supplémentaire équipe l’Exilé de deux armes adaptées au N26, sans armure, sur le même étalon avec Gamorréen III, Ambidextrie III et les spécialisations de famille au rang III. Pour les deux sabres doubles, le cristal personnel occupe un emplacement de l’arme principale et les cristaux ordinaires sélectionnés sont distincts.

| Équipement converti | DPR natifs avant la proposition | DPR natifs avec plage 20 sur les armes lourdes visées |
|---|---:|---:|
| Deux sabres doubles | 181,0 | 181,0 |
| Deux répéteurs lourds | 159,8 | 159,8 |
| Deux vibrolames doubles | 151,9 | 151,9 |
| Deux répéteurs standards | 118,5 | 118,5 |
| Deux fusils disrupteurs | 204,0 | 112,5 |

Le rang II débloque la conversion. Le rang III porte le bonus de FOR à +3 et donne l’immunité mentale. Les tirs de l’Exilé avec Gamorréen restent basés sur la DEX. Les deux répéteurs lourds ont produit 159,8 DPR aux rangs II et III. Le script applique la branche Ambidextrie avec deux armes équipées. Ajouter Maniement Haute Cadence III a donné les mêmes DPR, CA et attaques sur les trois attaques actives testées avec les sabres doubles et les répéteurs. Tir Pénétrant III conserve ses +5 dégâts. Tir d’Assaut III et l’arme HC adaptée en main principale peuvent chacun ajouter une attaque, dans la même limite de +2 que Vitesse III. Avec Vitesse III, les paires testées ont quatre attaques ordinaires, cinq avec Déluge ou Tir rapide. [Choix de la posture et bonus d’attaque](../../../tools/build_scripts.py#L898) · [Calcul de la cadence](../../../tools/dpr_check.py#L1311).

À statistique et équipement de départ comparables, le sabre double dans son maniement natif atteint 221,7 DPR contre 181,0 pour la paire adaptée. Le répéteur lourd natif avec Gamorréen III atteint 157,3 contre 159,8 pour la paire adaptée. Le répéteur lourd natif du tableau précédent atteint 188,1 avec Techniques Echanis III et l’équipement du profil en armure légère. Les deux fusils disrupteurs adaptés héritent de la plage de leur type à deux mains. L’option de simulation à +1 multiplicateur fait passer cette paire de 266,5 à 130,0 avec la plage proposée. Les chiffres natifs du tableau excluent l’effet perforant de Tir Assassin III, dont le déclenchement reste à mesurer en jeu.

### Écarts entre les builds offensifs en fin de jeu

À N26, avec la proposition à 20, les meilleurs profils testés en Duel, Ambidextrie, Arme Lourde et Haute Cadence vont de **187,4 à 221,7 DPR** sur l’étalon. Le sabre double devance le sabre et sabre court de **11 %**. En plage actuelle, le fusil disrupteur optimisé monte à **270,8 DPR natifs**, soit **22 %** de plus que le sabre double. À 20, il descend à **158,5** sur la même cible. Le jet perforant de Tir Assassin III reste à mesurer sur le fusil et le pistolet.

Au N28, chaque profil a gardé, pour les cibles ci-dessous, l’attaque active et les pièces d’arme donnant son meilleur DPR sur l’étalon. Les buffs permis par l’armure sont actifs et la sournoise est à 0 %. Les armes lourdes hors Tactique suivent l’essai de plage à 20. Sur Sion, le budget de **1 740 PV sans Persuasion** compte les quatre phases. Sa CA de 48, sa RD de 8 et les trois attaques par round utilisées pour estimer la survie viennent du modèle de duel. Les temps sont des rounds d’attaque avant pauses de dialogue. [Budget de Sion](../content/audit_scripts_boss_2026-12-13.md#sion-académie-de-trayus-903mal) · [Repères de défense](../../../tools/k2balance.py#L73).

| Exilé N28 | DPR sur Sion | Rounds pour vaincre Sion | Survie sans soin |
|---|---:|---:|---:|
| Sabre double, Gamorréen III en bure | 221,7 | 7,85 | 5,04 |
| Répéteur lourd, Echanis III sous Stigmate en armure légère | 194,4 | 8,95 | 7,42 |
| Vibro-épée, Gamorréen III en bure | 167,6 | 10,38 | 5,99 |
| Sabre simple, Echanis III en armure légère | 140,5 | 12,38 | 13,64 |
| Vibro-épée, Gamorréen III en armure lourde | 73,3 | 23,73 | 11,86 |

La Persuasion réduit encore la durée. Avec les trois réussites, le sabre double prend **5,86** rounds d’attaque et le sabre simple en légère **9,25** pour les **1 299 PV** à retirer. Si seule Vitesse expire, le sabre double descend à **101,5 DPR** et la vibro-épée en bure à **83,8**. Le répéteur lourd conserve **194,4** avec Stigmate III et sa propre cadence qui saturent ensemble la limite de +2 attaques.

Sur Atris (576 PV sur deux segments, CA 43 et RD 8 modélisées), le sabre double, le Duel en armure légère et la vibro-épée en lourde mettent respectivement **2,60**, **4,10** et **7,85** rounds avant soins d’IA. Sur la voie directe de Traya (2 382 PV sur deux phases, CA 51 et RD 8 modélisées), le fusil disrupteur en plage actuelle fait **8,36** rounds, le sabre double **12,76** et le fusil ramené à 20 **15,18**, avant soins d’IA et avec la même défense sur les deux barres. L’évaluation de la survie pendant la seconde phase demande le nombre de sabres encore actifs. [Budgets par rencontre](../content/audit_rencontres_2026-12-13.md#verdict-et-étalons-de-validation).

Le répéteur d’assaut Gand du catalogue passe de **139,4 DPR** sur l’étalon à **88,0** sur le repère Traya avec ses pièces d’étalon. À répéteur lourd, classe et buffs identiques, le passage de DEX/Echanis à INT/Gand donne **194,4 → 175,6** sur l’étalon avec Stigmate III. Avec des pièces choisies pour la CA 51, l’écart est de **188,7 → 153,4**. Sans Stigmate, les deux profils font **175,6** sur l’étalon et **161,9 / 153,4** sur la CA 51. Stigmate donne +3 au modificateur de DEX et augmente ainsi l’écart de précision et de dégâts. Cette comparaison mesure le tir, la valeur des compétences et des grenades Gand dépend du contexte de combat.

Le groupe des meilleures postures a un écart de dégâts plus faible que celui entre variantes de la même arme avec et sans Vitesse. Le verdict dépend de la rencontre. Deux builds qui survivent à Sion peuvent être de part et d’autre des dix rounds. Les segments courts d’Atris restent à mesurer avec ses soins, y compris face aux profils munis d’une armure qui réduit leur cadence. Les cibles et coûts de la Force offensive demandent une lecture par lancer et par cible.

## Proposition de statistiques d’armes de base

Les sept bases et les recettes associées sont conservées dans les données de travail. La prochaine release est réservée à BUG-007.

Les sept modifications du tableau concordent entre les CSV FR et EN, le simulateur et le build intégré, sur les profils natifs et les variantes adaptées à une main. Le pistolet disrupteur reste un essai à part, conditionné à la mesure de Tir Assassin III. [Contrôle des bases, des variantes et des recettes](../../Mod-Moteur/content/controle_recrutement_armes_2026-12-13.md).

Le lot cible les pics de critique, conserve l’étourdissement des armes Tactique et compense une partie de la baisse des armes aux dégâts soutenus plus faibles. La colonne « Base avant » reprend les dés et critiques vérifiés dans `baseitems.2da` avant régénération. La colonne « Base validée » correspond aux champs mécaniques du CSV. Les résultats du tableau proviennent des configurations optimisées de l’essai de conception. [Statistiques de base](../../../csv/fr/Kotor%202%20-%20rééquilibrage%20-%20armes.csv).

| Type d’arme | Base avant | Base validée | DPR N16 | DPR N26 |
|---|---|---|---:|---:|
| Fusil disrupteur | 1d12 · 18–20 ×3 | **1d12 · 20 ×3** | 189,5 → 107,6 | 270,8 → 158,5 |
| Fusil à ions | 2d6 · 19–20 ×3 | **2d6 · 19–20 ×2** | 139,6 → 101,2 | 199,5 → 151,6 |
| Fusil blaster | 1d12 · 19–20 ×2 | **1d12 · 20 ×2** | 119,0 → 98,7 | 198,4 → 181,8 |
| Carabine blaster | 1d12 · 19–20 ×2 | **2d8 · 20 ×2** | 109,0 → 97,6 | 158,5 → 152,4 |
| Vibro-épée, profil en bure | 1d10 · 19–20 ×2 | **2d6 · 20 ×2** | 171,3 → 159,5 | 185,1 → 173,8 |
| Répéteur standard, profil Gand | 2d6 · 20 ×2 | **2d8 · 20 ×2** | 109,5 → 115,5 | 135,7 → 144,0 |
| Sabre double, Maître d’armes | 2d8 · 20 ×2 | **2d6 · 20 ×2** | 215,6 → 207,2 | 221,7 → 213,4 |

Les simulations reprennent les étalons **CA 29/RD 5 au N16** et **CA 44/RD 8 au N26**. Les buffs permis par l’armure sont actifs et la sournoise est à 0 %. Les améliorations d’arme sont choisies parmi les pièces accessibles dans le modèle à chaque niveau. Le test utilise l’attaque du preset au N16, et retient la meilleure des trois attaques actives au N26. Pour les armes de remplacement, la lignée de famille est remplacée au même palier. Le tableau mesure les dégâts natifs des disrupteurs, dont le rang III ajoute un jet perforant en jeu. Les armes à dégâts atypiques ont aussi été testées à **RD 0** puisque la RD de boss scriptée couvre les dégâts physiques et blaster. À N26, les deux extrêmes RD 8 et RD 0 donnent **158,5 à 187,0** pour le disrupteur et **151,6 à 177,8** pour le fusil à ions après changement. Ces bornes servent à comparer les bases avec et sans cette RD. Le journal de combat doit vérifier les types de dégâts réellement résistés et la contribution de Tir Assassin III. [Application de la RD](../../../tools/build_scripts.py#L1210) · [Effet perforant](../../../tools/build_scripts.py#L1767).

- **Disrupteur.** Le ×3 préserve le critique ponctuel du fusil. La paire adaptée par Gamorréen passe de **204,0 à 112,5 DPR** à N26, contre **172,6** pour la paire de sabres doubles adaptés après leurs nouveaux dés. Dans les presets compagnons sans sournoise, Atton et Mira passent de **242,2 à 133,2** au fusil. Avec 40 % de sournoise, ils atteignent respectivement **149,2 et 141,2** avec la nouvelle plage.
- **Armes Tactique.** Le fusil à ions garde sa plage **19–20** et le bonus anti-droïde des armes qui le portent. En tir ordinaire, le jet préalable à la sauvegarde reste à **10 %** par impact éligible, ou **20 %** avec Acéré. Le fusil sonique garde **2d6 · 18–20 ×2** pour son contrôle. Le calcul du DPR natif est exploitable ici. La survie procurée par l’étourdissement reste à relever en jeu car le modèle reprend la plage élargie de l’attaque active, tandis que le jet scripté utilise la plage de base et ses propres extensions. [Séparation des jets](../../../tools/build_scripts.py#L1644) · [Tir Tactique](../../../tools/build_scripts.py#L1860).
- **Dégâts réguliers.** Les dés de la carabine ramènent la perte à **6,1 DPR** sur l’étalon N26, contre **14,4** en ne changeant que sa plage. La carabine donne **17,6** au N8 avec ses deux réglages. La vibro-épée en armure lourde passe de **81,1 à 76,5** à N26, surtout limitée par sa cadence. Le répéteur standard progresse de **8,3 DPR** sur l’étalon N26. Sur la CA 51 du profil Traya, le preset Gand standard passe de **88,0 à 92,0** avec ses pièces d’étalon. Son déficit de précision demeure visible.
- **Sabre double.** Le réglage à **2d6** laisse **213,4 DPR** au meilleur profil du N26. L’essai à **2d4** donne **205,0** et pénalise davantage les compagnons qui utilisent la même base. À 2d6, Brianna passe de **191,8 à 183,4** et Visas de **139,3 à 128,9** dans leurs presets à N26. Le sabre simple et le sabre court gardent leurs dés respectifs.
- **Pistolet disrupteur.** Conserver **1d10 · 18–20 ×2** tant que le rendement du déclenchement réel du rang III reste à mesurer. La variante **1d12 · 19–20 ×2** donne **155,5 DPR natifs** à N26, contre **168,2** actuellement. Dans l’essai séparé avec un point de multiplicateur supplémentaire, elle donne **203,6** contre **247,7**. Cette variante change aussi la fréquence du jet de Tir Assassin III.

L’arbalète wookie et le répéteur lourd restent à **193,8** et **188,1 DPR** à N26. La hache et la pique ont déjà un critique de base à **20 ×3**. Les variantes fabriquées du même type et les armes converties par l’Adaptateur Gamorréen héritent de la base. Le fusil d’Azkul `propbr03` utilise le type Fusil blaster, donc sa plage change aussi. Le laser de forage évolué de Péragus possède une base spécifique et demande un étalon de début de jeu dédié. [Génération des variantes 1M](../../../tools/build_overhaul.py#L1147) · [Équipement des rencontres](../content/audit_rencontres_2026-12-13.md#rencontres-où-le-contexte-change-le-résultat).

### Résultat sur les duels et limites des dés de base

Au N28, mêmes hypothèses de CA et de RD que dans la [comparaison des duels](#écarts-entre-les-builds-offensifs-en-fin-de-jeu). Les valeurs sont des rounds d’attaque avant soins d’IA, avec le meilleur équipement trouvé sur l’étalon conservé pendant les tests. La voie directe de Traya inclut deux barres et représente sa défense avec un seul profil. La pression des sabres s’évalue par phase.

| Build N28 | Sion sans Persuasion | Survie sur Sion sans soin | Traya, voie directe |
|---|---:|---:|---:|
| Sabre double | 7,85 → **8,16** | **5,04** | 12,76 → **13,26** |
| Fusil disrupteur | 6,11 → **10,50** | **3,83** | 8,36 → **15,18** |
| Vibro-épée en bure | 9,40 → **10,01** | **5,99** | 12,87 → **13,70** |
| Vibro-épée en armure lourde | 21,45 → **22,75** | **11,86** | 29,36 → **31,15** |

Sion permet **174 DPR** pour tenir dix rounds avec ses quatre barres hautes, et **129,9** avec les trois réussites de Persuasion. Même à **1d1 · 20 ×2**, le sabre double optimisé ferait **188,3 DPR** sur son profil sans Persuasion. Les attaques supplémentaires et les bonus par coup limitent donc ce qu’une baisse des dés peut résoudre. Sur Atris, avec ses deux segments, le sabre double proposé atteint **2,70 rounds** et la vibro-épée en lourde **7,53**, avant Absorption de vie. Le contrôle effectif, les soins, les interruptions et la survie restent à mesurer par rencontre pour juger les deux minima. [Contrat de durée et de survie](contrat_mathematique.md#1-cibles-dpr-nets--durées-de-boss-ttk).

### Améliorations retenues dans la proposition

Les **156 pièces d’arme** du modèle correspondent aux CSV `Améliorations` et `Craft`. Chaque type conserve ses emplacements définis par le cloisonnement de l’établi. Les pièces entrent dans le calcul à partir du premier palier entre loot et fabrication. Le calcul du DPR inclut attaque, Acéré, dégâts par coup et critiques massifs. La disponibilité suppose que le groupe peut obtenir les pièces à ce niveau. Conditions de compétences, composants, aléa du loot, effets de statut et bonus conditionnels contre les droïdes dépassent ce calcul de dégâts directs. [Cloisonnement des emplacements](equipement_etabli_et_armures.md#1-armes-établi--cloisonnement-des-améliorations) · [Lecture des paliers et effets](../../../tools/dpr_check.py#L592).

| Arme ou famille | Améliorations choisies pour le DPR au N26, valeurs proposées |
|---|---|
| Fusil à ions | Lunette de sniper T3 |
| Disrupteur, carabine et répéteur standard | Lunette de sniper T3 et chargeur d’ions T4 |
| Fusil blaster, répéteur lourd et arbalète | Les deux pièces précédentes et la chambre d’amplification T3 (+5 dégâts) |
| Vibro-épée | Poignée zabrak supérieure, tranchant supérieur en mullinine, cellule à vibrations T4 |
| Sabre double de l’Exilé | Lentille vibratoire améliorée, cellule de Telgorn T3, cristal Nextor et cristal personnel |

Pour le fusil disrupteur en plage actuelle, l’optimum retient le générateur d’impulsions T5 (+2d8 sur critique) à la place du chargeur d’ions T4 (+3 par coup hors bonus contre droïdes). À plage 20, le chargeur l’emporte sur l’étalon. Au N26 et avec l’attaque de chaque profil conservée, le fusil disrupteur proposé passe de **135,5 à 158,5 DPR** avec ses pièces, le fusil blaster de **143,2 à 181,8** et le répéteur lourd de **149,2 à 188,1**. Le calibrage des types génériques ne mesure pas individuellement les armes nommées qui ont leur propre limite d’amélioration. [Recettes et compétences](../../../csv/fr/Kotor%202%20-%20rééquilibrage%20-%20Craft.csv).

Le simulateur réserve désormais un des deux emplacements d’amélioration du sabre principal au cristal personnel quand ses bonus sont comptés. Le sabre double donne toujours **221,7 → 213,4 DPR** sur la CA 44 de l’étalon. Sur la CA 51 de Traya, le kit d’étalon touche moins souvent après retrait du cristal Damind auparavant compté en trop. Le temps de la voie directe avec le sabre double proposé est de **13,26 rounds** avant soins. En choisissant ses pièces pour Traya, la lentille de byrhotse améliorée (+4 attaque) remplace la lentille vibratoire et ramène la durée à **11,31 rounds**. [Réservation de l’emplacement](../../../tools/dpr_check.py#L1216).

## Builds à revoir avec les bases validées

Les 43 presets ont été rejoués aux N16 et N26 en appliquant les sept bases validées dans le modèle. Le diagnostic utilise les buffs autorisés déjà actifs et le DPR natif. La sournoise est à 0 % sauf mention explicite. À N26, la CA 44 avec RD 8 est l’étalon commun et la CA 51 avec RD 8 sert à vérifier la précision contre une cible défensive. Les essais de retouche comparent des variantes de build et donnent à chacune les meilleures pièces modélisées pour la cible.

| Priorité | Profil testé | DPR N26 sur CA 44 | DPR N26 sur CA 51 |
|---|---|---:|---:|
| Haute | Exilé mains nues, SAG en lourde → FOR principale et armure légère | **20,6 → 85,1** | **13,5 → 86,2** |
| Haute | Mira mono, disrupteur et Tir de sniper → répéteur lourd et Tir rapide | **33,2 → 89,5** | **22,7 → 54,7** |
| À vérifier à l’usine | HK-47, Assassin au disrupteur → Appui au répéteur lourd, estimation d’équipement droïde | **46,1 → 85,5** | **30,0 → 54,0** |
| Moyenne | Exilé Gand, répéteur standard → répéteur lourd et Tir Pénétrant, deux variantes optimisées | **144,0 → 175,6** | **100,7 → 136,3** |

- **Mains nues.** Sérénité Ithorienne apporte de la précision et une riposte basée sur la SAG. Les coups eux-mêmes continuent à tirer leurs dégâts de la FOR. Le preset empile SAG, armure lourde et seulement deux attaques. La variante en légère garde Sérénité et Impact, part de `14 FOR / 14 DEX / 12 CON / 10 INT / 16 SAG / 10 CHA`, investit les hausses en FOR et échange Juggernaut contre Esquive Ballistique. Le passage de **19,5 à 74,7 DPR au N16** confirme l’amélioration dès le milieu de jeu. Sur l’étalon N26, la survie simulée monte de **12,20 à 16,90 rounds**. [Sérénité et dégâts de l’arme](../../../tools/dpr_check.py#L1173).
- **Mira.** Avec le même disrupteur et les mêmes pièces, remplacer Tir de sniper III par Tir rapide III monte déjà le preset de **33,2 à 50,1 DPR** sur l’étalon N26. Le répéteur lourd ajoute une attaque native et gagne encore avec Tir Pénétrant et le chambrage. Mira artificière garde une voie à grenades et à lance-poignet. Sa variante Jedi au disrupteur atteint **123,4 DPR natifs** avec les pièces automatiques et les buffs du preset.
- **HK-47 et Atton.** Le test HK-47 applique **+6 au score de DEX et +3 à l’attaque** aux deux variantes pour représenter l’équipement de fin de jeu. Les modules actifs et la Balise demandent une mesure séparée. Le répéteur lourd passe de **63,8 à 116,9 DPR** face au profil d’élite simulé de l’usine, par rapport au disrupteur, avec pièces optimisées et sans sournoise. Sur les Soleils Jumeaux au N16, le profil Atton tireur donne **36,1 DPR**, ou **58,0** à 40 % de sournoise, face à la CA projetée de 30. Les temps pour la première ennemie de 126 PV sont **3,49** et **2,17** rounds avant brassards et médipacs. Ce solo dépend du contrôle, de l’accès à la sournoise et du nombre d’ennemies qui frappent. [Rencontres et équipement](../content/audit_rencontres_2026-12-13.md#rencontres-où-le-contexte-change-le-résultat).
- **Répéteur Gand et vibro-épée.** Le Gand garde ses compétences et ses grenades en équipant le répéteur lourd. Une variante Tir Pénétrant gagne **10 points de chance de toucher** sur la CA 51 grâce à la précision accessible avec le chambrage. Pour la vibro-épée, la lourde optimisée avec Déluge atteint **76,5 DPR et 14,21 rounds de survie** sur l’étalon, contre **130,4 et 11,59** en légère. Ces deux configurations répondent à des besoins différents. Le preset en lourde avec Attaque en puissance tombe à **48,7 DPR** et mérite d’abord un changement d’attaque active s’il doit aussi faire des dégâts.

T3-M4, G0-T0, Mical médecin et Kreia coordination tirent leur valeur de leurs capacités de soutien. Sur l’étalon N26, Kreia contrôle donne **102,4 dégâts par lancer** avec Tempête de Force III à **56 PF**. Le preset Force offensif de l’Exilé atteint **157,9 par lancer** avec Mise à mort III à **51 PF**. Les profils Force et modules droïdes s’évaluent avec leurs ressources et leurs cibles. Mandalore artilleur fait **88,0 DPR et 12,93 rounds de survie** à l’arme sur le même étalon avec son inné FOR modélisé. Brianna au sabre double, Visas assaut et Hanharr berserker occupent déjà une place offensive dans leur catégorie. [Rôles des compagnons](../content/rapport_builds_monoclasses_compagnons_2026-12-12.md#ce-que-chaque-profil-apporte-au-groupe).

### Retouches de viabilité proposées

Ces variantes réallouent les dons déjà prévus dans les presets. Les tests gardent les sept bases validées en mémoire et choisissent les meilleures pièces modélisées pour chaque cible. Les temps utilisent les quatre phases de Sion sans Persuasion et les deux barres de la voie directe de Traya, hors soins d’IA, dialogues et pression variable des sabres. [Phases des boss](../content/audit_scripts_boss_2026-12-13.md).

| Profil | Retouche proposée | Résultat simulé |
|---|---|---|
| **Exilé mains nues** | Gardien 15 / Maître d’armes. Base `14 FOR / 14 DEX / 12 CON / 10 INT / 16 SAG / 10 CHA`, hausses en FOR, armure légère et Esquive Balistique à la place de Juggernaut. Conserver Duel, Impact, Sérénité et Déluge. L’armure légère autorise Vitesse II. | **74,7 DPR et 7,71 rounds de survie** sur l’étalon N16. Sur Sion au N28, **20,20 rounds d’attaque et 11,00 de survie**. |
| **Exilé Gand** | Sentinelle 15 / Maître d’armes. Base `10 FOR / 14 DEX / 14 CON / 16 INT / 12 SAG / 10 CHA`, hausses en INT, armure légère, répéteur lourd, Tir rapide et Tir Pénétrant. Priorité à Esquive Balistique et Robustesse dans les emplacements du preset offensif. | Sur Sion au N28, **11,36 rounds d’attaque et 7,39 de survie**. Sur la voie directe de Traya, **17,23 rounds d’attaque**, avec **6,25 rounds de survie** sous la pression du profil de référence. |
| **Mira mono** | Répéteur lourd, Maniement Haute Cadence, Tir rapide, Tir Pénétrant et armure légère. Réallouer Tir de précision à Robustesse I–II et terminer Esquive Ballistique III. Le fusil blaster et Maniement d’Arme Lourde restent une variante plus précise contre CA élevée. | Sur l’étalon N26, **78,2 DPR et 5,64 rounds de survie** au répéteur lourd. Le fusil blaster atteint **58,9 DPR** avec la même survie. Sur CA 51, le fusil touche **70 %** des tirs contre **55 %** pour le répéteur. |
| **HK-47 à l’usine** | Partir du preset Appui, avec blindage lourd, répéteur lourd et Tir Pénétrant. Échanger l’attaque active contre Tir rapide au rang déjà prévu. Utiliser l’IEM contre les boucliers et la Balise contre les cibles difficiles à toucher ou à entamer. | Sur le profil HK-50 de **258 PV**, le répéteur passe la première élimination en **2,21 rounds d’attaque** contre **7,02** pour le disrupteur avec Tir de sniper. Sous une hypothèse de quatre attaques entrantes par round, la survie à l’arme est de **6,34 rounds** pour Appui. |

Le Gand prend Esquive Balistique I au N4, II au N14, III au N24 et Robustesse aux N25/26/29. Les rangs de Maniement Haute Cadence passent aux N16/22/28. Tir Pénétrant garde les paliers N17/18/21. Cette distribution retarde une partie des dégâts pour améliorer l’autonomie dès le début. Au N26, le Gand retouché tient **5,19 rounds** sur le repère Set 5 contre **3,47** avec le répéteur standard du preset initial. Dans un groupe qui lui fournit la couverture, garder ses rangs de Tir de précision donne une variante plus offensive.

Mira prend Tir rapide aux N6/15/19, Maniement Haute Cadence aux N7/9/11, Esquive Ballistique aux N8/12/23, Tir Pénétrant aux N13/17/21 et Robustesse aux N6/25. Au N16, le répéteur lourd lui donne **56,0 DPR et 4,09 rounds de survie** sur l’étalon, contre **25,9 et 3,03** avec son preset de tireuse optimisé au disrupteur. Pour garder ce fusil, Tir rapide est le changement le plus simple. À N26, il donne **50,1 DPR** avec les mêmes pièces sur l’étalon. [Familles et rangs de dons](../../../csv/fr/Kotor%202%20-%20rééquilibrage%20-%20Feats.csv).

Pour HK-47, l’exemple de l’usine suppose **+6 au score de DEX et +3 à l’attaque** grâce à l’équipement. Face à cette élite de CA 38 sans RD dans le modèle, les deux variantes touchent déjà à 95 %. Le gain mesuré vient de l’arme et de la cadence. La Balise et les modules servent pour les autres situations de l’usine. À cette étape, les projections séparent le temps jusqu’à la première élimination et la survie avec les autres tireurs encore actifs. [Énergie et capacités de HK-47](../../../docs/05_acces_dons_et_compagnons.md#refonte-complète-des-droïdes-t3-m4-g0-t0-hk-47) · [Usine et rencontre de référence](../content/audit_rencontres_2026-12-13.md#rencontres-où-le-contexte-change-le-résultat).

Les essais isolés au N26 distinguent l’effet des caractéristiques de celui du reste du build. Aux mains nues avec le même équipement lourd, investir en FOR fait passer l’Exilé de **20,6 à 37,8 DPR**. Garder la distribution SAG et passer en légère, en gardant les dons, donne **41,3 DPR** grâce à Vitesse II et à une attaque de plus. Caractéristiques, armure et Esquive Ballistique combinées donnent **70,5 DPR** avec les mêmes accessoires que le preset d’origine, puis **85,1** lorsque les accessoires sont choisis pour la FOR. Sérénité conserve son rôle sur le jet d’attaque et la riposte. La FOR pilote les dégâts des coups. [Calcul de la caractéristique directrice](../../../tools/dpr_check.py#L1197) · [Calcul de la riposte](../../../tools/dpr_check.py#L1500).

Chez Mira, le seul passage à Tir rapide donne **33,2 → 50,1 DPR** avec le même disrupteur et les mêmes pièces sur la CA 44. Chez HK-47 Appui, le même changement donne **88,2 → 108,3 DPR** sur le profil d’usine avec son répéteur et ses pièces identiques. Chez Gand, avec les mêmes caractéristiques sur la CA 51, le Tir rapide donne **87,4 → 100,7 DPR** au répéteur standard, puis le passage au répéteur lourd avec Tir Pénétrant et chambrage atteint **136,3**. La survie reste à **3,90 rounds** dans ce dernier essai. Elle progresse avec la variante défensive qui réalloue les points et les dons.

### Répartitions de caractéristiques du catalogue

Les mesures des sections précédentes gardent leurs distributions d’essai. Le catalogue courant utilise **30 points de création** pour chacun des onze presets de l’Exilé et affecte des hausses de CON ciblées à dix presets de compagnons, à partir de leurs scores de recrutement. Le simulateur vérifie le prérequis de CON d’un implant sur le score de base, points de niveau compris, avant d’ajouter le cristal personnel. [Catalogue courant](../content/build_presets.toml) · [Calcul du seuil d’implant](../../../tools/dpr_check.py#L919).

| Presets Exilé | FOR / DEX / CON / INT / SAG / CHA | Hausses réservées à la CON |
|---|---|---|
| Sabres doubles et vibro-épée | 16 / 12 / 16 / 10 / 10 / 10 | N8 et N12 pour le Gardien au sabre double |
| Tireurs DEX et Duel | 10 / 16 / 16 / 10 / 12 / 10 | N20 et N24 pour les deux disrupteurs |
| Mains nues ithoriennes | 14 / 12 / 14 / 10 / 16 / 10 | Priorité FOR aux montées de niveau |
| Gand | 10 / 12 / 16 / 16 / 10 / 10 | Priorité INT aux montées de niveau |
| Force offensive | 8 / 10 / 16 / 10 / 16 / 14 | Priorité SAG aux montées de niveau |

Avec les bases validées simulées et la même vérification de CON avant et après, les mains nues en lourde passent de **20,6 à 48,2 DPR** et de **12,20 à 16,51 rounds de survie** sur l’étalon N26. Le répéteur lourd DEX conserve ses **173,8 DPR** et passe de **7,20 à 8,11 rounds**. Le Gand au répéteur standard tient **5,27 rounds contre le repère Traya à N28**, contre **4,67**, à **102,0 DPR** dans les deux cas. La Force offensive gagne sur sa métrique de rôle, **153,6 → 162,3 dégâts par lancer** sur l’étalon N26. Le Gardien au sabre double échange **5,0 DPR** contre **0,81 round de survie** sur le repère Traya au N28. Cet essai garde les mêmes dons, armes et armures. Les retouches de cadence et de posture proposées ci-dessus constituent des variantes distinctes.

Les gains de CON ont été placés aux N20/24 pour Atton non-Jedi et Visas protectrice, aux N12/16 pour Atton Jedi, au N8 pour les trois Mical, et aux N8/12 pour Kreia coordination et G0-T0 écran. Par exemple, Atton Jedi prend **26 PV** de plus à N26 en conservant son DPR modélisé, et Visas protectrice passe de **4,77 à 5,09 rounds sans soin** sur le repère Traya. Les profils spécialisés dans la précision conservent leurs hausses de DEX là où l’essai de CON réduisait sensiblement leur chance de toucher.

## Écart entre distance et mêlée à équipement comparable

Comparer le meilleur profil testé de chaque côté et dans la même posture. L’Exilé est Gardien pur au N16, puis Gardien 15 / Maître d’armes 11 au N26. Les deux côtés portent la bure, ont Robustesse III, le même budget de dons et une répartition de 30 points avec FOR 16 en mêlée ou DEX 16 à distance, en échangeant FOR et DEX. Les dés, pièces et dons accessibles suivent les tables du build. Les essais gardent les armes dans leur posture native, sans sournoise ni multiplicateur simulé de Tir Assassin III. Le cristal personnel est équipé sur les sabres. Vitesse III et Talent II sont actifs au N16, Vitesse III et Talent III au N26.

Les cellules donnent les DPR **distance / mêlée**, puis le ratio. Le meilleur équipement estimé par le simulateur et les rangs testés servent de référence pour chaque arme. Le test CA 51 garde la RD 8 de l’étalon.

| Posture | N16 · CA 29, RD 5 | N26 · CA 44, RD 8 | N26 · CA 51, RD 8 |
|---|---:|---:|---:|
| Duel | 138,9 / 151,8 · **92 %** | 177,4 / 149,1 · **119 %** | 176,6 / 149,1 · **118 %** |
| Ambidextrie | 126,5 / 183,0 · **69 %** | 160,7 / 168,9 · **95 %** | 114,2 / 168,9 · **68 %** |
| Arme Lourde | 130,5 / 157,9 · **83 %** | 168,7 / 169,3 · **100 %** | 157,3 / 169,3 · **93 %** |
| Haute Cadence | 111,0 / 192,0 · **58 %** | 149,9 / 190,4 · **79 %** | 118,3 / 190,4 · **62 %** |

- **Haute Cadence.** Au N26, sans Vitesse ni Talent et avec le cristal retiré du test, le répéteur standard fait **106,7 DPR** et la lame de guerre wookiee **80,1**. Avec Vitesse et Talent, le meilleur répéteur perd l’avantage. Dans le simulateur, Vitesse III remplit les deux places d’attaques supplémentaires partagées avec le bonus des répéteurs. La double-lame conserve son attaque native de main gauche et reçoit le bonus doublé d’Attaque en puissance. À CA 51, le répéteur lourd touche à **75 %**, contre **95 %** pour le sabre double utilisé ici. [Calcul de la cadence](../../../tools/dpr_check.py#L1318) · [Calcul d’Attaque en puissance](../../../tools/dpr_check.py#L1206)
- **Armes ordinaires.** À CA 44, le blaster lourd en Duel donne **164,9 DPR** face aux **149,1** du sabre simple. Le fusil blaster à deux mains donne **159,9 DPR** face aux **169,3** de la hache gamorréenne. Les armes blaster restent compétitives même lorsqu’elles paient la RD standard de l’étalon.

Pour atteindre le même total de dégâts avec un DPR distance égal aux deux tiers du DPR de mêlée, il faudrait que la mêlée perde environ un tiers du temps d’attaque. La portée peut créer cet avantage dans une rencontre avec approche ou cibles dispersées. L’estimation de DPR soutenu suppose des attaques continues. Les temps d’approche, les interruptions, la parade au blaster et les protections propres à chaque rencontre se vérifient dans les combats concernés. [Contrat de durée et de survie](contrat_mathematique.md#1-cibles-dpr-nets--durées-de-boss-ttk)

## Comparer et exporter

Sans arguments, le lanceur compare les **43 presets** aux niveaux **8, 16 et 26**, à niveau égal. Le catalogue comprend **32 presets de compagnons** (les douze compagnons, les cinq conversions Jedi possibles et des variantes) et **11 presets de l’Exilé**. Sélectionne un ID, un personnage comme `visas` ou un motif comme `exile_*`. `--top 5` garde les cinq premiers par boss, niveau et hypothèse, classés selon le DPR.

```powershell
# Retard d’XP, deux valeurs de sournoise et deux hypothèses de critique.
.\.venv\Scripts\python.exe tools\balance.py --xp-ratio 0.8 --sneak 0 0.4 --assassin-crit 1 0 --output resultats.csv

# Même build contre un étalon, un archétype et les deux profils de fin.
.\.venv\Scripts\python.exe tools\balance.py exile_disrupteur --levels 26 --boss etalon --boss set5 --boss sion --boss traya

# Valeurs de Force par lancer, avec résistance à la Force et Esquive Totale.
.\.venv\Scripts\python.exe tools\balance.py exile_force kreia_controle --levels 26 --boss late_sith --output force.json
```

`--output` écrit directement en UTF-8. Les extensions `.csv` et `.json` choisissent le format de sortie. L’export donne notamment le niveau réel, les classes, l’arme, les buffs actifs, les chances de toucher, les dégâts et le temps de survie, en plus du TTK et des seuils. `--help` affiche toutes les options.

## Choisir la cible

| ID | Base des stats de la cible | Effet de `--levels` |
|---|---|---|
| `etalon` | Étalons fixes Early (120 PV), Mid (400 PV) et Late (650 PV) | Choisit la phase |
| `set4`, `set5` | Archétypes génériques avec coefficients de l’autobalance du mod et RD passive `min(8, 1 + Niv // 4)` | Recalcule les stats de l’archétype |
| `sion`, `traya` | Repères fixes. Sion cumule quatre phases. Traya représente sa première barre seule. | Change le niveau de l’Exilé et de son build |

La sortie affiche la provenance, les PV, la CA, la RD et, pour les références fixes, le niveau du profil. Le TTK (`PV / DPR`) doit atteindre **10 rounds ou plus**. Le TTD sans soin doit atteindre **5 rounds ou plus**. La survie est évaluée pour les builds et apparaît « Non évaluée » en mode `--dpr`. Les exports donnent les deux verdicts et `target_dpr_max`, le DPR net maximal pour atteindre 10 rounds. `target_rounds_max` et `target_dpr_min` sont vides.

L’étalon Late à **650 PV** sert à comparer les builds sur une barre fixe. Cette barre laisse **65 DPR nets** pour atteindre dix rounds. Le verdict d’un boss nommé se calcule sur ses phases jouées, avec les défenses et les soins de chacune, puis se compare séparément au seuil de survie. [Budgets par rencontre](../content/audit_rencontres_2026-12-13.md#verdict-et-étalons-de-validation).

Le nombre de ripostes des repères et archétypes est repris de l’étalon de phase. Les transitions, dialogues, soins, résistances spécifiques et sabres flottants requièrent un relevé de combat. [Audit des stats et de l’autobalance](../content/rapport_stats_boss_early_mid_late_2026-12-11.md#audit-du-13-décembre).

Les profils nommés fixes permettent de reproduire les comparaisons historiques. L’[audit du bestiaire installé](../content/audit_bestiaire_2026-12-13.md#rencontres-nommées) donne les PV par barre et l’[audit des scripts](../content/audit_scripts_boss_2026-12-13.md) donne les seuils, soins et chemins de fin. Avec `--hp`, simule le budget de la phase voulue. Pour une phase de sabres, utilise aussi sa propre CA et sa RD. Le repère Nihilus à 420 PV est particulièrement éloigné de la rencontre installée, même après le sacrifice de Visas.

Pour utiliser les coefficients exacts de ta 2DA générée ou installée, ajoute `--autobalance-table` avec le chemin du fichier. Cette option requiert PyKotor, inclus dans la `.venv` du projet.

```powershell
.\.venv\Scripts\python.exe tools\balance.py exile_disrupteur --levels 26 --boss set5 --autobalance-table mods\overhaul\Override\autobalance.2da
```

## Enregistrer un scénario

Modifie [balance.toml](../../../tools/balance.toml) ou passe une copie avec `--config mon_scenario.toml`. Les réglages absents reprennent les valeurs par défaut. Les options de la commande remplacent les réglages TOML pour la simulation courante.

```toml
[run]
levels = [26]
builds = ["exile_disrupteur", "atton_disrupteur", "visas_sabre_double"]
bosses = ["essai"]
xp_ratio = 1.0
sneak_uptimes = [0.0, 0.4]
assassin_crit_bonuses = [1, 0]

[bosses.essai]
model = "traya"
hp = 900
ca = 46
rd = 10
```

`model` accepte les clés des boss nommés ou les valeurs `"Set_4"` et `"Set_5"`. Les champs de boss facultatifs sont `attack`, `hit_damage`, `attacks`, `fort`, `ref`, `will`, `sr` (résistance à la Force), `evasion` (Esquive Totale) et `melee_fraction` (part des attaques reçues en mêlée, entre 0 et 1). Les valeurs absentes viennent du profil choisi ou de l’étalon de phase. La phase est `early` jusqu’au N11, `mid` de N12 à N20 et `late` à partir du N21. Un scénario peut imposer une `phase` dans sa configuration.

## Ajouter un build

Duplique un bloc du [catalogue](../content/build_presets.toml), change son ID et modifie les champs utiles. `--presets mes_builds.toml` charge un autre catalogue. Les caractéristiques de départ des compagnons viennent du [catalogue de référence](../content/companion_builds.json). Un preset de compagnon peut surcharger une caractéristique dans `stats`. Pour l’Exilé, indique `character = "exile"`, sa `class` et les six valeurs de `stats`.

```toml
[builds.mira_essai]
character = "mira"
name = "Mira · essai au fusil"
primary = "DEX"
stat_increases = { 20 = "CON", 24 = "CON" }
armor = "legere"
weapon = "disruptor_rifle"
active = "critstrike"
feats = { 6 = ["Coup critique 1"], 7 = ["Maniement d'Arme Lourde 1"], 9 = ["Spécialisation de Tir Assassin 1"] }
```

- `feats` et `buffs` acceptent une liste fixe ou une table par niveau. Dans une table, chaque palier ajoute des dons ou remplace leurs rangs. Le rang déjà acquis est conservé jusqu’au palier suivant.
- `primary` reçoit par défaut le point de caractéristique tous les quatre niveaux après le recrutement. `stat_increases` attribue ce point à une autre caractéristique au niveau indiqué. `secondary` guide la sélection de l’équipement et du cristal personnel.
- `weapon`, `offhand`, `armor` et `active` acceptent une valeur fixe ou une table dont la dernière entrée atteinte s’applique. Le mode de port est déduit de l’arme et de la seconde main. Les ID d’armes sont listés par `python tools/dpr_check.py --list-weapons`.
- `switch_level = 6` et `next_class = "JGD"` indiquent six niveaux dans la classe de départ, puis la classe Gardien à partir du niveau total 7.
- `force_power`, `force_amplify` et `force_penetrate` configurent un résultat par lancer, séparé du DPR d’arme. Les clés des pouvoirs (`shock`, `storm`, `kill`, `wave`, etc.) sont dans [`force_audit.py`](../../../tools/force_audit.py).

Les presets fournis portent leurs niveaux d’acquisition. Pour un build personnalisé, les tables saisies définissent l’hypothèse testée. Les modèles prennent les buffs choisis comme déjà actifs, sauf avec `--no-buffs`. Le cristal personnel s’applique aux sabres de l’Exilé avec équipement automatique. Le lanceur mesure les attaques et ripostes modélisées, la Force par lancer et une survie indicative. Le [rapport des compagnons](../content/rapport_builds_monoclasses_compagnons_2026-12-12.md) décrit les compétences, les soins, les modules droïdes et les autres effets de groupe.
