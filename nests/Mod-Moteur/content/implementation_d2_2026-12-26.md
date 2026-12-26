# D2 — Jet de confirmation des critiques

Une menace ordinaire confirme si `d20() + Attaque estimée + Juyo >= GetAC(cible)`. Juyo vaut +4 avec la forme active et un sabre principal valide. Le 1 et le 20 ont leur valeur ordinaire. Le résolveur conserve le tirage de menace, l’immunité critique, les critiques garantis et les effets déclenchés par la menace ou le verdict. [Formule et limites de l’API native](confirmation_critiques_portables_2026-12-26.md)

Le calcul partagé avec le bundle d’effets couvre notamment Duel, Ambidextrie par main, maniement lourd ou double, spécialisations d’arme, Échanis, Gand, Sérénité, Affranchi et cristal personnel. L’estimateur y ajoute les niveaux des classes, FOR ou DEX selon l’arme et Finesse, les malus natifs connus par main, le don de prédilection de l’arme, Niman, la marque Ataru et les bonus d’Attaque intrinsèques des modèles D20 vérifiables. La main secondaire est identifiée si le moteur fournit son arme distincte. Une arme double utilise l’estimation de sa frappe principale faute d’identifiant pour chaque extrémité.

Les montants des propriétés montées, les bonus ou malus temporaires non identifiables, la manœuvre exacte et certains modificateurs contextuels restent hors estimation. `GetLastCombatFeatUsed` figure dans le diagnostic et ne modifie aucun jet. `GetAC` inclut la CA naturelle et peut différer de la Défense face à l’attaquant.

## Comparaison avec les traces disponibles

Le journal brut de la campagne du 25 décembre n’est pas disponible sur ce poste. Les valeurs sous « Journal » proviennent de son compte rendu. Les CA reconstituées additionnent les postes indiqués dans ce compte rendu. Elles servent d’entrées du banc. Il reste à comparer un appel `GetAC` et une ligne native sur une même frappe du build D2. [Rapport de la campagne du 25 décembre](../../Test/content/2026-12-25_critiques_portables/rapport.md)

| Cas | Attaque dans le journal | Attaque D2 | Défense dans le journal | Défense générique reconstituée |
|---|---|---|---|---|
| Tir ordinaire, `4a_low` | +18/+21 rapportés | Profil de frappe incomplet pour rejouer la paire | 14 | 14, écart 0 sur les postes connus |
| Blaster contre CA naturelle, `4a_natac` | Aucun total détaillé conservé dans le rapport | À relever | 32 dont +18 naturelle | 32, écart 0 sur les postes connus |
| Sabre sous Juyo, `4b_juyo` | Aucun total détaillé conservé dans le rapport | +4 de confirmation vérifié sur le banc. Attaque effective à relever. | 28 dont +14 naturelle | 28, écart 0 sur les postes connus |
| Arme avant/après montage, `wb_removed` et `wb_mounted` | Les pièces montées servent de référence pour Critiques massifs. Le rapport donne les dégâts. | Il faut un composant portant un bonus direct d’Attaque pour comparer D2. | Aucun couple exploitable | À relever en même temps que l’Attaque |
| Ambidextrie, Déluge et Puissance | Distinction des armes confirmée. Pas de paire de totaux permettant la comparaison par frappe. | Estimation par main vérifiée avec deux armes distinctes. Le malus propre à une manœuvre reste à relever. | 27 rapportés pour Puissance | À relever avec l’Attaque, sur la même frappe |

### Écarts supérieurs à un point à mesurer

- Dans le modèle N26 à deux sabres contre 44 CA, la lentille `u_l_lens_13` (+4) et le cristal `u_l_crys_16` (+3) donnent **−7 Attaque** à l’estimateur si seuls ces deux bonus manquent. Cela fait passer 100 % à **70 %** de confirmation. Si le +2 d’équipement restant est aussi inconnu, l’écart monte à **−9** et le taux tombe à **60 %**, ou **80 %** sous Juyo. Ces chiffres sont des projections. [Modèle d’Équilibrage](../../Equilibrage/content/arbitrages_2026-12-26.md#importance-de-léquipement)
- Si Puissance III applique −3 à la frappe mesurée, D2 surestime cette Attaque de **3 points**, à autres entrées égales. La frappe secondaire d’une arme double peut être surestimée de **6 points** selon le malus natif de main. Un attaquant non perçu peut aussi rencontrer une Défense effective inférieure à `GetAC`. Relever les écarts par composante pour distinguer ces causes.

## Banc et diagnostic en jeu

Le [banc NWScript](verifier_critiques.py) vérifie les verdicts et 120 faces, dont le cas +24 contre 34 à **55 %**, le même sous Juyo à **75 %**, et les extrêmes **0 % et 100 %**. Il vérifie aussi l’immunité, le critique garanti, la main gauche, un bonus intrinsèque lisible et le cas d’un bonus inconnu.

Les deux wrappers de diagnostic dans `mods/overhaul/_d2_diagnostics/` écrivent une ligne `[D20-D2]` par touche éligible. Elle donne l’arme, la main lorsqu’elle est identifiable, l’Attaque estimée, la CA, Juyo et le dernier don de round. Pour reconstruire ces binaires sur un autre poste, compiler `k_hen_damage01.nss` et `k_def_damage01.nss` dans une copie de `_compile_stage`, avec `OV_TRACE_CONFIRMATION = TRUE` dans la copie d’`ov_inc_core.nss`. Le build de travail normal laisse cette trace désactivée.
