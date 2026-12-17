# Déploiement FR du 14 décembre 2026

Le [lot local horodaté](../../../mods/overhaul/_deploiements_locaux/20261214-022054/) a été installé le 14 décembre à 02:24, heure locale, dans `C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II`, après le feu vert d’Organisateur. Les seules écritures dans Steam portent sur `dialog.tlk` et les fichiers `Override` du manifeste. L’exécutable, le journal, les archives de modules et les sauvegardes ont été laissés en place. Le jeu n’a pas été lancé.

## Contenu et vérification

- [Manifeste](../../../mods/overhaul/_deploiements_locaux/20261214-022054/manifest.json) avec empreintes SHA-256, 454 ressources remplacées, dont le TLK FR, et 14 ajouts. Les 774 ressources du build déjà identiques et les 2 617 fichiers `Override` hors lot sont exclus de la copie. Le lot utilise les ressources générées directement.
- Les 440 UTI en collision ne diffèrent que par `DescIdentified`. L’UTC de Hanharr dans l’Override provient du donneur TSLRCM. Par rapport à cette version, la copie livrée change seulement DEX 13→14 et SAG 12→10. Les huit autres UTC de compagnons organiques sont ajoutés.
- Le préfixe TLK de référence est strictement identique côté Steam et côté build. Sur la partie ajoutée par le mod, six entrées changent et une entrée est ajoutée. Le contrôle de 776 ressources 2DA/GFF inchangées ne trouve qu’une référence à ces six entrées, la description d’Esquive Totale dans `feat.2da`. Les décalages de résistances sont accompagnés de la table `iprp_resistcost.2da`.
- `verify_overhaul.py` passe 334 contrôles, dont les descriptions bilingues, les bases d’arme et les compagnons. [Vérification recompilable](../../../mods/overhaul/_deploiements_locaux/20261214-022054/verifier_build.py) de dix NCS, avec égalité binaire des sorties, Ataru 300, Duel 251–253 et Tir Assassin III 280. L’apprentissage et les conditions du dialogue Ataru sont dans ce lot.
- Le fichier `baseitems.2da` présent avant la copie correspondait à l’empreinte de la variante B du banc. Le fichier installé rétablit **19–20 ×2** pour la vibrolame et le pistolet blaster et **20 ×3** pour le fusil disrupteur et sa variante 1M. La neutralisation générale reste dans son banc isolé.

## Sauvegardes et procédure

[Sauvegarde des ressources](../../../mods/overhaul/_deploiements_locaux/20261214-022054/backup/resources/) des 454 destinations existantes. [Copie des sauvegardes](../../../mods/overhaul/_deploiements_locaux/20261214-022054/backup/safeguards/) des dossiers locaux, Cloud, LocalVault et du dossier Steam de cette application. Le dossier local `saves` est vide. 21 fichiers Cloud, deux fichiers LocalVault et le cache Steam ont été copiés et vérifiés.

Le [déployeur](../../../mods/overhaul/_deploiements_locaux/20261214-022054/deploiement.py) a vérifié la fermeture du jeu et les empreintes avant copie. Pour un retour à l’état qui précédait le déploiement, le répertoire `backup/resources` reproduit les chemins relatifs à la racine du jeu. Le manifeste désigne par `old_sha256: null` les 14 ajouts absents avant déploiement. Un retour arrière doit vérifier leurs empreintes installées avant de les retirer. Cette restauration ramènerait `baseitems.2da` à la variante B. Le témoin des plages d’avant le banc se trouve dans `mods/overhaul/_test_critiques_natifs/20261213-233036-148/temoin`. Les sauvegardes de jeu disposent d’une copie à part dans `backup/safeguards`.

## Relecture dans Steam

Le [contrôle après copie](../../../mods/overhaul/_deploiements_locaux/20261214-022054/verification_apres_copie.json) valide par empreinte les 1 242 ressources du lot et les 24 fichiers de sauvegarde, de personnage et de métadonnées. Les 2 617 fichiers Override hors lot sont toujours présents. L’empreinte du binaire après copie reste celle du reset fourni par Patch-Binaire.

Les dix NCS contrôlés sont lus dans l’Override réel. `spells.2da` associe la nouvelle ligne 300 à `ov_ataru_use`, dont le NCS appelle `SetCurrentForm`. La ligne native 261 est masquée. Les scripts d’apprentissage et de dialogue contiennent l’ID 300. Les scripts de dégâts contiennent aussi les IDs 251–253 pour Duel et 280 pour Tir Assassin III.

`w_melee_05.uti` donne la plage de base **19–20 ×2** et **17–20 ×2 avec Acéré** en FR et EN. Le tranchant en mullinine `u_m_edge_03.uti` comporte la propriété Acéré 28. Les deux UTI conservent leurs listes de propriétés et niveaux d’amélioration antérieurs. Ces contrôles concernent les modèles installés. Restent à observer en jeu l’actualisation de la fiche après montage et retrait, les objets déjà acquis, la migration d’une sauvegarde sous Ataru natif, les déclenchements distincts de Duel et Tir Assassin III et le reset au premier combat.
