"""Generate the site's pixel-art sprites as crisp-edged SVGs.

Each sprite is rasterised onto a small grid and written as one ``<path>`` per
colour, so it stays sharp at any size with ``shape-rendering: crispEdges``.

    conda activate jwst && python scripts/make_pixel_art.py
"""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "pixel"

Grid = list[list[str | None]]


def blank(w: int, h: int) -> Grid:
    """Return an empty ``h`` x ``w`` grid."""
    return [[None] * w for _ in range(h)]


def to_svg(grid: Grid, title: str) -> str:
    """Encode a colour grid as an SVG with one path per colour."""
    h, w = len(grid), len(grid[0])
    by_colour: dict[str, list[str]] = {}
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c:
                by_colour.setdefault(c, []).append(f"M{x} {y}h1v1h-1z")
    paths = "".join(
        f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by_colour.items()
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w * 4}" height="{h * 4}" shape-rendering="crispEdges">'
        f"<title>{title}</title>{paths}</svg>\n"
    )


def cube_round(q: float, r: float) -> tuple[int, int]:
    """Round fractional axial hex coordinates to the nearest hex."""
    s = -q - r
    rq, rr, rs = round(q), round(r), round(s)
    dq, dr, ds = abs(rq - q), abs(rr - r), abs(rs - s)
    if dq > dr and dq > ds:
        rq = -rr - rs
    elif dr > ds:
        rr = -rq - rs
    return int(rq), int(rr)


def jwst_mirror() -> Grid:
    """JWST primary: 18 gold hexagons (two rings, centre left open) and struts."""
    n, size = 27, 3.1  # grid width, hex radius in pixels (pointy-top layout)
    cx = cy = n / 2
    g = blank(n, n)
    gold, dark, hi, strut = "#e8b730", "#8a6410", "#fff3c4", "#2b2540"
    for y in range(n):
        for x in range(n):
            px, py = x + 0.5 - cx, y + 0.5 - cy
            q = (math.sqrt(3) / 3 * px - py / 3) / size
            r = (2 / 3 * py) / size
            hq, hr = cube_round(q, r)
            ring = max(abs(hq), abs(hr), abs(-hq - hr))
            if ring not in (1, 2):
                continue
            # Distance from the hex centre, as a fraction of the radius.
            hx = size * math.sqrt(3) * (hq + hr / 2)
            hy = size * 1.5 * hr
            d = max(
                abs(px - hx) / (size * math.sqrt(3) / 2),
                (abs(px - hx) / math.sqrt(3) + abs(py - hy)) / size,
            )
            if d > 0.80:
                g[y][x] = dark
            elif px - hx < -0.6 and py - hy < -0.6 and d < 0.55:
                g[y][x] = hi
            else:
                g[y][x] = gold
    # Three struts meeting at the secondary mirror in front of the centre.
    for ex, ey in ((cx, 1.0), (2.5, n - 4.0), (n - 2.5, n - 4.0)):
        for t in range(40):
            f = t / 39
            x = int(ex + (cx - ex) * f)
            y = int(ey + (cy - ey) * f)
            if 0 <= x < n and 0 <= y < n:
                g[y][x] = strut
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            g[int(cy) + dy][int(cx) + dx] = (
                strut if abs(dx) + abs(dy) == 2 else "#7a6ff0"
            )
    return g


def spiral_galaxy() -> Grid:
    """A face-on two-armed spiral, quantised to a small palette."""
    n = 21
    g = blank(n, n)
    c = (n - 1) / 2
    palette = ["#3b2f8f", "#7a6ff0", "#5fd4e8", "#ffd6f0", "#ffffff"]
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, (y - c) * 1.15
            rad = math.hypot(dx, dy)
            if rad > c:
                continue
            theta = math.atan2(dy, dx)
            # Logarithmic arms: brightness peaks where theta matches ln(r).
            arm = max(math.cos(2 * (theta - 1.9 * math.log(rad + 1.0))), 0) ** 1.4
            bulge = math.exp(-((rad / 3.0) ** 2))
            v = 1.2 * bulge + arm * math.exp(-rad / 9.0) * 1.1
            if v < 0.12:
                continue
            idx = min(int(v * len(palette) / 1.1), len(palette) - 1)
            g[y][x] = palette[idx]
    return g


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sprites = {
        "jwst.svg": (jwst_mirror(), "JWST primary mirror"),
        "galaxy.svg": (spiral_galaxy(), "Spiral galaxy"),
    }
    for name, (grid, title) in sprites.items():
        (OUT / name).write_text(to_svg(grid, title), encoding="utf-8")
        print(f"Wrote {(OUT / name).relative_to(ROOT)}")


if __name__ == "__main__":
    main()
