## Open decisions

### D1 — Quel périmètre donner aux correctifs binaires multi-OS ?

Le plafond d’esquive tient à quatre octets par image moteur et a passé l’émulation isolée. La résolution native suffit pour les critiques ordinaires. Intégrer les règles personnalisées au jet natif et exposer chaque verdict aux scripts augmente le coût d’implémentation et de validation. [Audit de faisabilité](content/audit_faisabilite_multi_os_2026-12-24.md)

- **Garder la distribution portable et qualifier le plafond en option.** Premier essai à `+30` sur les profils Aspyr vérifiés, avec diagnostic séparé du cas Échani III à DEX `+12`. C’est le périmètre proposé.
- **Retenir les ressources seules.** Orienter le diagnostic Échani vers l’effet appliqué et choisir les mécaniques critiques qui peuvent revenir au moteur natif.
- **Étudier un pont natif de critiques.** Préciser d’abord quelles règles personnalisées doivent modifier la menace, la confirmation ou le multiplicateur, puis quelles réactions ont besoin d’un verdict par impact.

## Projects on hold

### Format de l’export du journal de combat

Reprendre si Équilibrage demande un autre format pour ses analyses par round. Il connaît déjà l’export `combat_log.txt`.

### Distribution de l’outil d’injection

Reprendre si Organisateur valide la promotion de `content/k2_injector.py` dans `tools/` ou une diffusion publique. Transmettre alors les scripts à Organisateur et, pour une diffusion, à Distribution.
