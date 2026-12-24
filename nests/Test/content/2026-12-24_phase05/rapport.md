# Phase 0.5 — Télémétrie et navigation

## Vérification hors jeu du 24 décembre 2026

**PASS hors jeu** sur le poste de secours. Les 20 tests de `test_telemetry.py` passent, sans lancement de KotOR 2 ni de Basalt. Le test part du même original Steam Aspyr que celui du poste D: et reconstruit en mémoire le SHA-256 `22133E260E732C987355970CCAA99951B2B72F7785E9D65AF8B993A565FC67F3`.

Les commandes suivantes reproduisent les contrôles sur le poste D: depuis la racine du dépôt, avec les dépendances du projet et de Patch-Binaire dans `.venv`.

```powershell
$orig = 'D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe.orig'
$py = '.\.venv\Scripts\python.exe'
& $py -B nests/Test/content/test_telemetry.py --exe $orig -v
& $py -B nests/Patch-Binaire/content/emu_telemetry_test.py --exe $orig
& $py -B nests/Patch-Binaire/content/emu_log_export_test.py --exe $orig
& $py -B nests/Patch-Binaire/content/emu_hud_test.py --exe $orig
& $py -B nests/Patch-Binaire/content/k2_injector.py --exe $orig selftest
```

| Périmètre | Contrôle effectué |
|---|---|
| Lecteur et export x86 | Trames Unicorn de chargement, leader avec cible puis sans cible, 25 clés, orientation, valeurs négatives, accents CP1252, message restauré exclu. |
| Pause et navigation simulées | Confirmation différée, auto-pause, masque moteur, trame tronquée ou expirée, compteur 32 bits, changement de module, arrêt après virage et arrivée en secteur. |
| Sauvegarde synthétique | Clone PyKotor, Solo, carte révélée et position relues après sérialisation, fichiers sources inchangés. |
| Boucle locale simulée | Réponses Basalt simulées, passage vision → texte avec modèle et préfixe système cohérents, conservation des messages de combat et Feedback. |
| Lanceur simulé | Parcours en 1280×720 avec quatre captures et rapport, blocage des clics en résolution inconnue. |
| Patch-Binaire | Émulations télémétrie, export, HUD et `selftest` réussis. 25 routines contrôlées par Capstone. Journal HUD local vide, neuf entrées synthétiques en mémoire. |

## Vérification en jeu

**BLOQUÉ sur le poste de secours**. Le [protocole de reprise](../../documentation.md#reprise-de-la-phase-05) vise le PC Steam D:. Ajouter ici le verdict de navigation, la résolution, les secteurs, la distance, le motif d'arrêt, la fermeture et les observations Feedback et Basalt. Les six succès de phase 0 précèdent cette intégration.
