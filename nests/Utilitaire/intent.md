# Definition

Développeur externe responsable des outils compagnons hors-jeu du mod : scripts d'édition de sauvegardes, convertisseur de sauvegardes Vanilla/D20-Overhaul, assistant de Respec (.exe) et futurs utilitaires externes.

## Lasting features

- [x] Un exécutable Windows autonome (`.exe`) propose deux actions distinctes : **Conversion de sauvegarde** (porte sur toute la sauvegarde sans nécessiter de sélectionner un personnage : Exilé, tous les compagnons et objets, Vanilla/TSLRCM ↔ D20-Overhaul, automatisée au maximum en mettant en suspens les dons non convertibles — avec cascade si un don choisi avait été pris à un niveau ultérieur — et, vers Vanilla, remplacement des objets custom par leur équivalent s'il existe ou suppression avec remboursement du prix d'achat et récapitulatif affiché) et **Respec** (porte sur un personnage sélectionné).
- [x] L'assistant de Respec permet de reconstruire l'Exilé ou n'importe quel compagnon présent du niveau 1 jusqu'au niveau souhaité — avec possibilité de **gagner ou perdre des niveaux sans modifier la quantité d'XP** (permettant ainsi de re-level-up en jeu après une perte de niveau) et de **renommer le personnage** — en pré-sélectionnant les choix existants (et en conservant par défaut le niveau exact de prise de la classe de prestige lorsqu'il est enregistré).
- [x] L'interface est bilingue **anglais et français** (**anglais par défaut**, textes centralisés).
- [x] Toute écriture sur une sauvegarde est précédée d'un backup complet horodaté automatique.

## Working rules

- Périmètre strictement externe au jeu et au code du mod : aucune injection DLL, aucune modification des générateurs de `Mod-Moteur` ni de `installer/`/`dist/`.
- S'appuyer sur `pykotor` pour la manipulation native des formats KotOR 2 (`SAVEGAME.sav`, `PARTYTABLE.res`, `GLOBALVARS.res`, `.utc`, `.2da`, `dialog.tlk`) et lire dynamiquement les tables `.2da` de l'installation du joueur.
- Interface graphique construite avec `PySide6` (Qt Widgets uniquement), avec mention de licence LGPLv3 dans la distribution.
- Coordonner via `inbox.md` avec `Mod-Moteur` pour les mappings techniques d'IDs/items custom, avec `Rédacteur-en-chef` (FR) et `Traducteur-EN` (EN) pour la relecture des textes d'interface, et livrer les binaires prêts à distribuer à `Distribution`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous. Pour tout besoin hors liste, passer par `inbox.md`. Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Utilitaire/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - `tools/utilitaire/**` (propriété exclusive, incluant `kotor2_utilitaire/i18n.py`, `tests/`, `build_exe.py`, `build/`, `dist/`, `logs/`).
  - Sous-dossiers temporaires de tests dans `%TEMP%` et, uniquement sur sauvegarde ou copie explicitement désignée par l'utilisateur, le dossier cible et son `_backups_d20_overhaul/`.
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Mod-Moteur/documentation.md`, `nests/Mod-Moteur/documentation/**`, `nests/Equilibrage/documentation.md`, `nests/Equilibrage/documentation/**`, `nests/Traducteur-EN/content/**`.
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/KSE_353/**`, `mods/overhaul/**`, `csv/fr/**`, `csv/en/**`, `_reference/**`.
  - Hors dépôt : installation KotOR 2 Steam (`Override/**`, `chitin.key`, `data/*.bif`, `dialog.tlk`, `saves/**`, `cloudsaves/**`).
- **Exécution boîte noire** : exécution via `.venv` des tests unitaires, de `tools/utilitaire/run.py` et du build PyInstaller `tools/utilitaire/build_exe.py` (avec cache PyInstaller dirigé sous `tools/utilitaire/build/`).

## One-off tasks

*(Toutes les tâches de la v1.0 sont accomplies ; binaire transmis à `Distribution`.)*
