# Rapport — Vérification en jeu BUG-010 : Techniques Echanis III (CA totale et plafond DEX)

- **Date** : 2026-12-25
- **Demandeur** : `Equilibrage` (via `nests/Test/inbox.md`)
- **Verdict global** : **`PASS` (mécanisme confirmé + cause racine d'écrêtage prouvée)**
- **Environnement testé** :
  - `swkotor2.exe` FR (`TSLRCM 1.8.6` + `K2CP` + `D20 Overhaul`), SHA-256 `23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E`
  - Scripts installés : `k_def_heartbt01.ncs` (`52 940 o`, `cf8267353f3e1e30`), `k_sp1_generic.ncs` (`138 201 o`, `c0f5f17d74115736`), `k_def_damage01.ncs` (`62 593 o`, `ab71d5e88562fc32`)
  - Slot de sauvegarde jetable : `000099 - TEST_AUTO` (cloné depuis `000007 - Game6`, module `005EBO`, PJ `Ilmiane` Jedi Gardien 7, `FOR=10 (+0)`, `DEX=34 (+12)` de base → **`37 (+13)`** sous Échani III, `CON=26`)
  - Script de campagne : [`run_bug010_echani.py`](../run_bug010_echani.py)

## 1. Prérequis critiques vérifiés

- **Dons d'armure et d'arbre** : `6` (`ARMOUR_PROF_MEDIUM`), `300/301` (Échani II) ou `300/301/302` (Échani III), `284/285/286` (Armure Tactique III en passage 2).
- **Échani comme arbre actif** : sur la sauvegarde source `000007 - Game6`, le don `297` (`MOD_GAMORREAN_1`) était présent et `SWVarTable.ByteArray[22]` valait `1` (Gamorréen). Retirer les arbres concurrents (`245..256`, `281..289`, `297..299`, `303..314`, `113..115`) et réinitialiser `SWVarTable.ByteArray[22] = 0` a été indispensable pour activer Techniques Échanis.
  - *Témoin de contrôle* : avec `SWVarTable.ByteArray[22] = 1` (Gamorréen actif), Échani III n'ajoute aucun bonus (`DEF 28 → 28` sur P1, `31 → 31` sur P2).
- **Armures intermédiaires testées** (aucune autre pièce d'équipement équipée) :
  - `a_medium_07` — *Maille en fibre verpine* (`baseitem=40`, `baseac=7`, propriété CA `+2` → **CA 9**, `dexbonus=5` → **DEX max +5**).
  - `a_medium_08` — *Armure lourde krath* (`baseitem=41`, `baseac=8`, propriété CA `+2` → **CA 10**, `dexbonus=4` → **DEX max +4**).

## 2. Résultats mesurés (8/8 variantes, 5 attaques vérifiées par lot)

| Lot | P | Armure (`resref`, base) | Échani | Armure Tact. III | DEX affichée (fiche) | DÉF fiche | DÉF journal | Δ (E3−E2) | Décomposition de la défense (`combat_log.txt`) |
|---|---|---|---|---|---:|---:|---:|---:|---|
| `p1_m07_e2` | P1 | `a_medium_07` (40) | II | Non | `34 (+5)` | 28 | **28** | — | `10 + arm 7 + DEX 5 + cl 4 + dons/eff 2` |
| `p1_m07_e3` | P1 | `a_medium_07` (40) | III | Non | `37 (+5)` | 36 | **36** | **+8** | `10 + arm 7 + DEX 5 + cl 4 + dons/eff 10` |
| `p1_m08_e2` | P1 | `a_medium_08` (41) | II | Non | `34 (+4)` | 28 | **28** | — | `10 + arm 8 + DEX 4 + cl 4 + dons/eff 2` |
| `p1_m08_e3` | P1 | `a_medium_08` (41) | III | Non | `37 (+4)` | 36 | **36** | **+8** | `10 + arm 8 + DEX 4 + cl 4 + dons/eff 10` |
| `p2_m07_e2` | P2 | `a_medium_07` (40) | II | Oui (+3) | `34 (+5)` | 31 | **31** | — | `10 + arm 7 + DEX 5 + cl 4 + dons/eff 5` |
| `p2_m07_e3` | P2 | `a_medium_07` (40) | III | Oui (+3) | `37 (+5)` | 36 | **36** | **+5** | `10 + arm 7 + DEX 5 + cl 4 + dons/eff 10` |
| `p2_m08_e2` | P2 | `a_medium_08` (41) | II | Oui (+3) | `34 (+4)` | 31 | **31** | — | `10 + arm 8 + DEX 4 + cl 4 + dons/eff 5` |
| `p2_m08_e3` | P2 | `a_medium_08` (41) | III | Oui (+3) | `37 (+4)` | 36 | **36** | **+5** | `10 + arm 8 + DEX 4 + cl 4 + dons/eff 10` |

### Exemples de jets relevés (`combat_log.txt`)
- `p1_m07_e2` : `Miss : 14 contre une défense de 28`
- `p1_m07_e3` : `Miss : 11 contre une défense de 36` (`defs=[35, 36]` observé pendant le tick de rafraîchissement initial)
- `p1_m08_e2` : `Miss : 10 contre une défense de 28`
- `p1_m08_e3` : `Miss : 17 contre une défense de 36`
- `p2_m07_e2` : `Hit : 28 contre une défense de 31` (`Coup au but automatique !`)
- `p2_m07_e3` : `Miss : 20 contre une défense de 36`
- `p2_m08_e2` : `Miss : 14 contre une défense de 31`
- `p2_m08_e3` : `Miss : 27 contre une défense de 36`

### Témoins `feedback_log.txt` (Armure Tactique III)
- `p1_m07_e3` (sans Armure Tactique III) : `Ilmiane résiste à 2 points de dégâts`
- `p2_m07_e3` (avec Armure Tactique III) : `Ilmiane résiste à 5 points de dégâts`

## 3. Interprétation technique

1. **Techniques Échanis III applique bien la compensation DEX** : le passage II → III augmente la **DÉFENSE totale** de `28 → 36` (**+8**) en passant par `modificateur de dons et d'effets` (`2 → 10`).
2. **La ligne DEX de la feuille reste visuellement plafonnée** (`+5` pour base 40, `+4` pour base 41, affichés en orange/rouge), bien que la `DÉFENSE` totale intègre la compensation.
3. **Le plafond moteur natif à `+10` sur `modificateur de dons et d'effets` explique l'égalité entre les deux armures** :
   - Échani III accorde aussi **`+3` DEX** (`34 → 37`, modificateur **`+13`**).
   - La propriété CA `+2` des deux armures (`a_medium_07` et `a_medium_08`) s'additionne dans le même poste `modificateur de dons et d'effets` que la compensation Échani III et Armure Tactique III (`+3`).
   - En P1 sur `a_medium_07` : `2 (armure) + 8 (13 − 5) = 10` → **`36` exact**.
   - En P1 sur `a_medium_08` : `2 (armure) + 9 (13 − 4) = 11` demandé → **écrêté à `10` → `36`**.
   - En P2 sur les deux armures : `2 + 3 + (8 ou 9) = 13 ou 14` demandé → **écrêté à `10` → `36`** (gain effectif **+5** au lieu de `+8`/`+9`).

## 4. Propreté de l'environnement

- `swkotor2.exe` fermé proprement (`window: null`).
- `000099 - TEST_AUTO` réinitialisé depuis `000007 - Game6` (`--solo`).
- Sauvegardes `000000..000008` intactes.
- Artefacts bruts temporaires dans `%TEMP%\kotor2_bug010\` (JSON, logs, captures `*_equip.png` et `*_sheet.png`).
