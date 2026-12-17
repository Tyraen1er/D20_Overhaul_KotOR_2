## Open decisions

## Projects on hold

### Validation en jeu de BUG-007

Reprendre avec Mod-Moteur l’essai sur une sauvegarde affectée. Vérifier la remise des interfaces manquantes et l’activation de la Console Tactique sur T3-M4. La base du paquet FR/EN est le ZIP public `84f07a4` avec le delta autonome des sept NCS, dont l’assemblage et la validation croisée sont terminés. Garder le paquet hors publication jusqu’à nouvelle autorisation. [Candidat et preuves](content/controle_bug007_2026-12-14.md#candidat-fren-retenu-sur-84f07a4) · [Suivi de Mod-Moteur](../Mod-Moteur/plan.md)

### Prochaine release de contenu

#### Esquive Totale de Mira et Hanharr

Les sources FR et EN confirment l’octroi automatique aux deux compagnons au niveau 6 d’Éclaireur. Régénérer les guides complets FR et EN et le Mémento EN à la reprise. Vérifier ce passage dans les quatre PDF, y compris le Mémento FR déjà régénéré le 13 décembre. [Dons FR](../../docs/02_dons_postures_et_specialisations.md#esquive-totale-refonte-du-don-esquive) · [Dons EN](../../docs/en/02_feats_stances_and_specializations.md#total-evasion-overhaul-of-evasion) · [Mémento FR](../../docs/MEMENTO_BUILDS.md) · [Mémento EN](../../docs/en/BUILD_CHEATSHEET.md)

À la prochaine génération des textes en jeu, vérifier dans le TLK EN livré que la description du don `EVASION` cite Mira et Hanharr et affiche `->` pour les résultats des jets de Réflexes. Le champ `Description (Mod)` du CSV EN passe déjà l’encodage CP1252 strict. [CSV EN des dons](<../../csv/en/Kotor 2 - Rebalancing - Feats.csv>)

#### Assemblage à la reprise

1. En cas de montée de version, faire mettre à jour `MOD_VERSION` dans `tools/paths.py` par Organisateur et vérifier la régénération du logo `mods/overhaul/Override/kotor2logo.tga` par Mod-Moteur.
2. Préparer les guides complets et les mémentos FR et EN pour l’archive. Si les sources Markdown ont changé, régénérer les quatre PDF avec `.\.venv\Scripts\python.exe tools\build_pdf.py`.
3. Selon le périmètre de la release autorisée, remplacer l’ancienne archive dans `dist/` en cas de changement de version et reconstruire l’installateur et l’archive finale avec `.\.venv\Scripts\python.exe tools\build_installer.py -z`.
4. Exécuter `.\.venv\Scripts\python.exe tools\verify_overhaul.py` en contrôle seul et obtenir `0 FAILED`. Exécuter `.\.venv\Scripts\python.exe tools\verify_coherence.py` et obtenir le code `0`. Ce second contrôle couvre la parité CSV FR/EN, le CP1252, les noms dans les guides, la fraîcheur des quatre PDF et de l’archive, les `.tga`, le logo et les liens Markdown. En cas d’échec, bloquer la release et notifier le nid responsable via `inbox.md`.
