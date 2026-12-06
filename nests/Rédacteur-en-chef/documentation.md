# Documentation — Rédaction & Lore (FR)

## Périmètre éditorial

1. **Textes et lore en jeu (FR)** :
   - Colonnes descriptives des CSV FR (`csv/fr/`) et source éditoriale FR des textes droïdes (`csv/fr/textes_refonte_droides.md`, consommée directement par `tools/build_overhaul.py`).
   - **Voix des droïdes** : ironie / pragmatisme secs pour HK-47 et G0-T0 ; interface technique sobre (`> Statut : ...`, `> Diagnostic : ...`) pour T3-M4 — **jamais d'onomatopées (« bip/boup », « sifflement », « trille ») ni de démonstrations directes d'émotions**.
   - Identité narrative spécifique au mod : les 6 pouvoirs de prestige (*Stigmate de Force*, *Cicatrice de Force*, *Spectre de la Force*, *Affranchi de la Force*, *Déchirure de la Force*, *Écho des Liens*) s'adossent à la philosophie de Kreia et aux blessures de la Force propres à KotOR 2.
   - **Contrainte d'encodage en jeu** : n'employer que des caractères Windows-1252 (CP1252) dans les descriptions destinées au jeu (`<=`, `>=`, `->` plutôt que `≤`, `≥`, `→`).
   - **Piège édition CSV par script** : toujours ouvrir les CSV avec `csv.reader(open(..., newline=""))` ou `io.StringIO(text, newline="")` — **ne jamais passer `text.splitlines()` à `csv.reader()`**, qui supprime les `\n` internes des cellules multilignes entre guillemets.
2. **Guides du joueur FR** :
   - Sources Markdown FR : `docs/README.md`, `docs/01_*.md` à `08_*.md` (guide complet) et `docs/MEMENTO_BUILDS.md` (mémento synthèse 6 pages A4).
3. **Passages de relais** :
   - **Localisation anglaise** (`csv/en/`, `docs/en/`, `docs/HOW_TO_TRANSLATE.md`) : assurée par le nid **[Traducteur-EN](../Traducteur-EN/intent.md)** — lui écrire dans son `inbox.md` après toute mise à jour des textes ou guides FR.
   - **Fabrication & livraison** (`build_pdf.py`, `build_installer.py`, `installer/`, `dist/`) : assurées par le nid **[Distribution](../Distribution/intent.md)** — lui écrire dans son `inbox.md` dès que des textes ou guides sont prêts à être publiés.
