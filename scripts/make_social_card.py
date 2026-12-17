"""Render the link-preview image (Open Graph card) for the site.

Messaging apps and social sites show this image when the site's URL is shared.
It is a plain RSR monogram with the name, in the site's palette and font, so
that a shared link never previews the portrait.

    conda activate jwst && python scripts/make_social_card.py
"""

from __future__ import annotations

import io
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "fonts" / "space-grotesk-500-latin.woff2"
OUT = ROOT / "assets" / "img" / "social-card.png"

W, H = 1200, 630  # the size Open Graph consumers expect
NAVY, GOLD, INK, MUTED = "#0a1022", "#f2b441", "#edf1fb", "#8892ad"


def load_font(size: int, weight: int) -> ImageFont.FreeTypeFont:
    """Load the self-hosted variable Space Grotesk at a given weight."""
    ttf = io.BytesIO()
    font = TTFont(FONT)
    font.flavor = None  # woff2 -> plain sfnt, which FreeType reads directly
    font.save(ttf)
    ttf.seek(0)
    face = ImageFont.truetype(ttf, size)
    face.set_variation_by_axes([weight])
    return face


def main() -> None:
    """Draw the card and write it as an optimised PNG."""
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # Chamfered monogram tile, matching the one in the site header.
    tile, cut = 260, 40
    x0, y0 = (W - tile) // 2, 120
    d.polygon(
        [
            (x0 + cut, y0),
            (x0 + tile, y0),
            (x0 + tile, y0 + tile - cut),
            (x0 + tile - cut, y0 + tile),
            (x0, y0 + tile),
            (x0, y0 + cut),
        ],
        fill=GOLD,
    )
    mono = load_font(104, 700)
    d.text((W / 2, y0 + tile / 2), "RSR", font=mono, fill=NAVY, anchor="mm")

    d.text((W / 2, 460), "Raunaq Rai", font=load_font(56, 600), fill=INK, anchor="mm")
    d.text(
        (W / 2, 520),
        "PhD student · Physics & Astronomy · UCL",
        font=load_font(30, 500),
        fill=MUTED,
        anchor="mm",
    )

    img.save(OUT, optimize=True)
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} kB)")


if __name__ == "__main__":
    main()
