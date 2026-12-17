# Definition

Responsable du produit fini : gérer la chaîne de fabrication et de livraison sans toucher au code du mod (génération des PDF, assemblage de l'installateur TSLPatcher, gestion des dépendances de packaging et zippage final dans dist/).

## Lasting features

- [x] Les guides joueur PDF (FR et EN) dans `dist/KotOR2_D20_Overhaul/` sont régénérés et synchronisés avec les sources Markdown de `Rédacteur-en-chef` (FR) et `Traducteur-EN` (EN).
- [x] Le dossier décompressé (`dist/KotOR2_D20_Overhaul/`) et l'archive finale (`dist/*.zip`) embarquent les derniers artefacts validés du mod, des guides PDF et de `Utilitaire` (non suivis par Git).
- [x] Les dépendances de packaging et de build de distribution (`TSLPatcher.exe`, paquets PDF, scripts de packaging) sont maintenues à jour et vérifiées avant toute release.
- [x] La cohérence transverse de chaque release (parité CSV FR/EN, encodage CP1252, noms dans les guides, fraîcheur des PDF/archive, présence des `.tga` et liens Markdown) est contrôlée systématiquement via `tools/verify_coherence.py`.

## Working rules

- Ne jamais modifier le code interne du mod (`build_overhaul.py`, `build_items.py`, `build_scripts.py`, `build_enemies.py`, `verify_overhaul.py`), les valeurs mécaniques des CSV (`Equilibrage`), les textes sources FR (`Rédacteur-en-chef`) ni les traductions EN (`Traducteur-EN`).
- Périmètre technique strict : tous les scripts liés à la génération finale et au packaging (`tools/build_pdf.py`, `tools/build_installer.py` sans `-f`, `tools/verify_coherence.py`, création de nouveaux scripts de distribution comme un export Excel, ajout de fonctionnalités à l'installateur), ainsi que `dist/` (dossier décompressé `dist/KotOR2_D20_Overhaul/` et archives `dist/*.zip`).
- **Fabrication des PDF.** Distribution gère les entrées, les sorties et les dépendances de `tools/build_pdf.py`, régénère les PDF livrables dans `dist/KotOR2_D20_Overhaul/` et les intègre à l’archive `dist/*.zip`. [Rédacteur-en-chef](../Rédacteur-en-chef/intent.md#working-rules) est responsable du texte FR et des choix de mise en page et de typographie éditoriales, y compris dans le générateur. Traducteur-EN reste responsable du texte EN.
- Lorsqu’une correction éditoriale validée lui est transmise, Distribution régénère le ou les PDF concernés à partir des sources Markdown à jour, puis vérifie la présence du passage corrigé dans chacun. Si un PDF existant diverge de sa source, le PDF doit être régénéré. Toute question de formulation revient au nid qui tient la source éditoriale.
- Avant toute publication dans `dist/`, exécuter systématiquement `tools/verify_overhaul.py` (`0 FAILED`, en contrôle seul sans modifier ce script) **et** `tools/verify_coherence.py` (code de sortie `0` obligatoire) ; en cas d'échec, bloquer la release et notifier le nid responsable via `inbox.md` (`Mod-Moteur`, `Rédacteur-en-chef`, `Traducteur-EN` ou `Equilibrage`).
- Pour toute retouche rédactionnelle FR (`info_fr.rtf`, `Readme.rtf`), solliciter `Rédacteur-en-chef`, et pour les textes ou traductions EN (`info_en.rtf`, `EN_TLK_FALLBACK_MAP`, `EN_DLG_MAP`, `README.txt` EN), solliciter `Traducteur-EN` via leur `inbox.md`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` sans demande explicite de l'utilisateur ; peut préparer les commits et tags de release (`release(v1.x)`) à la demande, la coordination Git courante relevant d'`Organisateur`.
- La refonte des critiques et des attaques est abandonnée. La prochaine sortie FR/EN se limite à BUG-007 sur le ZIP publié de la v1.3, tag `84f07a4`, avec ses PDF d’origine. Conserver séparément le ZIP versionné du projet de travail `e88d9ba`. BUG-006, les lots compagnons et armes, Ataru, Feedback, la provenance, la correction Mira/Hanharr et les autres changements de contenu restent hors du paquet. Identifier le candidat séparément de l’archive de référence, sans publication, modification de Steam, commit ou push.

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous (aucune fouille dans le code interne des générateurs de `Mod-Moteur`, des simulateurs d'`Equilibrage` ou du code source de `Utilitaire`). Pour toute correction amont ou mise à jour de `MOD_VERSION` dans `tools/paths.py`, passer par `inbox.md` (`Organisateur` / nid propriétaire). Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Distribution/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - `tools/build_installer.py` (propriété exclusive), `tools/verify_coherence.py`, `tools/build_pdf.py` (partagé avec `Rédacteur-en-chef` pour la typographie/CSS).
  - `dist/**`, `logs/**` et sous-dossiers temporaires dédiés dans `%TEMP%` (rendu PDF et copies jetables de test TSLPatcher).
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/*/intent.md`, `nests/*/documentation.md`, `nests/Traducteur-EN/content/**`, `nests/Retours-Utilisateurs/content/**`, `nests/Mod-Moteur/content/*.md`.
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe`.
  - `mods/overhaul/**`, `csv/fr/**`, `csv/en/**`, `docs/*.md`, `docs/en/*.md`, `docs/assets/**`, `_reference/2da/**`, `_reference/tlk/**`, `_reference/autres_mods/**` (ainsi que le binaire externe `K2CP_v1.6.3/INSTALL.exe` et témoin TSLRCM lors des poses).
- **Exécution boîte noire** : exécution via `.venv` et Chrome/Edge headless de `tools/build_pdf.py`, `tools/build_installer.py`, `tools/verify_coherence.py` et `tools/verify_overhaul.py` (en contrôle seul : le processus Python importe et lit ses entrées techniques internes sans autoriser l'agent à inspecter les scripts de `Mod-Moteur`).

## One-off tasks
