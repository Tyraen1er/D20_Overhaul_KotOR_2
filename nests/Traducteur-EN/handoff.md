# Handoff — Traducteur-EN (2026-12-25)

- **Traitement complet de `inbox.md` (2 messages de `Rédacteur-en-chef`, supprimés après traitement)** :
  1. **BUG-010 (`Echani Precision III` / `MOD_ECHANI_3`) — parité EN appliquée** :
     - `csv/en/Kotor 2 - Rebalancing - Feats.csv` (L462-464, `Description (mod)`) : compensation de la DEX bloquée par l'armure sous le plafond `+10` `'Feats and Effects'` + fin de lore alignée (`preserving the core of your reflexes`). Vérifié : 330 lignes, 9 colonnes, 0 erreur CP1252.
     - `docs/en/02_feats_stances_and_specializations.md` (L75) et `docs/en/BUILD_CHEATSHEET.md` (L66) mis à jour en parité stricte avec les guides FR.
     - `Distribution` notifié via `nests/Distribution/inbox.md`.
  2. **Refonte portable des critiques (message du 17/12) — miroir EN préparé** :
     - Les propositions FR (`nests/Rédacteur-en-chef/content/propositions_refonte_critiques_fr.md`) n'ayant pas encore été écrites dans `docs/*.md`, le miroir EN prêt-à-appliquer a été créé dans `nests/Traducteur-EN/content/propositions_refonte_critiques_en.md` (encadré arme EN CP1252 `Critical: <range>, x<mult>` + `Massive Criticals: +<dice>`, vague *Unstoppable*, *Unarmed* double-crit, feedback `[D20-Overhaul] Critical hit!` / `[D20-Overhaul] Critical confirmation failed.`).
     - Suivi conservé dans `plan.md` en attente du feu vert utilisateur / écriture FR.
- **Contrôle `tools/verify_coherence.py`** : exécuté après éditions BUG-010 (aucune régression sur les sources EN).
