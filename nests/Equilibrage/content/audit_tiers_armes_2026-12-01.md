# Audit — Viabilité Late Game & Tiers de rareté des 8 familles d'armes

> Date : 2026-12-01 · Sources : `csv/fr/Kotor 2 - rééquilibrage - armes.csv`, `w_melee_01..30`, `w_blaste_01..30`, `w_brifle_01..30` et simulations `tools/dpr_check.py` (Niv. 26, Boss 650 PV / CA 44 / RD 8).

## 1. Viabilité Late Game (DPR / TTK) des 8 familles

**Oui : toutes les 8 familles sont viables en Late Game**, même à partir d'une simple arme de base craftable + upgrades d'établi (avant tout bonus `.uti` de rareté) :

| Famille | Slots | Meilleure config (Bure+Vit3) | DPR / TTK (Bure) | DPR / TTK (Lég+Vit2) | Identité / Proc |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **Impact** *(mêlée)* | 1 | Pique de Force `[2M]` (Déluge) | `172,3` (`3,8 r`) | `129,2` (`5,0 r`) | Renversement (`plage/20`) |
| **Traditionnelle** *(mêlée)* | 2 | Lame wookiee `[D]` (Puissance) | `195,5` (`3,3 r`) | `144,1` (`4,5 r`) | Bris d'armure `-6 CA` |
| **Résonance** *(mêlée)* | 3 | Vibro-épée `[2M]` (Déluge) | `196,5` (`3,3 r`) | `147,3` (`4,4 r`) | Ébranlement `-7 Atq/Dég` |
| **Laser** *(mêlée)* | 5 | Double sabre `[D]` (Puissance) | `193,4` (`3,4 r`) | `141,3` (`4,6 r`) | Bris de volonté `-4` saves |
| **Tir d'Assaut** *(dist.)* | 2 | Carabine blaster `[2M]` (Puissance) | `137,8` (`4,7 r`) | `137,8` (`4,7 r`) | `+1` atq MD / 0 malus mêlée |
| **Tir Pénétrant** *(dist.)* | 3 | Fusil blaster `[2M]` (Déluge) | `167,8` (`3,9 r`) | `145,9` (`4,5 r`) | Repousse + `+5` dégâts |
| **Tir Tactique** *(dist.)* | 1 | Fusil à ions `[2M]` (Critique) | `167,0` (`3,9 r`) | `111,3` (`5,8 r`) | Stun 2t (`~51 %/rd`) |
| **Tir Assassin** *(dist.)* | 2 | Fusil disrupteur `[2M]` (Critique) | `277,0` (`2,3 r`) | `184,7` (`3,5 r`) | Sournoise + `×4` critique |

## 2. Couverture en Tiers de rareté (`T1–14`, `T15–22`, `T23–30`)

- **Par famille** : **aucune famille n'est bloquée en T1–T2** (toutes ont `2 à 5` modèles en `T23–30`, et *Laser* scale via ses 5 slots).
- **Par sous-type d'arme (`BaseItem`)** : **5 sous-types n'ont aucune variante T3 (`T23–30`)** :
  1. **`Double-lame`** (`double_bladed_sword`, Traditionnelle) : max **T7** (`w_melee_07`) — **aucun T2 ni T3**.
  2. **`Épée courte`** (`short_sword`, Traditionnelle) : max **T19** (`w_melee_19` Épée de Ryyk) — **aucun T3**.
  3. **`Vibro-épée`** (`vibro_sword`, Résonance) : max **T22** (`w_melee_22`) — **aucun T3**.
  4. **`Arbalète wookiee`** (`bowcaster`, Tir Pénétrant) : max **T21** (`w_brifle_21`) — **aucun T3**.
  5. **`Blaster à ions`** (`ion_blaster`, Tir Tactique) : max **T21** (`w_blaste_21`) — **aucun T3**.
- **Cas particulier des reliques (`ulvl = 0`, non modifiables)** : en `T23–30`, `Bâton` (`w_melee_26`), `Hache` (`w_melee_25`), `Lame wookiee` (`w_melee_30`), `Carabine` (`w_brifle_24/25`) et `Blaster à répétition` (`w_brifle_26`) n'ont pas de version T3 *modifiable* (uniquement leur base craftable Niv. 1 + upgrades).

## 3. Contrainte technique & pistes propres (100 % compatibles TSLRCM)

Les tables de loot aléatoire vanilla (`k_inc_treas_k2`) sont figées sur `01..30` par catégorie. Pour ajouter des variantes T3 aux 5 sous-types manquants sans casser TSLRCM :
- **Piste recommandée — Établi (`itemcreate.2da`)** : ajouter 5 recettes **T3 de maître (Niv. 20, Réparation 22–24)** respectant strictement le plafond T23–30 du mod (`+1d6` ou `+4` max, modifiables selon leur famille, prix cohérent) pour *Double-lame*, *Épée courte*, *Vibro-épée*, *Arbalète wookiee* et *Blaster à ions*.
