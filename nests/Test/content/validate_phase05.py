"""Reprise en bureau interactif de la phase 0.5. Aucune inférence ni modification de l'EXE."""

import argparse
import hashlib
import json
import math
import os
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path

import requests

import kotor2_driver as drv
import sector_map

HERE = Path(__file__).resolve().parent
VENV = HERE.parents[2] / ".venv/Scripts/python.exe"
EXPECTED_EXE = "23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E"
CLIENT_SIZES = ((1024, 768), (1280, 720))


def window(remote):
    if not remote:
        return drv.find_kotor2_window()
    response = requests.get(f"{remote}/status", timeout=5)
    response.raise_for_status()
    return response.json()["window"]


def preflight(remote):
    if remote:
        info = requests.get(f"{remote}/health", timeout=5).json()
        if info.get("service") != "kotor2-driver" or not info.get("desktop_ok"):
            raise RuntimeError("Serveur bureau indisponible ou inattendu sur le port 8081.")
    if window(remote):
        raise RuntimeError("Partie déjà ouverte. Le lanceur ne prendra pas le contrôle.")
    for path in (VENV, drv.KOTOR2_EXE, sector_map.resolve_save_path("avant-combat") / "SAVEGAME.sav"):
        if not path.is_file():
            raise FileNotFoundError(path)
    digest = hashlib.sha256(drv.KOTOR2_EXE.read_bytes()).hexdigest().upper()
    if digest != EXPECTED_EXE:
        raise RuntimeError(f"Empreinte différente du poste de test ({digest}). Vérifier telemetry_dev.")
    subprocess.run([str(VENV), "-B", str(HERE / "prepare_save.py"), "inspect", "avant-combat"], check=True)
    print("Prérequis de la phase 0.5 vérifiés.")


def launch(remote):
    if remote:
        response = requests.post(f"{remote}/launch", json={"timeout": 60, "min_width": 800}, timeout=70)
        response.raise_for_status()
        if response.json()["already_running"]:
            raise RuntimeError("Une autre instance a été lancée entre-temps.")
    else:
        os.startfile("steam://rungameid/208580")
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        win = window(remote)
        if win and win["width"] >= 800:
            return win["pid"]
        time.sleep(0.5)
    raise RuntimeError("Fenêtre Steam introuvable après lancement.")


def check_window(remote, pid):
    win = window(remote)
    if not win or win["pid"] != pid:
        raise RuntimeError("La fenêtre de test a disparu ou changé.")
    size = (win["width"], win["height"])
    if size not in CLIENT_SIZES:
        raise RuntimeError(f"Client {size[0]}x{size[1]}, utiliser 1024x768 ou 1280x720.")
    return list(size)


def close_game(remote, pid):
    size = check_window(remote, pid)
    drv.run_ui_macro("quit_clean", args={"client_size": size}, remote_url=remote)
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline:
        if not window(remote):
            return
        time.sleep(0.4)
    raise RuntimeError("Fermeture du jeu non confirmée. Aucune terminaison forcée.")


def check_clone(gs, amap):
    issue = drv.control_issue(gs, amap.module)
    if issue:
        raise RuntimeError(issue)
    start = amap.pc_initial
    if not gs["solo"] or math.hypot(gs["x"] - start["x"], gs["y"] - start["y"]) > 2:
        raise RuntimeError("Position ou mode Solo incompatible avec le clone TEST_AUTO.")


def check_motion(start, result, amap):
    end = result["game_state"]
    issue = drv.control_issue(end, amap.module)
    if issue:
        raise RuntimeError(issue)
    if result["stop_reason"] not in ("ARRIVED", "COMBAT_OR_AUTOPAUSE"):
        raise RuntimeError(f"Navigation interrompue ({result['stop_reason']}).")
    moved = math.hypot(end["x"] - start["x"], end["y"] - start["y"])
    if end["tick"] == start["tick"] or moved < 0.5 or not result["end_sector"]:
        raise RuntimeError("Aucun déplacement mesurable vers la cible.")
    return round(moved, 2)


def run_live(remote, out):
    out.mkdir(parents=True, exist_ok=False)
    report = {"verdict": "BLOQUÉ", "fermeture": "non lancé"}
    pid = None

    def capture(name):
        check_window(remote, pid)
        img = drv.do_capture(focus=True, remote_url=remote)
        img.save(out / f"{name}.png")

    try:
        map_path = out / "area_map.json"
        subprocess.run([str(VENV), "-B", str(HERE / "prepare_save.py"), "clone",
                        "avant-combat", "--solo", "--map-out", str(map_path)], check=True)
        amap = sector_map.AreaSectorMap.load(map_path)
        xy = (amap.pc_initial["x"], amap.pc_initial["y"])
        report["objectif"] = amap.resolve_target("ennemi", from_xy=xy)
        pid = launch(remote)
        report["fermeture"] = "à vérifier"
        report["client_size"] = check_window(remote, pid)
        # Attendre que le menu principal soit réellement affiché (rejette noir et logos d'intro).
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            check_window(remote, pid)
            img = drv.do_capture(focus=True, remote_url=remote)
            if drv.is_main_menu_image(img):
                time.sleep(1.2)
                break
            drv.do_press("enter", hold=0.08, remote_url=remote)
            time.sleep(1.2)
        capture("01_menu")
        for path in (drv.GAME_STATE_FILE, drv.FEEDBACK_LOG, drv.COMBAT_LOG):
            if not path.is_file():
                raise FileNotFoundError(path)
        report["octets_menu"] = {p.name: p.stat().st_size for p in (drv.FEEDBACK_LOG, drv.COMBAT_LOG)}
        if any(report["octets_menu"].values()):
            raise RuntimeError("Journaux non vides au menu. Vérifier la réinitialisation.")
        drv.mark_all_logs()
        start = drv.run_ui_macro("load_first_save", args={"client_size": report["client_size"]},
                                 remote_url=remote)["game_state"]
        report["chargement"] = start
        check_clone(start, amap)
        capture("02_clone")
        step = drv.smart_step(duration=0.6, remote_url=remote, mark_logs=False)
        report["pas"] = step
        paused = step["game_state"]
        check_clone(paused, amap)
        if not paused["paused"] or paused["tick"] == start["tick"]:
            raise RuntimeError("Pause ou renouvellement de la télémétrie non confirmé.")
        capture("03_pause")
        nav = drv.navigate_to(target="ennemi", max_seconds=12, remote_url=remote, map_path=map_path)
        report["navigation"] = nav
        capture("04_navigation")
        report["distance_m"] = check_motion(paused, nav, amap)
        report["verdict"] = "PASS"
    except Exception as exc:
        report["erreur"] = str(exc)
    finally:
        if pid is not None:
            try:
                close_game(remote, pid)
                report["fermeture"] = "fenêtre fermée"
            except Exception as exc:
                report["fermeture"] = str(exc)
                report["verdict"] = "BLOQUÉ"
        for path in (drv.FEEDBACK_LOG, drv.COMBAT_LOG):
            if pid is not None:
                try:
                    report[path.name] = path.read_text("cp1252", errors="replace").splitlines()
                except OSError as exc:
                    report["verdict"] = "BLOQUÉ"
                    report[path.name + "_erreur"] = str(exc)
        report["feedback_observé"] = bool(report.get("feedback_log.txt"))
        (out / "rapport.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
        print(f"{report['verdict']} — {report.get('erreur', '')} — {report['fermeture']}\n{out}")
    return report["verdict"] == "PASS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Recréer TEST_AUTO et lancer la campagne Steam")
    args = parser.parse_args()
    remote = drv.resolve_remote_url()
    try:
        preflight(remote)
    except Exception as exc:
        print(f"BLOQUÉ — {exc}")
        return 1
    if not args.live:
        return 0
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path(tempfile.gettempdir()) / f"kotor2_phase05_{stamp}"
    return 0 if run_live(remote, out) else 1


if __name__ == "__main__":
    raise SystemExit(main())
