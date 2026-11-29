# Rapport d'équilibrage Late Game — Les 3 actifs de combat

> Date : 2026-11-28 · Simulation via `tools/dpr_check.py` (Niv. 26, équipement légal 6 CSV + Cristal personnel, améliorations `mod` issues d'`Améliorations.csv` + `Craft.csv`, boss étalon Late : **650 PV / CA 44 / RD 8**, Atq `+39`, `3×40`).

## 1. Verdict synthétique

**Rééquilibrage partiel : très réussi en Bure (+ Maître Vitesse) sur les postures 1M et 2M, mais encore déséquilibré en Armure (0 Vitesse) et sur les postures à 2 armes / Arme double.**

Les 3 dons actifs n'ont pas été modifiés directement dans `WIP Feats.csv` (ils conservent leurs valeurs vanilla au rang III) :

| Actif (Rang III) | Effet offensif | Malus Atq | Malus CA | Effet secondaire |
| :--- | :--- | :---: | :---: | :--- |
| **Déluge de coups / Tir rapide III** | `+1` attaque/round | `-1` | `-1` | — |
| **Attaque en puissance / Décharge III** | `+10` dég/coup mêlée (**`+20`** en 2A/Double) · `+12` distance | `-3` | `0` | Renversement (distance) |
| **Coup critique / Tir de sniper III** | Plage de menace `×4` (additif avec *Acéré*) | `0` | `-5` | Stun 1 rd (Vig, DD `Niv + FOR/INT`) |

Sur **27 scénarios Late Game** (4 postures × mêlée/distance × Armure/Stigmate/Bure) contre le boss étalon :
- **Déluge de coups** l'emporte en DPR dans **12 / 27** cas.
- **Attaque en puissance** l'emporte en DPR dans **12 / 27** cas.
- **Coup critique** l'emporte en DPR pur dans **3 / 27** cas (mais possède deux niches majeures : *Tir Assassin ×4* et *contrôle Impact / Tactique*).

---

## 2. Tableau comparatif Late Game (Niv. 26 — Boss étalon 650 PV / CA 44 / RD 8)

### A. Mêlée — Armure lourde (0 Vitesse) vs Armure lourde + Stigmate 3 (+1 atq)

| Posture & Arme | Contexte | Base | Déluge (TTD) | Puissance (TTD) | Critique (TTD) | Gagnant DPR | Écart 1er/2e |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| Duel 1M — Sabre laser | Lourde (0 Vit) | 31,9 | **63,9** (33,2) | 43,8 (33,2) | 40,6 (33,2) | **Déluge** | `+45,9 %` |
| Duel 1M — Épée courte (18-20) | Lourde (0 Vit) | 29,7 | **59,4** (33,2) | 43,5 (33,2) | 42,3 (33,2) | **Déluge** | `+36,6 %` |
| Ambidextrie — Sabre + Court | Lourde (0 Vit) | 32,7 | 53,5 (33,2) | **74,5** (35,1) | 44,0 (33,2) | **Puissance** | `+39,3 %` |
| Arme Lourde 2M — Vibro-épée | Lourde (0 Vit) | 43,4 | **86,8** (52,7) | 54,8 (42,7) | 55,8 (42,7) | **Déluge** | `+55,6 %` |
| Arme Lourde 2M — Hache gam. (×3) | Lourde (0 Vit) | 42,3 | **84,6** (33,2) | 53,7 (33,2) | 55,2 (33,2) | **Déluge** | `+53,3 %` |
| Haute Cadence — Double sabre | Lourde (0 Vit) | 45,3 | 74,5 (33,2) | **85,2** (33,2) | 53,0 (33,2) | **Puissance** | `+14,4 %` |
| Haute Cadence — Lame wookiee (×3) | Lourde (0 Vit) | 39,0 | 66,0 (33,2) | **84,6** (33,2) | 53,4 (33,2) | **Puissance** | `+28,2 %` |
| Duel 1M — Sabre laser | Lourde + Stigmate 3 | 74,6 | **111,9** (33,2) | 98,3 (33,2) | 94,5 (33,2) | **Déluge** | `+13,8 %` |
| Ambidextrie — Sabre + Court | Lourde + Stigmate 3 | 61,4 | 85,3 (33,2) | **124,1** (35,1) | 81,6 (33,2) | **Puissance** | `+45,5 %` |
| Arme Lourde 2M — Hache gam. (×3) | Lourde + Stigmate 3 | 101,7 | **152,6** (33,2) | 124,5 (33,2) | 131,8 (33,2) | **Déluge** | `+15,8 %` |
| Haute Cadence — Double sabre | Lourde + Stigmate 3 | 84,9 | 118,6 (33,2) | **144,8** (33,2) | 98,9 (33,2) | **Puissance** | `+22,1 %` |

### B. Mêlée — Bure + Maître Vitesse 3 (+2 atq/rd) + Talent 3

| Posture & Arme | Base | Déluge (TTD) | Puissance (TTD) | Critique (TTD) | Gagnant DPR | Écart 1er/2e |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| Duel 1M — Sabre laser | 106,5 | 142,0 (8,4) | **142,1** (8,4) | 135,2 (8,4) | **Puissance** (ex æquo) | `+0,1 %` |
| Duel 1M — Épée courte (18-20) | 101,5 | 135,4 (8,4) | 142,9 (8,4) | **143,2** (8,4) | **Critique** (ex æquo) | `+0,2 %` |
| Ambidextrie — Sabre + Court | 81,7 | 104,5 (8,4) | **165,3** (8,4) | 108,6 (8,4) | **Puissance** | `+52,2 %` |
| Arme Lourde 2M — Vibro-épée | 147,3 | **196,5** (12,3) | 181,5 (12,1) | 188,8 (11,2) | **Déluge** | `+4,1 %` |
| Arme Lourde 2M — Hache gam. (×3) | 144,1 | **192,1** (8,4) | 178,3 (8,4) | 187,0 (8,4) | **Déluge** | `+2,7 %` |
| Haute Cadence — Double sabre | 113,6 | 145,7 (8,4) | **193,4** (8,4) | 132,2 (8,4) | **Puissance** | `+32,7 %` |
| Haute Cadence — Lame wookiee (×3) | 104,3 | 134,7 (8,4) | **195,5** (8,4) | 139,6 (8,4) | **Puissance** | `+40,0 %` |
| *Consulaire Bure* — Duel Sabre | 53,4 | 71,2 (6,3) | **89,1** (6,3) | 68,0 (6,3) | **Puissance** | `+25,1 %` |
| *Consulaire Bure* — Amb Sabres | 48,5 | 61,4 (6,3) | **115,5** (6,6) | 64,3 (6,3) | **Puissance** | `+79,6 %` |

### C. Distance — Sentinelle (Armure légère vs Bure + Maître Vitesse 3)

| Posture & Arme | Contexte | Base | Déluge (TTD) | Puissance (TTD) | Critique (TTD) | Gagnant DPR | Écart 1er/2e |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| Duel — Pist. disrupteur (Ass. 3) | Légère | 34,0 | **68,0** (7,7) | 52,2 (8,1) | 55,8 (7,7) | **Déluge** | `+21,9 %` |
| Duel — Blaster lourd (Pén. 3) | Légère | 36,0 | **72,0** (7,7) | 50,2 (8,1) | 45,0 (7,7) | **Déluge** | `+43,4 %` |
| Ambidextrie — 2× Pist. blaster (Assaut 3) | Légère | 46,9 | 62,5 (11,2) | **81,5** (12,2) | 63,6 (8,6) | **Puissance** | `+28,1 %` |
| 2M — Fusil disrupteur (18-20/×4) | Légère | 40,0 | 80,0 (7,7) | 56,5 (8,1) | **81,7** (7,7) | **Critique** | `+2,1 %` |
| 2M — Fusil blaster (Pén. 3) | Légère | 37,8 | **75,5** (7,7) | 50,3 (8,1) | 48,5 (7,7) | **Déluge** | `+50,1 %` |
| HC — Blaster lourd à répétition | Légère | 67,0 | **100,5** (7,7) | 90,9 (7,7) | 77,0 (7,7) | **Déluge** | `+10,6 %` |
| 2M — Fusil disrupteur (18-20/×4) | Bure + Vit 3 | 128,3 | 171,1 (5,0) | 177,9 (5,0) | **261,1** (5,0) | **Critique** | **`+46,8 %`** |
| Ambidextrie — 2× Pist. blaster | Bure + Vit 3 | 66,7 | 83,4 (5,3) | **115,3** (5,6) | 90,1 (5,0) | **Puissance** | `+28,0 %` |
| HC — Blaster lourd à répétition | Bure + Vit 3 | 105,0 | 139,9 (5,0) | **140,9** (5,0) | 120,6 (5,0) | **Puissance** | `+0,7 %` |

---

## 3. Ce que nos changements du mod ont réellement changé

### A. Là où le mod a RÉUSSI à rééquilibrer le trio
1. **Bure + Maître Vitesse en 1M et 2M** : les 3 actifs se tiennent désormais dans une fourchette de **0 % à 8 %** en DPR (ex. *Duel Sabre* `142,1 / 142,0 / 135,2` ; *2M Hache* `192,1 / 187,0 / 178,3`).
   - *Duel III* (`+3` plage de crit) et *Arme Lourde III* (`250 % FOR` multiplié sur critique) ont fortement revalorisé **Coup critique**.
   - La **RD boss à 8** (et jusqu'à `15` sur Bêtes apex) pénalise les petites frappes répétées de **Déluge** au profit de **Puissance** (qui perce la RD par coup) et **Critique** (qui multiplie avant RD : sur *2M Hache Bure vs RD 15*, Critique passe 1er à `167,1` devant Déluge `165,5` et Puissance `158,3`).
2. **Synergies de contrôle pour Coup critique (*Spé Impact* et *Tir Tactique*)** : nos procs de contrôle étant indexés sur `plage/20`, **Coup critique** devient un outil de contrôle hors norme. Sur *Duel Matraque + Impact III (Bure+Vit3)*, Critique fait jeu égal en DPR (`121,8` vs `121,7` Puissance) tout en portant l'**uptime de Renversement à 96 %** (vs `68 %` Puissance / `78 %` Déluge) — le TTD explose de `17,6` à `162,6` rounds.

### B. Là où le mod a CRÉÉ ou AGGRAVÉ des déséquilibres
1. **Le gating d'armure sur *Vitesse* rend Déluge obligatoire en 1M/2M sous armure** :
   - Sans *Vitesse*, un combattant 1M ou 2M n'a qu'**1 attaque/round**. Déluge double littéralement le DPR (`+100 %`), ce qu'aucun des deux autres actifs ne peut approcher (`+37 % à +56 %` d'écart).
   - *Stigmate de Force* (`+1 atq`) ou *Illumination* (`+1 atq` sous intermédiaire) réduisent fortement cet écart (ramené à `+14–16 %`).
2. **Le plafonnement des upgrades d'établi (`+10`) amplifie massivement le `+20` d'Attaque en puissance en 2A/Double** :
   - En vanilla, les upgrades donnaient `+25 à +40` dégâts/coup, ce qui diluait le `+20` d'Attaque en puissance. Avec nos dégâts par coup plus bas (et un *Consulaire* à faible FOR), `+20` multiplié sur critique représente un bond énorme (**`+33 % à +80 %`** devant Déluge et Critique).
   - De plus, avec **`BAB 1.0` pour toutes les classes** et les bonus d'attaque de l'équipement, presque tous les builds Late Game sont capés à **95 % de toucher** contre CA 44 (et même CA 52) : le malus **`-3 Atq`** d'Attaque en puissance devient **gratuit**, tandis que son **`0 CA`** en fait aussi l'actif le plus sûr défensivement.
3. **Coup critique reste pénalisé par le moteur Odyssey et son `-5 CA`** :
   - Les dégâts d'upgrades (`iprp`) et les *Critiques massifs* ne sont pas multipliés sur critique.
   - Sur les builds à haute CA (*Légère + Esquive Balistique*, *Ambidextrie*), son **`-5 CA`** coûte jusqu'à **-25 à -30 % de TTD** (ex. *Sentinelle Amb Légère* : `8,6 rds` vs `12,2` Puissance).
4. **Alerte contrat mathématique (hors cible `< 4 rounds`)** :
   - *Fusil disrupteur 2M + Tir Assassin III (`18-20 / ×4`) + Coup critique III + Bure/Vitesse 3* monte à **261,1 DPR (TTK 2,5 rds)** — seul cas où Coup critique écrase tout, mais en violant la règle d'or (`≥ 4 rounds`).

---

## 4. Pistes d'arbitrage éventuelles (si souhaité)

- **Attaque en puissance (2A/Double)** : vérifier si le doublement (`+20`) est contournable/plafonnable ou si son malus d'attaque devrait être plus sensible (mais tant que les builds Late touchent à `95 %`, `-3` ou `-5 Atq` ne mord que contre les boss à très haute CA).
- **Fusil disrupteur + Tir Assassin III (`×4`)** : surveiller la combinaison `18-20 / ×4` + `Critique ×4` + `Vitesse 3` (`261 DPR`, TTK `2,5 rds`).
- **Déluge en Armure (0 Vitesse)** : phénomène structurel tant qu'un combattant 1M/2M en armure reste à `1` attaque/round — acceptable si assumé comme choix tactique (« Déluge est l'actif de base des builds sans Vitesse »), sinon il faudrait donner une attaque bonus ailleurs ou nerfer Déluge (ce qui casserait l'équilibre actuel en Bure).
