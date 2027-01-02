# Passation — Test (`2027-01-02`, essai D2 deux armes × ordinaire / Puissance terminé)

- **Statut** : Essai **D2 « deux armes distinctes × attaque ordinaire / Attaque en puissance »** sur **`651b326`** **TERMINÉ (`4/4` cas capturés et rapprochés)**.
- **Rapport** : [`content/2027-01-02_d2_dual_weapons/rapport.md`](content/2027-01-02_d2_dual_weapons/rapport.md).
- **Résultats clés** (`000003 - Game2` `d20-test combat` cloné dans `000099 - TEST_AUTO`, `g_w_lghtsbr01` droite / `w_melee_01` gauche) :
  - **Distinction de main `main`/`off`** : **exacte** (`g_w_lghtsbr01 | main | Atk 3` vs `w_melee_01 | off | Atk -3`, écart exact `6` pts).
  - **`GetAC` vs Défense native** : **exact (`11 == 11`, écart `0`)** sur les 4 cas.
  - **Écarts `Atk` identifiés** : `−6` en ordinaire (bonus contextuel `+6` « corps à corps sur attaque à distance » hors estimation D2), et `−3` en *Maîtrise de l'attaque en puissance* (`−6` mêlée/distance + `+3` malus Puissance III non déduit). `last feat` = `0` au 1er round puis `83` au round suivant.
- **État environnement** : `swkotor2.exe` fermé proprement (`window: None`), `000099 - TEST_AUTO` nettoyé, `000003 - Game2` intact, `:8081` actif, aucun `git commit`. `Override/` contient encore les 2 wrappers D2 (`683eb20a098f` / `7541256f095d`) en attente de restauration par `Mod-Moteur` via `Organisateur`.
