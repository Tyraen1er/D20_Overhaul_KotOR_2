# Critiques, Défense et rencontres du 26 décembre

Les probabilités sont calculées par frappe. Les résultats en jeu proviennent des relevés de Test et du joueur.

## Confirmation des critiques

**Décision validée le 26 décembre.** Le prototype confirme une menace ordinaire si `d20 + Attaque estimée de la frappe + bonus de Juyo ≥ GetAC(cible)`. Le bonus de Juyo vaut +4 avec la forme active et un sabre principal valide. Le banc compilé couvre 120 faces, notamment les taux de 55 %, 75 % sous Juyo, 0 % et 100 %. La comparaison frappe par frappe avec le journal reste en attente des relevés de Test, en particulier sur les armes améliorées. [Implémentation et écarts attendus](../../Mod-Moteur/content/implementation_d2_2026-12-26.md).

Une menace ordinaire confirme si `d20 + Attaque de la frappe + Juyo ≥ Défense contre cette frappe`. Juyo vaut +4 uniquement si la forme est active avec un sabre principal valide. Pas d’échec ou de réussite automatique sur 1 ou 20. Sur les 20 faces, +24 contre 34 donne 55 %, puis 75 % avec Juyo. +15 contre 36 donne 0 % et +35 contre 36 donne 100 %. À +24 contre 34 avec 10 points ignorés par le contact, ce dernier peut donner 95 % à bonus identique.

Pour la version portable, employer `GetAC(cible)` et un bonus estimé. La CA naturelle revient dans le calcul. La Défense générique peut rester trop haute face à un attaquant non perçu. La main d’une arme double, le don précis sur une frappe et le bonus final restent incertains. Le premier d20 de l’attaque reste inaccessible. Ce choix porte uniquement sur la confirmation après menace.

### Importance de l’équipement

Exemple du Gardien à deux sabres de la [revue DPR](../../../tools/dpr_review.py), N26 contre 44 CA. La main directrice modélisée atteint +44, dont +4 de lentille `u_l_lens_13`, +3 de cristal `u_l_crys_16` et +2 du reste de l’équipement. Les deux améliorations portent bien la propriété 38 avec ces valeurs dans le build. Les résultats ci-dessous font varier uniquement ce qu’un estimateur saurait lire, à équipement porté identique.

| Bonus pris en compte | Attaque | Confirmation | Avec Juyo et sabre |
|---|---:|---:|---:|
| Tous les bonus du modèle | +44 | 100 % | 100 % |
| Les deux améliorations manquent | +37 | 70 % | 90 % |
| Tous les bonus directs d’équipement manquent | +35 | 60 % | 80 % |

Ce risque est chiffré sur un modèle. Il ne prouve ni le bonus exact du journal ni une erreur déjà mesurée du futur prototype. Un point manquant peut coûter 5 points de confirmation. À 25 % de menaces par touche, passer de 100 % à 60 % de confirmation ramène les critiques de 25 % à 15 % des touches éligibles.

1. Relever à `OnAttacked` l’arme, la cible, la forme et les mains identifiables. Rapprocher ces données de `OnDamaged`. Signaler les rapprochements ambigus en diagnostic. Le dernier don de round peut être périmé.
2. Partager le calcul des passifs et des corrections par main avec le script existant. Compter une fois le remplacement FOR → DEX. Pour Ambidextrie II, les corrections du build sont +2/+6 sur −6/−10, soit −4/−4 avant équilibrage de l’arme. À FOR −1, le correctif Échani attendu vaut `mod. DEX + 1`. Une ligne « FOR −1 » isolée ne tranche donc pas [BUG-011](../../Retours-Utilisateurs/content/bugs.md#bug-011--ambidextrie--techniques-echanis--malus-main-gauche--10-conservé-et-modificateur-de-for-négatif-encore-appliqué).
3. Exploiter les montants certains des modèles d’objets connus. Pour les améliorations montées, étudier avec Mod-Moteur des marqueurs de lecture en complément des propriétés natives, par analogie avec les [Critiques massifs](../../../tools/build_items.py#L2605). Vérifier montage, retrait et sauvegarde avant de compter dessus. Un booléen de présence ne donne aucun montant.
4. Pour la validation, viser l’égalité sur l’attaque ordinaire contrôlée et signaler tout écart supérieur à un point sur `Attaque − Défense`. C’est un seuil proposé. Comparer les deux entrées séparément pour détecter les erreurs qui se compensent. Une capture du journal avec arme nue puis améliorée, Juyo et alternance attaque ordinaire / manœuvre à deux armes suffit pour ce premier tri. Ajouter l’arme double si elle emprunte un calcul distinct. Conserver immunités, exceptions garanties, contrôles sur menace et effets sur critique confirmé. Aucun tirage massif en jeu n’est utile pour revérifier la règle du dé.

## Défense

**Décision validée le 26 décembre.** Ambidextrie donne +2/+4/+6 en esquive sous le plafond partagé de +10. Échani III compense la DEX bloquée dans ce même poste en se fondant sur la limite effective de l’armure. Le correctif doit prendre en compte l’ajustement intrinsèque et celui de la sous-couche montée. Les descriptions en jeu et le manuel expliqueront le plafond partagé.

### Une explication vérifiable du +6 fixe

Dans [BUG-012](../../Retours-Utilisateurs/content/bugs.md#bug-012--ambidextrie-iii--le-bonus-de-défense-6-ca-ne-se-cumule-pas-avec-les-bonus-de-défense-des-armesaméliorations), il faut distinguer le **gain** de CA et la **valeur totale** du poste. L’[émulation](../../Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md#L161) donne +8 puis +10 sans autre source d’esquive. Si +4 sont déjà consommés, par exemple par la [parade passive du pouvoir 163](../../../tools/build_scripts.py#L1263), il reste exactement +6. À comparer à deux armes sans bonus défensif, même forme et mêmes autres effets.

| Esquive préexistante | Armes neutres | Deux +4 | Ambidextrie III et armes neutres | Ambidextrie III et deux +4 |
|---|---:|---:|---:|---:|
| 0, poste total | 0 | 8 | 6 | 10 |
| 4, poste total | 4 | 10 | 10 | 10 |
| 4, gain sur le témoin sans don | 0 | **6** | **6** | **6** |

Ce scénario reproduit arithmétiquement les écarts du récit. Si le joueur lit **+6 au total** dans le poste, cette piste échoue. Demander la CA totale de référence, celle des trois variantes, les effets actifs et les objets exacts avant de conclure à une anomalie de main gauche.

### Comparaison des options

[Matrice de 432 cas](defense_2026-12-26.csv). Les colonnes donnent **CA / chance que le boss touche**. Les lignes portent sur `a_medium_08` (8 CA, plafond DEX +4, propriété +2), deux sabres défensifs et Armure Tactique III. A désigne Ambidextrie III, E désigne Techniques Echanis III. « Ensemble » sort A et E du plafond. Les deux façons de le faire coïncident face à un ennemi perçu.

| Étalon et dons | Actuel | A partagé | A en déflexion | E à l’établi | Ensemble |
|---|---:|---:|---:|---:|---:|
| N16 · A seul | 38 / 55 % | 41 / 40 % | 44 / 25 % | 38 / 55 % | 44 / 25 % |
| N16 · E seul | 38 / 55 % | 38 / 55 % | 38 / 55 % | 41 / 40 % | 41 / 40 % |
| N16 · A et E | 38 / 55 % | 41 / 40 % | 44 / 25 % | 41 / 40 % | 47 / 10 % |
| N26 · A seul | 42 / 90 % | 45 / 75 % | 48 / 60 % | 42 / 90 % | 48 / 60 % |
| N26 · E seul | 42 / 90 % | 42 / 90 % | 42 / 90 % | 48 / 60 % | 48 / 60 % |
| N26 · A et E | 42 / 90 % | 45 / 75 % | 48 / 60 % | 48 / 60 % | 54 / 30 % |

- **Accès au N16.** Pour la Sentinelle monoclassée, les premiers choix à partir du N15 tombent aux N16 et N17 dans `featgain.2da`. E III et Tactique III ensemble constituent donc une projection au N16. Avec E III et Tactique **II**, les deux émetteurs et la propriété d’armure suffisent déjà à atteindre +10. Les chiffres de CA et de toucher du tableau restent identiques. La RD et l’absorption des boucliers diffèrent.
- **Élites.** Au N26 contre +32, A et E donnent 55 % de touches aujourd’hui, 40 % avec A partagé, 25 % avec A entièrement déplacé, 5 % en sortant les deux bonus. Sur `a_medium_07`, la sortie des deux donne 53 CA et 35 % face au boss. Sur les deux armures, sans émetteurs et avec Tactique III, l’esquive de base +5 laisse encore cinq points au total des dons. Le partage d’A ne change rien aux +2/+4/+6 quand ils tiennent déjà sous le plafond.
- **Attaquant non perçu.** Quand l’esquive et la DEX positive sont perdues, sur la seconde armure au N26 avec A et E, on obtient 28 CA aujourd’hui, 31 avec A partagé, 34 avec A en déflexion et E à l’établi, 40 avec la déflexion commune. Face à +32, cela donne 95 %, 95 %, 95 % et 65 % de touches. La déflexion commune protège même la DEX excédentaire par surprise. Une déflexion externe supérieure peut aussi remplacer celle du mod.
- **Sauvegarde de Test.** Avec l’offset fixe de +4 déduit du [relevé en jeu](audit_retours_joueur_2026-12-20.md#6-techniques-echanis-iii--vérifier-la-ca-totale), la simulation retrouve 28/28 et 31/31 avant E III puis 36/36 à DEX +13. Avec Tactique III, lever le plafond de DEX seul sans sabres défensifs donne 39/40. Avec deux +4 et A III, la situation actuelle donne 36/36, le partage 39/39, A entièrement déplacé 42/42 et la sortie complète des deux bonus **50/51**. Ces derniers chiffres sont des projections.

### Gain de chaque rang d’Ambidextrie

Sentinelle N26 avec deux sabres, `a_medium_08` et Armure Tactique III, sans Échani, forme ni autre effet. Aux 32 points de CA hors esquive s’ajoutent +2 de propriété d’armure et +3 de Tactique. Chaque émetteur défensif `u_l_emit_12` demande +4. Le tableau donne la CA totale contre un adversaire perçu. La variante répartit chaque rang entre +1 esquive et +1 déflexion.

| Émetteurs défensifs | Règle | Sans don | I | II | III |
|---|---|---:|---:|---:|---:|
| 0 | Actuelle | 37 | 39 | 41 | 42 |
| 1 | Actuelle | 41 | 42 | 42 | 42 |
| 2 | Actuelle | 42 | 42 | 42 | 42 |
| 0 | Partage | 37 | 39 | 41 | 43 |
| 1 | Partage | 41 | 43 | 44 | 45 |
| 2 | Partage | 42 | 43 | 44 | 45 |

Au rang III, le deuxième émetteur apporte zéro CA dans les deux règles sur ce profil. Le partage augmente surtout la protection des personnages déjà au plafond. Au N16, avec deux émetteurs +3 et Tactique III, une élite à +23 toucherait sur 15 % des frappes au lieu de 30 %. Au N26, avec deux +4, une élite à +32 passerait de 55 % à 40 %. Les rangs II et III améliorent déjà l’Attaque des deux mains de deux points chacun. Le maintien du plafond permet au joueur d’employer ses emplacements d’émetteur pour d’autres effets dès que sa Défense lui suffit. [Calcul des bonus par main](../../../tools/build_scripts.py#L1500).

### Plafond réel de DEX

Le [script](../../../tools/build_scripts.py#L1163) soustrait la limite de la base. La propriété 68 la relève sur cinq armures et cinq sous-couches. Exemple vérifié dans `a_medium_05.uti` avec DEX +13, plafond +5 augmenté de +4, et propriété de Défense +1. Le moteur admet +9. Échani doit compenser +4. Le script demande +8. Sans autre esquive, le surplus effectif vaut +4, avec Tactique III il tombe à +2 après écrêtage. Les armures du test initial n’ont pas cette propriété intrinsèque.

Mod-Moteur doit identifier l’ajustement intrinsèque et celui de la sous-couche montée, puis soustraire la limite effective une seule fois. Vérifier une armure sans ajustement, une armure avec ajustement intrinsèque et les états avant montage, après montage et après retrait d’une sous-couche. Utiliser une DEX assez élevée pour déclencher la compensation et assez de marge sous +10 pour voir l’erreur éventuelle.

### Méthode de calcul

La matrice prend `dpr_review.setup_char` sans équipement automatique, `make_enemy`, `dpr_check.effective_stats` une fois et `hit_probability` pour la touche ordinaire, bornée à 5–95 %. La Sentinelle a CA de classe +6/+10 et mod. DEX +6/+9, ou +7/+10 avec E III selon le modèle. Boss +28/+39 et élites +23/+32. Les émetteurs sont `u_l_emit_09` (+3 chacun, établi N15) puis `u_l_emit_12` (+4 chacun, N20). Les valeurs d’armure viennent des UTI et de `baseitems.2da` générés. Aucun autre effet, forme ou buff.

Calcul appliqué séparément de la CA standard de `dpr_check`, qui suppose encore la DEX libérée et le maximum entre certains effets. Pour chaque configuration, partir de 10 + CA de classe + base d’armure + DEX admise. Ajouter au plus 10 d’esquive nette, comprenant propriété d’armure, Tactique, émetteurs et parts de A et E restées dans ce poste. Ajouter la déflexion. La colonne non perçu retire DEX et esquive. Les codes `A_partage`, `A_deflexion`, `E_etabli`, `EA_separes`, `EA_deflexion` désignent respectivement moitié de A en déflexion, tout A en déflexion, plafond de DEX levé, ces deux dernières options combinées et une déflexion unique pour A + E.

## Rencontres

### Les Soleils Jumeaux

**Priorité des rencontres.** Retoucher localement le duel de Nar Shaddaa si la pression est confirmée. Garder un chemin de victoire frontal pour Atton Voyou. Le [catalogue](audit_rencontres_2026-12-13.md) et les deux UTC du build identifient `306nar/n_twilekf004` et `005`, Set 3, avec Coup critique III, Combat à deux armes III, Attaque conjuguée III, deux brassards `a_shield_06` et deux médipacs avancés par sœur. Leur marqueur `ov_hide_sith_l1` les rend sensibles à une modification générale des Sith.

Le don natif 192 promet **+6 Attaque** quand un allié combat la même cible, d’après `feat.2da` et le TLK FR du build. La colonne vanilla du CSV le décrit différemment. Vérifier ce bonus dans le détail du jet contre Atton. Le « 44+ » du joueur peut inclure le dé. Si le bonus fixe vaut vraiment +44, le passer à +38 laisse **95 %** contre 40 CA. À +36, retirer six points ramènerait les touches de 85 % à 55 %. Le retrait du don seul peut donc être insuffisant.

Le joueur rapporte 50–60 dégâts par sœur et par round. Avec 161 PV de référence et 70 points de bouclier entièrement utiles, 100–120 dégâts nets par round épuiseraient cette réserve en **1,93–2,31 rounds** sans soin. Le modèle suivant utilise l’Exilé N26 et Atton Voyou N23, 201 PV projetés par sœur, CA 44 rapportée, RD 0, sans sournoise, soins, contrôle ni absorption adverse. Le niveau du joueur est inconnu. Ces temps favorables illustrent la difficulté à éliminer la première sœur.

| Atton | DPR contre CA 44 | Rounds jusqu’à la première élimination | Avec CA 40 |
|---|---:|---:|---:|
| Répéteur lourd | 62,8 | 3,20 | 2,45 |
| Répéteur lourd tactique | 45,7 | 4,40 | 3,30 |
| Vibrolame en Duel | 40,7 | 4,94 | 3,90 |
| Deux disrupteurs | 26,4 | 7,61 | 5,58 |

Même une réduction de 4 CA laisse l’ouverture dangereuse. Si les deux sœurs saturent le toucher, essayer d’abord de décaler leur pression. Une sœur attaque pendant que l’autre se protège, puis elles se rejoignent. Si le bonus de groupe est décisif, réduire Attaque conjuguée localement. Évaluer le temps pour faire tomber la première sœur avec un tireur et un combattant de mêlée sans conversion ni recours au comptoir. Conserver leur danger individuel.

Le bouclier de duel échani du build a 130 points contre blaster et électricité (ligne 12 de `forceshields.2da`, masque 4224). La [routine de référence](../../../_reference/scripts/k_inc_generic.nss#L1843) tente une activation puis pose un indicateur. Deux brassards ne garantissent pas deux activations. Comparer les actions d’ouverture et les paquets absorbés dans le journal avant de retoucher l’équipement.

### Tombeau de Freedon Nadd et Korriban

Les [profils](audit_rencontres_2026-12-13/profils.csv) et [scripts de rencontre](audit_rencontres_2026-12-13/scripts.csv) distinguent l’arsenal du comportement de l’IA. Les modèles disponibles dans le build ont été relus directement. Les pouvoirs listés sont ceux des fiches de créature avant scripts de scène.

| Groupe | Constat | Première intervention proposée |
|---|---|---|
| Dxun, `411dxn` | `sith_warrior` et `001` n’ont ni pouvoir ni les trois manœuvres de mêlée. Les `ritual_follower` ont 250 PF de fiche et des manœuvres, aucun pouvoir connu. Les sept placements de `g_darkjedi01_e3` disposent de Poussée, Stase et Vitesse. | Donner à un officiant une ouverture de contrôle ou de protection. Vérifier les ordres d’attaque de `a_ritual_sc_2`. Éviter trois contrôles simultanés sur le détachement. |
| Korriban, `702kor` | Les assassins examinés ont seulement Absorption de Force. Le Sion de l’Académie possède déjà six pouvoirs, dont Cri de Force et Drain de vie, ainsi que des manœuvres. | Contrôler ses PF réels, la première action libre et le temps avant le seuil de `k_sion_ud`. Essayer un Cri à l’ouverture si la scène le permet. Préserver la fuite et le duel final. |
| Vision, `711kor` | `revan_fake` possède 32 pouvoirs, dont Immunité à la Force. | Témoin pour comparer les priorités d’action. |

Le [script de combat](../../../tools/build_scripts.py#L2242) propose Absorption sous 30 % de PF si le pouvoir est connu. La [routine de référence](../../../_reference/scripts/k_inc_generic.nss#L292) peut privilégier une attaque directe. Cela ne démontre pas le comportement des acteurs du journal. Cibler les ouvertures de scène, conserver l’IA générale et les valeurs des familles pendant ce premier essai.

### Reproduction des comparaisons

`dpr_check.py --selftest` et `dpr_review.py --phase all` ont été exécutés. Pour la sensibilité critique, conserver la configuration sélectionnée par la revue, calculer une fois le bonus de caractéristique dans `evaluate` et isoler la contribution directe des améliorations et de `gear_attack`. Pour Atton, utiliser les [presets Voyou](presets_atton_mono.toml) avec la commande suivante, puis remplacer 44 par 40. Seuls les résultats offensifs sont utilisés. La survie automatique de cette commande correspond à l’attaquant étalon.

```powershell
.\.venv\Scripts\python.exe -X utf8 tools/balance.py 'atton*' --presets nests/Equilibrage/content/presets_atton_mono.toml --levels 26 --xp-ratio 0.8 --boss etalon --hp 201 --ca 44 --rd 0 --sneak 0 --assassin-crit 0
```
