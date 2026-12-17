# Extra TLK Strings (EN) — Simulated Criticals Feedback & Scripted Ataru

> **Purpose**: Authoritative EN localization for `Distribution` (`tools/build_installer.py` -> `append_en.tlk` / `EN_TLK_FALLBACK_MAP`) and `Mod-Moteur` (`mods/overhaul/crit_log_strings.json`).
> **Scope**:
> 1. **13 Feedback messages** (`TLK_CRITLOG_*`, local StrRefs `136754..136766`) defined in `tools/build_overhaul.py` (`build_critical_log_strings()`, L2229-2259) and exported to `mods/overhaul/crit_log_strings.json`.
> 2. **New `FORCE_POWER_MOD_ATARU` `spelldesc`** defined in `tools/build_overhaul.py` (L1926-1931; name retains vanilla StrRef `111615`).
> **Encoding & Tokens**: 100% pure ASCII / strict Windows-1252 (`CP1252`), 0 `<CUSTOMxxxx>` tokens (dynamic values are concatenated in NWScript by `Ov_LogScriptCrit` and `Ov_AddCritSource` in `tools/build_scripts.py` L1634-1657).
> **Build note**: Threshold 21 is excluded from the usage build for this test package.

## 1. 13 Feedback Messages (`TLK_CRITLOG_*`)

Contract source: `mods/overhaul/crit_log_strings.json` (`tools/build_overhaul.py` L2229-2259).
All 13 EN strings already present in `mods/overhaul/crit_log_strings.json` are **verified and approved** against `csv/en/` and `docs/en/` terminology:

| Key | Local StrRef | FR (`dialog.tlk`) | EN (`append_en.tlk`) | Terminology & Render Check |
| :--- | :---: | :--- | :--- | :--- |
| `TLK_CRITLOG_PREFIX` | `136754` | `[Critique simulé]` | `[Simulated critical]` | Pure ASCII; `[Simulated critical] Attacker -> Victim` |
| `TLK_CRITLOG_MAIN_HAND` | `136755` | `main droite` | `main hand` | Pure ASCII; `\| main hand <Weapon>` |
| `TLK_CRITLOG_THRESHOLD` | `136756` | `seuil` | `threshold` | Pure ASCII; `\| d20 <N>, threshold <= <T>` |
| `TLK_CRITLOG_NO_ROLL` | `136757` | `sans jet propre` | `no separate roll` | Pure ASCII; `\| no separate roll` |
| `TLK_CRITLOG_MISSED` | `136758` | `aucun dégât ajouté` | `no damage added` | Pure ASCII; `\| no damage added` |
| `TLK_CRITLOG_DAMAGE` | `136759` | `dégâts perforants avant réductions` | `piercing damage before reductions` | Pure ASCII; `\| +<D> piercing damage before reductions` |
| `TLK_CRITLOG_DUEL` | `136760` | `Duel` | `Dueling` | Matches `Feats.csv` (`Dueling I-III`); `Dueling (+N)` |
| `TLK_CRITLOG_ATARU` | `136761` | `Ataru` | `Ataru` | Matches vanilla KotOR 2 EN (`Form IV: Ataru`); `Ataru (+1)` |
| `TLK_CRITLOG_CRYSTAL` | `136762` | `Cristal de l’Assassin Sith` | `Sith Assassin crystal` | Matches `06_weapons_workbench_and_crystal.md` (note: FR uses U+2019 `’`, valid CP1252 `0x92`; EN is pure ASCII) |
| `TLK_CRITLOG_BEACON` | `136763` | `Balise de ciblage` | `Targeting Beacon` | Matches `EN_TLK_FALLBACK_MAP` & `05_feat_access_and_companions.md` |
| `TLK_CRITLOG_ASSASSIN` | `136764` | `Tir Assassin III` | `Assassin Fire Specialization III` | Matches `Feats.csv` (`MOD_SPEC_ASSASSIN_3`) |
| `TLK_CRITLOG_AMBUSH` | `136765` | `Embuscade furtive` | `Stealth Ambush` | Matches `Craft.csv`, `06_weapons_workbench_and_crystal.md`, `07_combat_and_enemies.md` |
| `TLK_CRITLOG_SPECTRE` | `136766` | `Spectre de la Force III` | `Force Wraith III` | Matches `Feats.csv` (`XXXMASTER_FORCE_CAMOUFLAGE`) & `04_force_powers.md` |

## 2. New Scripted Ataru Description (`FORCE_POWER_MOD_ATARU` `spelldesc`)

Source: `tools/build_overhaul.py` L1926-1931 (name keeps vanilla StrRef `111615`).

- **FR (exact key in `dialog.tlk`)**:
```text
Technique de sabre laser, sans coût en points de Force. Ajoute une face à la plage de critique simulée et impose -4 à la parade des tirs de blaster. La Défense baisse de 2. Elle augmente de 3 à la place lorsque seul votre adversaire actuel vous attaque. Les effets demandent un sabre laser en main principale.
```

- **EN (`append_en.tlk`, strict CP1252 / pure ASCII)**:
```text
Lightsaber form, no Force Point cost. Adds +1 to the simulated critical threat range and imposes -4 to Blaster Bolt Deflection. Defense decreases by 2. It increases by 3 instead when only your current opponent is attacking you. Effects require a lightsaber in the main hand.
```

## 3. Ready-to-Integrate Python Mapping (`tools/build_installer.py`)

For `Distribution`:
- **Primary path for the 13 Feedback strings**: read `mods/overhaul/crit_log_strings.json` directly by `strref` / `TLK_CRITLOG_*` key (keeps exact parity with `Mod-Moteur`'s contract and avoids any apostrophe/casing mismatch).
- **`EN_TLK_FALLBACK_MAP` entries** (mandatory for `FORCE_POWER_MOD_ATARU` `spelldesc`, optional safety fallback for the 13 `TLK_CRITLOG_*` keys):

```python
EN_TLK_CRITIQUES_ATARU: dict[str, str] = {
    # FORCE_POWER_MOD_ATARU spelldesc (build_overhaul.py L1926-1931)
    (
        "Technique de sabre laser, sans coût en points de Force. "
        "Ajoute une face à la plage de critique simulée et impose -4 à la parade des tirs de blaster. "
        "La Défense baisse de 2. Elle augmente de 3 à la place lorsque seul votre adversaire actuel "
        "vous attaque. Les effets demandent un sabre laser en main principale."
    ): (
        "Lightsaber form, no Force Point cost. "
        "Adds +1 to the simulated critical threat range and imposes -4 to Blaster Bolt Deflection. "
        "Defense decreases by 2. It increases by 3 instead when only your current opponent "
        "is attacking you. Effects require a lightsaber in the main hand."
    ),
    # 13 Feedback messages (fallback safety mirror of mods/overhaul/crit_log_strings.json)
    "[Critique simulé]": "[Simulated critical]",
    "main droite": "main hand",
    "seuil": "threshold",
    "sans jet propre": "no separate roll",
    "aucun dégât ajouté": "no damage added",
    "dégâts perforants avant réductions": "piercing damage before reductions",
    "Duel": "Dueling",
    "Ataru": "Ataru",
    "Cristal de l’Assassin Sith": "Sith Assassin crystal",
    "Cristal de l'Assassin Sith": "Sith Assassin crystal",
    "Balise de ciblage": "Targeting Beacon",
    "Tir Assassin III": "Assassin Fire Specialization III",
    "Embuscade furtive": "Stealth Ambush",
    "Spectre de la Force III": "Force Wraith III",
}
```
