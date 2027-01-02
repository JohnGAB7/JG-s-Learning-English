#!/usr/bin/env python3
"""Icon, launch screen and notification icon, from the official logo (unchanged). Run once; needs Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
OUT, DISC = HERE / "assets", (0, 46, 48)
src = Image.open(HERE.parent / "assets/brand/logo-dark-original.png").convert("RGB")
# The original has dark corners around the disc: cut the disc out with a circle just inside its edge.
logo = src.crop(Image.eval(src.convert("L"), lambda v: 255 if v > 14 else 0).getbbox()).convert("RGBA")
mask = Image.new("L", (logo.width * 2, logo.height * 2), 0)
m = round(logo.width * 2 * .012)
ImageDraw.Draw(mask).ellipse((m, m, mask.width - m, mask.height - m), fill=255)
logo.putalpha(mask.resize(logo.size, Image.LANCZOS))


def square(size, share, bg=None):
    img = Image.new("RGBA", (size, size), (*bg, 255) if bg else (0, 0, 0, 0))
    s = logo.resize((round(size * share),) * 2, Image.LANCZOS)
    img.alpha_composite(s, ((size - s.width) // 2,) * 2)
    return img


square(1024, .94, DISC).convert("RGB").save(OUT / "icon.png", optimize=True)
square(1024, .60).save(OUT / "adaptive.png", optimize=True)
square(512, 1).save(OUT / "splash.png", optimize=True)
square(384, 1).save(OUT / "logo.png", optimize=True)
# Notification icon: an open book, white on transparent, as Android asks.
n = Image.new("RGBA", (384, 384), (0, 0, 0, 0)); d = ImageDraw.Draw(n); w = (255, 255, 255, 255)
d.polygon([(40, 90), (180, 122), (180, 316), (40, 284)], fill=w); d.polygon([(344, 90), (204, 122), (204, 316), (344, 284)], fill=w)
n.resize((96, 96), Image.LANCZOS).save(OUT / "notification.png")
(HERE / "store").mkdir(exist_ok=True)
square(512, .94, DISC).save(HERE / "store/play-icon-512.png", optimize=True)
