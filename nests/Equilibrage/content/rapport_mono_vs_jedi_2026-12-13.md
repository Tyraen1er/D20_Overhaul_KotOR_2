# Comparaison des compagnons monoclasses et convertis Jedi

**37 builds pour les 12 compagnons**, dont 27 monoclasses et 10 conversions Jedi. Chaque compagnon a au moins deux monoclasses et chaque compagnon convertible a deux parcours Jedi. Les scores de recrutement et les sept bases d’armes validées sont ceux du build intégré. Toutes les valeurs comparent les compagnons à niveau égal.

Les conversions de **Brianna et de Mical** creusent les plus gros écarts d’offense au N26. **Bao-Dur** a la meilleure raison de rester technicien si l’équipe compte sur lui pour les compétences. **Atton et Mira** ont des alternatives monoclasses au répéteur. La Force leur donne un plafond de dégâts plus élevé et de nouveaux outils, avec un coût de préparation.

## Hypothèses et lecture

- **N16** utilise l’étalon 400 PV, CA 29, RD 5. **N26** utilise 650 PV, CA 44, RD 8. La colonne CA 51 reprend le test d’arme au N26 contre une défense plus élevée et conserve RD 8. La RD physique et blaster s’applique selon le type de dégâts natif de l’arme. Les disrupteurs et les armes à ions ou soniques la traversent. Les boss scénarisés ont leurs propres protections et déroulés.
- **DPR** mesure les dégâts moyens d’arme avec les buffs personnels déjà actifs. La sournoise vaut 0 % dans les tableaux et 40 % dans les sensibilités signalées. Le point de multiplicateur simulé de Tir Assassin III est neutralisé. La Force offensive, les soins, les consommables et les modules s’évaluent par utilisation.
- **Survie** mesure les rounds sans soin sous les attaques de l’étalon, avec l’armure et la réserve de bouclier du modèle. La projection inclut les innés permanents de Mandalore et Hanharr. Le tableau principal utilise une part de mêlée reçue de zéro pour l’inné de Brianna et une Vision inactive pour Visas.
- **Pts comp.** indique les points bruts gagnés entre le recrutement et N26, calculés par classe et modificateur d’INT au moment du gain. Le nombre de compétences montées dépend ensuite du coût par rang, des choix de progression et des dons utilitaires.
- Les sélections suivent les prérequis, les dons natifs et les places de dons et de pouvoirs du build intégré. Les conversions précoces représentent une progression de test. L’accès en partie dépend des dialogues. La CA de classe est calculée à partir des niveaux de chaque classe, avec le barème de `acbonus.2da`.

## Compagnons convertibles

### Atton

| Build | Classes N26 | DPR N16 | Survie N16 | DPR N26 | Survie N26 | DPR CA 51 | Pts comp. |
|---|---|---:|---:|---:|---:|---:|---:|
| Tireur, deux pistolets | SCD26 | 37,0 | 2,5 | 41,7 | 3,2 | 22,2 | 138 |
| Infiltrateur, pistolet de poche | SCD26 | 14,8 | 2,5 | 21,3 | 3,5 | 17,9 | 138 |
| Voyou, répéteur lourd | SCD26 | 43,4 | 2,5 | 64,0 | 3,2 | 39,1 | 138 |
| Sentinelle, disrupteur, conversion après N3 | SCD3/JSN23 | 90,3 | 3,7 | 146,2 | 4,2 | 123,1 | 115 |
| Sentinelle, disrupteur, conversion après N14 | SCD14/JSN12 | 24,8 | 2,6 | 138,2 | 3,4 | 116,4 | 126 |

À 40 % de sournoise, le Voyou au répéteur atteint **101,8 DPR** au N26, contre **66,9** aux deux pistolets et **34,6** en infiltration. Sur la même hypothèse, la conversion précoce atteint **162,2**, la tardive **174,1**. La tardive paie cette fin plus forte au N16, où elle n’a que deux niveaux de Sentinelle. Sans buffs personnels, les deux convertis descendent à **43,4** et **40,8** au N26. Le Voyou conserve le plus de points de compétences. L’infiltrateur privilégie Sécurité et Discrétion et gagne les bonus d’Infiltrateur II. Aucun des cinq builds ne tient cinq rounds sans soin sur cet étalon.

**Sensibilité des deux pistolets au N26.** Les deux tirs à +38 touchent chacun à 75 % sur CA 44 et à 40 % sur CA 51. Le modèle donne 100 % du modificateur de DEX aux deux mains, comme le bonus global dans le script d’Ambidextrie à distance. Le guide indique 50 % en main gauche. En appliquant ce coefficient au modèle, le build donne **36,9 DPR** sans sournoise et **62,1 DPR** avec sournoise à 40 %. [Script d’Ambidextrie](../../../tools/build_scripts.py#L897) · [Guide des postures](../../../docs/02_dons_postures_et_specialisations.md#les-4-postures-de-combat)

#### Atton Voyou à distance et en mêlée

Tous ces profils réservent le N17 au don de monoclassage et utilisent sept sélections de combat au N26. L’effet du don est absent des mesures. Les points des N20 et N24 vont en CON. Les profils ont aussi été testés avec ces deux hausses en DEX. Les dégâts sont restés identiques dans cet équipement et la survie a baissé. La colonne CA 51 garde la RD 8 de l’étalon.

| Arme et rôle | DPR N16 | DPR N26 | DPR N26 avec 40 % de sournoise | DPR N26 CA 51 | Survie N26 |
|---|---:|---:|---:|---:|---:|
| Deux pistolets disrupteurs, Tir de sniper III | 37,0 | 41,7 | 66,9 | 22,2 | 3,2 |
| Un pistolet blaster, Duel III, Tir rapide I, Assaut III | 30,6 | 55,2 | 95,1 | 34,9 | 3,2 |
| Répéteur standard, Tir rapide II, Assaut III, Échani II | 51,3 | 66,3 | 111,1 | 37,3 | 3,2 |
| Répéteur lourd, Tir rapide II, Pénétrant III, Échani II | 48,5 | 73,9 | 111,7 | 45,2 | 3,2 |
| Répéteur lourd, Tir rapide II, Pénétrant I, Échani II, Armure tactique II | 44,0 | 59,7 | 97,5 | 36,5 | 5,5 |
| Lame de guerre wookiee, Échani II, Puissance III, Traditionnelle II | 43,4 | 64,7 | 89,2 | 38,8 | 3,2 |
| Lame de guerre wookiee, Échani II, Puissance III, Armure tactique II | 38,9 | 48,4 | 68,0 | 24,2 | 5,5 |
| Vibrolame, Échani II, Duel III, Déluge I, Résonance I | 18,1 | 45,3 | 71,9 | 33,4 | 3,2 |

Le répéteur lourd tire trois fois avec Tir rapide. **Pénétrant III ajoute 5 dégâts par tir**, ce qui le rend plus régulier contre l’étalon et face à CA 51. Le répéteur standard a un quatrième tir grâce à **Assaut III**. Il profite presque autant d’un groupe qui ouvre des sournoises. Le pistolet blaster en Duel exploite aussi Assaut III et gagne 6 points d’attaque par Duel III.

Le résultat historique de **54,9 DPR** aux deux disrupteurs retranchait **8 dégâts par impact**. Les deux armes utilisent le type imparable 16 dans `baseitems.2da`, tandis que la RD standard du mod s’applique aux dégâts physiques et blaster. Avec le kit automatique *(Lunette de précision T3, Chargeur d’ions T4)*, la mesure corrigée vaut **66,9 DPR**. Parmi les couples lunette et pack disponibles à l’établi au N26, le **Générateur d’impulsions T5** avec la même lunette monte à **70,5 DPR**. Le pack requiert Informatique 30. Un essai avec **+2 Attaque** sur le kit automatique donne **75,8 DPR** à CA 44 et **44,6** à CA 51 avec 40 % de sournoise. Un tir supplémentaire porte le même kit à **100,3 DPR** sur CA 44. Ces deux retouches restent des hypothèses pour un don exclusif à Atton Voyou. [RD du script](../../../tools/build_scripts.py#L1211) · [Bases d’armes](../../../csv/fr/Kotor%202%20-%20rééquilibrage%20-%20armes.csv) · [Prérequis de fabrication](../../../csv/fr/Kotor%202%20-%20rééquilibrage%20-%20Craft.csv)

En mêlée, **Échani II** fait jouer les dégâts sur la DEX et la lame double reçoit le bonus doublé d’**Attaque en puissance** dans le modèle. La lame de guerre wookiee fabricable requiert le port des armes de mêlée, qu’Atton possède au recrutement. La Double-lame traditionnelle donne **63,2 / 87,7 DPR** avec les mêmes dons offensifs et sert d’alternative. La vibrolame en Duel se place plus facilement dans un build axé DEX et profite aussi de ses trois emplacements d’amélioration.

Les deux profils en Armure tactique II atteignent **5,46 rounds** avec les **150 PV de bouclier** du modèle, ou environ **3,17 rounds** avec la même armure quand cette réserve est épuisée. Les duels scénarisés imposent leurs propres valeurs et conditions. [Presets Atton, place N17 réservée](presets_atton_mono.toml) · [Audit des rencontres](audit_rencontres_2026-12-13.md)

```powershell
.venv\Scripts\python.exe tools\balance.py --presets nests/Equilibrage/content/presets_atton_mono.toml --levels 16 26 --sneak 0 0.4 --assassin-crit 0
```

#### Duel, Ambidextrie et fusils

Atton Voyou N26, sept sélections de combat avec le N17 réservé. Pour chaque arme et posture, le profil retenu est celui qui maximise le DPR à CA 44 avec 40 % de sournoise parmi les répartitions essayées. Les colonnes reprennent le même profil et les pièces automatiques. La cible a 8 RD physique et blaster.

| Arme et posture | Tirs par round | DPR CA 44 sans sournoise | DPR CA 44 avec 40 % de sournoise | DPR CA 51 avec 40 % de sournoise |
|---|---:|---:|---:|---:|
| Pistolet blaster, Duel | 3 | 55,2 | 95,1 | 60,1 |
| Pistolets blaster, Ambidextrie | 3 | 37,1 | 71,4 | 40,8 |
| Carabine blaster, Arme Lourde | 3 | 56,3 | 92,0 | 54,1 |
| Blaster lourd, Duel | 2 | 57,7 | 84,3 | 62,1 |
| Fusil blaster, Arme Lourde | 2 | 53,6 | 80,2 | 50,7 |
| Pistolet disrupteur, Duel | 2 | 56,3 | 88,3 | 55,7 |
| Pistolets disrupteurs, Ambidextrie | 3 | 40,6 | 73,4 | 33,9 |
| Fusil disrupteur, Arme Lourde | 2 | 53,9 | 84,2 | 51,4 |
| Pistolet à ions, Duel | 2 | 61,3 | 87,9 | 55,5 |
| Fusil à ions, Arme Lourde | 2 | 52,2 | 78,8 | 49,8 |
| Pistolet sonique, Duel | 2 | 53,1 | 79,7 | 50,3 |
| Fusil sonique, Arme Lourde | 2 | 54,6 | 81,2 | 51,3 |
| Répéteur lourd, Haute Cadence native | 3 | 73,9 | 111,7 | 68,3 |

Le blaster lourd tenu à une main et le fusil blaster ont tous deux 1d12, trois emplacements et Tir Pénétrant. Le premier gagne ici grâce à Duel III et à sa plage de critique. Le fusil porte à 28 m, contre 23 m pour le blaster lourd. Le pistolet blaster exploite aussi l’attaque d’Assaut III. En Ambidextrie, la seconde arme augmente le nombre de tirs possibles et requiert ses propres pièces. Le coût en dons et les malus d’attaque rendent ces profils plus sensibles à la CA. Le répéteur lourd ajoute une attaque native et cumule Tir rapide et les dégâts de Pénétrant III. Les tirs tactiques conservent leur intérêt propre via les effets sur coup, les sauvegardes et les bonus contre les droïdes. [Bases, portées et emplacements](../../../docs/06_armes_ameliorations_et_cristal.md#armes-à-distance) · [Dons et postures](../../../docs/02_dons_postures_et_specialisations.md#les-4-postures-de-combat)

**Effet isolé de la RD à CA 44.** Avec 40 % de sournoise et les mêmes builds, passer de RD 0 à RD 8 fait passer le pistolet blaster en Duel de **117,9 à 95,1 DPR**, les deux pistolets blaster de **91,0 à 71,4**, le fusil blaster de **95,4 à 80,2** et le répéteur lourd de **133,3 à 111,7**. Le pistolet disrupteur reste à **88,3** et le pistolet à ions à **87,9**. La perte du pistolet en Duel correspond à `3 tirs × 95 % de touches × 8 RD = 22,8 DPR`. La RD valorise les autres types de dégâts. L’écart entre Duel et Ambidextrie est déjà de **26,9 DPR à RD 0**.

La composante passive vaut **7 au niveau 26 de l’Exilé** et plafonne à **8 dès le niveau 28** sur les ennemis hostiles reconnus comme boss. Les protections propres à chaque rencontre s’ajoutent selon le cas. La RD 8 de l’étalon sert de test commun pour la fin de partie. [Formule du script](../../../tools/build_scripts.py#L731) · [Conditions d’application par rencontre](audit_rencontres_2026-12-13.md)

### Bao-Dur

| Build | Classes N26 | DPR N16 | Survie N16 | DPR N26 | Survie N26 | DPR CA 51 | Pts comp. |
|---|---|---:|---:|---:|---:|---:|---:|
| Briseur, mains nues | TEC26 | 24,9 | 3,8 | 25,1 | 5,2 | 14,8 | 140 |
| Sapeur Gand, fusil à ions | TEC26 | 19,9 | 3,8 | 26,6 | 4,7 | 16,8 | 173 |
| Sapeur Gand, répéteur lourd | TEC26 | 36,3 | 3,8 | 59,2 | 4,7 | 31,6 | 173 |
| Gardien, sabre double en légère | TEC6/JGD20 | 122,3 | 3,9 | 124,8 | 8,5 | 111,7 | 80 |
| Gardien, mains nues en intermédiaire | TEC6/JGD20 | 18,0 | 6,5 | 24,2 | 14,5 | 16,9 | 80 |

Le Technicien Gand au répéteur combine le meilleur tir monoclassé de Bao-Dur et **173 points après recrutement**, contre **140** pour le Briseur orienté FOR et **80** pour les Gardiens testés. Le fusil à ions garde sa fonction contre les droïdes et les boucliers. Le Gardien au sabre double atteint **75,2 DPR sans ses buffs** au N26. Celui aux poings triple presque la tenue du Briseur grâce à l’armure tactique, au bouclier et à Barrière. Il peut aussi lancer Soins de maître.

### Brianna

| Build | Classes N26 | DPR N16 | Survie N16 | DPR N26 | Survie N26 | DPR CA 51 | Pts comp. |
|---|---|---:|---:|---:|---:|---:|---:|
| Duelliste échani, mains nues | SOL26 | 40,4 | 6,0 | 51,5 | 6,8 | 38,0 | 20 |
| Avant-garde, vibro-épée en lourde | SOL26 | 37,5 | 12,6 | 40,8 | 13,0 | 25,8 | 20 |
| Gardienne, sabre double en bure | SOL6/JGD20 | 122,3 | 4,4 | 173,0 | 5,6 | 154,8 | 20 |
| Gardienne, sabre simple en lourde | SOL6/JGD20 | 35,2 | 12,6 | 36,7 | 15,1 | 36,7 | 20 |

La Gardienne au sabre double prend la tête des dégâts, avec **77,0 DPR sans buffs** au N26. L’Avant-garde Soldat tient **13,0 rounds** et peut atteindre Résonance III. Pour protéger la ligne, les deux builds lourds se tiennent. La Gardienne lourde résiste mieux dans ce scénario et peut employer Vague ou Stase. L’esquive innée de Brianna dépend de la part de mêlée réellement reçue. Le budget de compétences est identique dans les quatre parcours testés.

### Mical

| Build | Classes N26 | DPR N16 | Survie N16 | DPR N26 | Survie N26 | DPR CA 51 | Pts comp. |
|---|---|---:|---:|---:|---:|---:|---:|
| Médecin de terrain, vibrolame | SOL26 | 12,1 | 9,2 | 11,1 | 10,9 | 9,9 | 40 |
| Soldat de couverture, vibro-épée | SOL26 | 37,5 | 10,0 | 40,8 | 13,7 | 25,8 | 40 |
| Consulaire offensif, vibro-épée en bure | SOL6/JCN20 | 132,3 | 5,2 | 140,4 | 5,4 | 103,5 | 60 |
| Consulaire de soutien, sabre simple | SOL6/JCN20 | 14,3 | 4,1 | 15,7 | 4,0 | 10,7 | 60 |

Le Soldat de couverture tient **13,7 rounds** et apporte le soin de groupe aux médipacs. Ce soin inné reste acquis après conversion selon la fiche. Le Consulaire offensif tire une grande part de son avantage de Vitesse III et Talent III. À buffs personnels coupés, il passe de **140,4 à 41,9 DPR**. Le Consulaire de soutien cumule les médipacs de groupe avec Soins III, Méditation III et Champ de stase. Sa Vague III vaut **54,1 dégâts attendus par lancer et par cible** sur l’étalon ordinaire, pour **44 PF**. La conversion ajoute **20 points de compétences** aux progressions testées.

### Mira

| Build | Classes N26 | DPR N16 | Survie N16 | DPR N26 | Survie N26 | DPR CA 51 | Pts comp. |
|---|---|---:|---:|---:|---:|---:|---:|
| Tireuse au disrupteur | SCT26 | 28,5 | 3,0 | 40,8 | 4,3 | 40,8 | 100 |
| Artificière, pistolet et lance-poignet | SCT26 | 36,6 | 3,3 | 49,9 | 3,4 | 49,9 | 122 |
| Éclaireuse, répéteur et esquive | SCT26 | 65,0 | 3,4 | 94,5 | 4,3 | 89,5 | 100 |
| Sentinelle, disrupteur en bure | SCT6/JSN20 | 86,4 | 2,9 | 146,2 | 4,0 | 138,5 | 100 |
| Sentinelle Gand, deux pistolets | SCT6/JSN20 | 34,1 | 4,0 | 56,8 | 5,6 | 35,3 | 122 |

Le répéteur lourd donne **94,5 DPR** à l’Éclaireuse, contre **40,8** au disrupteur avec Tir de sniper. Face à CA 51, ils atteignent **89,5** et **40,8**. La Sentinelle au disrupteur arrive à **146,2** avec buffs et **43,4** sans eux. La Sentinelle Gand est la plus endurante des cinq et combine **56,8 DPR**, deux pistolets, Barrière III et Insanité III. Elle garde le même budget de compétences que l’artificière mono à INT identique. Les deux gardent le lance-poignet.

#### Mira et Atton avec les mêmes familles d’armes

Les tables du build accordent à Mira **Visée VII (+7 Attaque à distance)** au niveau 25 d’Éclaireur et **Tir de précision III (+4 dégâts par tir)** au niveau 12 d’Éclaireur. Le simulateur compte maintenant ces dons automatiques d’après les niveaux dans cette classe. Mira possède aussi Tir rapide I au recrutement. Après réservation de leur don propre, elle dispose de **neuf choix** au N26 et Atton de **sept**.

À N26, même armure légère, caractéristiques de progression DEX puis CON aux N20 et N24, équipement choisi par le modèle, CA 44 et RD 8. Chaque colonne prend le meilleur profil mesuré pour son hypothèse parmi les variantes d’actif, de posture et de rangs de spécialisation sur l’arme indiquée. La colonne Mira mesure le tir régulier. Ses munitions spéciales et ses autres consommables apportent des dégâts et du contrôle à mesurer par utilisation.

| Arme et posture | Mira sans sournoise | Atton sans sournoise | Atton avec 40 % de sournoise |
|---|---:|---:|---:|
| Pistolet blaster, Duel | 71,2 | 55,2 | 95,1 |
| Deux pistolets blaster | 79,9 | 37,1 | 71,4 |
| Deux pistolets disrupteurs | 74,5 | 44,1 | 73,4 |
| Fusil blaster | 64,0 | 53,6 | 80,2 |
| Fusil disrupteur | 65,3 | 56,9 | 84,2 |
| Répéteur standard | 106,9 | 68,9 | 111,1 |
| Répéteur lourd | 94,5 | 73,9 | 111,7 |

Avec les mêmes dons choisis au **répéteur lourd** (Tir rapide II, Pénétrant III, Échani II), Mira atteint **85,5 DPR** en tir régulier face à CA 44, Atton **73,9**. Face à CA 51, ils obtiennent **76,5** et **45,2**. Les dons automatiques suffisent donc à creuser l’écart quand la défense augmente. Avec les meilleurs profils testés pour cette CA, Mira atteint **86,7 DPR** au répéteur lourd sans sournoise et Atton **68,3** avec 40 % de sournoise. À CA 44, son avance dépend des ouvertures. Atton rattrape le meilleur tir régulier de Mira au répéteur standard à partir d’environ **35 % de sournoise** sur son répéteur lourd dans le modèle. [Calcul des dons automatiques](../../../tools/balance.py)

## Compagnons à classe unique

Kreia et Visas sont déjà Jedi au recrutement. Mandalore, Hanharr et les trois droïdes gardent leur classe de recrutement.

| Build | Classes N26 | DPR N16 | Survie N16 | DPR N26 | Survie N26 | DPR CA 51 | Pts comp. |
|---|---|---:|---:|---:|---:|---:|---:|
| Kreia · Contrôle et Tempête | JCN26 | 7,5 | 2,7 | 21,2 | 2,8 | 12,5 | 115 |
| Kreia · Coordination et soins | JCN26 | 14,0 | 4,3 | 35,6 | 4,8 | 35,6 | 115 |
| Visas · Assaut à deux sabres | JSN26 | 57,7 | 4,4 | 67,3 | 6,2 | 59,0 | 60 |
| Visas · Duelliste protectrice | JSN26 | 15,6 | 3,6 | 15,6 | 3,7 | 13,9 | 60 |
| Mandalore · Répéteur lourd | SOL26 | 80,2 | 9,2 | 88,0 | 12,9 | 53,8 | 42 |
| Mandalore · Vibro-épée en lourde | SOL26 | 40,1 | 10,0 | 43,5 | 17,3 | 29,7 | 42 |
| Hanharr · Berserker à la hache | SCT26 | 47,5 | 5,0 | 53,7 | 5,5 | 53,7 | 66 |
| Hanharr · Garde à la vibrolame | SCT26 | 42,2 | 7,5 | 41,5 | 7,6 | 32,7 | 66 |
| T3-M4 · Astromécano de soutien | DRX26 | 6,6 | 3,1 | 7,1 | 3,6 | 3,0 | 183 |
| T3-M4 · Contrôleur à tourelle | DRX26 | 10,6 | 2,5 | 6,5 | 2,7 | 3,7 | 183 |
| G0-T0 · Écran de l’Échange | DRX26 | 4,5 | 3,0 | 3,3 | 3,2 | 1,7 | 147 |
| G0-T0 · Saboteur optique | DRX26 | 8,2 | 2,7 | 6,5 | 3,0 | 3,7 | 162 |
| HK-47 · Assassin au disrupteur | DRC26 | 20,1 | 4,7 | 22,7 | 5,5 | 12,8 | 80 |
| HK-47 · Appui au répéteur | DRC26 | 35,6 | 4,9 | 40,4 | 5,5 | 16,8 | 80 |

- **Kreia** assure le contrôle de zone avec Tempête III (**82,8 dégâts attendus par cible**, **54 PF**) ou la coordination avec Méditation III, Soins III et Revitalisation III. La résistance à la Force et l’Esquive Totale adverses font baisser le rendement offensif.
- **Visas** peut se concentrer sur le corps à corps ou préparer des fenêtres de contrôle et de soins. La protectrice a **27,3 dégâts par cible** avec Vague III (**40 PF**) et apporte Barrière et Méditation. Sa survie dépend du moment où elle déclenche sa Vision.
- **Mandalore** est le meilleur tireur monoclassé testé au N26 sans sournoise. Sa vibro-épée privilégie les malus de Résonance et gagne environ **4,3 rounds** de tenue sur son répéteur.
- **Hanharr** échange environ **12 DPR** sur l’étalon contre **2,1 rounds** de tenue avec la vibrolame. Il couvre Vigilance, Démolition et Réparation.
- **T3-M4** gère Réparation, Informatique et Sécurité. Le soutien s’appuie sur Dôme et Nanobots, le contrôleur sur Ancre et Tourelle. **G0-T0** combine Sécurité et Informatique avec Dôme et Balise, ou avec Surcharge optique et Ancre. Leurs armes servent surtout d’appoint.
- **HK-47** fait plus de dégâts réguliers en appui. Avec sournoise à 40 %, il monte à **45,5 DPR** au répéteur et **28,3** au disrupteur. Le choix de l’Assassin dépend du rendement des modules, des critiques confirmés et des charges récupérées. [Détail des modules et compétences](rapport_builds_monoclasses_compagnons_2026-12-12.md#ce-que-chaque-profil-apporte-au-groupe)

## Effet attendu des dons de niveau 15

Les tableaux mesurent les builds avant effet du don. La sensibilité ci-dessous réserve sa vraie place dès qu’elle est disponible. La perte mesurée dépend du don retardé dans la progression testée.

| Compagnon | Ce que le don proposé peut changer |
|---|---|
| Atton | Le répéteur conserve **64,0 DPR** avec la place réservée au N17. Au N26, une sournoise native de **10d6** toutes les 18 s représente au mieux **11,7 DPR** supplémentaires dans les fenêtres sans sournoise naturelle. La tenue reste le point faible. |
| Bao-Dur | Le répéteur passe de **59,2 à 50,0 DPR** en réservant le N17. Brèche technique peut gagner jusqu’à **15 points de chance de toucher** par attaque pendant deux rounds, selon la CA et les plafonds. Le rendement dépend des tirs et des coups de l’équipe pendant cette fenêtre et du coût de l’action utilisée pour ouvrir la brèche. |
| Brianna | À CA 51, sous l’hypothèse où l’ennemi l’attaque en mêlée, les **+3 Attaque** donnent **38,0 → 46,1 DPR** aux poings et **25,8 → 32,2** en lourde. Sur CA 44, ces profils sont déjà à 95 % de touches. Le **+2 CA** de la proposition protège aussi du dernier attaquant. |
| Mical | Au N26, Triage peut donner **26 PV temporaires** à chacun des membres organiques éligibles, soit **78 au total** si les trois étaient sous 50 % et sont soignés par son médipac. |
| Mira | Dans la progression initiale du répéteur et avec ses dons automatiques, réserver le N15 fait passer le DPR de **94,5 à 79,5**. Le comparatif optimise aussi de nouvelles variantes avec les neuf choix restants. L’Artificière s’évalue via les sauvegardes ratées et les actions gagnées grâce à Munitions de capture. |
| Mandalore | Le répéteur conserve **88,0 DPR** au N26 après réservation. Ralliement couvre jusqu’à trois rounds contre les effets à sauvegarde. L’essai doit mesurer sa valeur avec et sans Méditation de combat. |
| Hanharr | À CA 51, les **+2 Attaque** sur une cible blessée donnent **32,7 → 37,1 DPR** au Garde. Le Berserker est déjà au plafond sur ce profil. Le dé additionnel de la proposition vaut **4,5 dégâts bruts** de moyenne par déclenchement dans la seconde moitié des PV de l’ennemi. |

## Rejouer les profils

Le [catalogue TOML](presets_mono_vs_jedi.toml) reprend les dates des sélections qui alimentent le calcul de combat. Les dons de soutien qui n’entrent pas dans le DPR occupent leur place dans les progressions. Les autres variantes d’arme restent disponibles dans le catalogue général.

```powershell
.venv\Scripts\python.exe tools\balance.py --presets nests/Equilibrage/content/presets_mono_vs_jedi.toml --levels 16 26 --assassin-crit 0
.venv\Scripts\python.exe tools\balance.py atton mira --presets nests/Equilibrage/content/presets_mono_vs_jedi.toml --levels 26 --assassin-crit 0 --sneak 0 0.4
```

Les 74 lignes des deux niveaux ont été relancées via `balance.py`. Les classes, la CA, les DPR, la survie et les valeurs de Force ont été comparés aux résultats de la matrice. [Proposition des dons](<WIP - spec_dons_compagnons_organiques.md#proposition-à-discuter>)
