# Handoff — Utilitaire

- `build_exe.py` a recompilé l’utilitaire Conversion & Respec sur `main`. Le binaire de 47 Mo est disponible dans `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe`. Le chemin du second programme est en code inline dans la documentation, car cet artefact dépend d’un build séparé.
- Le script de migration est prêt pour le manifeste actuel. Les 18 tests passent. L’essai de bout en bout sur un inventaire synthétique construit à partir des 107 modèles générés a migré les 109 propriétés malgré l’inversion de leur ordre. La relecture, la copie complète et l’idempotence sont vérifiées. Voir le [plan](plan.md) pour le passage aux sauvegardes joueur, une fois la refonte figée.
- Les copies préparées pour le correctif des descriptions et leurs secours sont dans `C:\Users\emman\Documents\KotOR2-D20-Overhaul-Sauvegardes-reparees-2026-12-14`.
