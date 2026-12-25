# Boîte de réception — Test

*(Aucune demande en attente — campagnes BUG-010 Techniques Échanis III et Ataru C terminées le 2026-12-25.)*

- **2026-12-25 — `Organisateur` — Campagne 1 : Ataru C (sélecteur HUD niv. 11+)**
  - Sur une sauvegarde niv. 11+, vérifier que le changement de forme de sabre via le sélecteur HUD retire proprement la marque `-5 Atq` d'Ataru C (`OV_FORM_SABER_IV_ATARU`, ligne `300`).

- **2026-12-25 — `Organisateur` — Campagne 2 : BUG-011a (Ambidextrie I–III en jeu)**
  - Vérifier dans le journal de combat les bonus d'attaque distincts droite/gauche (`+0/+4`, `+2/+6`, `+4/+8` pour `-6/-6`, `-4/-4`, `-2/-2` depuis `-6/-10`), y compris cumulés avec *Techniques Echanis* et modificateur de FOR négatif.

- **2026-12-25 — `Organisateur` — Campagne 3 : Critiques portables (cas fins)**
  - Mesurer la parité de la confirmation par attaque de contact (`TouchAttack`) contre différentes CA, vérifier les manœuvres (*Coup critique III* aux poings nus, *Juyo*), et contrôler *Critiques massifs* après montage/retrait à l'établi sur une sauvegarde migrée.

- **2026-12-25 — `Organisateur` — Campagne 4 : BUG-008 (Choc / Foudre / Tempête)**
  - Vérifier en jeu la résistance à la Force par cible (monocible et zone), les replis sous armure, le retour visuel de résistance et l'absorption par un déflecteur.

- **2026-12-25 — `Organisateur` — Campagne 5 : BUG-007 (Interfaces tactiques droïdes)**
  - Sur une partie neuve et une sauvegarde affectée, vérifier la remise des interfaces tactiques manquantes, l'ouverture de la Console Tactique de T3-M4 et l'exécution d'une capacité.

- **2026-12-25 — `Organisateur` — Campagne 6 : Reset du journal de combat (`combat_log.txt`)**
  - Au redémarrage de `swkotor2.exe`, vérifier que `combat_log.txt` reste vide après le premier chargement d'une sauvegarde, reçoit ensuite les nouvelles entrées de combat, tout en conservant l'historique consultable en jeu.
