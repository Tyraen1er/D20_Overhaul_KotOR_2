"""Campagne D2 : 3 comparaisons au journal avec wrappers `[D20-D2]` (`OV_TRACE_CONFIRMATION = TRUE`).

Exécuter avec le Python système :
  python nests/Test/content/run_d2_diag.py
"""

from __future__ import annotations

import json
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
OUT_DIR = Path(r"C:\Users\emman\AppData\Local\Temp\kotor2_d2")
OUT_DIR.mkdir(parents=True, exist_ok=True)
CL = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\combat_log.txt")
FB = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\feedback_log.txt")
URL = "http://127.0.0.1:8081"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import kotor2_driver as drv  # noqa: E402

REMOVE_TREES = [str(f) for f in (
    list(range(245, 257)) + list(range(281, 290)) + list(range(297, 315)) + [113, 114, 115, 3, 9, 85]
)]


def _clear_slot22() -> None:
    code = r"""
import pathlib, sys
sys.path.insert(0, r"tools/utilitaire")
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import read_gff, bytes_gff
from pykotor.resource.type import ResourceType
from kotor2_utilitaire.editor.archive import replace_resources

save_dir = pathlib.Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\cloudsaves\50430446\000099 - TEST_AUTO")
sav_p = save_dir / "SAVEGAME.sav"
sav_b = sav_p.read_bytes()
sav = read_erf(sav_b)
sub_b = sav.get("005ebo", ResourceType.SAV)
sub = read_erf(sub_b)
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
new_sub = replace_resources(sub_b, {("module", ResourceType.IFO): bytes_gff(ifo)})
sav_p.write_bytes(replace_resources(sav_b, {("005ebo", ResourceType.SAV): new_sub}))
"""
    subprocess.run([str(VENV_PY), "-c", code], cwd=str(REPO_ROOT), check=True)


def _prep(name: str, equip: list[str], *, form: int = 0, extra_feats: list[str] | None = None) -> str:
    args = [
        "avant-combat",
        "--name", f"D2_{name.upper()}",
        "--clean-inv",
        "--inv", "g_w_lghtsbr01+clearprops+prop:43:2:0:0",
        "--clear-equip",
    ]
    args += ["--equip", *equip]
    args += [
        "--remove-feats", *REMOVE_TREES,
        "--feats", "43", *(extra_feats or []),
        "--str", "22", "--dex", "14", "--con", "26",
        "--pc-hitdie", "100", "--pc-hp", "900",
        "--npc-tag", "sith_boarder",
        "--npc-hp", "1200", "--npc-ac", "10", "--npc-nat-ac", "14", "--npc-dex", "10", "--npc-disarm",
        "--teleport", "53.05", "49.40", "1.80",
        "--face", "53.05", "48.16",
    ]
    if form:
        args += ["--current-form", str(form), "--spells", str(form)]
    res = subprocess.run([str(VENV_PY), str(PREP_SCRIPT), *args], cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    _clear_slot22()
    return res.stdout.strip()


def _ensure_game() -> bool:
    st = requests.get(f"{URL}/status", timeout=5).json()
    if st.get("window") is None:
        print(">>> Launching KotOR 2...", flush=True)
        requests.post(f"{URL}/launch", json={}, timeout=45).raise_for_status()
        time.sleep(2.5)
        for _ in range(30):
            st = requests.get(f"{URL}/status", timeout=5).json()
            if st.get("window") is not None:
                break
            time.sleep(1.0)
        for i in range(25):
            img = drv.do_capture(grid=False, remote_url=URL)
            if drv.is_main_menu_image(img):
                print(f">>> Main menu ready at {i}", flush=True)
                break
            drv.do_press("enter", hold=0.08, remote_url=URL)
            time.sleep(1.2)
        return False
    g = drv.read_game_state()
    return bool(g.get("fresh") and g.get("ingame"))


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


def _run_lot(name: str, equip: list[str], *, from_ingame: bool, form: int = 0, extra_feats: list[str] | None = None, dual_seq: bool = False) -> dict[str, Any]:
    print(f"\n>>> D2 LOT {name} <<<", flush=True)
    print(_prep(name, equip, form=form, extra_feats=extra_feats))
    cl_off = CL.stat().st_size if CL.exists() else 0
    fb_off = FB.stat().st_size if FB.exists() else 0
    try:
        drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame, "wait_load_s": 7.0}, remote_url=URL)
    except Exception as e:
        print("  load note:", e)
    _pause(True)
    _target_sith()
    all_c: list[str] = []
    all_f: list[str] = []
    if dual_seq:
        for key in ("1", "2", "1"):
            r = drv.run_combat_rounds(rounds=4, action_key=key, step_duration=4.0, remote_url=URL)
            if r["combat_log_diff"].strip():
                all_c.append(r["combat_log_diff"])
            if r["feedback_log_diff"].strip():
                all_f.append(r["feedback_log_diff"])
    else:
        for _ in range(4):
            r = drv.run_combat_rounds(rounds=4, action_key="1", step_duration=4.0, remote_url=URL)
            if r["combat_log_diff"].strip():
                all_c.append(r["combat_log_diff"])
            if r["feedback_log_diff"].strip():
                all_f.append(r["feedback_log_diff"])
            if sum(1 for l in "\n".join(all_f).splitlines() if "D20-D2" in l) >= 3:
                break
    cl_txt = CL.read_bytes()[cl_off:].decode("cp1252", errors="replace") if CL.exists() else ""
    fb_txt = FB.read_bytes()[fb_off:].decode("cp1252", errors="replace") if FB.exists() else ""
    (OUT_DIR / f"{name}_combat.txt").write_text(cl_txt, encoding="utf-8")
    (OUT_DIR / f"{name}_feedback.txt").write_text(fb_txt, encoding="utf-8")
    d2_lines = [l.strip() for l in fb_txt.splitlines() if "D20-D2" in l]
    print(f"  combat={len(cl_txt.splitlines())}L | D20-D2={len(d2_lines)}L", flush=True)
    for ln in d2_lines[:6]:
        print(f"    {ln}", flush=True)
    return {"lot": name, "d2_traces": d2_lines}


def main() -> int:
    from_ingame = _ensure_game()
    results = []
    # 1. Sabre nu (+keen pour menaces rapides, sans lentille/cristal)
    results.append(_run_lot("d2_bare", ["right=g_w_lghtsbr01+clearprops+prop:43:2:0:0+keen"], from_ingame=from_ingame))
    # 2. Même sabre + lentille u_l_lens_13 (+4 Atq) + cristal u_l_crys_16 (+3 Atq) = +7 Atq
    results.append(_run_lot("d2_upgraded", ["right=g_w_lghtsbr01+clearprops+prop:43:2:0:0+keen+prop:38:0:2:4+prop:38:0:2:3"], from_ingame=True))
    # 3. Même sabre amélioré sous Juyo (264) -> confirme +4 Juyo
    results.append(_run_lot("d2_juyo", ["right=g_w_lghtsbr01+clearprops+prop:43:2:0:0+keen+prop:38:0:2:4+prop:38:0:2:3"], from_ingame=True, form=264))
    # 4. Deux armes distinctes : ordinaire -> Puissance -> ordinaire
    results.append(_run_lot(
        "d2_dual_weapons",
        ["right=g_w_lghtsbr01+clearprops+prop:43:2:0:0+keen", "left=w_melee_01+clearprops+keen"],
        from_ingame=True,
        extra_feats=["28", "17", "83"],
        dual_seq=True,
    ))
    (OUT_DIR / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== D2 DONE ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
