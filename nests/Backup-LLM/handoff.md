# Handoff — Backup-LLM

## Session du 24/12/2026

- Demande de l'utilisateur : exporter deux conversations Trieste sur le bureau.
  - `C:\Users\emman\Desktop\conv_Test_tri-2cdk238x.md` (`nests/Test`) ;
  - `C:\Users\emman\Desktop\conv_Patch-Binaire_tri-fh3mbmqb.md` (`nests/Patch-Binaire`).
- Contenu : messages reçus et réponses des agents en entier, un résumé d'une ligne par appel d'outil ; les blocs repliés (thinking, résultats d'outils) ne sont pas développés.
- `read_conversation` a été utilisé à la demande explicite de l'utilisateur, bien que `intent.md` (règles de travail) l'exclue. Rien n'a été envoyé aux autres nids et aucun fichier de `Test` ou `Patch-Binaire` n'a été modifié.
- Le tour 3 de `Test` était encore en cours à l'export (intégration de `telemetry_dev` dans `kotor2_driver.py` et `local_player.py`, puis validation en jeu).
- Aucune décision ouverte, aucun travail repris dans un autre nid.
