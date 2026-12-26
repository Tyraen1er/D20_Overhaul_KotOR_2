# Affichage des Critiques massifs après migration

Le [générateur](../../../tools/build_items.py) lit le [manifeste](../../../mods/overhaul/critical_migration.json) et ajoute des libellés FR et EN aux **74 modèles hors CSV**. Le manifeste couvre **107 modèles et 109 propriétés**. Les 33 modèles référencés dans le CSV Améliorations gardent leurs propres libellés.

| Modèles hors CSV | Nombre | Affichage ajouté |
|---|---:|---|
| Arme avec un bonus intrinsèque | 17 | Montant fixe tiré de la propriété de l’arme. Exemple `w_blaste_30`, +1d8. |
| Cristal `qcrystal_1_0` à `qcrystal_9_0` | 9 | Bonus fourni par le composant. Les deux entrées de coût de `qcrystal_8_0` et de `qcrystal_9_0` donnent respectivement +3d8 et +3d10. |
| Arme avec bonus conditionné par un emplacement d’amélioration | 48 | Montant avec la mention « si composant monté » en FR ou « with component installed » en EN. |

Pour retrouver la liste, prendre les `resref` uniques du manifeste absents de la colonne `ResRef` du CSV, sans distinguer la casse. `upgrade_type = 255` désigne ici une propriété inconditionnelle sur le modèle qui la porte. La table `upgrade.2da` identifie les neuf modèles de composants hors CSV.

L’écriture porte uniquement sur `DescIdentified`. Le texte d’origine est conservé dans chaque langue. Pour les neuf cristaux, il est repris des TLK, avec le StrRef et le jeton natif `<FullName>`. Le vérificateur n’autorise ce jeton que dans le texte d’origine de ces cristaux et contrôle séparément les montants et les conditions des 74 lignes bilingues. Une seconde génération conserve les mêmes octets. Les 33 modèles du CSV restent identiques octet pour octet.

Le calcul de la ligne native « chances de coup critique » recherche explicitement la propriété 49 pour son complément de dégâts. Les marqueurs gardent le nom (StrRef 712) et la table de coûts de la propriété d’origine, mais le formateur de cette ligne ne les repère plus. L’audit porte sur cette ligne et la description statique, sans conclure au rendu de chaque panneau de propriétés. Le générateur d’armes ajoute déjà en FR et EN la plage et le multiplicateur du mod, y compris la plage avec Acéré. [Générateur](../../../tools/build_items.py#L1660) · [Audit du formateur](../../Patch-Binaire/content/critique_affichage_et_impact_aspyr_2026-12-14.md#doù-viennent-les-deux-textes)
