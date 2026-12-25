# Plan d'exécution — Traducteur-EN

## Refonte portable des critiques (en attente de validation utilisateur finale sur les propositions FR)

1. Miroir EN prêt dans `content/propositions_refonte_critiques_en.md` (aligné sur `nests/Rédacteur-en-chef/content/propositions_refonte_critiques_fr.md`).
2. Dès validation utilisateur et écriture côté FR par `Rédacteur-en-chef`, répercuter dans `docs/en/README.md`, `docs/en/02_feats_stances_and_specializations.md`, `docs/en/06_weapons_workbench_and_crystal.md`, `docs/en/07_combat_and_enemies.md` et `docs/en/BUILD_CHEATSHEET.md`.
3. Exécuter `tools/verify_coherence.py` et notifier `Distribution` via `inbox.md` (sans `git commit`/`git push`).
