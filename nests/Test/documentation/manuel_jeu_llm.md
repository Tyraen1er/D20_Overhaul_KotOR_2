# Manuel de référence du LLM local — Jouer à KotOR 2 (`1024x768` fenêtré)

> **Version** : **v1.4** — Guide des contrôles, de la navigation et des macros de KotOR 2 FR (`1024x768` fenêtré).

---

## 1. Principes d'efficacité & Règles moteur Odyssey

1. **Déplacements : utiliser la Carte Sectorisée (`navigate`) ou `advance_scan` + Mode Solo** :
   - Utilise `navigate` avec un secteur (`"J5"`), un tag du briefing ou un alias (`"ennemi"`, `"etabli"`, `"porte"`, `"terminal"`). Le pilote attend une mesure après chaque impulsion. Distingue `ARRIVED`, `INTERACTION` et `COMBAT_OR_AUTOPAUSE`. Observe la situation avant l'action suivante.
   - Si la carte manque ou si le module a changé, signale le blocage. En cas de perte de télémétrie, de pause moteur ou de HUD masqué, observe l'écran et attends. Évite tout appui sur `Space` à l'aveugle. Le nom d'écran déduit des panneaux est indicatif.
   - Si les compagnons bloquent un couloir/porte, active le **Mode Solo** via `macro` `{"name": "toggle_solo"}` (ou clic `(832, 740)`).
   - À courte portée (< 15 m), `press e` verrouille une porte/établi/PNJ/ennemi et `press r` (hors combat) ou `press 1` (en combat) lance le pathfinding natif du moteur jusqu'à la cible.
2. **Combat : `combat_rounds` + clavier exclusivement** :
   - Pour tester une arme, les critiques ou un pouvoir sur plusieurs manches, utilise `combat_rounds` (`{"rounds": 3, "key": "1"}`) qui exécute 3 manches d'un coup et renvoie toutes les lignes de `combat_log.txt` et `feedback_log.txt`.
   - Ne jamais cliquer à la souris sur un ennemi 3D ; utiliser `q`/`e` (changer de cible), `1`/`2`/`3` (Attaque / Force / Grenade), `4`/`5`/`6` (objets rapides), `tab` (changer de compagnon).
3. **Tick heartbeat Odyssey (`6,8 s` non-pausé)** obligatoire après un chargement ou un changement d'équipement. `load_first_save` et `equip_slot` l'incluent. Après une manipulation manuelle, appelle `heartbeat`. Une auto-pause peut l'interrompre.
4. **Source de vérité = Télémétrie + `combat_log.txt` + `feedback_log.txt`** :
   - `ÉTAT MOTEUR` (`game_state.txt`) donne les vrais PV/PF, la pause, le combat et la position `(x, y)` ;
   - `feedback_log.txt` capture tous les messages `SendMessageToPC` du mod (verdicts de critiques portables, Scanner tactique, etc.) ;
   - `combat_log.txt` donne tous les jets d'attaque, DD, sauvegardes et dégâts moteur. **Piège** : les chiffres rouges flottants à l'écran sont les dégâts infligés, jamais les PV restants.
5. **Écran noir / fondu** : juste après un chargement ou une cinématique, tenter `wait (4s)` puis `click (512, 384)` avant de conclure `blocked`.
6. **Fermeture propre** : `macro` `{"name": "quit_clean"}` (ou `ESC` → `(280, 512)` → `(512, 384)` → `(620, 540)`).

---

## 2. Macros rapides (`"action": "macro"`) & Raccourcis clavier (`--backend scan`)

| Macro / Action | Arguments JSON / Touche | Effet |
|---|---|---|
| **Équiper un emplacement en 1 tour** | `{"name": "equip_slot", "slot": "arme_droite", "row": 2, "heartbeat": true}` | Ouvre `U`, clique le slot (`arme_droite`, `arme_gauche`, `corps`, `gants`, `ceinture`, `implant`, `tete`, `bras_gauche`, `bras_droit`), choisit la ligne `row` (`1`=`AUCUN`, `2..6`=objets), valide `OK`, ferme et attend `6,8 s` |
| **Mode Solo** | `{"name": "toggle_solo"}` | Clique `(832, 740)` pour empêcher les compagnons de bloquer les portes |
| **Calibrer les murs de la Carte (`M`)** | `{"name": "calibrate_map"}` | Ouvre `M`, extrait la grille A* exacte des couloirs praticables et referme `ESC` |
| **Charger la 1re sauvegarde (`TEST_AUTO`)** | `{"name": "load_first_save", "from_ingame": false}` | Charge la ligne 1 du menu `CHARGER UNE PARTIE` |
| **Cible précédente / suivante** | `press q` / `press e` | Équivalent `A` / `E` AZERTY (ennemis, portes, établis, conteneurs) |
| **Actions combat / Objets rapides** | `press 1`..`3` / `press 4`..`6` | `1` Attaque/Don, `2` Force, `3` Grenade ; `4`–`6` Medpac/Bouclier/Stim |
| **Interagir / Dialogue** | `press r` / `press 1`..`5` | Ouvre porte/établi/dialogue ; `1`..`5` choisit la réplique |
| **Menus directs** | `u` `i` `c` `p` `j` `m` `esc` | `S'équiper`, `Inventaire`, `Personnage`, `Pouvoirs`, `Messages`, `Carte`, `Options/Fermer` |

---

## 3. Coordonnées UI calibrées (`1024x768` client)

### 3.1 Menu principal, `CHARGER UNE PARTIE` & `OPTIONS` (`esc`)
| Élément | Coordonnées `(x, y)` | Notes |
|---|---|---|
| Menu principal : `NOUVELLE PARTIE` / `CHARGER` / `QUITTER` | `(620, 355)` / `(620, 390)` / `(620, 540)` | |
| Liste sauvegardes : lignes 1 / 2 / 3 | `(300, 195)` / `(300, 238)` / `(300, 280)` | `TEST_AUTO` est en ligne 1 |
| Boutons `ANNULER` / `CHARGER` | `(170, 678)` / `(340, 678)` | |
| Pop-up confirmation en jeu : `OK` | `(512, 384)` | |
| Menu `OPTIONS` : `CHARGER UNE PARTIE` / `QUITTER LE JEU` / `FERMER` | `(280, 235)` / `(280, 512)` / `(170, 678)` | |

### 3.2 HUD en jeu & Écran `S'ÉQUIPER` (`press u`)
| Élément | Coordonnées `(x, y)` | Notes |
|---|---|---|
| Bandeau `PAUSE` / `ENNEMI REPÉRÉ !` / `Fin du round` | zone `x=690..1015, y=55..135` | Aussi lu via `PAUSE=OUI/NON` |
| Mode Solo / Furtivité / Pause / `CESSER LE COMBAT` | `(832, 740)` / `(868, 740)` / `(904, 740)` / `(512, 740)` | |
| Slots haut : `Implant` / `Tête` / `Gants` | `(640, 210)` / `(715, 210)` / `(790, 210)` | |
| Slots milieu : `Bras gauche` / `Corps` / `Bras droit` | `(640, 290)` / `(715, 290)` / `(790, 290)` | |
| `Ceinture` / `Arme gauche` / `Arme droite` | `(715, 365)` / `(640, 445)` / `(790, 445)` | |
| Liste objets à gauche (lignes 1..6, ligne 1 = `AUCUN`) | `x=280`, `y=192, 235, 278, 320, 362, 405` | Puis `OK (312, 678)` |

### 3.3 Écran `ÉTABLI` (`press r` sur un établi ciblé)
| Élément | Action / Coordonnées `(x, y)` |
|---|---|
| Dialogue : `Améliorer` / `Fabriquer ou décomposer` / `Quitter` | `press 2` / `press 3` / `press 4` |
| Onglets `Créer` : `ARMURE` / `DISTANCE` / `MÊLÉE` / `SABRE LASER` / `AUTRE` | `(208, 139)` / `(352, 139)` / `(504, 139)` / `(668, 139)` / `(820, 139)` |
| Bascule `VOIR INVENTAIRE` (Décomposer) / `FERMER` / `CRÉER OBJET` | `(512, 187)` / `(312, 678)` / `(592, 678)` |
