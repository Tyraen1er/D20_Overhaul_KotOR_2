# BUG-008 — Résistance à la Force pour Choc, Foudre et Tempête

17 décembre 2026 · Mod-Moteur

Le générateur `tools/build_scripts.py` rétablit `ResistForce(oCaster, oCur)` après la notification de sort pour chaque ennemi vivant dans la boucle électrique. Si la cible résiste, elle reçoit le feedback vanilla et `EffectForceResisted`. Le jet de Réflexes et l’application des dégâts sont réservés aux cibles qui franchissent le contrôle. Le parcours de zone continue après une résistance. Il reçoit le rang effectif calculé après repli sous armure. La branche de dégâts continue d’envoyer le même `EffectDamage(..., DAMAGE_TYPE_ELECTRICAL)` au moteur, avec les mêmes jets de Réflexes et règles d’Esquive Totale. [Correctif dans le générateur](../../../tools/build_scripts.py#L3070) · [Contrôle vanilla](../../../_reference/scripts/k_inc_force.nss#L187) · [Audit de la 1.3.1](audit_force_droides_2026-12-16.md#1-choc-foudre-et-tempête-contournent-le-contrôle-vanilla)

## Vérifications exécutées

- **Compilation C++ (`nwnnsscomp.exe`).** Le témoin recompilé avant changement reproduit le NCS initial à l’octet près. La compilation corrigée en dossier isolé et celle du build d’usage produisent toutes deux le même `k_sp1_generic.ncs` de **138 245 octets**. Le seul source généré qui change est `ov_inc_powers.nss`. Le NCS se trouve dans `mods/overhaul/Override/`, avec le SHA-256 `b7ca2ee350a5fac56c79e31da0160cecf11c8e60ce7b4c393acd20cacbc4073f`.
- **Comparaison du bytecode.** Les 23 073 instructions d’origine et leurs destinations de saut sont conservées après remappage. Les 14 instructions ajoutées à l’index 1706 passent la paire lanceur/cible à l’action 169, dirigent les cibles non résistantes vers le chemin d’origine et rejoignent la fin commune de boucle après le feedback pour les cibles résistantes.
- **33 lancers exécutés sur le NCS corrigé** depuis l’entrée du script avec les actions du moteur simulées. Les 21 cas monocibles couvrent Choc et les deux replis vers Choc. Les 12 cas de zone couvrent Foudre et Tempête, dont Tempête en légère vers Foudre. Le banc vérifie un appel de résistance par ennemi vivant, l’absence de jet de Réflexes et de paquet électrique pour une cible résistante, le passage aux cibles suivantes, les dégâts de 24/12/0 selon le jet et Esquive Totale, et les remboursements de repli de 15/20/35 PF dans le scénario contrôlé. Les cas de zone alternent cibles résistantes et vulnérables et incluent des cibles mortes ou non hostiles. [Banc de test](verifier_bug008.py)
- **Témoins de régression.** Les mêmes 33 scénarios avec `--legacy` confirment l’ancien contournement dans le NCS d’origine du checkout et celui de la pose Steam 1.3.1 FR. La suite `tools/verify_overhaul.py` obtient **321 réussites, 0 échec**, avant et après correction. [Suite de vérification](../../../tools/verify_overhaul.py)

Ces commandes relancent les contrôles depuis la racine du dépôt.

```powershell
.\.venv\Scripts\python.exe -B nests/Mod-Moteur/content/verifier_bug008.py mods/overhaul/Override/k_sp1_generic.ncs
.\.venv\Scripts\python.exe -B tools/verify_overhaul.py
```

## Essais en jeu ouverts

Sur une copie de jeu, vérifier Choc sur une cible à forte résistance à la Force puis sur un témoin. Inclure les deux cibles dans un même lancer de Foudre puis de Tempête et répéter avec les replis d’armure. Relever le feedback, les jets de Réflexes et les dégâts, avec un déflecteur actif sur une cible qui franchit le jet de résistance. Le banc impose les résultats de `ResistForce` et de Réflexes et vérifie les appels du NCS. Le calcul natif des jets, le rendu du feedback et l’absorption réelle en jeu restent à observer. Les décisions D1 et D2 restent ouvertes. [Choix de Retours-Utilisateurs](../../Retours-Utilisateurs/choices.md)
