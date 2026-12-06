# Plan — Mod-Moteur

Tous les correctifs bloquants (B1–B7), I1 et les arbitrages D1–D3 de l'audit Refonte Droïdes sont implémentés, compilés, vérifiés (`266 PASSED`) et déployés dans Steam (`1224` fichiers).

1. **I8 — build reproductible** : demander à `Organisateur` le suivi git de `_reference/2da/effecticon_tslrcm.2da`, `skills_tslrcm.2da`, `placeables_tslrcm.2da` et `chemicalcreate_tslrcm.2da` (l'entrée `csv/fr/textes_refonte_droides.md` est déjà migrée via `tools/paths.py`).
2. **Tests en jeu — Refonte Droïdes** : remettre à l'utilisateur la liste de vérification en jeu (persistance d'état après échange de groupe et chargement de sauvegarde, horloge du terminal de mise à jour, HUD ennemi pour G0-T0 et HK-47, rendu de la tourelle visible `SubDroid` et nouveaux écrans de dialogue).
3. **Test moteur T3** : mettre en place un test en jeu ciblé (VFX/retour visuel) pour confirmer la fiabilité du compteur `OnAttacked - OnDamage` sur les attaques manquées (punition de *Sérénité Ithorienne III*).
