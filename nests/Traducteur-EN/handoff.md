# Handoff — Traducteur-EN (2026-12-06 — Préparation v1.3 : Option A & suppression `[Mod D20-Overhaul]`)

- **Reformulation Option A sur les 9 lignées graduelles** :
  - `csv/en/Kotor 2 - Rebalancing - Force Powers.csv` : 9 lignes graduelles reformulées en format **Option A** (liste lisible par nom de pouvoir + note courte humaine `(Armor too heavy: ...)`, 100 % ASCII / CP1252).
  - `docs/en/04_force_powers.md` : point `5.`, encadré `Reminder (9 gradual lines)` et 9 lignes de tableau alignés en miroir exact de `docs/04_pouvoirs_de_la_force.md`.
- **Suppression complète de la balise `[Mod D20-Overhaul]`** :
  - `csv/en/` : **437 occurrences** retirées sur les 9 CSV concernés (`Armbands`, `Armor Items`, `Belts`, `Feats`, `Force Powers`, `Gloves`, `Headgear`, `Implants`, `Upgrades`).
  - `nests/Traducteur-EN/content/textes_refonte_droides_en.md` : **36 occurrences** retirées (`437 + 36 = 473`, parité exacte 1:1 avec FR ; `[Droid Ability | Cost: 1 charge]` conservé).
  - `nests/Traducteur-EN/content/droides_extra_tlk_en.md` : **18 occurrences** retirées (clés FR alignées sur `build_overhaul.py` + valeurs EN 100 % ASCII / CP1252).
  - `docs/en/03_armor_and_defenses.md` (L30) & `docs/en/06_weapons_workbench_and_crystal.md` (L17) : remplacé par `a summary block`.
- **Vérification automatisée OK** : 0 occurrence restante, parité 12/12 CSV `csv/fr/` ↔ `csv/en/`, 100 % CP1252 / ASCII sur tous les textes en jeu EN.
- `inbox.md` nettoyé et `Distribution` notifié via `nests/Distribution/inbox.md`.
