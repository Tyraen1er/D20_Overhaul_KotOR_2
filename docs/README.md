# Guide du Joueur — *D20 Overhaul*

Bienvenue dans la documentation francophone de **D20 Overhaul**, le mod de rééquilibrage de **Star Wars: Knights of the Old Republic II — The Sith Lords**.

Ce guide a été conçu pour les **joueurs habituels de KotOR 2** : il ne contient aucun jargon technique ni détail de programmation. Il présente, **point par point**, tout ce que le mod change par rapport au jeu de base afin de vous aider à planifier vos personnages, choisir vos équipements et adapter vos tactiques de combat.

> **Note de l'auteur :** J'ai développé ce nouveau système seul, donc tous vos retours sont les bienvenus afin de continuer à l'améliorer. L'ensemble du projet est librement accessible sur mon GitHub ([github.com/Tyraen1er/Kotor-2--Remastered-Tyr](https://github.com/Tyraen1er/Kotor-2--Remastered-Tyr)) : j'autorise quiconque à utiliser mon travail (à but non lucratif), à en faire un fork ou à proposer des contributions (PR).

---

## Pourquoi ce mod ? (Philosophie générale)

Ce mod répond avant tout à **deux problèmes majeurs** du jeu d'origine :
1. **Des dégâts absurdes qui permettent d'éliminer les boss en un seul tour (one-shot)** : entre le cumul de bonus à l'établi et quelques combinaisons surpuissantes, certains builds pulvérisent les affrontements majeurs en 1 ou 2 tours, supprimant toute tension tactique.
2. **Un fort manque de diversité de builds** : les bures Jedi, le sabre laser et une poignée de pouvoirs (*Tempête de Force*, *Insanité*, *Vitesse de maître*) écrasent toutes les alternatives. Les armures, les armes à distance, les armes non-laser et plusieurs caractéristiques deviennent vite secondaires, d'autant que la moitié des ennemis organiques n'ont aucune défense particulière (la même stratégie fonctionne de Péragus à Malachor V).

**L'objectif du mod** est de retrouver des **combats tendus et tactiques** tout en rendant **chaque style de jeu viable, distinct et gratifiant** du niveau 1 au niveau 30 :
- Des **classes aux identités marquées** (combattant, hybride, utilisateur de Force).
- Des **armures utiles et spécialisées** (esquive en légère, technologie et boucliers en intermédiaire, tank pur en lourde).
- **8 familles d'armes** et **4 postures de combat** réellement différentes, au corps-à-corps comme à distance.
- **6 spécialisations de caractéristique** exclusives qui encouragent les builds originaux.
- Des **combats de boss tendus** (5 à 10 rounds) et des **familles d'ennemis** qui demandent de vraies adaptations tactiques.

---

## Petit lexique des abréviations utilisées

Si vous n'avez pas joué depuis longtemps, voici les abréviations que vous croiserez dans ce guide :
- **PV / PF** : Points de Vie / Points de Force.
- **CA** : Classe d'Armure (votre Défense : plus elle est haute, plus les ennemis vous ratent).
- **Atq / Dég** : Bonus d'Attaque (chance de toucher) / Bonus de Dégâts.
- **RD** : Réduction de Dégâts (ex. `RD 4/-` soustrait 4 points de dégâts à chaque coup reçu).
- **DD** : Degré de Difficulté d'un jet de sauvegarde (le score que la cible doit atteindre sur `1d20 + sa sauvegarde` pour résister à un effet).
- **Vig / Réf / Vol** : Les trois jets de sauvegarde — *Vigueur*, *Réflexes* et *Volonté*.
- **Notation en dés (`1d8`, `2d6`, etc.)** : Le mod remplace les plages du jeu de base (`1-8`, `2-12`) par la notation standard en dés : `2d6` signifie « lancer 2 dés à 6 faces » (soit de 2 à 12, avec une moyenne de 7).
- **FOR / DEX / CON / INT / SAG / CHA** : Force, Dextérité, Constitution, Intelligence, Sagesse, Charisme.
- **1M / 2M / HC** : Arme à une main / Arme à deux mains / Arme haute cadence *(armes doubles en mêlée et blasters à répétition à distance)*.
- **R1 / R2 / R3** : Rang 1, 2 ou 3 d'un don ou d'un pouvoir de la Force.
- **AoE** : Pouvoir ou attaque à effet de zone (touche plusieurs ennemis à la fois).

---

## Résumé express des plus gros changements

| Domaine | Dans le jeu de base | Avec D20 Overhaul |
| :--- | :--- | :--- |
| **Classes (Niv. 30)** | Les combattants ont presque autant de pouvoirs que les Consulaires | Symétrie claire : **22 dons / 12 pouvoirs** (Gardien), **18 / 16** (Sentinelle), **15 / 24** (Consulaire) |
| **Styles de combat** | *Duel* et *Combat à 2 armes* dominent tout | Anciens dons remplacés par **4 postures** (*Duel*, *Ambidextrie*, *Arme Lourde*, *Haute cadence*) ; **Forme IV (Ataru)** refondue |
| **Spécialisations d'armes** | Simple +1 Attaque / +2 Dégâts | **8 familles** avec effets tactiques uniques (Renversement, Bris d'armure, Ébranlement, Étourdissement…) |
| **Armes à distance** | La DEX n'ajoute aucun dégât | La **DEX ajoute aux dégâts à distance** (comme la FOR en mêlée) |
| **Caractéristiques** | Peu de façons de valoriser CON, INT ou CHA en combat | **6 arbres exclusifs** (un par caractéristique) pour créer des archétypes uniques |
| **Armures** | Peu d'intérêt pour un Jedi | **RD native** (Interm. 2 / Lourde 4), **3 arbres de dons**, **30 sur-couches exclusives** aux armures intermédiaires |
| **Pouvoirs de Force** | Coûts plats, *Tempête* et *Insanité* surpuissants | Coûts évolutifs par rang, pouvoirs rééquilibrés, **Éveil de Force**, **6 pouvoirs de prestige** refondus |
| **Établi & Améliorations** | Cumul massif de dégâts dès le milieu de partie | **1 seul emplacement de dégâts bruts** par arme, paliers de niveau à l'établi, toutes les armes de base fabricables |
| **Furtivité** | Peu rentable hors Attaque sournoise | La première attaque depuis la furtivité est un **critique confirmé** |
| **Droïdes** | Simples porteurs d'armes, utilitaire très limité | **Refonte complète** : 3 dons uniques évolutifs, **9 capacités × 3 Tiers**, Console Tactique & blindages rééquilibrés |
| **Ennemis & Boss** | Peu de résistances, boss tués en 2 rounds | **6 familles d'ennemis** aux défenses distinctes, combats de boss de **5 à 10 rounds** |

---

## Règles de base modifiées (actives dès le niveau 1, sans don)

Avant même de choisir le moindre don ou pouvoir, le mod modifie plusieurs règles fondamentales du moteur de combat et d'équipement par rapport au jeu d'origine :

- **Apparition des armes à deux mains (`2M`)** : les armes lourdes de mêlée (*Vibro-épée*, *Hache gamorréenne*, *Pique de Force*) et les fusils/arbalètes occupent les deux mains sans donner d'attaque supplémentaire, mais infligent de base **`200 % FOR`** en mêlée et **`150 % DEX`** à distance.
- **Armes à distance indexées sur la Dextérité (`DEX`)** : contrairement au jeu de base où la DEX n'ajoutait aucun dégât aux blasters, vos tirs ajoutent désormais votre modificateur de DEX aux dégâts (**`150 % DEX`** en arme 1M seule ou 2M, **`100 % / 50 % DEX`** à deux armes, **`150 % / 50 % DEX`** sur les blasters à répétition).
- **Armes haute cadence (`HC` — armes doubles & blasters à répétition) : malus de CA au lieu du malus d'attaque** : toutes les armes doubles et armes à répétition sont désormais équilibrées et perdent l'ancien malus d'attaque à deux armes (`-6 / -10`). À la place, elles appliquent un **malus natif de `-5 CA`** et infligent **`150 % / 50 %`** FOR (mêlée) ou DEX (distance).
- **Critique confirmé garanti en furtivité** : la **première attaque** portée dans les **6 secondes** suivant la sortie du mode furtif bénéficie d'un bonus de **`+50` en Attaque** (garantissant la touche) et **duplique la totalité de ses dégâts (Attaque sournoise comprise)** afin de simuler un coup critique confirmé. En jeu, ces dégâts doublés s'affichent sur une **seconde ligne de dégâts** dans le journal de combat, juste après l'impact initial. En plein combat, la ***Capsule fumigène tactique*** (fabricable au Laboratoire, *Démolition 8*) permet de rompre le ciblage (`6 s` d'invisibilité) et de redéclencher cette embuscade avec un générateur de furtivité ou ***Spectre de la Force***.
- **Scanner tactique gratuit (réservé au personnage joueur)** : un pouvoir hostile à **0 PF**, accessible à toutes les classes (sans restriction d'armure, longue portée, organiques et droïdes, dans le 3e emplacement au-dessus d'un ennemi), qui affiche les **PV, CA, esquive, RD, résistances et immunités** de la cible dans un pop-up mettant le jeu en pause (1 round en combat). Détails dans [Combat & Guide tactique des Ennemis](07_combat_et_ennemis.md).
- **Refonte des coups critiques (dégâts Imparables)** : les dégâts bonus d'un coup critique confirmé sont infligés en dégâts **Imparables**, qui **ignorent la Réduction de Dégâts (RD)** — garantissant l'impact complet de vos critiques même contre les boss, les bêtes et les armures lourdes. La plage critique, le multiplicateur et les éventuels bonus de *Critiques massifs* restent affichés dans l'encadré récapitulatif de chaque arme en jeu.
- **Mains nues comptées comme une arme à une main & double critique martial** : combattre à mains nues profite nativement des règles d'une arme 1M seule (`150 % FOR` en mêlée et compatibilité avec la posture *Duel*). Particularité martiale : **aux poings nus, un critique naturel confirmé peut se cumuler avec un critique du mod sur la même frappe**.
- **Ports d'armure simplifiés dès le niveau 1 & Réduction de Dégâts (RD) native** : plus aucune cascade entre les ports d'armure — débloquer n'importe quelle autre catégorie coûte **1 seul don** pour toutes les classes organiques, et chaque classe débute directement avec son port d'armure gratuit (**Soldat** : Légère, Intermédiaire & Lourde ; **Gardien Jedi** : Lourde ; **Sentinelle Jedi** & **Technicien** : Intermédiaire ; **Consulaire Jedi**, **Voyou** & **Éclaireur** : Légère). Les **3 arbres d'armures** (*Esquive Balistique*, *Armure Tactique*, *Juggernaut*) sont ouverts à **toutes les classes organiques** (Niv. 1 / 8 / 15). De plus, porter une **armure intermédiaire** confère nativement **`RD 2/-`** et une **armure lourde** **`RD 4/-`** (physique & énergie), et chaque catégorie possède ses propres emplacements à l'établi (1 Sous-couche légère en armure légère, 1 Sous-couche complète en lourde, et 2 emplacements en intermédiaire : Sous-couche complète + Sur-couche exclusive renforcée).
- **DD évolutifs pour les grenades, mines, roquettes et effets sur coup** : fin des DD fixes inutiles en fin de partie — les grenades suivent **`10 + Niveau + Mod. INT`**, les fléchettes/roquettes **`12 + Niveau + Mod. INT`**, les **mines posées par le groupe** **`16 / 17 / 18 / 19 / 20 + Niveau + Mod. INT`** selon leur palier *(les mines pré-placées dans les niveaux conservent leurs DD d'origine)*, et les effets sur coup des armes **`3 / 5 / 7 / 9 + Niveau + Mod. Caractéristique de l'arme`**.
- **Établi cloisonné et verrouillé par niveau** : un seul emplacement par arme ajoute des dégâts réguliers, toutes les armes de base non-laser sont fabricables dès le niveau 1, et les améliorations se débloquent par paliers de niveau du personnage (`Mk I : Niv. 1`, `Mk II : Niv. 10`, `Mk III : Niv. 15/18`, `Mk IV / Mk V : Niv. 20`).
- **Coûts en PF évolutifs, fin des plafonds au rang R3 & restrictions d'armure graduelles** : chaque rang de pouvoir coûte davantage en Points de Force (`R1 < R2 < R3`), et les pouvoirs de rang R3 progressent sans limite de dés jusqu'au niveau 30. De plus, sur **10 lignées offensives, tactiques et de contrôle**, les restrictions d'armure évoluent par rang (`R1 / R2 / R3`) avec **rétrogradation automatique et remboursement instantané des PF** si votre armure interdit le rang lancé (détails dans [Pouvoirs de la Force](04_pouvoirs_de_la_force.md)).
- **Notation des dégâts en dés (`1d8`, `2d6`, etc.)** : toutes les descriptions en jeu remplacent les plages d'origine (`1-8`, `2-12`) par la notation standard en dés.
- **Refonte des dons secondaires & utilitaires** : 19 anciens dons plats (*Condition physique*, *Prudence*, *Empathie*, *Bricoleur*, *Compétence de classe*) sont remplacés par **3 arbres utilitaires (`Niv. 1 / 10`)** — *Infiltrateur*, *Sapeur* et *Émissaire* — dotés chacun d'un **gadget rechargeable au Rang II**. *Tir de précision I–III* est recalibré sur `Niv. 1 / 8 / 15`, et le **Don QoL hors combat** (`Niv. 4+`, organiques) réunit régénération PV/PF et vitesse doublée **hors combat uniquement**.
- **Refonte complète des Droïdes (T3-M4, G0-T0, HK-47)** : chaque droïde reçoit un **don unique évolutif** (auras de compétences, établi portatif, immunité aux critiques de groupe ou micro-régénération sur critique), un accès à **9 capacités droïdes sur 3 Tiers** via sa **Console Tactique** (avec économie de charges et dialogue automatique de mise à jour au level-up) ainsi que des **blindages droïdes alignés sur les armures organiques** (`RD 2/-` moyen, `RD 4/-` lourd). Détails dans [Accès aux Dons & Compagnons](05_acces_dons_et_compagnons.md).

---

## Utilitaire compagnon (`Kotor2_D20_Overhaul_Utilitaire.exe`) & Mises à jour du mod

L'archive de distribution inclut l'utilitaire compagnon **`Kotor2_D20_Overhaul_Utilitaire.exe`**, conçu pour gérer vos sauvegardes en toute sécurité :
- **Conversion complète de sauvegarde** dans les deux sens entre **Vanilla (TSLRCM)** et **D20-Overhaul** ;
- **Réinitialisation (Respec) complète** de n'importe quel personnage (personnage principal ou compagnon) du **niveau 1 jusqu'à son niveau cible**, **sans toucher à son XP**, avec **renommage et multiclassage libres** ;
- **Sécurité intégrée :** création automatique d'une **sauvegarde de secours horodatée** avant toute écriture sur vos fichiers.

> **Recommandation après une mise à jour du mod :** il est **recommandé d'utiliser l'utilitaire de Respec après une mise à jour du mod dès qu'une classe a été modifiée** (comme la **Refonte Droïdes** en v1.2 pour T3-M4, G0-T0 et HK-47, ou un ajustement de table de progression), afin que vos personnages déjà présents dans une partie en cours bénéficient proprement de leurs nouvelles règles, compétences et progressions.

---
