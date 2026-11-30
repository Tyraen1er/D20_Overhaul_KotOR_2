"""Mesure au pixel près, sur une capture Steam, du mini-journal HUD (patch `combat_log_hud`).

Détecte le cadre rouge (`+0x71e4`), les lignes de texte et calcule pas de ligne, vide en haut et
débordement en bas. Sert à recalibrer les constantes de `combat_log_patches.HUD_*` quand la
résolution ou la police change (valeurs de référence dans `../documentation/odyssey_text_layout.md`).

Usage :
    python measure_hud.py <capture.jpg> [...]

Dépendance hors stdlib : `pillow` (ou dossier `K2_PYLIBS` issu de `pip install --target`).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Optional, Tuple

if os.environ.get("K2_PYLIBS"):
    sys.path.insert(0, os.environ["K2_PYLIBS"])

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    print(f"Dépendance manquante : {exc}. Installer `pillow` (pip) ou définir K2_PYLIBS.", file=sys.stderr)
    raise SystemExit(2)

# Zone de recherche du cadre : sous la minimap, à gauche (fractions de la capture)
FRAME_ZONE = (0.0, 300 / 1600, 900 / 2560, 900 / 1600)


def is_red(p: Tuple[int, int, int]) -> bool:
    r, g, b = p
    return r > 170 and g < 110 and b < 110 and r - max(g, b) > 90


def is_text(p: Tuple[int, int, int]) -> bool:
    r, g, b = p
    return min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 70


def bbox(px, x0: int, y0: int, x1: int, y1: int, pred) -> Optional[Tuple[int, int, int, int]]:
    xs, ys = [], []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if pred(px[x, y]):
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def text_bands(px, x0: int, x1: int, y0: int, y1: int) -> List[Tuple[int, int]]:
    rows = [sum(1 for x in range(x0, x1) if is_text(px[x, y])) for y in range(y0, y1)]
    bands: List[Tuple[int, int]] = []
    start: Optional[int] = None
    last = gap = 0
    for i, c in enumerate(rows):
        y = y0 + i
        if c >= 3:
            if start is None:
                start = y
            gap, last = 0, y
        elif start is not None:
            gap += 1
            if gap > 2:
                bands.append((start, last))
                start = None
    if start is not None:
        bands.append((start, last))
    merged: List[Tuple[int, int]] = []
    for b in bands:
        if merged and b[0] - merged[-1][1] <= 3:
            merged[-1] = (merged[-1][0], b[1])
        else:
            merged.append(b)
    return merged


def analyze(path: Path) -> None:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    print(f"\n=== {path.name}  {w}x{h} ===")
    fx0, fy0 = int(FRAME_ZONE[0] * w), int(FRAME_ZONE[1] * h)
    fx1, fy1 = int(FRAME_ZONE[2] * w), int(FRAME_ZONE[3] * h)
    fb = bbox(px, fx0, fy0, fx1, fy1, is_red)
    if not fb:
        print("cadre rouge : NON TROUVÉ (HUD masqué ou fondu ?)")
        return
    cx = (fb[0] + fb[2]) // 2
    thick_top = 0
    y = fb[1]
    while y <= fb[3] and is_red(px[cx, y]):
        thick_top += 1
        y += 1
    thick_bot = 0
    y = fb[3]
    while y >= fb[1] and is_red(px[cx, y]):
        thick_bot += 1
        y -= 1
    inner_top, inner_bot = fb[1] + thick_top, fb[3] - thick_bot
    print(f"cadre (rouge)  : x {fb[0]}..{fb[2]}  y {fb[1]}..{fb[3]}  ({fb[2] - fb[0] + 1} x {fb[3] - fb[1] + 1})")
    print(f"bordure        : haut {thick_top} px, bas {thick_bot} px -> intérieur y {inner_top}..{inner_bot} (h={inner_bot - inner_top + 1})")
    bands = text_bands(px, fb[0], fb[2] + 40, fb[1], min(h - 1, fb[3] + 80))
    if not bands:
        print("texte : NON TROUVÉ")
        return
    for i, (a, b) in enumerate(bands, 1):
        print(f"   L{i:2d}: y {a}..{b}  (h={b - a + 1})")
    pitches = [bands[i + 1][0] - bands[i][0] for i in range(len(bands) - 1)]
    t_top, t_bot = bands[0][0], bands[-1][1]
    print(f"pas de ligne   : {pitches}" + (f"  (moyen {(t_bot - t_top - 12) / max(1, len(bands) - 1):.2f})" if len(bands) > 1 else ""))
    print(f"vide en haut   : {t_top - inner_top} px   (attendu ≈ 13 px : bordure + 15 px d'échelle texte)")
    print(f"débord. en bas : {t_bot - inner_bot} px   (attendu ≤ -10 px)")
    print(f"hauteur cadre  : {fb[3] - fb[1] + 1} px   (modèle 24·N + 16 = {24 * len(bands) + 16} pour N={len(bands)})")


def main(argv: List[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    for a in argv:
        analyze(Path(a))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
