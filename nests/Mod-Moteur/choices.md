## Open decisions

## Projects on hold

### Système de capacités actives pour les Droïdes (T3-M4, HK-47, G0-T0)

- **Contexte** : l'utilisateur prépare la conception des pouvoirs droïdes dans d'autres nids (~9 pouvoirs dont une majorité non hostiles, avec éventuels mini-jeux de séquences de commande).
- **Méthodologie technique validée en jeu** (détails et pièges dans `documentation/capacites_droides_et_terminal.md`) :
  - *Capacités offensives* : peau invisible `INVENTORY_SLOT_CARMOUR` (`base_item = 84`, `category = 0x8000`, 2e slot ennemi, 0 emplacement d'équipement pris).
  - *Capacités non hostiles & séquences de commande* : Console Tactique `CONVERSATION_TYPE_COMPUTER` (`.dlg` terminal ouvert depuis un bouclier droïde `base_item = 75`, pause auto en combat, zéro caméra cinématique, `Delay = 0`, `VO_ID = ""`, vrais StrRefs `dialog.tlk`).
  - *Ressource* : pool de charges partagées en `LocalNumber` + régénération `+1/round` hors combat (`k_hen_heartbt01`).
- **En attente** : cahier des charges des pouvoirs droïdes depuis les nids de conception.
