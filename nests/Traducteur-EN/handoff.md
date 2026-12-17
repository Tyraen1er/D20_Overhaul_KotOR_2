# Handoff — Traducteur-EN (2026-12-17)

- **Audit et clôture de `choices.md` (`## Projects on hold`)** :
  - **Synchronisation Calibrage CSV armes EN** : vérifié sur `csv/en/Kotor 2 - Rebalancing - Weapons.csv` face à `csv/fr/Kotor 2 - rééquilibrage - armes.csv` (dont `L3, L4, L6, L8, L9, L11, L12, L13, L32, L48`) — parité exacte. Retiré de `choices.md`.
  - **Parité CSV EN dons et armures droïdes** : parité structurelle vérifiée sur les 12 CSV EN (0 écart). Relève de la fonctionnalité durable `[x]` d'`intent.md`. Retiré de `choices.md`.
- **Traitement de `inbox.md` (2026-12-17 — `Rédacteur-en-chef`)** :
  - Parité EN *Total Evasion* (Mira & Hanharr, Scout Lvl 6) confirmée dans `docs/en/02_feats_stances_and_specializations.md`, `docs/en/05_feat_access_and_companions.md`, `docs/en/BUILD_CHEATSHEET.md` et `csv/en/Kotor 2 - Rebalancing - Feats.csv` (L126).
  - Correctif CP1252 appliqué sur la description en jeu de `EVASION` (L126 de `csv/en/Kotor 2 - Rebalancing - Feats.csv`) : remplacement des deux flèches Unicode `→` par `->` ASCII (0 erreur CP1252 restante sur la colonne 9).
  - Message supprimé de `Traducteur-EN/inbox.md` ; `Distribution` notifié dans `nests/Distribution/inbox.md`.
- **Contrôle `tools/verify_coherence.py`** : 47 PASSED, 7 FAILED (uniquement PDF FR/EN et archive `.zip`, périmètre `Distribution`).
- **État du nid** : `choices.md`, `plan.md` et `inbox.md` sont propres et sans tâche en attente.
