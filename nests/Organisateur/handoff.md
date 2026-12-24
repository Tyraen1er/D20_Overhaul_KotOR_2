# Handoff — Décision « Pas touche au binaire » + TODO redesign poussé sur main

- **Décision d'architecture actée (24/12/2026)** : **pas touche au binaire** — le gameplay du mod reste 100 % portable (`.2da`, objets, NWScript). Règle inscrite dans `nests/Organisateur/intent.md`. `_binaries/` reste ignoré par Git (`.gitignore`).
- **Worktree `.git/k2d20-release-1.3.7` supprimé** : les correctifs en attente (BUG-010 redesign *Techniques Echanis III*, BUG-011a *Ambidextrie* par main) seront regroupés sur `main` avec la refonte portable des critiques dans le même futur tag.
- **TODO complet rédigé dans `nests/Organisateur/plan.md`** pour reprise par l'environnement de test LLM local :
  1. Redesign *Techniques Echanis III* (BUG-010, cap `+10` Dodge) et redesign *Ataru 261* (`Equilibrage` D1).
  2. Correctifs à intégrer sur `main` : BUG-011a (*Ambidextrie* `ATTACK_BONUS_ONHAND`/`OFFHAND`), plus report sur `main` des hotfixes `1.3.2` (Visas `003EBO`) et `1.3.6` (`ov_scan_use_en.ncs`).
  3. Finalisation/tests en jeu de la refonte portable des critiques, passe éditoriale FR/EN (`CRIT-1`/`CRIT-2`), migration sauvegarde `Utilitaire`, puis packaging `Distribution` et tag final.
- **Git** : tout l'état courant de `main` (incluant le prototype portable des critiques, l'audit multi-OS `Patch-Binaire`, le registre `bugs.md` et ce TODO) commité et poussé sur `origin/main` pour synchroniser l'environnement de test.
