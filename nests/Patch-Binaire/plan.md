# Plan — Patch-Binaire

1. Relever la version exacte, l'architecture (PE32) et le hash SHA-256 du `swkotor2.exe` local, et lister avec l'utilisateur les premiers éléments hardcodés prioritaires à patcher.
2. Mettre en place un socle de patch binaire sûr et réversible (backup automatique, vérification SHA-256 + signature d'octets avant/après, mode `--dry-run` et `--restore`).
3. Analyser, patcher et tester en jeu les cibles validées une par une, en documentant chaque offset vérifié et en notifiant `Mod-Moteur` (et `Distribution` le cas échéant) via leur `inbox.md`.
