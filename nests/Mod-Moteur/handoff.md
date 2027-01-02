# Relève — Critiques et Défense, 26 décembre 2026

L’inbox a été traitée. CRIT-1 est appliqué au générateur, au vérificateur et au TLK de travail. Comparaison des 136 756 textes du TLK, seul le StrRef 136750 change. Vérifications, 336 réussies et 10 scénarios NWScript compilés. Distribution a reçu la formulation.

Les autres travaux restent dans le [plan des critiques portables](plan.md). Ataru C a passé les essais de marque et de retrait de sabre. Le sélecteur de forme au niveau 11 ou plus reste à contrôler. Les traces ont été retirées et les spécifications transmises.

D3 est compilé sur `main`. Ambidextrie et Échanis restent en esquive. Les montants intrinsèques d’armure et les marqueurs 355/356 des sous-couches alimentent la compensation. Le TLK FR synchronise les quatre descriptions D3. Le contrôle EN accepte le libellé validé avec le plafond partagé. Test a reçu le cycle minimal à l’établi et au rechargement. [Vérifications et fichiers](content/correctif_d3_2026-12-26.md)

D2 est compilé sur `main`. CRIT-3 est clos. Le d20 contre `GetAC` partage le calcul des passifs et ajoute +4 sous Juyo avec sabre. La suite passe avec 345 contrôles et 0 échec. Le banc couvre 19 scénarios et 120 faces. L’écart principal est le bonus direct des améliorations montées. Les résultats disponibles ont été envoyés à Équilibrage. Test a reçu trois comparaisons de journal à effectuer avec les wrappers de diagnostic. [Résultats et limites](content/implementation_d2_2026-12-26.md)

Les 74 UTI hors CSV affichent les libellés validés des Critiques massifs en FR et EN. La suite passe avec 346 contrôles et 0 échec. Les montants, textes d’origine et champs hors description ont été contrôlés. [Règles de génération et cas des cristaux](content/affichage_critiques_massifs_2026-12-26.md)

Rebuild complet sur `85eae85` (`build_overhaul`, `build_items`, `build_scripts`, `build_enemies` avec auto-détection Steam `C:`/`D:`, `verify_overhaul`, `verifier_critiques`), compilation de `mods/overhaul/_d2_diagnostics/` (`k_hen_damage01.ncs`, `k_def_damage01.ncs` avec `OV_TRACE_CONFIRMATION = TRUE`) et déploiement du build normal dans `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override\` + `dialog.tlk` pour la file de campagnes `Test`.
- Campagne **D2** (`Test`) exécutée avec `_d2_diagnostics` puis wrappers standards restaurés (`f62e51974611` / `308a811cfd36`) : `Atk` base exact (`13 == 13`, écart `0`), écart exact `-7` sur upgrades montés `+4` (`u_l_lens_13`) + `+3` (`u_l_crys_16`), `Juyo 4` confirmé, `GetAC` `28 == 28` hors étourdissement (`24` vs `28` sur frappe étourdissante).
- 2027-01-02 (`651b326`) : pose temporaire des wrappers `_d2_diagnostics` pour l'essai D2 deux armes distinctes (`Test`), puis restauration des deux wrappers standards (`f62e51974611` / `308a811cfd36`) dans Steam `D:\...\Override\`.
