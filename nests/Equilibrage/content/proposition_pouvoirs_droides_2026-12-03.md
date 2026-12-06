# Proposition d'équilibrage — Pouvoirs Droïdes, Charges & Identités Uniques

> Date : 2026-12-03 · Statut : **PROPOSITION À ARBITRER** (aucun CSV ni fichier moteur modifié).
> Complète [`audit_classes_droides_2026-12-01.md`](audit_classes_droides_2026-12-01.md) et [`proposition_refonte_droides_2026-12-01.md`](proposition_refonte_droides_2026-12-01.md).

---

## 1. Système de Ressource — Charges Tactiques (0 régénération en combat)

- **Principe** : Chaque capacité droïde consomme **1 charge** (système entier, très lisible et tactique). **Aucune régénération en combat** (seule exception : micro-régénération conditionnelle de HK-47).
- **Hiérarchie respectée** : **T3-M4 > G0-T0 > HK-47**.

| Droïde | Rôle tactique | Base (Niv. 1) | Palier 2 | Palier 3 | Palier 4 | Total Niv. 26+ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **T3-M4** | Soutien / Contrôle pur | **3** | **4** *(Niv. 8)* | **5** *(Niv. 15)* | **6** *(Niv. 22)* | **6 charges** |
| **G0-T0** | Hybride Tactique / Défense | **2** | **3** *(Niv. 10)* | **4** *(Niv. 18)* | **5** *(Niv. 25)* | **5 charges** |
| **HK-47** | Assassin / DPS Armes | **1** | **2** *(Niv. 10)* | **3** *(Niv. 18)* | — | **3 charges** *(+ regen kill)* |

- **Régénération hors combat** : **`1` charge toutes les `15 s` hors combat** *(recharge complète en 45–90 s, ou instantanée sur transition de zone / repos)*.
  - *Alternative plus fluide* : `1` charge / `10 s` hors combat.
- **Synergie de build optionnelle** : `+1` charge max via la Spé Droïde *Protocole Tactique* (Rang II ou III) si la refonte des 3 arbres droïdes est retenue.
- **Mode d'obtention des 9 capacités (à arbitrer)** :
  - *Option A (recommandée)* : **Dons dédiés** (1 seul rang par capacité, scaling automatique sur `Niv` et `mod. INT`, répartis en 3 paliers `Niv. 1 / 6 / 12`) — un droïde (budget 16 dons) en choisit 3 à 5 pour typer son build.
  - *Option B* : **Liste de capacités dédiée** (type sélection de pouvoirs) sans consommer le budget de dons martiaux.

---

## 2. Chiffrage des 9 Capacités Droïdes

**Conventions alignées sur [`contrat_mathematique.md`](../documentation/contrat_mathematique.md)** :
- **DD de sauvegarde** : `10 + Niv. droïde + mod. INT` *(identique aux grenades ; `12 + Niv + INT` si contrôle monocible)*.
- **Durée d'un round KotOR 2** : `3 s` (`6 s` = 2 rds, `9 s` = 3 rds, `12 s` = 4 rds, `15 s` = 5 rds, `18 s` = 6 rds).
- **Repères boss** : Early Niv. 8 (`120 PV`, `CA 20`, `RD 2`) · Mid Niv. 16 (`280–420 PV`, `CA 29`, `RD 5`) · Late Niv. 26 (`650 PV`, `CA 44`, `RD 8`) · Boucliers ennemis `50–100 PV`.

| # | Capacité | Palier | Zone / Portée | Effet chiffré & Scaling | Repères Early (N8) / Mid (N16) / Late (N26) |
| :-: | :--- | :---: | :--- | :--- | :--- |
| 1 | **Impulsion IEM / Brise-Bouclier** | Niv. 1 | Zone `6 m` (portée `15 m`) | **Détruit instantanément** les boucliers d'énergie actifs (sans save). Inflige **`1d6 + 1d4 / 2 Niv`** dégâts ioniques (Réf ½) **+ `75 %` de la valeur restante du bouclier brisé** en dégâts ioniques purs (sans save). | Base : `13,5 / 23,5 / 36` ion.<br>Sur bouclier `100 PV` : bris + **`+75`** dégâts bonus (total `~110` en Late). |
| 2 | **Balise de Ciblage** | Niv. 1 | 1 ennemi (`18 m`), **sans save** | Durée **`15 s` (5 rds)**. Tout le groupe gagne **`+3` Atq** (`+4` dès Niv. 15) et **ignore `1 + Niv/5` de RD** contre la cible marquée. | Ignore RD : **`2` (N8) / `4` (N16) / `6` (N26)** (perce 75 % de la RD d'un boss Late `RD 8`). |
| 3 | **Essaim de Nanobots** | Niv. 6 | Nuage `6 m` (portée `10 m`), **`12 s`** (4 ticks / `3 s`) | **Alliés (droïdes & organiques)** : soigne/répare **`(2 + Niv/2)` PV/tick** (`+mod. INT` au tick 1) et **purge Poison, Étourdissement & Peur** au tick 1.<br>**Ennemis organiques** : Vig (`10+Niv+INT`) ou **Poison `12 s`** (`1d4 + Niv/4` / tick et `-2` FOR/DEX/CON). | Soin total / allié (INT +4/+6/+8) : **`28 / 46 / 68` PV** *(vs Soins de maître ~80 instant)*.<br>DoT poison : `18 / 26 / 34`. |
| 4 | **Déploiement de Tourelle** | Niv. 6 | Invocation à `3 m`, **`18 s`** (6 rds), max 1 active | **PV** `20 + 6×Niv`, **CA** `12 + Niv/2`. Tire 1 salve/rd (`15 m`, Atq `Niv + INT`) : **`1d6 + Niv/2`** Laser ou Cryo (Cryo : **Ralenti `-50 %` vit. & `-2` Réf `6 s`**, Vig annule). **Explose** à la destruction/fin : **`1d6 / 2 Niv`** Feu/Énergie sur `4 m` (Réf ½). | PV : `68 / 116 / 176`.<br>Salve : `7,5 / 11,5 / 16,5`.<br>Explosion : `14 / 28 / 45,5`. |
| 5 | **Ancre Magnétique** | Niv. 1 | Point ciblé `15 m`, rayon **`6 m`** | **Attire** les ennemis vers le centre + **Immobilise `6 s` (2 rds)** + **`-2` Réflexes** (Vig `10+Niv+INT` : pas attiré, ralenti `3 s`). Dégâts d'impact légers : **`1d4 / 3 Niv`** contondants. | Contrôle de regroupement pur (setup grenades / AoE). Dégâts : `5 / 12,5 / 20`. |
| 6 | **Surcharge Optique** | Niv. 1 | Zone `6 m` (portée `12 m`) | Réf (`10+Niv+INT`) annule. Durée **`9 s` (3 rds)** : **`-4` Atq** (`-6` dès Niv. 15) et **Pris au dépourvu** (perd bonus DEX à la CA + **ouvre aux Attaques sournoises**). | Ouvre directement 3 rounds d'Attaques sournoises (HK-47, Atton, Mira, *Tir Assassin II*). |
| 7 | **Décharge en Chaîne** | Niv. 6 | `15 m`, rebondit sur **`+3` cibles** (`6 m`, 4 cibles max) | **`1d6 / 2 Niv + mod. INT`** dégâts Électriques (Réf ½). **`+50 %` dégâts** contre **droïdes et armures lourdes**. **Interrompt** l'action en cours + **Étourdi `3 s` (1 rd)** (Vig `10+Niv+INT` annule l'étourdissement). | Base : `18 / 34 / 53,5` *(vs Tempête L3 ~91)*.<br>Vs droïde / armure lourde : `27 / 51 / 80`. |
| 8 | **Dôme de Déflection** | Niv. 12 | Tout le groupe (`8 m` autour du droïde), **`18 s`** | Bouclier énergétique collectif absorbant **`25 + 3 × Niv`** dégâts **d'Énergie** (blasters, sabres, feu, élec., ion) **par allié**. Ne bloque pas le physique. | **`49 / 73 / 103` PV d'absorption par allié** (~309 PV groupe en Late). |
| 9 | **Rayon Découpeur** | Niv. 12 | 1 cible (`12 m`), **canalisé `9 s` (3 rds)** | Le droïde est **immobilisé et subit `-4` CA** pendant 3 rounds (interrompu si stun/knockdown). Faisceau plasma garanti (sans save, **ignore 50 % RD**) en **montée en température** :<br>• Rd 1 : `1d6 / 2 Niv`<br>• Rd 2 : `1d8 / 2 Niv`<br>• Rd 3 : `1d10 / 2 Niv` *(+ `mod. INT` par round)*. | Total sur 3 rds (avec INT) :<br>N8 : **`~66`** (55 % boss Early)<br>N16 : **`~126`** (35 % boss Mid)<br>N26 : **`~200`** (31 % boss Late, ~67 DPR). |

---

## 3. Dons Uniques & Refonte des Stats de Base

### Comparatif des stats de base (`.utc` vanilla vs proposition)

| Droïde | Vanilla (`.utc`) | Somme | **Proposition** | Somme | Justification |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **HK-47** *(Niv. 6, `DRC`)* | `FOR 16, DEX 16, CON 10, INT 14, SAG 12, CHA 10` | 78 | **`FOR 12, DEX 16, CON 14, INT 14, SAG 10, CHA 14`** | **80** | Corrige le `CHA 10` incohérent (droïde protocolaire/assassin), transfère `FOR 16` (inutile au fusil) vers `CON 14` & `CHA 14`. |
| **T3-M4** *(Niv. 3, `DRX`)* | `FOR 10, DEX 15, CON 14, INT 16, SAG 10, CHA 10` | 75 | **`FOR 8, DEX 14, CON 14, INT 18, SAG 12, CHA 10`** | **76** | `INT 18` dès Péragus : identité génie tech + alimente `max(INT, DEX)` et les DD de ses 6 charges. |
| **G0-T0** *(Niv. 6, `DRX`)* | `FOR 10, DEX 18, CON 16, INT 16, SAG 10, CHA 10` | 80 | **`FOR 8, DEX 14, CON 16, INT 18, SAG 12, CHA 12`** | **80** | Grâce à CA sur `max(INT, DEX)`, recentre `DEX 18` sur `INT 18` + `SAG 12 / CHA 12` (parrain tacticien de l'Échange). |

*(Repère compagnons organiques : Atton 74, Mira 73, Handmaiden/Disciple/Mand 78, Visas 79, Hanharr 83, Kreia 84.)*

### Détail des 3 Dons Uniques (progression auto `Niv. 1 / 10 / 18` ou `1 / 11 / 17` pour HK-47)

1. **HK-47 — *Protocole d'Assassinat*** :
   - **Attaque sournoise** : **`+1d6` / `+2d6` / `+3d6`** *(Niv. 1 / 11 / 17)*.
   - **Aura PJ (si HK-47 est dans le groupe actif)** : **`+2` / `+4` / `+6` en Persuasion**.
   - **Micro-régénération tactique** : récupère **`1` charge** tous les **`3` ennemis tués** par HK-47 en combat *(0 regen sur boss isolé, récompense le clean de packs sans casser la limite de 1→3 charges)*.

2. **T3-M4 — *Surcharge Astromécano*** :
   - **Établi portatif illimité** en dialogue.
   - **Aura PJ (si T3-M4 est dans le groupe actif)** : **`+2` / `+4` / `+6` en Réparation et Informatique** *(Niv. 1 / 10 / 18)*.
   - **Calcul balistique intégré** : Attaque et Dégâts à distance basés sur **`max(INT, DEX)`**.

3. **G0-T0 — *Réseau de l'Échange*** :
   - **Aura PJ (si G0-T0 est dans le groupe actif)** : **`+2` / `+4` / `+6` en Sécurité, Vigilance et Discrétion** *(Niv. 1 / 10 / 18)*.
   - **Matrice d'esquive prédictive** : la **CA** utilise **`max(INT, DEX)`** à la place de `DEX` *(soumise au plafond DEX du blindage, cohérent C3)*.
   - **Protocole Anti-Critique** : **Immunité aux coups critiques pour tout le groupe** tant que G0-T0 est présent dans le groupe actif.

---

## 4. Points d'arbitrage à valider avant passage en CSV / `Mod-Moteur`

1. **Paliers de charges & regen hors combat** : valider `T3 3→6 / G0-T0 2→5 / HK 1→3` et `1 charge / 15 s` hors combat ?
2. **Mode d'obtention des 9 capacités** : dons sélectionnables (1 rang chacun, paliers `1/6/12`) ou liste dédiée séparée des dons ?
3. **Articulation avec la proposition du 01/12** : combine-t-on ce chantier avec le socle `DRX` (`skillpointbase 1→4`, `6/8` skills, `16` dons, déblocage Actifs/Spé R2–R3, blindages C3) et les 3 arbres de Spé Droïde ? *(Si oui, *Protocole Tactique II* peut donner `+1 charge` au lieu de faire doublon avec le `max(INT, DEX)` de T3-M4.)*
4. **Validation des valeurs des 9 capacités & des nouvelles stats `.utc`** (ajustements éventuels avant saisie dans les CSV et transmission à `Rédacteur-en-chef` et `Mod-Moteur`).
