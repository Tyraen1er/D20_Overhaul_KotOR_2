# Documentation — Localisation Anglaise (`Traducteur-EN`)

## 1. Périmètre des fichiers

- **CSV en jeu (`csv/en/`)** : les 12 fichiers `Kotor 2 - Rebalancing - *.csv`, en parité stricte ligne/colonne avec `csv/fr/` (vérifiée automatiquement par `tools/verify_coherence.py`).
- **Guides joueur EN (`docs/en/`)** : `docs/en/README.md` et `docs/en/01_*.md` à `08_*.md`, miroir des guides FR de `Rédacteur-en-chef` (`docs/*.md`).
- **Guide de traduction tiers** : `docs/HOW_TO_TRANSLATE.md`.
- **Textes EN transverses (en coordination)** :
  - **Installateur (`Distribution`)** : chaînes EN dans `tools/build_installer.py` (`EN_TLK_FALLBACK_MAP`, `EN_DLG_MAP`, `info_en.rtf`, `Readme.rtf`, `README.txt` EN) — fournir les textes validés à `Distribution` via `inbox.md` sans modifier `installer/` ni `dist/`.
  - **Utilitaire (`Utilitaire`)** : relecture/traduction EN de `tools/utilitaire/kotor2_utilitaire/i18n.py`.

## 2. Contraintes techniques & éditoriales

- **Encodage Windows-1252 (CP1252)** obligatoire pour tous les textes destinés au jeu (`csv/en/`, descriptions `.uti`, dialogues, `append_en.tlk`) : utiliser `<=`, `>=`, `->`, `'`/`"` ASCII plutôt que `≤`, `≥`, `→` ou guillemets typographiques qui apparaissent en `?` dans KotOR 2.
- **Ordre des caractéristiques EN** : `STR, DEX, CON, INT, WIS, CHA`.
- **Notation** : dés d20 (`1d6`, `2d8`…) et absence de mention explicite d'un autre don dans les descriptions en jeu.
- **Préservation `Category:`** : sur les armures et bures dans `csv/en/`, conserver le bloc d'en-tête EN `Category:` attendu par `tools/build_installer.py`.

## 3. Flux de travail inter-nids

1. `Rédacteur-en-chef` (ou `Equilibrage` via `Rédacteur-en-chef`) finalise les textes FR et dépose une demande dans `Traducteur-EN/inbox.md`.
2. `Traducteur-EN` met à jour `csv/en/`, `docs/en/` (et, si besoin, `HOW_TO_TRANSLATE.md` ou les textes EN transmis à `Distribution`/`Utilitaire`).
3. `Traducteur-EN` notifie **[Distribution](../Distribution/intent.md)** via `inbox.md` pour la régénération des PDF EN, de l'installateur et le passage de `tools/verify_coherence.py`.
