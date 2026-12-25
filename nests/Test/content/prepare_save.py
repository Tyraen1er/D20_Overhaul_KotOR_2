"""Préparateur de sauvegarde jetable (`000099 - TEST_AUTO`) pour nests/Test.

Exécuter avec `.venv\\Scripts\\python.exe` (requiert `pykotor`) :
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_save.py clone avant-combat --solo
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_save.py clone avant-combat --teleport-to J4 --solo
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_save.py clone etabli
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_save.py inspect test_auto

Sécurité :
  - Ne modifie JAMAIS les sauvegardes sources (`000007 - Game6`, `000008 - Game7`, etc.).
  - Écrit EXCLUSIVEMENT dans `cloudsaves\\50430446\\000099 - TEST_AUTO` et `%TEMP%\\kotor2_area_map.json`.
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import sys
import time
from pathlib import Path

from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import bytes_gff, read_gff, write_gff

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
for p_add in (str(SCRIPT_DIR), str(REPO_ROOT / "tools" / "utilitaire")):
    if p_add not in sys.path:
        sys.path.insert(0, p_add)

from kotor2_utilitaire.editor.archive import replace_resources  # noqa: E402
import sector_map  # noqa: E402

CLOUDSAVES_DIR = Path(
    r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\cloudsaves\50430446"
)
TARGET_SLOT_NAME = "000099 - TEST_AUTO"
TARGET_DIR = CLOUDSAVES_DIR / TARGET_SLOT_NAME

PRESETS: dict[str, str] = {
    "avant-combat": "000007 - Game6",
    "etabli": "000008 - Game7",
}


def _assert_safe_target(path: Path) -> None:
    resolved = path.resolve()
    # Ne pas suivre une jonction du slot jetable vers une sauvegarde personnelle.
    expected = CLOUDSAVES_DIR.resolve() / TARGET_SLOT_NAME
    if resolved != expected:
        raise RuntimeError(
            f"Refus d'écriture hors slot jetable autorisé : {resolved} != {expected}"
        )


def resolve_source(preset_or_folder: str) -> tuple[str, Path]:
    key = preset_or_folder.strip().lower()
    if key in PRESETS:
        folder = PRESETS[key]
        label = key
    else:
        folder = preset_or_folder.strip()
        label = folder
    src = CLOUDSAVES_DIR / folder
    if not src.is_dir():
        raise FileNotFoundError(f"Sauvegarde source introuvable : {src}")
    if src.resolve() == TARGET_DIR.resolve():
        raise ValueError("La source ne peut pas être le slot jetable lui-même.")
    return label, src


def set_save_name(save_dir: Path, new_name: str, *, save_number: int = 99) -> tuple[str, str, str]:
    _assert_safe_target(save_dir)
    nfo_path = save_dir / "savenfo.res"
    gff = read_gff(nfo_path)
    old_name = str(gff.root.acquire("SAVEGAMENAME", ""))
    area_name = str(gff.root.acquire("AREANAME", ""))
    last_module = str(gff.root.acquire("LASTMODULE", ""))
    gff.root.set_string("SAVEGAMENAME", new_name)
    # Mettre à jour TIMESTAMP (FILETIME Windows, 100 ns depuis 1601) et SAVENUMBER
    # afin que TEST_AUTO apparaisse toujours en 1re ligne du menu CHARGER (au-dessus des saves perso).
    if gff.root.exists("TIMESTAMP"):
        filetime_now = int((time.time() + 11644473600) * 10_000_000)
        gff.root.set_uint64("TIMESTAMP", filetime_now)
    if gff.root.exists("SAVENUMBER"):
        gff.root.set_uint32("SAVENUMBER", int(save_number))
    write_gff(gff, nfo_path)
    return old_name, area_name, last_module


def set_solo_mode(save_dir: Path, enabled: bool = True) -> None:
    _assert_safe_target(save_dir)
    pt_path = save_dir / "PARTYTABLE.res"
    if not pt_path.is_file():
        return
    gff = read_gff(pt_path)
    gff.root.set_uint8("PT_SOLOMODE", 1 if enabled else 0)
    write_gff(gff, pt_path)


def patch_active_module_in_test_save(
    save_dir: Path,
    *,
    last_module: str,
    reveal_map: bool = True,
    teleport_xy: tuple[float, float] | None = None,
    teleport_z: float | None = None,
    face_xy: tuple[float, float] | None = None,
) -> dict[str, object]:
    """Modifie de façon chirurgicale (via replace_resources) le module actif de 000099 - TEST_AUTO."""
    _assert_safe_target(save_dir)
    sav_path = save_dir / "SAVEGAME.sav"
    sav_bytes = sav_path.read_bytes()
    sav_erf = read_erf(sav_bytes)

    mod_res = next(
        (
            r
            for r in sav_erf
            if str(r.resref).lower() == last_module.lower() and r.restype.extension == "sav"
        ),
        None,
    )
    if mod_res is None:
        return {"patched": False, "reason": f"module {last_module} absent"}

    mod_bytes = bytes(mod_res.data)
    mod_erf = read_erf(mod_bytes)
    mod_replacements: dict[tuple[str, object], bytes] = {}
    summary: dict[str, object] = {"patched": False}

    if reveal_map:
        git_res = next((r for r in mod_erf if r.restype.extension == "git"), None)
        if git_res is not None:
            git_gff = read_gff(git_res.data)
            if git_gff.root.exists("AreaMap"):
                am = git_gff.root.get_struct("AreaMap")
                size = int(am.acquire("AreaMapDataSize", 0))
                if size > 0:
                    am.set_binary("AreaMapData", b"\xff" * size)
                    # PyKotor peut réutiliser les octets d'origine si seule la
                    # sous-structure est modifiée. Signaler le changement à la racine.
                    git_gff.root.set_struct("AreaMap", am)
                    mod_replacements[(str(git_res.resref).lower(), git_res.restype)] = bytes_gff(git_gff)
                    summary["map_fog_revealed_bytes"] = size
                    summary["patched"] = True

    if teleport_xy is not None:
        ifo_res = next((r for r in mod_erf if r.restype.extension == "ifo"), None)
        if ifo_res is not None:
            ifo_gff = read_gff(ifo_res.data)
            if ifo_gff.root.exists("Mod_PlayerList"):
                plist = ifo_gff.root.get_list("Mod_PlayerList")
                if plist and len(plist) > 0:
                    pc = plist[0]
                    tx, ty = float(teleport_xy[0]), float(teleport_xy[1])
                    pc.set_single("XPosition", tx)
                    pc.set_single("YPosition", ty)
                    if teleport_z is not None:
                        pc.set_single("ZPosition", float(teleport_z))
                    if face_xy is not None:
                        dx = float(face_xy[0]) - tx
                        dy = float(face_xy[1]) - ty
                        norm = math.hypot(dx, dy)
                        if norm > 1e-4:
                            pc.set_single("XOrientation", dx / norm)
                            pc.set_single("YOrientation", dy / norm)
                    ifo_gff.root.set_list("Mod_PlayerList", plist)
                    mod_replacements[(str(ifo_res.resref).lower(), ifo_res.restype)] = bytes_gff(ifo_gff)
                    summary["teleported_to"] = [round(tx, 3), round(ty, 3)]
                    summary["patched"] = True

    if mod_replacements:
        new_mod_bytes = replace_resources(mod_bytes, mod_replacements)  # type: ignore[arg-type]
        new_sav_bytes = replace_resources(
            sav_bytes,
            {(str(mod_res.resref).lower(), mod_res.restype): new_mod_bytes},
        )
        sav_path.write_bytes(new_sav_bytes)

    return summary


def inspect_save(save_dir: Path) -> dict[str, object]:
    nfo = read_gff(save_dir / "savenfo.res")
    save_name = str(nfo.root.acquire("SAVEGAMENAME", ""))
    area_name = str(nfo.root.acquire("AREANAME", ""))
    last_module = str(nfo.root.acquire("LASTMODULE", ""))

    solo = 0
    pt_path = save_dir / "PARTYTABLE.res"
    if pt_path.is_file():
        solo = int(read_gff(pt_path).root.acquire("PT_SOLOMODE", 0))

    erf = read_erf(save_dir / "SAVEGAME.sav")
    inv_items: list[tuple[str, int]] = []
    for res in erf:
        if res.resref.get().lower() == "inventory":
            inv = read_gff(res.data)
            item_list = inv.root.get_list("ItemList")
            if item_list is not None:
                for it in item_list:
                    tag = str(it.acquire("Tag", "")).strip()
                    stack = int(it.acquire("StackSize", 1))
                    inv_items.append((tag, stack))
            break

    return {
        "dir": str(save_dir),
        "save_name": save_name,
        "area_name": area_name,
        "last_module": last_module,
        "solo_mode": bool(solo),
        "inventory_count": len(inv_items),
        "inventory": inv_items,
    }


def _touch_save_slot(save_dir: Path) -> None:
    _assert_safe_target(save_dir)
    now = time.time()
    for f in save_dir.iterdir():
        if f.is_file():
            os.utime(f, (now, now))
    os.utime(save_dir, (now, now))


def cmd_clone(args: argparse.Namespace) -> int:
    label, src = resolve_source(args.source)
    _assert_safe_target(TARGET_DIR)

    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR)
    shutil.copytree(src, TARGET_DIR)

    save_name = args.name or f"TEST_AUTO ({label})"
    old_name, area_name, last_module = set_save_name(TARGET_DIR, save_name)

    if args.solo:
        set_solo_mode(TARGET_DIR, True)

    # Extraire une première fois la carte pour résoudre d'éventuelles cibles --teleport-to
    amap = sector_map.extract_area_map_from_save(TARGET_DIR, out_json=None)

    teleport_xy: tuple[float, float] | None = None
    teleport_z: float | None = None
    face_xy: tuple[float, float] | None = None

    if args.teleport:
        vals = [float(v) for v in args.teleport]
        teleport_xy = (vals[0], vals[1])
        if len(vals) >= 3:
            teleport_z = vals[2]
    elif args.teleport_to:
        px = float(amap.pc_initial.get("x", 0.0))
        py = float(amap.pc_initial.get("y", 0.0))
        goal = amap.resolve_target(args.teleport_to, from_xy=(px, py))
        gx, gy = float(goal["x"]), float(goal["y"])
        face_xy = (gx, gy)
        standoff = max(0.0, float(args.standoff))
        if standoff > 0.0 and goal.get("kind") != "sector":
            dx, dy = px - gx, py - gy
            dist = math.hypot(dx, dy)
            if dist > 1e-3:
                teleport_xy = (gx + (dx / dist) * standoff, gy + (dy / dist) * standoff)
            else:
                teleport_xy = (gx, gy)
        else:
            teleport_xy = (gx, gy)

    patch_info = patch_active_module_in_test_save(
        TARGET_DIR,
        last_module=last_module,
        reveal_map=not args.keep_fog,
        teleport_xy=teleport_xy,
        teleport_z=teleport_z,
        face_xy=face_xy,
    )

    # Ré-exporter la carte sectorisée finale (avec la nouvelle position PJ le cas échéant)
    map_out = Path(args.map_out)
    amap_final = sector_map.extract_area_map_from_save(TARGET_DIR, out_json=map_out)
    if teleport_xy is not None:
        pc = amap_final.pc_initial
        if (math.hypot(pc["x"] - teleport_xy[0], pc["y"] - teleport_xy[1]) > 0.01
                or (teleport_z is not None and abs(pc["z"] - teleport_z) > 0.01)):
            raise RuntimeError("Les coordonnées relues dans le clone ne correspondent pas à la téléportation.")

    # Toucher les mtimes en tout dernier pour garantir la 1re ligne du menu Charger
    _touch_save_slot(TARGET_DIR)

    info = inspect_save(TARGET_DIR)
    if args.solo and not info["solo_mode"]:
        raise RuntimeError("Mode Solo absent du clone. Vérifier PARTYTABLE.res.")
    if teleport_xy is not None and not patch_info.get("teleported_to"):
        raise RuntimeError("Téléportation absente du clone. Vérifier Mod_PlayerList.")
    print(f"[OK] Clone pret : {TARGET_DIR}")
    print(f"     Source     : {src.name} (nom original: {old_name!r})")
    print(f"     Nom jeu    : {info['save_name']!r}")
    print(f"     Zone       : {area_name!r} ({info['last_module']}) | Secteur PJ: {amap_final.pc_initial.get('sector')}")
    print(f"     Mode Solo  : {info['solo_mode']} | Brouillard carte révélé: {bool(patch_info.get('map_fog_revealed_bytes'))}")
    if patch_info.get("teleported_to"):
        print(f"     Téléporté  : {patch_info['teleported_to']}")
    print(f"     Inventaire : {info['inventory_count']} piles d'objets")
    print(f"     Carte JSON : {map_out} ({len(amap_final.pois)} POI, {len(amap_final.waypoints)} waypoints)")
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    if args.source.strip().lower() == "test_auto":
        src = TARGET_DIR
    else:
        _, src = resolve_source(args.source)
    info = inspect_save(src)
    print(f"Dossier    : {info['dir']}")
    print(f"Nom jeu    : {info['save_name']!r}")
    print(f"Zone       : {info['area_name']!r} ({info['last_module']}) | Solo={info['solo_mode']}")
    print(f"Inventaire : {info['inventory_count']} piles")
    if args.list_items:
        for tag, stack in info["inventory"]:  # type: ignore[union-attr]
            print(f"  - {tag} x{stack}")
    return 0


def cmd_clean(_args: argparse.Namespace) -> int:
    _assert_safe_target(TARGET_DIR)
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR)
        print(f"[OK] Slot jetable supprimé : {TARGET_DIR}")
    else:
        print(f"[INFO] Slot jetable déjà absent : {TARGET_DIR}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Préparateur de sauvegarde jetable 000099 - TEST_AUTO")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_clone = sub.add_parser("clone", help="Clone une sauvegarde de référence vers 000099 - TEST_AUTO")
    sp_clone.add_argument("source", help="Preset (avant-combat, etabli) ou nom de dossier")
    sp_clone.add_argument("--name", default=None, help="SAVEGAMENAME affiché dans le menu Charger")
    sp_clone.add_argument("--solo", action="store_true", help="Activer d'emblée le Mode Solo (PT_SOLOMODE=1)")
    sp_clone.add_argument("--keep-fog", action="store_true", help="Ne pas révéler le brouillard de la Carte (AreaMapData)")
    sp_clone.add_argument("--teleport-to", default=None, help="Téléporter le PJ vers un secteur (ex. J4) ou un POI (ex. workbench)")
    sp_clone.add_argument("--standoff", type=float, default=2.0, help="Distance d'arrêt devant un POI lors de --teleport-to (m)")
    sp_clone.add_argument("--teleport", nargs="+", type=float, default=None, help="Téléporter aux coordonnées X Y [Z]")
    sp_clone.add_argument("--map-out", default=str(sector_map.DEFAULT_MAP_JSON), help="Sortie JSON de la carte sectorisée")
    sp_clone.set_defaults(func=cmd_clone)

    sp_insp = sub.add_parser("inspect", help="Inspecte une sauvegarde en lecture seule")
    sp_insp.add_argument("source", help="Preset (avant-combat, etabli, test_auto) ou dossier")
    sp_insp.add_argument("--list-items", action="store_true", help="Lister les tags d'inventaire")
    sp_insp.set_defaults(func=cmd_inspect)

    sp_clean = sub.add_parser("clean", help="Supprime le slot jetable 000099 - TEST_AUTO")
    sp_clean.set_defaults(func=cmd_clean)

    return p


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
