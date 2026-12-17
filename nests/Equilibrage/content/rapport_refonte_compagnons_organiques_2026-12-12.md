# Rapport d’équilibrage — Dons innés des compagnons organiques

La [fiche de refonte](<WIP - spec_dons_compagnons_organiques.md>) donne aux cinq capacités un rôle distinct. L’inné de Mandalore change son choix d’arme et de caractéristique. Brianna, Visas et Hanharr gagnent chacun une forme différente de survie. Mical apporte un soin de groupe qui dépend des consommables.

## Don de niveau 15 et conversion

Un don unique donne au parcours non-Jedi un bonus identifiable et facile à comparer à la conversion. Il devient sélectionnable dès le niveau 15 du compagnon. Avec l’hypothèse actuelle de 80 % d’XP depuis le niveau 4 de l’Exilé, le compagnon atteint ce seuil lorsque l’Exilé passe au niveau 17. Le niveau d’accès dépend en jeu de l’expérience réelle du compagnon. Le cas à tester en priorité est une conversion après l’achat du don, pour vérifier que ses effets cessent au premier niveau Jedi. [Calcul du niveau](../../../tools/companions_builds_sim.py#L325)

## Mandalore — Spécialiste Haute Cadence

Le passage à la FOR donne une raison de choisir le blaster à répétition sur un soldat déjà orienté FOR. Avec ses caractéristiques de départ (FOR 15, DEX 10), l’écart est de **+2 au jet d’attaque** et de **+3 dégâts sur un tir principal** avec le facteur de 1,5 du modèle HC, à équipement égal et hors critique. [Règles des armes](../../../docs/06_armes_ameliorations_et_cristal.md#L11) · [Calcul des dégâts](../../../tools/dpr_check.py#L1231)

Sur le build *Heavy Gunner*, la comparaison ci-dessous retire l’ancienne série exclusive et conserve le même équipement pour chaque paire. Le simulateur prend le meilleur modificateur FOR/DEX et la FOR domine dans les trois cas. Les listes de dons dépassent le budget aux trois niveaux. Les chiffres mesurent l’ampleur du changement dans ce scénario. [Calcul du don](../../../tools/companions_builds_sim.py#L474) · [Build du catalogue](companion_builds.json#L701)

| Niveau du compagnon | Chance de toucher, avant → après | Dégâts par round, avant → après |
|---|---:|---:|
| 7 | 40 % → 55 % | 17,6 → 29,6 |
| 14 | 45 % → 85 % | 21,0 → 61,2 |
| 23 | 25 % → 75 % | 15,0 → 68,6 |

La hausse vient à la fois de la précision et des dégâts par tir. C’est le seul des cinq innés à relever directement le DPR. Il faut mesurer le build avec son vrai budget de dons avant de lui attribuer un effet offensif supplémentaire au niveau 15.

## Brianna — Prémonition du combat

Le bonus traduit directement ce qu’elle enseigne à l’Exilé. Avec 100 dégâts attendus d’attaques de mêlée et aucune autre esquive, le bonus ramène cette valeur à **90**. Sa valeur baisse dans un combat mêlant tirs, pouvoirs et attaques de mêlée.

Le script d’enseignement accorde déjà le don de **10 %** à l’Exilé. Le calcul actuel l’ajoute à une esquive générale, avec un plafond cumulé de **75 %**. Le contrôle à faire pour Brianna porte donc sur la nature de l’attaque reçue et le cumul avec l’armure légère. Le simulateur actuel identifie la mêlée d’après l’arme de Brianna, ce qui ne permet pas de trancher le premier point. [Script d’enseignement](../../../tools/build_scripts.py#L2176) · [Calcul en jeu](../../../tools/build_scripts.py#L1063) · [Simulation](../../../tools/companions_builds_sim.py#L540)

## Visas — Vision de Force

**15 secondes correspondent à deux rounds et demi.** Sous pression constante, si toutes les attaques sont esquivables et que Visas n’a pas d’autre esquive, cette activation évite en moyenne **15 %** des dégâts sur un combat de **30 secondes**, ou **7,5 %** sur **60 secondes**. La valeur augmente si le joueur couvre le moment où Visas est le plus exposée.

Le pouvoir d’origine donne une vision spéciale et le dialogue peut accorder la même entrée à l’Exilé. La [fiche validée](<WIP - spec_dons_compagnons_organiques.md#2-dons-innés>) conserve la détection dans l’activation de Visas. Les essais doivent vérifier l’effet propre à Visas et le renouvellement de la charge entre deux combats. [Pouvoir d’origine](../../../_reference/scripts/k_inc_force.nss#L3562) · [Transmission à l’Exilé](../../../_reference/scripts/a_giveforcesight.nss)

## Hanharr — Résistance wookiee

Le passif donne **+28 PV au niveau 7**, **+56 au niveau 14** et **+92 au niveau 23**, en plus de la vitalité normale. En appliquant le bonus du rang courant à tous les niveaux, l’écart de vitalité avec les valeurs d’origine est respectivement de **+14**, **+14** et **0**. L’immunité atteint 10 % dès le recrutement, au lieu de 5 % au rang II et 10 % au rang III.

Le rang III d’origine donnait déjà **+4 PV/niveau et 10 % d’immunité**, avec **8 points de réduction fixe** en plus. La refonte avance donc des bénéfices en début de progression et perd cette protection fixe en fin de jeu. L’écart sera surtout visible face aux séries de petits coups. Le simulateur actuel compte seulement **+2 PV/niveau** et un plancher de **2 RD** pour le passif natif. Ses anciens temps de survie ne mesurent pas la différence avec les trois vrais rangs. [Descriptions d’origine, entrées 38564, 121913 et 121915](../../../_reference/tlk/dialog.tlk.bak) · [Table des dons](../../../_reference/2da/feat.csv) · [PV du modèle](../../../tools/companions_builds_sim.py#L392) · [RD du modèle](../../../tools/companions_builds_sim.py#L425)

## Mical — Médecin de terrain

Le don transforme une action de soin en soutien d’équipe. Si un médipac rend **30 PV** et applique le soin entier à trois membres auxquels il manque au moins 30 PV, un seul objet rend **90 PV au total**. La valeur dépend donc du nombre d’alliés blessés, du rang du médipac et des Premiers secours de Mical.

Le mod partage déjà un même soin via *Écho des Liens III*. Utiliser ce comportement comme repère et vérifier qu’un cumul applique le soin une seule fois à chaque allié. La [fiche validée](<WIP - spec_dons_compagnons_organiques.md#2-dons-innés>) précise les cibles du médipac en groupe mixte. [Calcul des soins et kits](../../../_reference/scripts/k_sup_healing.nss#L17) · [Partage des soins](../../../tools/build_scripts.py#L1997)

Les chiffres ci-dessus combinent un essai du modèle de dégâts pour Mandalore et des calculs isolés pour les effets défensifs et les soins. La mesure d’ensemble dépendra du futur catalogue et des essais en jeu.
