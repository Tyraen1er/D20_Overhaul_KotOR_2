## Open decisions

### D1 · Quelle identité donner à Ataru ?

La forme 261 associe sa CA monocible à une menace critique native. Les essais du 25 décembre retrouvent une menace sur 20 avec la largeur de menace à zéro. L’Ataru actuelle donne au total +3 CA contre l’adversaire ciblé et −2 contre les autres. Le prototype garde provisoirement cette forme. La refonte doit fonctionner avec les binaires d’origine. [Essais et variantes](content/rapport_critiques_portables_2026-12-17.md#ataru) · [Règle d’architecture](../Organisateur/intent.md#working-rules).

- **A · Mobilité** — +15 % de déplacement, +2 Attaque au sabre, +1 face de menace scriptée et −2 CA générale. Au N26, **97,1 DPR** sur l’étalon et **86,9** contre CA 64, avec **11,16 rounds** de survie sur l’étalon.
- **B · Assaut** — +2 dégâts de base au sabre, +2 faces de menace scriptée et −3 CA générale. Au N26, **106,5 DPR** sur l’étalon et **84,1** contre CA 64, avec **11,16 rounds** de survie sur l’étalon.
- **C · Duelliste** — Proposition de l’utilisateur. **−2 CA générale, −4 en parade de tirs et −5 Attaque à l’adversaire engagé**, sans sauvegarde. Avec le malus actif, un jet d’attaque de l’adversaire contre le porteur a le même seuil qu’avec les +3 CA nets natifs. Le malus protège aussi les alliés contre cette cible.

Je recommande **C** pour préserver le duel. Mod-Moteur confirme la faisabilité sur les binaires d’origine, y compris le +1 de menace scriptée. Le premier jet adverse peut précéder le malus. Contre un tireur marqué, le −5 Attaque améliore aussi la marge de parade de 5 points par rapport à Ataru native, même en conservant le −4 en parade. Le protocole transmis à Test vise seulement la pose, le renouvellement et le retrait du malus. **A** correspond à un changement de rôle vers la mobilité. [Comparaison et limites](content/rapport_critiques_portables_2026-12-17.md#ataru).

## Projects on hold

### Grande Bête d’Orage

Le boss `c_stormbeast004` de `902mal` est Set 5. À N29, la sensibilité du build Duel à deux coups de 181 dégâts physiques par round donne environ **4,37 rounds sans soin**. Une reprise pourra examiner la cadence, les dégâts et le cri. [Audit du bestiaire](content/audit_bestiaire_2026-12-13.md#diagnostic-et-ordre-de-vérification).

### Implants à verrou de CON (`12 / 14 / 16 / 18`)

- État des lieux fait le 2026-12-07 (aucun don requis dans KotOR 2, uniquement CON de base ; impact modéré grâce au plafonnement `Implants.csv`). Statu quo conservé pour le moment.

### Périmètre de la prochaine release

Vérifier avec Distribution le périmètre de la release réservée à [BUG-007](../Retours-Utilisateurs/content/bugs.md). Garder le recrutement, les sept bases d’armes et les autres travaux indépendants hors de ce lot.

### Durée des combats et pression des groupes

Le [contrat mathématique](documentation/contrat_mathematique.md) fixe deux minima, 10 rounds pour les combats de boss et 5 rounds de survie de l’Exilé sans soin. Vérifier aussi que les postures, spécialisations d’armes, spécialisations de caractéristique et armures respectent le contrat.

- Mesurer le déclenchement de Tir Assassin III sur les deux disrupteurs et le contrôle des armes Tactique sur les mêmes cibles. Examiner ensuite l’option du pistolet à 19–20. [Proposition et simulations](documentation/simulations_rapides.md#proposition-de-statistiques-darmes-de-base).
- Mesurer Zakkeg comme référence d’une seule barre en comptant la régénération de sa peau, puis la pression de groupe chez Azkul et la Matriarche. Relever les stats et le temps par phase sur Atris, Nihilus, Sion et Traya. Comparer un build de référence, le disrupteur et le double sabre aux deux minima. Compter les PV rendus par les soins d’IA d’après le journal de combat et vérifier la contribution de Tir Assassin III et des buffs avant d’arbitrer un changement de stats. [Audit des scripts](content/audit_scripts_boss_2026-12-13.md) · [Soins des Set 5](documentation/ennemis_et_boss.md#5-soins-des-set-5-pendant-une-phase).
- Mesurer la pression des groupes standards et élites de Telos, Dxun, du Ravageur et de Malachor. Observer la première élimination, la durée de la rencontre et l’autonomie de l’Exilé face aux attaquants encore actifs. Mesurer aussi les solos imposés d’Atton et de HK-47 avec les builds réellement joués. Relever les contrôles subis, le ciblage, les soins et les renforts par branche. [Catalogue par module et Set](content/audit_rencontres_2026-12-13.md).

### Dons des compagnons organiques

Chaque compagnon organique qui peut rester non-Jedi doit avoir un seul don propre sélectionnable à partir de son niveau 15 et actif avec zéro niveau de Jedi. Les cinq dons et capacités innés de la fiche de refonte donnent à Mandalore, Brianna, Visas, Hanharr et Mical leurs effets distinctifs.

- Préparer l’implémentation des [cinq innés validés](<content/WIP - spec_dons_compagnons_organiques.md#2-dons-innés>) et intégrer leurs effets au simulateur. Utiliser les [builds monoclasses](content/builds_monoclasses_compagnons.md) pour vérifier les effets conditionnels en jeu. Tester la détection et la réactivation entre deux combats pour Visas, ainsi que l’usage d’un médipac de Mical dans un groupe mixte.
- Discuter la [proposition des sept dons sélectionnables](<content/WIP - spec_dons_compagnons_organiques.md#proposition-à-discuter>) et comparer les effets retenus au [comparatif mono et Jedi à niveau égal](content/rapport_mono_vs_jedi_2026-12-13.md). Vérifier la désactivation dès le premier niveau Jedi, ainsi que l’accès aux premiers emplacements éligibles (N15 ou N17 selon la classe) avec l’XP de recrutement et de progression réelle.
- Transmettre les dons à `Organisateur` une fois leur conception terminée.

### Contrôles du recrutement et des armes

Le [rapport de contrôle du build intégré](../Mod-Moteur/content/controle_recrutement_armes_2026-12-13.md) donne les valeurs attendues.

- Reprendre le contrôle d’installation du lot de travail lorsque sa distribution sera planifiée.
- Relever en jeu les caractéristiques de départ des neuf compagnons au recrutement, depuis des sauvegardes antérieures à leur création. [Protocole de recrutement](../Mod-Moteur/plan.md).

### Brouillon du CSV de fabrication

Demande d’`Organisateur` du 17 décembre 2026. Adapter `tools/build_craft_csv.py` pour qu’il génère son brouillon dans `nests/Equilibrage/content/`. Les modifications mécaniques du `Craft.csv` de `csv/fr/` restent soumises à validation directe de l’utilisateur. Le brouillon permet de préserver les noms français et les descriptions relevant du `Rédacteur-en-chef`.

### Vérifications en jeu de la Foudre

L’[audit de la Foudre](content/audit_foudre_2026-12-16.md) compare les 38 familles de pouvoirs et chiffre une piste de rééquilibrage. Relever les cibles atteintes, les PF débités, les sauvegardes et le délai jusqu’à la première élimination sur un groupe compact au N16, un groupe dispersé avec accès à Tempête et une cible Sith au N26. Établir le comportement en jeu avant toute décision sur les valeurs.

### Ajustements suggérés par les deux retours joueur

Les essais de BUG-010 confirment la compensation d’Échani III jusqu’au plafond de CA des dons et effets. La description française et les guides FR expliquent désormais la limite. Le Rédacteur-en-chef a transmis le texte à Traducteur-EN. La formulation de référence dans la colonne `Changement (mod)` indique encore une suppression du plafond de DEX et reste à aligner. Pour les autres signalements, vérifier les paquets de Puissance III et le lieu du premier duel échani. [Résultats du test](content/audit_retours_joueur_2026-12-20.md#6-techniques-echanis-iii--vérifier-la-ca-totale).

- **Rencontres et Force.** Comparer trois rencontres à l’entrée précoce et tardive. Tester ensuite la valeur d’un contrôle armuré dont un effet bref subsiste sur sauvegarde réussie. Kreia et la Foudre servent de témoins au pilote.
- **Compagnons.** Essayer des choix initiaux plus cohérents pour Bao-Dur, Atton et Visas. Pour Mandalore, vérifier le tireur FOR après implémentation de l’inné Haute Cadence de la fiche existante.
- **Droïdes.** Tester la contribution d’un marquage à la pose de la Tourelle, l’interruption réelle de Décharge et les PV utiles et purges de l’Essaim.
