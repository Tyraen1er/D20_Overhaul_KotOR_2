"""Couche de découverte, lecture, sauvegarde et écriture des sauvegardes KotOR 2."""

from .discovery import detect_game_dir, discover_save_dirs, find_save_roots
from .models import CharacterRecord, LevelHistoryEntry, SaveProfile, SaveSummary
from .reader import read_save_summary
from .writer import (
    apply_builds_to_save,
    apply_character_build_to_save,
    create_backup,
    roundtrip_copy_save,
)

__all__ = [
    "CharacterRecord",
    "LevelHistoryEntry",
    "SaveProfile",
    "SaveSummary",
    "apply_builds_to_save",
    "apply_character_build_to_save",
    "create_backup",
    "detect_game_dir",
    "discover_save_dirs",
    "find_save_roots",
    "read_save_summary",
    "roundtrip_copy_save",
]
