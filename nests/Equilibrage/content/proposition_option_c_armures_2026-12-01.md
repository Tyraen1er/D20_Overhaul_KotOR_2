# Proposition Option C — Recalibrage global Armures (CA, Plafonds DEX & Survie)

> Date : 2026-12-01 · Statut : **PROPOSITION À VALIDER** (aucun CSV, JSON ou autre nid modifié).
> Simulations exécutées en mémoire via `tools/dpr_check.py` (Early Niv. 8 / Mid Niv. 16 / Late Niv. 26).

## 1. Changements proposés (4 leviers coordonnés)

### A. Grille CA + Plafond DEX (`Armures.csv` / `baseitems.2da`)

| Catégorie | Modèle (`baseitems.2da`) | Actuel (CA / DEX) | **Proposé (CA / DEX)** | Gain design |
| :--- | :--- | :---: | :---: | :--- |
| **Légère T1** | `Armor_Class_4` (`38`) & **Jal Shey / Zeison Sha** (`102`) | `4 / +16` | **`5 / +10`** | Stat crédible, `+1 CA` Early/Mid, rend *Echanis III* utile en Late |
| **Légère T2** | `Armor_Class_5` (`39`) & **Ubese / Flight Suit** (`98`) | `5 / +14..15` | **`6 / +8`** | Vraie nuance T1 (pur DEX) vs T2 (DEX modérée `+6..+8`) |
| **Interm. T1** | `Armor_Class_6` (`40`) | `6 / +4` | **`7 / +5`** | Transition fluide entre Légère (`+8/+10`) et Lourde (`+0/+1`) |
| **Interm. T2** | `Armor_Class_7` (`41`) | `7 / +3` | **`8 / +4`** | Cohérent avec Interm. T1 (`7+5 = 8+4 = 12`) |
| **Lourde T1** | `Armor_Class_8` (`42`) | `10 / +1` | **`10 / +1`** *(inchangé)* | Identité tank lourd préservée (`10+1 = 11`) |
| **Lourde T2** | `Armor_Class_9` (`43`) | `11 / +0` | **`11 / +0`** *(inchangé)* | Identité tank lourd préservée (`11+0 = 11`) |

*(Hiérarchie CA nue toujours respectée : `Légère 15/14 > Intermédiaire 12 >= Lourde 11` ; RD natives inchangées `0 / 2 / 4`.)*

### B. Arbres de dons d'armure (`WIP Feats.csv`)

| Arbre | Actuel (R1 / R2 / R3) | **Proposé (R1 / R2 / R3)** | Objectif |
| :--- | :--- | :--- | :--- |
| **Esquive Balistique** *(Légère)* | `+1/+2/+3 CA` · `10/20/30 %` esquive | **`+2/+4/+6 CA` · `15/25/35 %` esquive** | Remonte la survie Légère (Early/Mid/Late) et rend sa CA réellement efficace contre les boss |
| **Armure Tactique** *(Interm.)* | `RD 3/4/5` · `+1/+2/+3 CA` · Bouclier `×1/×2/×3` | **`RD 1/2/3`** · `+1/+2/+3 CA` · Bouclier `×1/×2/×3` | Calme le double-dip RD avec *Barrière* tout en gardant son identité boucliers `×3` + 2 slots |
| **Juggernaut** *(Lourde)* | `RD 3/4/5` · `10/20/30 %` immunité | **`RD 2/3/4` · `10/15/20 %` immunité** | Évite l'invulnérabilité face aux escouades `3× Set_3` (`TTD = ∞`) tout en restant le meilleur tank pur |

### C. Optionnel — Pouvoirs RD (`Spé Pouvoirs.csv`) : Variante C1 vs C2

- **Variante C1** : on ne touche **pas** à *Barrière de Force* / *Résistance à l'énergie* (`RD 4/8/12`). L'Intermédiaire buffée reste un peu au-dessus (`TTD 30,3` rds, `2,99×` en Late ; `∞` vs escouades).
- **Variante C2 *(recommandée)*** : on ajuste *Barrière de Force* & *Résistance à l'énergie* de `RD 4/8/12` à **`RD 3/6/9`**. Les 4 tiers s'alignent alors proprement dans la cible `1,6× – 2,2×` en Late Game.

---

## 2. Résultats simulés Avant / Après (Boss étalon & Escouade `3× Set_3`)

### Late Game (Niv. 26 — Boss `650 PV / Atq +39 / 3×40` · Escouade `Atq +32 / 6×25`)

| Build | Actuel (CA / RD / Imm / Esq) | Actuel TTD (TTD/TTK) | **C1 TTD (TTD/TTK)** | **C2 TTD (TTD/TTK)** | Sq TTD (Act → C2) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Bure** (full buffs) | `43 / 14 / 0% / 0%` | `8,2` (`1,79×`) | `8,2` (`1,79×`) | **`7,3` (`1,61×`)** | `16,4 → 12,9` |
| **Légère** (sans Echanis III) | `44 / 2 / 15% / 30%` | `10,1` (`1,16×`) | `10,2` (`1,18×`) | **`10,2` (`1,18×`)** | `14,9 → 14,4` |
| **Légère + Echanis III** | `44 / 2 / 15% / 30%` | `10,1` (`1,16×`) | **`14,5` (`1,67×`)** | **`14,5` (`1,67×`)** | `14,9 → 28,9` |
| **Légère + Amb + Echanis III** | `50 / 2 / 15% / 30%` | `16,1` (`1,60×`) | `29,0` (`2,87×`) | **`29,0` (`2,87×`)** | `44,7 → 144,4` |
| **Lourde + Juggernaut** | `35 / 14 / 50% / 0%` | `33,2` (`3,26×`) | **`18,1` (`1,78×`)** | **`18,1` (`1,78×`)** | `∞ → 52,6` |
| **Interm. + Tact + Barrière** | `38 / 24 / 25% / 0%` | `40,4` (`3,98×`) | `30,3` (`2,99×`) | **`22,0` (`2,17×`)** | `∞ → ∞` *(si 100% Barrière)* |
| **Interm. + Tact (sans Barr.)** | `38 / 12 / 25% / 0%` | `15,0` (`1,39×`) | `13,5` (`1,25×`) | **`13,5` (`1,25×`)** | `25,3 → 20,9` |

### Early (Niv. 8) & Mid (Niv. 16) — Comparaison Actuel → C2

| Phase | Bure (`TTD/TTK`) | Légère + EsqBal | Interm. + Tact + Barr | Lourde + Jugg |
| :--- | :---: | :---: | :---: | :---: |
| **Early (N8)** | `1,61× → 1,47×` | `1,38× → 1,63×` | `3,48× → 2,37×` | `4,55× → 3,87×` |
| **Mid (N16)** | `1,74× → 1,54×` | `1,06× → 1,28×` | `4,13× → 2,31×` | `2,64× → 1,94×` |
| **Late (N26)** | `1,79× → 1,61×` | `1,16× → 1,67×` *(Echanis III)* | `3,98× → 2,17×` | `3,26× → 1,78×` |

---

## 4. Variante C3 *(nouvelle proposition suite au retour utilisateur)*

Répond aux 3 exigences exprimées :
1. **Hiérarchie TTD claire (sans buff Barrière)** : `Bure < Légère < Intermédiaire + bouclier < Lourde` à toutes les phases.
2. **Combats tendus (zéro TTD absurde à 33–52 rounds, zéro `∞` vs escouades)** : Boss TTD compris entre `6,6` et `16,7` rounds en Late Game.
3. **Identité offensive de l'Armure Légère (TTK meilleur qu'Intermédiaire/Lourde)** : autoriser **Vitesse L1–L2 (`+1 atq/rd`) en Armure légère**, tout en réservant **Vitesse L3 (`+2 atq/rd`) à la Bure** *(simple `forbiditemmask` dans `spells.2da`, aucun script complexe)*.

### Ajustements C3 vs Actuel (v1.0)
- **Grille CA / DEX (`Armures.csv`)** : Légère `5/+10` (T1/Jal Shey) & `6/+8` (T2/Ubese) · Intermédiaire `7/+5` & `8/+4` · Lourde `10/+1` & `11/+0` (inchangée).
- **Pouvoirs (`Spé Pouvoirs.csv`)** :
  - *Vitesse de Force* : **L1–L2 = Armure légère** (`+1 atq/rd`), **L3 = Bure uniquement** (`+2 atq/rd`).
  - *Barrière de Force* & *Résistance à l'énergie* : **`RD 2 / 4 / 6`** *(au lieu de `4 / 8 / 12`)*.
- **Dons d'armure (`WIP Feats.csv`)** :
  - *Esquive Balistique* (Légère) : **`+2/+3/+4 CA`** & **`10/20/25 %` esquive**.
  - *Armure Tactique* (Interm.) : **`RD 1/2/3`** · `+1/+2/+3 CA` · Bouclier **`×1 / ×1,5 / ×2`** *(200 PV au lieu de 300)*.
  - *Juggernaut* (Lourde) : **`RD 1/2/3`** & **`5/10/15 %` immunité** *(total Late : `RD 12 + 35 % imm`)*.

### Résultats simulés C3 (Early / Mid / Late — Boss étalon & Escouade `3× Set_3`)

| Phase | Build | CA | RD / Imm / Esq | Boss TTD | TTK | TTD/TTK | Escouade TTD |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Early (N8)** | Bure (full buffs) | 19 | `2 / 0% / 0%` | **6,2** | 4,6 | `1,36×` | 5,0 |
| **Early (N8)** | Légère + EsqBal + Talent | 23 | `0 / 5% / 10%` | **7,1** | 4,6 | `1,54×` | 6,3 |
| **Early (N8)** | Interm. + Arm.Tact *(sans / avec Barr.)* | 22 | `3–5 / 10% / 0%` | **8,6 / 10,6** | 3,6 | `2,35× / 2,90×` | 8,4 / 11,8 |
| **Early (N8)** | Lourde + Juggernaut | 23 | `5 / 10% / 0%` | **11,2** | 3,6 | `3,08×` | 12,7 |
| **Mid (N16)** | Bure (full buffs) | 32 | `6 / 0% / 0%` | **5,7** | 4,1 | `1,37×` | 8,3 |
| **Mid (N16)** | Légère + EsqBal + Talent (**Vit. L2 +1**) | 33 | `2 / 10% / 20%` | **7,0** | **4,1** | `1,69×` | 9,4 |
| **Mid (N16)** | Interm. + Arm.Tact *(sans / avec Barr.)* | 30 | `6–10 / 20% / 0%` | **7,9 / 11,1** | 6,2 | `1,28× / 1,79×` | 11,8 / 25,0 |
| **Mid (N16)** | Lourde + Juggernaut | 30 | `8 / 25% / 0%` | **9,5** | 6,2 | `1,53×` | 17,4 |
| **Late (N26)** | Bure (full buffs, **Vit. L3 +2**) | 43 | `8 / 0% / 0%` | **6,6** | **4,6** | `1,46×` | 10,6 |
| **Late (N26)** | Légère + EsqBal (**Vit. L2 +1**, sans Echanis III) | 41 | `2 / 15% / 25%` | **7,9** | **5,8** | `1,37×` | 10,4 |
| **Late (N26)** | Légère + EsqBal + **Echanis III** (**Vit. L2 +1**) | 46 | `2 / 15% / 25%` | **10,8** | **5,8** | `1,86×` | 17,9 |
| **Late (N26)** | Interm. + Arm.Tact *(sans / avec Barr.)* | 39 | `10–16 / 25% / 0%` | **11,7 / 16,7** | 10,8 | `1,09× / 1,55×` | 18,2 / 57,8 |
| **Late (N26)** | Lourde + Juggernaut | 35 | `12 / 35% / 0%` | **14,2** | 10,2 | `1,40×` | 24,7 |

---

## 5. Nids impactés si validé

1. **`Equilibrage`** : mise à jour de `Armures.csv`, `WIP Feats.csv`, `Spé Pouvoirs.csv` (si C2), `tools/dpr_data.json` + `documentation/equipement_etabli_et_armures.md`.
2. **`Mod-Moteur`** : `baseitems.2da` (CA/DEX armures), scripts des 3 dons d'armure (`Esquive Balistique`, `Armure Tactique`, `Juggernaut`) et `Barrière / Résist. Énergie` (si C2).
3. **`Rédacteur-en-chef`** : descriptions FR/EN des 3 dons d'armure, des armures et (si C2) de *Barrière* / *Résist. Énergie*.
