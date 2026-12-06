# Plan — Distribution

Aucune publication immédiate en attente : les PDF FR/EN, l'installateur `installer/` et l'archive `dist/KotOR2_D20_Overhaul_v1.2.zip` sont assemblés et synchronisés (`verify_overhaul.py` : `273 PASSED, 0 FAILED` ; `verify_coherence.py` : `48 PASSED, 0 FAILED`).

À la prochaine demande de release (notifiée via `inbox.md` par `Mod-Moteur`, `Rédacteur-en-chef` ou `Utilitaire`) :

1. Régénérer les PDF si les guides Markdown ont changé (`.\.venv\Scripts\python.exe tools\build_pdf.py`).
2. Reconstruire l'installateur et l'archive finale (`.\.venv\Scripts\python.exe tools\build_installer.py -z`).
3. Exécuter la double porte de sortie obligatoire :
   - `.\.venv\Scripts\python.exe tools\verify_overhaul.py` (`0 FAILED`) ;
   - `.\.venv\Scripts\python.exe tools\verify_coherence.py` (code de sortie `0` obligatoire : parité CSV FR/EN, CP1252, noms dans les guides, fraîcheur PDF/archive, `.tga` et liens Markdown). En cas d'échec, bloquer la release et notifier le nid responsable via `inbox.md`.
