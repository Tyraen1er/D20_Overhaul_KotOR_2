# Handoff — Backup-GLM (sessions des 04 et 05/12/2026)

## Ce qui a été fait

- Ouverture du nid : `intent.md` (définition, une fonctionnalité durable, six règles de travail), `choices.md` ([D1], [D2]), `plan.md`, `documentation.md`.
- Audit des `inbox.md` des 9 autres nids, recoupé avec le code, le `dialog.tlk` construit, le déploiement Steam et `git status` : constats et preuves dans [`content/audit_inbox_2026-12-04.md`](content/audit_inbox_2026-12-04.md).
- À la demande de l'utilisateur, diagnostic d'un retour joueur (1.1.a, Gardien) dans le nid `Retours-Utilisateurs` : **BUG-004** (pouvoirs du niveau 1 jamais accordés à l'Exilé, cause confirmée) et **BUG-005** (blocage du level-up au niveau 12 par la forme Makashi, hypothèse à confirmer en jeu) inscrits dans son registre ; son `handoff.md` (périmé) réécrit, son `plan.md` et son `choices.md` ([D1], [D2]) mis à jour.
- 04/12 : information déposée dans les `inbox.md` de `Mod-Moteur`, `Equilibrage`, `Rédacteur-en-chef` et `Traducteur-EN` (sans demande de correction). `Distribution`, `Patch-Binaire` et `Organisateur` ne sont pas prévenus : rien ne les concerne encore.
- 05/12 : suggestion joueur (pouvoirs de Force en armure lourde) déposée dans l'inbox de `Retours-Utilisateurs` ; l'essentiel transmis à `Equilibrage` pour avis de pertinence, avec l'état actuel tiré de ses propres fichiers.
- `intent.md` : règle de travail ajoutée sur demande de l'utilisateur (toute mise à jour d'un fichier d'un autre nid est signalée dans l'inbox des nids concernés).
- Aucun fichier de code modifié.

## À retenir

- Règle moteur à connaître pour toute reprise : le personnage joueur ne reçoit jamais la ligne 1 de `classpowergain.2da` (aucun pouvoir à choisir au niveau 1) ; les compagnons, eux, la reçoivent. Les formes de sabre sont des pouvoirs (`spells.2da` #258–268) appris automatiquement aux niveaux 11 à 14, sans table dédiée.
- Écarts de l'audit des inbox toujours à combler : livrable EN de la Refonte Droïdes périmé, `placeables.2da` non signalé à `Distribution`, tâches `Utilitaire` et suivi git (I8) jamais transmises.

## En attente

- `Retours-Utilisateurs` : validation du diagnostic BUG-004 / BUG-005 et réponses à ses [D1] et [D2], avant tout envoi de demande de correction ; avis d'`Equilibrage` sur la suggestion « pouvoirs en armure lourde ».
- `Backup-GLM` : validation des règles de `intent.md` ; réponses à [D1] (par quoi commencer) et [D2] (mention dans `Organisateur`) ; accord pour combler les écarts de l'audit.
