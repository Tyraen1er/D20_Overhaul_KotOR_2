# Plan d'exécution — Organisateur

## Refonte portable des critiques (première implémentation sur `main`)

1. Suivre l'implémentation technique de `Mod-Moteur` (résolution unique scriptée, dégâts critiques Unstoppable, `critthreat = 0` avec mains nues en feature, test d'isolation du +5 CA monocible d'Ataru vanilla sans NWScript ou redesign complet, neutralisation propriété 49 Critiques massifs sur 98 UTI, Feedback `[D20-Overhaul]` EN/FR).
2. Suivre l'analyse d'`Equilibrage` (impact du double critique potentiel à mains nues ; perce-RD mineur sur la seule vague de dégâts critiques Unstoppable ; redesign Ataru si le +5 CA monocible n'est pas isolable).
3. Suivre la mise à jour éditoriale et la parité EN par `Rédacteur-en-chef` et `Traducteur-EN` (descriptions d'armes/améliorations/Critiques massifs, feature mains nues, règle Unstoppable, chaînes Feedback EN/FR, guides).
4. Suivre la migration des objets déjà acquis dans la sauvegarde la plus récente par `Utilitaire` (98 UTI Critiques massifs).
5. Une fois les premiers retours reçus et testés, coordonner la passe `Distribution` (`build_pdf.py`, `build_installer.py -z`, `verify_coherence.py`) puis le commit/push.
