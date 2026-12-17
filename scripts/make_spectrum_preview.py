"""Write a small inline-SVG preview of the stacked spectrum for the home page.

The preview covers the stack from its blue end up to ``WAVE_MAX``.

The flux is binned with a max-preserving reduction, so the strong emission
lines survive the downsampling, then compressed with an arcsinh stretch so the
continuum stays visible beside [O III]. Colours come from CSS
(``currentColor``), so the preview follows the site theme.

    conda activate jwst && python scripts/make_spectrum_preview.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "data" / "stack.json"
OUT = ROOT / "_includes" / "spectrum-preview.svg"

WIDTH, HEIGHT, PAD = 600.0, 120.0, 6.0
# Stop just redward of [O III] 5008 so the preview ends on the strongest line.
WAVE_MAX = 5100.0  # Angstrom, rest frame
N_BINS = 300


def main() -> None:
    """Bin, stretch and write the preview path."""
    data = json.loads(SRC.read_text(encoding="utf-8"))
    flux = np.array([np.nan if f is None else f for f in data["flux"]], dtype=float)
    wave = data["wave_start"] + data["wave_step"] * np.arange(flux.size)
    flux = flux[wave <= WAVE_MAX]

    edges = np.linspace(0, flux.size, N_BINS + 1).astype(int)
    binned = np.array(
        [
            np.nanmax(flux[a:b]) if np.isfinite(flux[a:b]).any() else np.nan
            for a, b in zip(edges[:-1], edges[1:])
        ]
    )

    # Scale so that the continuum sits a little above zero after the stretch.
    continuum = np.nanmedian(binned)
    stretched = np.arcsinh(binned / (3.0 * abs(continuum) + 1e-12))
    lo, hi = np.nanmin(stretched), np.nanmax(stretched)
    y = HEIGHT - PAD - (stretched - lo) / (hi - lo) * (HEIGHT - 2 * PAD)
    x = np.linspace(0, WIDTH, N_BINS)

    parts, pen = [], False
    for xi, yi in zip(x, y):
        if not np.isfinite(yi):
            pen = False
            continue
        parts.append(f"{'L' if pen else 'M'}{xi:.1f} {yi:.1f}")
        pen = True

    svg = (
        f'<svg class="spec-preview" viewBox="0 0 {WIDTH:.0f} {HEIGHT:.0f}" '
        'preserveAspectRatio="none" aria-hidden="true" focusable="false">'
        f'<path d="{"".join(parts)}" fill="none" stroke="currentColor" '
        'stroke-width="1.4" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>'
        "</svg>\n"
    )
    OUT.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(svg) / 1024:.1f} kB)")


if __name__ == "__main__":
    main()
