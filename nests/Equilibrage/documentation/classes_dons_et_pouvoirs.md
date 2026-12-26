# Classes, Dons, Postures & Pouvoirs de la Force

> Source opérationnelle : `csv/fr/Kotor 2 - rééquilibrage - WIP Feats.csv` et `Spé Pouvoirs.csv`. En cas de divergence, les CSV font foi.

## 1. Progression des classes (`featgain.2da` & `classpowergain.2da`)

Symétrie inverse Combattants ↔ Mages (calibrée sur les budgets Niv. 30, avec `BAB 1.0` `CLS_ATK_1` pour toutes les classes) :

| Famille de classes | Pouvoirs (Niv. 2–30) | Dons (Niv. 1–30) | Ports d'armure Niv. 1 |
| :--- | :---: | :---: | :--- |
| **Gardien / Maître d'Armes / Maraudeur Sith** | **12** *(répartis sur Niv. 2–30)* | **22** (`~2/3` + bonus) | Lourde *(Soldat : Lég., Interm., Lourde)* |
| **Sentinelle / Jedi protecteur / Assassin Sith** | **16** *(répartis sur Niv. 2–30)* | **18** (`~3/5`) | Intermédiaire *(idem Technicien)* |
| **Consulaire / Maître Jedi / Seigneur Sith** | **24** *(répartis sur Niv. 2–30)* | **15** (`1/2`) | Légère *(idem Voyou & Éclaireur)* |

- **Invariant BUG-004 / BUG-005** : aucune des 3 classes Jedi de base (`jgd`, `jsn`, `jcn`) n'a de pouvoir au niveau 1 (`ligne 1 = 0` dans `classpowergain.2da`, car la ligne 1 n'est jamais accordée à l'Exilé) ; le quota intégral **`12 / 16 / 24`** est réparti entre les niveaux **`2` et `30`** avec **0 niveau vide** (`don + pouvoir >= 1` sur `2..30`, empêchant tout blocage sur les niveaux à forme automatique).

## 2. Paliers de niveau, gating & compagnons

- **Paliers `mincharlevel`** : dons martiaux de base (Actifs vanilla, Robustesse, **4 Postures**) = **`1 / 4 / 8`** ; grands arbres (**Spé Carac**, **Spé d'arme**, **Armures**, **Éveil de Force** Amplifié/Pénétrant, **Tir de précision I–III**) = **`1 / 8 / 15`** (*Pouvoir Prolongé* = `1+`) ; **3 arbres utilitaires (*Infiltrateur / Sapeur / Émissaire I–II*)** = **`1 / 10`**.
- **Gating Classe / Prestige** :
  - *Éveil de Force* : R1 tous Jedi/Sith · R2 Consulaire/Maître Jedi/Seigneur Sith · R3 Maître Jedi/Seigneur Sith.
  - *Spé d'arme (8 familles)* : R1 tous · R2 Gardien/Sentinelle + prestiges · R3 Maître d'Armes/Maraudeur.
  - *Postures* : R1–R2 tous · R3 *Duel* tous, *Ambidextrie / Arme Lourde / Haute cadence* tous sauf Mages.
  - *Armures* : **zéro cascade** entre `Port Armure Légère / Intermédiaire / Lourde` (1 seul don pour débloquer n'importe quelle catégorie) ; les **3 arbres d'armures (*Esquive Balistique*, *Armure Tactique*, *Juggernaut* I–III)** sont **ouverts à toutes les classes organiques** aux paliers `1 / 8 / 15` (prérequis : port d'armure correspondant ; droïdes exclus).
  - *Spé Carac (6 arbres)* : **ouvertes à toutes les classes** (paliers `1/8/15`).
- **Compagnons** : classes non-Jedi (`SOL`, `SCT`, `SCD`, `TEC`, `DRC`, `DRX`) accèdent aux R3 pertinents au Niv. 15+ (`minattackbonus = 15`). Exceptions level-up Niv. 15+ : **Kreia** = Maître Jedi (tout *Éveil de Force*) ; **Visas** = Assassin Sith (*Armure Tactique III*, *Esquive Balistique III*, *Esquive Totale*). Récompense **Servante** (*Prémonition du combat*) remplacée par `+10 %` d'esquive en mêlée.

## 3. Postures & 8 familles de spécialisation d'armes

Dons vanilla **masqués/supprimés** : `DUELING` I–III, `TWO_WEAPON_FIGHTING` I–III, `FINESSE_MELEE_WEAPONS`, `FINESSE_LIGHTSABERS`, `WEAPON_FOCUS/SPEC` (pistolets, fusils, mêlée, sabres).

| Posture | Base moddée (sans don) | Rangs I → III |
| :--- | :--- | :--- |
| **Duel (`1M` ou mains nues)** | Mêlée `150 % FOR` ; distance `150 % DEX` | `+2/+4/+6 Atq` & plage de critique `+1/+2/+3` |
| **Ambidextrie (`2 armes`)** | Mêlée `100 %/50 % FOR` ; distance `100 %/50 % DEX` (`-6/-10`, `+2/0` si équilibrée) | `-6/-6 & +2 CA` → `-4/-4 & +4 CA` → `-2/-2 & +6 CA` |
| **Arme Lourde (`2M`)** | Mêlée `200 % FOR` ; distance `150 % DEX` | `+1/+2/+3 Atq` ; mêlée `215/235/250 % FOR` ; distance `165/185/200 % DEX` |
| **Arme haute cadence (`HC`)** | Mêlée `150 %/50 % FOR` ; distance `150 %/50 % DEX` ; **toutes `balanced`**, malus **`-5 CA`** | `+1/+1 & -3 CA` → `+2/+2 & -2 CA` → `+3/+3 & -1 CA` |

**8 familles** (Rang I = `+2 Atq & +2 Dégâts` partout) :

- **Impact** *(mains nues, matraque, torche, bâton, pique)* : R2 Renversement 1t (Vig, DD 10, proc `plage/20`) · R3 2t.
- **Traditionnelle** *(épées courte/longue/double, hache gamorréenne, lame wookiee)* : R2 Bris d'armure `-3 CA` 2t (Vig, DD 5, par coup) · R3 cumulable, `+1t`.
- **Résonance** *(vibrolame, vibro-épée, vibrolame double)* : R2 Ébranlement `-4 Atq & Dég` 1t (Réf, DD 5, par coup) · R3 empilable `-2/proc` (cap `-8`, durée rafraîchie).
- **Laser** *(sabre court, sabre, double sabre)* : R2 Bris de volonté `-4` saves 2t (Vol, DD 5, par coup) · R3 sans jet de sauvegarde.
- **Tir d'Assaut** *(pistolet blaster, carabine, blaster à répétition)* : R2 aucun malus en mêlée · R3 `+1 Atq/rd` main directrice.
- **Tir Pénétrant** *(blaster lourd, fusil blaster, arbalète wookiee, blaster lourd à répétition)* : R2 Repousse 3 m (Vig, DD 5, 1×/rd) · R3 `+5 Dégâts`.
- **Tir Tactique** *(ions et soniques)* : R2 Stun 1t + stun droïde (Vig, DD 10, proc `plage/20`) · R3 2t.
- **Tir Assassin** *(blaster de poche, disrupteurs)* : R2 Attaques sournoises `+2d6` (active la capacité) · R3 Multiplicateur de critique `+1`.

*Mains nues* : appartient à la famille **Impact** + posture **Duel** + chaîne *Spécialiste mains nues* plafonnée au Rang III (`+1d4 / +2d4 / +3d4` aux Niv. `4 / 12 / 19` base ou Niv. `4` prestige ; Rangs IV–VIII supprimés).

## 4. Les 6 spécialisations de caractéristique (mutuellement exclusives)

Ordre canonique : `FOR, DEX, CON, INT, SAG, CHA`. Le **premier Rang I acquis** fixe l'arbre actif (les 5 autres restent sélectionnables par limite moteur mais sans effet).

| Arbre | Rang I | Rang II | Rang III |
| :--- | :--- | :--- | :--- |
| **Raffinement Gamorréen** (`FOR`) | `+1 FOR` ; `+½ mod. FOR` toutes compétences | `+2 FOR` ; **Adaptateur Gamorréen** (établi portatif + bascule `2M/HC ↔ 1M`, mêlée & distance) ; arme `HC 1M` en main droite = `+1 atq/rd` (`0` CA, rien en main gauche) ; **n'interdit plus** les postures `2M`/`HC` | `+3 FOR` ; immunité au mental |
| **Techniques Echanis** (`DEX`) | `+1 DEX` ; Atq mêlée `FOR/DEX` | `+2 DEX` ; Dég mêlée `FOR/DEX` | `+3 DEX` et [compensation en esquive de la DEX bloquée](equipement_etabli_et_armures.md#plafond-desquive) dans la marge du +10 |
| **Résilience Zabrak** (`CON`) | `+1 CON` ; `RD +½ mod. CON` (sup.) | `+2 CON` ; transfusion : toutes les `6 s`, `5 % PV max → 5 % PF max` si `PF < 50 %` (jamais sous `75 % PV`, rituel complet `25 % ↔ 25 %`) | `+3 CON` ; toutes saves `+mod. CON` |
| **Chasseur de prime Gand** (`INT`) | `+1 INT` ; grenades & mines `+5 %` dég / rang total Démolition | `+2 INT` ; Atq & Dég distance `DEX/INT` | `+3 INT` ; rayon grenades `4 → 6 m`, perce *Esquive Totale*, `50 %` non-consommation |
| **Sérénité Ithorienne** (`SAG`) | `+1 SAG` ; **ajoute** `mod. SAG` à l'attaque | `+2 SAG` ; saves `+½ SAG` ; réussir une save inflige `SAG` dégâts à l'attaquant | `+3 SAG` ; `SAG` remplace `DEX` pour la CA ; ennemi qui rate subit `SAG` dégâts (contournent RD, pas de crit) |
| **Grâce twi'lek** (`CHA`) | `+1 CHA` ; compagnons `100 % XP` | `+2 CHA` ; groupe : saves `+mod. CHA` | `+3 CHA` ; `CA +mod. CHA` |

## 5. Dons transversaux & Pouvoirs de la Force

- **Éveil de Force (7 dons)** : *Pouvoir Amplifié I–III* (`+15/+30/+50 %` dégâts offensifs, coût `+2/+4/+6 PF`) · *Pouvoir Pénétrant I–III* (`+2/+4/+6 DD` offensifs/contrôle) · *Pouvoir Prolongé* (durée buffs `×2`).
- **Esquive Totale** (`FEAT_EVASION`) : réussite save AoE → `0` dégât ; échec → `÷ 2` (Jedi protecteur / Assassin / Visas Niv. 15+, Mira Niv. 6, Jedi/Sith ennemis Niv. 20+).
- **Tir de précision I–III** (`PRECISE_SHOT_I..III`, `Niv. 1 / 8 / 15`) : plafonné à 3 rangs (`+1 / +2 / +4` dégâts distance, `-2 / -4 / -6` parade Jedi ; Rangs IV–V supprimés, intégré dans `dpr_check.py`).
- **Don QoL hors combat** (ID `196`, fusion *Régénération Force + Vitalité*, `Niv. 4+`, organiques) : régénération accélérée **PV + PF** + **vitesse de déplacement `×2`** (non cumulable avec *Vitesse de Force*), **strictement hors combat**.
- **3 arbres utilitaires R1–R2 (`Niv. 1 / 10`)** — remplacent les 19 dons vanilla supprimés (*Conditionnement I–III*, *7× Class Skills* [accordés via `GrantFeat`], *Prudence / Empathie / Bricoleur I–III*) ; objets R2 non vendables, utilisables barre rapide, vérifiant `GetHasFeat` :
  - **Infiltrateur I–II** (*Informatique, Sécurité, Discrétion* en classe) : `+2 / +4` skills, `+2 / +4` Réflexes ; R2 = **Cellule déflectrice** (cd `60 s`, `24 s` : absorbe `10 + (3×Niv)/2` Énergie).
  - **Sapeur I–II** (*Réparation, Vigilance, Démolition* en classe) : `+2 / +4` skills, `+2 / +4` Vigueur ; R2 = **Grenade tactique** (cd `45 s`, `4 m` : `(Niv/2)d4` Perforant Réf `10+Niv+INT` ½ + `-2` Réf `6 s`, profite de *Gand I–III*).
  - **Émissaire I–II** (*Persuasion, Premiers secours* en classe, organiques seuls) : `+3 / +5` skills, `+2 / +4` Volonté ; R2 = **Injecteur de terrain** (cd `60 s`, `24 s`, personnel, 0 soin : `+(1 + Niv/10)` aux 6 caracs).
- **Pouvoirs standards (`Spé Pouvoirs.csv`)** : aucun pouvoir classique ajouté ; **aucun cap de dés en L3** ; **coûts PF évolutifs** `L1 10–20 / L2 20–35 / L3 35–65 PF` (calibrés sur réserves Niv. 25 `200/300/500 PF`). Nerf du haut du panier (*Tempête* `1d6/Niv` Réf sans drain PF, *Mise à mort* `1d8/Niv` sans `50 %` PV max, *Insanité* DoT mental `Niv/rd` + `-4/-6/-8 Atq` sans perte d'action, *Champ de stase* `36 s` DD Vig `-3/rd`, *Vague* = Tourbillon AoE `6 m / 12 s` Réf ½, *Festin de mort* L3 excédent de soin → PV temporaires `24 s`, *Barrière* & *Résist. Énergie* alignés en Armure intermédiaire `RD 2/4/6` personnel `60 s` `15/25/35 PF`, *Vitesse* L1–L2 autorisés en Armure légère [`+1 atq/rd`] et L3 en Bure uniquement [`+2 atq/rd`]).
- **6 Pouvoirs de Prestige (uniformisés `L1/L2/L3` aux niv. 1/5/9) & Ultimes d'alignement** :
  - *Stigmate de Force* (Maraudeur, Lourde, `30 s`) : `+2/+4/+6` FOR/DEX, imm. Stase/Paralysie, `+1 atq/rd` dès L1 (non cum. Vitesse), `-5 % PV max/rd` (arrêt ≤ `25 %`).
  - *Cicatrice de Force* (Maître d'Armes, Lourde, `30 s`) : soin `+2/+4/+6 % PV max/rd`, `+1/+2/+3` saves, imm. Peur/Stun (L2) et Paralysie (L3).
  - *Spectre de la Force* (Assassin, Interm., passif) : furtivité sans ceinture + Course furtive + `+4/+8/+12` Discrétion ; L2 embuscade `+2d6`/Stun 1t ; L3 kill → crit confirmé + `+25 %` esquive 2t.
  - *Affranchi de la Force* (Jedi protecteur, Lourde, passif) : `+1` / 8 rangs combinés sur 4 paires de compétences → Atq/Dég/CA/Saves (cap `+3/+5/+7`) ; L2 `+25 %` consommables ; L3 SR `15 + Niv`.
  - *Déchirure de la Force* (Seigneur Sith, Lourde, `45 s`, `15 m`) : `-2/-4/-6` Atq/Saves/CA (Vol annule).
  - *Écho des Liens* (Maître Jedi, Lourde) : partage buffs personnels avec allié proche (L1 `30 s`), groupe (L2 `45 s`), + soins partagés (L3 `60 s`, sans restriction d'armure).
  - *Grâce du côté Lumineux* (Interm., `50 PF`, instantané, *Vitesse* cap `+1 atq/rd` sous armure) · *Écrasement de Force* (Légère, `60 PF`, `1d8/Niv` purs sans cap + immo `6 s`, Vig ½ et annule).

## 6. Refonte des Droïdes (T3-M4, G0-T0, HK-47) — Validée 2026-12-03

> Spécification complète des 27 Tiers : [`../content/spec_refonte_droides_2026-12-03.md`](../content/spec_refonte_droides_2026-12-03.md).

- **Philosophie** : droïdes très utilitaires (hors HK-47, pas vocation à être gros DPS ni tanks, mais de vrais atouts de groupe). Les 6 Spé Carac organiques sont interdites aux droïdes ; les 3 compétences `droidcanuse = 0` (`Persuasion`, `Premiers secours`, `Discrétion`) restent interdites.
- **Progression & Skills** :
  - **T3-M4** : **15** capacités Niv. 30 (menu pouvoirs / Console Tactique), `11` dons, **5/5** skills droïdes (`skillpointbase 3` partagé `DRX`, `4` pts/niv puis `5` dès INT 18 N4). Stats `.utc` : `8/14/14/17/12/11`.
  - **G0-T0** : **12** capacités Niv. 30, `11` dons, **5/5** skills (`skillpointbase 3` partagé `DRX`, `5` pts/niv exacts à INT 18). Stats `.utc` : `8/14/16/18/12/12`.
  - **HK-47** : **9** capacités Niv. 30, `16` dons, **3/5** skills (`Démo, Vig, Rép`, `skillpointbase 2`). Stats `.utc` : `12/16/14/14/10/14`.
- **Dons uniques (paliers auto)** :
  - **T3-M4** (*Surcharge Astromécano*, `N1/N10/N18`) : Établi illimité en dialogue · Aura PJ `+2/+4/+6` Réparation & Informatique · `+1/+2/+3` aux DD de ses capacités droïdes.
  - **G0-T0** (*Réseau de l'Échange*, `N1/N10/N18`) : Aura PJ `+2/+4/+6` Sécurité, Vigilance & Discrétion · CA sur `max(INT, DEX)` (plafond blindage) · Immunité aux coups critiques pour tout le groupe.
  - **HK-47** (*Protocole d'Assassinat*, `N1/N11/N17`) : Attaque sournoise `+1d6/+2d6/+3d6` · Aura PJ `+2/+4/+6` Persuasion · `+1` charge sur coup critique confirmé (max `1× N1 / 2× N12 / 3× N22` par combat, sans dépasser le max).
- **Blindages droïdes (`baseitems.2da` 66/67/68)** alignés C3 : Léger `CA 5, DEX +10, RD 0` · Moyen `CA 7, DEX +5, RD 2/-` · Lourd `CA 10, DEX +1, RD 4/-`.
- **Économie d'énergie & 9 capacités × 3 Tiers (`N1 / N8 / N15`)** : coût fixe **`1` charge**, `0` regen en combat, **`1` charge / `15 s` hors combat** (+ plein sur transition/repos). Réserves max (`N1 / N8 / N16`) : **T3 `3→4→5` / G0-T0 `2→3→4` / HK `1→2→3`**. DD `10 + Niv + mod. INT`. Catalogue : *Impulsion IEM*, *Balise de Ciblage*, *Essaim de Nanobots*, *Déploiement de Tourelle* (laser → Gatling cône → explosion, 0 tir allié), *Ancre Magnétique*, *Surcharge Optique*, *Décharge en Chaîne*, *Dôme de Déflection*, *Rayon Découpeur*.
