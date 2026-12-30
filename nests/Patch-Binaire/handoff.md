# Handoff — Patch-Binaire

- `telemetry_dev_v5` livre le cap caméra d’exploration aux côtés des relevés v4. L’émulation compare ses caps au rayon central natif et couvre les invalidations. Candidat combiné reproduit à l’octet près sur l’original Windows Steam 817494. [Contrat et empreinte](documentation/telemetrie_autoplay.md#cap-caméra-v5)
- Les commandes de rotation et de cap restent à qualifier. La v4 combinée est identique à sa référence. Le `selftest` et les suites télémétrie, export combat et HUD passent. Le test HUD utilise une copie de la police Steam vérifiée par empreinte et des événements synthétiques.
- L’utilisateur gère la copie distante. Aucun lancement du jeu ni installation dans cette session. La qualification en jeu de la télémétrie est suivie dans [plan.md](plan.md).
