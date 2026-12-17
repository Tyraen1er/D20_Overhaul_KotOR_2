# Retrait de la refonte et correctif des interfaces tactiques

## Build d’usage restauré

Le build local utilise de nouveau les plages et multiplicateurs natifs. Les 49 profils ont été comparés aux valeurs relevées avant neutralisation, et les cellules 81–83 reprennent leur valeur de référence. Ataru retrouve sa ligne native 261. Le jet commun, les marqueurs de provenance, les fragments de Feedback et les descriptions expérimentales ont été retirés. Les ressources des neuf compagnons, les sept bases d’armes déjà calibrées, les variantes 1M et BUG-006 restent dans le build de travail. `tools/verify_overhaul.py` donne **321 réussites**. Le dialogue de Kreia, indépendant de ce chantier, a été repris à l’identique de la sauvegarde du build lors de la reconstruction.

La [sauvegarde externe](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241>) contient les sources retirées, les ressources générées, les travaux d’essai, le diff initial et les empreintes des 1 501 fichiers vérifiés. Distribution a restauré sa chaîne de travail de son côté. [Référence de produit et périmètre Distribution](../../Distribution/content/controle_bug007_2026-12-14.md)

## Prochaine release

La référence confirmée par l’utilisateur est le **ZIP publié 1.3 du tag `84f07a4`**. Le ZIP de `e88d9ba` reste dans le checkout. Le seul changement de source du candidat est `tools/build_scripts.py`. Le rappel de groupe complète les trois interfaces initiales et marque la remise après leur création. Une sauvegarde qui porte déjà le drapeau reçoit de quoi équiper les droïdes actifs, déduction faite des interfaces en inventaire et déjà portées.

Le remplacement couvre **sept NCS**. Les deux heartbeats exécutent la nouvelle remise. Les cinq autres exécutables incorporaient l’ancien octroi et auraient pu marquer la remise avant le tick de groupe.

- `k_def_heartbt01.ncs` et `k_hen_heartbt01.ncs`
- `k_def_damage01.ncs`, `k_hen_damage01.ncs` et `k_def_death01.ncs`
- `a_addcombatpre.ncs` et `ov_gam_a_ref.ncs`

Le compilateur reproduit à l’octet près les sept NCS d’origine pour chacun des deux ZIP. La recompilation intégrale sur `84f07a4` compare **75 NCS** avant et après le correctif. Les **sept différences** concordent avec les binaires du delta, et les 68 autres fichiers sont identiques. Dans les 74 NCS du ZIP publié, les sept remplacements sont les seuls à contenir l’ancien appel direct. Après superposition du delta en mémoire, aucun de ces 74 NCS ne contient encore la triple création. [Contrôle de compilation intégrale](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/delta-pose-bug007/verification-compilation-integrale-84f07a4.json>)

Distribution a reçu les [sept binaires de la référence retenue, le patch source et les empreintes](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/candidats-bug007/84f07a4>). L’interface, son DLG, les tables et le TLK proviennent du ZIP publié. Le delta se limite à BUG-007. La récupération en session réelle, l’équipement sur T3-M4 et l’ouverture de sa console restent à observer en jeu sur copie.

Les [deltas autonomes de pose](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/delta-pose-bug007>) contiennent chacun les sept NCS compilés sous `tslpatchdata`. Le manifeste de chaque ZIP relève le commit, le SHA-256 de l’archive de base et, pour chaque membre, les noms dans l’archive et dans `Override`, les tailles et les SHA-256 avant et après remplacement. Les sept fichiers d’origine diffèrent entre les deux bases. Les configurations FR et EN de chaque base copient les mêmes sept NCS vers `Override`. Utiliser l’ensemble correspondant aux sept empreintes de départ.

Le blob de `84f07a4` donne le SHA-256 publié `218938fe79d436b3ff605da845637373843efb8758b14fa6137e4a6f6594d8da`. Le [delta retenu pour la release](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/delta-pose-bug007/BUG-007-84f07a4.zip>) correspond aux sept différences du candidat vérifié en FR et EN par Distribution. Les 1 233 autres membres du ZIP sont identiques à la version publiée.

Organisateur a recompilé les sept NCS d’origine et les sept remplacements avec la `baseitems.2da` effective de la pose témoin FR. Ses sept empreintes d’origine concordent avec celles du ZIP publié. Ses sept binaires corrigés concordent à l’octet près avec le delta et le ZIP candidat. La table de pose fournit les plages `critthreat` utilisées pour recompiler les deux `damage01`. [Validation croisée](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/delta-pose-bug007/verification-independante-84f07a4.json>)

## Accessibilité de l’ancien octroi

`Ov_RefreshPassives` appelle `Ov_EnsureAutoGrants`. L’ancien bloc attribue les interfaces si sa cible est le PJ et si le booléen 29 est faux. Le relevé du graphe d’appels du ZIP de base retrouve un chemin vers ce bloc dans les cinq NCS hors heartbeats. Le correctif en retire exactement 34 instructions par NCS. Les instructions et sauts conservés sont identiques une fois les adresses remises en correspondance.

| Script | Chemin vers l’ancien octroi |
|---|---|
| `a_addcombatpre.ncs` | `handmaiden.dlg`, réponse 310. Le script rafraîchit les passifs du PJ lorsqu’il lui accorde Prémonition du combat ou qu’il la connaît déjà. |
| `k_def_damage01.ncs` | Gestionnaire de dégâts. Le PJ Maître d’armes qui touche au sabre avec son cristal personnel déclenche son rafraîchissement. |
| `k_hen_damage01.ncs` | Même chemin lorsque la cible emploie le gestionnaire de compagnon. Les UTC de T3-M4, HK-47, G0-T0 et Hanharr de la pose témoin le référencent. |
| `k_def_death01.ncs` | Gestionnaire de mort. Le PJ qui tue une cible et connaît Spectre de la Force III déclenche son rafraîchissement. |
| `ov_gam_a_ref.ncs` | Appelé par `ov_gam_a_swap` après conversion d’une arme. Le rafraîchissement atteint le bloc lorsque le PJ utilise l’adaptateur. |

Le banc exécute **17 scénarios par heartbeat**, y compris sur les copies posées en FR et EN. Les deux nouveaux scénarios commencent par une création réussie suivie d’un échec. Avant le tick suivant, le banc exécute le segment de pré-combat d’origine puis celui du candidat, sur deux inventaires identiques. Si la création échoue encore, l’ancien segment laisse une interface avec le booléen 29 déjà vrai. Si la création redevient possible, il ajoute trois interfaces à la première. Le segment corrigé laisse une interface et le booléen faux dans les deux cas. Dès que la création est possible, le tick suivant complète à trois et le tick d’après ne crée rien. Le banc exécute le bytecode d’octroi et simule les actions d’inventaire. [Résultats sur les poses FR/EN](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/delta-pose-bug007/verification-precombat-poses-84f07a4.json>)

## Banc Steam

Les quatre ressources du banc de 04 h 39 correspondent encore à son manifeste. La [restauration préparée hors Steam](<C:/Users/emman/Desktop/dev/Kotor2 D20-Overhaul - sauvegarde retrait critiques 20261214-143241/retour-banc-steam-lecture-seule/manifest.json>) vérifie les quatre originaux, copie les quatre versions courantes pour pouvoir annuler le retour et relève les 49 largeurs rétablies sur la table de copie. Elle ramène l’installation au build local de 02 h 24, qui précède le banc mais contient déjà l’Ataru expérimental. La cible de ce retour est donc le banc de 04 h 39 uniquement. L’installation Steam, l’exécutable et les sauvegardes n’ont pas été modifiés.
