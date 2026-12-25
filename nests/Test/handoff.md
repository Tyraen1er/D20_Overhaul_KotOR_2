# Passation — Test (`2026-12-25`, fin de campagne Ataru C)

- **Statut** : Campagnes **BUG-010 (Techniques Échanis III)** (`PASS`) et **Ataru C** (`PASS` partiel) **TERMINÉES**.
- **Rapports** :
  - [`content/2026-12-25_bug010_echani3/rapport.md`](content/2026-12-25_bug010_echani3/rapport.md) (verdict posté dans `nests/Equilibrage/inbox.md`).
  - [`content/2026-12-25_ataru_c/rapport.md`](content/2026-12-25_ataru_c/rapport.md) (verdict posté dans `nests/Mod-Moteur/inbox.md` ; `nests/Test/inbox.md` vidé).
- **Résultats clés Ataru C** :
  - Axe 1 : `-5` absent au 1er tir adverse (pose après résolution), actif dès le tir suivant ; transfert `A ↔ B` à chaque tir.
  - Axe 2 : **`PASS`** (`Sith A` garde `-5` en attaquant `Atton` ; marque globale unique partagée entre 2 porteurs `Ilmiane` + `Atton`).
  - Axe 3 : retrait sabre main directrice **`PASS`** (`(forme/sabre)`, DEF `16 → 18`), durée `60 s` vérifiée en 1v1 isolé (`[18:43:45] → [18:44:51]`, ~6 s pause). Changement de forme UI non vérifié (save `000007` niv. 7 sans sélecteur HUD).
  - Traces mineures : `(par , 60s)` vide pour le PJ (`atton` affiché correctement).
- **Outils ajoutés** : [`content/run_bug010_echani.py`](content/run_bug010_echani.py), [`content/prepare_ataru_scenario.py`](content/prepare_ataru_scenario.py), [`content/run_ataru_c.py`](content/run_ataru_c.py).
- **État environnement** : `swkotor2.exe` fermé (`window: null`), `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`), `000000..000008` intactes, `:8081` actif (`:8080` arrêté), aucun `git commit`.
- **Suite** : changement de forme Ataru C en UI (save niv. 11+), `BUG-008`, `BUG-007` et reset `combat_log.txt`.
