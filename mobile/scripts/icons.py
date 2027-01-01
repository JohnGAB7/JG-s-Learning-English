#!/usr/bin/env python3
"""Store icons, launch screens and notification icon, from the official logo (unchanged). Run once; needs Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
DISC = (0, 46, 48)
src = Image.open(HERE.parent / "assets/brand/logo-dark-original.png").convert("RGB")
small = Image.open(HERE.parent / "tools/brand/logo-dark-512.png").getchannel("A")
w, h = src.size
# The original has dark corners around the disc: cut the disc out with a circle just inside its edge.
box = Image.eval(src.convert("L"), lambda v: 255 if v > 14 else 0).getbbox()
logo = src.crop(box).convert("RGBA")
mask = Image.new("L", (logo.width * 2, logo.height * 2), 0)
m = round(logo.width * 2 * .012)
ImageDraw.Draw(mask).ellipse((m, m, mask.width - m, mask.height - m), fill=255)
logo.putalpha(mask.resize(logo.size, Image.LANCZOS))


def square(size, share, bg=DISC):
    img = Image.new("RGBA", (size, size), (*bg, 255) if bg else (0, 0, 0, 0))
    s = logo.resize((round(size * share),) * 2, Image.LANCZOS)
    img.alpha_composite(s, ((size - s.width) // 2,) * 2)
    return img


ios = HERE / "ios/App/App/Assets.xcassets"
square(1024, .94).convert("RGB").save(ios / "AppIcon.appiconset/AppIcon-512@2x.png", optimize=True)
for f in (ios / "Splash.imageset").glob("*.png"):
    square(2732, .22).convert("RGB").quantize(64).save(f, optimize=True)
res = HERE / "android/app/src/main/res"
for d, px in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    square(px, .94).save(res / f"mipmap-{d}/ic_launcher.png")
    round_ = square(px * 4, .94); c = Image.new("L", round_.size, 0); ImageDraw.Draw(c).ellipse((0, 0, px * 4, px * 4), fill=255)
    round_.putalpha(c); round_.resize((px, px), Image.LANCZOS).save(res / f"mipmap-{d}/ic_launcher_round.png")
    square(round(px * 2.25), .60, None).save(res / f"mipmap-{d}/ic_launcher_foreground.png")
for f in res.glob("drawable*/splash.png"):
    size = Image.open(f).size
    img = Image.new("RGB", size, DISC); s = logo.resize((round(min(size) * .42),) * 2, Image.LANCZOS)
    img.paste(s, ((size[0] - s.width) // 2, (size[1] - s.height) // 2), s); img.quantize(64).save(f, optimize=True)
(HERE / "store").mkdir(exist_ok=True)
square(512, .94).save(HERE / "store/play-icon-512.png", optimize=True)
