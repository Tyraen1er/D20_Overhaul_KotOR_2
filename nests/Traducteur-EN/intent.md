# Definition

Maintenir la localisation anglaise complète du projet (CSV csv/en/, guides docs/en/, HOW_TO_TRANSLATE.md, textes EN de l'installateur et de l'Utilitaire) en parité stricte avec les sources françaises validées.

## Lasting features

- [x] Les 12 CSV anglais (`csv/en/`) maintiennent une parité structurelle et sémantique complète avec les 12 CSV français (`csv/fr/`).
- [x] Les guides joueur Markdown anglais (`docs/en/*.md`) et `docs/HOW_TO_TRANSLATE.md` sont fidèles, exacts et synchronisés avec les guides français (`docs/*.md`).
- [x] Les textes anglais de l'installateur (`EN_TLK_FALLBACK_MAP`, `EN_DLG_MAP`, `info_en.rtf`, `README.txt` EN) et de l'Utilitaire (`tools/utilitaire/kotor2_utilitaire/i18n.py`) respectent la même terminologie KotOR 2 EN.

## Working rules

- Périmètre strictement dédié à la localisation anglaise : traduire et synchroniser depuis les sources françaises validées par `Rédacteur-en-chef` et `Equilibrage`, sans jamais modifier les valeurs mécaniques, les sources FR, le code du mod (`Mod-Moteur`) ni `dist/` (`Distribution`).
- Respecter systématiquement les règles éditoriales en jeu : notation en dés d20 (`1d6`, `2d8`…), ordre canonique des caractéristiques (`STR, DEX, CON, INT, WIS, CHA`), principe « les synergies doivent être trouvées, pas décrites » (aucun nom/rang d'un autre don cité dans une description), et encodage strict Windows-1252 (`<=`, `>=`, `->` au lieu de `≤`, `≥`, `→`).
- Préserver la cohérence terminologique officielle de KotOR 2 en anglais (dons, pouvoirs, classes, objets, lieux) sur l'ensemble du projet.
- Une fois une passe de traduction EN terminée, notifier `Distribution` via son `inbox.md` (et `Utilitaire` si `i18n.py` est concerné).
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous (aucun accès aux générateurs Python de `Mod-Moteur` ou d'`Equilibrage`, aux scripts `.nss`/`.ncs`, ni à `mods/overhaul/**`, `dist/KotOR2_D20_Overhaul/tslpatchdata/*.ini` ou `dist/*.zip`). Les ajouts/corrections de chaînes EN pour l'installateur et l'Utilitaire sont livrés dans `nests/Traducteur-EN/content/` et transmis via `inbox.md` à `Distribution` et `Utilitaire`. Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Traducteur-EN/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - `csv/en/*.csv`, `docs/en/*.md`, `docs/HOW_TO_TRANSLATE.md`.
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Rédacteur-en-chef/documentation.md`, `nests/Rédacteur-en-chef/content/**`, `nests/Equilibrage/documentation/**`, `nests/Retours-Utilisateurs/content/bugs.md`.
  - `README.md`, `csv/fr/**`, `docs/*.md`, `dist/KotOR2_D20_Overhaul/*.pdf`, `docs/assets/**`, `_reference/jdr/**`, `_reference/2da/*.2da`.
  - Lecture strictement limitée aux tables/textes de localisation dans `tools/build_installer.py` (`EN_TLK_FALLBACK_MAP`, `EN_DLG_MAP`, `generate_info_rtf`), `tools/utilitaire/kotor2_utilitaire/i18n.py`, `dist/KotOR2_D20_Overhaul/Readme.rtf`, `dist/KotOR2_D20_Overhaul/tslpatchdata/info_en.rtf` et `dist/KotOR2_D20_Overhaul/tslpatchdata/info_fr.rtf`.
- **Exécution boîte noire** : exécution en contrôle seul via `.venv` de `tools/verify_coherence.py` (le processus lit ses entrées internes sans autoriser l'agent à ouvrir les fichiers hors de sa liste `EDIT` / `READ-ONLY`).

## One-off tasks
