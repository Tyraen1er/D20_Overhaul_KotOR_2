# Plan — Distribution

Aucune publication immédiate en attente : les 4 PDF FR/EN, l'installateur `installer/` et l'archive `dist/KotOR2_D20_Overhaul_v1.3.zip` sont assemblés et synchronisés (`verify_overhaul.py` : `281 PASSED, 0 FAILED` ; `verify_coherence.py` : `54 PASSED, 0 FAILED`).

À la prochaine demande de release (notifiée via `inbox.md` par `Mod-Moteur`, `Rédacteur-en-chef` ou `Utilitaire`) :

1. Mettre à jour `MOD_VERSION` dans `tools/paths.py` si montée de version (et vérifier que `mods/overhaul/Override/kotor2logo.tga` a été régénéré par `Mod-Moteur`).
2. Régénérer les 4 PDF si les guides Markdown ont changé (`.\.venv\Scripts\python.exe tools\build_pdf.py`).
3. Supprimer l'ancienne archive dans `dist/` si changement de version puis reconstruire l'installateur et l'archive finale (`.\.venv\Scripts\python.exe tools\build_installer.py -z`).
4. Exécuter la double porte de sortie obligatoire :
   - `.\.venv\Scripts\python.exe tools\verify_overhaul.py` (`0 FAILED`) ;
   - `.\.venv\Scripts\python.exe tools\verify_coherence.py` (code de sortie `0` obligatoire : parité CSV FR/EN, CP1252, noms dans les guides, fraîcheur des 4 PDF et de l'archive, `.tga`, `kotor2logo.tga` et liens Markdown). En cas d'échec, bloquer la release et notifier le nid responsable via `inbox.md`.
