"""Campagne 2 (BUG-011a) : Ambidextrie I–III en jeu (+ cumul Techniques Echanis & FOR négative).

Exécuter avec le Python système :
  python nests/Test/content/run_bug011a_ambi.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import requests

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
VENV_PY = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
PREP_SCRIPT = SCRIPT_DIR / "prepare_crit_scenario.py"
OUT_DIR = Path(r"C:\Users\emman\AppData\Local\Temp\kotor2_bug011a")
OUT_DIR.mkdir(parents=True, exist_ok=True)
CL = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\combat_log.txt")
FB = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\feedback_log.txt")
URL = "http://127.0.0.1:8081"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import kotor2_driver as drv  # noqa: E402

REMOVE_TREES = [
    "248", "249", "250",  # Armes lourdes
    "251", "252", "253",  # Duel
    "254", "255", "256",  # Double arme
    "281", "282", "283",  # Armure légère
    "284", "285", "286",  # Armure tactique
    "287", "288", "289",  # Armure lourde
    "297", "298", "299",  # Gamorréen
    "303", "304", "305",  # Kraith
    "306", "307", "308",  # Gand
    "309", "310", "311",  # Matukai
    "312", "313", "314",  # Nomi
    "113", "114", "115",  # Dueling vanilla
    "3", "9", "85",       # TWF vanilla (pour isoler BUG-011a)
]

# Utiliser deux vibrolames identiques (w_melee_01) — vérifier main directrice & main secondaire
LOTS: dict[str, dict[str, Any]] = {
    "a0_base": {
        "feats": [],
        "str": 18,
        "dex": 10,
        "desc": "Base (sans Ambidextrie, sans Echani, FOR 18/+4, DEX 10/+0)",
    },
    "a1_ambi1": {
        "feats": ["245"],
        "str": 18,
        "dex": 10,
        "desc": "Ambidextrie I (FOR 18/+4, DEX 10/+0) — attendu +0/+4 (net -6/-6)",
    },
    "a2_ambi2": {
        "feats": ["245", "246"],
        "str": 18,
        "dex": 10,
        "desc": "Ambidextrie II (FOR 18/+4, DEX 10/+0) — attendu +2/+6 (net -4/-4)",
    },
    "a3_ambi3": {
        "feats": ["245", "246", "247"],
        "str": 18,
        "dex": 10,
        "desc": "Ambidextrie III (FOR 18/+4, DEX 10/+0) — attendu +4/+8 (net -2/-2)",
    },
    "a4_ambi2_ech2_negstr": {
        "feats": ["245", "246", "300", "301"],
        "str": 8,
        "dex": 20,
        "desc": "Ambidextrie II + Echani II (FOR 8/-1, DEX 20/+5)",
    },
    "a5_ambi3_ech3_negstr": {
        "feats": ["245", "246", "247", "300", "301", "302"],
        "str": 8,
        "dex": 20,
        "desc": "Ambidextrie III + Echani III (FOR 8/-1, DEX 20/+5)",
    },
}


def _prep(lot_name: str, cfg: dict[str, Any]) -> str:
    keep = set(cfg["feats"])
    dynamic_rem = [f for f in ("245", "246", "247", "300", "301", "302") if f not in keep]
    args = [
        "avant-combat",
        "--name", f"BUG011A_{lot_name.upper()}",
        "--clean-inv",
        "--inv", "w_melee_01",
        "--clear-equip",
        "--equip", "right=w_melee_01", "left=w_melee_01",
        "--remove-feats", *REMOVE_TREES, *dynamic_rem,
    ]
    if cfg["feats"]:
        args += ["--feats", *cfg["feats"]]
    args += [
        "--str", str(cfg["str"]),
        "--dex", str(cfg["dex"]),
        "--con", "26",
        "--pc-hitdie", "100",
        "--pc-hp", "900",
        "--npc-tag", "sith_boarder",
        "--npc-hp", "900",
        "--npc-ac", "10",
        "--npc-nat-ac", "0",
        "--npc-dex", "10",
        "--npc-disarm",
        "--teleport", "53.05", "49.40", "1.80",
        "--face", "53.05", "48.16",
    ]
    res = subprocess.run([str(VENV_PY), str(PREP_SCRIPT), *args], cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    # Mettre SWVarTable.ByteArray[22] = 0 pour éviter Gamorréen
    slot_code = r"""
import pathlib, sys
sys.path.insert(0, r"tools/utilitaire")
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import read_gff, bytes_gff
from pykotor.resource.type import ResourceType
from kotor2_utilitaire.editor.archive import replace_resources

save_dir = pathlib.Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\cloudsaves\50430446\000099 - TEST_AUTO")
sav_path = save_dir / "SAVEGAME.sav"
sav_bytes = sav_path.read_bytes()
sav = read_erf(sav_bytes)
sub_bytes = sav.get("005ebo", ResourceType.SAV)
sub = read_erf(sub_bytes)
ifo = read_gff(sub.get("module", ResourceType.IFO))
pc = ifo.root.get_list("Mod_PlayerList")[0]
sw = pc.get_struct("SWVarTable")
ba = sw.get_list("ByteArray")
ba[22].set_uint8("Variable", 0)
sw.set_list("ByteArray", ba)
pc.set_struct("SWVarTable", sw)
pl = ifo.root.get_list("Mod_PlayerList")
pl[0] = pc
ifo.root.set_list("Mod_PlayerList", pl)
new_sub = replace_resources(sub_bytes, {("module", ResourceType.IFO): bytes_gff(ifo)})
new_sav = replace_resources(sav_bytes, {("005ebo", ResourceType.SAV): new_sub})
sav_path.write_bytes(new_sav)
"""
    subprocess.run([str(VENV_PY), "-c", slot_code], cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _pause(want: bool) -> None:
    g = drv.read_game_state()
    if g.get("fresh") and g.get("paused") is not None and g.get("paused") != want:
        drv.do_press("space", hold=0.08, remote_url=URL)
        time.sleep(0.3)


def _target_sith() -> None:
    for _ in range(6):
        g = drv.read_game_state()
        if "sith" in (g.get("target_name") or "").lower():
            return
        drv.do_press("e", hold=0.07, remote_url=URL)
        time.sleep(0.2)


def _parse_attacks(cl_txt: str) -> dict[str, Any]:
    main_lines = []
    off_lines = []
    lines = cl_txt.splitlines()
    for i, ln in enumerate(lines):
        if re.search(r"\]\s*(?:\[[^\]]+\]\s*)?Ilmiane\s+(?:réussit|rate)\s+son\s+attaque", ln):
            if i + 1 < len(lines) and "Décomposition de l'attaque" in lines[i + 1]:
                bd = re.sub(r"^\[[^\]]+\]\s*", "", lines[i + 1].strip())
                if "Main directrice" in bd:
                    main_lines.append(bd)
                elif "Main secondaire" in bd:
                    off_lines.append(bd)
    return {
        "main_count": len(main_lines),
        "off_count": len(off_lines),
        "main_unique": list(dict.fromkeys(main_lines))[:4],
        "off_unique": list(dict.fromkeys(off_lines))[:4],
    }


def run_lot(name: str, cfg: dict[str, Any], *, from_ingame: bool) -> dict[str, Any]:
    print(f"\n>>> {name}: {cfg['desc']} <<<", flush=True)
    print(_prep(name, cfg))
    cl_off = CL.stat().st_size if CL.exists() else 0
    try:
        drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame, "wait_load_s": 7.0}, remote_url=URL)
    except Exception as e:
        print("  load note:", e)
    _pause(True)
    _target_sith()
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.2)
    _pause(False)
    time.sleep(10.0)
    _pause(True)
    cl_txt = CL.read_bytes()[cl_off:].decode("cp1252", errors="replace") if CL.exists() else ""
    (OUT_DIR / f"{name}_combat.txt").write_text(cl_txt, encoding="utf-8")
    parsed = _parse_attacks(cl_txt)
    print(f"  MAIN ({parsed['main_count']}):", parsed["main_unique"][:2], flush=True)
    print(f"  OFF  ({parsed['off_count']}):", parsed["off_unique"][:2], flush=True)
    return {"lot": name, "desc": cfg["desc"], "parsed": parsed}


def main() -> int:
    # Assurer que le jeu est lancé (déjà lancé par campagne 6 normalement)
    st = requests.get(f"{URL}/status", timeout=5).json()
    from_ingame = bool(st.get("window") is not None and drv.read_game_state().get("ingame"))
    if st.get("window") is None:
        raise RuntimeError("KotOR 2 doit être lancé avant run_bug011a_ambi.py")
    results = []
    req = sys.argv[1:] or list(LOTS.keys())
    for i, nm in enumerate(req):
        results.append(run_lot(nm, LOTS[nm], from_ingame=(from_ingame if i == 0 else True)))
    (OUT_DIR / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== BUG-011a DONE ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
