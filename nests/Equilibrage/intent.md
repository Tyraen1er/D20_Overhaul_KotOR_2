# Definition

Gérer les scripts de test de builds, la viabilité des changements d'équilibrage et le contrat mathématique du mod (progression, dons, pouvoirs, équipements, ennemis et valeurs mécaniques des CSV).

## Lasting features

- [x] Chaque grande famille d'ennemis impose une réponse tactique distincte avec un scaling continu indexé sur le niveau du personnage joueur.
- [x] Les compagnons restent inférieurs ou égaux à l'Exilé en moyenne (vérifié via `tools/companions_builds_sim.py`).
- [x] Les neuf compagnons organiques ont les caractéristiques de départ de la [fiche de refonte](<content/WIP - spec_dons_compagnons_organiques.md>) dans le lot de travail intégré. Les essais de recrutement en jeu sont suivis dans le plan.
- [x] Les sept types d’armes visés suivent les [statistiques de base validées](documentation/simulations_rapides.md#proposition-de-statistiques-darmes-de-base) dans le lot de travail intégré, y compris leurs variantes adaptées à une main.
- [x] Un [outil de simulation à configuration simple](documentation/simulations_rapides.md) permet de comparer des presets pour les douze compagnons et l’Exilé, et d’exporter les résultats.

## Working rules

- Périmètre technique strict : outils de simulation et d'audit d'équilibrage (`tools/balance.py`, `tools/dpr_check.py`, `tools/dpr_data.json`, `tools/dpr_review.py`, `tools/k2balance.py`, `tools/actives_audit.py`, `tools/force_audit.py`, `tools/economy_audit.py`, `tools/companions_audit.py`, `tools/companions_builds_sim.py`) et valeurs mécaniques des 12 CSV de `csv/fr/`. Ne jamais modifier le code de génération du mod (`Mod-Moteur`) ni la distribution (`Distribution`).
- Les fichiers CSV constituent la couche utilisateur : ne jamais modifier leurs valeurs mécaniques sans validation directe de l'utilisateur.
- Frontière avec `Rédacteur-en-chef` et `Traducteur-EN` : `Equilibrage` gouverne les valeurs mécaniques, formules et paliers des CSV ; `Rédacteur-en-chef` gouverne les noms, descriptions littéraires et la cohérence lore FR ; `Traducteur-EN` gouverne la traduction anglaise.
- Simuler tout ajustement chiffré avec `tools/dpr_check.py` et `tools/dpr_review.py`, mettre à jour la fiche concernée dans `documentation/`, puis notifier `Mod-Moteur` et `Rédacteur-en-chef` via leur `inbox.md` si une implémentation ou une mise à jour de texte est requise.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

### File permissions

- **Refus par défaut** : l'agent n'a aucun droit d'accès (ni lecture, ni recherche, ni écriture) aux fichiers non couverts par `EDIT` ou `READ-ONLY` ci-dessous. Pour tout besoin hors liste, passer par `inbox.md`. Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours.
- **EDIT** :
  - `nests/Equilibrage/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement).
  - `tools/balance.py`, `tools/balance.toml`, `tools/dpr_check.py`, `tools/dpr_data.json`, `tools/dpr_review.py`, `tools/k2balance.py`, `tools/actives_audit.py`, `tools/force_audit.py`, `tools/economy_audit.py`, `tools/companions_audit.py`, `tools/companions_builds_sim.py`, `tools/rapports_inbox.py`, `tools/build_craft_csv.py`, `logs/**`.
  - `csv/fr/*.csv` : uniquement sur les colonnes de valeurs mécaniques, formules et paliers, après validation directe de l'utilisateur et sans jamais altérer les noms FR ni les textes littéraires relevant de `Rédacteur-en-chef` (`build_craft_csv.py` doit générer ses brouillons dans `nests/Equilibrage/content/`).
- **READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/documentation.md`, `nests/*/intent.md`, `nests/Mod-Moteur/{plan.md,documentation.md,documentation/**,content/*.md}`, `nests/Retours-Utilisateurs/content/bugs.md`.
  - `README.md`, `.gitignore`, `tools/paths.py`, `tools/weapon_taxonomy.py`, `tools/build_{overhaul,items,scripts,droid_scripts,enemies}.py`, `tools/verify_overhaul.py`.
  - `csv/fr/textes_refonte_droides.md`, `csv/en/*.csv`, `docs/*.md`, `_reference/**`, `mods/overhaul/**`, `dist/KotOR2_D20_Overhaul/tslpatchdata/changes_*.ini`, `dist/*.zip` et ressources de lecture KotOR 2 Steam (`chitin.key`, `data/*.bif`, `modules/**`, `Override/**`, `dialog.tlk`, `combat_log.txt`).
- **Exécution boîte noire** : exécution via `.venv` de ses outils de simulation et d'audit listés en `EDIT` (sans inspecter d'autres fichiers hors liste).

## One-off tasks

- Livrer Ataru C dans la prochaine release : **−2 CA, −4 en parade de tirs, +1 menace scriptée, −5 Attaque sur une seule cible active tous porteurs confondus, pour 10 rounds (60 s)**. La forme remplace la native (`261`). Le choix de cette version a été exprimé par l'utilisateur le 2026-12-25 après les essais en jeu.
