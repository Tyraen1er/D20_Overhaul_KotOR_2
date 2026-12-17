## Open decisions

## Projects on hold

### Recrutement et armes

Sur une installation de test TSLRCM, partir de sauvegardes antérieures à la première entrée en zone. Contrôler les fiches avant équipement et montée de niveau pour les branches Servante/Disciple et Mira/Hanharr. Vérifier également l’affichage après fabrication et adaptation 1M. [Relevé](content/controle_recrutement_armes_2026-12-13.md)

### Refonte Droïdes

- Relever les rangs de capacité, les points de module et les charges avant et après un échange de groupe et un rechargement.
- Laisser le terminal de mise à jour ouvert plus de 30 secondes, poursuivre jusqu’à la confirmation, puis vérifier qu’il disparaît à la fermeture ou à l’annulation du dialogue. [Comportement de l’horloge vérifié en jeu](documentation/variables_locales_et_pieges_droides.md#1-règles-moteur-source--nwscriptnss-l51455164-vérifié-en-jeu)
- Vérifier les capacités offensives de G0-T0 et HK-47 dans le HUD des ennemis ciblés, le rendu de la tourelle `SubDroid` et l’affichage des nouveaux écrans de dialogue.

### Port d’armure intermédiaire

Pour BUG-006, hors release, équiper une armure de chacune des classes intermédiaires 6 et 7 sur une Sentinelle dotée du port intermédiaire seul. Vérifier que les armures légères et lourdes demandent toujours leur don respectif.

### Interfaces tactiques des droïdes

Confirmer en jeu la remise des trois interfaces à la nouvelle partie et leur récupération par les droïdes actifs dans une sauvegarde affectée par BUG-007. Utiliser une copie TSLRCM du candidat 1.3.1, fondé sur le ZIP GitHub 1.3 du tag `84f07a4`. [Relevé de compilation](content/retrait_critiques_bug007_2026-12-14.md) · [Contrôle de la pose Steam FR](content/installation_steam_1.3.1_2026-12-14.md)

- Lancer une partie avec l’Exilé et contrôler les trois interfaces dans l’inventaire. Équiper T3-M4, ouvrir sa Console Tactique et exécuter une capacité.
- Refaire l’essai sur une sauvegarde affectée, idéalement celle du signalement. Contrôler le nombre d’interfaces après sauvegarde, rechargement et changement de groupe.
- Si le cas persiste, relever la version du mod, les autres mods, l’ordre d’installation et les versions effectives de `ov_drd_console.uti`, `k_def_heartbt01.ncs` et `k_hen_heartbt01.ncs` dans `Override`.

### Résistance à la Force en jeu

Pour BUG-008, vérifier sur une copie de jeu le contrôle de résistance à la Force en monocible et en zone, les replis d’armure et un impact non résisté avec déflecteur. [Essais du correctif compilé](content/correctif_bug008_2026-12-17.md#essais-en-jeu-ouverts)

### Riposte de Sérénité Ithorienne III

Sur une copie de jeu, comparer une attaque ennemie qui échoue, une touche qui inflige des dégâts et une touche entièrement absorbée. Relever les jets et les dégâts dans le journal de combat. Vérifier que seule l’attaque manquée déclenche la riposte et qu’elle inflige à l’attaquant le modificateur de Sagesse du défenseur. [Implémentation actuelle](documentation/architecture_odyssey_et_limites.md#1-codé-en-dur-dans-swkotor2exe-invariants--contournements)
