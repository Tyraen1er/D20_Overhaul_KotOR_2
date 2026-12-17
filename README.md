# Star Wars: KotOR II — D20 Overhaul

Refonte complète d20 de **Star Wars: Knights of the Old Republic II — The Sith Lords** (compatible TSLRCM), disponible en **français** et en **anglais** via installateur multilingue TSLPatcher.

![D20 Overhaul](docs/assets/D20%20Overhaul%20Thumbnail.jpg)

## Pour les joueurs

- **Installer le mod** : récupérer l'archive `.zip` sur les pages de release (ou exécuter `tools/build_installer.py -z` pour la générer dans `dist/` sous ses deux formes : dossier décompressé `dist/KotOR2_D20_Overhaul/` et archive `dist/KotOR2_D20_Overhaul_v*.zip`, puis lancer `INSTALL.exe` en choisissant Français ou English).
- **Utilitaire compagnon (`Kotor2_D20_Overhaul_Utilitaire.exe`)** : inclus dans la release pour convertir une sauvegarde entre **Vanilla (TSLRCM)** et **D20-Overhaul** ou effectuer une **réinitialisation (Respec) complète** de n'importe quel personnage du niveau 1 au niveau cible sans toucher à son XP (renommage et multiclassage libres, avec **sauvegarde de secours horodatée automatique** avant toute écriture).
  - *Recommandation mise à jour :* il est **recommandé d'utiliser l'utilitaire de Respec après une mise à jour du mod dès qu'une classe a été modifiée** (ex. la **Refonte Droïdes** en v1.2).
- **Guides du joueur** (les versions PDF sont générées localement dans `dist/KotOR2_D20_Overhaul/` et incluses dans chaque release `.zip`) :
  - 🇫🇷 [Guide du Joueur (FR)](docs/README.md) · [Mémento Builds (FR)](docs/MEMENTO_BUILDS.md)
  - 🇬🇧 [Player Guide (EN)](docs/en/README.md) · [Build Cheatsheet (EN)](docs/en/BUILD_CHEATSHEET.md)
- **Contribuer à une traduction** : voir [`docs/HOW_TO_TRANSLATE.md`](docs/HOW_TO_TRANSLATE.md).

## Architecture du dépôt

| Dossier | Rôle |
| :--- | :--- |
| [`csv/fr/`](csv/fr/) & [`csv/en/`](csv/en/) | Tables CSV de référence (couche utilisateur FR et localisation EN) |
| [`assets/`](assets/) | Assets personnels du mod (ex. icônes custom de dons dans `assets/icones_dons/`) |
| [`tools/`](tools/) | Pipeline Python de build, simulation DPR (`dpr_check.py`), génération PDF, vérification (`verify_overhaul.py`) et chemins centralisés (`paths.py`) |
| [`docs/`](docs/) | Guides du joueur FR/EN (sources Markdown) et ressources visuelles (`docs/assets/`) |
| `dist/` *(ignoré par Git)* | Livrables générés sous 2 formes : dossier décompressé (`dist/KotOR2_D20_Overhaul/`, incluant PDF, `INSTALL.exe`, `tslpatchdata/`, utilitaire) et archive finale `.zip` |
| `mods/` *(ignoré par Git)* | Sorties de build intermédiaires locales (`mods/overhaul/`) |
| [`_reference/`](_reference/) | Ressources vanilla extraites (`2da/`, `scripts/`), analyses KotOR 2 (`analyses_kotor/`), références Star Wars d20 (`jdr/`) et outils tiers |
| [`nests/`](nests/) | Organisation interne par domaines (design, moteur, utilitaire, lore/distribution, retours joueurs) |

## Chaîne de build & vérification (développeurs)

Toutes les commandes utilisent l'environnement virtuel local `.venv` (Python 3.14 + `pykotor` patché — voir les notes techniques dans [`nests/Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md`](nests/Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md)) :

```powershell
.\.venv\Scripts\python.exe tools\build_overhaul.py    # Génère les .2da et dialog.tlk -> mods/overhaul/
.\.venv\Scripts\python.exe tools\build_items.py       # Génère les .uti / .dlg -> mods/overhaul/Override/
.\.venv\Scripts\python.exe tools\build_scripts.py     # Compile les .nss -> .ncs (nwnnsscomp C++)
.\.venv\Scripts\python.exe tools\build_enemies.py     # Applique les profils ennemis (.utc)
.\.venv\Scripts\python.exe tools\build_pdf.py         # Génère les 4 guides PDF -> dist/KotOR2_D20_Overhaul/
.\.venv\Scripts\python.exe tools\build_installer.py -z # Assemble dist/KotOR2_D20_Overhaul/ + archive dist/*.zip
.\.venv\Scripts\python.exe tools\verify_overhaul.py   # Suite de vérification technique complète
.\.venv\Scripts\python.exe tools\verify_coherence.py  # Contrôle de cohérence pré-release (CSV, guides, PDF, dist)
```

Simulateur d'équilibrage DPR :

```powershell
.\.venv\Scripts\python.exe tools\dpr_check.py --selftest
.\.venv\Scripts\python.exe tools\dpr_check.py --feats "Duel 3,Spécialisation Arme Laser 3,Coup critique 3"
```

## Organisation & notes de maintenance

- Ce projet est organisé avec [Trieste](https://trieste.app/) (`https://trieste.app/`), un logiciel gratuit (gestionnaire de projet et IDE de bureau) pensé pour travailler avec plusieurs agents de code en parallèle. Le travail est découpé par domaine dans [`nests/`](nests/) : chaque nid contient le périmètre, les règles et la documentation de son sujet, et héberge une conversation d'agent dédiée.
- Cette organisation est recommandée si vous souhaitez reprendre ou contribuer au mod avec des LLMs : chaque agent repart directement de l'état à jour de son sujet au lieu de tout redécouvrir. Elle n'est pas nécessaire pour compiler ou jouer au mod.
- [`nests/Organisateur/documentation.md`](nests/Organisateur/documentation.md) cartographie les responsabilités de chaque nid, et [`nests/GUIDE.fr.md`](nests/GUIDE.fr.md) explique le fonctionnement des nids.
