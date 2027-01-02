# Handoff — Organisateur (2027-01-02)

- **Validation D2 « deux armes distinctes × attaque ordinaire / Attaque en puissance » (`651b326`) : `TERMINÉE (4/4 cas capturés et rapprochés)`** :
  - **SHA testé** : `651b3267aeeedb32d285f5478331d90f5fba459e` (`git pull --ff-only origin main` à jour, `.trieste-nests/nodes/Test.json` préservé).
  - **Sauvegarde source intacte** : `000003 - Game2` (`d20-test combat`, `101PER`), clonée vers `000099 - TEST_AUTO` uniquement (`g_w_lghtsbr01+keen` droite, `w_melee_01+clearprops+keen` gauche).
  - **Résultats clés** ([rapport complet](../Test/content/2027-01-02_d2_dual_weapons/rapport.md)) :
    - Distinction des mains : **PASS** (`g_w_lghtsbr01 | main` = `+3`, `w_melee_01 | off` = `−3`, différentiel exact de 6 points).
    - Défense / `GetAC` : **PASS** (`11 == 11`, écart `0` sur les 4 cas).
    - Deux écarts d'Attaque > 1 point confirmés (conformes aux limites documentées de D2) : `+6` contextuel « corps à corps sur attaque à distance » non estimé (`−6` sur les 2 mains en ordinaire), et `−3` de *Maîtrise de l'attaque en puissance* non déduit (`+3` de surestimation, soit `−3` net en phase `pa`). `last feat` retardé d'un round (`0` au 1er round `pa`, `83` ensuite).
  - **Remise au propre** : `Mod-Moteur` a restauré `k_def_damage01.ncs` (`f62e51974611`) et `k_hen_damage01.ncs` (`308a811cfd36`) dans `D:\SteamLibrary\...\Override\`, `swkotor2.exe` fermé, sauvegardes personnelles intactes, aucun `git commit`/`push`.
