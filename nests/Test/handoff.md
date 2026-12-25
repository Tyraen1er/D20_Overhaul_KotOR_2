# Passation — Test (`2026-12-25`, fin de campagne BUG-010)

- **Statut** : Campagne **BUG-010 (Techniques Échanis III)** demandée par `Equilibrage` **TERMINÉE (`PASS` avec écrêtage `+10` prouvé)**.
- **Rapport** : [`content/2026-12-25_bug010_echani3/rapport.md`](content/2026-12-25_bug010_echani3/rapport.md) (verdict posté dans `nests/Equilibrage/inbox.md` ; `nests/Test/inbox.md` vidé).
- **Résultats clés (`8/8` variantes, `SWVarTable.ByteArray[22] = 0`, `DEX 34 -> 37 (+13)` sous Échani III)** :
  - **P1** (sans Armure Tactique III) : `a_medium_07` (base 40, CA 9 / DEX +5) **28 → 36 (+8)** (`dons/eff 2→10`) ; `a_medium_08` (base 41, CA 10 / DEX +4) **28 → 36 (+8)** (`dons/eff 2→10`, `2+9=11` écrêté à `10`).
  - **P2** (avec Armure Tactique III `+3 CA / +3 RD`) : `a_medium_07` **31 → 36 (+5)** (`dons/eff 5→10`) ; `a_medium_08` **31 → 36 (+5)** (`dons/eff 5→10`).
  - **Piège découvert** : sur `000007 - Game6`, `297` (`MOD_GAMORREAN_1`) était présent et `SWVarTable.ByteArray[22]` valait `1` (Gamorréen) ; un témoin avec `22=1` donnait `Δ=0`.
- **Nouvel outil** : [`content/run_bug010_echani.py`](content/run_bug010_echani.py).
- **État environnement** : `swkotor2.exe` fermé (`window: null`), `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`), `000000..000008` intactes, `:8081` actif (`:8080` arrêté), aucun `git commit`.
- **Suite** : éventuel arbitrage Ataru `D1`, `BUG-008`, `BUG-007` et reset `combat_log.txt`.
