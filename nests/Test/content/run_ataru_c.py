"""Exécuteur de la campagne Ataru C (`000099 - TEST_AUTO`).

Exécuter avec le Python système :
  python nests/Test/content/run_ataru_c.py [s1_bearer_first s1_shooter_first s2_ally_1bearer s2_2bearers s3_expire_60s s3_early_form s3_early_saber]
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
PREP_SCRIPT = SCRIPT_DIR / "prepare_ataru_scenario.py"
OUT_DIR = Path(r"C:\Users\emman\AppData\Local\Temp\kotor2_ataru_c")
OUT_DIR.mkdir(parents=True, exist_ok=True)

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import kotor2_driver as drv  # noqa: E402

URL = "http://127.0.0.1:8081"


def _prep(mode: str, name: str = "") -> str:
    cmd = [str(VENV_PY), str(PREP_SCRIPT), mode]
    if name:
        cmd.extend(["--name", name])
    res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _ensure_game_running() -> dict[str, Any]:
    st = requests.get(f"{URL}/status", timeout=5).json()
    if st.get("window") is None:
        print(">>> Launching KotOR 2 via driver...", flush=True)
        requests.post(f"{URL}/launch", json={}, timeout=10).raise_for_status()
        time.sleep(2.5)
        for _ in range(45):
            st = requests.get(f"{URL}/status", timeout=5).json()
            if st.get("window") is not None:
                break
            time.sleep(1.0)
        for i in range(30):
            img = drv.do_capture(grid=False, remote_url=URL)
            if drv.is_main_menu_image(img):
                print(f">>> Main menu detected at attempt {i}", flush=True)
                break
            drv.do_press("enter", hold=0.08, remote_url=URL)
            time.sleep(1.2)
    return st


def _target_name(needle: str, max_tries: int = 8) -> dict[str, Any]:
    g = drv.read_game_state()
    if needle.lower() in (g.get("target_name") or "").lower():
        return g
    for _ in range(max_tries):
        drv.do_press("e", hold=0.07, remote_url=URL)
        time.sleep(0.22)
        g = drv.read_game_state()
        if needle.lower() in (g.get("target_name") or "").lower():
            return g
    return g


def _pause(want: bool) -> dict[str, Any]:
    g = drv.read_game_state()
    if g.get("fresh") and g.get("paused") is not None and g.get("paused") != want:
        drv.do_press("space", hold=0.08, remote_url=URL)
        time.sleep(0.35)
        g = drv.read_game_state()
    return g


def _save_logs(tag: str, c_txt: str, f_txt: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    (OUT_DIR / f"{tag}_combat.txt").write_text(c_txt, encoding="utf-8")
    (OUT_DIR / f"{tag}_feedback.txt").write_text(f_txt, encoding="utf-8")
    ataru_fb = [ln.strip() for ln in f_txt.splitlines() if "Ataru" in ln or "ataru" in ln]
    minus5 = [ln.strip() for ln in c_txt.splitlines() if "-5" in ln or "- 5" in ln]
    res = {
        "scenario": tag,
        "combat_lines": len([l for l in c_txt.splitlines() if l.strip()]),
        "feedback_lines": len([l for l in f_txt.splitlines() if l.strip()]),
        "ataru_traces": ataru_fb,
        "minus5_hits": len(minus5),
        "extra": extra or {},
    }
    (OUT_DIR / f"{tag}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"=== {tag} DONE === combat={res['combat_lines']}L | fb={res['feedback_lines']}L | ataru={len(ataru_fb)} | -5={len(minus5)}", flush=True)
    for ln in ataru_fb:
        print(f"   FB: {ln}", flush=True)
    return res


def _load(from_ingame: bool, wait_load_s: float = 7.5) -> dict[str, Any]:
    drv.mark_all_logs()
    res = drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame, "wait_load_s": wait_load_s}, remote_url=URL)
    return res["game_state"]


def run_s1_bearer_first(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s1_bearer_first <<<", flush=True)
    print(_prep("s1_bearer_first"))
    # Capture la toute première attaque pendant/après le load
    drv.mark_all_logs()
    res = drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    # Pause brève, cible Sith A, lance attaque (1), laisse tourner ~7 s
    _pause(True)
    g = _target_name("Sith A")
    print(f"  Target: {g.get('target_name')} hp={g.get('target_hp')}", flush=True)
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.2)
    _pause(False)
    time.sleep(8.0)
    _pause(True)
    return _save_logs("s1_bearer_first", drv.log_diff(), drv.fblog_diff())


def run_s1_shooter_first(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s1_shooter_first <<<", flush=True)
    print(_prep("s1_shooter_first"))
    drv.mark_all_logs()
    drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    # Ne PAS attaquer : laisser Sith A (tireur) tirer en premier
    _pause(False)
    time.sleep(8.0)
    _pause(True)
    return _save_logs("s1_shooter_first", drv.log_diff(), drv.fblog_diff())


def run_s2_ally_1bearer(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s2_ally_1bearer <<<", flush=True)
    print(_prep("s2_ally_1bearer"))
    drv.mark_all_logs()
    drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    _pause(True)
    # Phase 1 : Ilmiane marque Sith A
    g = _target_name("Sith A")
    print(f"  Phase 1 target: {g.get('target_name')}", flush=True)
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.15)
    _pause(False)
    time.sleep(10.0)
    _pause(True)
    c1, f1 = drv.log_diff(), drv.fblog_diff()
    print(f"  Phase 1 collected: {len(c1.splitlines())}c / {len(f1.splitlines())}f", flush=True)

    # Phase 2 : Ilmiane bascule sur Sith B et le frappe -> transfert A -> B
    g = _target_name("Sith B")
    print(f"  Phase 2 target: {g.get('target_name')}", flush=True)
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.15)
    _pause(False)
    time.sleep(12.0)
    _pause(True)
    return _save_logs("s2_ally_1bearer", drv.log_diff(), drv.fblog_diff())


def run_s2_2bearers(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s2_2bearers <<<", flush=True)
    print(_prep("s2_2bearers"))
    drv.mark_all_logs()
    drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    _pause(True)
    # Ilmiane (porteur 1) frappe Sith A pendant qu'Atton (porteur 2) est près de Sith B
    g = _target_name("Sith A")
    print(f"  Phase 1 target (Ilmiane): {g.get('target_name')}", flush=True)
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.15)
    _pause(False)
    time.sleep(14.0)
    _pause(True)
    return _save_logs("s2_2bearers", drv.log_diff(), drv.fblog_diff())


def run_s3_expire_60s(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s3_expire_60s <<<", flush=True)
    print(_prep("s3_expire_60s"))
    drv.mark_all_logs()
    drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    _pause(True)
    g = _target_name("Sith A")
    print(f"  Mark target: {g.get('target_name')}", flush=True)
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.15)
    _pause(False)
    # Attendre ~4.5 s pour que la 1re frappe pose la marque
    time.sleep(4.5)
    _pause(True)
    f_mid = drv.fblog_diff()
    print(f"  After mark burst, ataru traces: {len([l for l in f_mid.splitlines() if 'Ataru' in l])}", flush=True)
    # Reculer légèrement pour ne plus frapper Sith A tout en gardant le sabre en main !
    _pause(False)
    drv.do_press("s", hold=0.75, remote_url=URL)
    # Attendre 66 secondes de jeu non-pausé (10 rounds = 60 s)
    for k in range(11):
        time.sleep(6.0)
        f_now = drv.fblog_diff()
        exp_n = sum(1 for l in f_now.splitlines() if "expir" in l.lower() or "Expir" in l)
        g = drv.read_game_state()
        print(f"  [t={(k+1)*6:2d}s] hp={g.get('hp')}/{g.get('max_hp')} paused={g.get('paused')} exp_traces={exp_n}", flush=True)
        if g.get("paused"):
            _pause(False)
        if exp_n > 0 and k >= 9:
            break
    # Laisser 1 round de plus pour voir un jet adverse sans -5
    time.sleep(5.0)
    _pause(True)
    return _save_logs("s3_expire_60s", drv.log_diff(), drv.fblog_diff())


def run_s3_early_form(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s3_early_form <<<", flush=True)
    print(_prep("s3_early_removal", name="ATARUC_S3_EARLY_FORM"))
    drv.mark_all_logs()
    drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    _pause(True)
    g = _target_name("Sith A")
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.15)
    _pause(False)
    time.sleep(5.0)
    _pause(True)
    # Ouvrir l'écran Pouvoirs / Formes (touche 'p') pour capturer et changer de forme !
    drv.do_press("p", hold=0.08, remote_url=URL)
    time.sleep(0.8)
    drv.do_capture(grid=False, remote_url=URL).save(OUT_DIR / "s3_early_form_powers.png")
    # Essayer de sélectionner le menu des formes (nous inspecterons la capture)
    drv.do_click(170, 678, remote_url=URL)
    time.sleep(0.4)
    return _save_logs("s3_early_form_pre", drv.log_diff(), drv.fblog_diff())


def run_s3_early_saber(from_ingame: bool) -> dict[str, Any]:
    print("\n>>> s3_early_saber <<<", flush=True)
    print(_prep("s3_early_removal", name="ATARUC_S3_EARLY_SABER"))
    drv.mark_all_logs()
    drv.run_ui_macro("load_first_save", args={"from_ingame": from_ingame}, remote_url=URL)
    _pause(True)
    g = _target_name("Sith A")
    drv.do_press("1", hold=0.08, remote_url=URL)
    time.sleep(0.15)
    _pause(False)
    time.sleep(5.0)
    _pause(True)
    # Retirer le sabre de la main directrice via Équipement ('u') -> slot 'right' -> AUCUN -> FERMER
    drv.do_press("u", hold=0.08, remote_url=URL)
    time.sleep(0.6)
    drv.do_click(627, 412, remote_url=URL)  # slot arme main droite (CONFIG 1)
    time.sleep(0.4)
    drv.do_capture(grid=False, remote_url=URL).save(OUT_DIR / "s3_early_saber_equip.png")
    drv.do_click(250, 250, remote_url=URL)  # ligne 1 : AUCUN
    time.sleep(0.3)
    drv.do_click(170, 678, remote_url=URL)  # FERMER
    time.sleep(0.4)
    # Laisser passer 1 heartbeat (7 s) pour le retrait et un jet adverse sans -5
    _pause(False)
    time.sleep(7.5)
    _pause(True)
    return _save_logs("s3_early_saber", drv.log_diff(), drv.fblog_diff())


RUNNERS = {
    "s1_bearer_first": run_s1_bearer_first,
    "s1_shooter_first": run_s1_shooter_first,
    "s2_ally_1bearer": run_s2_ally_1bearer,
    "s2_2bearers": run_s2_2bearers,
    "s3_expire_60s": run_s3_expire_60s,
    "s3_early_form": run_s3_early_form,
    "s3_early_saber": run_s3_early_saber,
}


def main() -> int:
    _ensure_game_running()
    g = drv.read_game_state()
    from_ingame = bool(g.get("fresh") and g.get("ingame"))
    names = sys.argv[1:] or ["s1_bearer_first", "s1_shooter_first"]
    for i, nm in enumerate(names):
        RUNNERS[nm](from_ingame if i == 0 else True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
