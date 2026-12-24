"""Sectorisation de carte & planificateur de déplacements Odyssey pour nests/Test.

Double usage sans duplication :
  1. Extraction hors-jeu (via `.venv\\Scripts\\python.exe`, avec `pykotor`) :
     lit `.are` + `.git` + `Module.ifo` d'une sauvegarde (`000099 - TEST_AUTO` ou
     sauvegardes de référence en lecture seule), calcule la bijection affine exacte
     `Monde (X, Y) <-> Carte 2D (U, V)` pour les 4 valeurs de `NorthAxis` (0..3),
     sectorise la zone (`A1..X12`), recense tous les Points d'Intérêt (salles `mn_*`,
     établis/terminaux, portes, transitions, ennemis/PNJ, waypoints) et sauvegarde
     le tout dans `%TEMP%\\kotor2_area_map.json`.

  2. Exploitation temps réel (via le Python système `python`, stdlib + `PIL` optionnel) :
     charge `%TEMP%\\kotor2_area_map.json`, calibre optionnellement une grille fine
     des couloirs praticables depuis une capture `1024x768` de l'écran Carte (`M`),
     calcule des itinéraires multi-waypoints (A* sur grille Carte ou graphe de
     waypoints `.git`), et produit un briefing tactique compact (secteurs + azimuts
     relatifs DEVANT/GAUCHE/DROITE/DERRIÈRE + mini-carte ASCII) pour Mistral 5 Nano.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import tempfile
from pathlib import Path
from typing import Any

DEFAULT_MAP_JSON = Path(tempfile.gettempdir()) / "kotor2_area_map.json"
CLOUDSAVES_DIR = Path(
    r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\cloudsaves\50430446"
)
PRESETS: dict[str, str] = {
    "avant-combat": "000007 - Game6",
    "etabli": "000008 - Game7",
    "test_auto": "000099 - TEST_AUTO",
}

# Factions standards Odyssey / KotOR 2 : 1 = Hostile1, 3 = Hostile2
HOSTILE_FACTIONS = {1, 3}

WORKBENCH_KEYWORDS = ("workbench", "etabli", "upg", "medben", "lab")
TERMINAL_KEYWORDS = ("sec", "term", "comp", "console", "panel", "droid")


def col_to_letters(col: int) -> str:
    """Convertit un index de colonne 0-based en lettres A..Z, AA..AZ."""
    c = max(0, int(col))
    out = ""
    while True:
        out = chr(ord("A") + (c % 26)) + out
        c = c // 26 - 1
        if c < 0:
            break
    return out


def letters_to_col(letters: str) -> int:
    val = 0
    for ch in letters.strip().upper():
        if not ("A" <= ch <= "Z"):
            raise ValueError(f"Lettre de secteur invalide: {letters!r}")
        val = val * 26 + (ord(ch) - ord("A") + 1)
    return val - 1


def parse_sector_code(code: str) -> tuple[int, int]:
    s = code.strip().upper()
    i = 0
    while i < len(s) and "A" <= s[i] <= "Z":
        i += 1
    if i == 0 or i == len(s) or not s[i:].isdigit():
        raise ValueError(f"Code secteur invalide (attendu ex. 'G5') : {code!r}")
    return letters_to_col(s[:i]), int(s[i:]) - 1


def format_sector_code(col: int, row: int) -> str:
    return f"{col_to_letters(col)}{int(row) + 1}"


def _safe_div(num: float, den: float, fallback: float = 1.0) -> float:
    return num / den if abs(den) > 1e-7 else fallback


class AreaSectorMap:
    """Modèle géométrique et topologique d'une zone KotOR 2 sectorisée."""

    def __init__(self, data: dict[str, Any]) -> None:
        self.data = data
        self.module: str = str(data.get("module", ""))
        self.area_name: str = str(data.get("area_name", ""))
        self.grid_cols: int = max(4, int(data.get("grid_cols", 18)))
        self.grid_rows: int = max(4, int(data.get("grid_rows", 9)))
        self.map_calib: dict[str, float] = dict(data.get("map_calib", {}))
        self.pois: list[dict[str, Any]] = list(data.get("pois", []))
        self.waypoints: list[dict[str, Any]] = list(data.get("waypoints", []))
        self.pc_initial: dict[str, Any] = dict(data.get("pc", {}))
        # Grille fine optionnelle issue d'une capture de la carte 2D (0=mur/vide, 1=couloir)
        self.fine_grid: dict[str, Any] | None = data.get("fine_grid")

    @classmethod
    def load(cls, path: Path = DEFAULT_MAP_JSON) -> "AreaSectorMap":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def save(self, path: Path = DEFAULT_MAP_JSON) -> Path:
        self.data["fine_grid"] = self.fine_grid
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    # --- Projections Monde (X, Y) <-> Carte UV [0..1] <-> Secteurs ---

    def world_to_uv(self, wx: float, wy: float) -> tuple[float, float]:
        mc = self.map_calib
        na = int(mc.get("north_axis", 0))
        w1x, w1y = float(mc["world_pt1_x"]), float(mc["world_pt1_y"])
        w2x, w2y = float(mc["world_pt2_x"]), float(mc["world_pt2_y"])
        m1x, m1y = float(mc["map_pt1_x"]), float(mc["map_pt1_y"])
        m2x, m2y = float(mc["map_pt2_x"]), float(mc["map_pt2_y"])

        if na in (0, 1):
            u = m1x + (wx - w1x) * _safe_div(m2x - m1x, w2x - w1x)
            v = m1y + (wy - w1y) * _safe_div(m2y - m1y, w2y - w1y)
        else:
            # NorthAxis 2 ou 3 : carte pivotée de 90° (U suit WorldY, V suit WorldX)
            u = m1x + (wy - w1y) * _safe_div(m2x - m1x, w2y - w1y)
            v = m1y + (wx - w1x) * _safe_div(m2y - m1y, w2x - w1x)
        return u, v

    def uv_to_world(self, u: float, v: float) -> tuple[float, float]:
        mc = self.map_calib
        na = int(mc.get("north_axis", 0))
        w1x, w1y = float(mc["world_pt1_x"]), float(mc["world_pt1_y"])
        w2x, w2y = float(mc["world_pt2_x"]), float(mc["world_pt2_y"])
        m1x, m1y = float(mc["map_pt1_x"]), float(mc["map_pt1_y"])
        m2x, m2y = float(mc["map_pt2_x"]), float(mc["map_pt2_y"])

        if na in (0, 1):
            wx = w1x + (u - m1x) * _safe_div(w2x - w1x, m2x - m1x)
            wy = w1y + (v - m1y) * _safe_div(w2y - w1y, m2y - m1y)
        else:
            wy = w1y + (u - m1x) * _safe_div(w2y - w1y, m2x - m1x)
            wx = w1x + (v - m1y) * _safe_div(w2x - w1x, m2y - m1y)
        return wx, wy

    def world_to_sector_rc(self, wx: float, wy: float) -> tuple[int, int]:
        u, v = self.world_to_uv(wx, wy)
        col = min(self.grid_cols - 1, max(0, int(u * self.grid_cols)))
        row = min(self.grid_rows - 1, max(0, int(v * self.grid_rows)))
        return col, row

    def world_to_sector(self, wx: float, wy: float) -> str:
        c, r = self.world_to_sector_rc(wx, wy)
        return format_sector_code(c, r)

    def sector_center_world(self, sector_code: str) -> tuple[float, float]:
        col, row = parse_sector_code(sector_code)
        col = min(self.grid_cols - 1, max(0, col))
        row = min(self.grid_rows - 1, max(0, row))
        u = (col + 0.5) / float(self.grid_cols)
        v = (row + 0.5) / float(self.grid_rows)
        return self.uv_to_world(u, v)

    # --- Résolution d'une cible (secteur, tag, mot-clé ou coordonnées) ---

    def resolve_target(
        self,
        target: str | None = None,
        *,
        x: float | None = None,
        y: float | None = None,
        from_xy: tuple[float, float] | None = None,
    ) -> dict[str, Any]:
        if x is not None and y is not None:
            wx, wy = float(x), float(y)
            return {
                "label": f"({wx:.1f}, {wy:.1f})",
                "kind": "coords",
                "x": wx,
                "y": wy,
                "sector": self.world_to_sector(wx, wy),
            }

        if not target:
            raise ValueError("Cible de navigation manquante (fournir target ou x/y).")

        q = target.strip()
        # 1. Code secteur explicite (ex. "G5", "K3")
        try:
            col, row = parse_sector_code(q)
            if 0 <= col < self.grid_cols and 0 <= row < self.grid_rows:
                # Préférer un waypoint/POI existant dans ce secteur pour tomber pile sur le walkmesh
                sec_code = format_sector_code(col, row)
                in_sec = [
                    p for p in (self.pois + self.waypoints) if p.get("sector") == sec_code
                ]
                if in_sec:
                    cx, cy = self.sector_center_world(sec_code)
                    best = min(in_sec, key=lambda p: math.hypot(p["x"] - cx, p["y"] - cy))
                    return {
                        "label": f"Secteur {sec_code} ({best.get('tag') or 'wp'})",
                        "kind": "sector",
                        "x": float(best["x"]),
                        "y": float(best["y"]),
                        "sector": sec_code,
                    }
                wx, wy = self.sector_center_world(sec_code)
                return {
                    "label": f"Secteur {sec_code}",
                    "kind": "sector",
                    "x": wx,
                    "y": wy,
                    "sector": sec_code,
                }
        except ValueError:
            pass

        # 2. Recherche par tag / label / catégorie parmi les POI et waypoints
        ql = q.lower()
        aliases: dict[str, tuple[str, ...]] = {
            "etabli": ("workbench",),
            "workbench": ("workbench",),
            "ennemi": ("enemy",),
            "enemy": ("enemy",),
            "hostile": ("enemy",),
            "porte": ("door",),
            "door": ("door",),
            "terminal": ("terminal",),
            "console": ("terminal",),
            "sortie": ("transition", "door"),
            "exit": ("transition", "door"),
        }
        wanted_kinds = aliases.get(ql)

        candidates: list[dict[str, Any]] = []
        for p in self.pois + self.waypoints:
            tag = str(p.get("tag", "")).lower()
            name = str(p.get("name", "")).lower()
            kind = str(p.get("kind", "")).lower()
            if wanted_kinds and kind in wanted_kinds:
                candidates.append(p)
            elif ql == tag or ql == name:
                candidates.append(p)
            elif ql in tag or (name and ql in name):
                candidates.append(p)

        if not candidates:
            raise ValueError(
                f"Cible {target!r} introuvable dans la carte {self.module}. "
                f"Exemples disponibles : {[p.get('tag') for p in self.pois[:10]]}"
            )

        if from_xy is not None:
            fx, fy = from_xy
            # Exclure un point situé exactement à <0.3m si d'autres candidats existent
            far = [c for c in candidates if math.hypot(c["x"] - fx, c["y"] - fy) > 0.4]
            pool = far if far else candidates
            chosen = min(pool, key=lambda c: math.hypot(c["x"] - fx, c["y"] - fy))
        else:
            chosen = candidates[0]

        return {
            "label": f"{chosen.get('tag') or chosen.get('name')} [{chosen.get('sector')}]",
            "kind": str(chosen.get("kind", "poi")),
            "tag": str(chosen.get("tag", "")),
            "x": float(chosen["x"]),
            "y": float(chosen["y"]),
            "sector": str(chosen.get("sector", "")),
        }

    # --- Calibration visuelle optionnelle depuis une capture 1024x768 de l'écran Carte (M) ---

    def calibrate_from_map_image(
        self,
        image_path: Path,
        *,
        fine_cols: int = 96,
        fine_rows: int = 48,
        viewport_box_1024: tuple[int, int, int, int] = (118, 134, 906, 530),
    ) -> dict[str, Any]:
        """Extrait une grille d'occupation praticable depuis une capture de l'écran Carte (`M`).

        Dans KotOR 2 en `1024x768`, le cadre de la carte occupe la zone centrale au-dessus
        des boutons. Les zones praticables explorées sont peintes en bleu/cyan sombre à clair,
        tandis que le vide hors-walkmesh est noir quasi pur (`R+G+B < 28`).
        """
        from PIL import Image

        img = Image.open(image_path).convert("RGB")
        sx = img.width / 1024.0
        sy = img.height / 768.0
        left, top, right, bottom = (
            int(round(viewport_box_1024[0] * sx)),
            int(round(viewport_box_1024[1] * sy)),
            int(round(viewport_box_1024[2] * sx)),
            int(round(viewport_box_1024[3] * sy)),
        )
        crop = img.crop((left, top, right, bottom)).resize((fine_cols, fine_rows))
        px = crop.load()

        raw_grid: list[list[int]] = [[0] * fine_cols for _ in range(fine_rows)]
        walkable_count = 0
        for r in range(fine_rows):
            for c in range(fine_cols):
                red, green, blue = px[c, r]
                # Couloirs/salles KotOR 2 : dominante bleue/cyan non noire, hors bordures blanches saturées
                is_floor = (blue >= 24 and (green + blue) >= 38) or (red + green + blue >= 55)
                if is_floor:
                    raw_grid[r][c] = 1
                    walkable_count += 1

        # Légère érosion d'1 demi-cellule pour préférer le centre des couloirs quand possible
        center_cost: list[list[float]] = [[1.0] * fine_cols for _ in range(fine_rows)]
        for r in range(fine_rows):
            for c in range(fine_cols):
                if raw_grid[r][c] == 0:
                    continue
                near_wall = False
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if not (0 <= nr < fine_rows and 0 <= nc < fine_cols) or raw_grid[nr][nc] == 0:
                            near_wall = True
                            break
                if near_wall:
                    center_cost[r][c] = 2.4

        self.fine_grid = {
            "cols": fine_cols,
            "rows": fine_rows,
            "cells": raw_grid,
            "weights": center_cost,
            "walkable_ratio": round(walkable_count / float(max(1, fine_cols * fine_rows)), 3),
        }
        return self.fine_grid

    # --- Planification d'itinéraire multi-waypoints (A* grille + graphe `.git`) ---

    def _plan_on_fine_grid(
        self, start_xy: tuple[float, float], goal_xy: tuple[float, float]
    ) -> list[tuple[float, float]] | None:
        if not self.fine_grid:
            return None
        cols = int(self.fine_grid["cols"])
        rows = int(self.fine_grid["rows"])
        cells = self.fine_grid["cells"]
        weights = self.fine_grid.get("weights") or [[1.0] * cols for _ in range(rows)]

        su, sv = self.world_to_uv(*start_xy)
        gu, gv = self.world_to_uv(*goal_xy)
        sc, sr = min(cols - 1, max(0, int(su * cols))), min(rows - 1, max(0, int(sv * rows)))
        gc, gr = min(cols - 1, max(0, int(gu * cols))), min(rows - 1, max(0, int(gv * rows)))

        def _nearest_open(c0: int, r0: int) -> tuple[int, int] | None:
            if cells[r0][c0] == 1:
                return (c0, r0)
            for rad in range(1, 8):
                for dr in range(-rad, rad + 1):
                    for dc in range(-rad, rad + 1):
                        nc, nr = c0 + dc, r0 + dr
                        if 0 <= nc < cols and 0 <= nr < rows and cells[nr][nc] == 1:
                            return (nc, nr)
            return None

        s_node = _nearest_open(sc, sr)
        g_node = _nearest_open(gc, gr)
        if s_node is None or g_node is None:
            return None

        pq: list[tuple[float, float, tuple[int, int]]] = [(0.0, 0.0, s_node)]
        came_from: dict[tuple[int, int], tuple[int, int]] = {}
        g_score: dict[tuple[int, int], float] = {s_node: 0.0}

        neighbors = [
            (-1, 0, 1.0),
            (1, 0, 1.0),
            (0, -1, 1.0),
            (0, 1, 1.0),
            (-1, -1, 1.414),
            (1, -1, 1.414),
            (-1, 1, 1.414),
            (1, 1, 1.414),
        ]

        while pq:
            _, cost_so_far, cur = heapq.heappop(pq)
            if cur == g_node:
                break
            if cost_so_far > g_score.get(cur, 1e18):
                continue
            cc, cr = cur
            for dc, dr, step_len in neighbors:
                nc, nr = cc + dc, cr + dr
                if not (0 <= nc < cols and 0 <= nr < rows) or cells[nr][nc] == 0:
                    continue
                new_g = cost_so_far + step_len * float(weights[nr][nc])
                nxt = (nc, nr)
                if new_g < g_score.get(nxt, 1e18):
                    g_score[nxt] = new_g
                    came_from[nxt] = cur
                    h = math.hypot(nc - g_node[0], nr - g_node[1])
                    heapq.heappush(pq, (new_g + h, new_g, nxt))

        if g_node != s_node and g_node not in came_from:
            return None

        chain: list[tuple[int, int]] = [g_node]
        cur = g_node
        while cur in came_from:
            cur = came_from[cur]
            chain.append(cur)
        chain.reverse()

        # Décimer la chaîne tous les ~3 pas pour obtenir des waypoints fluides
        pts_world: list[tuple[float, float]] = []
        for idx, (cc, cr) in enumerate(chain):
            if idx == 0:
                continue
            if idx == len(chain) - 1 or idx % 3 == 0:
                wx, wy = self.uv_to_world((cc + 0.5) / cols, (cr + 0.5) / rows)
                pts_world.append((round(wx, 2), round(wy, 2)))
        if not pts_world or math.hypot(pts_world[-1][0] - goal_xy[0], pts_world[-1][1] - goal_xy[1]) > 1.2:
            pts_world.append((round(goal_xy[0], 2), round(goal_xy[1], 2)))
        return pts_world

    def _plan_on_waypoint_graph(
        self, start_xy: tuple[float, float], goal_xy: tuple[float, float]
    ) -> list[tuple[float, float]]:
        """Planifie un chemin via les waypoints/portes/POI posés par les level designers sur le walkmesh."""
        direct_dist = math.hypot(goal_xy[0] - start_xy[0], goal_xy[1] - start_xy[1])
        if direct_dist <= 9.0:
            return [(round(goal_xy[0], 2), round(goal_xy[1], 2))]

        nodes: list[tuple[float, float]] = [start_xy]
        for p in self.waypoints + self.pois:
            kind = p.get("kind")
            if kind == "door" and p.get("locked"):
                # Une porte verrouillée est un obstacle, pas un jalon de transit libre
                continue
            if kind in ("waypoint", "map_note", "door", "workbench", "terminal", "transition"):
                nodes.append((float(p["x"]), float(p["y"])))
        nodes.append(goal_xy)

        n = len(nodes)
        start_idx, goal_idx = 0, n - 1
        max_edge_m = 18.0

        # Dijkstra avec pénalité quadratique douce sur les longs sauts afin de suivre les couloirs jalonnés
        pq: list[tuple[float, int]] = [(0.0, start_idx)]
        dist_cost: dict[int, float] = {start_idx: 0.0}
        parent: dict[int, int] = {}

        while pq:
            cost_u, u = heapq.heappop(pq)
            if u == goal_idx:
                break
            if cost_u > dist_cost.get(u, 1e18):
                continue
            ux, uy = nodes[u]
            for v in range(n):
                if v == u:
                    continue
                d = math.hypot(nodes[v][0] - ux, nodes[v][1] - uy)
                if d > max_edge_m:
                    continue
                # Favorise les sauts de 4 à 12 m entre jalons plutôt qu'un raccourci à travers un mur
                edge_cost = d * (1.0 + 0.03 * d)
                nc = cost_u + edge_cost
                if nc < dist_cost.get(v, 1e18):
                    dist_cost[v] = nc
                    parent[v] = u
                    heapq.heappush(pq, (nc, v))

        if goal_idx not in parent:
            return [(round(goal_xy[0], 2), round(goal_xy[1], 2))]

        idx_chain: list[int] = [goal_idx]
        cur = goal_idx
        while cur in parent:
            cur = parent[cur]
            idx_chain.append(cur)
        idx_chain.reverse()

        waypoints_out: list[tuple[float, float]] = []
        for idx in idx_chain[1:]:
            wx, wy = nodes[idx]
            if not waypoints_out or math.hypot(wx - waypoints_out[-1][0], wy - waypoints_out[-1][1]) >= 2.0:
                waypoints_out.append((round(wx, 2), round(wy, 2)))
        return waypoints_out or [(round(goal_xy[0], 2), round(goal_xy[1], 2))]

    def plan_path(
        self, start_xy: tuple[float, float], goal_xy: tuple[float, float]
    ) -> list[tuple[float, float]]:
        fine = self._plan_on_fine_grid(start_xy, goal_xy)
        if fine:
            return fine
        return self._plan_on_waypoint_graph(start_xy, goal_xy)

    # --- Briefing tactique ultra-compact pour Mistral 5 Nano ---

    def format_llm_briefing(
        self,
        *,
        px: float | None = None,
        py: float | None = None,
        ox: float | None = None,
        oy: float | None = None,
        max_pois: int = 8,
    ) -> str:
        if px is None or py is None:
            px = float(self.pc_initial.get("x", 0.0))
            py = float(self.pc_initial.get("y", 0.0))
        if ox is None or oy is None:
            ox = float(self.pc_initial.get("ox", 1.0))
            oy = float(self.pc_initial.get("oy", 0.0))

        p_col, p_row = self.world_to_sector_rc(px, py)
        p_sec = format_sector_code(p_col, p_row)
        yaw_rad = math.atan2(oy, ox)

        lines: list[str] = [
            f"CARTE SECTORISÉE ({self.module} — {self.area_name or 'Zone'}, grille {self.grid_cols}x{self.grid_rows}) :",
            f"  PJ : secteur {p_sec} (x={px:.1f}, y={py:.1f}, cap={math.degrees(yaw_rad):+.0f}°)",
        ]

        # Trier les POI pertinents par distance au PJ (en regroupant les ennemis d'un même secteur)
        grouped: list[dict[str, Any]] = []
        enemy_by_sec: dict[str, dict[str, Any]] = {}
        for p in self.pois:
            if p.get("kind") == "enemy":
                sec = str(p.get("sector", ""))
                if sec not in enemy_by_sec:
                    enemy_by_sec[sec] = {**p, "count": 1}
                else:
                    enemy_by_sec[sec]["count"] += 1
            else:
                grouped.append(p)
        grouped.extend(enemy_by_sec.values())

        enriched: list[tuple[float, str]] = []
        for p in grouped:
            dx = float(p["x"]) - px
            dy = float(p["y"]) - py
            dist = math.hypot(dx, dy)
            target_ang = math.atan2(dy, dx)
            # Angle signé relatif au regard du PJ (+ = à gauche / sens trigonométrique, - = à droite)
            rel_deg = math.degrees((target_ang - yaw_rad + math.pi) % (2 * math.pi) - math.pi)
            if abs(rel_deg) <= 25:
                rel_dir = "DEVANT"
            elif 25 < rel_deg <= 115:
                rel_dir = f"GAUCHE (+{rel_deg:.0f}°)"
            elif -115 <= rel_deg < -25:
                rel_dir = f"DROITE ({rel_deg:.0f}°)"
            else:
                rel_dir = f"DERRIÈRE ({rel_deg:+.0f}°)"

            tag = str(p.get("tag") or p.get("name") or "poi")
            cnt = int(p.get("count", 1))
            cnt_s = f" x{cnt}" if cnt > 1 else ""
            extra = ""
            if p.get("kind") == "door" and p.get("locked"):
                extra = " [verrouillée]"
            elif p.get("kind") == "transition" and p.get("linked_to_module"):
                extra = f" [->{p['linked_to_module']}]"
            enriched.append(
                (
                    dist,
                    f"  • [{p.get('sector')}] {p.get('kind')}:{tag}{cnt_s}{extra} — {dist:.1f}m ({rel_dir})",
                )
            )

        enriched.sort(key=lambda pair: pair[0])
        if enriched:
            lines.append("  POI PROCHES (utilisables via action 'navigate' avec target='<tag>' ou '<secteur>') :")
            for _, desc in enriched[:max_pois]:
                lines.append(desc)

        # Mini-carte ASCII locale (fenêtre 11x7 autour du PJ)
        half_c, half_r = 5, 3
        c0 = max(0, min(self.grid_cols - 11, p_col - half_c))
        c1 = min(self.grid_cols, c0 + 11)
        r0 = max(0, min(self.grid_rows - 7, p_row - half_r))
        r1 = min(self.grid_rows, r0 + 7)

        symbols: dict[tuple[int, int], str] = {}
        priority = {"waypoint": 1, "map_note": 2, "container": 2, "transition": 3, "door": 4, "terminal": 5, "workbench": 6, "enemy": 7}
        glyph = {"waypoint": "·", "map_note": "*", "container": "c", "transition": ">", "door": "D", "terminal": "T", "workbench": "W", "enemy": "E"}

        for w in self.waypoints:
            wc, wr = self.world_to_sector_rc(float(w["x"]), float(w["y"]))
            symbols[(wc, wr)] = "·"
        for p in self.pois:
            pc_, pr_ = self.world_to_sector_rc(float(p["x"]), float(p["y"]))
            k = str(p.get("kind", "waypoint"))
            old = symbols.get((pc_, pr_), ".")
            old_pri = next((priority[ kk ] for kk, gg in glyph.items() if gg == old), 0)
            if priority.get(k, 1) >= old_pri:
                symbols[(pc_, pr_)] = glyph.get(k, "*")
        symbols[(p_col, p_row)] = "@"

        header_cols = " ".join(f"{col_to_letters(c):>2s}" for c in range(c0, c1))
        lines.append(f"  GRILLE (@=PJ, E=ennemi, W=établi, T=terminal, D=porte, *=salle, ·=couloir) :")
        lines.append(f"      {header_cols}")
        for r in range(r0, r1):
            row_cells = "  ".join(symbols.get((c, r), " ") for c in range(c0, c1))
            lines.append(f"  {r + 1:>2d}   {row_cells}")

        return "\n".join(lines)


# --- Extraction GFF/ERF depuis une sauvegarde (exécuter avec .venv\Scripts\python.exe) ---

def _extract_locstring_simple(struct: Any, field: str) -> str:
    if not struct.exists(field):
        return ""
    loc = struct.get_locstring(field)
    if loc is None:
        return ""
    if hasattr(loc, "values"):
        for val in loc.values():
            if isinstance(val, str) and val.strip():
                return val.strip()
    return ""


def extract_area_map_from_save(
    save_dir: Path,
    *,
    module_override: str | None = None,
    out_json: Path | None = DEFAULT_MAP_JSON,
) -> AreaSectorMap:
    """Extrait la carte sectorisée complète du module actif d'une sauvegarde KotOR 2."""
    from pykotor.resource.formats.erf import read_erf
    from pykotor.resource.formats.gff import read_gff

    nfo = read_gff(save_dir / "savenfo.res").root
    area_name = str(nfo.acquire("AREANAME", ""))
    last_module = (module_override or str(nfo.acquire("LASTMODULE", ""))).strip()
    if not last_module:
        raise RuntimeError(f"LASTMODULE vide dans {save_dir / 'savenfo.res'}")

    sav = read_erf(save_dir / "SAVEGAME.sav")
    mod_res = next(
        (
            r
            for r in sav
            if str(r.resref).lower() == last_module.lower() and r.restype.extension == "sav"
        ),
        None,
    )
    if mod_res is None:
        raise FileNotFoundError(f"Module {last_module!r} absent de {save_dir / 'SAVEGAME.sav'}")

    mod_erf = read_erf(mod_res.data)
    are_root = read_gff(next(r.data for r in mod_erf if r.restype.extension == "are")).root
    git_root = read_gff(next(r.data for r in mod_erf if r.restype.extension == "git")).root
    ifo_root = read_gff(next(r.data for r in mod_erf if r.restype.extension == "ifo")).root

    mp = are_root.get_struct("Map")
    am = git_root.get_struct("AreaMap") if git_root.exists("AreaMap") else None

    grid_cols = int(am.acquire("AreaMapResX", mp.acquire("MapResX", 18))) if am else int(mp.acquire("MapResX", 18))
    grid_rows = int(am.acquire("AreaMapResY", max(6, grid_cols // 2))) if am else max(6, grid_cols // 2)

    map_calib = {
        "north_axis": int(mp.acquire("NorthAxis", 0)),
        "world_pt1_x": float(mp.acquire("WorldPt1X", 0.0)),
        "world_pt1_y": float(mp.acquire("WorldPt1Y", 0.0)),
        "world_pt2_x": float(mp.acquire("WorldPt2X", 100.0)),
        "world_pt2_y": float(mp.acquire("WorldPt2Y", 100.0)),
        "map_pt1_x": float(mp.acquire("MapPt1X", 0.0)),
        "map_pt1_y": float(mp.acquire("MapPt1Y", 0.0)),
        "map_pt2_x": float(mp.acquire("MapPt2X", 1.0)),
        "map_pt2_y": float(mp.acquire("MapPt2Y", 1.0)),
        "map_zoom": int(mp.acquire("MapZoom", 1)),
    }

    pc_info: dict[str, Any] = {"x": 0.0, "y": 0.0, "z": 0.0, "ox": 1.0, "oy": 0.0}
    if ifo_root.exists("Mod_PlayerList"):
        plist = ifo_root.get_list("Mod_PlayerList")
        if plist and len(plist) > 0:
            pc = plist[0]
            pc_info = {
                "x": round(float(pc.acquire("XPosition", 0.0)), 3),
                "y": round(float(pc.acquire("YPosition", 0.0)), 3),
                "z": round(float(pc.acquire("ZPosition", 0.0)), 3),
                "ox": round(float(pc.acquire("XOrientation", 1.0)), 4),
                "oy": round(float(pc.acquire("YOrientation", 0.0)), 4),
            }

    temp_map = AreaSectorMap(
        {
            "module": last_module.lower(),
            "area_name": area_name,
            "grid_cols": grid_cols,
            "grid_rows": grid_rows,
            "map_calib": map_calib,
            "pc": pc_info,
            "pois": [],
            "waypoints": [],
        }
    )
    pc_info["sector"] = temp_map.world_to_sector(pc_info["x"], pc_info["y"])
    temp_map.pc_initial["sector"] = pc_info["sector"]

    pois: list[dict[str, Any]] = []
    waypoints: list[dict[str, Any]] = []

    # 1. Waypoints & MapNotes
    if git_root.exists("WaypointList"):
        for w in git_root.get_list("WaypointList"):
            wx = round(float(w.acquire("XPosition", 0.0)), 2)
            wy = round(float(w.acquire("YPosition", 0.0)), 2)
            tag = str(w.acquire("Tag", "")).strip()
            note_on = bool(w.acquire("MapNoteEnabled", 0)) or tag.lower().startswith("mn_")
            note_txt = _extract_locstring_simple(w, "MapNote")
            sec = temp_map.world_to_sector(wx, wy)
            if note_on:
                pois.append(
                    {
                        "kind": "map_note",
                        "tag": tag,
                        "name": note_txt or tag,
                        "x": wx,
                        "y": wy,
                        "sector": sec,
                    }
                )
            waypoints.append({"kind": "waypoint", "tag": tag, "x": wx, "y": wy, "sector": sec})

    # 2. Portes
    if git_root.exists("Door List"):
        for d in git_root.get_list("Door List"):
            dx = round(float(d.acquire("X", 0.0)), 2)
            dy = round(float(d.acquire("Y", 0.0)), 2)
            tag = str(d.acquire("Tag", "")).strip()
            locked = bool(d.acquire("Locked", 0))
            linked_mod = str(d.acquire("LinkedToModule", "")).strip()
            pois.append(
                {
                    "kind": "door",
                    "tag": tag,
                    "x": dx,
                    "y": dy,
                    "locked": locked,
                    "linked_to_module": linked_mod,
                    "sector": temp_map.world_to_sector(dx, dy),
                }
            )

    # 3. Placeables (établis, terminaux, conteneurs utilisables)
    if git_root.exists("Placeable List"):
        for p in git_root.get_list("Placeable List"):
            px_ = round(float(p.acquire("X", 0.0)), 2)
            py_ = round(float(p.acquire("Y", 0.0)), 2)
            tag = str(p.acquire("Tag", "")).strip()
            resref = str(p.acquire("TemplateResRef", "")).strip()
            useable = bool(p.acquire("Useable", 0))
            has_inv = bool(p.acquire("HasInventory", 0))
            key_str = f"{tag} {resref}".lower()
            if any(k in key_str for k in WORKBENCH_KEYWORDS):
                kind = "workbench"
            elif any(k in key_str for k in TERMINAL_KEYWORDS):
                kind = "terminal"
            elif useable or has_inv or "container" in key_str or "locker" in key_str:
                kind = "container"
            else:
                continue
            pois.append(
                {
                    "kind": kind,
                    "tag": tag or resref,
                    "x": px_,
                    "y": py_,
                    "useable": useable,
                    "sector": temp_map.world_to_sector(px_, py_),
                }
            )

    # 4. Transitions de zone (TriggerList avec LinkedToModule)
    if git_root.exists("TriggerList"):
        for t in git_root.get_list("TriggerList"):
            linked_mod = str(t.acquire("LinkedToModule", "")).strip()
            if not linked_mod:
                continue
            tx = float(t.acquire("XPosition", 0.0))
            ty = float(t.acquire("YPosition", 0.0))
            if t.exists("Geometry"):
                glist = t.get_list("Geometry")
                if glist and len(glist) > 0:
                    gx = sum(float(v.acquire("PointX", 0.0)) for v in glist) / len(glist)
                    gy = sum(float(v.acquire("PointY", 0.0)) for v in glist) / len(glist)
                    tx += gx
                    ty += gy
            tx, ty = round(tx, 2), round(ty, 2)
            pois.append(
                {
                    "kind": "transition",
                    "tag": str(t.acquire("Tag", "")).strip() or f"to_{linked_mod}",
                    "linked_to_module": linked_mod,
                    "x": tx,
                    "y": ty,
                    "sector": temp_map.world_to_sector(tx, ty),
                }
            )

    # 5. Créatures vivantes (ennemis vs PNJ)
    if git_root.exists("Creature List"):
        for c in git_root.get_list("Creature List"):
            hp = int(c.acquire("CurrentHitPoints", 0))
            if hp <= 0 and not bool(c.acquire("Min1HP", 0)):
                continue
            cx = round(float(c.acquire("XPosition", 0.0)), 2)
            cy = round(float(c.acquire("YPosition", 0.0)), 2)
            tag = str(c.acquire("Tag", "")).strip()
            faction = int(c.acquire("FactionID", 0))
            kind = "enemy" if faction in HOSTILE_FACTIONS else "npc"
            pois.append(
                {
                    "kind": kind,
                    "tag": tag,
                    "name": _extract_locstring_simple(c, "FirstName") or tag,
                    "x": cx,
                    "y": cy,
                    "hp": hp,
                    "max_hp": int(c.acquire("MaxHitPoints", hp)),
                    "faction_id": faction,
                    "sector": temp_map.world_to_sector(cx, cy),
                }
            )

    temp_map.pois = pois
    temp_map.waypoints = waypoints
    temp_map.data["pois"] = pois
    temp_map.data["waypoints"] = waypoints
    temp_map.data["pc"] = pc_info

    if out_json is not None:
        temp_map.save(out_json)
    return temp_map


def resolve_save_path(preset_or_dir: str) -> Path:
    key = preset_or_dir.strip().lower()
    if key in PRESETS:
        return CLOUDSAVES_DIR / PRESETS[key]
    cand = Path(preset_or_dir)
    if cand.is_dir():
        return cand
    return CLOUDSAVES_DIR / preset_or_dir


def main() -> int:
    p = argparse.ArgumentParser(description="Sectoriseur de carte et navigateur Odyssey (nests/Test)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_ex = sub.add_parser("extract", help="Extrait la carte sectorisée d'une sauvegarde (.venv requis)")
    sp_ex.add_argument("source", help="Preset (avant-combat, etabli, test_auto) ou dossier de save")
    sp_ex.add_argument("--module", default=None, help="Forcer un module spécifique de SAVEGAME.sav")
    sp_ex.add_argument("--out", default=str(DEFAULT_MAP_JSON), help="Chemin du JSON exporté")

    sp_br = sub.add_parser("brief", help="Affiche le briefing tactique depuis le JSON exporté")
    sp_br.add_argument("--map", default=str(DEFAULT_MAP_JSON))
    sp_br.add_argument("--x", type=float, default=None)
    sp_br.add_argument("--y", type=float, default=None)

    sp_pl = sub.add_parser("plan", help="Calcule un itinéraire multi-waypoints vers une cible")
    sp_pl.add_argument("target", help="Nom de secteur (ex. G5) ou tag de POI (ex. workbench)")
    sp_pl.add_argument("--map", default=str(DEFAULT_MAP_JSON))
    sp_pl.add_argument("--from-x", type=float, default=None)
    sp_pl.add_argument("--from-y", type=float, default=None)

    sp_cal = sub.add_parser("calibrate-image", help="Extrait la grille praticable depuis un PNG 1024x768 de la Carte (M)")
    sp_cal.add_argument("image", help="Capture PNG 1024x768 de l'écran Carte")
    sp_cal.add_argument("--map", default=str(DEFAULT_MAP_JSON))

    args = p.parse_args()

    if args.cmd == "extract":
        sdir = resolve_save_path(args.source)
        amap = extract_area_map_from_save(sdir, module_override=args.module, out_json=Path(args.out))
        print(f"[OK] Carte sectorisée exportée -> {args.out}")
        print(amap.format_llm_briefing())
        return 0

    if args.cmd == "brief":
        amap = AreaSectorMap.load(Path(args.map))
        print(amap.format_llm_briefing(px=args.x, py=args.y))
        return 0

    if args.cmd == "plan":
        amap = AreaSectorMap.load(Path(args.map))
        sx = args.from_x if args.from_x is not None else float(amap.pc_initial.get("x", 0.0))
        sy = args.from_y if args.from_y is not None else float(amap.pc_initial.get("y", 0.0))
        goal = amap.resolve_target(args.target, from_xy=(sx, sy))
        wps = amap.plan_path((sx, sy), (goal["x"], goal["y"]))
        print(
            json.dumps(
                {"start": [sx, sy], "goal": goal, "waypoints": wps},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.cmd == "calibrate-image":
        amap = AreaSectorMap.load(Path(args.map))
        fg = amap.calibrate_from_map_image(Path(args.image))
        amap.save(Path(args.map))
        print(f"[OK] Grille fine calibrée ({fg['cols']}x{fg['rows']}, walkable={fg['walkable_ratio']*100:.1f}%)")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
