# Handoff — Patch-Binaire

- Audit multi-OS terminé en lecture seule. [Rapport, empreintes et offsets](content/audit_faisabilite_multi_os_2026-12-24.md). Deux plafonds d’esquive localisés et 480 cas émulés. Aucun exécutable modifié ou lancé, aucun commit.
- Le correctif global ne suffit pas à expliquer le cas Échani III signalé à DEX `+12`. Le moteur peut résoudre seul les critiques ordinaires. Exposer un verdict corrélé à l’impact reste un chantier d’événements. [Décision ouverte](choices.md#d1--quel-périmètre-donner-aux-correctifs-binaires-multi-os)
- Le journal Steam reste documenté sous [Environnement local](documentation.md#environnement-local). Le mécanisme de repérage de nouvelles ancres et son exemple Steam sont dans [Recherche de signatures pour un portage](documentation.md#recherche-de-signatures-pour-un-portage).
