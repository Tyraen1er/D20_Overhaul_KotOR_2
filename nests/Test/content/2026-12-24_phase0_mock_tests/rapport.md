# Rapport — Phase 0 : Socle technique & Mock-tests de base

- **Date** : 2026-12-24
- **Build testé** : KotOR 2 FR (`TSLRCM 1.8.6` + `D20 Overhaul v1.3` + `combat_log_all` + `ov_hudfontb.tpc`), fenêtré `1280x720`.
- **Infrastructure** : `Basalt + Mistral-5-Nano-Preview MXFP4` (`127.0.0.1:8080`) + `kotor2_driver_server.py` (`127.0.0.1:8081`, bureau interactif).
- **Verdict global** : **PASS** (6/6 mock-tests validés).

## Résultats des mock-tests

| # | Scénario | Commande / Action | Preuve observée | Verdict |
|---|---|---|---|---|
| 1 | Préparateur de save jetable (`000099 - TEST_AUTO`) | `prepare_save.py clone avant-combat` puis `clone etabli` | Clonage propre sans toucher `Game6`/`Game7`, `SAVEGAMENAME` mis à jour dans `savenfo.res`, reconnu à chaud dans le menu `CHARGER UNE PARTIE` | **PASS** |
| 2 | Menu principal, pause (`Space`) & menu `OPTIONS` (`ESC`) | `click 770 365`, `press space`, `press esc` (`--backend scan`) | Bandeau `PAUSE — APPUYEZ SUR Barre d'espace POUR CONTINUER` et écran `OPTIONS` vérifiés ; backend `scan` (SendInput DirectInput) fiable à 100 % | **PASS** |
| 3 | Ouvrir équipement (`U`) et équiper un item + heartbeat | `press u`, `click 990 415`, `click 350 338`, `click 390 635`, `heartbeat --seconds 6.8` | `VIBRO-LAME (EQUIPÉ)` affiché dans `ARME DROITE` (`8-13`, `+11`) ; confirmé par capture + Basalt Vision (`36,08 s`) | **PASS** |
| 4 | Lancer un combat en boucle pause-pas (`avant-combat`) | `log mark`, `press w --hold 3.5` | Auto-pause `ENNEMI REPÉRÉ !` déclenchée sur `Fantassin d'assaut Sith` avec les 3 blocs flottants | **PASS** |
| 5 | Utiliser une grenade en combat + `combat_log.txt` | `press 3`, `step --duration 4.5 --no-repause` | `combat_log.txt` : `Ilmiane utilise Grenade à fragmentation.`, 3x `[SAUV.] Fantassin d'assaut Sith Jet de Réflexes : échec ! (contre un DD de 19)`, 3x `20 (20 tranchants)`. Auto-pause `Fin du round de combat` + lecture Basalt Vision (`40,74 s`) | **PASS** |
| 6 | Ouvrir l'établi (`etabli`) | Clone `etabli` à chaud -> `OK (640, 360)` -> `press r` -> `press 3` | Dialogue `Établi` ouvert par `r`, puis interface `ETABLI — CRÉER DE NOUVEAUX OBJETS` (`ARMURE`, `DISTANCE`, `MÊLÉE`, `SABRE LASER`, `AUTRE`) ouverte par `3` | **PASS** |

## Enseignements clés intégrés dans `manuel_jeu_llm.md` v1.0
- Le chargement d'une sauvegarde **en cours de partie** ouvre une pop-up de confirmation (`OK` à `(640, 360)`).
- Les 3 actions de combat (Attaque / Force / Grenade) flottent au-dessus de la cible : utiliser les touches **`1`**, **`2`**, **`3`** (indépendantes des coordonnées).
- Dans `S'équiper` (`u`), cliquer un slot ouvre un sous-écran qui nécessite de cliquer l'objet puis **`OK` `(390, 635)`**.
- Basalt Vision (`slots=1`) : ne jamais paralléliser 2 requêtes, utiliser `--max-width 640 --effort low --max-tokens 256` (~36–41 s par image), et croiser les nombres avec `combat_log.txt` (Mistral 5 Nano a confondu les dégâts flottants rouges `20` avec des PV restants).

## Essai d'autonomie complète (`local_player.py`, 100 % Mistral 5 Nano)
- **Consigne donnée** : équiper une arme en main droite (`U` → `Vibro-lame`), fermer (`ESC`), avancer (`W` 3,5 s), lancer une grenade (`3`) + `step` jusqu'à confirmation des dégâts dans `combat_log.txt`, puis conclure avec `done`.
- **Résultat** : **PASS en 10/10 tours (`418,36 s`, 0 erreur JSON, 0 erreur de clic, 0 intervention humaine/superviseur)**.
  - Tour 1 (`132 s`, prefill du manuel dans le cache KV) : `press('u')`.
  - Tours 2–5 (`24–32 s/tour`) : `click(990, 415)` → `click(350, 360)` → `click(390, 635)` → vérifie `Vibro-lame (EQUIPÉ)` → `press('esc')`.
  - Tours 6–8 (`25–27 s/tour`) : `press('w', hold=3.5)` → `press('3')` → `step(4.5, no_repause=True)` (`+1 ligne` dans `combat_log.txt`).
  - Tour 9 (`36 s`) : constate que les dégâts ne sont pas encore dans `combat_log.txt` et relance de lui-même un second `step(4.5, no_repause=True)` (`+6 lignes`).
  - Tour 10 (`38 s`) : conclut `done (PASS)` en citant les 3 dégâts réels (`20`, `20`, `10`).
- **Fermeture propre** : KotOR 2 quitté proprement en fin de campagne (`ESC` → `QUITTER LE JEU` `(350, 480)` → `OK` `(640, 360)` → `QUITTER` `(770, 505)`).
