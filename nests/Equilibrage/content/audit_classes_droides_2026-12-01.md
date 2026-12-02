# Audit d'équilibrage — Classes Droïdes : `Expert_Droid` (T3-M4 / G0-T0) & `Combat_Droid` (HK-47)

> Date : 2026-12-01 · Outil créé : `tools/companions_audit.py` (`--md`).
> Sources vérifiées : `classes.2da`, `featgain.2da`, `feat.2da`, `skills.2da`, `baseitems.2da` (`Override/` + jeu) et simulations Late Game `dpr_check.py`.

---

## 1. Verdict global

**Ton intuition est 100 % confirmée par les chiffres : `Expert_Droid` (`DRX` — T3-M4 & G0-T0) est actuellement la classe la plus faible du jeu sur presque TOUS les axes**, et `Combat_Droid` (`DRC` — HK-47) accuse aussi un net retard défensif et offensif en Late Game.

| Classe | DV | BAB | Comp/niv | Comp. de classe | Dons (Niv. 1–30) | Late DPR (TTK) | Late CA / TTD | Ratio TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Sentinelle Jedi** *(réf.)* | d8 | `1.0` | **3** | **6/8** | **18** | `121,0` (`5,4 r`) | `48` / `12,5 r` | **`2,34×`** |
| **Technicien (`TEC`, Bao-Dur)** | d6 | `1.0` | **4** | **5/8** | 11 | — | — | — |
| **Droïde Combat (`DRC`, HK-47)** | d12 | `1.0` | 1 | 5/8 | **16** | `60,4` (`10,8 r`) | `21` / `9,1 r` | **`0,84×`** |
| **Droïde Expert (`DRX`, T3-M4 / G0-T0)** | d8 | `1.0` | **1** *(!!)* | **4/8** *(!!)* | **11** *(!!)* | **`17–28` (`24–38 r`)** | `28–32` / `7,5 r` | **`0,20–0,32×`** |

---

## 2. Diagnostic détaillé sur les 5 axes

### A. Skills (Compétences) — **ÉCHEC CRITIQUE pour `DRX`**
- `DRX` est censé être le **spécialiste technique** du groupe, mais `classes.2da` lui donne **`skillpointbase = 1`** (le minimum absolu du jeu, autant qu'un Soldat ou Gardien !) et seulement **`4/8` compétences de classe** (vs `4` pts/niv & `5/8` pour Bao-Dur `TEC` et Atton `SCD`, ou `3` pts/niv & `6/8` pour Sentinelle !).
- Même avec `INT 20` (+5), T3-M4 ne gagne que `1 + 2 = 3` pts/niv, contre `5` pts/niv pour Bao-Dur (`INT 14`) !

### B. Dons (`featgain.2da` & `feat.2da`) — **VERROUILLAGE SÉVÈRE sur `DRX`**
- **Budget minuscule** : **`11` dons** du Niv. 1 au Niv. 30 (le plus bas du jeu, contre `16` HK-47, `18` Sentinelle, `22` Gardien).
- **Actifs de combat à distance BLOQUÉS au Rang I** : `DRX` a `BLOQUÉ (4)` sur `IMPROVED_RAPID_SHOT`, `MULTI_SHOT`, `IMPROVED_POWER_BLAST`, `MASTER_POWER_BLAST`, `IMPROVED_SNIPER_SHOT`, `MASTER_SNIPER_SHOT` et `PRECISE_SHOT I–V` !
- **Spécialisations d'armes BLOQUÉES au Rang II** : `MOD_SPEC_ASSAULT_3`, `HEAVY_3`, `TAC_3`, `ASSASSIN_3` sont tous `BLOQUÉ (4)` pour `DRX` (alors que `DRC` / HK-47 y a accès !).
- **0 accès aux 3 arbres d'armures** (`MOD_ARMOR_*`) pour `DRX` et `DRC` (pas d'armures organiques).

### C. Capacité offensive — **TRÈS FAIBLE pour `DRX`, MOYENNE pour `DRC`**
- **T3-M4 (`DRX`)** : `17,0` DPR en DEX classique (`TTK 38,3 rds`) et `27,6` DPR même optimisé avec *Chasseur de prime Gand III* (`TTK 23,5 rds`) — soit **4× à 7× moins** qu'une Sentinelle distance (`121,0` DPR) !
- **HK-47 (`DRC`)** : `60,4` DPR (`TTK 10,8 rds`) grâce à son accès aux R3 distance et actifs R3, mais bridé par `0` Vitesse (1 seule attaque de base en 2M).
- Les gadgets droïdes (`d_tool_*` : bras de choc, lance-flammes) gardent des dégâts plats vanilla non scalés en Late Game.

### D. Défense & Survie — **TRÈS EN RETARD pour `DRX` ET `DRC`**
- Les **Blindages droïdes (`baseitems.2da` IDs 66/67/68)** n'ont pas bénéficié de notre refonte C3 :
  - `Droid_Light_Plating` (`66`) : `CA 3`, `0 RD` *(vs Légère `CA 5–6` + Esquive Balistique `+4 CA / 25 %`)*
  - `Droid_Medium_Plating` (`67`) : `CA 4`, `0 RD` *(vs Intermédiaire `CA 7–8`, `RD 2/-`, 2 slots + Armure Tactique)*
  - `Droid_Heavy_Plating` (`68`) : `CA 9`, `DEX +1`, `0 RD` *(vs Lourde `CA 10–11`, `RD 4/-` + Juggernaut)*
- **0 `class_ac`** (vs `+10 CA` des Jedi), **0 arbre d'armure**, **0 pouvoir défensif** → `CA 21–32`, **95 % de coups subis** par le boss, `TTD 7,5–9,1` rounds.

### E. Soutien — **LIMITÉ AU HORS-COMBAT**
- T3-M4 est utile comme **établi portatif** (jusqu'à *Gamorréen II*), piratage/démolition (malgré son `skillpointbase = 1` !) et immunité mental/poison.
- En combat, quasiment aucun outil de soutien actif efficace passé le Mid Game (pas de buff/soin de groupe, gadgets non scalés).

---

## 3. Pistes de rééquilibrage rapides (à arbitrer)

1. **`classes.2da` + `featgain.2da` + `skills.2da` (`DRX` — T3-M4 / G0-T0)** :
   - Passer `skillpointbase` de **`1 → 4`** et ouvrir **`6/8` compétences de classe** (vrai roi des compétences !).
   - Passer le budget de dons de **`11 → 16`** (aligné sur Éclaireur / HK-47).
2. **`feat.2da` (`DRX`)** :
   - Débloquer les **Actifs de combat à distance Rangs II–III** (*Tir rapide*, *Décharge*, *Tir de sniper*) + **Spécialisations d'armes distance Rang III** (Niv. 15+, comme les autres compagnons !).
   - *(Optionnel soutien)* Accorder automatiquement `DROID_TRICK` (Niv. 10) et `DROID_CONFUSION` (Niv. 15) à `DRX`, et `LOGIC_UPGRADE_TACTICIAN` / `BATTLE_DROID` par palier.
3. **Défense Droïdes (`baseitems.2da` IDs 66/67/68 + `ov_inc_core`)** :
   - Aligner les blindages droïdes sur la courbe C3 :
     - `Droid_Light_Plating` (`66`) : **`CA 5`, DEX max `+10`, `RD 0`**
     - `Droid_Medium_Plating` (`67`) : **`CA 7`, DEX max `+5`, `RD 2/-`**
     - `Droid_Heavy_Plating` (`68`) : **`CA 10`, DEX max `+1`, `RD 4/-`**
   - *(Ou permettre aux 3 arbres d'armures / un bonus passif `DROID_UPGRADE_1..3` de donner de la CA/RD aux droïdes pour remonter leur TTD de `7,5–9,1` à `12–15` rounds.)*
