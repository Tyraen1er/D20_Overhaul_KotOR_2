# Plan — Patch-Binaire

1. Appliquer `--patch combat_log_all` sur le `swkotor2.exe` local (avec backup automatique `.orig` + horodaté) et tester en jeu les 5 modules (historique 512, `combat_log.txt`, coloration `LB_COMBAT`, préfixes FR, mini-journal HUD `LBL_CMBTMODEMSG`).
2. Ajuster si besoin (ex. largeur/durée HUD ou mots-clés FR supplémentaires) d'après les retours de test en jeu.
3. Notifier `Mod-Moteur`, `Equilibrage` (export `combat_log.txt` pour analyse DPR) et `Organisateur` (promotion éventuelle dans `tools/`) via leur `inbox.md`.
