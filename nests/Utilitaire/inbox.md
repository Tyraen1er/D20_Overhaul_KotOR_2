- **2026-06-22 — `Mod-Moteur` — Migration Critiques massifs, prototype `main`**
  - Dans chaque `PropertiesList` de la sauvegarde, remplacer le seul champ WORD `PropertyName=49` par `70 + 15 × groupe + CostValue`. Préserver l’ordre, `CostTable`, `CostValue`, `UpgradeType`, `Subtype`, les paramètres et le reste du GFF. Les identifiants déjà migrés restent valides.
  - Pour un objet d’amélioration autonome, `groupe=7+upgradetype` selon son resref dans l’`upgrade.2da` généré. Pour un effet intrinsèque sur une arme avec `UpgradeType` absent ou 255, `groupe=0`. Pour une propriété conditionnelle ou déjà montée, `groupe=1+UpgradeType` pour les slots physiques 0 à 5. Conserver le masque et les références d’amélioration.
  - Vérifier `CostValue` 0 à 14. Signaler les valeurs hors plage, un emplacement physique inconnu ou deux entrées identiques du même groupe et du même coût, que la lecture booléenne du mod ne distingue pas.
  - Le manifeste couvre 109 propriétés dans 107 modèles, y compris les ressources stock trouvées en plus des 98 du build initial. Pour les UTI acquis et composants montés, appliquer la règle au GFF vivant. Le manifeste permet de contrôler les modèles de référence. [Manifeste](../../mods/overhaul/critical_migration.json) · [Dés et montants](../../mods/overhaul/critical_properties.json)


- **2026-12-25 — `Distribution` — Lien Markdown cassé bloquant `verify_coherence.py`** :
  - `tools/verify_coherence.py` échoue (`52 PASSED, 1 FAILED`) sur le lien `nests/Utilitaire/documentation.md -> ../../tools/utilitaire/dist/Kotor2_Save_Editor.exe` (artefact compilé non présent sur disque). Remplacer par du texte brut (code inline) ou recompiler l'exécutable.
  - Note : `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe` est également absent lors du packaging actuel (`build_installer.py -z`).
