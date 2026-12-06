## Open decisions

### D1 — Par quel travail manquant commencer ?

- Fait : quatre chantiers sont réalisables sans décision supplémentaire ; tout le reste attend l'utilisateur (5 tests en jeu, feu vert pour le packaging v1.2 et le commit). Constats et preuves : [`content/audit_inbox_2026-12-04.md`](content/audit_inbox_2026-12-04.md).
- Option A — `Mod-Moteur` : lire les boutons `[Voir détail]` depuis `### 4.4` de `csv/fr/textes_refonte_droides.md` (aujourd'hui ignoré par `load_droid_texts()`) et resynchroniser `dialog.tlk`. Conséquence : fige les textes FR et débloque les guides FR puis EN.
- Option B — `Utilitaire` : vérifier la compatibilité Respec / convertisseur avec `classes.2da`, `skills.2da` et `feat.2da` droïdes (étape 3 d'`Organisateur/plan.md`, jamais transmise). Conséquence : requise avant la v1.2, sans dépendance en aval.
- Option C — `Patch-Binaire` : répondre aux questions moteur 1 et 2 de `Mod-Moteur` (la 3 est tranchée par les tests en jeu). Conséquence : non bloquant, le correctif défensif est en place.
- Option D — `Traducteur-EN` : resynchroniser `content/textes_refonte_droides_en.md` sur la source FR (T3-M4 sobre, `### 4.0`, `### 4.4`, retrait de « Postpone »), puis préparer les entrées EN pour `Distribution`. Conséquence : sans cela, la v1.2 anglaise embarquerait des textes périmés ou français.
- Option E — autre priorité de l'utilisateur, ou ne rien engager.
- Suggestion : option A, puis D, puis B ; C en dernier.

### D2 — Faut-il mentionner `Backup-GLM` dans l'`intent.md` d'`Organisateur` ?

- Fait : `Organisateur` dénombre 8 nids opérationnels aux périmètres stricts et fixe les frontières clés ; `Backup-GLM` n'y figure pas, n'étant pas un aspect du projet mais un nid de secours.
- Option A — ajouter une ligne à ses frontières clés : « `Backup-GLM` remplace ponctuellement tout nid désactivé, selon les règles de son propre `intent.md` ». Conséquence : la règle se lit à la source et reste sous la coordination d'`Organisateur`.
- Option B — ne rien changer. Conséquence : `Backup-GLM` ne se découvre que dans son nid ; un agent d'`Organisateur` réactivé devra y penser.
- Suggestion : option A, une seule ligne.

## Projects on hold
