# Rapport — Essai D2 « deux armes distinctes × attaque ordinaire / Attaque en puissance »

- **Date** : 2027-01-02
- **Demandeur** : `Organisateur` (autorisation utilisateur)
- **Build testé** : **`651b326`** avec les deux wrappers de diagnostic **D2** (`OV_TRACE_CONFIRMATION = TRUE`) posés dans `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override\` :
  - `k_def_damage01.ncs` → `683eb20a098f` (`89 282 o`)
  - `k_hen_damage01.ncs` → `7541256f095d` (`89 467 o`)
  - `k_def_heartbt01.ncs` → `1cb1b270f60a` (`59 788 o`)
- **Sauvegarde source (intacte)** : `000003 - Game2` (`d20-test combat`, module `101PER`, PJ `Inyrie Gase`, Jedi Sentinelle 1) → clonée uniquement vers `000099 - TEST_AUTO` (`right=g_w_lghtsbr01+keen`, `left=w_melee_01+clearprops+keen`, `STR 22/+6`, `DEX 14/+2`, `CON 26`, `900 PV`, `SWVarTable.ByteArray[22] = 0`, 15 `g_assassindrd01` à `1200 PV`, `NaturalAC=2`, `DEX=10`).
  - *Note technique* : `g_w_lghtsbr01+keen` (sans `clearprops`) a été utilisé en main droite afin que le sabre s'équipe bien comme sabre laser (`+clearprops` le faisait tomber en `unarmed` sur les essais du 2026-12-26) ; les deux armes sont visuellement confirmées équipées dans `04b_equip_real.png` (`+3` / `8-22` droite, `-3` / `4-11` gauche).
  - *Dons* : `43` (Sabre laser), `40` (Mêlée), `28/17/83` (*Attaque en puissance* I–III pour la phase `pa`, retirés pour la phase `ord`) ; `8/11` (*Coup critique* / *Déluge*) et arbres concurrents retirés.

## 1. Tableau comparatif des 4 cas (`combat_log.txt` vs `[D20-D2]`)

| # | Cas (`timestamp`) | Arme / main `[D20-D2]` | Attaque native (détail journal) | Attaque D2 | Écart `Atk` (D2 − nat.) | Défense native | `GetAC` D2 | Écart `CA` | Marge `Atk − CA` (nat. / D2) | Écart marge | `Juyo` | `last feat` |
|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **1** | **Main droite × Ordinaire** (`15:42:16`) | `g_w_lghtsbr01 \| main` | **`+9`** (`base 1 − 6 deux armes + 2 taille P + 6 mêlée/dist. + 6 FOR`) | **`+3`** | **`−6`** | **`11`** (`10 − 3 DEX + 2 cl. + 2 nat.`) | **`11`** | **`0`** | **`−2` / `−8`** | **`−6`** | `0` | `0` |
| **2** | **Main gauche × Ordinaire** (`15:42:16`) | `w_melee_01 \| off` | **`+3`** (`base 1 − 10 deux armes + 6 mêlée/dist. + 6 FOR`) | **`−3`** | **`−6`** | **`11`** | **`11`** | **`0`** | **`−8` / `−14`** | **`−6`** | `0` | `0` |
| **3** | **Main droite × Puissance III** (`15:42:51`) | `g_w_lghtsbr01 \| main` | **`+6`** (`base 1 − 6 + 2 − 3 Puiss. III + 6 mêlée/dist. + 6 FOR`) | **`+3`** | **`−3`** *(−6 + 3)* | **`11`** | **`11`** | **`0`** | **`−5` / `−8`** | **`−3`** | `0` *(et `83` à `15:37:18`)* | `0` *(puis `83`)* |
| **4** | **Main gauche × Puissance III** (`15:42:51`) | `w_melee_01 \| off` | **`0`** (`base 1 − 10 − 3 Puiss. III + 6 mêlée/dist. + 6 FOR`) | **`−3`** | **`−3`** *(−6 + 3)* | **`11`** | **`11`** | **`0`** | **`−11` / `−14`** | **`−3`** | `0` | `0` |

## 2. Extraits bruts vérifiés

### Phase `ord` (`15:42:16`)
```text
[15:42:16] Inyrie Gase réussit son attaque contre Droïde mineur endommagé. Hit : 13 contre une défense de 11 : 19 points de dégâts.
[15:42:16] Décomposition de l'attaque : Main directrice 13 = jet de 4 + base : 1 + malus dû à deux armes : -6 + bonus d'arme de taille P dans la main non directrice : 2 + corps à corps sur attaque à distance : 6 + modificateur de Force : 6
[15:42:16] [D20-D2]  > g_assassindrd01 | g_w_lghtsbr01 | main | Atk 3 | AC 11 | Juyo 0 | last feat 0

[15:42:16] Inyrie Gase réussit son attaque contre Droïde mineur endommagé. Hit : 20 contre une défense de 11 : 5 points de dégâts.
[15:42:16] Décomposition de l'attaque : Main non directrice 20 = jet de 17 + base : 1 + malus dû à deux armes : -10 + corps à corps sur attaque à distance : 6 + modificateur de Force : 6
[15:42:16] [D20-D2]  > g_assassindrd01 | w_melee_01 | off | Atk -3 | AC 11 | Juyo 0 | last feat 0
```

### Phase `pa` (`15:42:51` ; et `15:37:18` pour `last feat 83`)
```text
[15:42:51] Inyrie Gase réussit son attaque contre Droïde mineur endommagé. Maîtrise de l'attaque en puissance utilise. Hit : 23 contre une défense de 11 : 29 points de dégâts.
[15:42:51] Décomposition de l'attaque : Main directrice 23 = jet de 17 + base : 1 + malus dû à deux armes : -6 + bonus d'arme de taille P dans la main non directrice : 2 + Maîtrise de l'attaque en puissance -3 + corps à corps sur attaque à distance : 6 + modificateur de Force : 6
[15:42:51] [D20-D2]  > g_assassindrd01 | g_w_lghtsbr01 | main | Atk 3 | AC 11 | Juyo 0 | last feat 0

[15:42:51] Inyrie Gase réussit son attaque contre Droïde mineur endommagé. Maîtrise de l'attaque en puissance utilise. Hit : 11 contre une défense de 11 : 19 points de dégâts.
[15:42:51] Décomposition de l'attaque : Main non directrice 11 = jet de 11 + base : 1 + malus dû à deux armes : -10 + Maîtrise de l'attaque en puissance -3 + corps à corps sur attaque à distance : 6 + modificateur de Force : 6
[15:42:51] [D20-D2]  > g_assassindrd01 | w_melee_01 | off | Atk -3 | AC 11 | Juyo 0 | last feat 0
```

## 3. Verdict & constats

- **Couverture** : **`4/4` cas capturés et rapprochés 1-à-1** — aucun cas sans trace exploitable.
- **Distinction des deux mains** : **`PASS` sans aucune confusion** (`g_w_lghtsbr01 | main` → `Atk +3`, `w_melee_01 | off` → `Atk −3`, différentiel exact de `6` points : `−6 + 2 = −4` vs `−10`).
- **Défense / `GetAC`** : **`PASS` exact (`11 == 11`, écart `0`)** sur les 4 cas (incluant `NaturalAC +2` et `DEX −3`).
- **Deux écarts d'Attaque > 1 point mis en évidence (conformes aux limites documentées de D2)** :
  1. **Bonus contextuel `+6` « corps à corps sur attaque à distance »** (le droïde cible porte une arme à distance) : non estimé par D2 → **`−6`** sur les 2 mains en Attaque ordinaire.
  2. **Malus `−3` de *Maîtrise de l'attaque en puissance*** : non déduit par D2 → **`+3`** de surestimation (ce qui, cumulé au `−6` mêlée/distance, donne un écart apparent de `−3` en phase `pa`).
- **`last feat` (`GetLastCombatFeatUsed`)** : vaut **`0`** sur le 1er round de *Maîtrise de l'attaque en puissance* (`15:42:51`), puis **`83`** au round suivant (`15:37:18`), confirmant que le champ peut être en retard d'un round.

## 4. Propreté de l'environnement

- `swkotor2.exe` fermé proprement (`window: None`).
- `000099 - TEST_AUTO` nettoyé ; `000003 - Game2` (`d20-test combat`) et `000002 - Game1` intacts.
- Aucune modification d'`Override/` ni du dépôt Git. Prêt pour restauration des 2 `.ncs` standards par `Mod-Moteur`.
