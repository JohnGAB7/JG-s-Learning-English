#!/usr/bin/env python3
"""App icons (run once, results committed in tools/brand/): the official dark logo, unchanged, centred on a square
filled with the colour of its own disc. Needs Pillow; the site build does not."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
logo = Image.open(ROOT / "brand" / "logo-dark-512.png").convert("RGBA")
logo = logo.crop(logo.getchannel("A").getbbox())
DISC = (0, 46, 48)  # colour of the logo's disc


def icon(size, share, name):
    """share: part of the square the logo takes (maskable icons keep everything inside the central 80%)."""
    img, side = Image.new("RGB", (size, size), DISC), round(size * share)
    small = logo.resize((side, round(side * logo.height / logo.width)), Image.LANCZOS)
    img.paste(small, ((size - small.width) // 2, (size - small.height) // 2), small)
    img.quantize(128, method=Image.Quantize.MEDIANCUT).save(ROOT / "brand" / name, optimize=True)


icon(192, .96, "app-192.png")
icon(512, .96, "app-512.png")
icon(512, .78, "app-maskable-512.png")
icon(180, .94, "app-ios-180.png")
