# Handoff — Distribution

- La passe locale finale a régénéré sur `main` les quatre PDF, le dossier décompressé et `dist/KotOR2_D20_Overhaul_v1.3.zip` avec `build_installer.py -z`. Le CRC des 1 275 entrées passe. SHA-256 `a6142837332a6b068d628578bcb50d87152572c4a2534109583a264d671ad9e6`.
- Les quatre PDF contiennent les règles des critiques portables. L’Utilitaire recompilé, les scripts D2 et les 74 UTI hors CSV correspondent au build amont. Les libellés de Critiques massifs des 74 UTI ont été vérifiés en FR et EN en CP1252 strict. La table `itempropdef.2da` du ZIP correspond à celle du build.
- Les deux INI déclarent `ov_crit_msg.nss` et `ov_crit_fail.nss` en mode `Replace` dans `[CompileList]`. Leurs jetons `StrRef420` et `StrRef421` pointent vers les quatre messages FR/EN validés. [Chaîne de fabrication](documentation.md#chaîne-de-fabrication)
- `verify_overhaul.py` a validé 346 contrôles et `verify_coherence.py` en a validé 53, avec zéro échec. Le contrôle Ambidextérité EN qui bloquait D3 passe sur le paquet régénéré. Le plan est vide. La suggestion de suffixe EN dans les descriptions en jeu des dons 212–214 est transmise à Traducteur-EN.
