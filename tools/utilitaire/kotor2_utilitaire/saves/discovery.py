"""Détection automatique du dossier KotOR 2 et de ses répertoires de sauvegardes."""

from __future__ import annotations

from pathlib import Path

COMMON_GAME_PATHS: tuple[Path, ...] = (
    Path(r"C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II"),
    Path(r"C:\Program Files\Steam\steamapps\common\Knights of the Old Republic II"),
    Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II"),
    Path(r"E:\SteamLibrary\steamapps\common\Knights of the Old Republic II"),
    Path(r"C:\GOG Games\Star Wars - KotOR2"),
    Path(r"C:\Program Files (x86)\GOG Galaxy\Games\Star Wars - KotOR2"),
)


def is_valid_game_dir(path: Path) -> bool:
    """Vérifie qu'un dossier correspond à une installation KotOR 2."""
    return path.is_dir() and (
        (path / "swkotor2.exe").is_file() or (path / "chitin.key").is_file()
    )


def detect_game_dir() -> Path | None:
    """Retourne le premier dossier KotOR 2 détecté sur la machine, sinon None."""
    for candidate in COMMON_GAME_PATHS:
        if is_valid_game_dir(candidate):
            return candidate
    return None


def find_save_roots(game_dir: Path) -> list[Path]:
    """Retourne les dossiers racines contenant des sauvegardes (`saves/` et `cloudsaves/<id>/`)."""
    roots: list[Path] = []
    saves_dir = game_dir / "saves"
    if saves_dir.is_dir():
        roots.append(saves_dir)

    cloudsaves_dir = game_dir / "cloudsaves"
    if cloudsaves_dir.is_dir():
        for child in sorted(cloudsaves_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("_backups"):
                roots.append(child)

    return roots


def is_valid_save_dir(path: Path) -> bool:
    """Vérifie qu'un dossier est une sauvegarde KotOR 2 complète."""
    return (
        path.is_dir()
        and (path / "SAVEGAME.sav").is_file()
        and (path / "savenfo.res").is_file()
    )


def discover_save_dirs(roots: list[Path]) -> list[Path]:
    """Liste tous les dossiers de sauvegarde valides, triés du plus récent au plus ancien."""
    found: list[Path] = []
    seen: set[Path] = set()

    for root in roots:
        if not root.is_dir():
            continue
        if is_valid_save_dir(root):
            resolved = root.resolve()
            if resolved not in seen:
                seen.add(resolved)
                found.append(root)
            continue

        for entry in root.iterdir():
            if entry.name.startswith("_backups"):
                continue
            if is_valid_save_dir(entry):
                resolved = entry.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    found.append(entry)

    found.sort(key=lambda p: (p / "SAVEGAME.sav").stat().st_mtime, reverse=True)
    return found
