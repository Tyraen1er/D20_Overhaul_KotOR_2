"""Pilote de jeu pause-pas, télémétrie & navigation sur carte sectorisée (fenêtré 1024x768) — nests/Test.

Exécuter avec le Python système (`python`, qui dispose de `mss`, `PIL`, `win32gui`,
`pyautogui`, `requests`).

Fonctionnalités :
  - Détection / lancement / mise au premier plan de `swkotor2.exe`
  - Capture exacte de la zone cliente (`1024x768`), avec option `--grid` et calcul *screen-diff*
  - Injection clavier/souris DirectInput (`--backend scan`, `SendInput` Win32 avec scan codes matériels)
  - Suivi incrémental simultané de `combat_log.txt` ET `feedback_log.txt` + lecture temps réel de `game_state.txt`
  - Parité `Space` déterministe via `game_state.txt` (`paused=0|1`) dans `step`
  - Navigation par impulsions sans LLM (`navigate` par secteur/POI/coordonnées + `advance-scan`)
  - Macros déterministes (`combat-rounds`, `equip-slot`, `toggle-solo`, `calibrate-map`, `quit-clean`)
  - Compatible à chaud avec une instance déjà active de `kotor2_driver_server.py` (`127.0.0.1:8081`)
"""

from __future__ import annotations

import argparse
import ctypes
import io
import json
import math
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes
from pathlib import Path
from typing import Any

import mss
import pyautogui
import requests
import win32con
import win32gui
import win32process
from PIL import Image, ImageChops, ImageDraw, ImageStat

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import basalt_vision  # noqa: E402
import sector_map  # noqa: E402

KOTOR2_DIR = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II")
KOTOR2_EXE = KOTOR2_DIR / "swkotor2.exe"
COMBAT_LOG = KOTOR2_DIR / "combat_log.txt"
FEEDBACK_LOG = KOTOR2_DIR / "feedback_log.txt"
GAME_STATE_FILE = KOTOR2_DIR / "game_state.txt"
STATE_FILE = Path(tempfile.gettempdir()) / "kotor2_test_driver_state.json"

DEFAULT_SERVER_URL = "http://127.0.0.1:8081"

# Coordonnées calibrées 1024x768 (format natif 4:3 KotOR 2)
EQUIP_SLOTS_1024: dict[str, tuple[int, int]] = {
    "implant": (640, 210),
    "tete": (715, 210),
    "head": (715, 210),
    "gants": (790, 210),
    "hands": (790, 210),
    "bras_gauche": (640, 290),
    "left_arm": (640, 290),
    "corps": (715, 290),
    "armor": (715, 290),
    "body": (715, 290),
    "bras_droit": (790, 290),
    "right_arm": (790, 290),
    "ceinture": (715, 365),
    "belt": (715, 365),
    "arme_gauche": (640, 445),
    "left_weapon": (640, 445),
    "offhand": (640, 445),
    "arme_droite": (790, 445),
    "right_weapon": (790, 445),
    "mainhand": (790, 445),
}
EQUIP_LIST_ROWS_Y_1024: tuple[int, ...] = (192, 235, 278, 320, 362, 405)

pyautogui.FAILSAFE = False

# --- Win32 SendInput (DirectInput-compatible hardware scan codes) ---

INPUT_MOUSE = 0
INPUT_KEYBOARD = 1

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008

MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_ABSOLUTE = 0x8000

SCANCODES: dict[str, tuple[int, bool]] = {
    "esc": (0x01, False),
    "escape": (0x01, False),
    "1": (0x02, False),
    "2": (0x03, False),
    "3": (0x04, False),
    "4": (0x05, False),
    "5": (0x06, False),
    "6": (0x07, False),
    "7": (0x08, False),
    "8": (0x09, False),
    "9": (0x0A, False),
    "0": (0x0B, False),
    "tab": (0x0F, False),
    "q": (0x10, False),
    "w": (0x11, False),
    "e": (0x12, False),
    "r": (0x13, False),
    "t": (0x14, False),
    "y": (0x15, False),
    "u": (0x16, False),
    "i": (0x17, False),
    "o": (0x18, False),
    "p": (0x19, False),
    "enter": (0x1C, False),
    "return": (0x1C, False),
    "a": (0x1E, False),
    "s": (0x1F, False),
    "d": (0x20, False),
    "f": (0x21, False),
    "g": (0x22, False),
    "h": (0x23, False),
    "j": (0x24, False),
    "k": (0x25, False),
    "l": (0x26, False),
    "m": (0x32, False),
    "z": (0x2C, False),
    "x": (0x2D, False),
    "c": (0x2E, False),
    "v": (0x2F, False),
    "b": (0x30, False),
    "n": (0x31, False),
    "space": (0x39, False),
    "f1": (0x3B, False),
    "f2": (0x3C, False),
    "f3": (0x3D, False),
    "f4": (0x3E, False),
    "f5": (0x3F, False),
    "f6": (0x40, False),
    "f7": (0x41, False),
    "f8": (0x42, False),
    "up": (0x48, True),
    "left": (0x4B, True),
    "right": (0x4D, True),
    "down": (0x50, True),
}


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", _INPUT_UNION)]


user32 = ctypes.WinDLL("user32", use_last_error=True)


def _send_scan_key(scancode: int, extended: bool, key_up: bool) -> None:
    flags = KEYEVENTF_SCANCODE
    if extended:
        flags |= KEYEVENTF_EXTENDEDKEY
    if key_up:
        flags |= KEYEVENTF_KEYUP
    inp = INPUT(
        type=INPUT_KEYBOARD,
        union=_INPUT_UNION(ki=KEYBDINPUT(0, scancode, flags, 0, None)),
    )
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def send_key(key: str, duration: float = 0.08, backend: str = "scan") -> None:
    k = key.strip().lower()
    if backend == "pyautogui":
        pyautogui.keyDown(k)
        try:
            time.sleep(duration)
        finally:
            pyautogui.keyUp(k)
        return

    if k not in SCANCODES:
        raise ValueError(f"Touche inconnue pour backend scan: {key!r}. Connues: {sorted(SCANCODES)}")
    sc, ext = SCANCODES[k]
    _send_scan_key(sc, ext, key_up=False)
    try:
        time.sleep(duration)
    finally:
        _send_scan_key(sc, ext, key_up=True)


def _move_cursor_abs(screen_x: int, screen_y: int) -> None:
    user32.SetCursorPos(int(screen_x), int(screen_y))
    sw = user32.GetSystemMetrics(0)
    sh = user32.GetSystemMetrics(1)
    ax = int(screen_x * 65535 / max(1, sw - 1))
    ay = int(screen_y * 65535 / max(1, sh - 1))
    inp = INPUT(
        type=INPUT_MOUSE,
        union=_INPUT_UNION(mi=MOUSEINPUT(ax, ay, 0, MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE, 0, None)),
    )
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def send_click(
    screen_x: int,
    screen_y: int,
    *,
    button: str = "left",
    hold: float = 0.08,
    double: bool = False,
    backend: str = "scan",
) -> None:
    if backend == "pyautogui":
        pyautogui.moveTo(screen_x, screen_y)
        time.sleep(0.06)
        if double:
            pyautogui.doubleClick(screen_x, screen_y, button=button)
        else:
            pyautogui.mouseDown(screen_x, screen_y, button=button)
            time.sleep(hold)
            pyautogui.mouseUp(screen_x, screen_y, button=button)
        return

    _move_cursor_abs(screen_x, screen_y)
    time.sleep(0.08)
    down_flag = MOUSEEVENTF_LEFTDOWN if button == "left" else MOUSEEVENTF_RIGHTDOWN
    up_flag = MOUSEEVENTF_LEFTUP if button == "left" else MOUSEEVENTF_RIGHTUP

    clicks = 2 if double else 1
    for i in range(clicks):
        inp_down = INPUT(type=INPUT_MOUSE, union=_INPUT_UNION(mi=MOUSEINPUT(0, 0, 0, down_flag, 0, None)))
        inp_up = INPUT(type=INPUT_MOUSE, union=_INPUT_UNION(mi=MOUSEINPUT(0, 0, 0, up_flag, 0, None)))
        user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
        time.sleep(hold)
        user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
        if i + 1 < clicks:
            time.sleep(0.08)


# --- Window & Image helpers ---

def _get_process_basename(pid: int) -> str:
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not hproc:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(512)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(hproc, 0, buf, ctypes.byref(size)):
            return Path(buf.value).name.lower()
        return ""
    finally:
        kernel32.CloseHandle(hproc)


def find_kotor2_window() -> dict[str, Any] | None:
    matches: list[dict[str, Any]] = []

    def _cb(hwnd: int, _extra: Any) -> bool:
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            title = win32gui.GetWindowText(hwnd) or ""
            if not title:
                return True
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            exe = _get_process_basename(pid)
            if exe != "swkotor2.exe":
                return True
            c_left, c_top, c_right, c_bottom = win32gui.GetClientRect(hwnd)
            w = c_right - c_left
            h = c_bottom - c_top
            if w > 100 and h > 100:
                sx, sy = win32gui.ClientToScreen(hwnd, (0, 0))
                matches.append(
                    {
                        "hwnd": hwnd,
                        "pid": pid,
                        "exe": exe,
                        "title": title,
                        "left": sx,
                        "top": sy,
                        "width": w,
                        "height": h,
                    }
                )
        except Exception:
            pass
        finally:
            ctypes.windll.kernel32.SetLastError(0)
        return True

    try:
        win32gui.EnumWindows(_cb, None)
    except Exception:
        pass
    return matches[0] if matches else None


def focus_kotor2(win: dict[str, Any] | None = None) -> dict[str, Any]:
    w = win or find_kotor2_window()
    if w is None:
        raise RuntimeError("Fenêtre KotOR 2 introuvable. Lancer le jeu d'abord.")
    hwnd = w["hwnd"]
    if win32gui.IsIconic(hwnd):
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    if win32gui.GetForegroundWindow() == hwnd:
        return w
    try:
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        _send_scan_key(0x38, False, False)
        _send_scan_key(0x38, False, True)
        time.sleep(0.05)
        win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.12)
    if win32gui.GetForegroundWindow() != hwnd:
        raise RuntimeError("KotOR 2 n'a pas le focus. Entrée annulée.")
    return w


def capture_client(win: dict[str, Any], grid: bool = False) -> Image.Image:
    region = {
        "left": win["left"],
        "top": win["top"],
        "width": win["width"],
        "height": win["height"],
    }
    with mss.mss() as sct:
        raw = sct.grab(region)
        img = Image.frombytes("RGB", raw.size, raw.rgb)

    if grid:
        draw = ImageDraw.Draw(img)
        w, h = img.size
        for x in range(0, w, 100):
            draw.line([(x, 0), (x, h)], fill=(0, 255, 255), width=1)
            draw.text((x + 3, 4), str(x), fill=(255, 255, 0))
        for y in range(0, h, 100):
            draw.line([(0, y), (w, y)], fill=(0, 255, 255), width=1)
            draw.text((4, y + 3), str(y), fill=(255, 255, 0))
    return img


def is_main_menu_image(img: Image.Image) -> bool:
    """Détecte le menu principal KotOR 2 (rejette noir, logos d'intro et écran Charger)."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    if w < 320 or h < 240:
        return False
    px = rgb.load()
    if sum(px[int(w * 0.05), int(h * 0.05)]) >= 35:
        return False
    x = int(w * 0.605)
    bands = ((0.48, 0.52), (0.53, 0.57), (0.58, 0.62), (0.63, 0.67), (0.68, 0.73))
    hits = 0
    for b0, b1 in bands:
        for y in range(int(h * b0), int(h * b1) + 1):
            r, g, b = px[x, y]
            if 15 <= r <= 95 and g >= 95 and b >= 75 and g > r * 1.7 and b > r * 1.3:
                hits += 1
                break
    return hits >= 4


def compute_screen_diff_pct(
    img_a: Image.Image,
    img_b: Image.Image,
    *,
    center_only: bool = False,
) -> float:
    """Retourne le % moyen de différence de luminance (0.0 à 100.0) entre 2 captures."""
    a = img_a.convert("L")
    b = img_b.convert("L")
    if a.size != b.size:
        b = b.resize(a.size)
    if center_only:
        w, h = a.size
        box = (int(w * 0.18), int(h * 0.18), int(w * 0.82), int(h * 0.72))
        a = a.crop(box)
        b = b.crop(box)
    a_small = a.resize((128, 96))
    b_small = b.resize((128, 96))
    diff = ImageChops.difference(a_small, b_small)
    mean_val = ImageStat.Stat(diff).mean[0]
    return round((mean_val / 255.0) * 100.0, 2)


# --- Journaux texte (combat_log.txt, feedback_log.txt) & télémétrie (game_state.txt) ---

def _load_state() -> dict[str, Any]:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_state(state: dict[str, Any]) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _generic_log_mark(log_path: Path, key_prefix: str) -> int:
    size = log_path.stat().st_size if log_path.exists() else 0
    state = _load_state()
    state[f"{key_prefix}_offset"] = size
    state[f"{key_prefix}_mtime"] = log_path.stat().st_mtime if log_path.exists() else 0
    _save_state(state)
    return size


def _generic_log_diff(log_path: Path, key_prefix: str, advance: bool = True) -> str:
    if not log_path.exists():
        return ""
    state = _load_state()
    offset = int(state.get(f"{key_prefix}_offset", 0))
    data = log_path.read_bytes()
    if offset > len(data):
        offset = 0  # fichier réinitialisé au lancement du jeu
    chunk = data[offset:]
    if advance:
        state[f"{key_prefix}_offset"] = len(data)
        _save_state(state)
    return chunk.decode("cp1252", errors="replace")


def log_mark() -> int:
    return _generic_log_mark(COMBAT_LOG, "combat_log")


def log_diff(advance: bool = True) -> str:
    return _generic_log_diff(COMBAT_LOG, "combat_log", advance=advance)


def fblog_mark() -> int:
    return _generic_log_mark(FEEDBACK_LOG, "feedback_log")


def fblog_diff(advance: bool = True) -> str:
    return _generic_log_diff(FEEDBACK_LOG, "feedback_log", advance=advance)


def mark_all_logs() -> dict[str, int]:
    return {"combat_log": log_mark(), "feedback_log": fblog_mark()}


def diff_all_logs(advance: bool = True) -> dict[str, str]:
    return {
        "combat_log": log_diff(advance=advance),
        "feedback_log": fblog_diff(advance=advance),
    }


def _parse_bool_val(raw: str | None) -> bool | None:
    if raw is None:
        return None
    v = raw.strip().lower()
    if v in ("1", "true", "yes", "on"):
        return True
    if v in ("0", "false", "no", "off"):
        return False
    return None


def _parse_float_or_scaled(
    kv: dict[str, str],
    float_keys: tuple[str, ...],
    milli_keys: tuple[str, ...],
) -> float | None:
    for k in float_keys:
        if k in kv and kv[k] != "":
            try:
                return float(kv[k])
            except ValueError:
                pass
    for k in milli_keys:
        if k in kv and kv[k] != "":
            try:
                return int(kv[k]) / 1000.0
            except ValueError:
                pass
    return None


def _parse_pair_or_ints(
    kv: dict[str, str],
    cur_key: str,
    max_key: str,
) -> tuple[int | None, int | None]:
    raw = kv.get(cur_key, "").strip()
    if "/" in raw:
        left, right = raw.split("/", 1)
        try:
            return int(left.strip()), int(right.strip())
        except ValueError:
            pass
    cur_v: int | None = None
    max_v: int | None = None
    if raw:
        try:
            cur_v = int(float(raw))
        except ValueError:
            pass
    raw_m = kv.get(max_key, "").strip()
    if raw_m:
        try:
            max_v = int(float(raw_m))
        except ValueError:
            pass
    return cur_v, max_v


def _tick_ms() -> int:
    # Même horloge que le patch, y compris au retour à zéro après 2**32 ms.
    return ctypes.windll.kernel32.GetTickCount() & 0xFFFFFFFF


def _snapshot_fields(raw: bytes) -> dict[str, str]:
    """Rejette aussi les restes de la trame précédente entre WriteFile et SetEndOfFile."""
    kv: dict[str, str] = {}
    for line in raw.decode("cp1252", errors="replace").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        key = key.strip().lower()
        if not sep or not key or key in kv:
            return {}
        kv[key] = value.strip()
    if "ingame" not in kv:
        # Format historique à coordonnées flottantes, réservé à l'affichage.
        return kv if "tick" not in kv else {}
    if not raw.endswith(b"\n") or not kv.get("tick", "").isdecimal() or len(kv["tick"]) > 10:
        return {}
    if int(kv["tick"]) > 0xFFFFFFFF:
        return {}
    if any(kv.get(k) not in ("0", "1") for k in ("ingame", "leader_valid", "target_valid")):
        return {}
    if kv["ingame"] == "0":
        return kv if len(kv) == 4 and kv["leader_valid"] == kv["target_valid"] == "0" else {}
    if any(kv.get(k) not in ("0", "1") for k in ("paused", "solo", "hud_visible", "combat")):
        return {}
    expected = {"tick", "ingame", "paused", "pause_mask", "solo", "hud_visible", "gui_panels",
                "module", "leader_valid", "combat", "target_valid"}
    if "hud_bar_active" in kv:
        if kv["hud_bar_active"] not in ("0", "1"):
            return {}
        expected.add("hud_bar_active")
    for prefix, fields in (
        ("leader", ("x_mm", "y_mm", "z_mm", "ox_milli", "oy_milli", "hp", "hp_max", "fp", "fp_max")),
        ("target", ("x_mm", "y_mm", "hp", "hp_max", "name")),
    ):
        if kv[prefix + "_valid"] == "1":
            expected.update(prefix + "_" + field for field in fields)
    if kv.keys() != expected:
        return {}
    try:
        for key, value in kv.items():
            if key not in ("module", "target_name"):
                int(value)
        mask = int(kv["pause_mask"])
        if not 0 <= mask <= 255 or bool(mask & 2) != (kv["paused"] == "1"):
            return {}
    except ValueError:
        return {}
    return kv


def read_game_state(max_age_s: float = 3.0) -> dict[str, Any]:
    """Lit et normalise `game_state.txt` (tolérant les écritures concurrentes et variantes de clés)."""
    if not GAME_STATE_FILE.exists():
        return {"available": False, "fresh": False}

    kv = {}
    mtime = 0.0
    for _ in range(3):
        try:
            mtime = GAME_STATE_FILE.stat().st_mtime
            kv = _snapshot_fields(GAME_STATE_FILE.read_bytes())
            if kv:
                break
        except OSError:
            pass
        time.sleep(0.01)

    if not kv:
        return {"available": True, "fresh": False, "raw": {}}

    # Le handle reste ouvert pendant la partie, la date NTFS peut rester figée.
    tick = int(kv.get("tick", 0))
    age_s = ((_tick_ms() - tick) & 0xFFFFFFFF) / 1000 if "tick" in kv else max(0.0, time.time() - mtime)
    x = _parse_float_or_scaled(kv, ("leader_x", "x", "pc_x"), ("leader_x_mm", "x_mm", "pc_x_mm"))
    y = _parse_float_or_scaled(kv, ("leader_y", "y", "pc_y"), ("leader_y_mm", "y_mm", "pc_y_mm"))
    z = _parse_float_or_scaled(kv, ("leader_z", "z", "pc_z"), ("leader_z_mm", "z_mm", "pc_z_mm"))
    ox = _parse_float_or_scaled(kv, ("leader_ox", "ox", "ori_x"), ("leader_ox_milli", "ox_milli"))
    oy = _parse_float_or_scaled(kv, ("leader_oy", "oy", "ori_y"), ("leader_oy_milli", "oy_milli"))

    yaw_deg: float | None = None
    if ox is not None and oy is not None and (abs(ox) > 1e-5 or abs(oy) > 1e-5):
        yaw_deg = round(math.degrees(math.atan2(oy, ox)), 1)
    elif "leader_yaw_mrad" in kv:
        try:
            yaw_rad = int(kv["leader_yaw_mrad"]) / 1000.0
            ox, oy = math.cos(yaw_rad), math.sin(yaw_rad)
            yaw_deg = round(math.degrees(yaw_rad), 1)
        except ValueError:
            pass

    hp, max_hp = _parse_pair_or_ints(kv, "leader_hp", "leader_hp_max")
    if max_hp is None:
        _, max_hp = _parse_pair_or_ints(kv, "leader_max_hp", "leader_max_hp")
        if max_hp is None and "leader_max_hp" in kv:
            try:
                max_hp = int(kv["leader_max_hp"])
            except ValueError:
                pass
    fp, max_fp = _parse_pair_or_ints(kv, "leader_fp", "leader_fp_max")
    thp, tmax_hp = _parse_pair_or_ints(kv, "target_hp", "target_hp_max")

    tx = _parse_float_or_scaled(kv, ("target_x",), ("target_x_mm",))
    ty = _parse_float_or_scaled(kv, ("target_y",), ("target_y_mm",))

    leader_valid = _parse_bool_val(kv.get("leader_valid"))
    if leader_valid is None:
        leader_valid = x is not None and y is not None

    paused = _parse_bool_val(kv.get("paused"))
    pause_mask: int | None = None
    if "pause_mask" in kv and kv["pause_mask"] != "":
        try:
            pause_mask = int(kv["pause_mask"], 0)
        except ValueError:
            pause_mask = None
    hud_visible = _parse_bool_val(kv.get("hud_visible"))
    hud_bar_active = _parse_bool_val(kv.get("hud_bar_active"))
    gui_panels: int | None = None
    if "gui_panels" in kv and kv["gui_panels"] != "":
        try:
            gui_panels = int(kv["gui_panels"], 0)
        except ValueError:
            gui_panels = None

    combat = _parse_bool_val(kv.get("combat") if "combat" in kv else kv.get("in_combat"))
    solo = _parse_bool_val(kv.get("solo") if "solo" in kv else kv.get("solo_mode"))
    ingame = _parse_bool_val(kv.get("ingame"))

    if leader_valid is False or ingame is False:
        x = y = z = ox = oy = yaw_deg = None

    tv_raw = _parse_bool_val(kv.get("target_valid"))
    if tv_raw is False:
        target_valid = False
    else:
        target_valid = bool(tv_raw) or bool(kv.get("target_name"))

    screen = kv.get("screen", kv.get("gui_screen", ""))
    if not screen:
        if ingame is False:
            screen = "menu_or_loading"
        elif ingame is True and hud_visible is not False and (gui_panels or 0) <= 3:
            screen = "hud_ingame"
        elif ingame is True:
            screen = f"gui_overlay(panels={gui_panels},hud={int(bool(hud_visible))},bar={int(hud_bar_active is not False)})"

    return {
        "available": True,
        "fresh": age_s <= max_age_s,
        "age_s": round(age_s, 2),
        "tick": tick,
        "ingame": ingame,
        "module": kv.get("module", ""),
        "screen": screen,
        "hud_visible": hud_visible,
        "hud_bar_active": hud_bar_active,
        "gui_panels": gui_panels,
        "paused": paused,
        "pause_mask": pause_mask,
        "combat": combat,
        "solo": solo,
        "leader_valid": bool(leader_valid),
        "x": x,
        "y": y,
        "z": z,
        "ox": ox,
        "oy": oy,
        "yaw_deg": yaw_deg,
        "hp": hp,
        "max_hp": max_hp,
        "fp": fp,
        "max_fp": max_fp,
        "target_valid": target_valid,
        "target_name": kv.get("target_name", kv.get("target_tag", "")),
        "target_x": tx,
        "target_y": ty,
        "target_hp": thp,
        "target_max_hp": tmax_hp,
        "raw": kv,
    }


def format_game_state_digest(gs: dict[str, Any] | None = None) -> str:
    """Formate un bloc HUD textuel ultra-lisible pour Mistral 5 Nano."""
    s = gs if gs is not None else read_game_state()
    if not s.get("available") or not s.get("fresh"):
        return "ÉTAT MOTEUR (game_state.txt) : indisponible ou jeu sur menu hors-partie."

    parts_top: list[str] = []
    if s.get("module"):
        parts_top.append(f"module={s['module']}")
    if s.get("screen"):
        parts_top.append(f"écran={s['screen']}")
    if s.get("paused") is not None:
        parts_top.append(f"PAUSE={'OUI' if s['paused'] else 'NON'}")
    pm = s.get("pause_mask")
    if pm is not None and pm != 0 and not (pm == 2 and s.get("paused") is True):
        parts_top.append(f"pause_mask={pm}")
    if s.get("combat") is not None:
        parts_top.append(f"COMBAT={'OUI' if s['combat'] else 'NON'}")
    if s.get("solo") is not None:
        parts_top.append(f"SOLO={'OUI' if s['solo'] else 'NON'}")

    lines = [f"ÉTAT MOTEUR : {' | '.join(parts_top) if parts_top else 'actif'}"]
    if s.get("leader_valid") and s.get("x") is not None and s.get("y") is not None:
        hp_s = f" | PV={s['hp']}/{s['max_hp']}" if s.get("hp") is not None else ""
        fp_s = f" | PF={s['fp']}/{s['max_fp']}" if s.get("fp") is not None else ""
        yaw_s = f" | cap={s['yaw_deg']:+.0f}°" if s.get("yaw_deg") is not None else ""
        lines.append(f"  LEADER : pos=({s['x']:.2f}, {s['y']:.2f}){yaw_s}{hp_s}{fp_s}")

    if s.get("target_valid"):
        tname = s.get("target_name") or "cible"
        tdist = ""
        if (
            s.get("x") is not None
            and s.get("y") is not None
            and s.get("target_x") is not None
            and s.get("target_y") is not None
        ):
            d = math.hypot(float(s["target_x"]) - float(s["x"]), float(s["target_y"]) - float(s["y"]))
            tdist = f" | dist={d:.1f}m"
        thp_s = f" | PV={s['target_hp']}/{s['target_max_hp']}" if s.get("target_hp") is not None else ""
        lines.append(f"  CIBLE ACTIVE : {tname}{tdist}{thp_s}")

    return "\n".join(lines)


# --- Routage bas niveau compatible avec une instance active de kotor2_driver_server (:8081) ---

def resolve_remote_url(remote_arg: str = "auto") -> str | None:
    val = (remote_arg or "auto").strip()
    if val.lower() in ("none", "local", "off", "0"):
        return None
    url = DEFAULT_SERVER_URL if val.lower() == "auto" else val.rstrip("/")
    try:
        r = requests.get(f"{url}/health", timeout=1.0)
        if r.status_code == 200:
            return url
    except Exception:
        if val.lower() != "auto":
            raise RuntimeError(f"Serveur KotOR 2 Driver injoignable sur {url}")
    return None


def do_press(
    key: str,
    *,
    hold: float = 0.08,
    repeat: int = 1,
    delay: float = 0.12,
    backend: str = "scan",
    remote_url: str | None = None,
) -> None:
    if remote_url:
        r = requests.post(
            f"{remote_url}/press",
            json={"key": key, "hold": hold, "repeat": repeat, "delay": delay, "backend": backend},
            timeout=max(15.0, hold * repeat + 10.0),
        )
        r.raise_for_status()
        return
    focus_kotor2()
    for i in range(repeat):
        send_key(key, duration=hold, backend=backend)
        if i + 1 < repeat:
            time.sleep(delay)


def do_click(
    x: float,
    y: float,
    *,
    norm: bool = False,
    button: str = "left",
    hold: float = 0.08,
    double: bool = False,
    backend: str = "scan",
    remote_url: str | None = None,
) -> dict[str, Any]:
    if remote_url:
        r = requests.post(
            f"{remote_url}/click",
            json={
                "x": x,
                "y": y,
                "norm": norm,
                "button": button,
                "hold": hold,
                "double": double,
                "backend": backend,
            },
            timeout=15.0,
        )
        r.raise_for_status()
        return r.json()
    win = focus_kotor2()
    cx = int(round(x * win["width"])) if norm else int(round(x))
    cy = int(round(y * win["height"])) if norm else int(round(y))
    sx, sy = win["left"] + cx, win["top"] + cy
    send_click(sx, sy, button=button, hold=hold, double=double, backend=backend)
    return {"ok": True, "client": [cx, cy], "screen": [sx, sy], "button": button, "double": double}


def do_capture(
    *,
    grid: bool = False,
    focus: bool = False,
    remote_url: str | None = None,
) -> Image.Image:
    if remote_url:
        r = requests.get(
            f"{remote_url}/capture",
            params={"grid": "1" if grid else "0", "focus": "1" if focus else "0"},
            timeout=15.0,
        )
        r.raise_for_status()
        return Image.open(io.BytesIO(r.content)).convert("RGB")
    win = find_kotor2_window()
    if win is None:
        raise RuntimeError("Fenêtre KotOR 2 introuvable.")
    if focus:
        focus_kotor2(win)
    return capture_client(win, grid=grid)


# --- Primitives haut niveau : Smart Step, Navigation Carte & Anti-blocage, Macros ---

def control_issue(gs: dict[str, Any], module: str = "") -> str | None:
    """Le bit 1 appartient au joueur. Les autres pauses ne se lèvent pas avec Space."""
    if not gs.get("fresh") or gs.get("age_s", 0) > 0.8:
        return "TELEMETRY_UNAVAILABLE"
    if not gs.get("ingame") or not gs.get("leader_valid"):
        return "NO_LEADER"
    if not gs.get("module") or (module and module.casefold() != gs["module"].casefold()):
        return "MODULE_CHANGED"
    if gs.get("paused") is None or gs.get("pause_mask") is None:
        return "PAUSE_UNKNOWN"
    if gs["pause_mask"] & ~2:
        return "ENGINE_PAUSE"
    if not gs.get("hud_visible"):
        return "HUD_HIDDEN"
    return None


def _set_pause(gs: dict[str, Any], paused: bool, backend: str, remote_url: str | None) -> dict[str, Any]:
    """Un seul appui au maximum. Attendre la confirmation du moteur avant l'action suivante."""
    issue = control_issue(gs)
    if issue:
        raise RuntimeError(issue)
    if gs["paused"] == paused:
        return gs
    do_press("space", hold=0.08, backend=backend, remote_url=remote_url)
    deadline = time.monotonic() + 1.2
    while time.monotonic() < deadline:
        time.sleep(0.05)
        new = read_game_state()
        if new.get("tick") != gs["tick"] and not control_issue(new, gs["module"]) and new["paused"] == paused:
            return new
    raise RuntimeError(f"Pause non confirmée (paused={int(paused)}). Aucun second appui.")


def smart_step(
    *,
    duration: float = 4.0,
    no_unpause: bool = False,
    no_repause: bool = False,
    want_paused_after: bool = True,
    backend: str = "scan",
    remote_url: str | None = None,
    mark_logs: bool = True,
    advance_logs: bool = True,
) -> dict[str, Any]:
    """Mesure le temps de jeu jusqu'à l'auto-pause. Ne bascule jamais Space à l'aveugle."""
    if mark_logs:
        mark_all_logs()
    gs = read_game_state()
    issue = control_issue(gs)
    if issue:
        raise RuntimeError(issue)
    if not no_unpause:
        gs = _set_pause(gs, False, backend, remote_url)
    module = gs["module"]
    t0 = time.monotonic()
    while not gs["paused"]:
        remaining = duration - (time.monotonic() - t0)
        if remaining <= 0:
            break
        time.sleep(min(0.1, remaining))
        gs = read_game_state()
        issue = control_issue(gs, module)
        if issue:
            raise RuntimeError(issue)

    # L'auto-pause peut avoir eu lieu entre la dernière trame et la fin du pas.
    # Attendre le prochain tick avant d'envoyer un éventuel Space de fin.
    if want_paused_after and not no_repause and not gs["paused"]:
        last_tick = gs["tick"]
        deadline = time.monotonic() + 0.8
        while gs["tick"] == last_tick:
            if time.monotonic() >= deadline:
                raise RuntimeError("TELEMETRY_STALLED")
            time.sleep(0.05)
            gs = read_game_state()
            issue = control_issue(gs, module)
            if issue:
                raise RuntimeError(issue)
    elapsed = time.monotonic() - t0
    auto_paused = gs["paused"]
    if want_paused_after and not no_repause and not auto_paused:
        gs = _set_pause(gs, True, backend, remote_url)
    diffs = diff_all_logs(advance=advance_logs)
    return {
        "ok": True,
        "elapsed_s": round(elapsed, 2),
        "auto_paused_mid_step": auto_paused,
        "combat_log_diff": diffs["combat_log"],
        "feedback_log_diff": diffs["feedback_log"],
        "game_state": gs,
    }


def heartbeat(seconds: float = 6.8, *, repause: bool = False, backend: str = "scan",
              remote_url: str | None = None) -> dict[str, Any]:
    """Un chargement ou changement d'équipement exige un tick entier hors pause."""
    result = smart_step(duration=max(6.8, seconds), no_repause=not repause,
                        backend=backend, remote_url=remote_url, mark_logs=False, advance_logs=False)
    if result["auto_paused_mid_step"]:
        raise RuntimeError(f"Heartbeat interrompu par une auto-pause après {result['elapsed_s']} s.")
    return result


def _angle_diff_rad(target_rad: float, current_rad: float) -> float:
    return (target_rad - current_rad + math.pi) % (2.0 * math.pi) - math.pi


class _StopMotion(Exception):
    """Arrêt contrôlé d'une série de touches (y compris au milieu d'un rebond)."""


def _motion_state(
    module: str,
    stop_on_combat: bool = True,
    *,
    start: bool = False,
    ignore_existing_combat: bool = False,
) -> dict[str, Any]:
    gs = read_game_state()
    issue = control_issue(gs, module)
    if issue:
        raise _StopMotion(issue)
    combat_stop = False
    if stop_on_combat:
        if ignore_existing_combat:
            combat_stop = bool(gs.get("target_valid"))
        else:
            combat_stop = bool(gs["combat"])
    if (not start and gs["paused"]) or combat_stop:
        raise _StopMotion("COMBAT_OR_AUTOPAUSE")
    if gs.get("x") is None or gs.get("y") is None:
        raise _StopMotion("NO_POSITION")
    return gs


def _motion_key(key: str, hold: float, *, module: str, backend: str, remote_url: str | None,
                stop_on_combat: bool = True, ignore_existing_combat: bool = False) -> dict[str, Any]:
    _motion_state(module, stop_on_combat, ignore_existing_combat=ignore_existing_combat)
    do_press(key, hold=hold, backend=backend, remote_url=remote_url)
    # Une impulsion courte peut finir avant la mise à jour à 200 ms. Attendre
    # la première mesure postérieure au relâchement avant d'évaluer le mouvement.
    tick = _tick_ms()
    deadline = time.monotonic() + 0.8
    while time.monotonic() < deadline:
        time.sleep(0.05)
        gs = _motion_state(module, stop_on_combat, ignore_existing_combat=ignore_existing_combat)
        if 0 < (gs["tick"] - tick) % (2**32) < 2**31:
            return gs
    raise _StopMotion("TELEMETRY_STALLED")


def _bounce(count: int, interact: bool, **motion: Any) -> dict[str, Any]:
    if interact:
        selected = _motion_key("e", 0.06, **motion)
        if selected["target_valid"]:
            _motion_key("r", 0.08, **motion)
            raise _StopMotion("INTERACTION")
    _motion_key("s", 0.22, **motion)
    return _motion_key("a" if count % 2 else "d", 0.34 if count <= 2 else 0.55, **motion)


def advance_and_scan(
    *,
    max_seconds: float = 6.0,
    try_interact: bool = False,
    backend: str = "scan",
    remote_url: str | None = None,
) -> dict[str, Any]:
    """Avance par impulsions, avec repli visuel explicite sur un jeu sans fichier de télémétrie."""
    mark_all_logs()
    gs = read_game_state()
    use_state = gs["available"]
    motion = dict(module=gs.get("module", ""), backend=backend, remote_url=remote_url)
    t0 = time.monotonic()
    bounces = steps_done = 0
    stop_reason = "TIME_REACHED"
    try:
        if use_state:
            gs = _motion_state(motion["module"], start=True)
            gs = _set_pause(gs, False, backend, remote_url)
        else:
            prev_img = do_capture(focus=True, remote_url=remote_url)
        while time.monotonic() - t0 < max_seconds:
            pulse = min(0.45, max_seconds - (time.monotonic() - t0))
            if pulse < 0.1:
                break
            steps_done += 1
            if use_state:
                cur = _motion_key("w", pulse, **motion)
                stuck = math.hypot(cur["x"] - gs["x"], cur["y"] - gs["y"]) < 0.16
                gs = cur
            else:
                do_press("w", hold=pulse, backend=backend, remote_url=remote_url)
                cur_img = do_capture(remote_url=remote_url)
                stuck = compute_screen_diff_pct(prev_img, cur_img, center_only=True) < 1.25
                prev_img = cur_img
            if log_diff(advance=False).strip():
                stop_reason = "COMBAT_LOG_ACTIVITY"
                break
            if stuck:
                if not use_state:
                    stop_reason = "SCREEN_UNCHANGED"
                    break
                bounces += 1
                gs = _bounce(bounces, try_interact, **motion)
    except _StopMotion as stop:
        stop_reason = str(stop)

    diffs = diff_all_logs()
    return {
        "ok": stop_reason in ("TIME_REACHED", "COMBAT_OR_AUTOPAUSE", "COMBAT_LOG_ACTIVITY", "INTERACTION"),
        "stop_reason": stop_reason,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "pulses": steps_done,
        "wall_bounces": bounces,
        "combat_log_diff": diffs["combat_log"],
        "feedback_log_diff": diffs["feedback_log"],
        "game_state": read_game_state(),
    }


def navigate_to(
    *,
    target: str | None = None,
    x: float | None = None,
    y: float | None = None,
    stop_dist: float = 2.2,
    max_seconds: float = 18.0,
    stop_on_combat: bool = True,
    map_path: Path = sector_map.DEFAULT_MAP_JSON,
    backend: str = "scan",
    remote_url: str | None = None,
) -> dict[str, Any]:
    """Rejoint une cible dans le module courant, avec contrôle du cap à chaque jalon."""
    amap = sector_map.AreaSectorMap.load(map_path) if map_path.exists() else None
    mark_all_logs()
    t0 = time.monotonic()
    wp_idx = bounces = 0
    stop_reason = "TIMEOUT"
    goal: dict[str, Any] = {}
    waypoints: list[tuple[float, float]] = []
    try:
        gs_probe = read_game_state()
        ignore_existing = bool(
            stop_on_combat and gs_probe.get("combat") and not gs_probe.get("target_valid")
        )
        gs = _motion_state(
            amap.module if amap else "",
            stop_on_combat,
            start=True,
            ignore_existing_combat=ignore_existing,
        )
        module = gs["module"]
        motion = dict(
            module=module,
            backend=backend,
            remote_url=remote_url,
            stop_on_combat=stop_on_combat,
            ignore_existing_combat=ignore_existing,
        )
        start_xy = (gs["x"], gs["y"])
        if amap:
            goal = amap.resolve_target(target, x=x, y=y, from_xy=start_xy)
            waypoints = amap.plan_path(start_xy, (goal["x"], goal["y"]))
        elif x is not None and y is not None:
            goal = {"label": f"({x:.1f}, {y:.1f})", "kind": "coords", "x": x, "y": y}
        else:
            raise _StopMotion("MAP_MISSING")
        gx, gy = goal["x"], goal["y"]
        # La décimation A* / Dijkstra peut s'arrêter près de l'objectif.
        if not waypoints or waypoints[-1] != (gx, gy):
            waypoints.append((gx, gy))

        turn_sign = 1.0
        turn_rate = 2.6
        calibrated = False
        if math.hypot(gx - gs["x"], gy - gs["y"]) > stop_dist:
            gs = _set_pause(gs, False, backend, remote_url)
        while time.monotonic() - t0 < max_seconds:
            px, py = gs["x"], gs["y"]
            if math.hypot(gx - px, gy - py) <= stop_dist:
                stop_reason = "ARRIVED"
                if goal["kind"] in ("workbench", "terminal", "door", "container") and not gs["paused"]:
                    _motion_key("e", 0.07, **motion)
                break
            wx, wy = waypoints[wp_idx]
            dist = math.hypot(wx - px, wy - py)
            if wp_idx < len(waypoints) - 1 and dist <= max(1.0, stop_dist * 0.7):
                wp_idx += 1
                continue
            if gs.get("yaw_deg") is None:
                raise _StopMotion("NO_HEADING")
            yaw = math.radians(gs["yaw_deg"])
            err = _angle_diff_rad(math.atan2(wy - py, wx - px), yaw)
            if abs(err) > math.radians(22):
                key = "a" if err * turn_sign > 0 else "d"
                hold = min(0.5, max(0.07, abs(err) / turn_rate))
                gs = _motion_key(key, hold, **motion)
                # Dans KotOR 2, A/D tourne la caméra sans changer immédiatement leader_ox/oy :
                # une brève avancée W aligne le personnage sur le cap et permet la mesure.
                prev_px, prev_py = gs["x"], gs["y"]
                gs = _motion_key("w", min(0.32, max(0.18, dist / 6.0)), **motion)
                if not calibrated and hold >= 0.10 and gs.get("yaw_deg") is not None:
                    delta = _angle_diff_rad(math.radians(gs["yaw_deg"]), yaw)
                    if abs(delta) > math.radians(6):
                        turn_rate = min(5.5, max(1.0, abs(delta) / hold))
                        turn_sign = 1.0 if (key == "a") == (delta > 0) else -1.0
                        calibrated = True
                if math.hypot(gs["x"] - prev_px, gs["y"] - prev_py) < 0.14:
                    bounces += 1
                    near_door = amap and any(
                        p["kind"] == "door" and not p.get("locked")
                        and math.hypot(p["x"] - prev_px, p["y"] - prev_py) < 2.5 for p in amap.pois
                    )
                    gs = _bounce(bounces, bool(near_door), **motion)
                continue

            hold = min(0.45, max(0.1, dist / 5.5))
            gs = _motion_key("w", hold, **motion)
            if math.hypot(gs["x"] - px, gs["y"] - py) < 0.14:
                bounces += 1
                # Ne pas interagir à l'aveugle avec un PNJ ou un établi.
                near_door = amap and any(
                    p["kind"] == "door" and not p.get("locked")
                    and math.hypot(p["x"] - px, p["y"] - py) < 2.5 for p in amap.pois
                )
                gs = _bounce(bounces, bool(near_door), **motion)
    except _StopMotion as stop:
        stop_reason = str(stop)

    gs_end = read_game_state()
    diffs = diff_all_logs()
    end_xy = [gs_end.get("x"), gs_end.get("y")]
    end_sec = None
    if amap and not control_issue(gs_end, amap.module) and None not in end_xy:
        end_sec = amap.world_to_sector(*end_xy)
    return {
        "ok": stop_reason in ("ARRIVED", "COMBAT_OR_AUTOPAUSE", "INTERACTION"),
        "mode": "telemetry_sector_nav",
        "stop_reason": stop_reason,
        "goal": goal,
        "waypoints_count": len(waypoints),
        "waypoint_reached_idx": wp_idx,
        "wall_bounces": bounces,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "end_pos": end_xy,
        "end_sector": end_sec,
        "combat_log_diff": diffs["combat_log"],
        "feedback_log_diff": diffs["feedback_log"],
        "game_state": gs_end,
    }


def run_combat_rounds(
    *,
    rounds: int = 3,
    action_key: str = "1",
    step_duration: float = 4.2,
    cycle_target_if_idle: bool = True,
    backend: str = "scan",
    remote_url: str | None = None,
) -> dict[str, Any]:
    """Enchaîne `rounds` rounds de combat en Python pur (0 appel vision intermédiaire)."""
    rounds = min(8, max(1, int(rounds)))
    combat_lines: list[str] = []
    feedback_lines: list[str] = []
    idle_streak = 0
    rounds_run = 0
    stop_reason = "ROUNDS_COMPLETED"
    mark_all_logs()
    module = ""

    for r_idx in range(1, rounds + 1):
        gs = read_game_state()
        issue = control_issue(gs, module)
        if issue:
            stop_reason = issue
            break
        module = gs["module"]
        if r_idx > 1 and not gs["combat"]:
            stop_reason = "COMBAT_ENDED"
            break

        do_press(action_key, hold=0.08, backend=backend, remote_url=remote_url)
        time.sleep(0.18)
        st = smart_step(
            duration=step_duration,
            mark_logs=False,
            no_unpause=False,
            no_repause=False,
            want_paused_after=True,
            backend=backend,
            remote_url=remote_url,
        )
        rounds_run += 1
        c_chunk = st["combat_log_diff"].strip()
        f_chunk = st["feedback_log_diff"].strip()
        if c_chunk:
            combat_lines.extend(c_chunk.splitlines())
        if f_chunk:
            feedback_lines.extend(f_chunk.splitlines())

        if not c_chunk and not f_chunk:
            idle_streak += 1
            if cycle_target_if_idle:
                do_press("e", hold=0.07, backend=backend, remote_url=remote_url)
                time.sleep(0.12)
            if idle_streak >= 2:
                stop_reason = "NO_COMBAT_ACTIVITY"
                break
        else:
            idle_streak = 0

    return {
        "ok": stop_reason in ("ROUNDS_COMPLETED", "COMBAT_ENDED"),
        "rounds_executed": rounds_run,
        "stop_reason": stop_reason,
        "combat_log_diff": "\n".join(combat_lines),
        "feedback_log_diff": "\n".join(feedback_lines),
        "game_state": read_game_state(),
    }


def run_ui_macro(
    macro: str,
    *,
    args: dict[str, Any] | None = None,
    backend: str = "scan",
    remote_url: str | None = None,
) -> dict[str, Any]:
    """Les menus Charger et Quitter acceptent aussi la résolution de la phase 0."""
    a = args or {}
    m = macro.strip().lower()

    def menu_click(x: int, y: int) -> None:
        if a.get("client_size") == [1280, 720]:
            # Repères observés en phase 0, autres positions proportionnelles.
            x, y = {
                (620, 390): (770, 365),
                (280, 512): (350, 480),
                (512, 384): (640, 360),
                (620, 540): (770, 505),
            }.get((x, y), (round(x * 1.25), round(y * 0.9375)))
        do_click(x, y, backend=backend, remote_url=remote_url)

    if m == "toggle_solo":
        do_click(832, 740, backend=backend, remote_url=remote_url)
        time.sleep(0.25)
        return {"ok": True, "macro": m, "game_state": read_game_state()}

    if m == "equip_slot":
        slot_key = str(a.get("slot", "arme_droite")).strip().lower()
        if slot_key not in EQUIP_SLOTS_1024:
            raise ValueError(f"Slot inconnu {slot_key!r}. Valides: {sorted(EQUIP_SLOTS_1024)}")
        row = min(6, max(1, int(a.get("row", 2))))

        sx, sy = EQUIP_SLOTS_1024[slot_key]
        ry = EQUIP_LIST_ROWS_Y_1024[row - 1]
        do_press("u", hold=0.08, backend=backend, remote_url=remote_url)
        time.sleep(0.55)
        do_click(sx, sy, backend=backend, remote_url=remote_url)
        time.sleep(0.45)
        do_click(280, ry, backend=backend, remote_url=remote_url)
        time.sleep(0.35)
        do_click(312, 678, backend=backend, remote_url=remote_url)  # OK sélection
        time.sleep(0.45)
        do_press("esc", hold=0.08, backend=backend, remote_url=remote_url)
        time.sleep(0.40)
        heartbeat(backend=backend, remote_url=remote_url)
        return {"ok": True, "macro": m, "slot": slot_key, "row": row, "heartbeat": True}

    if m == "calibrate_map":
        map_json = Path(a.get("map_json", str(sector_map.DEFAULT_MAP_JSON)))
        amap = sector_map.AreaSectorMap.load(map_json)
        issue = control_issue(read_game_state(), amap.module)
        if issue:
            raise RuntimeError(issue)
        do_press("m", hold=0.08, backend=backend, remote_url=remote_url)
        time.sleep(0.60)
        img = do_capture(grid=False, focus=False, remote_url=remote_url)
        tmp_png = Path(tempfile.gettempdir()) / "kotor2_map_calib.png"
        img.save(tmp_png, format="PNG")
        do_press("esc", hold=0.08, backend=backend, remote_url=remote_url)
        time.sleep(0.35)
        fg = amap.calibrate_from_map_image(tmp_png)
        amap.save(map_json)
        return {"ok": True, "macro": m, "walkable_ratio": fg["walkable_ratio"]}

    if m == "load_first_save":
        from_ingame = bool(a.get("from_ingame", False))
        if from_ingame:
            do_press("esc", hold=0.08, backend=backend, remote_url=remote_url)
            time.sleep(0.55)
            menu_click(280, 235)
            time.sleep(0.65)
            menu_click(300, 195)
            time.sleep(0.35)
            menu_click(340, 678)
            time.sleep(0.45)
            menu_click(512, 384)
        else:
            menu_click(620, 390)
            time.sleep(0.75)
            menu_click(300, 195)
            time.sleep(0.35)
            menu_click(340, 678)
        time.sleep(float(a.get("wait_load_s", 7.5)))
        # Clic au centre en cas d'écran "Appuyez pour continuer" ou fondu
        if not read_game_state().get("leader_valid"):
            menu_click(512, 384)
            time.sleep(0.5)
        deadline = time.monotonic() + 15
        while control_issue(read_game_state()) and time.monotonic() < deadline:
            time.sleep(0.2)
        state = heartbeat(backend=backend, remote_url=remote_url)["game_state"]
        return {"ok": True, "macro": m, "game_state": state}

    if m == "quit_clean":
        gs = read_game_state()
        if gs.get("fresh") and gs.get("ingame") is True:
            do_press("esc", hold=0.08, backend=backend, remote_url=remote_url)
            time.sleep(0.55)
            menu_click(280, 512)
            time.sleep(0.45)
            menu_click(512, 384)
            time.sleep(1.8)
            menu_click(620, 540)
        else:
            # Hors partie (menu principal ou sous-menu Charger) : ne jamais cliquer (512, 384)
            # qui tombe sur le bouton CHARGER UNE PARTIE du menu principal.
            menu_click(170, 678)
            time.sleep(0.7)
            menu_click(620, 540)
        return {"ok": True, "macro": m}

    raise ValueError(f"Macro UI inconnue : {macro!r}")


# --- CLI commands ---

def cmd_health(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    if not url:
        print(json.dumps({"server": None, "status": "offline"}, indent=2))
        return 1
    r = requests.get(f"{url}/health", timeout=5.0)
    r.raise_for_status()
    data = r.json()
    data["feedback_log_exists"] = FEEDBACK_LOG.exists()
    data["game_state"] = read_game_state()
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("desktop_ok") else 2


def cmd_status(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    if url:
        r = requests.get(f"{url}/status", timeout=5.0)
        r.raise_for_status()
        data = r.json()
    else:
        win = find_kotor2_window()
        log_exists = COMBAT_LOG.exists()
        log_size = COMBAT_LOG.stat().st_size if log_exists else 0
        data = {
            "window": win,
            "combat_log_exists": log_exists,
            "combat_log_bytes": log_size,
        }
    data["feedback_log_exists"] = FEEDBACK_LOG.exists()
    data["feedback_log_bytes"] = FEEDBACK_LOG.stat().st_size if FEEDBACK_LOG.exists() else 0
    data["game_state"] = read_game_state()
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("window") is not None else 1


def cmd_state(_args: argparse.Namespace) -> int:
    gs = read_game_state()
    print(format_game_state_digest(gs))
    print(json.dumps(gs, ensure_ascii=False, indent=2))
    return 0 if gs.get("fresh") else 1


def cmd_launch(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    if url:
        r = requests.post(
            f"{url}/launch",
            json={"timeout": args.timeout, "min_width": 800},
            timeout=args.timeout + 10.0,
        )
        data = r.json()
        if r.status_code != 200:
            print(f"[FAIL] {data}", file=sys.stderr)
            return 1
        win = data["window"]
        print(f"[OK] KotOR 2 prêt via {url} : {win['title']} ({win['width']}x{win['height']})")
        return 0

    existing = find_kotor2_window()
    if existing is not None:
        print(f"[INFO] KotOR 2 déjà ouvert : {existing['title']} ({existing['width']}x{existing['height']})")
        return 0
    if not KOTOR2_EXE.exists():
        print(f"[FAIL] Exécutable introuvable : {KOTOR2_EXE}", file=sys.stderr)
        return 1
    subprocess.Popen([str(KOTOR2_EXE)], cwd=str(KOTOR2_DIR))
    t0 = time.time()
    while time.time() - t0 < args.timeout:
        win = find_kotor2_window()
        if win is not None:
            print(f"[OK] Fenêtre détectée en {time.time() - t0:.1f}s : {win['title']} ({win['width']}x{win['height']})")
            return 0
        time.sleep(0.5)
    print(f"[FAIL] Fenêtre non détectée après {args.timeout}s", file=sys.stderr)
    return 1


def cmd_capture(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    img = do_capture(grid=args.grid, focus=args.focus, remote_url=url)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")
    print(f"[OK] Capture client ({img.width}x{img.height}, grid={args.grid}) -> {out}")
    return 0


def cmd_press(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    do_press(
        args.key,
        hold=args.hold,
        repeat=args.repeat,
        delay=args.delay,
        backend=args.backend,
        remote_url=url,
    )
    print(f"[OK] Touche {args.key!r} x{args.repeat} (backend={args.backend}, hold={args.hold}s)")
    return 0


def cmd_click(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    d = do_click(
        args.x,
        args.y,
        norm=args.norm,
        button=args.button,
        hold=args.hold,
        double=args.double,
        backend=args.backend,
        remote_url=url,
    )
    print(
        f"[OK] Clic {d.get('button', args.button)} client={tuple(d['client'])} "
        f"screen={tuple(d['screen'])} (double={args.double}, backend={args.backend})"
    )
    return 0


def cmd_heartbeat(args: argparse.Namespace) -> int:
    result = heartbeat(args.seconds, repause=args.repause, backend=args.backend,
                       remote_url=resolve_remote_url(args.remote))
    print(f"[OK] Heartbeat Odyssey ({result['elapsed_s']} s hors pause).")
    return 0


def cmd_step(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    res = smart_step(
        duration=args.duration,
        no_unpause=args.no_unpause,
        no_repause=args.no_repause,
        want_paused_after=not args.no_repause,
        backend=args.backend,
        remote_url=url,
    )
    img: Image.Image | None = None
    if args.out or args.ask:
        img = do_capture(grid=args.grid, focus=False, remote_url=url)
    if args.out and img is not None:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, format="PNG")
        print(f"[OK] Capture step -> {out}")

    print("=== combat_log.txt diff ===")
    print(res["combat_log_diff"].strip() or "(aucune nouvelle ligne)")
    if res["feedback_log_diff"].strip():
        print("=== feedback_log.txt diff ===")
        print(res["feedback_log_diff"].strip())

    if args.ask and img is not None:
        vres = basalt_vision.ask_vision(img, args.ask, effort=args.effort)
        print("=== Basalt Vision ===")
        print(vres["content"])
        print(f"[Basalt: {vres['model']} | {vres['elapsed_s']}s]")
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    target_file = FEEDBACK_LOG if args.source == "feedback" else COMBAT_LOG
    mark_fn = fblog_mark if args.source == "feedback" else log_mark
    diff_fn = fblog_diff if args.source == "feedback" else log_diff
    label = target_file.name

    if args.action == "mark":
        if args.source == "both":
            offs = mark_all_logs()
            print(f"[OK] Offsets mémorisés : {offs}")
        else:
            off = mark_fn()
            print(f"[OK] Offset {label} mémorisé : {off} octets")
    elif args.action == "diff":
        if args.source == "both":
            d = diff_all_logs(advance=not args.peek)
            print("=== combat_log.txt ===")
            print(d["combat_log"].strip() or "(vide)")
            print("=== feedback_log.txt ===")
            print(d["feedback_log"].strip() or "(vide)")
        else:
            text = diff_fn(advance=not args.peek)
            print(text.strip() if text.strip() else "(aucune nouvelle ligne)")
    elif args.action == "tail":
        files = [COMBAT_LOG, FEEDBACK_LOG] if args.source == "both" else [target_file]
        for f in files:
            print(f"=== {f.name} ===")
            if not f.exists():
                print("(absent)")
                continue
            for ln in f.read_text(encoding="cp1252", errors="replace").splitlines()[-args.lines :]:
                print(ln)
    return 0


def cmd_navigate(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    res = navigate_to(
        target=args.target,
        x=args.x,
        y=args.y,
        stop_dist=args.stop_dist,
        max_seconds=args.max_seconds,
        stop_on_combat=not args.ignore_combat,
        backend=args.backend,
        remote_url=url,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


def cmd_advance_scan(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    res = advance_and_scan(
        max_seconds=args.seconds,
        try_interact=args.interact,
        backend=args.backend,
        remote_url=url,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


def cmd_combat_rounds(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    res = run_combat_rounds(
        rounds=args.rounds,
        action_key=args.key,
        step_duration=args.step_duration,
        backend=args.backend,
        remote_url=url,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


def cmd_macro(args: argparse.Namespace) -> int:
    url = resolve_remote_url(args.remote)
    extra = json.loads(args.args_json) if args.args_json else {}
    res = run_ui_macro(args.name, args=extra, backend=args.backend, remote_url=url)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Pilote pause-pas, télémétrie & navigation KotOR 2 (nests/Test)")
    p.add_argument("--backend", choices=("scan", "pyautogui"), default="scan", help="Backend d'injection")
    p.add_argument(
        "--remote",
        default="auto",
        help="URL du serveur bureau (défaut: auto -> 127.0.0.1:8081 si actif, ou 'none')",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_h = sub.add_parser("health", help="Vérifie l'état du serveur bureau 127.0.0.1:8081 + télémétrie")
    sp_h.set_defaults(func=cmd_health)

    sp_st = sub.add_parser("status", help="État fenêtre KotOR 2, journaux et game_state.txt")
    sp_st.set_defaults(func=cmd_status)

    sp_gs = sub.add_parser("state", help="Lit et affiche game_state.txt en direct")
    sp_gs.set_defaults(func=cmd_state)

    sp_ln = sub.add_parser("launch", help="Lance swkotor2.exe via Steam si absent")
    sp_ln.add_argument("--timeout", type=float, default=30.0)
    sp_ln.set_defaults(func=cmd_launch)

    sp_cp = sub.add_parser("capture", help="Capture la zone cliente (1024x768)")
    sp_cp.add_argument("--out", required=True)
    sp_cp.add_argument("--grid", action="store_true", help="Superposer une grille 100px")
    sp_cp.add_argument("--focus", action="store_true", help="Mettre la fenêtre au premier plan avant capture")
    sp_cp.set_defaults(func=cmd_capture)

    sp_pr = sub.add_parser("press", help="Appuie sur une touche")
    sp_pr.add_argument("key")
    sp_pr.add_argument("--hold", type=float, default=0.08)
    sp_pr.add_argument("--repeat", type=int, default=1)
    sp_pr.add_argument("--delay", type=float, default=0.15)
    sp_pr.set_defaults(func=cmd_press)

    sp_cl = sub.add_parser("click", help="Clique aux coordonnées client (x, y)")
    sp_cl.add_argument("x", type=float)
    sp_cl.add_argument("y", type=float)
    sp_cl.add_argument("--norm", action="store_true", help="Coordonnées normalisées 0..1")
    sp_cl.add_argument("--button", choices=("left", "right"), default="left")
    sp_cl.add_argument("--hold", type=float, default=0.08)
    sp_cl.add_argument("--double", action="store_true")
    sp_cl.set_defaults(func=cmd_click)

    sp_hb = sub.add_parser("heartbeat", help="Attend le tick heartbeat Odyssey (6,8 s)")
    sp_hb.add_argument("--seconds", type=float, default=6.8)
    sp_hb.add_argument("--unpause", action="store_true", help="Compatibilité, dé-pause déjà automatique")
    sp_hb.add_argument("--repause", action="store_true", help="Appuie sur Space après l'attente")
    sp_hb.set_defaults(func=cmd_heartbeat)

    sp_step = sub.add_parser("step", help="Pas pause-pas intelligent + diff combat_log & feedback_log")
    sp_step.add_argument("--duration", type=float, default=2.5)
    sp_step.add_argument("--no-unpause", action="store_true")
    sp_step.add_argument("--no-repause", action="store_true")
    sp_step.add_argument("--out", default=None, help="PNG de capture après le pas")
    sp_step.add_argument("--grid", action="store_true")
    sp_step.add_argument("--ask", default=None, help="Question Basalt Vision après le pas")
    sp_step.add_argument("--effort", choices=("low", "high", "max"), default="low")
    sp_step.set_defaults(func=cmd_step)

    sp_log = sub.add_parser("log", help="Lit ou marque combat_log.txt / feedback_log.txt")
    sp_log.add_argument("action", choices=("mark", "diff", "tail"))
    sp_log.add_argument("--source", choices=("combat", "feedback", "both"), default="both")
    sp_log.add_argument("--peek", action="store_true", help="Ne pas avancer l'offset lors de diff")
    sp_log.add_argument("--lines", type=int, default=30, help="Nombre de lignes pour tail")
    sp_log.set_defaults(func=cmd_log)

    sp_nav = sub.add_parser("navigate", help="Navigue vers un secteur (ex. J5), un POI (ex. workbench) ou X/Y")
    sp_nav.add_argument("target", nargs="?", default=None, help="Secteur, tag de POI ou alias (ennemi, etabli)")
    sp_nav.add_argument("--x", type=float, default=None)
    sp_nav.add_argument("--y", type=float, default=None)
    sp_nav.add_argument("--stop-dist", type=float, default=2.2)
    sp_nav.add_argument("--max-seconds", type=float, default=18.0)
    sp_nav.add_argument("--ignore-combat", action="store_true")
    sp_nav.set_defaults(func=cmd_navigate)

    sp_adv = sub.add_parser("advance-scan", help="Avance en couloir avec rebond anti-mur automatique")
    sp_adv.add_argument("--seconds", type=float, default=6.0)
    sp_adv.add_argument("--interact", action="store_true", help="Tenter E+R sur les portes en cas de blocage")
    sp_adv.set_defaults(func=cmd_advance_scan)

    sp_cr = sub.add_parser("combat-rounds", help="Enchaîne N rounds de combat sans appel LLM")
    sp_cr.add_argument("--rounds", type=int, default=3)
    sp_cr.add_argument("--key", default="1", help="Action combat à enfiler (1, 2, 3)")
    sp_cr.add_argument("--step-duration", type=float, default=4.2)
    sp_cr.set_defaults(func=cmd_combat_rounds)

    sp_mc = sub.add_parser("macro", help="Exécute une macro UI calibrée (toggle_solo, equip_slot, calibrate_map, load_first_save, quit_clean)")
    sp_mc.add_argument("name")
    sp_mc.add_argument("--args-json", default=None, help="Arguments JSON optionnels")
    sp_mc.set_defaults(func=cmd_macro)

    return p


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
