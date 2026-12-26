# 3. Armures, Boucliers & Défenses

[← Page précédente : Dons & Spécialisations](02_dons_postures_et_specialisations.md) | [Introduction](README.md) | [Page suivante : Pouvoirs de la Force →](04_pouvoirs_de_la_force.md)

---

## Une vraie identité pour chaque catégorie d'armure

Dans le jeu de base, porter une armure en tant que Jedi était presque toujours un piège : elles bloquaient la majorité des pouvoirs de Force et offraient moins de Défense qu'une simple bure avec une bonne Dextérité.

Le mod redéfinit **chaque type d'armure** autour d'un rôle précis, avec une **Réduction de Dégâts (RD) native**, de nouveaux plafonds de Dextérité, un accès différent à l'établi et **trois arbres de dons dédiés**.

| Catégorie | CA de base *(avant → après)* | Plafond DEX *(avant → après)* | RD native *(Physique & Énergie)* | Emplacements à l'établi | Pouvoirs de Force autorisés |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Bures & Tenues** *(sans armure)* | `0` *(inchangé)* | Illimité *(sauf bures restrictives +5)* | **0** | Aucun *(0 emplacement)* | **Tous les pouvoirs** *(défense dépendant des buffs temporaires : Armure de Force, Vitesse, Talent)* |
| **Armure Légère** | `4–5` → **`5–6`** | `+4/+5` → **`+8 à +10`** | **0** | **1 emplacement** : Sous-couche légère uniquement *(15 pièces)* | Pouvoirs autorisés en légère *(**Vitesse R1–R2** [`+1 atq/rd`], Talent, Insanité R3, **Méditation R3**, Cri R2–R3, Foudre R2… ; bloque Vitesse R3, Armure de Force, Champ de stase R3, Tempête R3, Mise à mort R3, Absorption de vie)* |
| **Armure Intermédiaire** | `6–7` → **`7–8`** | `+2/+3` → **`+4 à +5`** | **RD `2/-`** | **2 emplacements** : Sous-couche complète *(identique Lourde)* + **Sur-couche exclusive renforcée** *(30 pièces)* | Pouvoirs autorisés en intermédiaire *(Soins, Revitalisation, Barrière, Résistance Énergie, Grâce LS, **Méditation R2**, Vague/Peste/Destr. droïde R2–R3, Stase R2, Horreur R2, Choc R1, Cri R1…)* |
| **Armure Lourde** | `8–9` → **`10–11`** | `0/+1` → **`+0 à +1`** | **RD `4/-`** | **1 emplacement** : Sous-couche complète *(30 pièces)* | Pouvoirs autorisés en lourde *(Corps de Force, Lancer de sabre, Résistance/Absorption Force, Parade/Renvoi, Ultimes de prestige, **Blessure/Étouffement R1–R2**, **Méditation / Poussée / Terreur / Étourdissement / Lenteur / Étourdissement droïde R1**)* |

> **Pouvoirs à restriction graduelle (10 lignées) & rétrogradation automatique :** sur 10 lignées offensives et de contrôle (détail dans [Pouvoirs de la Force](04_pouvoirs_de_la_force.md)), les rangs inférieurs sont utilisables sous une armure plus lourde que les rangs supérieurs. Si vous connaissez un rang supérieur (ex. R3) interdit par votre armure, **le pouvoir reste lançable, applique automatiquement le plus haut rang autorisé et vous rembourse instantanément la différence de PF** — aucun risque d'erreur au passage de niveau !

> **Ports d'armure gratuits dès le niveau 1 & fin de la cascade :** il n'existe plus aucun prérequis entre *Port d'armure légère*, *intermédiaire* et *lourde* — débloquer n'importe quelle autre catégorie coûte **1 seul don** pour toutes les classes organiques. Au niveau 1, chaque classe débute avec son port gratuit : **Soldat** (*Légère, Intermédiaire et Lourde* — privilège militaire unique), **Gardien Jedi** (*Lourde*), **Sentinelle Jedi & Technicien** (*Intermédiaire*), et **Consulaire Jedi, Voyou & Éclaireur** (*Légère*).

> **Fin des passe-droits sur les armures légères :** les **Combinaisons Ubese / de vol blindées** et les **Armures Zeison Sha / Jal Shey** ne bénéficient plus de leur passe-droit du jeu de base — elles suivent désormais exactement les mêmes restrictions de pouvoirs de la Force que toutes les autres armures légères.

> **Tenue de danse (`Slave_Outfit`) :** cette tenue sans armure bénéficie d'une exception unique — elle applique le **modificateur de Charisme (CHA)** à la CA plutôt que la Dextérité *(si CHA > DEX)*, tout en autorisant tous les pouvoirs de la Force.

> **Blindages Droïdes** (T3-M4, G0-T0, HK-47) : alignés sur les mêmes paliers défensifs que les armures organiques — **Blindage léger** (**`CA 5`**, plafond **`DEX +10`**, `RD 0`), **Blindage moyen** (**`CA 7`**, plafond **`DEX +5`**, **`RD 2/-`**) et **Blindage lourd** (**`CA 10`**, plafond **`DEX +1`**, **`RD 4/-`**).

> **Étiquetage en jeu :** toutes les armures et bures conservent leur description d'origine suivie d'un encadré récapitulatif indiquant leur catégorie, leur RD native et leur palier de pouvoirs de Force autorisés.

> **Armures de base fabricables dès le niveau 1 :** pour ne jamais dépendre du hasard du butin en début de partie, **4 armures de base sobres** (une par catégorie : *Bure d'exilé sobre*, *Combinaison légère de série*, *Armure intermédiaire de série*, *Armure lourde de série*) sont fabricables à l'établi dès le **niveau 1** (*Réparation 2 à 5*, `60` à `160` cr). Elles possèdent `-1 CA` par rapport aux modèles standards (la bure restant à `CA 0`) tout en conservant la RD native et tous les emplacements d'amélioration de leur catégorie.

> **Plafond partagé de CA d'esquive (`+10`) :** sur la fiche de personnage, la **CA de base de l'armure** et la **DEX admise** par son plafond effectif *(ajustements intrinsèques et sous-couches compris)* sont comptées séparément. En revanche, les bonus de **CA d'esquive** issus des dons, effets et propriétés d'équipement *(notamment Ambidextrie, Techniques Echanis III, les arbres d'armure, les propriétés de CA sur armure et les émetteurs de sabre défensifs)* s'additionnent dans le poste « dons et effets », **plafonné à `+10` au total**. Une fois ce plafond atteint, privilégiez d'autres effets (attaque, critique, contrôle) sur vos emplacements d'armes ou d'armure.

---

## Pourquoi les armures intermédiaires ont-elles des améliorations exclusives ?

Les armures intermédiaires incarnent l'**armure technologique et tactique** par excellence : là où les armures légères privilégient la souplesse et les armures lourdes le blindage brut, leur châssis modulaire accueille deux composants complémentaires. Concrètement, chaque catégorie s'améliore différemment à l'établi :
- **Armures Légères (1 emplacement — Sous-couche légère)** : accès aux **15 sous-couches légères** (*Anti-environnement*, *Bio-restaurative*, *Fortificatrice*).
- **Armures Lourdes (1 emplacement — Sous-couche complète)** : accès aux **30 sous-couches** (*communes* + *Renforçante FOR/CON*, *Flexible DEX max*, *Duracier Physique*).
- **Armures Intermédiaires (2 emplacements — Sous-couche complète + Sur-couche exclusive renforcée)** : sans aucun don requis, l'armure intermédiaire partage **les mêmes 30 sous-couches que l'armure lourde** et dispose en plus de l'exclusivité des **30 sur-couches renforcées** (*8 lignées* combinant résistances/immunités croisées, sauvegardes, discrétion, immunités aux effets de contrôle et renforts défensifs). C'est l'armure polyvalente et modulable par excellence !

---

## Les 3 Arbres de dons d'armure

Chaque type d'armure dispose désormais de son propre arbre de **3 dons** (Niv. 1 / 8 / 15), **ouvert à toutes les classes organiques** sans restriction de classe (seuls le port d'armure correspondant, le rang précédent et le niveau requis s'appliquent). Les bonus s'appliquent dès que vous portez une armure de la catégorie correspondante.

### 1. Esquive Balistique *(Armure Légère — Mobilité & Esquive)*
*Idéal pour les duellistes, éclaireurs et combattants agiles qui misent sur la chance d'esquiver complètement les coups.*

| Rang | Prérequis | Effet |
| :---: | :--- | :--- |
| **Esquive Balistique I** | Niv. 1+, Port d'armure légère *(toutes classes organiques)* | **`+10 %` d'esquive**, **`+2 CA`** |
| **Esquive Balistique II** | Niv. 8+, Rang I *(toutes classes organiques)* | **`+20 %` d'esquive**, **`+3 CA`** |
| **Esquive Balistique III** | Niv. 15+, Rang II *(toutes classes organiques)* | **`+25 %` d'esquive**, **`+4 CA`** |

### 2. Armure Tactique *(Armure Intermédiaire — Boucliers & Furtivité)*
*Idéal pour les profils ingénieurs, hybrides et furtifs : transforme les boucliers d'avant-bras en véritables murs d'énergie et autorise la discrétion en armure intermédiaire.*

| Rang | Prérequis | Effet |
| :---: | :--- | :--- |
| **Armure Tactique I** | Niv. 1+, Port d'armure intermédiaire *(toutes classes organiques)* | **`RD 1/-`**, **`+1 CA`**, **durée des boucliers `+100 %`**, **furtivité sans ceinture** *(en armure intermédiaire)* |
| **Armure Tactique II** | Niv. 8+, Rang I *(toutes classes organiques)* | **`RD 2/-`**, **`+2 CA`**, **absorption des boucliers `+50 %` (`×1,5`)**, accès à **Course furtive** *(en armure intermédiaire)* |
| **Armure Tactique III** | Niv. 15+, Rang II *(toutes classes organiques)* | **`RD 3/-`**, **`+3 CA`**, **absorption des boucliers doublée (`×2`)** |

### 3. Juggernaut *(Armure Lourde — Tank pur)*
*Idéal pour les combattants en première ligne qui veulent encaisser les coups sans broncher.*

| Rang | Prérequis | Effet |
| :---: | :--- | :--- |
| **Juggernaut I** | Niv. 1+, Port d'armure lourde *(toutes classes organiques)* | **`RD 1/-`**, **immunité à tous les dégâts `+5 %`** |
| **Juggernaut II** | Niv. 8+, Rang I *(toutes classes organiques)* | **`RD 2/-`**, **immunité à tous les dégâts `+10 %`** |
| **Juggernaut III** | Niv. 15+, Rang II *(toutes classes organiques)* | **`RD 3/-`**, **immunité à tous les dégâts `+15 %`** |

> **Combien un Juggernaut peut-il encaisser ?**
> En cumulant la RD native de l'armure lourde (`4/-`), *Juggernaut III* (`3/-`) et *Robustesse II* (`2/-`), vous atteignez **`RD 9/-` + `15 %` d'immunité à tous les dégâts** (sans plafond artificiel si vous ajoutez des résistances via votre équipement). Vous devenez pratiquement indestructible face aux escouades d'ennemis !

---

[← Page précédente : Dons & Spécialisations](02_dons_postures_et_specialisations.md) | [Introduction](README.md) | [Page suivante : Pouvoirs de la Force →](04_pouvoirs_de_la_force.md)
