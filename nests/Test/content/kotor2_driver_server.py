"""Serveur HTTP local (127.0.0.1:8081) sur le bureau interactif Windows pour nests/Test.

À lancer depuis le bureau utilisateur via `start_kotor2_driver.bat` (comme Basalt sur :8080).
Permet au harnais `kotor2_driver.py` et à `local_player.py` de capturer la fenêtre KotOR 2
(`1024x768`) et d'envoyer des entrées clavier/souris DirectInput sans être bloqués par
l'isolation UI du shell de l'agent.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import win32gui

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import kotor2_driver as drv  # noqa: E402

STEAM_APP_URI = "steam://rungameid/208580"


def check_desktop_access() -> dict[str, Any]:
    fg = win32gui.GetForegroundWindow()
    fg_title = win32gui.GetWindowText(fg) if fg else ""
    try:
        import mss

        with mss.mss() as sct:
            mon = sct.monitors[1]
            raw = sct.grab({"left": mon["left"], "top": mon["top"], "width": 64, "height": 64})
            nonzero = any(b != 0 for b in raw.rgb)
    except Exception as exc:
        return {"desktop_ok": False, "foreground_hwnd": fg, "error": str(exc)}
    return {
        "desktop_ok": bool(fg) or nonzero,
        "foreground_hwnd": fg,
        "foreground_title": fg_title,
        "sample_nonzero": nonzero,
    }


def _json_response(handler: BaseHTTPRequestHandler, code: int, payload: dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _png_response(handler: BaseHTTPRequestHandler, img: Any) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    data = buf.getvalue()
    handler.send_response(200)
    handler.send_header("Content-Type", "image/png")
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def _read_json(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0") or "0")
    if length <= 0:
        return {}
    raw = handler.rfile.read(length)
    return json.loads(raw.decode("utf-8"))


class DriverHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        ts = time.strftime("%H:%M:%S")
        print(f"[{ts}] {self.address_string()} {fmt % args}", flush=True)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)

        try:
            if parsed.path == "/health":
                win = drv.find_kotor2_window()
                log_exists = drv.COMBAT_LOG.exists()
                log_size = drv.COMBAT_LOG.stat().st_size if log_exists else 0
                fblog_exists = drv.FEEDBACK_LOG.exists()
                fblog_size = drv.FEEDBACK_LOG.stat().st_size if fblog_exists else 0
                desk = check_desktop_access()
                _json_response(
                    self,
                    200,
                    {
                        "status": "ok",
                        "service": "kotor2-driver",
                        "version": "2.0",
                        **desk,
                        "window": win,
                        "combat_log_exists": log_exists,
                        "combat_log_bytes": log_size,
                        "feedback_log_exists": fblog_exists,
                        "feedback_log_bytes": fblog_size,
                        "game_state": drv.read_game_state(),
                    },
                )
                return

            if parsed.path == "/status":
                win = drv.find_kotor2_window()
                log_exists = drv.COMBAT_LOG.exists()
                log_size = drv.COMBAT_LOG.stat().st_size if log_exists else 0
                fblog_exists = drv.FEEDBACK_LOG.exists()
                fblog_size = drv.FEEDBACK_LOG.stat().st_size if fblog_exists else 0
                _json_response(
                    self,
                    200,
                    {
                        "window": win,
                        "combat_log_exists": log_exists,
                        "combat_log_bytes": log_size,
                        "feedback_log_exists": fblog_exists,
                        "feedback_log_bytes": fblog_size,
                        "game_state": drv.read_game_state(),
                    },
                )
                return

            if parsed.path == "/state":
                _json_response(self, 200, drv.read_game_state())
                return

            if parsed.path == "/capture":
                win = drv.find_kotor2_window()
                if win is None:
                    _json_response(self, 404, {"error": "Fenêtre KotOR 2 introuvable."})
                    return
                if qs.get("focus", ["0"])[0] in ("1", "true", "True"):
                    drv.focus_kotor2(win)
                grid = qs.get("grid", ["0"])[0] in ("1", "true", "True")
                img = drv.capture_client(win, grid=grid)
                _png_response(self, img)
                return

            _json_response(self, 404, {"error": f"Route inconnue: {parsed.path}"})
        except Exception as exc:
            _json_response(self, 500, {"error": str(exc)})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = _read_json(self)

            if parsed.path == "/launch":
                timeout = float(body.get("timeout", 35.0))
                min_width = int(body.get("min_width", 800))
                win = drv.find_kotor2_window()
                if win is not None and win["width"] >= min_width:
                    _json_response(self, 200, {"already_running": True, "window": win})
                    return

                os.startfile(STEAM_APP_URI)  # type: ignore[attr-defined]
                t0 = time.time()
                last_win = None
                while time.time() - t0 < timeout:
                    win = drv.find_kotor2_window()
                    if win is not None:
                        last_win = win
                        if win["width"] >= min_width:
                            _json_response(
                                self,
                                200,
                                {
                                    "already_running": False,
                                    "elapsed_s": round(time.time() - t0, 2),
                                    "window": win,
                                },
                            )
                            return
                    time.sleep(0.5)
                _json_response(
                    self,
                    504,
                    {
                        "error": f"Fenêtre KotOR 2 (>={min_width}px) non prête après {timeout}s",
                        "last_window": last_win,
                    },
                )
                return

            if parsed.path == "/focus":
                win = drv.focus_kotor2()
                _json_response(self, 200, {"ok": True, "window": win})
                return

            if parsed.path == "/press":
                key = str(body["key"])
                hold = float(body.get("hold", 0.08))
                repeat = int(body.get("repeat", 1))
                delay = float(body.get("delay", 0.15))
                backend = str(body.get("backend", "scan"))
                drv.focus_kotor2()
                for i in range(repeat):
                    drv.send_key(key, duration=hold, backend=backend)
                    if i + 1 < repeat:
                        time.sleep(delay)
                _json_response(
                    self,
                    200,
                    {"ok": True, "key": key, "repeat": repeat, "hold": hold, "backend": backend},
                )
                return

            if parsed.path == "/click":
                win = drv.focus_kotor2()
                norm = bool(body.get("norm", False))
                x = float(body["x"])
                y = float(body["y"])
                cx = int(round(x * win["width"])) if norm else int(round(x))
                cy = int(round(y * win["height"])) if norm else int(round(y))
                sx = win["left"] + cx
                sy = win["top"] + cy
                button = str(body.get("button", "left"))
                hold = float(body.get("hold", 0.08))
                double = bool(body.get("double", False))
                backend = str(body.get("backend", "scan"))
                drv.send_click(sx, sy, button=button, hold=hold, double=double, backend=backend)
                _json_response(
                    self,
                    200,
                    {
                        "ok": True,
                        "client": [cx, cy],
                        "screen": [sx, sy],
                        "button": button,
                        "double": double,
                        "backend": backend,
                    },
                )
                return

            if parsed.path == "/move":
                win = drv.focus_kotor2()
                norm = bool(body.get("norm", False))
                x = float(body["x"])
                y = float(body["y"])
                cx = int(round(x * win["width"])) if norm else int(round(x))
                cy = int(round(y * win["height"])) if norm else int(round(y))
                sx = win["left"] + cx
                sy = win["top"] + cy
                drv._move_cursor_abs(sx, sy)
                _json_response(self, 200, {"ok": True, "client": [cx, cy], "screen": [sx, sy]})
                return

            if parsed.path == "/heartbeat":
                seconds = float(body.get("seconds", 6.8))
                unpause = bool(body.get("unpause", False))
                repause = bool(body.get("repause", False))
                backend = str(body.get("backend", "scan"))
                if unpause:
                    drv.focus_kotor2()
                    drv.send_key("space", duration=0.08, backend=backend)
                time.sleep(seconds)
                if repause:
                    drv.focus_kotor2()
                    drv.send_key("space", duration=0.08, backend=backend)
                _json_response(self, 200, {"ok": True, "seconds": seconds})
                return

            if parsed.path == "/step":
                duration = float(body.get("duration", 2.5))
                no_unpause = bool(body.get("no_unpause", False))
                no_repause = bool(body.get("no_repause", False))
                grid = bool(body.get("grid", False))
                backend = str(body.get("backend", "scan"))
                win = drv.focus_kotor2()
                st = drv.smart_step(
                    duration=duration,
                    no_unpause=no_unpause,
                    no_repause=no_repause,
                    want_paused_after=not no_repause,
                    backend=backend,
                    remote_url=None,
                )
                img = drv.capture_client(win, grid=grid)
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                _json_response(
                    self,
                    200,
                    {
                        **st,
                        "duration": duration,
                        "image_png_b64": b64,
                    },
                )
                return

            if parsed.path == "/navigate":
                res = drv.navigate_to(
                    target=body.get("target"),
                    x=body.get("x"),
                    y=body.get("y"),
                    stop_dist=float(body.get("stop_dist", 2.2)),
                    max_seconds=float(body.get("max_seconds", 18.0)),
                    stop_on_combat=bool(body.get("stop_on_combat", True)),
                    backend=str(body.get("backend", "scan")),
                    remote_url=None,
                )
                _json_response(self, 200, res)
                return

            if parsed.path == "/advance_scan":
                res = drv.advance_and_scan(
                    max_seconds=float(body.get("seconds", 6.0)),
                    try_interact=bool(body.get("interact", False)),
                    backend=str(body.get("backend", "scan")),
                    remote_url=None,
                )
                _json_response(self, 200, res)
                return

            if parsed.path == "/combat_rounds":
                res = drv.run_combat_rounds(
                    rounds=int(body.get("rounds", 3)),
                    action_key=str(body.get("key", "1")),
                    step_duration=float(body.get("step_duration", 4.2)),
                    backend=str(body.get("backend", "scan")),
                    remote_url=None,
                )
                _json_response(self, 200, res)
                return

            if parsed.path == "/macro":
                res = drv.run_ui_macro(
                    str(body["name"]),
                    args=body.get("args") if isinstance(body.get("args"), dict) else {},
                    backend=str(body.get("backend", "scan")),
                    remote_url=None,
                )
                _json_response(self, 200, res)
                return

            if parsed.path == "/log":
                action = str(body.get("action", "diff"))
                source = str(body.get("source", "combat"))
                if action == "mark":
                    if source == "both":
                        _json_response(self, 200, drv.mark_all_logs())
                    elif source == "feedback":
                        _json_response(self, 200, {"offset": drv.fblog_mark()})
                    else:
                        _json_response(self, 200, {"offset": drv.log_mark()})
                    return
                if action == "diff":
                    peek = bool(body.get("peek", False))
                    if source == "both":
                        _json_response(self, 200, drv.diff_all_logs(advance=not peek))
                    elif source == "feedback":
                        _json_response(self, 200, {"diff": drv.fblog_diff(advance=not peek)})
                    else:
                        _json_response(self, 200, {"diff": drv.log_diff(advance=not peek)})
                    return
                if action == "tail":
                    lines = int(body.get("lines", 30))
                    target_f = drv.FEEDBACK_LOG if source == "feedback" else drv.COMBAT_LOG
                    if not target_f.exists():
                        _json_response(self, 200, {"lines": []})
                        return
                    all_lines = target_f.read_text(encoding="cp1252", errors="replace").splitlines()
                    _json_response(self, 200, {"lines": all_lines[-lines:]})
                    return
                _json_response(self, 400, {"error": f"Action log inconnue: {action}"})
                return

            _json_response(self, 404, {"error": f"Route inconnue: {parsed.path}"})
        except Exception as exc:
            _json_response(self, 500, {"error": str(exc)})


def main() -> int:
    p = argparse.ArgumentParser(description="Serveur HTTP local bureau pour KotOR 2 driver")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8081)
    args = p.parse_args()

    desk = check_desktop_access()
    print("=" * 60, flush=True)
    print(f"KotOR 2 Desktop Driver Server v2.0 -> http://{args.host}:{args.port}", flush=True)
    print(f"Accès bureau interactif : {desk}", flush=True)
    print("Laisser cette fenêtre ouverte pendant les campagnes nests/Test.", flush=True)
    print("Ctrl+C pour arrêter.", flush=True)
    print("=" * 60, flush=True)

    server = ThreadingHTTPServer((args.host, args.port), DriverHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt demandé.", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
