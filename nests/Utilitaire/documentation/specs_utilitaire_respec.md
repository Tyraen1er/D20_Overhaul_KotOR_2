# Cahier des charges — Utilitaire autonome de Conversion & Respec (`KotOR 2 D20-Overhaul`)

**Statut :** Acté le 24/11/2026  
**Format cible :** Application Windows autonome (`.exe`), totalement séparée du jeu (aucune injection DLL, aucun risque de conflit avec Steam ou TSLRCM).

---

## 1. Objectif général

Fournir aux joueurs un outil graphique simple et sûr permettant :
1. De **convertir une sauvegarde** entre le jeu **Vanilla (TSLRCM)** et le mod **D20-Overhaul** (dans les deux sens).
2. De **réinitialiser et reconstruire un personnage (Respec)** niveau par niveau — caractéristiques, classe, compétences, dons, pouvoirs et multiclassage — sans avoir à manipuler KSE manuellement.

---

## 2. Parcours utilisateur

### Étape 1 — Sélection de la sauvegarde
- Détection automatique du répertoire `saves/` de l'installation KotOR 2 (avec possibilité de parcourir manuellement un autre dossier).
- Liste des sauvegardes triées par date (nom de la sauvegarde, zone, niveau, date), avec **détection automatique du profil** de la sauvegarde : **`D20-Overhaul`** ou **`Vanilla`**.
- Sélection du personnage à éditer (**Exilé** par défaut, ou l'un des compagnons présents dans la sauvegarde).
- **Sécurité obligatoire :** création automatique d'un **backup complet horodaté** de la sauvegarde avant toute écriture.

### Étape 2 — Choix de l'action
Trois modes principaux :
1. **Conversion de sauvegarde** (`Vanilla → D20-Overhaul` ou `D20-Overhaul → Vanilla`) :
   - Automatise au maximum la conversion en s'appuyant sur l'historique `LvlStatList` (en conservant par défaut le niveau exact de prise de la classe de prestige lorsqu'il est enregistré).
   - Retire les dons/pouvoirs/variables incompatibles avec le mode cible et recalibre les quotas.
   - **Dons non convertibles :** tous les dons non convertibles sont mis en suspens et soumis à l'utilisateur dans l'outil pour qu'il choisisse un don de remplacement. **Règle de cascade :** si le nouveau don choisi à un niveau donné avait déjà été pris à un niveau ultérieur, ce choix ultérieur est libéré et devient à son tour un créneau supplémentaire à choisir.
   - **Objets custom (`D20-Overhaul → Vanilla`) :** remplacés par leur équivalent vanilla s'il existe (ex. `ov1m_*` → arme à deux mains d'origine), sinon supprimés avec **remboursement de leur prix d'achat en crédits** ; un récapitulatif détaillant les objets convertis, les objets supprimés et les crédits remboursés est affiché avant confirmation.
2. **Respec** :
   - Détecte automatiquement si la sauvegarde courante est en **D20-Overhaul** ou en **Vanilla** (avec possibilité de confirmer le mode détecté), puis applique les tables et règles correspondantes (`feat.2da`, `featgain.2da`, `classpowergain.2da`, `spells.2da`).
   - Permet de **gagner ou perdre des niveaux** (choix du niveau cible) **sans modifier `Experience`** (permettant ainsi au joueur de remonter ses niveaux en jeu après une perte de niveau).
3. **Conversion + Respec (les deux à la fois)** :
   - Enchaîne la conversion de profil avec un parcours complet de Respec dans le mode cible (y compris la possibilité d'ajuster le niveau sans toucher à l'XP).

---

## 3. Fonctionnement de l'assistant de Respec

L'utilitaire reproduit un parcours complet de création + montée de niveau, du **Niveau 1** jusqu'au **niveau cible** choisi par l'utilisateur (niveau actuel par défaut, ou plus haut / plus bas — **`Experience` n'est jamais modifié**, de même que l'inventaire, l'alignement, l'apparence et l'état des quêtes) :

### A. Base du personnage (Niveau 1)
- **Répartition des caractéristiques de départ** (budget standard de création, modificateurs et coûts d20 respectés).
- **Choix de la classe de base** (Gardien, Sentinelle, Consulaire, ou classe de compagnon).

### B. Montée de niveau pas-à-pas (`Niv. 1 → Niv. N`)
Pour chaque niveau :
- **Point de caractéristique** (tous les 4 niveaux).
- **Points de compétences** (selon classe + modificateur d'Intelligence, plafonds `Niv + 3` classe / `(Niv + 3)/2` hors classe).
- **Choix de dons** (respectant les prérequis de niveau, de classe et d'arbre du mode actif : Overhaul ou Vanilla).
- **Choix de pouvoirs de la Force** (respectant les prérequis et quotas `classpowergain.2da` du mode actif).

### C. Bouton « Multiclassage »
- Un bouton **`Multiclassage`** est accessible à tout moment durant la montée de niveau dans l'utilitaire.
- Il permet au joueur de basculer vers une **classe de prestige** (Maître d'Armes, Maraudeur Sith, Jedi protecteur, Assassin Sith, Maître Jedi, Seigneur Sith) ou toute autre classe disponible à partir du niveau de son choix.
- **Liberté assumée :** ce bouton ne verrouille pas les restrictions scénaristiques ou d'alignement vanilla (il autorise donc volontairement des combinaisons/multiclassages inaccessibles en vanilla si le joueur le souhaite).

### D. Pré-sélection par défaut des choix précédents
- **Principe clé :** par défaut, toutes les options (caractéristiques de départ, classe, compétences, dons, pouvoirs, niveau de multiclassage) sont **pré-sélectionnées avec les choix que le joueur avait déjà faits** sur sa sauvegarde.
  - *Exemple :* si le joueur avait pris *Robustesse* au niveau 5, *Robustesse* apparaît déjà pré-sélectionnée à l'étape du niveau 5 dans l'utilitaire ; valider toutes les étapes sans rien changer restitue un personnage identique à l'original.
- **Note technique sur l'ordre historique (`LvlStatList`) :** le format `.utc` de KotOR 2 enregistre bien une liste `LvlStatList` niveau par niveau pour l'Exilé (et les niveaux gagnés après recrutement par les compagnons) contenant la classe prise (`LvlStatClass`, donc le niveau exact de prise de la classe de prestige), les dons (`FeatList`), les compétences (`SkillList`/`SkillPoints`), les PV et les PF. En revanche, les pouvoirs de la Force (`ClassList[].KnownList0`) ne figurent pas dans `LvlStatList`, et les niveaux pré-recrutement des compagnons n'y sont pas enregistrés (`LvlStatList` vide à l'arrivée). L'outil lit donc `LvlStatList` **en priorité**, et utilise une reconstruction déterministe légale en repli pour les pouvoirs et les niveaux sans historique.

---

## 4. Architecture technique envisagée

- **Langage & librairies :** Python 3 + `pykotor` (lecture/écriture native des sauvegardes `SAVEGAME.sav`, `PARTYTABLE.res`, `GLOBALVARS.res`, `.utc`, `.2da`, `dialog.tlk`) + interface graphique `PySide6` (Qt Widgets).
- **Détection Overhaul vs Vanilla :** basée sur la présence de dons `ID >= 245` dans le `.utc` du personnage et/ou la présence des fichiers Overhaul dans `Override/` (avec sélecteur manuel de secours).
- **Distribution :** compilé en exécutable autonome Windows (`.exe`) via `PyInstaller` (`--onefile --windowed`), livré à part du dossier `Override/`.
