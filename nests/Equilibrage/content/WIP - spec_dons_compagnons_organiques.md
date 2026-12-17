# Refonte des compagnons organiques

## 1. Caractéristiques de départ

| Compagnon (Niv. départ)   | Vanilla (`FOR/DEX/CON/INT/SAG/CHA`) | Validé (`FOR/DEX/CON/INT/SAG/CHA`) | Tot. |
|:------------------------- |:-----------------------------------:|:----------------------------------:|:----:|
| **Atton Rand** (`SCD 3`)  | `12 / 16 / 14 / 10 / 10 / 12`       | **`10 / 15 / 12 / 14 / 10 / 14`**  | `75` |
| **Bao-Dur** (`TEC 6`)     | `14 / 10 / 14 / 15 / 14 / 10`       | **`13 / 9 / 16 / 17 / 14 / 8`**    | `77` |
| **La Servante** (`SOL 6`) | `14 / 16 / 14 / 10 / 10 / 14`       | **`14 / 16 / 14 / 10 / 14 / 10`**  | `78` |
| **Le Disciple** (`SOL 6`) | `14 / 16 / 14 / 10 / 10 / 14`       | **`14 / 9 / 15 / 12 / 14 / 15`**   | `79` |
| **Mira** (`SCT 6`)        | `10 / 16 / 12 / 14 / 11 / 10`       | **`11 / 15 / 12 / 14 / 14 / 10`**  | `76` |
| **Kreia** (`JCN 3`)       | `10 / 16 / 16 / 14 / 16 / 12`       | **`8 / 12 / 12 / 16 / 18 / 14`**   | `80` |
| **Visas Marr** (`JSN 6`)  | `12 / 18 / 12 / 10 / 12 / 15`       | **`12 / 17 / 12 / 10 / 14 / 14`**  | `79` |
| **Mandalore** (`SOL 5`)   | `15 / 12 / 15 / 12 / 12 / 12`       | **`15 / 10 / 16 / 12 / 10 / 15`**  | `78` |
| **Hanharr** (`SCT 4`)     | `20 / 13 / 20 / 10 / 12 / 8`        | **`20 / 14 / 20 / 10 / 10 / 8`**   | `82` |

## 2. Dons innés

Un don inné peut être ajouté quand il comble un manque marqué dans l'identité du personnage. Les dons innés sont indépendants du don sélectionnable de niveau 15.

| Compagnon | Don ou capacité | Effet |
|---|---|---|
| Mandalore | Spécialiste Haute Cadence | Les armes **Haute Cadence (HC)** utilisent le modificateur de **FOR** pour l'attaque et les dégâts, notamment ses blasters à répétition. Ce maniement traduit son expérience de chasseur de primes dans KotOR I. |
| Brianna (la Servante) | Prémonition du combat | **+10 % d'esquive contre les attaques de mêlée**. Brianna possède le don qu'elle enseigne à l'Exilé. |
| Visas Marr | Vision de Force | Visas active sa Vision de Force **une fois par combat**. L’activation conserve la **détection de la Vision de Force** et lui donne **+30 % d’esquive pendant 15 secondes**. |
| Hanharr | Résistance wookiee | Don unique qui accorde **10 % d'immunité à tous les dégâts** et **+4 PV par niveau**. Il remplace la progression de Robustesse wookiee. |
| Mical (le Disciple) | Médecin de terrain | Lorsqu’il utilise un médipac, celui-ci applique son soin à **chaque membre organique vivant du groupe** en un seul usage. |

## 3. Don sélectionnable au niveau 15

Chaque compagnon organique qui peut rester non-Jedi dispose d'**un seul don propre à son personnage**, sélectionnable **à partir de son niveau 15**.

Le don est actif tant que le compagnon a **zéro niveau de Jedi**. Si le compagnon acquiert ensuite un niveau de Jedi, le don cesse de produire ses effets. Les compagnons qui ont déjà un niveau Jedi au recrutement sont hors de ce dispositif.

### Proposition à discuter

Chaque don occupe un emplacement normal. La table `featgain.2da` du build intégré donne un emplacement au niveau 15 à Brianna, Mical, Mira, Mandalore et Hanharr. Le premier emplacement à partir de ce seuil arrive au niveau 17 pour Atton et Bao-Dur. Le coût du don se mesure aussi par la spécialisation qu’il retarde dans chaque build.

| Compagnon | Don proposé | Effet à essayer | Rôle |
|---|---|---|---|
| Atton | Tir déloyal | Toutes les 18 s, le premier tir réussi qui remplit les autres conditions de l’Attaque sournoise peut l’appliquer même de face. Un tir déjà sournois suit la règle normale et laisse le don disponible. | Créer sa propre ouverture en solo ou dans un groupe pauvre en contrôle. La portée et les immunités de la sournoise s’appliquent. |
| Bao-Dur | Brèche technique | Une fois par combat, dépense une action pour infliger **−3 CA pendant 12 s** à un ennemi à 10 m ou moins. | Préparer les tirs et les coups de l’équipe, y compris face aux cibles dépourvues de bouclier. |
| Brianna | Lecture échani | Pendant 6 s après une attaque de mêlée dirigée contre elle, Brianna gagne **+3 Attaque** contre son dernier attaquant de mêlée et **+2 CA** contre les attaques de mêlée de cet adversaire. Une nouvelle attaque actualise l’adversaire et la durée. | Exceller dans un échange prolongé aux poings ou avec une arme de mêlée. |
| Mical | Triage d’urgence | Une fois par combat, le premier médipac qui soigne au moins un membre du groupe sous 50 % de PV donne **autant de PV temporaires que le niveau de Mical pendant 12 s** à chaque membre organique vivant qu’il a soigné et qui était sous ce seuil avant le soin. | Donner du temps aux alliés les plus exposés après un soin de groupe. |
| Mira | Munitions de capture | Une fois toutes les 18 s, la prochaine fléchette ou roquette du lance-poignet ajoute **−50 % de vitesse de déplacement et −2 Réflexes pendant 6 s** aux cibles qui ratent la sauvegarde de la munition. | Contrôler les approches et préparer un explosif ou un autre effet à jet de Réflexes. |
| Mandalore | Ralliement mandalorien | Une fois par combat, dépense une action pour donner **+4 aux sauvegardes pendant 18 s** à Mandalore et aux alliés du groupe présents à 10 m ou moins. | Couvrir un passage sous les pouvoirs ou les effets de zone, au répéteur comme en mêlée. |
| Hanharr | Traque du blessé | **+2 Attaque** en mêlée contre une cible sous 50 % de PV. Son premier coup de mêlée réussi sur une cible sous ce seuil toutes les 6 s ajoute **1d8 dégâts**, hors multiplicateur de critique. | Accélérer la première élimination dans un groupe et la fin d’un duel. |

Les valeurs sont des points de départ. Mesurer en priorité le gain de sournoise en solo et en groupe, la précision gagnée par toute l’équipe avec Brèche technique et la fréquence d’échec aux sauvegardes face aux munitions de Mira. Comparer les variantes avec et sans don à équipement et budget de dons égaux. Les essais de conversion doivent couvrir aussi les effets temporaires déjà appliqués. [Catalogue des builds](builds_monoclasses_compagnons.md) · [Analyse des builds après les bases d’armes validées](../documentation/simulations_rapides.md#builds-à-revoir-avec-les-bases-validées)

### Variante de Tir déloyal pour Atton

Le don reste une seule sélection, au premier emplacement de Voyou éligible au N17. Au premier niveau Jedi, les deux effets cessent, y compris une protection déjà active.

- **Esquive ciblée.** Un tir réussi donne à Atton **+25 points d’esquive pendant 6 s** contre les attaques d’arme de l’ennemi touché, dans la limite du plafond d’esquive. Un tir réussi sur la même cible rafraîchit l’effet. Un tir réussi sur une autre cible déplace la protection vers cet ennemi.
- **Sournoise au pistolet.** Toutes les 18 s, le premier tir de pistolet réussi peut appliquer une Attaque sournoise à un ennemi qui cible Atton. Ce déclenchement remplace la condition d’ouverture. La portée et les immunités restent celles de la sournoise. Un tir déjà sournois laisse le don disponible.

Avec l’emplacement réservé au N17, les deux pistolets donnent **41,7 DPR sans sournoise** au N26 avant le don, et le répéteur du comparatif initial **64,0 DPR**. Face à un seul attaquant, l’esquive projetée fait passer leur survie d’environ **3,2 à 4,2 rounds** sur l’étalon. L’estimation suppose qu’Atton tire avant les attaques reçues et que l’esquive est active pendant les rounds où il touche au moins une fois. Le bonus offensif reste plafonné en régime continu à **14,0 DPR** pour le build aux pistolets, avec **12d6** par déclenchement et une disponibilité toutes les 18 s. [Comparaison des builds d’Atton](rapport_mono_vs_jedi_2026-12-13.md#atton)
