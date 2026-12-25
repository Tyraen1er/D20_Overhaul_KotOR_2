# Handoff — Distribution

- La localisation du résultat du Scanner tactique du tag `1.3.6` est raccordée sur `main`. Le générateur et sa validation associent à chaque langue le NCS source attendu sous le resref `ov_scan_use.ncs`. [Chaîne de fabrication](documentation.md#chaîne-de-fabrication)
- Les quatre PDF, le dossier décompressé et `dist/KotOR2_D20_Overhaul_v1.3.zip` ont été régénérés à partir du build de `main` (1 274 fichiers). Le nom suit `MOD_VERSION` dans `tools/paths.py`. Le SHA-256 du ZIP est `5271cd1e83d5527b65b56b658045f9eb4acb6de81ea428c11b8800dec6cc8550`.
- `verify_overhaul.py` donne `336 PASSED, 0 FAILED` et `verify_coherence.py` donne `53 PASSED, 0 FAILED`. Le CRC passe et les 84 NCS statiques correspondent octet pour octet aux sorties de Mod-Moteur. Les INI EN et FR compilent `ov_scan_grant.nss` avec le `2DAMEMORY27` de la ligne du Scanner tactique.
