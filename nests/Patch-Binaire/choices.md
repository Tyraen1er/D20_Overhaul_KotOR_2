## Open decisions

### D2 — Faut-il installer `unicorn` et `pillow` dans le `.venv` du projet ?

Les deux outils de test du nid (`content/emu_hud_test.py`, `content/measure_hud.py`) en dépendent. Ils tournent aujourd'hui via la variable `K2_PYLIBS` pointant sur un dossier `pip --target` temporaire, hors du dépôt.

- **Les ajouter au `.venv`** : les outils marchent directement, sans variable ; deux paquets de plus dans l'environnement (et à documenter côté `Organisateur` si le `.venv` est reconstruit).
- **Rester sur `K2_PYLIBS`** : `.venv` inchangé ; il faut recréer le dossier cible après un nettoyage de `%TEMP%`.

Suggestion : les ajouter au `.venv` (`pip install unicorn pillow`) tant que le HUD est en calibrage, et le noter dans `documentation.md`.

## Projects on hold
