# Rapport — Lot final sur `85eae85` : `Campagne 3` (*Critiques massifs* établi), `BUG-008` (*Tempête de Force*) & état résiduel

- **Date** : 2026-12-26
- **Build testé** : **`85eae85`** normal (`D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override\`, `k_def_damage01.ncs` `f62e51974611`, `k_hen_damage01.ncs` `308a811cfd36`, `k_sp1_generic.ncs` `b156ae9f63b1`).

## 1. Campagne 3 — *Critiques massifs* à l'établi (`103per`) : **`PASS`**

- Scène : `000099 - TEST_AUTO` (cloné depuis `000008 - Game7`, `103per`, `ov1m_055` *Vibro-épée (1M)* + `u_m_cell_04` / `u_m_edge_01` / `u_m_edge_03`).
- Observations vérifiées en jeu (`%TEMP%\kotor2_final_run\c3_*.png`) :
  - `ov1m_055` nue : `Dons requis : Raffinement Gamorréen II` (**0 doublon**, **0 glyphe `\r`**), `Chances de coup critique : 21-20,x2`, `Critique du mod : 20 ×2 (19–20 avec Acéré)`.
  - `u_m_cell_04` (*Cellule à décharge sonique*) : `Bonus aux dégâts (soniques) +1`, `Coups critiques plus importants +1d4` (propre).
  - `ov1m_055` avec `u_m_cell_04` montée : `DÉGÂTS +1, ATTAQUE SONIQUE`, `COUPS CRITIQUES PLUS IMPORTANTS: 1D4`, `Chances de coup critique : 21-20,x2`.
  - `u_m_edge_01` (*Tranchant dévaronien modéré*) : `Coups critiques plus importants +1d4` (propre).
  - Cycle montage + réouverture + retrait des deux pièces exécuté sans anomalie.
- *Rappel* : *Coup critique* poings nus (`last feat 8`, étourdissement `-4` AC) déjà validé `PASS` sur `85eae85` ([rapport D2/D3c](../2026-12-26_d2_d3c_camp3/rapport.md)).

## 2. Campagne 4 — `BUG-008` (*Tempête de Force* en zone) : **`PASS` partiel**

- Scène : `000099 - TEST_AUTO` (`005EBO`, `Ilmiane` `WIS=22 / CHA=22 / FP=100`, sorts `[43, 35, 25]`, `Sith A` et `Sith B` désarmés `600 PV`).
- Trace réelle (`combat_log.txt`, `[16:51:19]`) :
  ```text
  [16:51:19] Ilmiane utilise Tempête de Force. Points de Force dépensés : 50 (50 + 0 Corps de Force/Manoeuvre/Alignement)
  [16:51:19] [SAUV.] Sith AJet de Réflexes  : échec ! 23  (jet de 17 + base : 6) contre un DD de 24
  [16:51:19] Ilmiane inflige Sith A points de dégâts à 22 (22 - électrique)
  [16:51:19] [SAUV.] Sith BJet de Réflexes  : succès ! 26  (jet de 20 + base : 6) contre un DD de 24
  [16:51:19] Ilmiane inflige Sith B points de dégâts à 13 (13 - électrique)
  ```
- **Non couvert en jeu dans ce lot** : test sur cible portant une **résistance à la Force** (`SpellResistance` absent des `sith_boarder` de `005EBO`), repli sous armure et absorption par déflecteur. (Le chemin `ResistForce` reste couvert par les **33/33** scénarios NWScript compilés côté `Mod-Moteur`.)

## 3. Résiduels laissés honnêtement dans `nests/Test/inbox.md`

- **Ataru C (sélecteur HUD niv. 11+)** : boost niv. 12 testé sur `000099 - TEST_AUTO` (`CurrentForm=300`, `KnownList0=[258, 259, 300]`) ; le sélecteur HUD n'apparaît pas sur `005EBO` sans déblocage en progression histoire.
- **`BUG-008` (résistance à la Force / armure / déflecteur)** : *Tempête de Force* (zone + Réflexes + dégâts électriques + coût `50 PF`) est validée ; restent la résistance à la Force explicite, le repli sous armure et le déflecteur.
- **`BUG-007` (Console Tactique `T3-M4` & partie neuve)** : remise auto de `ov_dh_56` (`Interface Tactique Droïde`) déjà `PASS` ; restent l'exécution manuelle d'une capacité de la Console Tactique et la partie neuve.

## 4. État de l'environnement

- `swkotor2.exe` fermé proprement (`window: None`).
- `Override/` sur le build normal `85eae85`.
- `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`). Aucun `git commit`.
