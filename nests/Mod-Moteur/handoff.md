# Relève — prototype de critiques portables

Première implémentation compilée dans `mods/overhaul` sur `main`, depuis `c02504b`. La suite `verify_overhaul.py` obtient 330 réussites et le [banc NWScript](content/verifier_critiques.py) passe 8 scénarios. Le [banc BUG-008](content/verifier_bug008.py) retrouve les 33 lancers et l’empreinte attendue de `k_sp1_generic.ncs`. Les essais en jeu sont à faire sur une copie de test autorisée.

Le seul verdict du mod résout une menace après touche et une confirmation de contact silencieuse. Les gants et mains vraiment nues, les frappes multiples, l’appariement des événements, les manœuvres et la parité de confirmation restent les points de vérification. La forme Ataru 261 conserve provisoirement le verdict natif pour les sabres concernés. Le test de largeur non signée a été signalé à Équilibrage pour arbitrage. [Plan](plan.md#critiques-portables)

Le manifeste Critiques massifs couvre 109 propriétés dans 107 modèles. La règle a été remise à Utilitaire pour la migration de la sauvegarde, et les ressources de Feedback ont été signalées à Distribution. Le manifeste est stable à la régénération. [Manifeste](../../mods/overhaul/critical_migration.json)

Le second signalement identifie l’entraînement commandé par Kreia. Le wrapper `k_hen_damage01.ncs` installé dans `Override` masque celui de `003ebo.mod` qui valide la victoire de `VisasMarr` à 1 PV. Le banc a confirmé la branche TSLRCM et l’inspection retrouve son absence dans le ZIP 1.3 et le build courant. Diagnostic établi par les ressources, sans essai en jeu sur la sauvegarde signalée. Organisateur a reçu la synthèse dans son inbox. [Diagnostic Visas](documentation.md#combats-de-visas-sur-lebon-hawk)

La vérification de Sérénité Ithorienne III a été conservée en réserve. Le générateur utilise `GetTotalDamageDealt()` dans `Ov_OnAttackedHook`. La documentation a été alignée sur cette implémentation.

Le rappel du Rédacteur-en-chef a été traité. La ligne 125 `EVASION` du build local pointe vers le StrRef 136330, qui mentionne bien l’obtention automatique au niveau 6 pour Mira et Hanharr.

Pour BUG-007, la [pose Steam 1.3.1 FR](content/installation_steam_1.3.1_2026-12-14.md) est le témoin d’installation. Pour BUG-008, le [bilan du correctif](content/correctif_bug008_2026-12-17.md) documente la compilation, les 33 lancers simulés et les 321 contrôles. Les essais interactifs restent à faire.


## Correctif du CTD de Dxun

Le correctif 1.3.4 est prêt sur le worktree isolé. Le passage de la cinématique reste à vérifier en jeu. [Passation à Organisateur](../Organisateur/inbox.md#2026-12-21--mod-moteur--correctif-du-ctd-de-dxun-pour-le-tag-134)
