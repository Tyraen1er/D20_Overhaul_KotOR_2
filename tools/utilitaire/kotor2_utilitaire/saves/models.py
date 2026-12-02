"""Modèles de données pour les sauvegardes et personnages KotOR 2."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class SaveProfile(str, Enum):
    """Profil détecté pour une sauvegarde."""

    VANILLA = "vanilla"
    OVERHAUL = "overhaul"
    UNKNOWN = "unknown"


@dataclass(slots=True)
class LevelHistoryEntry:
    """Entrée d'historique d'un niveau issue de `LvlStatList`."""

    level: int
    class_id: int
    hit_die: int = 0
    force_points: int = 0
    ability_increase: int | None = None  # 0=Str, 1=Dex, 2=Con, 3=Int, 4=Wis, 5=Cha
    skill_points_left: int = 0
    skill_ranks: list[int] = field(default_factory=list)
    feats: list[int] = field(default_factory=list)
    spells: list[int] = field(default_factory=list)


@dataclass(slots=True)
class CharacterRecord:
    """Instantané en lecture d'un personnage (Exilé ou compagnon)."""

    slot_id: str  # "pc" ou "availnpc0".."availnpc11"
    is_pc: bool
    npc_index: int | None  # None pour PC, 0..11 pour compagnon
    in_party: bool
    name: str
    tag: str
    classes: list[tuple[int, int]]  # [(class_id, class_level), ...]
    total_level: int
    experience: int
    abilities: dict[str, int]  # Str, Dex, Con, Int, Wis, Cha
    feats: list[int]
    spells: list[int]
    skills: list[int]
    level_history: list[LevelHistoryEntry] = field(default_factory=list)
    equipped_resrefs: list[str] = field(default_factory=list)
    source_location: str = ""  # ex. "103per.sav/Module.ifo:Mod_PlayerList[0]" ou "availnpc0.utc"


@dataclass(slots=True)
class SaveSummary:
    """Métadonnées et contenu principal d'une sauvegarde KotOR 2."""

    save_dir: Path
    folder_name: str
    save_name: str
    pc_name: str
    area_name: str
    last_module: str
    time_played_seconds: int
    modified_timestamp: float
    gold: int
    xp_pool: int
    profile: SaveProfile
    profile_reasons: list[str] = field(default_factory=list)
    characters: list[CharacterRecord] = field(default_factory=list)
    shared_inventory_resrefs: list[str] = field(default_factory=list)
