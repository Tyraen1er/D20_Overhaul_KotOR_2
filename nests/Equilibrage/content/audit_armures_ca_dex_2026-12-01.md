# Audit d'équilibrage — Armures : CA + Bonus DEX (cas Jal Shey `4 +16 DEX`)

> Date : 2026-12-01 · Sources : `csv/fr/Kotor 2 - rééquilibrage - Armures.csv`, `Armures items.csv` et simulations `tools/dpr_check.py` (Early Niv. 8 / Mid Niv. 16 / Late Niv. 26, équipement légal 6 CSV + Cristal personnel).

## 1. Réponse directe : « Jal Shey `4 CA +16 DEX`, est-ce mal équilibré ? »

**Non en puissance brute (ce n'est PAS surpuissant — c'est même l'armure la moins résistante des trois), mais OUI en lisibilité et cohérence d'arbre de dons.**

1. **Le `+16 DEX max` n'est jamais atteint en jeu** :
   - Même un *Sentinelle* 100 % DEX (équipement légal + Cristal perso + *Talent de Force* + *Techniques Echanis*) atteint **`+6 DEX`** en Early, **`+11 DEX`** en Mid et **`+15 DEX`** au maximum absolu en Late Game (Niv. 26).
   - Le plafond `+14 / +15 / +16` des Armures Légères équivaut donc en pratique à **« DEX illimitée »** (comme la Bure).
2. **Jal Shey / Armure Légère n'écrase aucune autre catégorie** :
   - En **Bure**, le joueur compense les `4` points de CA de base par *Armure de Force* (`+6 CA`) + *Barrière/Résist. Énergie* (`RD 12`) + *Maître Vitesse* (`+2 atq/rd`).
   - En **Armure Légère** (Jal Shey `4 +16` + *Esquive Balistique III* `+3 CA / 30 % esquive` + *Echani III*), le Sentinelle Late atteint **`CA 44` (`+1 CA` seulement sur la Bure `43`)**, subit encore **80 %** des coups du Boss étalon (Atq `+39`), et affiche un **TTD de `10,1` rounds** (ratio `TTD/TTK = 1,16×`) — **3× à 4× moins tanky** que l'Armure Lourde (`33,2` rds) ou l'Armure Intermédiaire (`40,4` rds).
   - Même dans le cas extrême (*Ambidextrie III* `+6 CA` → `CA 50`), le Boss touche encore à `50 %` (`TTD ~16` rds, très loin d'être invincible).

---

## 2. Synthèse chiffrée (Early / Mid / Late — `dpr_check.py`, Duel + Déluge + Robustesse)

| Phase | Build / Armure | DEX | CA | RD | Imm | Esq | Boss % | Boss TTD | Sq % | Sq TTD | TTD/TTK |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Early** | Sentinelle Bure (full buffs) | +6 | 19 | 4 | 0 % | 0 % | 95 % | 7,4 | 85 % | 6,5 | 1,61× |
| **Early** | Sentinelle **Légère (Jal Shey 4+16)** + EsqBal | +6 | **21** | 0 | 5 % | 10 % | 95 % | **6,3** | 75 % | 5,5 | 1,38× |
| **Early** | Sentinelle Interm. (6+4) + Arm.Tact + Barr | +5 | 23 | 9 | 10 % | 0 % | 85 % | 19,1 | 65 % | 62,4 | 3,48× |
| **Early** | Gardien Lourde (10+1) + Juggernaut | +2 | 23 | 7 | 15 % | 0 % | 85 % | 16,6 | 65 % | 26,5 | 4,55× |
| **Mid** | Sentinelle Bure (full buffs) | +11 | 32 | 10 | 0 % | 0 % | 85 % | 7,2 | 60 % | 13,0 | 1,74× |
| **Mid** | Sentinelle **Légère (Jal Shey 4+16)** + EsqBal | +11 | **32** | 2 | 10 % | 20 % | 85 % | **6,6** | 60 % | 8,6 | 1,06× |
| **Mid** | Sentinelle Interm. (6+4) + Arm.Tact + Barr | +10 | 30 | 16 | 20 % | 0 % | 95 % | 27,0 | 70 % | ∞ | 4,13× |
| **Mid** | Gardien Lourde (10+1) + Juggernaut | +2 | 30 | 10 | 35 % | 0 % | 95 % | 16,3 | 70 % | 78,9 | 2,64× |
| **Late** | Sentinelle Bure (full buffs) | +14 | 43 | 14 | 0 % | 0 % | 85 % | 8,2 | 50 % | 16,4 | 1,79× |
| **Late** | Sentinelle **Légère (Jal Shey 4+16)** + EsqBal | +15 | **44** | 2 | 15 % | 30 % | 80 % | **10,1** | 45 % | 14,9 | 1,16× |
| **Late** | Sentinelle Interm. (6+4) + Arm.Tact + Barr | +12 | 38 | 24 | 25 % | 0 % | 95 % | 40,4 | 75 % | ∞ | 3,98× |
| **Late** | Sentinelle Interm. + **Echanis III** *(sans plafond)* | +12 | **46** | 24 | 25 % | 0 % | 70 % | **54,8** | 35 % | ∞ | 5,40× |
| **Late** | Gardien Lourde (10+1) + Juggernaut | +4 | 35 | 14 | 50 % | 0 % | 95 % | 33,2 | 90 % | ∞ | 3,26× |

---

## 3. Les 3 vrais défauts de design mis en lumière

1. **Lisibilité & redondance du plafond `+14 / +15 / +16` en Armure Légère** :
   - Sur la fiche d'objet, `+16 DEX max` (équivalent à `42 DEX`) paraît aberrant au joueur.
   - La distinction interne entre `Armor_Class_4 / Jal Shey` (`4 / +16`) et `Armor_Class_5 / Ubese` (`5 / +14..15`) est cassée : comme presque personne ne dépasse `+14 DEX`, `5 / +14` est strictement supérieur à `4 / +16` (`+1 CA` gratuit).
   - **`Techniques Echanis III`** (« supprime le plafond DEX des armures ») ne sert **à rien** sur Armure Légère, alors qu'il devient surpuissant sur Armure Intermédiaire (`CA 46 + RD 24 + 25 % imm` → `TTD 54,8` rds).
2. **Hiérarchie de survie réelle : Légère est en retrait face à Intermédiaire / Lourde** :
   - Contre les boss (Atq `+19 / +28 / +39`), la CA seule ne réduit que peu le toucher (`80–95 %`), alors que la RD + Immunité + Boucliers de l'Intermédiaire et de la Lourde divisent massivement les dégâts subis (et annulent les dégâts d'escouades `3× Set_3`).
   - L'Armure Légère a `TTD/TTK = 1,06–1,16×` (très tendu sans médipac), contre `2,6–4,1×` pour Lourde/Intermédiaire.
3. **Écart de plafond DEX brutal entre Légère (`+14..16`) et Intermédiaire (`+3..4`)** :
   - Aucune progressivité : on passe d'un coup de `+14/+16` (illimité de fait) à `+3/+4`.

---

## 4. Options d'arbitrage proposées à l'utilisateur

- **Option A — Statu quo assumé (nettoyage minimal)** : garder la philosophie « Légère = sans plafond pratique » et ne rien toucher aux chiffres, en acceptant que `+16` soit visuellement élevé.
- **Option B — Recalibrage propre & lisible des plafonds DEX (recommandée)** :
  - **Légère T1 / Jal Shey** : `CA 4–5`, **`DEX max +10`** (et **Légère T2 / Ubese** : `CA 6`, **`DEX max +8`**) → chiffres crédibles en jeu, vraie nuance T1 vs T2 en Mid/Late (`+10` vs `+8`), **donne enfin un rôle à *Techniques Echanis III* sur Armure Légère** en Late Game (`+10 → +15 DEX`), et compense légèrement la fragilité de l'Armure Légère par `+1 CA` de base sur T2.
  - **Intermédiaire** : inchangée (`6/+4` et `7/+3`) ou légère hausse (`6/+5`, `7/+4`).
  - **Lourde** : inchangée (`10/+1` et `11/+0`).
- **Option C — Recalibrage global CA + survie des 4 tiers** : Option B **+** réexamen du cumul `RD + Immunité` de l'Intermédiaire/Lourde (actuellement très tanky face aux escouades) et léger buff de l'Armure Légère (`Esquive Balistique` ou `CA base +1`).
