# Inventaire des critiques massifs avant migration

Diagnostic du 17 décembre 2026 sur la sauvegarde Steam `000004 - Game3`, intitulée « Ilmiane - Descriptions corrigées ». Son `SAVEGAME.sav`, le plus récent parmi les sauvegardes détectées, date du 14 décembre 2026 à 02:12:43 UTC. Le dernier module est `005EBO` (intérieur du Faucon d’Ébène).

| Amélioration | Exemplaires | Entrée de `inventory.res` | Index de la propriété | `CostTable` | `CostValue` |
| --- | ---: | --- | ---: | ---: | ---: |
| `u_r_firi_01` | 2 | `ItemList[46]` | 0 | 4 | 6 |
| `u_r_firi_03` | 1 | `ItemList[47]` | 1 | 4 | 14 |
| `u_m_edge_01` | 2 | `ItemList[55]` | 0 | 4 | 6 |

Les trois piles sont dans l’inventaire partagé. Leur identifiant est porté par `Tag`, avec `TemplateResRef` vide. `UpgradeType` et `PropUpgrade` valent `255` pour les trois lignes. Aucune occurrence n’a été relevée dans l’équipement ni les inventaires sérialisés d’Ilmiane, d’Atton, de Kreia ou de T3-M4, y compris les copies de joueur dans les modules visités.

L’empreinte SHA-256 de `SAVEGAME.sav` est `c21532c9e20d4209993ec3c3fdca8db3c0318fca06c2b9229d4c3b1bb6edd1a8`. Elle correspond avant et après le diagnostic et les préparations en mémoire. L’horodatage est également identique.
