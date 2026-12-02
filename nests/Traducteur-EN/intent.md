# Definition

Maintenir la localisation anglaise complète du projet (CSV csv/en/, guides docs/en/, HOW_TO_TRANSLATE.md, textes EN de l'installateur et de l'Utilitaire) en parité stricte avec les sources françaises validées.

## Lasting features

- [x] Les 12 CSV anglais (`csv/en/`) maintiennent une parité structurelle et sémantique complète avec les 12 CSV français (`csv/fr/`).
- [x] Les guides joueur Markdown anglais (`docs/en/*.md`) et `docs/HOW_TO_TRANSLATE.md` sont fidèles, exacts et synchronisés avec les guides français (`docs/*.md`).
- [x] Les textes anglais de l'installateur (`EN_TLK_FALLBACK_MAP`, `EN_DLG_MAP`, `info_en.rtf`, `README.txt` EN) et de l'Utilitaire (`tools/utilitaire/kotor2_utilitaire/i18n.py`) respectent la même terminologie KotOR 2 EN.

## Working rules

- Périmètre strictement dédié à la localisation anglaise : traduire et synchroniser depuis les sources françaises validées par `Rédacteur-en-chef` et `Equilibrage`, sans jamais modifier les valeurs mécaniques, les sources FR, le code du mod (`Mod-Moteur`) ni `installer/`/`dist/` (`Distribution`).
- Respecter systématiquement les règles éditoriales en jeu : notation en dés d20 (`1d6`, `2d8`…), ordre canonique des caractéristiques (`STR, DEX, CON, INT, WIS, CHA`), principe « les synergies doivent être trouvées, pas décrites » (aucun nom/rang d'un autre don cité dans une description), et encodage strict Windows-1252 (`<=`, `>=`, `->` au lieu de `≤`, `≥`, `→`).
- Préserver la cohérence terminologique officielle de KotOR 2 en anglais (dons, pouvoirs, classes, objets, lieux) sur l'ensemble du projet.
- Une fois une passe de traduction EN terminée, notifier `Distribution` via son `inbox.md` (et `Utilitaire` si `i18n.py` est concerné).
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

## One-off tasks
