# Rapport — Lot de campagnes 2 (`BUG-011a`, `BUG-007`, Reset `combat_log.txt` & état des restantes)

- **Date** : 2026-12-25
- **Demandeur** : `Organisateur` (via `nests/Test/inbox.md`)
- **Build testé** : `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override\` (instrumenté Ataru C du `2026-12-25 18:31`)
  - `k_def_heartbt01.ncs` (`57 378 o`, `80ca95d4a25121ac`) · `k_sp1_generic.ncs` (`138 223 o`, `b156ae9f63b12b8f`) · `k_def_damage01.ncs` (`65 685 o`, `911744b39b63458d`) · `feat.2da` (`c1d335c98ca4a108`) · `spells.2da` (`ba2570d59a40ab32`).

## 1. Synthèse des 6 campagnes

| Campagne | Statut | Verdict |
|---|---|---|
| **Campagne 6 — Reset `combat_log.txt`** | Exécutée | **`PASS`** (`87 205 o → 0 o` au menu principal et après chargement, puis reprise normale d'écriture ; `Journal` en jeu intact) |
| **Campagne 2 — `BUG-011a` (Ambidextrie I–III + Échani / FOR négative)** | Exécutée (`6/6` variantes) | **`FAIL` sur build déployé** (`Ambidextrie I–III` applique encore `+2/+2`, `+4/+4`, `+6/+6` symétrique au lieu de `+0/+4`, `+2/+6`, `+4/+8` ; compensation **`FOR -1` d'Échani II/III vérifiée OK**) |
| **Campagne 5 — `BUG-007` (Interfaces tactiques droïdes)** | Exécutée (reprise save affectée) | **`PASS` remise auto** (`[23:18:41] Objet récupéré / Objet perdu : Interface Tactique Droïde` après retrait de `ov_dh_56` sur `T3-M4`) ; *partie neuve et exécution Console Tactique non testées* |
| **Campagne 1 — Ataru C (sélecteur HUD niv. 11+)** | **`BLOQUÉ`** | Aucune sauvegarde de référence niv. 11+ (`000005 - Game4` est niv. 9 max) |
| **Campagne 4 — `BUG-008` (Choc / Foudre / Tempête)** | En attente | À lancer au prochain lot dédié |
| **Campagne 3 — Critiques portables (cas fins)** | En attente | À lancer au prochain lot dédié (*note annexe en `BUG-011a` `a3_ambi3` : étourdissement de `Coup critique III` confirmé*) |

## 2. Détail — Campagne 6 (`combat_log.txt` reset)

- Avant lancement de `swkotor2.exe` : **`87 205` octets**.
- Au menu principal (dès détection) : **`0` octet**.
- Immédiatement après chargement de `000099 - TEST_AUTO` (avant combat) : **`0` octet (`0` ligne)**.
- Après engagement de combat (Campagne 2) : écriture normale des nouvelles entrées de combat.
- Historique en jeu (`JOURNAL` / quêtes) : intact (`%TEMP%\kotor2_camp6\camp6_journal.png`).

## 3. Détail — Campagne 2 (`BUG-011a`, Ambidextrie I–III + Échani / FOR négative)

Script : [`run_bug011a_ambi.py`](../run_bug011a_ambi.py) · Scène : `000099 - TEST_AUTO` (`005EBO`, deux vibrolames `w_melee_01`, `SWVarTable.ByteArray[22] = 0`, dons TWF vanilla `3/9/85` et Gamorréen `297` retirés).

| Lot | Dons actifs | FOR / DEX | Main directrice (`combat_log.txt`) | Main non directrice (`combat_log.txt`) | `bonus d'effet` mesuré (D / G) | Attendu |
|---|---|---|---|---|---|---|
| `a0_base` | Aucun | `18 (+4) / 10 (+0)` | `malus -6 + taille P +2 + FOR +4` | *(nat 1)* | **0 / —** | `0 / 0` |
| `a1_ambi1` | Ambi I (`245`) | `18 (+4) / 10 (+0)` | *(nat 1)* | `malus -10 + FOR +4 + effet +2` | **— / +2** | `+0 / +4` |
| `a2_ambi2` | Ambi II (`245, 246`) | `18 (+4) / 10 (+0)` | *(nat 1)* | `malus -10 + FOR +4 + effet +4` | **— / +4** | `+2 / +6` |
| `a3_ambi3` | Ambi III (`245..247`) | `18 (+4) / 10 (+0)` | `malus -6 + taille P +2 + FOR +4 + effet +6` | `malus -10 + FOR +4 + effet +6` | **`+6 / +6`** | `+4 / +8` |
| `a4_ambi2_ech2_negstr` | Ambi II + Échani II | `8 (-1) / 20 (+5) → 22 (+6)` | `malus -6 + taille P +2 + FOR -1 + effet +11` | `malus -10 + FOR -1 + effet +11` | **`+11 / +11`** | `+2/+6` + `(DEX-FOR)` |
| `a5_ambi3_ech3_negstr` | Ambi III + Échani III | `8 (-1) / 20 (+5) → 23 (+6)` | `malus -6 + taille P +2 + FOR -1 + effet +13` | `malus -10 + FOR -1 + effet +13` | **`+13 / +13`** | `+4/+8` + `(DEX-FOR)` |

- **Analyse** :
  - **Compensation `FOR -1` de *Techniques Échanis*** : **OK** (`a4` : `DEX-FOR = 6 - (-1) = +7`, `+ Ambi II (4) = +11` ; `a5` : `+7 + Ambi III (6) = +13`).
  - **Asymétrie *Ambidextrie I–III*** : **non corrigée** sur le build déployé (`2026-12-25 18:31`), le bonus reste appliqué symétriquement (`+2/+2`, `+4/+4`, `+6/+6`).

## 4. Détail — Campagne 5 (`BUG-007`, Interfaces tactiques droïdes)

- Sur `000007 - Game6`, `T3-M4` possédait déjà `ov_dh_56` (*Interface Tactique Droïde*, `baseitem=84`, slot `131072`).
- Après retrait complet de `Equip_ItemList` et `ItemList` de `T3-M4` (`availnpc8`) dans `000099 - TEST_AUTO`, chargement et 17 s de jeu non-pausé :
  ```text
  [23:18:41] Objet récupéré : Interface Tactique Droïde
  [23:18:41] Objet perdu : Interface Tactique Droïde
  ```
- **Remise automatique sur sauvegarde affectée confirmée (`PASS`)**.
- *Reste à faire* : partie neuve et ouverture/exécution de la Console Tactique.
