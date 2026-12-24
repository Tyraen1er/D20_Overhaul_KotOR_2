"""Client local Basalt + Mistral 5 Nano (vision) pour le nid nests/Test.

Usage :
  python nests/Test/content/basalt_vision.py health
  python nests/Test/content/basalt_vision.py selftest
  python nests/Test/content/basalt_vision.py capture --out screen.png [--window "Star Wars"]
  python nests/Test/content/basalt_vision.py ask --image screen.png --prompt "Décris l'interface."
  python nests/Test/content/basalt_vision.py ask --capture --prompt "Que voit-on à l'écran ?"
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import sys
import time
from pathlib import Path
from typing import Any

import mss
import requests
from PIL import Image, ImageDraw

DEFAULT_BASE_URL = "http://127.0.0.1:8080"
DEFAULT_WINDOW_HINTS = ("Knights of the Old Republic", "Star Wars", "swkotor2")


def get_health(base_url: str = DEFAULT_BASE_URL, timeout: float = 5.0) -> dict[str, Any]:
    resp = requests.get(f"{base_url.rstrip('/')}/health", timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def get_default_model_id(base_url: str = DEFAULT_BASE_URL) -> str:
    return get_health(base_url).get("model") or "Mistral-5-Nano-Preview MXFP4"


def find_window_rect(hints: tuple[str, ...] = DEFAULT_WINDOW_HINTS) -> tuple[str, tuple[int, int, int, int]] | None:
    try:
        import win32gui
    except ImportError:
        return None

    found: list[tuple[str, tuple[int, int, int, int]]] = []

    def _callback(hwnd: int, _extra: Any) -> None:
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd) or ""
        if not title:
            return
        low = title.lower()
        if any(h.lower() in low for h in hints):
            rect = win32gui.GetWindowRect(hwnd)
            if rect[2] > rect[0] and rect[3] > rect[1]:
                found.append((title, rect))

    win32gui.EnumWindows(_callback, None)
    return found[0] if found else None


def capture_image(
    window_hint: str | None = None,
    fullscreen: bool = False,
    max_width: int = 1600,
) -> tuple[Image.Image, str]:
    region: dict[str, int] | None = None
    source_label = "primary_monitor"

    if not fullscreen:
        hints = (window_hint,) if window_hint else DEFAULT_WINDOW_HINTS
        match = find_window_rect(hints)
        if match is not None:
            title, (left, top, right, bottom) = match
            region = {
                "left": left,
                "top": top,
                "width": right - left,
                "height": bottom - top,
            }
            source_label = f"window:{title}"

    with mss.mss() as sct:
        target = region if region is not None else sct.monitors[1]
        raw = sct.grab(target)
        img = Image.frombytes("RGB", raw.size, raw.rgb)

    if max_width > 0 and img.width > max_width:
        ratio = max_width / float(img.width)
        img = img.resize((max_width, max(1, int(img.height * ratio))), Image.Resampling.LANCZOS)

    return img, source_label


def encode_png_data_url(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def ask_vision(
    img: Image.Image,
    prompt: str,
    *,
    base_url: str = DEFAULT_BASE_URL,
    model: str | None = None,
    system_prompt: str | None = None,
    effort: str = "low",
    max_tokens: int = 512,
    timeout: float = 120.0,
) -> dict[str, Any]:
    if not model:
        model = get_default_model_id(base_url)

    messages: list[dict[str, Any]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})

    messages.append(
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": encode_png_data_url(img)}},
            ],
        }
    )

    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.1,
        "reasoning_effort": effort,
    }

    t0 = time.perf_counter()
    resp = requests.post(
        f"{base_url.rstrip('/')}/v1/chat/completions",
        json=payload,
        timeout=timeout,
    )
    elapsed_s = time.perf_counter() - t0
    resp.raise_for_status()
    data = resp.json()
    content = data["choices"][0]["message"].get("content", "")
    return {
        "model": model,
        "elapsed_s": round(elapsed_s, 2),
        "content": content,
        "usage": data.get("usage", {}),
    }


def cmd_health(args: argparse.Namespace) -> int:
    info = get_health(args.base_url)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    ok = bool(info.get("loaded")) and bool(info.get("images"))
    return 0 if ok else 1


def cmd_capture(args: argparse.Namespace) -> int:
    img, source = capture_image(
        window_hint=args.window,
        fullscreen=args.fullscreen,
        max_width=args.max_width,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")
    print(f"[OK] Capture ({source}, {img.width}x{img.height}) -> {out}")
    return 0


def cmd_ask(args: argparse.Namespace) -> int:
    if args.capture:
        img, source = capture_image(
            window_hint=args.window,
            fullscreen=args.fullscreen,
            max_width=args.max_width,
        )
        if args.save_capture:
            out = Path(args.save_capture)
            out.parent.mkdir(parents=True, exist_ok=True)
            img.save(out, format="PNG")
            print(f"[INFO] Capture ({source}) -> {out}", file=sys.stderr)
    elif args.image:
        img = Image.open(args.image).convert("RGB")
    else:
        print("Erreur : fournir --image <fichier> ou --capture.", file=sys.stderr)
        return 2

    res = ask_vision(
        img,
        args.prompt,
        base_url=args.base_url,
        model=args.model,
        system_prompt=args.system,
        effort=args.effort,
        max_tokens=args.max_tokens,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(res["content"])
        print(f"\n[Basalt: {res['model']} | {res['elapsed_s']}s]", file=sys.stderr)
    return 0


def cmd_selftest(args: argparse.Namespace) -> int:
    info = get_health(args.base_url)
    if not (info.get("loaded") and info.get("images")):
        print(f"[FAIL] Basalt non prêt ou vision inactive : {info}", file=sys.stderr)
        return 1

    # Image synthétique lisible (bandeau bleu + texte haute visibilité)
    img = Image.new("RGB", (640, 200), (20, 30, 50))
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 620, 180], outline=(240, 200, 40), width=4)
    # Gros chiffres/lettres dessinés en bitmap agrandi pour ne dépendre d'aucune police système
    small = Image.new("RGB", (160, 50), (20, 30, 50))
    sdraw = ImageDraw.Draw(small)
    sdraw.text((12, 18), "KOTOR2 TEST 42", fill=(255, 255, 255))
    big = small.resize((600, 160), Image.Resampling.NEAREST)
    img.paste(big, (20, 20))

    res = ask_vision(
        img,
        "Read the exact text written in white in this image. Reply with ONLY that text.",
        base_url=args.base_url,
        effort="low",
        max_tokens=64,
    )
    text = (res["content"] or "").strip()
    passed = ("KOTOR" in text.upper()) and ("42" in text)
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] Model={res['model']} | Time={res['elapsed_s']}s | Reply={text!r}")
    return 0 if passed else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Harnais Basalt Vision pour nests/Test")
    p.add_argument("--base-url", default=DEFAULT_BASE_URL, help="URL du serveur Basalt")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_h = sub.add_parser("health", help="Vérifie l'état du serveur Basalt")
    sp_h.set_defaults(func=cmd_health)

    sp_s = sub.add_parser("selftest", help="Valide la vision Basalt sur une image synthétique")
    sp_s.set_defaults(func=cmd_selftest)

    sp_c = sub.add_parser("capture", help="Capture la fenêtre KotOR 2 ou l'écran principal")
    sp_c.add_argument("--out", required=True, help="Chemin PNG de sortie")
    sp_c.add_argument("--window", default=None, help="Sous-chaîne du titre de fenêtre")
    sp_c.add_argument("--fullscreen", action="store_true", help="Forcer la capture de l'écran principal")
    sp_c.add_argument("--max-width", type=int, default=1600, help="Largeur max après redimensionnement")
    sp_c.set_defaults(func=cmd_capture)

    sp_a = sub.add_parser("ask", help="Interroge Mistral 5 Nano Vision sur une image ou capture")
    sp_a.add_argument("--image", default=None, help="Chemin d'une image existante")
    sp_a.add_argument("--capture", action="store_true", help="Capturer l'écran/fenêtre avant l'envoi")
    sp_a.add_argument("--save-capture", default=None, help="Sauvegarder la capture live dans ce PNG")
    sp_a.add_argument("--window", default=None, help="Sous-chaîne du titre de fenêtre (avec --capture)")
    sp_a.add_argument("--fullscreen", action="store_true", help="Capturer l'écran principal (avec --capture)")
    sp_a.add_argument("--max-width", type=int, default=1600, help="Largeur max (avec --capture)")
    sp_a.add_argument("--prompt", required=True, help="Question ou consigne de vérification")
    sp_a.add_argument("--system", default=None, help="Prompt système optionnel")
    sp_a.add_argument("--model", default=None, help="ID modèle explicite (auto-détecté par défaut)")
    sp_a.add_argument("--effort", choices=("low", "high", "max"), default="low", help="Effort de raisonnement")
    sp_a.add_argument("--max-tokens", type=int, default=512, help="Nombre max de tokens en sortie")
    sp_a.add_argument("--json", action="store_true", help="Sortie JSON complète")
    sp_a.set_defaults(func=cmd_ask)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
