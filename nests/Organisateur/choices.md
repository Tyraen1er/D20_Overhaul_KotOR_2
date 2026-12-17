## Open decisions

## Projects on hold

### Prochaine release BUG-007 (v1.3.1)

Préparer et finaliser la release à partir de la v1.3 publiée (`84f07a4`), limitée au seul correctif [BUG-007](../Retours-Utilisateurs/content/bugs.md#bug-007--t3-m4--interface-tactique-de-droïde-absente-après-peragus) remettant les interfaces tactiques manquantes aux droïdes.

#### Reste à faire

- Vérifier en jeu la remise des interfaces sur une partie neuve et une sauvegarde existante, puis l’ouverture de la Console Tactique de T3-M4 et l’usage d’une capacité. Les scénarios automatisés et les poses FR/EN sont validés ([rapport du candidat](../Distribution/content/controle_bug007_2026-12-14.md)).
- Après publication, reporter la version dans le [registre des bugs](../Retours-Utilisateurs/content/bugs.md).

### Vérification en jeu du journal de combat

Au prochain essai en jeu, vérifier que le journal disque (`combat_log.txt`) reste vide après le premier chargement et reçoit les nouvelles entrées de combat, tout en conservant l’historique consultable dans le jeu.

### Suivi du correctif local BUG-008 (Choc / Foudre / Tempête)

`Mod-Moteur` a corrigé BUG-008 dans `tools/build_scripts.py` et compilé `mods/overhaul/Override/k_sp1_generic.ncs` (résistance à la Force par cible au rang effectif après repli ; 33 lancers NCS et 321 contrôles validés — [rapport détaillé](../Mod-Moteur/content/correctif_bug008_2026-12-17.md)). Le feedback et les jets natifs restent à vérifier en jeu sur une copie, et les décisions D1/D2 de `Mod-Moteur` restent ouvertes.
