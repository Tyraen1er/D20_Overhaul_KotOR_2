"""Moteur de règles d20, chargement .2da/TLK, reconstruction et conversion."""

from .converter import (
    ConvertedItemEntry,
    ItemConversionReport,
    RemovedItemEntry,
    convert_character_build,
    is_custom_overhaul_item,
    scan_custom_items_for_vanilla,
)
from .loader import (
    PRESTIGE_CLASS_IDS,
    SELECTABLE_CLASS_IDS,
    ClassDef,
    FeatDef,
    Ruleset,
    SkillDef,
    SpellDef,
    load_ruleset,
    load_swap_map,
)
from .reconstructor import (
    ABILITY_NAMES,
    NUM_SKILLS,
    CharacterBuild,
    LevelBuild,
    reconstruct_character_build,
)

__all__ = [
    "ABILITY_NAMES",
    "NUM_SKILLS",
    "PRESTIGE_CLASS_IDS",
    "SELECTABLE_CLASS_IDS",
    "CharacterBuild",
    "ClassDef",
    "ConvertedItemEntry",
    "FeatDef",
    "ItemConversionReport",
    "LevelBuild",
    "RemovedItemEntry",
    "Ruleset",
    "SkillDef",
    "SpellDef",
    "convert_character_build",
    "is_custom_overhaul_item",
    "load_ruleset",
    "load_swap_map",
    "reconstruct_character_build",
    "scan_custom_items_for_vanilla",
]
