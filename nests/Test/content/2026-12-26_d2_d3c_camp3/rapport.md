# Rapport — Validation `D2` (`[D20-D2]`), Complément `D3` & `Coup critique` poings nus

- **Date** : 2026-12-26
- **Build testé** : **`85eae85`** (`D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override\`)
  - **D2** : exécuté avec les 2 wrappers `_d2_diagnostics/` posés par `Mod-Moteur` (`k_def_damage01.ncs` `683eb20a098f`, `k_hen_damage01.ncs` `7541256f095d`), puis restaurés vers les versions normales (`f62e51974611`, `308a811cfd36`).
  - **Complément D3** : exécuté sur le build normal restauré (`f62e51974611`, `308a811cfd36`).

## 1. Campagne D2 — 3 comparaisons `[D20-D2]` au journal : **`PASS` (écarts mesurés conformes au modèle)**

Script : [`run_d2_diag.py`](../run_d2_diag.py) · Scène : `000099 - TEST_AUTO` (`005EBO`, cible `sith_boarder` `NaturalAC=14` → Déf. `28`, `STR=22/+6`, `BAB=7`).

| Lot (`timestamp`) | Arme / Forme | `Atk` native | `Atk` D2 | Écart `Atk` | `Def` native | `GetAC` D2 | Écart `Def` | `Juyo` D2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `d2_bare` (`16:06:22`) | Poings nus (étourdit) | **13** (`7+6`) | **13** | **`0`** | **28** | **24** *(déjà `-4` stun)* | **`−4`** | `0` |
| `d2_upgraded` (`16:06:53`) | Poings nus (non étourdi) | **13** (`7+6`) | **13** | **`0`** | **28** | **28** | **`0`** | `0` |
| `d2_dual_weapons` (`16:01:31`) | `w_melee_01` main | **13** (`7+6`) | **13** | **`0`** | **28** | **28** | **`0`** | `0` |
| `d2s_base` (`16:10:00`) | `g_w_lghtsbr01` nu (étourdit) | **13** (`7+6`) | **13** | **`0`** | **28** | **24** *(déjà `-4` stun)* | **`−4`** | `0` |
| `d2s_plus7` (`16:10:29`) | `g_w_lghtsbr01` +4 (`u_l_lens_13`) +3 (`u_l_crys_16`) | **20** (`7+6+7`) | **13** | **`−7`** | **28** | **28** | **`0`** | `0` |
| `d2s_juyo` (`16:11:24`) | `g_w_lghtsbr01` +4/+3 + **`Juyo (264)`** | **20** (`7+6+7`) | **13** | **`−7`** | **28** | **28** | **`0`** | **`+4`** |

### Constats D2
1. **Exactitude de base (`0` d'écart)** : poings nus, `w_melee_01` et `g_w_lghtsbr01` nu donnent exactement `Atk 13 == 13` et `Def 28 == 28` hors étourdissement.
2. **Bonus d'amélioration non lisibles (`−7` exact)** : les deux propriétés `PropertyName=38` (`+4` lentille `u_l_lens_13` et `+3` cristal `u_l_crys_16`) ajoutent `bonus d'effet : 7` dans le combat natif (`Atk 20`) mais restent hors estimation D2 (`Atk 13`), confirmant au point près la projection de `Mod-Moteur`.
3. **Juyo (`+4`)** : `form=264` affiche bien **`Juyo 4`** sur les 5 traces de `d2s_juyo`.
4. **Écart `GetAC` sur coup étourdissant (`−4`)** : sur les frappes qui étourdissent la cible (`[16:06:22]`, `[16:08:25]`, `[16:10:00]`), le journal natif indique `28` mais `GetAC` renvoie déjà `24` (`malus hors de combat -4` appliqué avant `GetAC`).
5. **Campagne 3 (`Coup critique` poings nus)** : confirmé (`last feat 8`, `unarmed`) — déclenche bien `Fantassin d'assaut Sith est étourdi(e)` (`-4` AC).

## 2. Complément D3 (persistance après rechargement & exemplaire pré-D3) : **`PASS`**

Scène : `000099 - TEST_AUTO` (`103per`, `a_medium_07` + Échanis III, `DEX 27 → 30 (+10)`).

| Cas | Propriétés montées sur `a_medium_07` | `DEXTÉRITÉ` (fiche) | `DÉFENSE` totale | Interprétation |
|---|---|---:|---:|---|
| `D3C_RELOAD_MARKER` | `prop 68 (+1)` + **marqueur `355`** | `30` (**`+6`**) | **`31`** | **Persistance après rechargement confirmée** (`+6` admis, compensation `+4`). |
| `D3C_LEGACY_NOMARKER` | `prop 68 (+1)` **sans marqueur `355`** | `30` (**`+6`**) | **`32`** | **Double-compte `+1` confirmé** sur ancien exemplaire pré-D3 (requiert remplacement par `u_a_unde_05` D3). |

## 3. Restants dans `nests/Test/inbox.md`

- **Campagne 4 (`BUG-008`)** : Choc / Foudre / Tempête (résistance à la Force, replis sous armure, déflecteur).
- **Complément Campagne 5 (`BUG-007`)** : partie neuve + ouverture Console Tactique `T3-M4`.
- **Campagne 3** : montage/retrait *Critiques massifs* à l'établi (si re-test spécifique demandé sur `85eae85`).
- **Campagne 1 (Ataru C HUD niv. 11+)** : **`BLOQUÉ`** faute de sauvegarde niv. 11+.

## 4. État de l'environnement

- `Override/` restauré sur le build normal `85eae85` (`f62e51974611` / `308a811cfd36`).
- `swkotor2.exe` fermé proprement (`window: None`).
- `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`). Aucun `git commit`.
