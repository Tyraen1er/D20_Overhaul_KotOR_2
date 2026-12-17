## Open decisions

## Projects on hold

### Interfaces tactiques de T3-M4

Reporter les résultats de l’essai en jeu sur une partie neuve et une sauvegarde affectée, puis renseigner la version du correctif après publication. [BUG-007](content/bugs.md#bug-007--t3-m4--interface-tactique-de-droïde-absente-après-peragus) · [Essais de Mod-Moteur](../Mod-Moteur/choices.md#interfaces-tactiques-des-droïdes) · [Note FR/EN](content/note-release-bug-007.md)

### Résistance à la Force pour Choc, Foudre et Tempête

Reporter les résultats des essais en jeu sur la résistance à la Force, le retour visuel et les déflecteurs, puis renseigner la version du correctif après publication. [BUG-008](content/bugs.md#bug-008--choc-foudre-et-tempête-ignorent-la-résistance-à-la-force) · [Essais du correctif](../Mod-Moteur/content/correctif_bug008_2026-12-17.md#essais-en-jeu-ouverts)

### Réponse des droïdes à Foudre et Tempête

L’audit de la 1.3.1 confirme que Choc, Foudre et Tempête contournent le contrôle vanilla de résistance à la Force. Réflexes et Esquive Totale restent actifs. [BUG-008](content/bugs.md) · [Audit de Mod-Moteur](../Mod-Moteur/content/audit_force_droides_2026-12-16.md)

- **Réduire de 50 % les dégâts directs de Foudre et Tempête sur certains droïdes.** Le script peut appliquer la réduction dès le premier impact, après Réflexes et Esquive Totale. Avec un jet qui divise déjà les dégâts par deux, il reste un quart du montant initial avant RD. Les dégâts électriques issus des autres pouvoirs et des armes suivent leurs règles habituelles.
- **Ajouter une Surcharge dès le premier impact.** Le script peut donner une attaque supplémentaire pendant six secondes, avec un effet visible et un verrou par cible. Le déclenchement peut dépendre de l’impact avant absorption ou d’une perte de PV. Le gain réel dépend de la survie du droïde et de sa capacité à attaquer dans cette fenêtre.
- **Étendre l’usage du Déflecteur T2 à certains ennemis.** Il absorbe l’électricité lorsqu’il est actif. L’IA met son activation en file au début du combat, donc une ouverture à distance peut précéder le bouclier. Le Récupérateur d’énergie des profils plus élevés laisse passer l’électricité. [Audit des déflecteurs](../Mod-Moteur/content/audit_force_droides_2026-12-16.md)

Le build de travail rétablit le contrôle de résistance par cible. Je mesurerais d’abord son effet en jeu. Si Foudre et Tempête dominent encore les groupes, je comparerais sur quelques élites la réduction ciblée au Déflecteur T2. La Surcharge dépend d’une riposte effective en jeu. [Essais du correctif](../Mod-Moteur/content/correctif_bug008_2026-12-17.md#essais-en-jeu-ouverts)

### Accès à Étouffement

La 1.3.1 exige le niveau 9 et Blessure. Le Gardien et la Sentinelle reçoivent un choix au niveau 8, puis leur prochain choix au niveau 11 et au niveau 10 respectivement. [Audit de la progression](../Mod-Moteur/content/audit_force_droides_2026-12-16.md#3-étouffement-au-niveau-8)

- **Niveau 8.** L’audit confirme la faisabilité dans `spells.2da`. Gardien, Sentinelle et Consulaire disposent chacun d’un choix à ce niveau. L’abaissement peut conserver Blessure, les 30 PF de base, le jet de Vigueur et le repli de Mise à mort sous armure. Une sauvegarde bénéficie du seuil si un choix est encore disponible. Je privilégierais ce palier et vérifierais le passage en jeu sur les trois classes de base et un compagnon multiclassé. [Audit d’Étouffement](../Mod-Moteur/content/audit_force_droides_2026-12-16.md#3-étouffement-au-niveau-8)
- **Niveau 9.** Le seuil actuel conserve un accès plus tardif pour les deux classes sous armure et garde le choix de niveau 8 disponible pour un autre pouvoir.

### Duels échani

Le retour de fin de Telos en Difficile décrit l’écart entre une Sentinelle duelliste, privée de son arme et de son armure pendant l’entraînement, et une Servante spécialisée à mains nues. La posture Duel reste active à mains nues. [Guide des postures](../../docs/02_dons_postures_et_specialisations.md#les-4-postures-de-combat)
