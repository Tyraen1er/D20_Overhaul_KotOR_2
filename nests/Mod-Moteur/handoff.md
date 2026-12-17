# Relève — revue des Choices

Les quatre appels qui appliquent les bonus de critique dans `Ov_OnDamageHook` utilisent le type imparable 16 des disrupteurs. Le build local a reçu `k_def_damage01.ncs` et `k_hen_damage01.ncs` recompilés. Chacun ne diffère que par les quatre constantes de type. Les cinq autres wrappers sont identiques et `verify_overhaul.py` valide 321 contrôles. La vérification du comportement en jeu reste à faire.

Le choix CRIT-1 a été tranché en faveur de la résolution scriptée sans modification du binaire. L’exception des mains nues, Ataru, Critiques massifs et les messages EN/FR sont consignés dans le [plan](plan.md#critiques-portables). La revue a établi les statistiques d’Ataru dans le TLK et la présence de la propriété 49 dans 98 UTI du build. Les vérifications prioritaires concernent la CA ciblée d’Ataru, la condition exacte du double critique à mains nues et la migration des propriétés d’objet. L’inbox est vide. Les six séries d’essais en jeu restent en réserve.

La synthèse de la refonte a été déposée pour Organisateur. [Inbox d’Organisateur](../Organisateur/inbox.md)

La vérification de Sérénité Ithorienne III a été conservée en réserve. Le générateur utilise `GetTotalDamageDealt()` dans `Ov_OnAttackedHook`. La documentation a été alignée sur cette implémentation.

Le rappel du Rédacteur-en-chef a été traité. La ligne 125 `EVASION` du build local pointe vers le StrRef 136330, qui mentionne bien l’obtention automatique au niveau 6 pour Mira et Hanharr.

Pour BUG-007, la [pose Steam 1.3.1 FR](content/installation_steam_1.3.1_2026-12-14.md) est le témoin d’installation. Pour BUG-008, le [bilan du correctif](content/correctif_bug008_2026-12-17.md) documente la compilation, les 33 lancers simulés et les 321 contrôles. Les essais interactifs restent à faire.
