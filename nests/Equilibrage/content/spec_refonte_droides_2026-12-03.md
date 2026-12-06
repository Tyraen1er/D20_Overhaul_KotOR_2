# Spécification d'Équilibrage — Refonte Droïdes (Étapes 1 à 6)

> Date : 2026-12-03 · Statut : **VALIDÉ (Étapes 1 à 6)** — transmis à `Organisateur` pour orchestration (`Rédacteur-en-chef`, `Mod-Moteur`, `Traducteur-EN`, `Distribution`).
> Philosophie : **Droïdes très utilitaires** (hormis HK-47, pas vocation à être gros DPS ni tanks, mais de vrais atouts de groupe).

---

## 1. Socle de classe, Capacités au Niv. 30, Skills & Dons (VALIDÉ)

| Droïde | Capacités Niv. 30 *(menu pouvoirs)* | Compétences de classe *(sur 5 `droidcanuse = 1`)* | `skillpointbase` | Gains/niv *(INT vanilla)* | Budget dons Niv. 30 |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **T3-M4** | **15** *(5× T3 / 9)* | **5/5** : `Info, Rép, Sécu, Démo, Vig` | **3** *(partagé `DRX`)* | **4** *(5 dès INT 18 N4)* | **11** *(inchangé)* |
| **G0-T0** | **12** *(4× T3 / 9)* | **5/5** *(partagé `DRX`)* | **3** *(partagé `DRX`)* | **5** *(INT 18, 0 pt mort)* | **11** *(inchangé)* |
| **HK-47** | **9** *(3× T3 / 9)* | **3/5** : `Démo, Vig, Rép` | **2** | **3** *(INT 14)* | **16** *(inchangé)* |

- `Persuasion`, `Premiers secours` et `Discrétion` restent `droidcanuse = 0` (respect limite `swkotor2.exe`).
- Nettoyage liste `feat.2da` droïdes : interdiction des **6 Spé Carac organiques** (Option 3A), retrait `MOD_ARMOR_*_1` et `CLASS_SKILL_DEMOLITIONS` inutiles.

---

## 2. Passifs, Dons Uniques, Stats `.utc` & Blindages C3 (VALIDÉ)

| Droïde | Stats `.utc` (`FOR/DEX/CON/INT/SAG/CHA`) | Don unique *(paliers auto)* |
| :--- | :---: | :--- |
| **HK-47** *(N6)* | **`12 / 16 / 14 / 14 / 10 / 14`** *(80)* | ***Protocole d'Assassinat*** *(N1 / N11 / N17)* : Attaque sournoise **`+1d6 / +2d6 / +3d6`** · Aura PJ **`+2 / +4 / +6` Persuasion** · Micro-regen : **`+1` charge sur coup critique confirmé** (max **`1×` N1 / `2×` N12 / `3×` N22** par combat, ne dépasse jamais la réserve max). |
| **T3-M4** *(N3)* | **`8 / 14 / 14 / 17 / 12 / 11`** *(76)* | ***Surcharge Astromécano*** *(N1 / N10 / N18)* : **Établi portatif illimité** en dialogue · Aura PJ **`+2 / +4 / +6` Réparation & Informatique** · **`+1 / +2 / +3` aux DD** de ses capacités droïdes. |
| **G0-T0** *(N6)* | **`8 / 14 / 16 / 18 / 12 / 12`** *(80)* | ***Réseau de l'Échange*** *(N1 / N10 / N18)* : Aura PJ **`+2 / +4 / +6` Sécurité, Vigilance & Discrétion** · **CA** sur **`max(INT, DEX)`** *(plafond DEX blindage)* · **Immunité aux coups critiques pour tout le groupe** tant qu'il est présent. |

- **Blindages droïdes (`baseitems.2da` 66 / 67 / 68)** alignés C3 : Léger **`CA 5, DEX +10, RD 0`** · Moyen **`CA 7, DEX +5, RD 2/-`** · Lourd **`CA 10, DEX +1, RD 4/-`**.

---

## 3. Économie d'Énergie & Régénération (VALIDÉ)

- **Coût fixe (Option 4B)** : **`1` charge** par utilisation, quel que soit le Tier (`T1 / T2 / T3`).
- **Réserve max (paliers `Niv. 1 / 8 / 16`)** :
  - **T3-M4** : **`3` → `4` → `5`**
  - **G0-T0** : **`2` → `3` → `4`**
  - **HK-47** : **`1` → `2` → `3`**
- **Régénération** : **`0` en combat** *(hors micro-regen crit HK-47 ci-dessus)* · **`1` charge toutes les `15 s` hors combat** *(+ recharge complète sur transition de zone / repos)*.

---

## 4. Chiffrage des 27 Tiers (`9 × 3` — paliers `Niv. 1 / 8 / 15`) (VALIDÉ)

Convention : **`DD = 10 + Niv. droïde + mod. INT`** *(+ `+1/+2/+3` pour T3-M4)* · `1 round = 3 s`.

| # | Capacité | Tier I *(Niv. 1)* | Tier II *(Niv. 8)* | Tier III *(Niv. 15)* |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Impulsion IEM / Brise-Bouclier** | **1 cible** (`15 m`). Détruit le bouclier actif (sans save). **`1d6 + 1d4/2 Niv`** ion (Réf ½) **+ `40 %` de la valeur max du bouclier brisé** en ion pur (sans save). | **Zone `6 m`** (`15 m`). Détruit tous les boucliers. **`1d6 + 1d4/2 Niv`** ion (Réf ½) **+ `60 %` de la valeur max du bouclier brisé** (sans save). | **Zone `6 m`**, **`80 %` de la valeur max du bouclier brisé** (cap `100` bonus). Cibles à bouclier brisé & **droïdes** : **Étourdis `6 s`** (Vig annule). |
| 2 | **Balise de Ciblage** *(1 cible `18 m`, sans save)* | **`12 s` (4 rds)**. Groupe : **`+2` Atq** contre la cible. | **`15 s` (5 rds)**. Groupe : **`+3` Atq** + **ignore `50 %` RD** *(ou `1 + Niv/5`)*. | **`18 s` (6 rds)**. Groupe : **`+4` Atq** + **ignore `75 %` RD** *(ou `2 + Niv/4`)* + **`+1` plage crit.** + **transfert auto** à l'ennemi le plus proche si la cible meurt. |
| 3 | **Essaim de Nanobots** *(`12 s`, 4 ticks/`3 s`)* | **Personnel** : répare **`3 + Niv/2` PV/tick** *(N8 = `28 PV`)* + purge étourdissement/désactivation. | **Groupe (`6 m`)** : soigne/répare **`3 + Niv/2` PV/tick** (`+INT` tick 1 ; N16 = `50 PV`) + **purge Poison, Stun & Peur**. | **Groupe (`6 m`)** : **`4 + Niv/2` PV/tick** (`+INT` tick 1 ; N26 = `76 PV`) + **immunité `6 s`** aux effets purgés. **Ennemis organiques (`6 m`)** : Vig ou **Poison `12 s`** (`1d6 + Niv/4`/tick, **`-2` Atq & Saves**). |
| 4 | **Déploiement de Tourelle** *(`18 s`, max 1, **visible & non ciblable**, **0 tir allié**)* | **Petite tourelle laser** : 1 tir/rd (`15 m`, Atq `Niv+INT`) : **`1d6 + Niv/3`** Énergie. | **Tourelle Gatling (`8 m`, max `3` cibles/salve)** : salve multi-cible/rd (Atq `Niv+INT`) : **`1d8 + Niv/3`** Énergie. | **Gatling explosive (`8 m`, max `4` cibles/salve)** : salve **`1d10 + Niv/2`**. **Explose (`5 m`)** en fin de durée : **`1d6/2 Niv`** Feu/Énergie (Réf ½) + **Ralenti `-50 %` `6 s`** (Vig annule). |
| 5 | **Ancre Magnétique** *(`15 m`)* | **Rayon `6 m`**. **Attire** vers le centre (Vig annule déplacement) + **`1d4/3 Niv`** contondants. | Attraction + **Immobilise `6 s` (2 rds)** sur échec Vig (ralenti `3 s` si réussite). | **Rayon `8 m`**, immobilise **`9 s` (3 rds)** + **`-4` Réflexes** *(même si save réussie : `-2` Réf `6 s`)*. |
| 6 | **Surcharge Optique** *(zone `6 m`, `12 m`, Réf)* | **`6 s` (2 rds)** (Réf annule) : **Pris au dépourvu** (perd DEX à la CA, plafonné au DEX max d'armure + **ouvre aux Attaques sournoises**). | **`9 s` (3 rds)** (Réf annule) : **Pris au dépourvu** + **`-4` Atq**. | **`9 s` (3 rds)** : échec Réf = **Pris au dépourvu + `-6` Atq** ; **réussite Réf = `-2` Atq `6 s`**. |
| 7 | **Décharge en Chaîne** *(`15 m`, rebond `6 m`, Réf ½)* | Cible + **`2` rebonds** (3 max). **`1d6/2 Niv`** Élec., **`+50 %` vs droïdes**. | Cible + **`3` rebonds** (4 max). **`1d6/2 Niv + INT`** Élec., **`+50 %` vs droïdes & armures lourdes** + **interrompt** l'action en cours. | Cible + **`4` rebonds** (5 max). **`1d8/2 Niv + INT`** Élec. *(N26 `~66` / `~100` vs lourd/droïde)* + **interrompt** + **Stun `3 s`** (Vig annule stun). |
| 8 | **Dôme de Déflection** *(Énergie uniquement, pas physique)* | Droïde + alliés **`4 m`**, **`15 s`**. Absorbe **`20 + 2×Niv`** Énergie / allié *(N8 = `36 PV`)*. | **Tout le groupe (`10 m`)**, **`18 s`**. Absorbe **`30 + 3×Niv`** Énergie / allié *(N16 = `78 PV`)*. | **Tout le groupe (`12 m`)**, **`21 s`**. Absorbe **`40 + 4×Niv`** *(N26 = `144 PV`)* + **renvoie `25 %`** des dégâts d'énergie absorbés à l'attaquant. |
| 9 | **Rayon Découpeur** *(1 cible `12 m`, canalisé `9 s`/3 rds, droïde immo + `-4` CA, sans save)* | **`1d6/2 Niv`** Plasma / rd × 3 rds *(N8 `~42` total)*. | **Surchauffe** + **ignore `50 %` RD** : Rd 1 `1d6/2 Niv`, Rd 2 `1d8/2 Niv`, Rd 3 `1d10/2 Niv` *(N16 `~108` total)*. | **Fusion d'armure** + **ignore `50 %` RD** : Rd 1 `1d6/2 Niv + INT`, Rd 2 `1d8/2 Niv + INT`, Rd 3 **`1d12/2 Niv + INT`** *(N26 `~212` total, ~33 % boss)*. Si 3 rds complets : **`-4` CA & `-4` RD pendant `12 s`** (sans save). |
