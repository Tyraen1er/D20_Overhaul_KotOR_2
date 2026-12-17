# Audit des phases et des PV à retirer aux boss

Les templates montrent bien une base commune. **Plusieurs boss Set 4 et Set 5 partent du même `HitPoints = 9` et d’un seul niveau de classe.** Ce sont ensuite la Constitution, l’autobalance et les scripts de rencontre qui font diverger les combats. Trois corrections changent particulièrement le diagnostic précédent. La baisse massive de PV de Nihilus est liée au sacrifice de Visas, Sion récupère ses PV trois fois et Traya récupère une barre entière à l’apparition des sabres. Atris revient aussi avec une barre neuve dans la salle de méditation.

## Méthode

Lecture des `.utc`, des liens de dialogues `.dlg` et des instructions NWScript compilées `.ncs` de l’installation. Résolution des ressources depuis l’Override, le module et les archives de base. Les noms de scripts et les plages d’instructions ci-dessous permettent de revenir au bytecode. Les relevés externes corroborent les comportements et certaines valeurs d’origine. Les calculs gardent les PV projetés de la [table installée](audit_bestiaire_2026-12-13.md#rencontres-nommées), puis comptent les dégâts à infliger jusqu’au premier entier qui déclenche la transition. Les valeurs sont des budgets théoriques à pleine barre et sans soin d’IA supplémentaire ou dépassement du seuil par un gros coup.

## Nihilus, Ravageur (`852nih`)

- **Absorption sur l’Exilé.** Dans `852nih.dlg`, les nœuds de Drain et d’effondrement enchaînent `a_nihilus(2)`, `(5)`, `(4)` et, sur une variante, `(26)`. Ces branches portent l’animation, le rayon, les effets de scène et l’effondrement. Le recul à mi-combat, `852wave_pc`, repousse et fait tomber les membres du groupe. Les appels qui retirent des PV à Nihilus sont ailleurs. Son pouvoir d’Absorption de Force ordinaire, présent dans ses sorts (`153`), retire des PF à la cible et peut lui infliger des dégâts selon la version Overhaul. Le lanceur récupère des PF. [Logique Overhaul de l’Absorption de Force](../../../tools/build_scripts.py#L3486).
- **Mi-combat.** Sur l’événement de dégâts `1006`, `k_nihilus_ud` teste `PV courants / PV max < 50 %`. Il ouvre le dialogue une fois. La rupture simple du lien de Visas passe par `a_nihilus(13)` et applique un étourdissement de **8 secondes**. Le sacrifice passe en plus par `a_nihilus(12)`, qui calcule `PV courants − floor(20 % × PV max)` et applique cette quantité de dégâts universels au boss, si ses PV sont au-dessus de la cible et supérieurs à 20. Repères du bytecode de `a_nihilus.ncs` en index d’instruction à partir de zéro, **1655–1701** pour les dégâts et **1702–1712** pour l’étourdissement. [Déroulement de la rencontre](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Bridge).
- **Fin et variante.** La fin ordinaire est déclenchée sous **10 PV** dans `k_nihilus_ud`. Une branche de dialogue appelle `a_nihilus_ds(24)` et remplace l’acteur par `zbyls_nih`. Ce template garde `HitPoints = 100`, CON 26 et Set 5. Son hook `k_nih_udzb2` déclenche directement la fin sous 10 PV. Il faut relever quelle branche est réellement jouée avant d’appliquer la réduction du sacrifice à une simulation.

| Niveau de l’Exilé | Barre projetée | PV à retirer sans sacrifice | Avec sacrifice déclenché juste sous 50 % |
|---:|---:|---:|---:|
| 28 | 2 768 | 2 759 | **1 929** (`1 385` avant la scène, puis `544`) |
| 29 | 2 868 | 2 859 | **1 999** (`1 435` avant la scène, puis `564`) |

Les dégâts pris avant le sacrifice restent à infliger. À N29, la scène laisse environ **573 PV** au boss, après que le groupe lui en a déjà retiré environ **1 435**. Si un gros coup l’amène plus bas avant la scène, la réduction supplémentaire est moindre. La fenêtre d’étourdissement reste un avantage distinct du retrait de PV.

## Sion, Académie de Trayus (`903mal`)

`k_sion_ud` traite chaque passage sous **10 PV**. Tant que le local `13` diffère de 4, il arrête le combat, efface les effets de statut et applique au bout de 2,5 secondes un soin égal aux **PV max**. Le soin sature la barre et le dialogue peut ensuite affaiblir Sion. Au quatrième passage sous 10 PV, le script prend la branche finale. `903sion.dlg` fait avancer le local `13` de 1 à 4. Chaque persuasion réussie qui appelle `a_erode_sion` modifie les attributs de base de **−6 CON, −1 SAG et −3 Volonté**. Le code confirme trois remises à plein et quatre phases. [Déroulement des quatre défaites](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Academy_%28Top%29#Darth_Sion).

| Niveau | Barres sans Persuasion | Barres avec les trois réussites | Dégâts à infliger selon le dialogue |
|---:|---|---|---:|
| 26 | 400 × 4 | 343, 343, 286, 229 | **1 165–1 564** |
| 28 | 444 × 4 | 381, 381, 318, 255 | **1 299–1 740** |

La première réussite peut s’appliquer avant le premier duel. Les suivantes sont accessibles après les deuxième et troisième défaites. Les nombres sont les sommes des barres moins 9 PV par phase. Le repère historique de **1 200 PV** représente assez bien les barres cumulées à N26 avec les trois réussites. Il sous-estime le duel à N28 ou sans Persuasion.

## Traya et ses sabres, Noyau de Trayus (`904mal`)

`k_kreia_userdef` déclenche le dialogue quand Traya passe sous **10 PV**. Dans `904kreia.dlg`, le nœud E56 passe à la phase suivante et retire l’arme de Traya via `a_kreia_fight(4)`. Les réponses conduisent à `a_kreia_fight(0)` qui crée **trois sabres**, puis à `a_kreia_fight(1)` qui soigne Traya de `PV max − PV courants`. Dans le bytecode, les trois créations sont aux index **538, 549, 560** et le soin aux index **595–604**. Le joueur peut terminer cette phase en ramenant Traya sous 10 PV ou en éliminant les trois sabres. `k_def_death01_ls` appelle la fin lorsque le compteur des sabres atteint 3. La fin par Traya détruit les sabres restants. [Déroulement des deux phases](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Core#Lightsabers).

Au **N28**, le budget est d’environ **2 382 PV** si on concentre les dégâts sur Traya (deux passages de 1 200 à 9), ou **3 420 PV** si on prend sa première phase puis les trois sabres à **743 PV** chacun. Les trois sabres modifient la pression et l’intérêt des attaques de zone, même quand Traya est la cible finale. Les deux routes ont des CA et défenses propres, donc comparer leurs temps d’attaque demande des DPR séparés.

## Atris, académie secrète de Telos (`262tel`)

`k_traya2_ud` gère les premiers combats, en distinguant le seuil de PV du meneur de groupe et celui d’Atris. Il peut soigner complètement les deux lors de la transition liée à la Servante. Lorsque l’Exilé repousse Atris vers la salle de méditation, `atrruncs.dlg` appelle `a_atrend2(6)` ou `a_atrrun`. Dans les deux chemins, l’ancienne créature est remplacée par une nouvelle `n_darthtraya001`. Cette dernière utilise `k_traya_ud`, qui déclenche `atrend3` sous **10 PV**. Les deux templates de combat `n_darthtraya002` et `001` ont la même base de PV, le même Set et la même CON dans ce module. [Déroulement sur Telos](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Telos).

Pour les **deux segments joués par l’Exilé** à N28, la projection passe de **297 PV par barre à 576 PV à infliger** (`2 × (297 − 9)`). Le combat éventuel de la Servante est une séquence séparée. Le test précédent à **2,89 rounds** mesurait une seule barre. À DPR net constant de 102,7, l’équivalent des deux segments vaut environ **5,61 rounds d’attaque**, avant les transitions. C’est une comparaison de durée plus pertinente pour décider si Atris reste trop courte.

Les templates et l’IA ont ensuite été vérifiés pour **Absorption de vie**. Les essais de hausse des PV de base et la décision sont consignés dans la [fiche d’équilibrage](../documentation/ennemis_et_boss.md#4-ajustement-conditionnel-datris).

## Autres rencontres de l’audit

| Rencontre | Scripts vérifiés | Ce qui influe sur le budget |
|---|---|---|
| **Visas**, `003ebo` | `a_visasarrives`, `k_visas_damage`, `a_visasdefeated` | Transition de reddition lorsque la barre atteint **50 % ou moins**. Sur le repère à 182 PV au N12, le point de bascule est **91 dégâts**, avant dépassement par un gros coup. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Visas) |
| **Trois HK-50**, `261tel` | `hk501`, `k_def_spn_t_drdh`, hooks de dégâts et de mort génériques | Le dialogue déclenche un groupe. Les trois templates utilisent leurs barres propres. Prévoir l’IA et les consommables effectivement portés. Le kit scripté du HK-50 de Péragus est une autre rencontre. [Relevé de Telos](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Polar_Plateau) |
| **Zakkeg**, `402dxn` | `k_zak_spawnin`, `k_zak_death`, `davrel` | Sur dégâts, le script peut faire intervenir Davrel en changeant sa faction. Sur mort, il valide la chasse et traite le dialogue. Une barre pendant l’engagement continu, avec l’aide éventuelle de Davrel. |
| **Matriarche kinrath**, `604dan` | `k_fab_kin_amb_h`, `k_fab_kin_ud`, `brood` | Embuscade et mise en hostilité. Le hook de la Matriarche met à jour le journal à la mort. Les ennemis autour d’elle ajoutent de la pression. |
| **Grande Bête d’Orage**, `902mal` | `k_boss_spawn`, `k_boss_userdef`, `902boss` | Le scénario ferme l’enclos puis rouvre les portes à la mort. Le hook de dégâts ne réinitialise pas la barre. Les dégâts par coup et le cri sont les variables principales pour la survie. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Depths#Storm_Beast_Pen) |
| **Azkul**, `602dan` | `a_azkul_attack`, `k_fab_azkuser`, `k_battle_death` | Combat de groupe. Le hook de dégâts ne déclenche pas de remise à plein. Le script de mort règle la sortie de bataille. Le nombre d’alliés et de mercenaires compte dans le bilan. |
| **Vrook**, `602dan` | `k_fab_vrook_ud`, `a_set_form`, `vrook` | Dialogue et apprentissage sous 50 %, fin à 1 PV. Le maître peut lancer Guérison en combat. Le relevé à N24 donne jusqu’à **70 PV** soignés par utilisation. Ajouter les soins effectivement lancés au budget de sa barre. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Defense_of_Khoonda#Lost_Jedi) |
| **Kavar**, `506ond` | `a_heal_kavar`, `k_fab_kavar_ud`, `kavar` | `a_heal_kavar` le remet à plein avant d’engager le duel. L’apprentissage se déclenche sous 50 % et la fin à 1 PV. La Guérison d’IA après le dialogue de mi-vie est relevée à **31 PV** par utilisation au N25. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Royal_Palace) |
| **Zez-Kai Ell**, `303nar` | `k_zez_ud`, `a_set_form`, `zezkaiel` | Même structure d’apprentissage sous 50 % et de conclusion à 1 PV. Le relevé du duel signale un profil sans pouvoirs de Force, ce qui en fait un point de comparaison avec Vrook et Kavar. [Relevé](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Goto%27s_Yacht) |
| **Vaklu**, `506ond` | `k_fab_vaklu_ud`, `vaklu` | Capitulation sous 20 PV selon les flags et la branche politique. Une autre branche permet un soin intégral lorsque le combat de capitulation est inactif. Ce cas demande un scénario par branche. |

La régénération hors combat des bêtes apex provient d’un passif Overhaul commun. Elle doit entrer dans un scénario où le joueur rompt le combat. [Passif des bêtes](../../../tools/build_scripts.py#L1179).

## Base commune pour le prochain test

Le noyau est `HitPoints = 9`, **classe 1**. On le retrouve notamment chez les HK-50 de Telos, Zakkeg, la Matriarche, Azkul en combat à Khoonda, Vrook, Kavar, Zez-Kai Ell, Atris, la Grande Bête d’Orage et Sion. À N28, pour un template de ce type sans Robustesse native, les coefficients installés donnent **171 + 21 × mod. CON** en Set 4 et **234 + 21 × mod. CON** en Set 5. Avec une CON de 16 à 28, cela donne **234–360 PV** et **297–423 PV** respectivement pour une barre. Nihilus (base 100), Traya (30), ses sabres (38) et le repère de Visas (24, classe 6) ont leurs propres bases.

| Barre de comparaison avec CON 28 | N12 | N20 | N26 | N28 |
|---|---:|---:|---:|---:|
| Set 4 | 144 | 252 | 324 | 360 |
| Set 5 | 171 | 297 | 387 | 423 |

Pour calibrer une **barre simple**, partir de Zakkeg et de la Grande Bête pour le combat individuel, avec Azkul ou la Matriarche pour la pression d’un groupe. Garder Vrook et Kavar comme essais de sensibilité aux soins. Appliquer ensuite le même calcul aux phases des duels finaux et tenir deux comptes, les **PV à retirer par le joueur** et les **rounds d’exposition sans soin**. Une seule barre Set 5 de 297 à 423 PV autorise environ **30–42 DPR nets** pour atteindre dix rounds. Les gros écarts qui subsistent dans ce groupe de référence doivent être cherchés dans les dégâts entrants, la CA, les résistances et la présence d’alliés avant de toucher à la ligne Set 5.
