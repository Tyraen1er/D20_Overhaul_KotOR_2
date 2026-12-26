# Rapport — Validation `85eae85` : `BUG-011a` (Ambidextrie I–III) et `D3` (Échanis III + `u_a_unde_05` à l'établi)

- **Date** : 2026-12-26
- **Build testé** : **`85eae85`** (reconstruit et déployé par `Mod-Moteur` dans `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override\`, égalité octet pour octet vérifiée)
  - `itempropdef.2da` (`99111a4ae4af`, `height=357`, `355=OV_ArmorDexUnderlay_1`, `356=OV_ArmorDexUnderlay_2`)
  - `u_a_unde_05.uti` (`cd4d81248a4c`, `1 357 o`)
  - `k_def_heartbt01.ncs` (`1cb1b270f60a`) · `k_def_damage01.ncs` (`f62e51974611`) · `k_hen_damage01.ncs` (`308a811cfd36`) · `dialog.tlk` FR (`21786f238670`)

## 1. Re-test Campagne 2 — `BUG-011a` (Ambidextrie I–III + Échani / `FOR -1`) : **`PASS` (`6/6`)**

Script : [`run_bug011a_ambi.py`](../run_bug011a_ambi.py) · Scène : `000099 - TEST_AUTO` (`005EBO`, deux vibrolames `w_melee_01`, `SWVarTable.ByteArray[22] = 0`, TWF vanilla `3/9/85` et Gamorréen `297` retirés).

| Lot | Dons actifs | FOR / DEX | Main directrice (`combat_log.txt`) | Main non directrice (`combat_log.txt`) | `bonus d'effet` (D / G) | Attendu | Verdict |
|---|---|---|---|---|---|---|---|
| `a0_base` | Aucun | `18 (+4) / 10 (+0)` | `malus -6 + taille P +2 + FOR +4` | `malus -10 + FOR +4` | **`0 / 0`** | `0 / 0` | **`PASS`** |
| `a1_ambi1` | Ambi I (`245`) | `18 (+4) / 10 (+0)` | `malus -6 + taille P +2 + FOR +4` | `malus -10 + FOR +4 + effet +4` | **`+0 / +4`** | `+0 / +4` | **`PASS`** |
| `a2_ambi2` | Ambi II (`245, 246`) | `18 (+4) / 10 (+0)` | `malus -6 + taille P +2 + FOR +4 + effet +2` | `malus -10 + FOR +4 + effet +6` | **`+2 / +6`** | `+2 / +6` | **`PASS`** |
| `a3_ambi3` | Ambi III (`245..247`) | `18 (+4) / 10 (+0)` | `malus -6 + taille P +2 + FOR +4 + effet +4` | `malus -10 + FOR +4 + effet +8` | **`+4 / +8`** | `+4 / +8` | **`PASS`** |
| `a4_ambi2_ech2_negstr` | Ambi II + Échani II | `8 (-1) / 20→22 (+6)` | `malus -6 + taille P +2 + FOR -1 + effet +9` | `malus -10 + FOR -1 + effet +13` | **`+9 / +13`** | `+9 / +13` (`+7` Éch. + `+2/+6`) | **`PASS`** |
| `a5_ambi3_ech3_negstr` | Ambi III + Échani III | `8 (-1) / 20→23 (+6)` | `malus -6 + taille P +2 + FOR -1 + effet +11` | `malus -10 + FOR -1 + effet +15` | **`+11 / +15`** | `+11 / +15` (`+7` Éch. + `+4/+8`) | **`PASS`** |

## 2. D3 — Sous-couche `u_a_unde_05` à l'établi avec Échanis III : **`PASS`**

Scène : `000099 - TEST_AUTO` (cloné depuis `000008 - Game7`, `103per`, face à l'établi), `Ilmiane` Jedi Gardien niv. 4, `a_medium_07` (*Maille en fibre verpine*, `baseitem=40`, CA 9 / DEX max `+5`), `u_a_unde_05` (*Sous-couche flexible T1*) neuve du build D3, `FOR=10`, `DEX=27 → 30 (+10)` sous Échanis III (`300/301/302`, `SWVarTable.ByteArray[22] = 0`, Gamorréen `297` retiré).

| Étape | `DEXTÉRITÉ` (fiche) | DEX admise | Compensation Échanis III | `DÉFENSE` totale | Ligne parasite établi |
|---|---|---:|---:|---:|---|
| Avant montage | `30` | **`+5`** | `+5` | **`31`** | — |
| Après montage `u_a_unde_05` (+ heartbeat) | `30` | **`+6`** | `+4` | **`31`** | **Aucune** (`Bonus Dextérité maximum : +1` / `+6` propres) |
| Après retrait `u_a_unde_05` (+ heartbeat) | `30` | **`+5`** | `+5` | **`31`** | **Aucune** |

- *Non rejoué séparément* : étape sauvegarde/rechargement (pour ne pas écraser une sauvegarde perso) et ancien exemplaire `u_a_unde_05` sans marqueur.
- Captures : `%TEMP%\kotor2_d3\{d3_01_before_sheet,d3_07_underlay_desc,d3_08_assembled_desc,d3_09_mounted_sheet,d3_10_removed_sheet}.png`.

## 3. Suite restante dans `nests/Test/inbox.md`

- **D2** : requiert le déploiement temporaire des 2 wrappers `mods/overhaul/_d2_diagnostics/{k_def_damage01.ncs,k_hen_damage01.ncs}` dans `D:\SteamLibrary\...\Override\` (`Override/` est `READ-ONLY` pour `Test`).
- **Campagne 4 (`BUG-008`)** et **Campagne 3 (critiques fins)** : à exécuter en lot suivant.
- **Campagne 1 (Ataru C, sélecteur HUD niv. 11+)** : **`BLOQUÉ`** faute de sauvegarde niv. 11+ (`000005 - Game4` = niv. 9 max).

## 4. État de l'environnement

- `swkotor2.exe` fermé proprement (`window: None`).
- `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`).
- Sauvegardes `000000..000008` intactes. Aucun `git commit`.
