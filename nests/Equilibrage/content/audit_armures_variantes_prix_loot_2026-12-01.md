# Audit & Proposition — Armures : Variantes 6 caracs (LS/DS), Prix & Rareté (Projets #2 & #3)

> Date : 2026-12-01 · Statut : **PROPOSITION À VALIDER** (aucun CSV ni fichier moteur modifié).
> Sources : `csv/fr/Kotor 2 - rééquilibrage - Armures items.csv` (85 armures), 5 autres CSV d'équipement, `.uti` compilés et modules Péragus (`101per–107per`).

---

## 1. Projet #3 — Loot sur Péragus (*Armure de conseiller Jal Shey*, `a_robe_11`) & Répartition

- **Origine vérifiée** : aucune référence fixe à `a_robe_06/07/11` dans les modules Péragus (`101per–107per`). Elle provient du **loot aléatoire vanilla/TSLRCM (`k_inc_treas_k2`)**.
- **Pourquoi elle peut tomber dès Péragus / *Harbinger* ?**
  - `a_robe_11` est au palier `11` de la table des **30 bures (`a_robe_01..30`)**, qui progresse d'environ ~1 palier/niveau (chance de drop rare dès **Niv. 4–6**, commun Niv. 9–16). *(La mention `Niv. 26+` de notre CSV venait d'une formule d'extraction calibrée sur les tables à 15 paliers.)*
  - Notre mod ne modifie pas `k_inc_treas_k2` (compatibilité TSLRCM), donc ce drop rare est **normal en vanilla/TSLRCM**.
- **Est-ce équilibré ?**
  - Avec la **Variante C3** (`5 CA / +10 DEX`, 0 RD, Vitesse plafonnée L2), `SAG +1, CHA +2, Compétence +1` est un **très bon loot rare Early/Mid, mais pas cassé** (contrairement à son ancien `+16 DEX` et son prix dérisoire de `1 300` cr).
- **Anomalies de prix / rareté identifiées sur les 85 armures** :
  1. *Zeison Sha / Jal Shey* au tarif « Bure » (`350–1 300` cr) = `6× à 11×` moins chères que les autres Armures Légères de même palier.
  2. Inversions prix/efficacité en fin de jeu (`a_light_14` `32 000` > `a_light_15` `30 000` ; `a_medium_13` `22 000` pour `CA+3` seul vs `a_medium_12` `18 500` ; `a_heavy_10` `12 750` meilleure que `a_heavy_15` `25 000/30 000`).
  3. 4 armures fixes/quête à `Cost = 0` (`beastriderflight`, `onderonmilitarya`, `beasthidearmor`, `masterarcasrobes`) et 2 armures lourdes à `AddCost > Cost` (`a_heavy_07`, `a_heavy_15`).

---

## 2. Projet #2 — Couverture des 6 caracs (`FOR, DEX, CON, INT, SAG, CHA`) × 4 catégories × LS/DS

### État actuel (constat)
- Les 4 grands slots d'accessoires (**Casques, Implants, Gants, Ceintures**) couvrent déjà **toutes les 6 caracs** (`+2/+3`).
- Sur les **Armures**, couverture très lacunaire hors Bure :
  - **Bure** : 6 caracs couvertes, mais `INT` n'a qu'1 bure Niv. 30+, `DEX`/`CHA` haut niveau bloqués **LS**, `FOR` haut niveau bloqué **DS**.
  - **Légère** : **0 `INT`**, `FOR` uniquement sur *Dark Malak* (**DS**).
  - **Intermédiaire** : **0 `DEX`, 0 `CON`, 0 `SAG`, 0 `CHA`** (seulement `FOR` et `INT`).
  - **Lourde** : **0 `DEX`, 0 `CON`, 0 `INT`, 0 `SAG`, 0 `CHA`** (seulement `FOR`).

### Proposition révisée (règle utilisateur : bonus de stats réservés aux **Bures** et aux **Armures de Tiers supérieur, Paliers 9–15+**)

Zéro ajout de carac sur les paliers 1–8 (Early/Mid-Early restent sobres et tactiques). **17 armures existantes Neutres / symétriques LS-DS** enrichies selon le lore :

| Catégorie | Armure (ResRef) | Palier | Ajout lore proposé | Carac couverte |
| :--- | :--- | :---: | :--- | :---: |
| **Bure** | `a_robe_10` — Bure de Norris | 10 | **`CON +1`** *(endurance)* | CON (Neutre) |
| **Bure** | `a_robe_13` / `14` — Chevalier Jedi / Obscur | 13–14 | **`DEX +2`** *(agilité au sabre, symétrie LS/DS)* | DEX (LS/DS) |
| **Bure** | `a_robe_17` / `18` — Maître Jedi / Obscur | 17–18 | **`INT +2`** *(érudition, symétrie LS/DS)* | INT (LS/DS) |
| **Légère** | `a_light_09` — Comb. lourde mandalorienne | 9 | **`FOR +2`** *(guerriers mandaloriens)* | FOR (Neutre) |
| **Légère** | `a_light_10` — Armure de combat zabrak | 10 | **`CON +2`** *(endurance zabrak)* | CON (Neutre) |
| **Légère** | `a_light_13` — Armure de fibre renforcée | 13 | **`INT +2`** *(composite haute technologie)* | INT (Neutre) |
| **Légère** | `a_light_14` — Armure de guerre zabrak | 14 | **`FOR +2, CON +1`** *(élite guerrière zabrak)* | FOR/CON (Neutre) |
| **Interm.** | `a_medium_11` — Armure légère d'Exar Kun | 11 | **`SAG +2`** *(maîtrise de Force d'Exar Kun)* | SAG (Neutre) |
| **Interm.** | `a_medium_12` — Armure lourde Cinnagar | 12 | **`CHA +2`** *(commandement impérial)* | CHA (Neutre) |
| **Interm.** | `a_medium_13` — Ultramaille fibre verpine | 13 | **`DEX +2, INT +1`** *(légèreté & ingénierie verpine)* | DEX/INT (Neutre) |
| **Interm.** | `a_medium_14` — Armure de mailles électriques | 14 | **`CON +2`** *(endurance & résistance corporelle)* | CON (Neutre) |
| **Lourde** | `a_heavy_09` — Maille verpine alliage zal | 9 | **`INT +2`** *(ingénierie verpine)* | INT (Neutre) |
| **Lourde** | `a_heavy_10` — Armure d'assaut mandalorienne | 10 | **`CHA +2`** *(chef de clan mandalorien)* | CHA (Neutre) |
| **Lourde** | `a_heavy_12` — M'uhk'gfa | 12 | **`CON +2, FOR +1`** *(armure lourde légendaire)* | CON/FOR (Neutre) |
| **Lourde** | `a_heavy_14` — Armure de Félénar | 14 | **`DEX +2, SAG +1`** *(déjà Bonus DEX max +4)* | DEX/SAG (Neutre) |
| **Lourde** | `a_heavy_15` — Armure matrice | 15 | **`SAG +2, INT +1`** *(interface neurale high-tech)* | SAG/INT (Neutre) |

*(Complète l'existant Tiers sup. : Légère `a_light_12` DEX+2, `a_light_15` CHA+2, `a_robe_11/20` SAG/CHA, `a_robe_16` CON+2 ; Interm. `a_medium_09/15` FOR+1, `a_medium_10` INT+2 ; Lourde `a_heavy_11` FOR+2.)*

→ **Résultat : 24/24 combinaisons (`4 catégories × 6 caracs`) couvertes en Tiers supérieur (Neutre / LS / DS)**, zéro inflation de stats en Early/Mid-Early (paliers 1–8).

---

## 3. Harmonisation des prix (`Cost == AddCost`) sur les 85 armures

- **Armures (Légère / Interm. / Lourde, Zeison Sha & Jal Shey alignées)** :
  - Paliers 1–3 : `100 – 400` cr · Paliers 4–6 : `800 – 2 000` cr *(Zeison Sha Initié `350 → 1 800`)* · Paliers 7–9 : `3 000 – 6 000` cr *(Jal Shey Néophyte `600 → 3 000`)* · Paliers 10–12 : `8 000 – 14 000` cr *(Jal Shey Conseiller `1 300 → 10 000`)* · Paliers 13–15+ : `16 000 – 25 000` cr *(Jal Shey Mentor `11 500 → 20 000`, Malak `25 000`)*.
- **Bures (`a_robe_01..30`)** : Paliers 2–5 `100 – 600` cr · Paliers 8–14 `1 200 – 5 000` cr · Paliers 15–21 `7 000 – 14 000` cr · Paliers 22–30 `16 000 – 25 000` cr.
- **Fixes / quête à `Cost = 0`** : `400 – 800` cr (armures d'Ondéron), `18 000` cr (*Bures de maître Arca*).
- **Invariant** : `Cost == AddCost` sur les 85 armures (corrige `a_heavy_07` et `a_heavy_15`).
