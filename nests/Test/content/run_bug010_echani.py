"""Campagne BUG-010 : vérification en jeu de Techniques Echanis III (CA totale et plafond DEX).

Exécuter avec le Python système (PIL, mss, requests, win32gui) :
  python nests/Test/content/run_bug010_echani.py [lot1 lot2 ...]

Pour chaque lot :
  1. Prépare `000099 - TEST_AUTO` via `prepare_crit_scenario.py` (`.venv`).
  2. Charge `000099 - TEST_AUTO` en jeu (`load_first_save`, heartbeat 6.8s inclus).
  3. Capture la fiche personnage (`u`) -> `%TEMP%\\kotor2_bug010\\<lot>_sheet.png`.
  4. Laisse l'ennemi attaquer 2–3 rounds pour enregistrer les jets d'attaque contre le PJ
     dans `combat_log.txt` -> `%TEMP%\\kotor2_bug010\\<lot>_combat.txt`.
  5. Enregistre le résumé JSON dans `%TEMP%\\kotor2_bug010\\<lot>.json`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
VENV_PY = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
PREP_SCRIPT = SCRIPT_DIR / "prepare_crit_scenario.py"
OUT_DIR = Path(r"C:\Users\emman\AppData\Local\Temp\kotor2_bug010")
OUT_DIR.mkdir(parents=True, exist_ok=True)

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import requests  # noqa: E402
import kotor2_driver as drv  # noqa: E402

# Dons concurrents à retirer pour garantir qu'Échani soit l'arbre actif
REMOVE_COMPETING_TREES = [
    "245", "246", "247",  # Ambidextrie I..III
    "248", "249", "250",  # Armes lourdes I..III
    "251", "252", "253",  # Duel I..III
    "254", "255", "256",  # Double arme I..III
    "281", "282", "283",  # Armure légère I..III
    "284", "285", "286",  # Armure tactique (intermédiaire) I..III
    "287", "288", "289",  # Armure lourde I..III
    "297", "298", "299",  # Gamorréen I..III (présent sur 000007!)
    "300", "301", "302",  # Techniques Échanis I..III
    "303", "304", "305",  # Kraith I..III
    "306", "307", "308",  # Gand I..III
    "309", "310", "311",  # Matukai I..III
    "312", "313", "314",  # Nomi I..III
    "113", "114", "115",  # Dueling vanilla
]

LOTS: dict[str, dict[str, Any]] = {
    "p1_m07_e2": {
        "pass": 1,
        "armor": "a_medium_07",
        "armor_label": "Maille en fibre verpine (base 40, CA 9 / DEX max +5)",
        "echani": 2,
        "tact_armor": False,
        "feats": ["6", "300", "301"],
    },
    "p1_m07_e3": {
        "pass": 1,
        "armor": "a_medium_07",
        "armor_label": "Maille en fibre verpine (base 40, CA 9 / DEX max +5)",
        "echani": 3,
        "tact_armor": False,
        "feats": ["6", "300", "301", "302"],
    },
    "p1_m08_e2": {
        "pass": 1,
        "armor": "a_medium_08",
        "armor_label": "Armure lourde krath (base 41, CA 10 / DEX max +4)",
        "echani": 2,
        "tact_armor": False,
        "feats": ["6", "300", "301"],
    },
    "p1_m08_e3": {
        "pass": 1,
        "armor": "a_medium_08",
        "armor_label": "Armure lourde krath (base 41, CA 10 / DEX max +4)",
        "echani": 3,
        "tact_armor": False,
        "feats": ["6", "300", "301", "302"],
    },
    "p2_m07_e2": {
        "pass": 2,
        "armor": "a_medium_07",
        "armor_label": "Maille en fibre verpine (base 40, CA 9 / DEX max +5)",
        "echani": 2,
        "tact_armor": True,
        "feats": ["6", "300", "301", "284", "285", "286"],
    },
    "p2_m07_e3": {
        "pass": 2,
        "armor": "a_medium_07",
        "armor_label": "Maille en fibre verpine (base 40, CA 9 / DEX max +5)",
        "echani": 3,
        "tact_armor": True,
        "feats": ["6", "300", "301", "302", "284", "285", "286"],
    },
    "p2_m08_e2": {
        "pass": 2,
        "armor": "a_medium_08",
        "armor_label": "Armure lourde krath (base 41, CA 10 / DEX max +4)",
        "echani": 2,
        "tact_armor": True,
        "feats": ["6", "300", "301", "284", "285", "286"],
    },
    "p2_m08_e3": {
        "pass": 2,
        "armor": "a_medium_08",
        "armor_label": "Armure lourde krath (base 41, CA 10 / DEX max +4)",
        "echani": 3,
        "tact_armor": True,
        "feats": ["6", "300", "301", "302", "284", "285", "286"],
    },
}


def _prep(lot_name: str, cfg: dict[str, Any]) -> str:
    args = [
        "avant-combat",
        "--name", f"BUG010_{lot_name.upper()}",
        "--clean-inv",
        "--inv", cfg["armor"],
        "--clear-equip",
        "--equip", f"body={cfg['armor']}",
        "--remove-feats", *REMOVE_COMPETING_TREES,
        "--feats", *cfg["feats"],
        "--str", "10",
        "--dex", "34",  # mod +12
        "--con", "26",
        "--pc-hitdie", "100",
        "--pc-hp", "600",
        "--npc-tag", "sith_boarder",
        "--npc-hp", "600",
        "--teleport", "52.8", "53.5", "1.80",
        "--face", "53.05", "48.16",
    ]
    cmd = [str(VENV_PY), str(PREP_SCRIPT), *args]
    res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    # Remettre SWVarTable.ByteArray[22] = 0 (slot arbre actif) dans 000099 - TEST_AUTO
    # pour que le script sélectionne proprement Techniques Échanis (et non Gamorréen hérité de 000007).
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
old_v = int(ba[22].acquire("Variable", 0))
ba[22].set_uint8("Variable", 0)
sw.set_list("ByteArray", ba)
pc.set_struct("SWVarTable", sw)
pl = ifo.root.get_list("Mod_PlayerList")
pl[0] = pc
ifo.root.set_list("Mod_PlayerList", pl)
new_sub = replace_resources(sub_bytes, {("module", ResourceType.IFO): bytes_gff(ifo)})
new_sav = replace_resources(sav_bytes, {("005ebo", ResourceType.SAV): new_sub})
sav_path.write_bytes(new_sav)
print(f"     SWVarTable[22] : {old_v} -> 0")
"""
    sres = subprocess.run([str(VENV_PY), "-c", slot_code], cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    return (res.stdout + sres.stdout).strip()


def _parse_enemy_attacks_against_pc(combat_txt: str) -> dict[str, Any]:
    lines = [ln.strip() for ln in combat_txt.splitlines() if ln.strip()]
    vs_def_matches: list[dict[str, Any]] = []
    def_breakdowns: list[str] = []
    for ln in lines:
        # FR: "contre une défense de 28" / EN: "vs defense 28"
        m = re.search(r"Ilmiane.*?(?:défense|defense)\s*(?:de\s*)?(\d+)", ln, re.IGNORECASE)
        if m:
            vs_def_matches.append({"defense": int(m.group(1)), "line": ln})
        if re.search(r"Décomposition de la défense\s*:", ln, re.IGNORECASE):
            def_breakdowns.append(ln)
    defenses = sorted({x["defense"] for x in vs_def_matches})
    unique_breakdowns = list(dict.fromkeys(re.sub(r"^\[[^\]]+\]\s*", "", b) for b in def_breakdowns))
    return {
        "total_lines": len(lines),
        "attacks_against_pc_count": len(vs_def_matches),
        "unique_defenses_observed": defenses,
        "unique_def_breakdowns": unique_breakdowns,
        "sample_attack_lines": [x["line"] for x in vs_def_matches[:3]],
    }


def _ensure_game_running(url: str) -> dict[str, Any]:
    st = requests.get(f"{url}/status", timeout=5).json()
    if st.get("window") is None:
        print(">>> Launching KotOR 2 via driver...", flush=True)
        requests.post(f"{url}/launch", json={}, timeout=10).raise_for_status()
        time.sleep(2.5)
        for _ in range(45):
            st = requests.get(f"{url}/status", timeout=5).json()
            if st.get("window") is not None:
                break
            time.sleep(1.0)
        # Skip Aspyr intro movies until main menu
        for i in range(30):
            img = drv.do_capture(grid=False, remote_url=url)
            if drv.is_main_menu_image(img):
                print(f">>> Main menu detected at attempt {i}", flush=True)
                break
            drv.do_press("enter", hold=0.08, remote_url=url)
            time.sleep(1.2)
    return st


def run_lot(lot_name: str, url: str, *, from_ingame: bool) -> dict[str, Any]:
    cfg = LOTS[lot_name]
    print(f"\n>>> STARTING LOT {lot_name} ({cfg['armor_label']}, Echani {cfg['echani']}, Tact={cfg['tact_armor']}) <<<", flush=True)
    prep_out = _prep(lot_name, cfg)
    print(prep_out, flush=True)

    drv.mark_all_logs()
    res = drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=url)
    gs0 = res["game_state"]
    print(f"Loaded: mod={gs0.get('module')} hp={gs0.get('hp')}/{gs0.get('max_hp')} paused={gs0.get('paused')} combat={gs0.get('combat')}", flush=True)

    # Extra safety heartbeat wait? load_first_save already waits ~6.8s unpaused.
    # Open Equipment ('u'), verify DEF, then switch to Character Sheet tab (596, 100) for DEX line,
    # then close via FERMER button (170, 678) so OPTIONS is never accidentally left open!
    time.sleep(0.3)
    drv.do_press("u", hold=0.08, remote_url=url)
    time.sleep(0.7)
    equip_path = OUT_DIR / f"{lot_name}_equip.png"
    drv.do_capture(grid=False, remote_url=url).save(equip_path)
    drv.do_click(596, 100, remote_url=url)
    time.sleep(0.6)
    sheet_path = OUT_DIR / f"{lot_name}_sheet.png"
    drv.do_capture(grid=False, remote_url=url).save(sheet_path)
    drv.do_click(170, 678, remote_url=url)
    time.sleep(0.5)

    # Unpause and wait for Sith boarders to attack Ilmiane
    # Note: log_diff() reads from the mark without advancing!
    c_txt = ""
    f_txt = ""
    parsed: dict[str, Any] = {}
    g = drv.read_game_state()
    if g.get("paused"):
        drv.do_press("space", hold=0.08, remote_url=url)
        time.sleep(0.3)
    for step in range(4):
        time.sleep(3.0)
        c_txt = drv.log_diff()
        f_txt = drv.fblog_diff()
        parsed = _parse_enemy_attacks_against_pc(c_txt)
        g = drv.read_game_state()
        print(
            f"  [s{step}] lines={parsed['total_lines']} atk_vs_pc={parsed['attacks_against_pc_count']} "
            f"defs={parsed['unique_defenses_observed']} hp={g.get('hp')}/{g.get('max_hp')} combat={g.get('combat')}",
            flush=True,
        )
        if parsed["attacks_against_pc_count"] >= 5 and step >= 1:
            break

    # Pause cleanly
    g = drv.read_game_state()
    if not g.get("paused"):
        drv.do_press("space", hold=0.08, remote_url=url)
        time.sleep(0.3)

    (OUT_DIR / f"{lot_name}_combat.txt").write_text(c_txt, encoding="utf-8")
    (OUT_DIR / f"{lot_name}_feedback.txt").write_text(f_txt, encoding="utf-8")

    payload = {
        "lot": lot_name,
        "config": cfg,
        "equip_png": str(equip_path),
        "sheet_png": str(sheet_path),
        "parsed": parsed,
        "end_state": {k: g.get(k) for k in ("module", "hp", "max_hp", "combat", "paused")},
    }
    (OUT_DIR / f"{lot_name}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"=== LOT {lot_name} DONE === defs={parsed['unique_defenses_observed']} ({parsed['attacks_against_pc_count']} atk)", flush=True)
    return payload


def main() -> int:
    url = "http://127.0.0.1:8081"
    requested = sys.argv[1:] or list(LOTS.keys())
    st = _ensure_game_running(url)
    g = drv.read_game_state()
    from_ingame = bool(g.get("fresh") and g.get("ingame"))

    results = []
    for i, lot_name in enumerate(requested):
        if lot_name not in LOTS:
            raise ValueError(f"Lot inconnu : {lot_name}")
        r = run_lot(lot_name, url, from_ingame=(from_ingame if i == 0 else True))
        results.append(r)

    summary_path = OUT_DIR / "summary.json"
    summary_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n================ BUG-010 SUMMARY ================")
    for r in results:
        p = r["parsed"]
        c = r["config"]
        print(f"{r['lot']:10s} | P{c['pass']} | {c['armor']} | Ech={c['echani']} | Tact={int(c['tact_armor'])} | defs={p['unique_defenses_observed']} | atk={p['attacks_against_pc_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
