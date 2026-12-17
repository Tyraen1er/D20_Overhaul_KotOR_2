# Handoff — Distribution

- Les trois scripts de distribution utilisent la nouvelle disposition de `dist/`. Les quatre PDF et l’installateur FR/EN ont été régénérés dans `dist/KotOR2_D20_Overhaul/`, puis archivés dans le ZIP courant `KotOR2_D20_Overhaul_v1.3.zip` (1 255 fichiers). Le ZIP est issu des artefacts de travail. [Procédure](documentation.md#chaîne-de-fabrication)
- `verify_overhaul.py` a validé 321 contrôles et `verify_coherence.py` en a validé 53, avec zéro échec. La comparaison entre le dossier et le ZIP porte sur chaque fichier livrable. Le candidat BUG-007 `KotOR2_D20_Overhaul_v1.3.1.zip` conserve son SHA-256 `520e611a01739c9969cdeee2cd3c92a2a5b1348e53e51da52907d5bca359bfc8`.
- `intent.md` est en lecture seule et cite encore `docs/*.pdf` et `installer/`. L’architecture validée figure dans la documentation du nid. L’essai en jeu de BUG-007 et la prochaine publication de contenu restent en réserve. [Projets en réserve](choices.md#projects-on-hold)
