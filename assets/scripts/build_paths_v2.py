"""Pure-data organic gravel ('cascalhado') trail field and 2x2-stud micro-cell classifier.

Evaluates narrow, imperfect, feathered gravel trails directly inside terrain chunks
(`SM_MapV2_Terrain_*`) as a pure color/material variation without raised sidewalks.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


TERRAIN_XY = 6.0
MICRO_XY = 2.0  # 3x3 micro-cells per 6x6 terrain tile
GRID_CELL = 12.0

# Cubic Bezier curves in map-local XY: (p0, p1, p2, p3, base_half_w)
CURVE_SPECS = (
    ((-32.0, 148.0), (-86.0, 134.0), (-122.0, 74.0), (-146.0, 24.0), 2.8),   # SpawnWest
    ((32.0, 148.0), (84.0, 136.0), (116.0, 88.0), (136.0, 48.0), 2.8),       # SpawnEast
    ((0.0, 116.0), (10.0, 44.0), (-26.0, -32.0), (-18.0, -90.0), 2.9),       # SpawnSouth
    ((-148.0, 14.0), (-126.0, -52.0), (-82.0, -94.0), (-28.0, -102.0), 2.3), # WestLoop
    ((138.0, 38.0), (114.0, -34.0), (64.0, -88.0), (-6.0, -102.0), 2.3),     # EastLoop
    ((0.0, 180.0), (38.0, 212.0), (86.0, 238.0), (100.0, 264.5), 2.8),       # BeachPier
)

# Organic landmark gravel clearings + soft Spawn stair landing aprons: (cx, cy, radius)
CLEARING_SPECS = (
    (-18.0, -102.0, 13.5),   # Wishing Well
    (-156.0, 24.0, 15.5),    # Potion Shop
    (144.0, 48.0, 11.5),     # Market Stall
    (-33.0, 148.0, 5.0),     # Spawn West stair apron
    (33.0, 148.0, 5.0),      # Spawn East stair apron
    (0.0, 115.0, 5.0),       # Spawn South stair apron
    (0.0, 181.0, 5.0),       # Spawn North stair apron
)

# Anchor points where organic lateral meander fades cleanly to zero
ANCHOR_POINTS = (
    (-32.0, 148.0),
    (32.0, 148.0),
    (0.0, 116.0),
    (0.0, 180.0),
    (-18.0, -102.0),
    (-156.0, 24.0),
    (144.0, 48.0),
    (100.0, 264.5),
)


def _hash2(ix: int, iy: int, seed: int = 0) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return n / 4294967295.0


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _vnoise(x: float, y: float, seed: int = 0) -> float:
    ix = math.floor(x)
    iy = math.floor(y)
    fx = _smoothstep(x - ix)
    fy = _smoothstep(y - iy)
    a = _hash2(ix, iy, seed)
    b = _hash2(ix + 1, iy, seed)
    c = _hash2(ix, iy + 1, seed)
    d = _hash2(ix + 1, iy + 1, seed)
    return (a * (1.0 - fx) + b * fx) * (1.0 - fy) + (c * (1.0 - fx) + d * fx) * fy


def _fbm(x: float, y: float, octaves: int = 3, seed: int = 0) -> float:
    amp = 0.5
    freq = 1.0
    total = 0.0
    norm = 0.0
    for i in range(octaves):
        total += amp * _vnoise(x * freq, y * freq, seed + i * 31)
        norm += amp
        amp *= 0.5
        freq *= 2.05
    return total / max(1e-6, norm)


def _eval_cubic(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    u = 1.0 - t
    u2, t2 = u * u, t * t
    x = u2 * u * p0[0] + 3.0 * u2 * t * p1[0] + 3.0 * u * t2 * p2[0] + t2 * t * p3[0]
    y = u2 * u * p0[1] + 3.0 * u2 * t * p1[1] + 3.0 * u * t2 * p2[1] + t2 * t * p3[1]
    return x, y


@dataclass
class GravelPathField:
    samples: list[tuple[float, float, float]]
    grid: dict[tuple[int, int], list[tuple[float, float, float]]]

    def get_path_clearance_samples(self) -> list[tuple[float, float]]:
        """Return map-local XY points along all curves and clearings for tree exclusion."""
        pts = [(px, py) for px, py, _hw in self.samples]
        for cx, cy, _r in CLEARING_SPECS:
            pts.append((cx, cy))
        return pts

    def is_subdiv_tile(self, ix: int, iy: int) -> bool:
        """Return True if 6x6 terrain tile (ix, iy) lies near a gravel path or clearing."""
        lx = (ix + 0.5) * TERRAIN_XY
        ly = (iy + 0.5) * TERRAIN_XY

        for cx, cy, rad in CLEARING_SPECS:
            limit = rad + 8.0
            if (lx - cx) ** 2 + (ly - cy) ** 2 <= limit * limit:
                return True

        gx = int(math.floor(lx / GRID_CELL))
        gy = int(math.floor(ly / GRID_CELL))
        r2 = 11.5 * 11.5
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for px, py, _hw in self.grid.get((gx + dx, gy + dy), ()):
                    if (lx - px) ** 2 + (ly - py) ** 2 <= r2:
                        return True
        return False

    def _anchor_fade(self, lx: float, ly: float) -> float:
        min_d = 1e9
        for ax, ay in ANCHOR_POINTS:
            d = math.hypot(lx - ax, ly - ay)
            if d < min_d:
                min_d = d
        return _smoothstep(min_d / 16.0)

    def _min_norm_distance(self, lx: float, ly: float) -> float:
        fade = self._anchor_fade(lx, ly)
        # Low-frequency organic lateral meander wobble (+-3.0 studs) faded near anchors
        wx = lx + (_fbm(lx * 0.032 + 4.1, ly * 0.032 - 2.7, 2, seed=401) - 0.5) * 6.0 * fade
        wy = ly + (_fbm(lx * 0.032 - 7.3, ly * 0.032 + 5.9, 2, seed=409) - 0.5) * 6.0 * fade

        # Organic width breathing (+-0.85 studs)
        wobble_w = (_fbm(lx * 0.055 - 1.3, ly * 0.055 + 8.4, 2, seed=503) - 0.5) * 1.7

        best_norm = 999.0
        for cx, cy, rad in CLEARING_SPECS:
            eff_r = max(2.5, rad + wobble_w * (1.2 if rad > 8.0 else 0.4))
            d_clear = math.hypot(wx - cx, wy - cy) / eff_r
            if d_clear < best_norm:
                best_norm = d_clear

        gx = int(math.floor(wx / GRID_CELL))
        gy = int(math.floor(wy / GRID_CELL))
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for px, py, base_hw in self.grid.get((gx + dx, gy + dy), ()):
                    eff_hw = max(1.4, base_hw + wobble_w)
                    d_curve = math.hypot(wx - px, wy - py) / eff_hw
                    if d_curve < best_norm:
                        best_norm = d_curve

        return best_norm

    def classify_micro_cell(self, mx: int, my: int, is_beach: bool, base_mat: str) -> str:
        """Classify a 2x2-stud top micro-cell as organic gravel or underlying terrain."""
        lx = (mx + 0.5) * MICRO_XY
        ly = (my + 0.5) * MICRO_XY
        norm_d = self._min_norm_distance(lx, ly)
        if norm_d > 1.68:
            return base_mat

        patch = _fbm(lx * 0.16 + 2.0, ly * 0.16 - 5.0, 2, seed=617)
        fleck = _hash2(mx, my, 733)
        tone = _hash2(mx, my, 887)

        if norm_d <= 0.68:
            # Core worn gravel bed (~92-96% gravel coverage)
            keep_prob = 0.96 if norm_d <= 0.45 else 0.90 + 0.08 * patch
            if fleck > keep_prob:
                return base_mat
        elif norm_d <= 1.15:
            # Irregular organic shoulder blending into grass or sand
            t_edge = (norm_d - 0.68) / 0.47
            prob = (0.78 * (1.0 - t_edge) + 0.22 * t_edge) * (0.65 + 0.70 * patch)
            if fleck > prob:
                return base_mat
            if not is_beach and tone < 0.34:
                return "gravel_earth"
        else:
            # Feathered outer pebble scatter fading naturally into meadow/beach
            t_far = (norm_d - 1.15) / 0.53
            prob = (0.20 * (1.0 - t_far) + 0.04) * (0.55 + 0.85 * patch)
            if fleck > prob:
                return base_mat
            return "gravel_earth" if (not is_beach and tone < 0.42) else "gravel_light"

        if is_beach:
            if tone < 0.42:
                return "gravel_light"
            if tone < 0.78:
                return "gravel_earth"
            return "gravel_mid"

        if tone < 0.24:
            return "gravel_dark"
        if tone < 0.54:
            return "gravel_mid"
        if tone < 0.80:
            return "gravel_light"
        return "gravel_earth"


def build_gravel_field() -> GravelPathField:
    """Sample all 6 gravel path curves into a 12-stud spatial hash grid."""
    samples: list[tuple[float, float, float]] = []
    grid: dict[tuple[int, int], list[tuple[float, float, float]]] = {}

    for p0, p1, p2, p3, base_hw in CURVE_SPECS:
        dense = [_eval_cubic(p0, p1, p2, p3, i / 160) for i in range(161)]
        cum = [0.0]
        for i in range(1, len(dense)):
            cum.append(cum[-1] + math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1]))
        total_len = cum[-1]
        n_pts = max(8, int(round(total_len / 2.0)))
        j = 0
        for i in range(n_pts + 1):
            ts = (i / n_pts) * total_len
            while j < len(cum) - 2 and cum[j + 1] < ts:
                j += 1
            span = max(1e-6, cum[j + 1] - cum[j])
            alpha = max(0.0, min(1.0, (ts - cum[j]) / span))
            px = dense[j][0] + (dense[j + 1][0] - dense[j][0]) * alpha
            py = dense[j][1] + (dense[j + 1][1] - dense[j][1]) * alpha
            item = (px, py, base_hw)
            samples.append(item)
            key = (int(math.floor(px / GRID_CELL)), int(math.floor(py / GRID_CELL)))
            grid.setdefault(key, []).append(item)

    return GravelPathField(samples=samples, grid=grid)
