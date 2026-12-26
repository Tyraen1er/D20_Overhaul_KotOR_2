# Passation — Test (`2026-12-26`, blocage environnement D3)

- **Statut** : Contrôle ciblé en jeu **D3** (`u_a_unde_05` à l'établi) **BLOQUÉ** sur ce poste (environnement de test non disponible). Aucune autre campagne lancée ; aucun commit/push.
- **Constat environnement** :
  - Seul le lecteur `C:\` est monté (pas de `D:\`) : `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\` et `D:\Basalt` sont absents.
  - Serveur pilote `:8081` injoignable ; `swkotor2.exe` et `basalt.exe` non lancés.
  - Une installation Steam existe sur `C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II\` (hors périmètre `intent.md`), mais son `Override\u_a_unde_05.uti` date du `14/12/2026` (pré-D3, sans `itempropdef.2da` ni fichiers de télémétrie `combat_log.txt` / `feedback_log.txt` / `game_state.txt`).
- **Suite** : Le message D3 reste ouvert dans [`inbox.md`](inbox.md) en attente d'exécution sur le poste équipé de `D:\SteamLibrary\...` + `D:\Basalt` (et du build D3 déployé dans `Override/`).
