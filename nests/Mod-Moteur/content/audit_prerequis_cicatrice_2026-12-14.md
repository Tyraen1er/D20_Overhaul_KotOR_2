# Prérequis de Cicatrice de Force III

## Acquisition et personnages préexistants

Le générateur réserve les trois rangs aux Maîtres d’armes Jedi, aux niveaux de prestige 1, 5 et 9. Cicatrice II exige I et Cicatrice III exige I et II. Le rafraîchissement des passifs accorde les rangs dans cet ordre aux personnages éligibles du groupe. Il peut ainsi compléter les pouvoirs d’une sauvegarde après reprise. Cette réparation intervient lors de l’exécution du script. Elle ne constitue pas une garantie sur l’état lu par le convertisseur de sauvegardes. Le remappage explicite d’ancien pouvoir dans ce chemin concerne Ataru. [Générateur des pouvoirs](../../../tools/build_overhaul.py#L1375) · [Octrois de prestige](../../../tools/build_scripts.py#L545)

Le lecteur de sauvegardes prend les pouvoirs de `ClassList/KnownList0` et lit `LvlStatList` séparément. La reconstruction conserve les pouvoirs déjà connus qui ne peuvent pas être placés dans l’historique. La conversion inclut ces pouvoirs parmi les acquis lors du contrôle de chaque choix. Elle exige ensuite la présence de **chaque** prérequis direct. [Lecture des pouvoirs connus](../../../tools/utilitaire/kotor2_utilitaire/saves/reader.py#L118) · [Pouvoirs acquis avant un niveau](../../../tools/utilitaire/kotor2_utilitaire/rules/reconstructor.py#L97) · [Conversion et prérequis](../../../tools/utilitaire/kotor2_utilitaire/rules/converter.py#L112)

Contre-exemple rejoué avec le convertisseur Utilitaire, puis son écriture et sa relecture GFF en mémoire. Le personnage est Gardien 15 et Maître d’armes Jedi 11. Il possède Cicatrice II sans I. Le rang II est hors historique et le rang III figure dans l’historique du niveau 26, où le build dispose d’un choix de pouvoir. Les deux règles sont comparées avec les mêmes entrées et valeurs de classe.

| Prérequis de III | Pouvoirs après conversion et relecture | Choix au niveau 26 |
|---|---|---|
| I et II | II | III en attente, I manquant |
| II seul | II et III | III accepté |

Conserver le prérequis composé dans le générateur. L’octroi automatique normal reste identique dans les deux cas, mais l’équivalence échoue pour la conversion d’un état préexistant.

## Assemblage compatible

Le TSLPatcher classique mémorise et substitue un index par cellule. Son auteur confirme l’absence de composition des jetons pour les prérequis de pouvoirs. Distribution a reproduit la limite en FR et EN. [Explication de l’auteur de TSLPatcher](https://lucasforumsarchive.com/thread/149285-tslpatcher-v1210b1-mod-installer/page/3#126) · [Rapport des essais](../../Distribution/content/controle_installation_critiques_2026-12-14.md#festin-de-mort-et-cicatrice-de-force)

Le [finaliseur de preuve](recomposer_prerequis_cicatrice.py) lit la table source du paquet et la table fusionnée. Il retrouve les trois rangs par libellé et utilise leurs indices de ligne, distincts des étiquettes numériques. Il exige que le rang II pointe déjà vers le I réellement installé et que le prérequis de III soit la valeur source connue ou la valeur finale. Une table corrigée est identique octet pour octet lors d’un nouveau passage. Un libellé en double provoque un échec.

Sur les quatre copies reprises du candidat de Distribution, les tables standard FR et EN restent identiques. Les copies enrichies FR et EN passent de `283_284` à `288_289` dans **la seule cellule modifiée**, à la ligne 290. Un témoin avec des rangs séparés par des lignes tierces et des étiquettes artificielles donne `1_3`, ce qui vérifie la résolution par index effectif. Les quatre contrôles avec le vérificateur de Distribution passent, avec recompilation indépendante des **77 NCS** par copie, vérification des 13 libellés Feedback, des pouvoirs relocalisés et des 49 profils. Le manifeste d’essai se trouve sous `%TEMP%/k2d20-critiques-2026-12-14/preuve-cicatrice-composee-gs9we21n/bilan-recomposition.json`.

Distribution a intégré le finaliseur au lanceur `INSTALL.exe`. Il vérifie le journal neuf et la réussite de la fusion TSLPatcher avant d’appliquer la correction. Les quatre parcours complets FR/EN passent sur copie et le témoin d’annulation préserve la table. L’archive temporaire passe les 54 contrôles de cohérence. L’interaction avec l’invite UAC, l’affichage de la famille de pouvoirs et la reprise d’une sauvegarde restent à vérifier manuellement. [Validation du lanceur](../../Distribution/content/controle_installation_critiques_2026-12-14.md#finaliseur-intégré-au-parcours-dinstallation)
