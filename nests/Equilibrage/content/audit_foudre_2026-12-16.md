# Audit comparatif de la Foudre de Force

**Verdict.** Foudre (rang II) est surpuissante comme source de dégâts immédiats contre les groupes que son cône atteint. Dès le niveau 9, elle possède les mêmes dégâts par cible que Tempête (rang III), à 30 PF au lieu de 50, et reste utilisable en armure légère. Tempête achète une autre couverture. Choc (rang I) présente le même problème de progression en duel, avec la même formule à 15 PF. Mise à mort, Lancer de sabre, les contrôles et les soins conservent des usages où ils dominent.

## Ce que lance la 1.3.1

La table `spells.2da` de l’installation Steam FR donne les coûts et niveaux ci-dessous. Le `k_sp1_generic.ncs` installé a la même empreinte SHA-256 que celui du ZIP 1.3.1 (`3b1991ad…25f666d`). Le désassemblage de ce fichier et de la sortie du build local donne la même branche Foudre. Le générateur au tag `1.3.1` et le générateur courant concordent sur cette branche. [Installation contrôlée](../../Mod-Moteur/content/installation_steam_1.3.1_2026-12-14.md) · [Script de combat](../../../tools/build_scripts.py#L3062).

| Pouvoir | Niveau d’accès | PF de base | Armure maximale pour cet effet | Cibles | Dégâts moyens bruts au N26 |
| --- | ---: | ---: | --- | --- | ---: |
| Choc I | Premier choix Jedi | 15 | Intermédiaire | Une cible | 91 |
| Foudre II | 9 | 30 | Légère | Cône de 16 m | 91 par cible |
| Tempête III | 18 | 50 | Bure | Rayon de 10 m au point ciblé | 91 par cible |

- Les trois lancent **`1d6 × niveau total` sans plafond**. Le cap de 10 dés de Foudre II figure dans la colonne de référence du CSV et dans `force_audit.py`. Dans la référence NWScript locale, le bloc imposant ce cap est déjà commenté. Le script de l’Overhaul appelle directement `Sp_CalcDamage` avec le niveau total aux trois rangs. Tempête inflige uniquement des dégâts électriques, avec le drain de PF retiré. [CSV](<../../../csv/fr/Kotor 2 - rééquilibrage - Spé Pouvoirs.csv>) · [Référence](../../../_reference/scripts/k_inc_force.nss#L2677) · [Simulateur](../../../tools/force_audit.py#L126).
- Un jet de **Réflexes** réussi divise les dégâts par deux. **Esquive Totale** donne zéro en cas de réussite et réduit de moitié les dégâts du cône et de la sphère même sur échec. Sur Choc, Esquive Totale donne aussi zéro sur réussite, et les dégâts restent entiers sur échec. La branche renvoie directement depuis le gestionnaire maison et contourne le test `ResistForce` du chemin de référence. Plusieurs autres pouvoirs refondus font de même, dont Mise à mort, Cri et les drains de vie. Le code confirme le contournement du test NWScript. L’observation d’éventuels filtres moteur supplémentaires reste à faire dans le journal de combat. [Gestionnaire et retour anticipé](../../../tools/build_scripts.py#L3899) · [Test de résistance de référence](../../../_reference/scripts/k_inc_force.nss#L162).
- Le repli transforme Tempête en Foudre en légère ou en Choc en intermédiaire. Foudre devient Choc en intermédiaire. L’armure lourde bloque la lignée. Le remboursement scripté est l’écart de coût **de base**, soit 20, 35 ou 15 PF selon le repli. Il ne recalcule pas les ajustements d’alignement. Corps de Force ne relève pas le DD de cette lignée, qui est absente de la liste d’éligibilité au bonus. [Repli et remboursement](../../../tools/build_scripts.py#L2982) · [Éligibilité au bonus de DD](../../../tools/build_scripts.py#L2743).

## Comparaison chiffrée

Les valeurs sont des dégâts attendus **par cible et par lancer**. Les profils reprennent les Consulaires de `make_casters`, avec les sauvegardes des boss étalons du contrat. Au N16, DD 37, Amplifié II et sauvegardes Réf/Vig/Vol `25/27/29`. Au N26, DD 57, Amplifié III et `36/38/40`. Le profil Sith du N26 reprend les mêmes statistiques, ajoute +6 en Volonté, Résistance à la Force 46 et Esquive Totale. Les PF indiqués sont le coût de base plus Amplifié, avant alignement, remboursement du cristal, Corps de Force ou régénération. Dégâts hors forme de Force, résistance aux dégâts, bouclier et vulnérabilité propres à la cible. [Profils](../../../tools/force_audit.py#L167) · [Sauvegardes des étalons](rapport_stats_boss_early_mid_late_2026-12-11.md#1-boss-étalons-du-contrat-dpr_datajson) · [Calcul des coûts](../../../tools/build_scripts.py#L2773).

| Pouvoir | N16 ordinaire · dégâts / PF | N26 ordinaire · dégâts / PF | N26 Sith · dégâts / PF | Avantage tactique |
| --- | ---: | ---: | ---: | --- |
| **Choc I** | **56,0 / 19** | **132,8 / 21** | **129,4 / 21** | Débit par PF sur une cible |
| **Foudre II** | **56,0 / 34** | **132,8 / 36** | **64,5 / 36** | Dégâts instantanés sur tout le cône |
| **Tempête III** | Accès N18 | **132,8 / 56** | **64,5 / 56** | Couverture circulaire |
| Lancer de sabre II | 51,6 / 34 | 97,3 / 36 | 97,3 / 36 | Jusqu’à 3 cibles, sans sauvegarde, armure lourde, sabre requis |
| Étouffement II | 52,3 / 34 | 129,4 / 36 | 129,4 / 36 | Étourdit 6 s sur échec de Vigueur, armure lourde |
| Mise à mort III | 67,4 / 49 | 166,5 / 51 | 166,5 / 51 | Dégâts de duel, étourdit 6 s sur échec de Vigueur |
| Écrasement de Force | Quête et alignement | 166,5 / 66 | 166,5 / 66 | Dégâts purs et paralysie 6 s sur échec de Vigueur, armure légère |
| Cri de Force II | 34,6 / 29 | 87,5 / 31 | 24,2 / 31 | Cône de 10 m, −4 aux six caractéristiques sur échec de Volonté |
| Cri de Force III | 34,6 / 44 | 87,5 / 46 | 24,2 / 46 | Sphère de 12 m, −6 aux six caractéristiques sur échec de Volonté |
| Champ de mort II | 29,7 / 44 | 73,8 / 46 | 73,8 / 46 | Rayon de 10 m, soin du lanceur selon le total calculé |
| Festin de mort III | Accès N18 | 73,8 / 61 | 73,8 / 61 | Même zone et dégâts, excédent de soin en PV temporaires |
| Destruction de droïde III | 52,3 / 39 sur droïde | 129,4 / 41 sur droïde | — | Rayon de 6 m, immobilisation 12 s sur échec de Vigueur |

Le Cri III utilise bien une sphère de 12 m dans le script, et les trois Cris appliquent la réduction d’Esquive Totale malgré un jet de Volonté. Le chiffre de Destruction de droïde utilise un droïde sans résistance à la Force ni Esquive Totale doté des sauvegardes étalons. Le pouvoir passe par le traitement standard et conserve son test de résistance. [Cri](../../../tools/build_scripts.py#L3526) · [Destruction de droïde](../../../_reference/scripts/k_inc_force.nss#L1127).

### Ce qui change selon la rencontre

- **Début et milieu de jeu.** Au N8, Choc donne **17,2 dégâts pour 17 PF** sur l’étalon, contre **12,7** pour Blessure et **22,6** pour Lancer de sabre I avant sa réduction de dégâts éventuelle. Au N16, Foudre II passe de **34,8** dégâts avec le cap du simulateur à **56,0** avec le script, soit **+61 %**. Si les trois cibles sont atteintes, le lancer donne **168 dégâts** contre **155** pour Lancer de sabre II au même coût. Sur une Sentinelle N16 (DD 27, Amplifié I), le Lancer de sabre II passe devant par cible, **45,5 contre 33,3**, et Foudre le dépasse en dégâts totaux à partir de cinq cibles quand le sabre touche ses trois cibles. [Profils](../../../tools/force_audit.py#L167) · [Sélection des cibles du sabre](../../../tools/build_scripts.py#L3442).
- **Groupes de fin de jeu.** Sur trois cibles ordinaires étalons, Foudre II donne **398 dégâts pour 36 PF**, Tempête **398 pour 56**, et Lancer de sabre II **292 pour 36**. Sur cinq cibles, Foudre monte à **664** et le sabre reste à **292**. Ce sont des dégâts avant excès sur des ennemis déjà proches de zéro PV. Si le cône atteint deux cibles, la sphère doit en atteindre quatre pour être plus rentable en PF (trois suffisent pour infliger plus de dégâts en un lancer). Le Cri III peut lui aussi passer devant Foudre en exploitant sa couverture circulaire et ses malus. Avec 500 PF au coût modélisé, on dispose de **13 Foudres** ou **8 Tempêtes**.
- **Duel et durée.** Au N26, sur l’étalon ordinaire à 650 PV, Choc donne la même pression électrique que Foudre ou Tempête et vaut **6,33 dégâts/PF**, contre **3,69** et **2,37**. Mise à mort inflige **25 %** de dégâts de plus par lancer et menace d’étourdir. `650 ÷ dégâts moyens` donne **4,9 lancers équivalents** pour la lignée électrique et **3,9** pour Mise à mort. Ces deux résultats passent sous le minimum de 10 rounds si on lance une fois par round. Les phases, soins, immunités et interruptions d’un boss réel peuvent changer ce classement. [Minima de durée et de survie](../documentation/contrat_mathematique.md#1-cibles-dpr-nets--durées-de-boss-ttk).
- **Sith et Esquive Totale.** Au N26, Foudre et Tempête tombent à **64,5** sur l’étalon Sith, tandis que Choc garde **129,4**, Mise à mort **166,5** et le sabre **97,3**. Chez la Sentinelle N26 (DD 42, Amplifié I), Foudre passe de **64,9** contre l’étalon ordinaire à **13,0** contre son équivalent Sith. Absorption de Force III rend en moyenne **53 PF** au lanceur par cible de cet étalon pour une dépense modélisée de **21 PF**, dans la limite de sa réserve. Elle inflige **38,5 dégâts** par cible utilisatrice de Force. Le contournement de Résistance à la Force reste significatif. Si le modèle appliquait la résistance 46 et créditait +6 en pénétration, le même Consulaire ne passerait ce filtre que **35 %** du temps. Sa Tempête tomberait alors à **22,6** par cible, contre **64,5** via le chemin scripté observé. [Traits Sith](../../../tools/build_scripts.py#L1136) · [Absorption](../../../tools/build_scripts.py#L3488) · [Hypothèse de pénétration du simulateur](../../../tools/force_audit.py#L44).
- **Soldats, Mandaloriens, bêtes et droïdes.** La RD des boss et des bêtes vise le physique, et celle des boss couvre aussi les blasters. La résistance de famille des soldats et des Mandaloriens couvre blaster et feu. L’électricité de Foudre contourne ces protections spécifiques. Les boucliers ou résistances couvrant l’électricité et les immunités tous dégâts restent des réponses. Contre un groupe compact de droïdes, Destruction de droïde garde sa spécialité avec 12 s de contrôle et un coût inférieur à Tempête. Les Réflexes des Assassins Sith pénalisent davantage la lignée. [Défenses du bestiaire](../documentation/ennemis_et_boss.md#2-matrice-des-profils-défensifs-par-famille-scaling-continu-sur-niv-pj) · [Types de dégâts protégés](../../../tools/build_scripts.py#L1213).
- **Alignement.** Foudre est obscure, Lancer de sabre et Vague sont neutres, et Champ de stase et Destruction de droïde sont lumineux. Le surcoût des pouvoirs opposés à l’alignement renforce l’intérêt de ces alternatives sur un Jedi lumineux. Les chiffres par PF du tableau utilisent une base commune pour rendre les pouvoirs comparables. [Coûts et alignements](../../../docs/04_pouvoirs_de_la_force.md).

### Valeur des contrôles et du soutien

- **Contrôle de groupe.** Sur l’étalon N26, Vague donne **76,1 dégâts attendus par cible** sur 12 s avant RD physique et environ **1,9 round de tourbillon** par cible contrôlable en moyenne. Champ de stase donne **2,23 rounds de paralysie** attendus par cible contrôlable à Vigueur 38, puis **1,28** si Vigueur passe à 42. Ces actions peuvent réduire la pression dès le prochain tour, même face à des ennemis qui survivraient à Foudre. [Tourbillon et Vague](../../../tools/build_scripts.py#L3213) · [Jets successifs de Stase](../../../tools/build_scripts.py#L2923).
- **Affaiblissement et dégâts différés.** Insanité III cumule **132,6 dégâts attendus par cible** sur l’étalon N26 si tous ses ticks se terminent, et impose −8 Attaque pendant 1 ou 4 rounds selon la sauvegarde. Sur l’étalon Sith, le total est **97,5** malgré +6 Volonté. Peste paie 35 PF de base pour un malus allant jusqu’à −9 aux six caractéristiques, avec faible pression immédiate, jets répétés et propagation opportuniste. Le Cri combine dégâts instantanés et affaiblissement. [Insanité](../../../tools/build_scripts.py#L3108) · [Peste](../../../tools/build_scripts.py#L2874) · [Cri](../../../tools/build_scripts.py#L3526).
- **Soin et endurance.** Festin de mort calcule environ **222 PV** de soin et de PV temporaires potentiels au total si trois organiques étalons sont atteints au N26. Soins de maître rend **85 PV à chaque membre organique éligible** avec les SAG/CHA du profil et retire poison et étourdissement. Un combat de plusieurs rounds donne aussi du temps à Vitesse pour répéter ses attaques supplémentaires et à Méditation de combat pour faire profiter tout le groupe de ses bonus. [Festin de mort](../../../tools/build_scripts.py#L3161) · [Soins de maître](../../../_reference/scripts/k_inc_force.nss#L2355) · [Méditation](../../../tools/build_scripts.py#L3379).

## Couverture des 38 familles du CSV

| Famille | Rôle qui détermine le choix face à la lignée électrique |
| --- | --- |
| Aura / Bouclier / Armure de Force | Défense et sauvegardes personnelles, surtout utile si le combat se prolonge. |
| Barrière de Force | RD physique personnelle sous armure intermédiaire. |
| Talent de Force | Caractéristiques du groupe, préparation des attaques et du DD des pouvoirs. |
| Guérison / Soins | Rétablissement collectif et retrait de conditions. |
| Revitalisation | Récupération des alliés tombés et de leurs actions. |
| Étourdissement / Stase / Champ de stase | Suppression d’actions sur les organiques contrôlables, Vigueur. |
| Étourdissement / Désactivation / Destruction de droïde | Contrôle spécialisé et fort débit électrique au rang III sur droïdes. |
| Prémonition du combat | Esquive de mêlée passive, récompense de quête. |
| Grâce du côté Lumineux | Mise en place simultanée de trois buffs, réservée à l’alignement et à la quête. |
| Écho des Liens | Multiplie la valeur des buffs personnels et des soins dans une équipe de Maître Jedi. |
| Influence / Domination | Dialogue. |
| Méditation de combat | Amplifie l’attaque du groupe et peut abaisser les sauvegardes ennemies. |
| Pointe de vitesse / Vitesse | Mobilité, CA et attaques supplémentaires. Gros rendement martial sur plusieurs tours. |
| Résistance à l’énergie | RD personnelle, dont l’électricité, sous armure intermédiaire. |
| Corps de Force | Convertit une part des coûts en PV et remonte les DD des pouvoirs éligibles. |
| Parade / Renvoi grâce à la Force | Protection passive contre les tirs. |
| Poussée / Tourbillon / Vague | Contrôle et dégâts contondants, surtout sous armure. |
| Résistance / Immunité contre la Force | Protection contre les pouvoirs qui passent par le test de résistance. |
| Suppression / Destruction de Force | Dissipation avant les attaques suivantes. |
| Subterfuge / Confusion | Distraction ou retournement d’une cible, selon disponibilité et éligibilité. |
| Lancer de sabre | Dégâts réguliers sans sauvegarde, jusqu’à trois cibles dès le N9. |
| Subterfuge / Confusion des bêtes | Utilité raciale et de quête. |
| Contrôle de la respiration | Protection contre le poison et utilité de quête. |
| Spectre de la Force | Furtivité, embuscade et critiques propres à l’Assassin. |
| Vision de Force | Repérage et utilité de quête. |
| Prémonition | Utilité de scénario. |
| Absorption de Force | Drain et récupération de PF, dégâts sur les utilisateurs de la Force. |
| Absorption de vie / Champ de mort / Festin de mort | Dégâts et soin du lanceur, puis réserve de PV temporaires. |
| Terreur / Horreur / Insanité | Malus d’Attaque et dégâts différés, Volonté. |
| Cri de Force | Dégâts plus malus de caractéristiques, autre géométrie et autre sauvegarde. |
| Choc / Foudre / Tempête de Force | Dégâts électriques immédiats, scaling et tarif favorables aux rangs I–II. |
| Lenteur / Affliction / Peste | Maladie, malus de caractéristiques et propagation conditionnelle. |
| Blessure / Étouffement / Mise à mort | Dégâts de duel et étourdissement aux rangs II–III. |
| Déchirure de la Force | Affaiblissement de groupe et préparation des jets, Seigneur Sith. |
| Écrasement de Force | Dégâts purs et contrôle en duel, accès de quête et d’alignement. |
| Stigmate de Force | Cadence martiale et immunités du Maraudeur, contre dépense en PV. |
| Cicatrice de Force | Soin progressif et immunités du Maître d’armes. |
| Affranchi de la Force | Passif du Protecteur, bonus martiaux et utilitaires liés aux compétences. |

[Catalogue des pouvoirs](<../../../csv/fr/Kotor 2 - rééquilibrage - Spé Pouvoirs.csv>) · [Guide des pouvoirs](../../../docs/04_pouvoirs_de_la_force.md).

## Priorité d’ajustement

Donner aux trois rangs des usages qui se justifient par leur coût. Le premier essai que je retiendrais est **un plafond différencié pour Choc et Foudre**, avec Tempête conservée comme source de dégâts de zone sans plafond. Pour Foudre, un plafond illustratif à **16 dés** préserve sa montée du N9 au N16 et donne **81,6 dégâts attendus par cible au N26**, soit **−39 %** sur l’étalon. Avec les coûts actuels, cela donne **2,27 dégâts/PF** contre **2,37** pour Tempête. Un plafond à 10 dés produirait **50,9** au même niveau, déjà un cran très inférieur. L’option centrée sur la géométrie consisterait à réduire le coût de Tempête et à resserrer le cône de Foudre. Elle corrigerait le prix de la couverture, tout en conservant la pression des rangs I et II en fin de jeu.

Le contournement de Résistance à la Force concerne plusieurs branches. Mesurer en jeu le journal sur une cible à Résistance élevée avant de l’utiliser comme levier général. Vérifier en priorité un groupe ordinaire compact avec un Consulaire N16, un groupe dispersé avec accès à Tempête, puis un Sith N26 avec et sans Esquive Totale. Relever les cibles effectivement atteintes, les PF débités, les sauvegardes et le délai jusqu’à la première élimination.

### Reproduction des calculs

Pour chaque somme possible des dés, appliquer le multiplicateur Amplifié avec division entière, puis la réduction entière de sauvegarde. Pondérer succès et échec avec `p(échec) = min(0,95, max(0,05, (DD − sauvegarde − 1) / 20))`. Pour les groupes, multiplier par le nombre de cibles atteintes ayant le même profil. Pour Champ de stase, additionner les probabilités cumulées des six échecs successifs avec un DD de 57, 54, 51, 48, 45 puis 42. Vague utilise six ticks dont le montant est l’entier `Amplifié(Niv) / 3`. Insanité utilise la moyenne d’un ou quatre ticks selon la sauvegarde, à partir de son tick immédiat. Les résultats décrivent des scénarios simulés et les instructions du script. Le nombre de cibles effectivement atteintes, la cadence et la totalité des dégâts ou PV utiles dépendent du combat joué.
