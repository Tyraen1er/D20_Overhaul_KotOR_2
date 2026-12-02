# Definition

Responsable du produit fini : gérer la chaîne de fabrication et de livraison sans toucher au code du mod (génération des PDF, assemblage de l'installateur TSLPatcher, gestion des dépendances de packaging et zippage final dans dist/).

## Lasting features

- [x] Les guides joueur PDF (FR et EN) dans `docs/` sont régénérés et synchronisés avec les sources Markdown de `Rédacteur-en-chef` (FR) et `Traducteur-EN` (EN).
- [x] L'installateur multilingue TSLPatcher (`installer/`) et l'archive finale dans `dist/` embarquent les derniers artefacts validés du mod, des guides et, à terme, les binaires livrés par `Utilitaire`.
- [x] Les dépendances de packaging et de build de distribution (`TSLPatcher.exe`, paquets PDF, scripts de packaging) sont maintenues à jour et vérifiées avant toute release.
- [x] La cohérence transverse de chaque release (parité CSV FR/EN, encodage CP1252, noms dans les guides, fraîcheur des PDF/archive, présence des `.tga` et liens Markdown) est contrôlée systématiquement via `tools/verify_coherence.py`.

## Working rules

- Ne jamais modifier le code interne du mod (`build_overhaul.py`, `build_items.py`, `build_scripts.py`, `build_enemies.py`, `verify_overhaul.py`), les valeurs mécaniques des CSV (`Equilibrage`), les textes sources FR (`Rédacteur-en-chef`) ni les traductions EN (`Traducteur-EN`).
- Périmètre technique strict : tous les scripts liés à la génération finale et au packaging (`tools/build_pdf.py`, `tools/build_installer.py` sans `-f`, `tools/verify_coherence.py`, création de nouveaux scripts de distribution comme un export Excel, ajout de fonctionnalités à l'installateur), ainsi que `installer/` et `dist/`.
- Zone grise partagée assumée sur `tools/build_pdf.py` : `Rédacteur-en-chef` est également autorisé à modifier `tools/build_pdf.py` pour la mise en page éditoriale et le rendu visuel des guides ; `Distribution` en assure la régénération, les dépendances et l'intégration dans le produit fini.
- Avant toute publication dans `dist/`, exécuter systématiquement `tools/verify_overhaul.py` (`0 FAILED`, en contrôle seul sans modifier ce script) **et** `tools/verify_coherence.py` (code de sortie `0` obligatoire) ; en cas d'échec, bloquer la release et notifier le nid responsable via `inbox.md` (`Mod-Moteur`, `Rédacteur-en-chef`, `Traducteur-EN` ou `Equilibrage`).
- Pour toute retouche rédactionnelle FR (`info_fr.rtf`, `Readme.rtf`), solliciter `Rédacteur-en-chef`, et pour les textes ou traductions EN (`info_en.rtf`, `EN_TLK_FALLBACK_MAP`, `EN_DLG_MAP`, `README.txt` EN), solliciter `Traducteur-EN` via leur `inbox.md`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` sans demande explicite de l'utilisateur ; peut préparer les commits et tags de release (`release(v1.x)`) à la demande, la coordination Git courante relevant d'`Organisateur`.

## One-off tasks
