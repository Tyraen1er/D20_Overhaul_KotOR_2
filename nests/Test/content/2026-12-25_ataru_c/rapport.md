# Rapport — Vérification en jeu : Ataru C (marque unique `-5`, transfert, expiration 60 s & retrait)

- **Date** : 2026-12-25
- **Demandeur** : `Mod-Moteur` (via `nests/Test/inbox.md`)
- **Verdict global** : **`PASS` partiel** (axes 1, 2, retrait sabre et durée 60 s validés ; changement de forme via UI non exécuté sur sauvegarde niv. 7, et absence de trace explicite d'expiration avant re-pose en 1v1 continu)
- **Candidat déployé et vérifié (`D:\SteamLibrary\...\Override\`)** :
  - `spells.2da` (`52 536 o`, `ba2570d59a40ab32`) : ligne `261` `FORM_SABER_IV_ATARU` masquée (`usertype=0`), ligne `300` `OV_FORM_SABER_IV_ATARU` active (`usertype=6`, `name=111615`, `icon=ifrm_saber04`).
  - `ov_ataru_use.ncs` (`43 850 o`, `bc2c04b9cab8391e`), `a_give_form.ncs` (`e80b8fe6e9bd2c8a`), `a_set_form.ncs` (`4b2ac6f6fa14a95b`), `c_pc_form.ncs` (`2ca58beb556fbbca`).
  - `k_def_attacked01.ncs` (`76bba15fb4fa37b3`), `k_def_damage01.ncs` (`911744b39b63458d`), `k_def_heartbt01.ncs` (`80ca95d4a25121ac`).
- **Scripts de test** : [`prepare_ataru_scenario.py`](../prepare_ataru_scenario.py) · [`run_ataru_c.py`](../run_ataru_c.py)
- **Scène** : `000099 - TEST_AUTO` (cloné depuis `000007 - Game6`, module `005EBO`), `Sith A` `(53.05, 48.16)` et `Sith B` `(55.55, 47.85)` armés de blasters `propbr02`, autres `sith_boarder` éloignés `(10, 10)` et désarmés. `Ilmiane` (`g_w_lghtsbr01`, `CurrentForm=300`, `KnownList0=[258, 259, 300]`).

## 1. Axe 1 — Ouverture porteur vs ouverture tireur

| Scénario | Observation | `-5` actif au 1er jet adverse ? |
|---|---|---|
| `s1_shooter_first` (tireur ouvre à `4,5 m`) | `[18:35:43]` : 1er tir de **Sith A** = `18 = jet 10 + base 7 + Arme de prédil. 1` (sans `-5`), suivi immédiatement de `[D20-Ataru] Marque -5 Atq posee sur sith_boarder (par , 60s)`. Dès `[18:35:46]`, `[18:35:49]`, `[18:35:52]`, `[18:35:55]`, `bonus d'effet : -5` s'applique au porteur de la marque. | **NON** (pose après résolution du 1er tir) |
| `s1_bearer_first` (porteur au contact) | Pendant l'initialisation/heartbeat, **Sith A** ouvre à `[18:35:13]` sans `-5`, puis chaque tir de A ou B transfère immédiatement la marque **A ↔ B** (`[18:35:16]` transfert → B, `[18:35:18]` **Sith B** a `-5` tandis que **Sith A** ne l'a pas). | **NON** sur le 1er tir ; **OUI** dès le tir suivant tant que la marque reste sur la cible |

- **Observation mineure (traces)** : `GetName` renvoie une chaîne vide pour le PJ (`(par , 60s)`), alors qu'il affiche correctement le nom pour le compagnon (`(par atton, 60s)`).

## 2. Axe 2 — Conservation sur allié et transfert A → B (1 puis 2 porteurs)

| Scénario | Preuves (`combat_log.txt` & `feedback_log.txt`) | Verdict |
|---|---|---|
| `s2_ally_1bearer` (`Ilmiane` porteur, `Atton` non-porteur) | `[18:36:42]` : `Sith B` attaque `Atton` **sans `-5`** (`15 = 7 + 7 + 1`). `[18:36:43]` : **`Sith A` attaque `Atton` AVEC `-5`** (`22 = jet 14 + base 7 + corps à corps sur attaque à distance 6 + bonus d'effet : -5`). | **`PASS`** |
| `s2_2bearers` (`Ilmiane` + `Atton` porteurs, `CurrentForm=300` + sabres) | `[18:37:06..13]` : alternance propre `transfert -> sith_boarder` + `posee sur sith_boarder (par atton / , 60s)`. À `[18:37:10]`, **seul `Sith B`** a `bonus d'effet : -5` (`Sith A` n'a pas `-5`). | **`PASS`** |

## 3. Axe 3 — Expiration à 60 s & retraits anticipés

| Scénario | Preuves (`combat_log.txt` & `feedback_log.txt`) | Verdict |
|---|---|---|
| `s3_expire_60s` (2 ennemis A & B) | En combat contre A et B, les deux tireurs échangent la marque toutes les 3 s (`transfert -> sith_boarder`), ce qui réinitialise en permanence le compteur de 60 s (aucune expiration observée en 78 s). | Attendu (ping-pong) |
| `s3_expire_60s` (1v1 isolé, `Sith B` éloigné/désarmé) | Pose à **`[18:43:45]`** ; **0** re-pose pendant `t=0..54 s` (`poses=1`) avec `bonus d'effet : -5` maintenu sur chaque tir (`[18:44:36]..[18:44:45]`). Nouvelle pose exactement à **`[18:44:51]`** (`66 s` muraux dont ~`6 s` en pause capture = **`~60 s` de jeu**). Aucune ligne `[D20-Ataru]` d'*expiration* émise car la nouvelle pose suit immédiatement la fin de l'`EffectDuration`. | **`PASS` (durée 60 s)** / trace d'expiration masquée en 1v1 continu |
| `s3_early_saber` (retrait sabre main directrice `u` → `(775, 412)` → `AUCUN` → `OK`) | Trace exacte : `[18:41:18] [D20-Ataru] Marque -5 Atq retiree de sith_boarder (forme/sabre)`. Le `-5` disparaît aussitôt sur `Sith B` et la défense d'`Ilmiane` remonte de `16` (`-2`) à **`18`** (`0`) à `[18:41:22]`. | **`PASS`** |
| `s3_early_form` (changement de forme via UI) | **Non exécuté en UI** : sur `000007 - Game6` (`Ilmiane` Jedi Gardien niv. 7), aucun sélecteur de forme utilisable en jeu malgré `CurrentForm=300` et `KnownList0=[258, 259, 300]`. Le chemin script `forme/sabre` est toutefois déjà confirmé par `s3_early_saber`. | **`NON VÉRIFIÉ EN UI`** (requiert save niv. 11+) |

## 4. Points à remonter à `Mod-Moteur`

1. **`(par , 60s)` vide pour le PJ** : remplacer `GetName(oBearer)` par un repli si vide (ex. `GetFirstPC()` → `"PJ"`).
2. **Expiration 60 s en 1v1 continu** : la durée est bien ~60 s sans refresh à chaque coup, mais en 1v1 continu la re-pose à `[18:44:51]` intervient sans trace explicite d'expiration préalable.
3. **Retrait au changement de forme (`s3_early_form`)** : à vérifier dès qu'une sauvegarde niv. 11+ avec formes débloquées en UI est fournie (hors `000007 - Game6` niv. 7).

## 5. État de l'environnement

- `swkotor2.exe` fermé proprement (`window: null`).
- `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`).
- Sauvegardes `000000..000008` intactes. Artefacts bruts dans `%TEMP%\kotor2_ataru_c\`.
