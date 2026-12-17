# Recrutement organique et armes — 13 décembre 2026

Build intégré relancé après la livraison FR/EN et la mise à jour de `tools/paths.py` vers `Feats.csv`. Les dix lignes de chaque CSV concordent avec les profils validés et leurs mentions de calibrage. Les quatre générateurs ont abouti et `verify_overhaul.py` a validé 321 contrôles (0 échec).

Le build local lit les archives du jeu sans les modifier. `build_items.py` produit neuf UTC dans `mods/overhaul/Override`. La comparaison avec le §1 [validé](../../Equilibrage/content/WIP%20-%20spec_dons_compagnons_organiques.md) porte sur FOR/DEX/CON/INT/SAG/CHA. Le nombre d’octets différents doit égaler le nombre de caractéristiques modifiées. Les huit premiers modèles viennent de chitin.key. Pour Hanharr, le fichier Override local a priorité et conserve le don 240 à la place du 136 de chitin. Construire depuis une installation TSLRCM propre pour la distribution.

| UTC | Chemin observé dans les GIT, dialogues et scripts NCS locaux | Résultat |
|---|---|---|
| p_atton | 101PER GIT, hk50 → a_addatton par objet. 305NAR a_load303mira par modèle | 10/15/12/14/10/14 |
| p_baodur | 231TEL GIT, 231sntry → a_baodur_join par objet | 13/9/16/17/14/8 |
| p_handmaiden | 201TEL 201bay → a_spawnhandmaid. 950COR a_play_mov crée p_handmaiden, holorec → a_addhandmaid par objet | 14/16/14/10/14/10 |
| p_disciple | 610DAN GIT ou 602DAN k_enter_601, disc_enc → a_disc_join par objet | 14/9/15/12/14/15 |
| p_mira | 301/303NAR a_fadeto_304 par modèle, 305NAR GIT | 11/15/12/14/14/10 |
| p_kreia | 101PER a_cut_kreia et a_spawnkriea2, 101kreia → a_addkreia par objet ou tr_sion_arrives par modèle | 8/12/12/16/18/14 |
| p_visas | 003EBO a_visasarrives par modèle | 12/17/12/10/14/14 |
| p_mand | 403DXN a_to_iziz et 501OND k_501_enter par modèle | 15/10/16/12/10/15 |
| p_hanharr | 304/305NAR GIT, 305NAR a_305switch par modèle, a_305end_fixhan et a_305end_setup | 20/14/20/10/10/8 |

Aucun des neuf noms exacts dans les UTC des .mod inspectés. Ne pas globaliser les variantes numérotées. Exemples sensibles dans 262TEL (sœurs et entraînement), 305NAR (adversaires Mira2 et Hanharr2, Kreia de scène) et 907MAL (KreiaEvil). Aucun lien trouvé de p_baodurf vers le recrutement initial de 231TEL. Les affectations ultérieures par objet de 852NIH ne justifient pas de remplacer les doublures. Un personnage déjà créé dans une sauvegarde peut conserver son ancien état. Vérification statique uniquement.

| Base | Ligne native → 1M | Recette commune aux deux établis | Dés et critique | Paires UTI |
|---|---|---|---|---|
| Fusil disrupteur | 21 → 114 | w_brifle_13 | 1d12 20×3 | 4 |
| Fusil à ions | 18 → 116 | w_brifle_02 | 2d6 19–20×2 | 5 |
| Fusil blaster | 77 → 110 | w_brifle_04 | 1d12 20×2 | 5 |
| Carabine blaster | 20 → 111 | w_brifle_01 | 2d8 20×2 | 2 |
| Vibro-épée | 3 → 118 | w_melee_06 | 2d6 20×2 | 5 |
| Répéteur standard | 23 → 112 | w_brifle_10 | 2d8 20×2 | 4 |
| Sabre double | 9 → 109 | aucune base | 2d6 20×2 | 13 |

Les recettes renvoient à des UTI dont le BaseItem pointe vers la ligne native. Les jumeaux du gamorrean_swap_map utilisent les lignes clonées après lecture du CSV FR. Vérifier numdice, dietoroll, critthreat (21 moins le seuil) et crithitmult. Les propriétés additionnelles des objets ne font pas partie du profil de base.
