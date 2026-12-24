"""Chargement dynamique des tables `.2da` et `dialog.tlk` depuis l'installation KotOR 2."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pykotor.extract.installation import Installation, SearchLocation
from pykotor.resource.formats.tlk import read_tlk
from pykotor.resource.formats.twoda import TwoDA, read_2da
from pykotor.resource.type import ResourceType

from ..saves.models import SaveProfile

# Correspondance class_id -> colonne spells.2da
CLASS_SPELL_COL: dict[int, str] = {
    3: "guardian",
    4: "consular",
    5: "sentinel",
    11: "weapmstr",
    12: "jedimaster",
    13: "watchman",
    14: "marauder",
    15: "sithlord",
    16: "assassin",
}

# Classes jouables/utilisables dans le sélecteur (exclut Minion=8 et BountyHunter(CUT)=10)
SELECTABLE_CLASS_IDS: tuple[int, ...] = (
    0,  # Soldier
    1,  # Scout
    2,  # Scoundrel
    3,  # Jedi Guardian
    4,  # Jedi Consular
    5,  # Jedi Sentinel
    6,  # Combat Droid
    7,  # Expert Droid
    9,  # Tech Specialist
    11,  # Jedi Weaponmaster
    12,  # Jedi Master
    13,  # Jedi Watchman
    14,  # Sith Marauder
    15,  # Sith Lord
    16,  # Sith Assassin
)

PRESTIGE_CLASS_IDS: frozenset[int] = frozenset({11, 12, 13, 14, 15, 16})

# Dons KotOR 2 transformant une compétence hors classe en compétence de classe (1 pt)
CLASS_SKILL_FEAT_TO_SKILL: dict[int, int] = {
    184: 0,  # CLASS_SKILL_COMPUTER_USE
    185: 1,  # CLASS_SKILL_DEMOLITIONS
    188: 2,  # CLASS_SKILL_STEALTH
    183: 3,  # CLASS_SKILL_AWARENESS
    186: 5,  # CLASS_SKILL_REPAIR
    187: 6,  # CLASS_SKILL_SECURITY
    189: 7,  # CLASS_SKILL_TREAT_INJURY
}

PC_ABILITY_POINT_BUY_BUDGET = 30


def ability_point_buy_cost(score: int) -> int:
    """Coût d20 KotOR 2 d'une caractéristique de base (base 8 = 0 pt).

    - 8 → 14 : 1 pt par point
    - 14 → 16 : 2 pts par point
    - 16 → 18 : 3 pts par point
    - > 18 : 4 pts par point
    """
    if score <= 8:
        return score - 8  # négatif si inférieur à 8 (certains droïdes/compagnons)
    cost = 0
    for s in range(9, score + 1):
        if s <= 14:
            cost += 1
        elif s <= 16:
            cost += 2
        elif s <= 18:
            cost += 3
        else:
            cost += 4
    return cost


def total_ability_point_buy(abilities: dict[str, int]) -> int:
    return sum(ability_point_buy_cost(v) for v in abilities.values())


def _safe_int(val: str | None, default: int = -1) -> int:
    if not val or val.strip() in ("", "****"):
        return default
    try:
        return int(float(val.strip()))
    except ValueError:
        return default


def _parse_prereq_list(val: str | None) -> list[int]:
    """Parse une chaîne de prérequis `spells.2da` (ex. '12' ou '12_15')."""
    if not val or val.strip() in ("", "****"):
        return []
    out: list[int] = []
    for part in val.strip().replace(",", "_").split("_"):
        p = part.strip()
        if p.isdigit():
            out.append(int(p))
    return out


@dataclass(slots=True)
class ClassDef:
    class_id: int
    label: str
    code: str  # ex. "jgd", "jwm", "sol"
    name: str
    hit_die: int
    force_die: int
    skill_point_base: int
    is_prestige: bool
    is_force_user: bool
    bab_by_level: dict[int, int] = field(default_factory=dict)
    saves_by_level: dict[int, tuple[int, int, int]] = field(default_factory=dict)  # (fort, ref, will)
    feat_gain_by_level: dict[int, int] = field(default_factory=dict)
    power_gain_by_level: dict[int, int] = field(default_factory=dict)


@dataclass(slots=True)
class FeatDef:
    feat_id: int
    label: str
    name: str
    description: str
    min_char_level: int
    min_bab: int
    min_str: int
    min_dex: int
    min_int: int
    min_wis: int
    prereq_feats: list[int]  # AND
    or_req_feats: list[int]  # OR (au moins un requis si non vide)
    req_skill: int
    class_list: dict[str, int]  # code -> 0 (general), 1 (bonus), 3 (granted), 4 (unavailable)
    class_granted: dict[str, int]  # code -> niveau de classe où le don est accordé
    pc_granted: dict[str, int]  # code -> niveau de classe PC où le don est accordé


@dataclass(slots=True)
class SpellDef:
    spell_id: int
    label: str
    name: str
    description: str
    is_force_power: bool
    prereq_spells: list[int]
    min_level_by_class: dict[int, int]  # class_id -> niveau min


@dataclass(slots=True)
class SkillDef:
    skill_id: int
    label: str
    name: str
    key_ability: str
    class_skill_codes: set[str]


@dataclass
class Ruleset:
    """Ensemble complet des règles d20 pour un mode (`OVERHAUL` ou `VANILLA`)."""

    profile: SaveProfile
    classes: dict[int, ClassDef]
    feats: dict[int, FeatDef]
    spells: dict[int, SpellDef]
    skills: list[SkillDef]
    tlk: Any | None = None

    def get_class(self, class_id: int) -> ClassDef:
        if class_id in self.classes:
            return self.classes[class_id]
        return next(iter(self.classes.values()))

    def feat_slots_for_level(self, class_id: int, class_level: int) -> int:
        cdef = self.get_class(class_id)
        return cdef.feat_gain_by_level.get(class_level, 0)

    def power_slots_for_level(self, class_id: int, class_level: int) -> int:
        cdef = self.get_class(class_id)
        return cdef.power_gain_by_level.get(class_level, 0)

    def auto_granted_feats(
        self, class_id: int, class_level: int, is_pc: bool
    ) -> list[int]:
        """Retourne les dons accordés automatiquement par cette classe à ce niveau de classe."""
        cdef = self.get_class(class_id)
        code = cdef.code
        granted: list[int] = []
        for fid, fdef in self.feats.items():
            g_lvl = fdef.class_granted.get(code, -1)
            pc_lvl = fdef.pc_granted.get(code, -1) if is_pc else -1
            if g_lvl == class_level or (is_pc and pc_lvl == class_level):
                granted.append(fid)
        return granted

    def is_class_skill(
        self,
        class_id: int,
        skill_id: int,
        owned_feats: set[int] | None = None,
    ) -> bool:
        if not (0 <= skill_id < len(self.skills)):
            return False
        cdef = self.get_class(class_id)
        if cdef.code in self.skills[skill_id].class_skill_codes:
            return True
        if owned_feats:
            for fid, mapped_skill in CLASS_SKILL_FEAT_TO_SKILL.items():
                if mapped_skill == skill_id and fid in owned_feats:
                    return True
        return False

    def skill_points_for_level(
        self, class_id: int, char_level: int, int_score: int
    ) -> int:
        """Calcule les points de compétences gagnés à ce niveau (règles KotOR 2 : base + mod INT)."""
        cdef = self.get_class(class_id)
        int_mod = (int_score - 10) // 2
        per_level = max(1, cdef.skill_point_base + int_mod)
        return per_level * 4 if char_level == 1 else per_level

    def is_feat_selectable(
        self,
        feat_id: int,
        *,
        class_id: int,
        char_level: int,
        bab: int,
        abilities: dict[str, int],
        owned_feats: set[int],
    ) -> tuple[bool, str]:
        """Vérifie si un don peut être sélectionné à ce niveau. Retourne (ok, raison)."""
        fdef = self.feats.get(feat_id)
        if fdef is None:
            return False, "Don inconnu dans ce profil"
        if feat_id in owned_feats:
            return False, "Déjà acquis"

        cdef = self.get_class(class_id)
        list_val = fdef.class_list.get(cdef.code, 4)
        # 0 = selectable general, 1 = selectable bonus ; 3 = granted only, 4 = unavailable
        if list_val not in (0, 1):
            return False, "Indisponible pour cette classe"

        if fdef.min_char_level > 0 and char_level < fdef.min_char_level:
            return False, f"Niveau {fdef.min_char_level} requis"
        if fdef.min_bab > 0 and bab < fdef.min_bab:
            return False, f"BBA {fdef.min_bab} requis"
        if fdef.min_str > 0 and abilities.get("Str", 10) < fdef.min_str:
            return False, f"FOR {fdef.min_str} requise"
        if fdef.min_dex > 0 and abilities.get("Dex", 10) < fdef.min_dex:
            return False, f"DEX {fdef.min_dex} requise"
        if fdef.min_int > 0 and abilities.get("Int", 10) < fdef.min_int:
            return False, f"INT {fdef.min_int} requise"
        if fdef.min_wis > 0 and abilities.get("Wis", 10) < fdef.min_wis:
            return False, f"SAG {fdef.min_wis} requise"

        for req in fdef.prereq_feats:
            if req not in owned_feats:
                rname = self.feats[req].name if req in self.feats else f"#{req}"
                return False, f"Prérequis : {rname}"

        if fdef.or_req_feats and not any(r in owned_feats for r in fdef.or_req_feats):
            names = [
                self.feats[r].name if r in self.feats else f"#{r}"
                for r in fdef.or_req_feats
            ]
            return False, "Un requis : " + " / ".join(names)

        return True, ""

    def is_spell_selectable(
        self,
        spell_id: int,
        *,
        class_id: int,
        char_level: int,
        owned_spells: set[int],
    ) -> tuple[bool, str]:
        """Vérifie si un pouvoir de la Force peut être sélectionné à ce niveau."""
        sdef = self.spells.get(spell_id)
        if sdef is None or not sdef.is_force_power:
            return False, "Non sélectionnable"
        if spell_id in owned_spells:
            return False, "Déjà acquis"

        min_lvl = sdef.min_level_by_class.get(class_id, -1)
        if min_lvl < 0:
            return False, "Indisponible pour cette classe"
        if char_level < min_lvl:
            return False, f"Niveau {min_lvl} requis"

        for req in sdef.prereq_spells:
            if req not in owned_spells:
                rname = self.spells[req].name if req in self.spells else f"#{req}"
                return False, f"Prérequis : {rname}"

        return True, ""

    def compute_bab(self, class_levels: dict[int, int]) -> int:
        total = 0
        for cid, lvl in class_levels.items():
            if lvl <= 0:
                continue
            cdef = self.get_class(cid)
            total += cdef.bab_by_level.get(lvl, lvl)
        return total

    def compute_base_saves(self, class_levels: dict[int, int]) -> tuple[int, int, int]:
        fort = ref = will = 0
        for cid, lvl in class_levels.items():
            if lvl <= 0:
                continue
            cdef = self.get_class(cid)
            f, r, w = cdef.saves_by_level.get(lvl, (0, 0, 0))
            fort += f
            ref += r
            will += w
        return fort, ref, will


def _tlk_text(tlk: Any | None, strref: int, fallback: str) -> str:
    if tlk is not None and strref >= 0:
        try:
            entry = tlk.get(strref)
            if entry is not None and getattr(entry, "text", "").strip():
                return entry.text.strip()
        except Exception:
            pass
    return fallback


def _read_2da_from_inst(
    inst: Installation, name: str, locations: list[SearchLocation]
) -> TwoDA | None:
    res = inst.resource(name, ResourceType.TwoDA, locations)
    if res is None:
        return None
    return read_2da(res.data)


def load_ruleset(
    game_dir: Path, profile: SaveProfile,
    *, table_provider: Callable[[str], TwoDA | None] | None = None, talktable: Any | None = None,
) -> Ruleset:
    """Charge les tables `.2da` et `dialog.tlk` de l'installation pour le profil demandé.

    - `OVERHAUL` : lit `Override` puis `chitin.key` (BIF).
    - `VANILLA` : lit `chitin.key` (BIF) directement pour ignorer les tables Overhaul d'`Override`.
    """
    if table_provider is None:
        inst = Installation(game_dir)
        tlk_path = game_dir / "dialog.tlk"
        tlk = read_tlk(tlk_path) if tlk_path.is_file() else None
        locations = (
            [SearchLocation.OVERRIDE, SearchLocation.CHITIN]
            if profile == SaveProfile.OVERHAUL else [SearchLocation.CHITIN]
        )

        def table_provider(name: str) -> TwoDA | None:
            return _read_2da_from_inst(inst, name, locations)
    else:
        tlk = talktable

    classes_2da = table_provider("classes")
    feat_2da = table_provider("feat")
    featgain_2da = table_provider("featgain")
    powergain_2da = table_provider("classpowergain")
    spells_2da = table_provider("spells")
    skills_2da = table_provider("skills")

    if any(t is None for t in (classes_2da, feat_2da, featgain_2da, powergain_2da, spells_2da, skills_2da)):
        raise RuntimeError(f"Tables .2da introuvables dans {game_dir}")

    assert classes_2da and feat_2da and featgain_2da and powergain_2da and spells_2da and skills_2da

    # 1. Classes
    classes: dict[int, ClassDef] = {}
    fg_headers = set(featgain_2da.get_headers())
    pg_headers = set(powergain_2da.get_headers())
    atk_cache: dict[str, TwoDA | None] = {}
    sav_cache: dict[str, TwoDA | None] = {}

    for i in range(classes_2da.get_height()):
        row = classes_2da.get_row(i)
        label = row.get_string("label")
        code = row.get_string("featstable").strip().lower()
        name_ref = _safe_int(row.get_string("name"), -1)
        name = _tlk_text(tlk, name_ref, label)
        hit_die = max(1, _safe_int(row.get_string("hitdie"), 8))
        force_die = max(0, _safe_int(row.get_string("forcedie"), 0))
        sp_base = max(1, _safe_int(row.get_string("skillpointbase"), 1))

        # BAB table
        bab_by_lvl: dict[int, int] = {}
        atk_name = row.get_string("attackbonustable").strip().lower()
        if atk_name and atk_name != "****":
            if atk_name not in atk_cache:
                atk_cache[atk_name] = table_provider(atk_name)
            atk_2da = atk_cache[atk_name]
            if atk_2da is not None:
                for r_idx in range(atk_2da.get_height()):
                    bab_by_lvl[r_idx + 1] = max(0, _safe_int(atk_2da.get_row(r_idx).get_string("bab"), 0))

        # Saves table
        saves_by_lvl: dict[int, tuple[int, int, int]] = {}
        sav_name = row.get_string("savingthrowtable").strip().lower()
        if sav_name and sav_name != "****":
            if sav_name not in sav_cache:
                sav_cache[sav_name] = table_provider(sav_name)
            sav_2da = sav_cache[sav_name]
            if sav_2da is not None:
                for r_idx in range(sav_2da.get_height()):
                    sr = sav_2da.get_row(r_idx)
                    saves_by_lvl[r_idx + 1] = (
                        max(0, _safe_int(sr.get_string("fortsave"), 0)),
                        max(0, _safe_int(sr.get_string("refsave"), 0)),
                        max(0, _safe_int(sr.get_string("willsave"), 0)),
                    )

        # Feat gain by level
        fg_by_lvl: dict[int, int] = {}
        reg_col = f"{code}_reg"
        bon_col = f"{code}_bon"
        for r_idx in range(featgain_2da.get_height()):
            fr = featgain_2da.get_row(r_idx)
            reg = max(0, _safe_int(fr.get_string(reg_col), 0)) if reg_col in fg_headers else 0
            bon = max(0, _safe_int(fr.get_string(bon_col), 0)) if bon_col in fg_headers else 0
            fg_by_lvl[r_idx + 1] = reg + bon

        # Power gain by level
        pg_by_lvl: dict[int, int] = {}
        if code in pg_headers:
            for r_idx in range(powergain_2da.get_height()):
                pr = powergain_2da.get_row(r_idx)
                pg_by_lvl[r_idx + 1] = max(0, _safe_int(pr.get_string(code), 0))

        classes[i] = ClassDef(
            class_id=i,
            label=label,
            code=code,
            name=name,
            hit_die=hit_die,
            force_die=force_die,
            skill_point_base=sp_base,
            is_prestige=(i in PRESTIGE_CLASS_IDS),
            is_force_user=(i in CLASS_SPELL_COL),
            bab_by_level=bab_by_lvl,
            saves_by_level=saves_by_lvl,
            feat_gain_by_level=fg_by_lvl,
            power_gain_by_level=pg_by_lvl,
        )

    # 2. Feats
    feat_headers = set(feat_2da.get_headers())
    known_codes = {c.code for c in classes.values() if c.code}
    feats: dict[int, FeatDef] = {}
    for i in range(feat_2da.get_height()):
        row = feat_2da.get_row(i)
        label = row.get_string("label").strip()
        if not label or label == "****":
            continue
        name = _tlk_text(tlk, _safe_int(row.get_string("name"), -1), label)
        desc = _tlk_text(tlk, _safe_int(row.get_string("description"), -1), "")
        prereqs = [
            p
            for p in (
                _safe_int(row.get_string("prereqfeat1"), -1),
                _safe_int(row.get_string("prereqfeat2"), -1),
            )
            if p >= 0
        ]
        or_reqs = [
            p
            for k in ("orreqfeat0", "orreqfeat1", "orreqfeat2", "orreqfeat3", "orreqfeat4")
            if k in feat_headers
            and (p := _safe_int(row.get_string(k), -1)) >= 0
        ]

        c_list: dict[str, int] = {}
        c_granted: dict[str, int] = {}
        pc_granted: dict[str, int] = {}
        for code in known_codes:
            lc = f"{code}_list"
            gc = f"{code}_granted"
            pcg = f"{code}_pc_granted"
            if lc in feat_headers:
                c_list[code] = _safe_int(row.get_string(lc), 4)
            if gc in feat_headers:
                val = _safe_int(row.get_string(gc), -1)
                if val > 0:
                    c_granted[code] = val
            if pcg in feat_headers:
                val = _safe_int(row.get_string(pcg), -1)
                if val > 0:
                    pc_granted[code] = val

        feats[i] = FeatDef(
            feat_id=i,
            label=label,
            name=name,
            description=desc,
            min_char_level=max(0, _safe_int(row.get_string("mincharlevel"), 0)),
            min_bab=max(0, _safe_int(row.get_string("minattackbonus"), 0)),
            min_str=max(0, _safe_int(row.get_string("minstr"), 0)),
            min_dex=max(0, _safe_int(row.get_string("mindex"), 0)),
            min_int=max(0, _safe_int(row.get_string("minint"), 0)),
            min_wis=max(0, _safe_int(row.get_string("minwis"), 0)),
            prereq_feats=prereqs,
            or_req_feats=or_reqs,
            req_skill=_safe_int(row.get_string("reqskill"), -1),
            class_list=c_list,
            class_granted=c_granted,
            pc_granted=pc_granted,
        )

    # 3. Spells / Force Powers
    sp_headers = set(spells_2da.get_headers())
    spells: dict[int, SpellDef] = {}
    for i in range(spells_2da.get_height()):
        row = spells_2da.get_row(i)
        label = row.get_string("label").strip()
        if not label or label == "****":
            continue
        usertype = _safe_int(row.get_string("usertype"), 0)
        name = _tlk_text(tlk, _safe_int(row.get_string("name"), -1), label)
        desc = _tlk_text(tlk, _safe_int(row.get_string("spelldesc"), -1), "")
        prereqs = _parse_prereq_list(row.get_string("prerequisites")) if "prerequisites" in sp_headers else []

        min_lvl_by_cls: dict[int, int] = {}
        for cid, col in CLASS_SPELL_COL.items():
            if col in sp_headers:
                ml = _safe_int(row.get_string(col), -1)
                if ml >= 0:
                    min_lvl_by_cls[cid] = ml

        spells[i] = SpellDef(
            spell_id=i,
            label=label,
            name=name,
            description=desc,
            is_force_power=(usertype == 1 and bool(min_lvl_by_cls)),
            prereq_spells=prereqs,
            min_level_by_class=min_lvl_by_cls,
        )

    # 4. Skills
    sk_headers = set(skills_2da.get_headers())
    skills: list[SkillDef] = []
    for i in range(skills_2da.get_height()):
        row = skills_2da.get_row(i)
        label = row.get_string("label").strip()
        name = _tlk_text(tlk, _safe_int(row.get_string("name"), -1), label)
        key_abil = row.get_string("keyability").strip()
        cs_codes: set[str] = set()
        for code in known_codes:
            col = f"{code}_class"
            if col in sk_headers and _safe_int(row.get_string(col), 0) == 1:
                cs_codes.add(code)
        skills.append(
            SkillDef(
                skill_id=i,
                label=label,
                name=name,
                key_ability=key_abil,
                class_skill_codes=cs_codes,
            )
        )

    return Ruleset(
        profile=profile,
        classes=classes,
        feats=feats,
        spells=spells,
        skills=skills,
        tlk=tlk,
    )


def _data_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "kotor2_utilitaire" / "data"
    return Path(__file__).resolve().parent.parent / "data"


def load_swap_map() -> dict[str, str]:
    """Charge la correspondance `res_1m -> res_2m` pour les armes 1M Overhaul (`ov1m_*`)."""
    p = _data_dir() / "gamorrean_swap_map.json"
    if not p.is_file():
        return {}
    entries = json.loads(p.read_text(encoding="utf-8"))
    mapping: dict[str, str] = {}
    for item in entries:
        r1 = str(item.get("res_1m", "")).strip().lower()
        r2 = str(item.get("res_2m", "")).strip().lower()
        if r1 and r2:
            mapping[r1] = r2
    return mapping
