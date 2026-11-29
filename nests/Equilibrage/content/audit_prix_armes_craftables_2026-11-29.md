# Audit économique — Armes craftables à l'établi (composants, vente & décraft)

> Date : 2026-11-29 · Source inspectée : `mods/overhaul/Override/itemcreate.2da` (28 armes `w_*`), `.uti` compilés dans `mods/overhaul/Override/`, `tools/build_items.py` et `csv/fr/Kotor 2 - rééquilibrage - Craft.csv`.

## 1. Mécaniques moteur KotOR 2 (rappel vérifié)

- **Coût de fabrication en Composants (Établi)** : `max(1, floor(Valeur × 0,05))` (soit `Valeur / 20`, vérifié sur les valeurs StrategyWiki : ex. *Épée de Ryyk* `9 000` → `450` comp, *Blaster de vigile* `7 600` → `380` comp, *Fusil désintégrateur* `2 535` → `126` comp).
- **Prix de vente aux marchands** : dépend du `MarkDown` du marchand (standard **50 %** de la valeur ; certains marchands 40–65 %).
- **Démontage / Décraft d'une arme** : **OUI**, les armes sont démontables à l'établi en Composants selon le rang de **Réparation** (du personnage actif sous TSLRCM) :
  - `Composants récupérés = floor(Coût_fabrication × min(Réparation / 20, 1.0))` (minimum `1` si Réparation `< 1`).
  - À **Réparation 10** → **50 %** du coût de fabrication ; à **Réparation 20+** → **100 %** (rendement maximal).
- **Champs `.uti` (`Cost` vs `AddCost`)** : en KotOR 2, `Cost` est le coût stocké et `AddCost` est le surcoût ajouté par le moteur lors du calcul de valeur en jeu (les deux sont égaux sur les armes vanilla sans propriétés). Une divergence entre `Cost` et `AddCost` crée soit un prix aberrant à l'établi, soit un **exploit d'argent/composants infini** (fabrication à bas coût sur `Cost`, revente/démontage au prix `AddCost`).

---

## 2. Anomalies critiques identifiées

### A. Bug critique dans `tools/build_items.py` (L1412 et L846) : `uti.additional_cost` au lieu de `uti.add_cost`

`build_craftable_base_weapons()` clone des armes haut niveau (`w_melee_30` *Épée de Freyyr* et `w_brifle_17`) puis tente de remettre leur prix à `100` avec :
```python
uti.cost = 100
uti.additional_cost = 0  # BUG : l'attribut PyKotor réel est uti.add_cost !
```
Résultat dans `mods/overhaul/Override/` :
1. **`w_melee_ww_base.uti`** (*Lame de guerre wookiee*, Niv. 1, Rép. 6) : `Cost = 100`, **`AddCost = 29 955`** → valeur en jeu **~30 000 crédits** (`~1 497` composants / revente **~15 000 crédits** !).
2. **`w_brifle_hr_base.uti`** (*Blaster lourd à répétition*, Niv. 1, Rép. 8) : `Cost = 100`, **`AddCost = 6 750`** → valeur en jeu **~6 750 crédits** (`~337` composants / revente **~3 375 crédits** !).
3. *(Hors armes, même bug L846)* **`ov_gam_adapt.uti`** (*Adaptateur Gamorréen*) : `Cost = 0`, **`AddCost = 100`**.

### B. Prix vanilla hérités aberrants sur nos armes de base craftables au Niv. 1

1. **Parmi les 18 ajouts du mod (`Armes de base`, toutes Niv. 1, Rép. 2–8)** :
   - **`w_melee_14` — Pique de Force** (Rép. 6, 1 slot) : **`3 000`** crédits → **`150` composants** (`1 500` crédits vente). 30× à 60× plus chère que les autres armes de base Niv. 1 (`25–100`) car c'était un loot Mid-Game vanilla (T14).
   - **`w_melee_09` — Hache de guerre gamorréenne** (Rép. 6, 2 slots) : **`800`** crédits → **`40` composants** (`400` crédits vente), alors que le mod a retiré son bonus `+1d8` vanilla pour en faire une arme de base nue.
   - **`w_melee_07` — Double-lame** (Rép. 5, 2 slots) : **`475`** crédits → **`23` composants** (`237` crédits vente).
   - Modérément élevés (`190–300` → `9–15` comp) : `w_blaste_06` (*Blaster lourd*, `300`), `w_brifle_05` (*Arbalète laser*, `250`), `w_blaste_05` (*Pistolet désintégrateur*, `200`), `w_melee_05` (*Vibro-lame*, `190`).
2. **Parmi les 10 armes déjà craftables en vanilla (passées Niv. 1 dans le mod, seuils Rép. 1–23 conservés)** :
   - **`w_melee_15` — Vibro-double-lame** (Rép. 19, **0 propriété**, unique base de son type) : **`3 585`** → **`179` composants** (`1 792` crédits vente).
   - **`w_brifle_13` — Fusil désintégrateur** (Rép. 16, **0 propriété**, unique base de son type) : **`2 535`** → **`126` composants** (`1 267` crédits vente).
   - **`w_brifle_10` — Fusil blaster à répétition** (Rép. 13, **0 propriété**, unique base de son type) : **`1 750`** → **`87` composants** (`875` crédits vente).
   - *(Armes nommées avec bonus, pas des bases nues)* : `w_melee_19` (*Épée de Ryyk*, Rép. 23, `9 000` → `450` comp), `w_blaste_18` (*Blaster de vigile*, Rép. 22, `7 600` → `380` comp), `w_blaste_07` (*Pistolet d'éclaireur*, Rép. 11, `500` → `25` comp).

---

## 3. Tableau complet des 28 armes craftables à l'établi

*(Calculs basés sur `Cost` ; pour les 2 cas buggés `Cost ≠ AddCost`, la valeur `AddCost` est indiquée entre parenthèses. Vente = 50 % standard ; Décraft = Réparation 10 / Réparation 20+.)*

### A. Nos 18 armes ajoutées à l'établi (`Armes de base (ajouts mod)`, Niv. 1)

| ResRef | Arme | Rép. | Slots | `Cost` | `AddCost` | Craft (Comp) | Vente (~50 %) | Décraft (R10 / R20) | Statut |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `w_melee_01` | Épée courte | 2 | 2 | 25 | 25 | **1** | 12 | 1 / 1 | OK |
| `w_blaste_01` | Pistolet blaster | 2 | 2 | 25 | 25 | **1** | 12 | 1 / 1 | OK |
| `w_brifle_01` | Fusil blaster auto (Carabine) | 4 | 2 | 35 | 35 | **1** | 17 | 1 / 1 | OK |
| `w_blaste_02` | Blaster à ions | 4 | 1 | 50 | 50 | **2** | 25 | 1 / 2 | OK |
| `w_brifle_02` | Fusil automatique à ions | 5 | 1 | 65 | 65 | **3** | 32 | 1 / 3 | OK |
| `w_melee_03` | Matraque à énergie | 3 | 1 | 75 | 75 | **3** | 37 | 1 / 3 | OK |
| `w_brifle_03` | Fusil automatique sonique | 5 | 1 | 95 | 95 | **4** | 47 | 2 / 4 | OK |
| `w_melee_04` | Bâton | 2 | 1 | 100 | 100 | **5** | 50 | 2 / 5 | OK |
| `w_blaste_04` | Pistolet sonique | 4 | 1 | 100 | 100 | **5** | 50 | 2 / 5 | OK |
| `w_melee_05` | Vibro-lame | 4 | 3 | 190 | 190 | **9** | 95 | 4 / 9 | Un peu élevé |
| `w_blaste_05` | Pistolet désintégrateur | 6 | 2 | 200 | 200 | **10** | 100 | 5 / 10 | Un peu élevé |
| `w_brifle_05` | Arbalète laser | 6 | 3 | 250 | 250 | **12** | 125 | 6 / 12 | Un peu élevé |
| `w_blaste_06` | Blaster lourd | 5 | 3 | 300 | 300 | **15** | 150 | 7 / 15 | Élevé |
| `w_melee_07` | Double-lame | 5 | 2 | 475 | 475 | **23** | 237 | 11 / 23 | **Élevé** |
| `w_melee_09` | Hache de guerre gamorréenne | 6 | 2 | 800 | 800 | **40** | 400 | 20 / 40 | **ABERRANT** (bonus retiré) |
| `w_melee_14` | Pique de Force | 6 | 1 | 3 000 | 3 000 | **150** | 1 500 | 75 / 150 | **ABERRANT** (T14 vanilla) |
| `w_brifle_hr_base` | Blaster lourd à répétition | 8 | 3 | 100 | **6 750** | **5** *(ou **337**)* | **3 375** | **168 / 337** | **BUG CRITIQUE (`add_cost`)** |
| `w_melee_ww_base` | Lame de guerre wookiee | 6 | 2 | 100 | **29 955** | **5** *(ou **1 497**)* | **14 977** | **748 / 1 497** | **BUG CRITIQUE (`add_cost`)** |

### B. Les 10 armes déjà présentes en vanilla (`Utilitaires, armes & roquettes`, passées Niv. 1)

| ResRef | Arme | Rép. | Slots | `Cost` (= `AddCost`) | Craft (Comp) | Vente (~50 %) | Décraft (R10 / R20) | Remarque |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `w_melee_02` | Épée longue | 1 | 2 | 50 | **2** | 25 | 1 / 2 | Base nue — OK |
| `w_blaste_03` | Pistolet de survie | 2 | 2 | 60 | **3** | 30 | 1 / 3 | Base (+1d8 crit massif) — OK |
| `w_brifle_04` | Fusil blaster | 7 | 3 | 100 | **5** | 50 | 2 / 5 | Base nue — OK |
| `w_melee_06` | Vibro-épée | 10 | 3 | 285 | **14** | 142 | 7 / 14 | Base nue — un peu élevé |
| `w_blaste_07` | Pistolet d'éclaireur | 11 | 2 | 500 | **25** | 250 | 12 / 25 | Variante T7 (On-Hit) |
| `w_brifle_10` | Fusil blaster à répétition | 13 | 2 | 1 750 | **87** | 875 | 43 / 87 | **Base nue — ABERRANT** |
| `w_brifle_13` | Fusil désintégrateur | 16 | 2 | 2 535 | **126** | 1 267 | 63 / 126 | **Base nue — ABERRANT** |
| `w_melee_15` | Vibro-double-lame | 19 | 3 | 3 585 | **179** | 1 792 | 89 / 179 | **Base nue — ABERRANT** |
| `w_blaste_18` | Blaster de vigile | 22 | 2 | 7 600 | **380** | 3 800 | 190 / 380 | Arme T18 avec bonus |
| `w_melee_19` | Épée de Ryyk | 23 | 2 | 9 000 | **450** | 4 500 | 225 / 450 | Arme T19 avec bonus |

---

## 4. Pistes d'équilibrage (à arbitrer par l'utilisateur avant toute modification)

1. **Corriger immédiatement le bug `uti.additional_cost` → `uti.add_cost`** dans `tools/build_items.py` (L1412 pour `w_melee_ww_base` & `w_brifle_hr_base`, et L846 pour `ov_gam_adapt`) via `Mod-Moteur`.
2. **Harmoniser les prix des armes de base nues craftables Niv. 1** (en alignant `Cost = AddCost`) sur une grille simple et cohérente avec le début de jeu (Péragus / Télos) :
   - **Armes 1M de base** : `50–100` crédits (`2–5` composants, vente `25–50` cr).
   - **Armes 2M / Double / Répétition / Disrupteur de base** (ex. `w_melee_07`, `w_melee_09`, `w_melee_14`, `w_melee_15`, `w_melee_ww_base`, `w_brifle_10`, `w_brifle_13`, `w_brifle_hr_base`) : `100–200` crédits (`5–10` composants, vente `50–100` cr) — et éventuellement abaisser les seuils Réparation des 3 bases vanilla (`w_brifle_10` 13, `w_brifle_13` 16, `w_melee_15` 19) à `6–8` comme nos autres armes de base.
   - Conserver les prix élevés uniquement sur les 3 armes nommées avec bonus (`w_blaste_07`, `w_blaste_18`, `w_melee_19`), ou les séparer clairement des armes de base.
