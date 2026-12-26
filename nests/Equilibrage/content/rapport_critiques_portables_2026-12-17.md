# Critiques portables et refonte d’Ataru

## Mains nues

Aux poings nus, Déluge gagne environ **5 % de dégâts directs** grâce au critique natif dans le modèle de référence. Le build léger de l’Exilé gagne **4,0 dégâts par round (DPR)** au N26. Avec 25 % de verdicts scriptés sur les touches, il obtient les deux critiques sur une même frappe dans **3,7 % des rounds**. Sur ces **4,0 DPR**, environ **1,0 DPR** provient des frappes où les deux verdicts coïncident.

| Profil sans gants | Chance de toucher | Frappes/round | DPR script seul → avec natif | Double par round |
|---|---:|---:|---:|---:|
| Exilé N8, Déluge | 95 % | 2 | 24,7 → 25,9 | 1,9 % |
| Exilé N16, lourde, Déluge III | 95 % | 2 | 36,8 → 38,8 | 2,5 % |
| Exilé N26, lourde, Déluge III | 95 % | 2 | 44,2 → 46,7 | 2,5 % |
| Exilé N16, légère, Déluge III | 95 % | 3 | 60,6 → 63,8 | 3,7 % |
| Exilé N26, légère, Déluge III | 95 % | 3 | 71,6 → 75,6 | 3,7 % |
| Brianna N14 / Exilé N16, Déluge I | 80 % | 2 | 31,0 → 32,6 | 2,0 % |
| Brianna N23 / Exilé N26, Déluge III | 80 % | 2 | 37,2 → 39,2 | 2,0 % |
| Bao-Dur N14 / Exilé N16, Puissance I | 65 % | 1 | 13,5 → 14,9 | 0,7 % |
| Bao-Dur N23 / Exilé N26, Puissance I | 60 % | 1 | 15,4 → 17,0 | 0,8 % |

Au N26, le même Exilé léger monte à **51,3 DPR** avec une Matraque et Déluge III, contre **75,6** aux poings avec le natif. Le build au sabre simple atteint **93,9 DPR**, le build au sabre double **195,4** et le disrupteur **175,0**. Chaque build conserve ses propres dons et améliorations dans ces trois derniers repères. La neutralisation des critiques natifs sur les armes correspond à la cible de la refonte, hors forme Ataru conservée provisoirement.

### Gants et manœuvres

**Comme observé en jeu sur le build portable**, un 20 naturel aux poings nus a déclenché à la fois un critique natif et un critique scripté, pour 69 dégâts. Avec les gants `a_gloves_01`, 21 attaques ont donné zéro critique natif, y compris sur un 20. Le relevé établit le cumul aux poings nus et le comportement de cette paire de gants. [Rapport de Test](../../Test/content/2026-12-25_critiques_portables/rapport.md).

**D’après la routine native examinée par Mod-Moteur**, le profil de base aux poings nus est 20/×2. Coup critique III élargit la menace à 17–20 et Attaque en puissance porte le multiplicateur natif à ×3. Les séries propres à ces deux manœuvres restent à vérifier dans le build portable. Le relevé existant donne un cas de cumul et la fréquence en jeu reste inconnue. [Mécanique de combat](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Combat) · [Relevés du journal vanilla](https://www.reddit.com/r/kotor/comments/1dpumec/can_you_actually_crit_without_a_weapon/).

| Exilé N26, légère, CA cible 44 et RD 8 | Sans gants, avec le natif | Gants de précision sans arme, script seul | Double par round sans gants |
|---|---:|---:|---:|
| Attaque ordinaire | 50,4 DPR | 51,5 DPR | 2,5 % |
| Déluge III | 75,6 DPR | 77,3 DPR | 3,7 % |
| Attaque en puissance III, natif ×3 | 78,8 DPR | 75,3 DPR | 2,5 % |
| Coup critique III, menace native 17–20 et script à 55 % sur touche | 73,4 DPR | 66,6 DPR | 20,8 % |

Les gants de précision donnent +1 Attaque et +2 dégâts contondants. Avec Déluge, contre la CA 56, ils font passer la précision de 70 à 75 % et donnent **61,0 DPR**, contre **55,6 aux poings nus** avec cumul. Le build léger bénéficie davantage de ces gants quand le +1 Attaque convertit une face du d20 en touche. Les gants de désintégration ajoutent **+1d6 Unstoppable** et les gants de foudre **+1 Attaque et +1d6 électrique** au N30. À 95 % de toucher et trois frappes, ce dé vaut jusqu’à **10,0 DPR** avant mitigation propre à son type. [Données d’équipement](../../../tools/dpr_data.json)

**Coup critique III est le cas à mesurer en priorité.** Avec la menace native 17–20 et une menace du script sur 25 % des touches, la fréquence simulée des doubles plafonne à **9,8 % des rounds** de deux frappes, avec les deux confirmations garanties. Le scénario à 55 % utilise 2 faces × 4 + 3 de Duel III pour le script et atteint **20,8 %**. Cette plage scriptée élargie est une hypothèse de simulation. La manœuvre coûte −5 CA dans le modèle.

Proposition de libellé après vérification des gants et des manœuvres. « Aux poings nus, un critique naturel confirmé peut se cumuler avec un critique du mod sur la même frappe. » Le 20 naturel est le déclencheur d’une attaque ordinaire. Le libellé couvre aussi une éventuelle plage élargie sur Coup critique.

### Hypothèses et calcul

Les résultats reprennent [les presets](build_presets.toml), [le modèle DPR](../../../tools/dpr_check.py) et [ses étalons](../../../tools/dpr_review.py), avec CA/RD 20/2, 29/5 et 44/8 aux N8, 16 et 26. Les compagnons ont 80 % de l’XP depuis le recrutement. La variante légère part du preset Exilé Impact, utilise FOR 14 / DEX 14 / CON 12 / INT 10 / SAG 16 / CHA 10 et remplace Juggernaut par Esquive Ballistique. Les trois attaques de Déluge en légère incluent une attaque de Vitesse II. Les manœuvres de l’Exilé au N26 sont évaluées en variantes du même profil. Le DPR mesure les frappes directes et leurs critiques. La riposte de Sérénité Ithorienne, les contrôles, les coups fatals, les immunités et les dégâts innés distincts de Brianna et Bao-Dur sont hors calcul du gain natif.

- Avec `p` la probabilité de toucher, la probabilité native par frappe vaut `min(p, w/20) × q` pour une plage de largeur `w`, où `q = borne((21 + Attaque − CA)/20, 0, 1)` est la probabilité de confirmation native. À la confirmation, les jets sont comparés à la CA directement. [Règles de confirmation](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Combat#Critical_Threat)
- Pour `s` la probabilité de critique scripté après une touche, deux jets indépendants donnent `P(double par frappe) = P(natif) × s` et `P(au moins un double en n frappes) = 1 − (1 − P(double))^n`. Le modèle utilise la largeur scriptée divisée par 20 pour `s`. Une confirmation propre au script ou une plage différente modifie `s`.
- Le supplément natif moyen vaut `n × P(natif) × (multiplicateur natif − 1) × dégâts multipliables`. Dans le tableau, le bonus Unstoppable reconstruit sa propre assiette à partir d’une frappe normale. S’il copie les dégâts réellement reçus, il peut recopier le supplément natif sur les doubles. Pour l’Exilé léger N26 avec Déluge, cette copie ajoute encore environ **1,0 DPR** par rapport au même modèle de copie avec le natif neutralisé, en plus des **4,0 DPR** du moteur. La RD déjà subie réduit aussi le montant copié sur les touches ordinaires.

### Sensibilité au premier script portable

Le résolveur en cours d’intégration copie les dégâts reçus et demande une confirmation par attaque de contact silencieuse. Aux poings, le script prend deux faces de base et trois de Duel III, soit 25 % de menace après une touche. Il applique cette même largeur aux manœuvres dans l’état du code consulté. Pour Déluge III léger N26, le supplément total lié au natif vaut `3,975 × (1 + 0,25 × taux de confirmation)`, car la vague recopie parfois le bonus natif. Les taux de confirmation sont des entrées de simulation à remplacer par des relevés en jeu. [Résolveur NWScript](../../../tools/build_scripts.py#L1632) · [Calcul de la menace](../../../tools/build_scripts.py#L1757).

| Réussite du contact | DPR script seul → avec natif, sans gants | Double par round | DPR avec gants de précision |
|---|---:|---:|---:|
| 50 % | 59,3 → 63,8 | 1,9 % | 65,7 |
| 75 % | 62,6 → 67,3 | 2,8 % | 69,4 |
| 95 % | 65,2 → 70,2 | 3,5 % | 72,3 |

Avec **75 % de réussite du contact** au N26, l’attaque ordinaire donne **44,9 DPR aux poings nus et 46,3 avec les gants**, pour **1,9 % de doubles par round** aux poings nus. Puissance III donne **73,0 et 68,8 DPR**, avec **1,9 %** de doubles si le natif reste ×3. Coup critique III donne **54,3 et 46,3 DPR**, avec **7,4 %** de doubles si la menace native reste 17–20. Le gain de Coup critique vient surtout des critiques natifs dans cette variante. Avec une menace native limitée au 20, Coup critique III donne les mêmes chiffres de dégâts directs et de doubles que l’attaque ordinaire.

## Vague critique Unstoppable

À montant brut et fréquence de déclenchement fixes, le passage du paquet critique en Unstoppable rend au plus une RD par critique, soit `min(RD applicable, montant du paquet)`. Le simulateur soustrait déjà une seule RD sur un critique natif intégré. Une variante fictive applique une deuxième RD au paquet critique distinct, puis la retire. La frappe initiale garde sa RD dans les deux cas.

| Profil | Niv. / RD | Paquet critique soumis à la RD → Unstoppable | Gain |
|---|---:|---:|---:|
| Poings, Exilé, Déluge | 8 / 2 | 23,9 → 24,7 DPR | +0,8 |
| Poings, Exilé léger, Déluge III | 16 / 5 | 57,0 → 60,6 DPR | +3,6 |
| Poings, Exilé léger, Déluge III | 26 / 8 | 65,9 → 71,6 DPR | +5,7 |
| Sabre simple, Coup critique III | 26 / 8 | 85,5 → 93,9 DPR | +8,4 |
| Double sabre | 26 / 8 | 193,9 → 195,4 DPR | +1,5 |
| Vibro-épée, Attaque en puissance III | 26 / 8 | 47,9 → 48,7 DPR | +0,8 |
| Disrupteur, dégâts déjà imparables | 26 / 8 | 175,0 → 175,0 DPR | 0 |

Le gain atteint **environ 9,8 %** sur le sabre simple optimisé critique, soit **7,60 → 6,92 rounds** sur 650 PV. Le stress test à RD 12 donne **+8,6 DPR** aux poings et **+12,5 DPR** au sabre simple. Pour Déluge III au N26, avec une confirmation scriptée réussie dans 75 % des cas, le gain imputable à la RD 8 passe de **+5,7 à +4,3 DPR**. Ces valeurs isolent la RD standard. Le traitement des immunités à Unstoppable et de l’assiette du paquet se vérifie dans le build.

## Ataru

### Repères des sept formes au sabre

L’archive locale 1.3.6 contient les sept lignes natives 258 à 264. La CA ci-dessous est nette par adversaire. Une forme native requiert un sabre en main directrice. [Règles des formes](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Forms#Lightsaber_forms).

| Forme | Attaque et dégâts | CA cible actuelle / autres | Parade de tirs | Protection contre la Force |
|---|---|---:|---:|---:|
| I · Shii-Cho | +1 Attaque | 0 / +3 | 0 | 0 |
| II · Makashi | +3 Attaque contre un porteur de sabre. +3 dégâts | 0 / 0 | −5 | +2 |
| III · Soresu | −1 face de menace | +2 / 0 | +4 | 0 |
| IV · Ataru | +1 face de menace | +3 / −2 | −4 | 0 |
| V · Shien | +2 Attaque. +1 au multiplicateur critique | −5 / 0 | +2 | 0 |
| VI · Niman | +1 Attaque | +1 / +1 | +1 | +1 |
| VII · Juyo | +1 attaque par round. +4 au jet de confirmation critique | −2 / −4 | 0 | −4 |

La protection contre la Force modifie le DD des pouvoirs reçus dans le sens inverse du chiffre indiqué. Le prototype retire une face de menace scriptée à Soresu quand elle en a au moins deux, et ajoute le point de multiplicateur de Shien au critique scripté. La confirmation propre à Juyo reste à raccorder. [Calcul des formes dans le prototype](../../../tools/build_scripts.py#L1789) · [Plan de Mod-Moteur](../../Mod-Moteur/plan.md).

### Options pour Ataru

Mod-Moteur a confirmé que la forme native 261 applique encore son +1 de menace avec `critthreat = 0`. La largeur de menace est lue comme non signée, donc une valeur négative dans la table ne compense pas ce décalage. Le premier build garde Ataru native et exclut provisoirement les frappes au sabre sous cette forme du verdict du mod. La forme vanilla donne au total +3 CA contre l’adversaire actuel et −2 contre les autres, avec −4 en parade de tirs et +1 face de menace. [Plan de Mod-Moteur](../../Mod-Moteur/plan.md) · [Effets vanilla](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Forms#Aggression_.28Ataru.29)

Le compte rendu transmis par Organisateur le 25 décembre confirme une menace native sur 20 (`21 − 1`) sous Ataru 261 et le malus de **−2 CA**. Sur les essais de confirmation par contact, les cibles à CA naturelle élevée ont donné **6/6** touches à CA 32 dont 18 naturelle et **10/10** à CA 28 dont 14 naturelle. La cible à DEX 42 et CA 30 a donné **3/8** touches. [Rapport de Test](../../Test/content/2026-12-25_critiques_portables/rapport.md).

- **A · Mobilité.** Sabre en main directrice, +15 % de déplacement, +2 Attaque au sabre, +1 face de menace scriptée et −2 CA générale. La vitesse sert à atteindre la prochaine cible. À vitesse libre, 15 % de vitesse supplémentaire raccourcit d’environ 13 % le trajet. Le cumul avec Vitesse et le délai réel jusqu’à la frappe se mesurent en jeu.
- **B · Assaut.** Sabre en main directrice, +2 dégâts de base au sabre, +2 faces de menace scriptée et −3 CA générale. La pression augmente dès que le personnage peut frapper de façon soutenue. Le gain s’ajoute à Coup critique et Acéré.

Chaque version remplace la défense monocible et le malus de parade natifs par ses propres règles. Le témoin et les options utilisent le même Exilé au sabre simple avec Coup critique III. La survie mesure le nombre de rounds sans soin sous les attaques de l’étalon. Pour la référence vanilla, seule la situation face à l’adversaire actuel est affichée. La colonne CA 64 augmente uniquement la défense de la cible. La vitesse de déplacement et les tirs déviés sont hors simulation.

| Forme | N16 DPR / survie en rounds | N26 DPR / survie en rounds | N26 contre CA 64, précision et DPR |
|---|---:|---:|---:|
| Témoin sans forme | 90,8 / 7,88 | 93,9 / 12,47 | 75 % / 74,1 |
| Référence Ataru vanilla, cible actuelle | 94,0 / 10,02 | 97,1 / 15,14 | 75 % / 76,7 |
| A · Mobilité | 94,0 / 6,89 | 97,1 / 11,16 | 85 % / 86,9 |
| B · Assaut | 103,8 / 6,49 | 106,5 / 11,16 | 75 % / 84,1 |

**Préférence proposée pour A.** Elle garde le rendement de l’Ataru de référence sur les étalons, augmente de **10 points** la précision à CA 64 et se distingue par le temps d’approche. B réduit le temps d’attaque sur 650 PV de 6,69 à 6,10 rounds par rapport à Ataru vanilla et renforce un profil déjà en dessous du repère de 10 rounds. Avec l’une ou l’autre version, vérifier le changement de forme et le retrait du sabre, la persistance après chargement et l’attribution des bonus à la bonne main. Pour A, mesurer le temps de contact avec et sans Vitesse. Pour B, mesurer l’interaction avec Coup critique III, Acéré et les Critiques massifs.

### C · Malus d’Attaque monocible

Proposition de l’utilisateur. Conserver **−2 CA générale** et **−4 en parade de tirs**. Appliquer **−5 Attaque** à l’adversaire engagé, sans sauvegarde, pendant un ou deux rounds. Pour un jet d’attaque de cette cible contre le porteur, la forme native donne `Attaque − (CA + 3)` et la variante `(Attaque − 5) − (CA − 2)`. Les marges sont égales tant que le malus s’applique intégralement. Conserver **+1 face de menace scriptée** pour retrouver la composante offensive de la forme.

L’essai en mémoire avec `dpr_check.py` et les profils de `dpr_review.py` retrouve exactement les mêmes dégâts reçus et la même survie pour le Gardien en duel aux N16 et N26, à effet actif en continu. Ces deux profils sous Coup critique sont déjà touchés à **95 %** sur les étalons. Un cas dans la plage sensible avec **Attaque adverse +39 et CA de départ 44** donne **65 % de touches** dans les deux formes. Un ennemi non marqué touche le porteur à **90 %** dans les deux formes. Contre un allié à CA 44, l’adversaire marqué passe de **80 % à 55 %**. Ce sont des jets d’attaque simulés, hors parade de tirs et autres modificateurs.

**Recommandation.** Tester d’abord **un round renouvelable**, avec une seule cible par porteur et un seul malus Ataru par cible. L’ennemi peut emporter le malus en attaquant un allié pendant la fenêtre. Quand le porteur engage une nouvelle cible, celle-ci remplace l’ancienne. Retirer le malus au changement de forme ou au retrait du sabre pour éviter de conserver le bénéfice après disparition de ses contreparties. Deux rounds servent de variante si le renouvellement laisse des trous trop fréquents contre la même cible.

**Avis de faisabilité de Mod-Moteur.** Le prototype archivé montre comment remplacer la forme 261 et activer sa remplaçante avec `SetCurrentForm`. La migration doit couvrir une sauvegarde chargée avec 261 active et sans sabre équipé. Les canaux `EffectACDecrease(2, AC_NATURAL_BONUS)` et `EffectBlasterDeflectionDecrease(4)` sont distincts. Le −5 Attaque réduit aussi le jet du tireur marqué auquel s’oppose la parade. À jet égal, le porteur a donc **5 points de marge de parade de plus** contre ce tireur qu’avec Ataru native. Le −5 s’applique sans sauvegarde et reste soumis à l’immunité native aux baisses d’Attaque. Sur Aspyr, les malus génériques venant de pouvoirs différents s’additionnent, tandis qu’un même ID de pouvoir valide retient le plus fort. La marque doit avoir une identité propre et rester active tant qu’au moins un porteur entretient cette cible. [Prototype archivé](../../Mod-Moteur/content/deploiement_fr_2026-12-14.md) · [API de parade](../../../_reference/scripts/nwscript.nss#L4284) · [API du malus d’Attaque](../../../_reference/scripts/nwscript.nss#L4188).

`GetAttackTarget` permet un suivi plus fréquent que le heartbeat de six secondes. `OnAttacked` arrive après le calcul de la frappe, et `OnDamaged` arrive ensuite. Le code confirme que le premier jet adverse peut précéder le malus. Mod-Moteur a transmis un essai limité à cette fenêtre, au renouvellement et au retrait de la marque. La variante reste à implémenter après arbitrage. [API de ciblage](../../../_reference/scripts/nwscript.nss#L3631) · [Protocole transmis à Test](../../Test/inbox.md).
