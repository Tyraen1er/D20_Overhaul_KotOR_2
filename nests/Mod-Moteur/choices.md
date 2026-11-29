## Open decisions

## Projects on hold

### Scanner tactique d'ennemis (`DisplayMessageBox`)

Suite au retour d'un joueur demandant des tooltips d'ennemis (impossibles au survol sans patch binaire), un prototype en jeu a validé l'affichage d'un pop-up modal (`DisplayMessageBox` avec StrRef dédié `<CUSTOM9010>\n<CUSTOM9011>` + mise en pause automatique). En attente du retour du joueur (via `Retours-Utilisateurs`) sur deux points avant toute implémentation :

- **Mode de déclenchement** : **objet réutilisable infini** (`BaseItem = 54`, 0 round depuis l'Inventaire dans la limite d'1 objet/round, 1 round depuis le HUD, fonctionne pour 100 % des personnages y compris droïdes/non-Jedi, inspecte la cible active ou l'ennemi le plus proche) **ou pouvoir/capacité HUD** (`spells.2da`, 0 PF, ciblage direct au clic mais 1 round en combat ; comportement sur compagnons non-Jedi/droïdes à confirmer).
- **Niveau d'information affiché** : fiche complète (Niv, PV, CA, Vig/Réf/Vol, armure, armes, bouclier, profil résistances/RD) **ou** résumé ciblé (type d'armure, armes/bouclier et résistances/faiblesses uniquement).
