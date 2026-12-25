# Rapport de campagne en jeu — Refonte portable des critiques (`2026-12-25`)

- **Verdict global** : **PASS AVEC ANOMALIE MOTEUR MAJEURE** (l'architecture portable `OnAttacked → OnDamaged`, les marqueurs `70..354`, la migration Utilitaire, le montage/retrait établi, l'attribution `GetLastWeaponUsed`, les verdicts FR et la supervision Basalt + Mistral 5 Nano fonctionnent de bout en bout, **mais** `GetTotalDamageDealt()` dans `swkotor2.exe` double-compte le dé d'arme de base sur **64/64** critiques confirmés, et deux détails cosmétiques/libellés sont à arbitrer).
- **Environnement** : Steam Aspyr FR (`1024x768`), `swkotor2.exe` `combat_log_all` + `telemetry_dev` v2 (SHA-256 `23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E`), `override/itempropdef.2da` (355 lignes, marqueurs `70..354`), `baseitems.2da` (`critthreat=0`), scripts `.ncs` déployés. Basalt `Mistral-5-Nano-Preview MXFP4` (`:8080`, `resident-budget-gib: 33`), `kotor2-driver` v2.0 (`:8081`).
- **Sécurité sauvegardes** : tous les scénarios ont été exécutés exclusivement sur le clone jetable `000099 - TEST_AUTO` (réinitialisé proprement en fin de campagne via `prepare_save.py clone avant-combat --solo`). Les sauvegardes personnelles `000000..000008` n'ont pas été modifiées et aucun dossier `_backups_d20_overhaul` n'a été créé dans `cloudsaves\50430446\`.

---

## 1. Anomalie majeure découverte — Double comptage du dé d'arme par `GetTotalDamageDealt()`

Sur **64/64 critiques confirmés consécutifs** (toutes armes, toutes formes de sabre, mêlée, distance, ambidextrie, *Déluge*, *Attaque en puissance*, mains nues avec et sans gants, avant et après retrait à l'établi), la vague secondaire infligée par `Ov_ResolveWeaponCritical` vérifie **sans exception** :

$$\text{dégâts\_acide} = (\text{mult} - 1) \times (\text{dégâts\_totaux\_coup} + \text{dé\_arme\_de\_base}) + \text{Critiques\_massifs}$$

- **26/26 critiques sans Critiques massifs** donnent un résidu `acide − (mult − 1) × (base + dé_arme)` **strictement égal à `0`** :
  - `wb_removed` (`ov1m_055`, post-retrait, `×2`) : `(24+11=35)`, `(18+5=23)`, `(17+4=21)` → résidus `[0, 0, 0]`.
  - `4c_dw` main droite (`w_melee_05+keen`, `×2`) : `(11+2=13)`, `(11+2=13)`, `(11+2=13)` → résidus `[0, 0, 0]`.
  - `4c_flurry` main droite (`w_melee_05+keen`, `×2`) : `(11+2=13)`, `(14+5=19)`, `(11+2=13)`, `(14+5=19)`, `(10+1=11)` → résidus `[0, 0, 0, 0, 0]`.
  - `4c_pa` (`w_melee_05+keen`, `×2`) : `(14+5=19)`, `(23+2=25)`, `(27+6=33)`, `(22+1=23)`, `(24+3=27)`, `(25+4=29)` → résidus `[0, 0, 0, 0, 0, 0]`.
  - `4d_bare` (mains nues, `×2`) : `(13+2=15)`, `(32+5=37)`, `(14+1=15)`, `(17+4=21)` → résidus `[0, 0, 0, 0]`.
  - `4d_gloves` (`a_gloves_01`, `×2`) : `(15+2=17)`, `(14+1=15)`, `(14+1=15)`, `(15+4=19)`, `(17+3=20)`, `(17+3=20)` → résidus `[0, 0, 0, 0, 0, 0]`.
- **Confirmation sous `Shien ×3` (`4b_shien`, `mult − 1 = 2`, cristal `170` = `+2d6`)** : le terme supplémentaire double lui aussi (`2 × (base + dé_arme) + 2d6`), donnant des résidus `[11, 7, 8, 4, 7]` (moy. `7,4` dans `[2..12]`).
- **Preuve du libellé FR du type `16`** : dans `combat_log.txt` FR, `DAMAGE_TYPE_ACID = 16` s'affiche **`acide`** (`Ilmiane inflige Fantassin d'assaut Sith points de dégâts à 31 (31 - acide)`) et non *Inarrêtable* (`Unstoppable`).
- **Recommandation pour `Mod-Moteur`** : corriger la base transmise par `Ov_OnDamageHook` (soustraire le montant renvoyé par `GetDamageDealtByType(...)` du premier type d'arme s'il est doublé, ou auditer `GetTotalDamageDealt()` dans `swkotor2.exe` via `Patch-Binaire` — noter qu'en `4a_low` l'impact réel en PV est bien égal au total journalisé `387 + 93 = 480 == 595 − 115`, donc seule la valeur lue par `GetTotalDamageDealt()` dans NWScript est surévaluée).

---

## 2. Synthèse chiffrée de tous les lots en jeu (13 lots + grenades)

| Lot | Configuration (module) | Att. | Touches | `20` nat. | Crit. natifs | `Critique !` | `Critique échoué.` | Vagues acide | Résidus `acide − (mult−1)(base+dé)` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `wb_mounted` | `ov1m_055` + `u_m_cell_04` (`316`) + `u_m_edge_01` (`301`) (`103per`) | 24 | 23 | 1 | 0 | 5 | 0 | 5 | `[5, 4, 7, 6, 4]` (`∈ [2..8]`, moy. `5,2`) |
| `wb_removed` | `ov1m_055` après retrait des 2 slots à l'établi (`103per`) | 12 | 11 | 0 | 0 | 3 | 0 | 3 | `[0, 0, 0]` |
| `4a_low` | `w_blaste_03+keen` (`78`, `+1d8`), Déf. `14` (`005ebo`) | 24 | 23 | 2 | 0 | 4 | 1 | 4 | `[3, 3, 1, 6]` (`∈ [1..8]`) |
| `4a_natac` | `w_blaste_03+keen`, Déf. `32` (`NaturalAC=18`, `Dex=10`) | 60 | 17 | 3 | 0 | 6 | 0 | 6 | `[8, 5, 1, 7, 1, 3]` (`∈ [1..8]`) |
| `4a_dexac` | `w_blaste_03+keen`, Déf. `30` (`NaturalAC=0`, `Dex=42`) | 49 | 17 | 2 | 0 | 3 | 5 | 3 | `[2, 5, 2]` (`∈ [1..8]`) |
| `4b_shien` | `g_w_lghtsbr01` (`170`, `+2d6`) + **Shien `262`** (`×3`) | 18 | 17 | 0 | 0 | 5 | 1 | 5 | `[11, 7, 8, 4, 7]` (`∈ [2..12]`, moy. `7,4`) |
| `4b_ataru` | `g_w_lghtsbr01` + **Ataru `261`** | 34 | 32 | 1 | **1** | **0** | **0** | **0** | — (exclusion `!bNativeAtaru`) |
| `4b_juyo` | `g_w_lghtsbr01` + **Juyo `264`** (`2` att./rd), Déf. `28` (`NatAC=14`) | 30 | 21 | 4 | 0 | 10 | 0 | 10 | `[6, 4, 5, 11, 8, 5, 7, 6, 10, 7]` (moy. `6,9`) |
| `4c_dw` | D: `w_melee_05+keen` (`0` MC) / G: `w_melee_11+keen+2d10` (`83`) | 33 | 30 | 1 | 0 | 6 | 0 | 6 | D: `[0, 0, 0]` · G: `[15, 14, 15]` (`∈ [2..20]`) |
| `4c_flurry` | Idem + **Science du déluge de coups** (`3` att./rd ×11) | 35 | 30 | 1 | 0 | 6 | 0 | 6 | D: `[0, 0, 0, 0, 0]` · G: `[7]` (`∈ [2..20]`) |
| `4c_pa` | `w_melee_05+keen` + **Maîtrise attaque en puissance**, Déf. `27` | 32 | 21 | 2 | 0 | 6 | 2 | 6 | `[0, 0, 0, 0, 0, 0]` |
| `4d_bare` | Mains nues **sans gants** + Maîtrise coup critique + Duel III | 23 | 23 | 1 | **2** | 4 | 0 | 4 | `[0, 0*, 0, 0]` (*`11:14:00` : `37−32=5=dé`) |
| `4d_gloves` | Mains nues **avec gants `a_gloves_01`** + Maîtrise coup critique | 21 | 20 | 1 | **0** | 6 | 0 | 6 | `[0, 0, 0, 0, 0, 0]` |
| `4c_gren` | 2× Grenade à fragmentation (`g_w_fraggren01`, touche `3`) | — | — | — | 0 | **0** | **0** | **0** | — (0 faux positif scripté/AoE) |

---

## 3. Vérification détaillée des 5 points de `nests/Mod-Moteur/plan.md`

### Point 1 — Appariement `OnAttacked → OnDamaged`, familles d'armes, anti-réentrance et mains nues / gants
- **Appariement & anti-réentrance** : **64/64** `[D20-Overhaul] Critique !` sont exactement associés à **64** vagues d'acide ; **9/9** `[D20-Overhaul] Critique échoué.` produisent **0** vague d'acide ; **0** critique récursif n'est déclenché par les vagues `OV_BOOL_DAMAGE_FROM_HOOK`.
- **Ambidextrie & `Déluge` (`GetLastWeaponUsed`)** : dans `4c_dw` et `4c_flurry` (`11` rounds à `3` frappes/round + `1` round à `2` frappes), les **8/8** critiques de la main droite (`w_melee_05`, `0` MC) donnent exactement un résidu `0`, tandis que les **4/4** critiques de la main gauche (`w_melee_11`, marqueur `83` `+2d10`) donnent `[15, 14, 15, 7]` (`∈ [2..20]`). Les rounds multi-frappes (`11:10:54` sous Juyo : `18→33` et `16→27` dans la même seconde) résolvent bien plusieurs frappes distinctes sans avaler la seconde attaque.
- **Dégâts scriptés secondaires (grenades)** : 2 grenades à fragmentation lancées via `3` infligent des dégâts AoE (`10 tranchants` sur plusieurs cibles après jets de Réflexes DD `19`) avec **`feedback_log.txt` strictement vide (`0` critique)**.
- **Mains nues sans gants (`4d_bare`) vs avec gants (`4d_gloves`)** :
  - Sans gants + *Maîtrise du coup critique* : **coexistence confirmée** (`2` critiques natifs `17–20` + `4` critiques portables). À `[11:14:00]` (`20` naturel), un même coup cumule le critique natif (`x2 = 32 = 5 tranchants + 18 Force + 8 bonus + 1 divers`) et la vague acide du mod (`37 = 32 + 5`), soit **`69` dégâts au total (~×4,3)**.
  - Avec `a_gloves_01` + *Maîtrise du coup critique* : **`0` critique natif** sur `21` attaques, y compris sur le `20` naturel à `[11:16:16]` (`12 = 1 tranchants + 9 Force + 1 bonus + 1 divers`, sans jet de confirmation natif), tandis que les critiques portables restent pleinement actifs (`6` confirmés).
- **Manœuvres actives (*Attaque en puissance* / *Décharge d'énergie*)** : en `4c_pa` (*Maîtrise de l'attaque en puissance*, bonus plat `+12` observé dans `Décomposition des dégâts`), `0` critique natif, multiplicateur scripté maintenu à `×2` (le `+1` natif par rang n'est pas lu par le script) et le bonus plat est inclus dans la vague acide (`23→25`, `27→33`, `25→29`).

### Point 2 — Ataru (`261`)
- `CurrentForm=261` est actif dès le chargement (`4b_ataru`). Sur `34` attaques (`32` touches), **`0` message `[D20-Overhaul]`** et **`0` vague acide** : l'exclusion `!bNativeAtaru` fonctionne à 100 %.
- Le `20` naturel (`[11:10:13]`) déclenche bien la menace native Aspyr issue de `21 − 1 = 20` :
  ```text
  [11:10:13] [CRIT] Décomposition du critique possible : jet de 20 contre un résultat requis de 20 - 20, critique possible : succès avec une attaque de 30 contre une défense de 14.
  [11:10:13] [CRIT] Décomposition des dégâts : Critique : x2, pour un total de36 = 12 - énergie + modificateur de Force : 24
  ```
- Le malus de défense natif `-2` d'Ataru est confirmé dans `combat_log.txt` (cumulé à `-5` sous *Coup critique* → `-7`). L'arbitrage D1 (`Équilibrage`) reste donc requis.

### Point 3 — Confirmation `TouchAttackRanged` / `TouchAttackMelee` face aux différentes CA & Juyo (`264`)
- **Distance (`TouchAttackRanged`, `w_blaste_03+keen`)** :
  - `4a_low` (Défense `14 = 10 + 4`, bonus d'attaque `+18/+21`) : `4/5 = 80,0 %` (1 échec probable sur `1` naturel au jet de contact, `10:57:23` → `10:57:24`).
  - `4a_natac` (Défense `32 = 10 + 4 + 18` armure naturelle, `Dex=10`, touches normales `17/60 = 28 %`) : **`6/6 = 100,0 %` confirmés**. `TouchAttackRanged` **ignore l'armure naturelle**.
  - `4a_dexac` (Défense `30 = 10 + 4 + 16` Dextérité, `NaturalAC=0`, touches normales `17/49 = 35 %`) : **`3/8 = 37,5 %` confirmés**, `5` échecs. `TouchAttackRanged` **applique pleinement le bonus de Dextérité**.
- **Mêlée (`TouchAttackMelee`, `4b_juyo`)** : Défense `28 = 10 + 4 + 14` armure naturelle → **`10/10 = 100,0 %` confirmés**, confirmant que `TouchAttackMelee` ignore lui aussi l'armure naturelle. Juyo (`264`) applique bien son attaque supplémentaire (`2` frappes/round) et son malus `-4` CA (`-9` cumulé avec *Coup critique* `-5`).

### Point 4 — Migration Utilitaire (`massive_criticals.py`) & Établi `103per` (`ov1m_055` 1M, même coût sur 2 slots)
- **Diagnostic et migration `000007 - Game6` (sur copie `%TEMP%\kotor2_mig_test\000099 - TEST_AUTO`)** :
  - Diagnostic lecture seule (`migrate_massive_criticals.py`) : détecte exactement les 3 entrées `PropertyName=49` (`inventory.res/ItemList[62]` `u_r_firi_01` ×2 `CostValue=6`, `[63]` `u_r_firi_03` ×1 `CostValue=14`, `[71]` `u_m_edge_01` ×2 `CostValue=6`), sans modifier `SAVEGAME.sav`.
  - Application (`apply=True` avec règle tirée de `mods/overhaul/critical_migration.json`) : réécriture binaire en place de **6 octets exactement** (`49→271`, `49→279`, `49→301`), backup créé dans `%TEMP%\kotor2_mig_test\_backups_d20_overhaul\`. Deuxième passage idempotent (`0` item, `0` changement, `backup=None`).
  - Test synthétique d'arme équipée dans `Mod_PlayerList[0]` (`w_melee_05`, `PropUpgrade=2` / `UpgradeSlot2=164` et `PropUpgrade=3` / `UpgradeSlot3=194`) : détecté proprement avec les métadonnées des emplacements.
- **Établi `103per` (`ov1m_055`, variante 1M `VIBRO-ÉPÉE (1M)`)** :
  - La ligne native reste `Chances de coup critique : 21-20,x2` sans et avec `u_m_edge_03` (`Acéré`) monté ; la description mod affiche `Critique du mod : 20 ×2 (19–20 avec Acéré)`.
  - **Montage simultané de 2 emplacements de même coût (`cost=6 = +1d4`)** : `u_m_cell_04` (`316`, `+1d4` + `+1` sonique) en slot Cellule + `u_m_edge_01` (`301`, `+1d4`) en slot Tranchant → `5/5` critiques donnent `résidu = [5, 4, 7, 6, 4]` (moy. `5,2` dans `[2..8]`, valeurs `5, 6, 7 > 4` prouvant le cumul des deux marqueurs de même coût).
  - **Retrait sur la même instance en jeu (`AUCUN` sur les 2 slots + `ASSEMBLER`)** : `3/3` critiques retombent à `résidu = [0, 0, 0]`.
- **2 anomalies cosmétiques relevées à l'établi** :
  1. Sur `ov1m_055`, la ligne `Raffinement Gamorréen II` apparaît en double sous `Dons requis :`.
  2. Les descriptions FR (`DescIdentified`) de `u_m_cell_04` et `u_m_edge_03` affichent des glyphes carrés (`■`, vraisemblablement des caractères `\r` en fin de ligne) sous Aspyr.

### Point 5 — Messages FR, concordance UI & supervision Basalt + Mistral 5 Nano
- **`4a_low` bilan PV exact** : `23` touches (`387`) + `4` vagues acide (`93`) = **`480` == `595 − 115`** (`écart = 0`).
- **Sous-onglets `MESSAGES` en jeu (`4c_pa`)** : `ui_tab_feedback.png` affiche exactement les **6** `[D20-Overhaul] Critique !` et **2** `[D20-Overhaul] Critique échoué.` en français accentué propre, concordant 1:1 avec `feedback_log.txt` et `combat_log.txt`.
- **Basalt Vision (`:8080`, appels séquentiels `slots=1`)** :
  - `ui_tab_feedback.png` (`44,62 s`) : lit les 6 `Critique !`, `Critique échoué.` et l'amorce du 8e message (tronqué par `max_tokens=220`).
  - `ui_tab_combat.png` (`37,58 s`) : résume fidèlement `24 contre 16 = 10 tranchants` et `14 contre 16 = 0`.
- **Boucle autonome `local_player.py` (2 tours, `173,08 s`)** : Tour 1 (`VISION`) déclenche `combat_rounds(rounds=2, key='1')` (`+38` lignes `combat_log`, `+2` lignes `feedback_log`) ; Tour 2 (`TEXT`, `46,79 s`) lit les verdicts `[D20-Overhaul] Critique !` (`15:21:19`, `15:21:22`) et conclut `done` `PASS` sans appel image.

---

## 4. Note sur `combat_log_all` et `validate_phase05.bat`
- `combat_log_all` préfixe **`[CRIT]`** sur toute ligne contenant la sous-chaîne « critique » (ex. `Coup critique utilise.` même sans critique confirmé) ; les parsers doivent donc s'appuyer sur `Décomposition du critique possible` / `Critique : x` et `feedback_log.txt`.
- `validate_phase05.bat` ayant démarré le jeu, fait courir le personnage brièvement puis quitté automatiquement : c'était exactement le déroulement nominal attendu (`PASS`) du smoke-test de la Phase 0.5.

---

## 5. Re-validation ciblée après correctifs (`2026-12-25` après-midi)

- **Verdict après correctifs** : **PASS** (`Ov_GetRealDamageDealt()` et les 2 correctifs cosmétiques d'établi sont intégralement validés en jeu ; seul le libellé FR affiché dans `combat_log.txt` pour `DAMAGE_TYPE_UNIVERSAL (8)` reste **`acide`** au lieu de `contondants`).
- **Empreintes `.ncs` vérifiées dans `override\`** : `k_def_damage01.ncs` (`AB71D5E88562FC32...`) et `k_hen_damage01.ncs` (`B661ACC644405DD1...`) identiques octet pour octet à `mods/overhaul/Override/`.

### 5.1 Vérification exacte de `Ov_GetRealDamageDealt()` (`20/20` vagues conformes)

| Lot | Configuration | `Critique !` | `Critique échoué.` | Vagues | Résidus `vague − (mult−1) × base_réelle` | Perte PV |
|---|---|---:|---:|---:|---|---|
| `reval_nomc` | `w_melee_05+keen` (`0` MC, `×2`) | 5 | 1 | 5 | **`[0, 0, 0, 0, 0]`** (`18→18`, `13→13`, `15→15`, `18→18`, `15→15`) | *(2 cibles)* |
| `reval_blaster` | `w_blaste_03+keen` (`+1d8` MC, `×2`) | 5 | 0 | 5 | **`[7, 3, 6, 4, 4]`** (`∈ [1..8]`, moy. `4,8`) | **`422 == 422`** (`écart = 0`) |
| `reval_shien` | `g_w_lghtsbr01` (`+2d6` MC, **`Shien ×3`**) | 4 | 0 | 4 | **`[12, 2, 12, 8]`** (`∈ [2..12]`, bornes `2` et `12` atteintes) | *(1 pause transitoire)* |
| `reval_dw_flurry` | D: `w_melee_05+keen` (`0` MC) / G: `w_melee_11+keen+2d10` (`Déluge`) | 6 | 0 | 6 | D: **`[0, 0, 0, 0, 0]`** (dont double-frappe `15:45:55` : `12→12`, `14→14`) · G: **`[11]`** (`∈ [2..20]`) | **`454 == 454`** (`écart = 0`) |

- **Constat libellé FR (`DAMAGE_TYPE_UNIVERSAL = 8`)** : sur les **20/20** vagues critiques mesurées (`reval_nomc`, `reval_blaster`, `reval_shien`, `reval_dw_flurry`), `combat_log.txt` FR affiche toujours **`acide`** (`points de dégâts à 18 (18 - acide)`) et non `contondants`. Le contournement RD/boucliers et la formule mathématique ne sont pas affectés.

### 5.2 Correctifs cosmétiques établi (`103per`, captures dans `%TEMP%\kotor2_crit_reval\`)
- **`reval_wb_upgrade.png` (`ov1m_055`)** : `Dons requis : Raffinement Gamorréen II` apparaît désormais **une seule fois** (doublon supprimé).
- **`reval_wb_cell.png` (`u_m_cell_04`), `reval_wb_edge_r2.png` (`u_m_edge_01`), `reval_wb_edge_r3.png` (`u_m_edge_03`)** : **0 glyphe carré `■` (`\r`)**, rendu FR propre.

*Note : les captures PNG et journaux bruts sont conservés hors dépôt dans `%TEMP%\kotor2_crit_campaign\` et `%TEMP%\kotor2_crit_reval\` afin de ne versionner aucun fichier lourd.*
