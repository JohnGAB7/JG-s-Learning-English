#!/usr/bin/env python3
"""Render a manga lesson video (16:9) from its storyboard (charter tools/videos/CHARTE-VIDEOS.md).

    python3 tools/videos/manga/render_manga.py a1-001              -> tools/videos/out/<id>.mp4 + .srt
    python3 tools/videos/manga/render_manga.py a1-001 --sheet-only -> tools/videos/out/<id>-pages.png (no voice, layout check)

Storyboard: tools/videos/manga/storyboards/<id>.json (storyboard.py). Sprites: assets/personnages/manga/.
Voice: Kokoro, English only, voice per character from casting.json (JGLE_KOKORO_DIR = folder with
kokoro-v1.0.onnx and voices-v1.0.bin). Renders run on GitHub Actions only (render-videos.yml, engine=manga).
Page layout: a big content panel (chalkboard, table, sentence, OOPS! stamp, countdown) and a character panel
with the speaker and a speech bubble; dialogue pages use the whole width for the two characters.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
VIDEOS = HERE.parent
ROOT = HERE.parents[2]
SPRITES = ROOT / "assets/personnages/manga"
VOICES = Path(os.environ.get("JGLE_KOKORO_DIR") or ROOT.parent / "le-monde-en-chiffres/production/voix")
CASTING = json.loads((HERE / "casting.json").read_text(encoding="utf-8"))
W, H, FPS, SR = 1920, 1080, 24, 24000
SPEED = 0.9
GAP_LINE, GAP_PAGE = 0.35, 0.7

C = dict(teal="#173A36", teal2="#315C57", paper="#F7F5EF", white="#FFFEFA", ink="#1E2120", lime="#A7C957",
         gold="#F2B134", gold2="#C9A96E", red="#C4472F", grey="#777D77", chalk="#F1F0E8", mint="#DCE7E1", rose="#F3E1D8")

# --------------------------------------------------------------------------- fonts and text
SERIF = VIDEOS / "fonts" / "SourceSerif4[opsz,wght].ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_I = "/usr/share/fonts/opentype/inter/Inter-Italic.otf"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_fonts: dict = {}


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    k = (kind, size)
    if k not in _fonts:
        if kind.startswith("serif"):
            f = ImageFont.truetype(str(SERIF), size)
            try:
                f.set_variation_by_name("Bold" if kind == "serif_b" else "Regular")
            except Exception:
                pass
        else:
            f = ImageFont.truetype({"sans": INTER, "sans_b": INTER_B, "sans_i": INTER_I, "ipa": DEJAVU}[kind], size)
        _fonts[k] = f
    return _fonts[k]


def wrap(text: str, f, width: int) -> list[str]:
    lines, cur = [], ""
    for word in str(text).split():
        t = (cur + " " + word).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def fit(text: str, kind: str, size: int, width: int, max_lines: int) -> tuple:
    """Largest font size (down to 60 %) whose wrapped text fits in max_lines."""
    s = size
    while s > size * 0.6:
        f = font("ipa" if re.search(r"[ɐ-ʯː]", text) else kind, s)
        ls = wrap(text, f, width)
        if len(ls) <= max_lines:
            return f, ls, s
        s -= 2
    f = font(kind, s)
    return f, wrap(text, f, width)[:max_lines], s


def trace_path(d: ImageDraw.ImageDraw, pts, prog: float, color, width: int, tip: bool = True):
    """Vector-style draw-on (JG, 2026-12-14): a polyline appears stroke by stroke, with a pen tip while drawing."""
    prog = max(0.0, min(1.0, prog))
    if prog <= 0 or len(pts) < 2:
        return
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.dist(a, b) for a, b in segs]
    left = sum(lens) * prog
    for (a, b), L in zip(segs, lens):
        if left <= 0:
            break
        k = min(1.0, left / L) if L else 1.0
        e = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d.line((a, e), fill=color, width=width)
        left -= L
    if tip and prog < 1:
        d.ellipse((e[0] - width, e[1] - width, e[0] + width, e[1] + width), fill=C["gold"])


def trace_ellipse(d, box, prog: float, color, width: int):
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in range(-160, 215, 8)]
    trace_path(d, pts, prog, color, width)


def text_block(d: ImageDraw.ImageDraw, xy, text, kind, size, color, width, max_lines=6, spacing=1.25, align="left", reveal=1.0):
    """Draw wrapped text; reveal < 1 shows only the first words (word-by-word build)."""
    f, ls, s = fit(text, kind, size, width, max_lines)
    words_total = sum(len(l.split()) for l in ls) or 1
    shown = int(math.ceil(words_total * max(0.0, min(1.0, reveal))))
    x0, y = xy
    for l in ls:
        ws = l.split()
        part = " ".join(ws[:max(0, shown)])
        shown -= len(ws)
        x = x0 + ((width - f.getlength(l)) / 2 if align == "center" else 0)
        if part:
            d.text((x, y), part, font=f, fill=color)
        y += int(s * spacing)
    return y


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


# --------------------------------------------------------------------------- sprites
_sprites: dict = {}
POSES = {
    "john": {"inquiete": "gene", "reflechie": "reflechi"},
    "marvette": {"explique": "presente", "salue": "pouce", "reflechi": "reflechie", "inquiete": "surprise", "gene": "surprise"},
    "apprenante": {"neutre": "explique", "presente": "explique", "ecoute": "reflechie", "reflechi": "reflechie", "gene": "inquiete"},
}
PREFIX = {"john": "john-", "marvette": "presentatrice-", "apprenante": "polyvalente-"}
PLACEHOLDER = ["voisine-tresses-pied", "voisin-lunettes-pied", "voisine-ainee-pied", "voisin-chemise-jaune-pied"]


def sprite(name: str, height: int) -> Image.Image:
    k = (name, height)
    if k not in _sprites:
        p = SPRITES / f"{name}.png"
        im = Image.open(p).convert("RGBA") if p.is_file() else Image.new("RGBA", (10, 10))
        r = height / im.height
        _sprites[k] = im.resize((max(1, int(im.width * r)), height), Image.LANCZOS)
    return _sprites[k]


def host_sprite(who: str, pose: str) -> str:
    pose = POSES.get(who, {}).get(pose, pose)
    name = PREFIX[who] + pose
    return name if (SPRITES / f"{name}.png").is_file() else PREFIX[who] + ("neutre" if who != "apprenante" else "explique")


def voice_of(who: str, mapping: dict | None = None) -> str:
    """Several free Kokoro voices, US and UK accents (JG, 2026-12-14): hosts and learner have their own voice,
    each secondary sprite has a fixed voice (casting.json, voix_secondaires)."""
    if who in CASTING["animateurs"]:
        return CASTING["animateurs"][who].get("voix", "af_heart")
    sp = (mapping or {}).get(who) or next((s for s, names in CASTING["secondaires"].items() if who in names), "")
    return CASTING.get("voix_secondaires", {}).get(sp, "af_heart")


def display_name(who: str) -> str:
    a = CASTING["animateurs"].get(who)
    return (a["nom"] or "Learner") if a else who


# --------------------------------------------------------------------------- voice
_kokoro = None


def tts(text: str, voice: str) -> np.ndarray:
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(VOICES / "kokoro-v1.0.onnx"), str(VOICES / "voices-v1.0.bin"))
    t = re.sub(r"[“”«»]", '"', text).replace("’", "'")
    if "⟦" in t:                       # ⟦aɪm⟧: phonetic symbols are voiced as raw phonemes, the rest is phonemized
        ph = [p.strip() if i % 2 else _kokoro.tokenizer.phonemize(p.strip(), "en-us") for i, p in enumerate(re.split(r"⟦([^⟧]*)⟧", t)) if p.strip()]
        a, sr = _kokoro.create(" ".join(ph), voice=voice, speed=SPEED, lang="en-us", is_phonemes=True)
    else:
        a, sr = _kokoro.create(t, voice=voice, speed=SPEED, lang="en-us")
    assert sr == SR
    return a.astype(np.float32)


# --------------------------------------------------------------------------- drawing helpers
def paper(dark=False) -> Image.Image:
    im = Image.new("RGBA", (W, H), C["teal"] if dark else C["paper"])
    d = ImageDraw.Draw(im)
    dot = (255, 255, 255, 14) if dark else (23, 58, 54, 16)
    for y in range(0, H, 14):                     # manga screentone
        for x in range((y // 14) % 2 * 7, W, 14):
            d.ellipse((x, y, x + 3, y + 3), fill=dot)
    return im


def panel(d, box, fill, border=C["ink"], width=6, radius=18):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), radius=radius, fill=(0, 0, 0, 40))
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=border, width=width)


def banner(d, x, y, text, bg=C["gold"], fg=C["ink"], size=40):
    f = font("sans_b", size)
    w = f.getlength(text) + 60
    d.polygon([(x, y), (x + w, y), (x + w - 18, y + size + 30), (x - 18, y + size + 30)], fill=bg, outline=C["ink"])
    d.text((x + 22, y + 12), text, font=f, fill=fg)
    return w


def bubble(d, box, text, tail, p=1.0, who="", kind="sans", size=40, fill=C["white"]):
    """Speech bubble with a tail towards the speaker; pops in with p."""
    x0, y0, x1, y1 = box
    if p < 1:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        s = 0.7 + 0.3 * ease(p)
        x0, x1 = cx - (cx - x0) * s, cx + (x1 - cx) * s
        y0, y1 = cy - (cy - y0) * s, cy + (y1 - cy) * s
    tx, ty = tail
    d.polygon([(min(max(tx - 30, x0 + 40), x1 - 90), y1 - 4), (min(max(tx + 20, x0 + 90), x1 - 40), y1 - 4), (tx, ty)], fill=fill, outline=C["ink"], width=5)
    d.rounded_rectangle((x0, y0, x1, y1), radius=40, fill=fill, outline=C["ink"], width=5)
    d.polygon([(min(max(tx - 26, x0 + 44), x1 - 86), y1 - 7), (min(max(tx + 16, x0 + 86), x1 - 44), y1 - 7), (tx, ty - 8)], fill=fill)
    if p >= 0.6:
        yy = y0 + 22
        if who:
            d.text((x0 + 34, yy), who, font=font("sans_b", 28), fill=C["teal2"])
            yy += 40
        text_block(d, (x0 + 34, yy), text, kind, size, C["ink"], int(x1 - x0 - 68), max_lines=max(1, int((y1 - yy - 16) // (size * 1.25))))


def stamp(im: Image.Image, text: str, cx: int, cy: int, p: float):
    if p <= 0:
        return
    f = font("sans_b", 92)
    w = int(f.getlength(text)) + 70
    st = Image.new("RGBA", (w, 150), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((4, 4, w - 4, 146), radius=20, outline=C["red"], width=10)
    sd.text((35, 18), text, font=f, fill=C["red"])
    sc = 1.6 - 0.6 * ease(p)
    st = st.rotate(-12, expand=True, resample=Image.BICUBIC).resize((int(st.width * sc), int(st.height * sc)))
    a = np.array(st)
    a[..., 3] = (a[..., 3] * ease(p * 1.5)).astype(np.uint8)
    im.alpha_composite(Image.fromarray(a), (int(cx - st.width / 2), int(cy - st.height / 2)))


# --------------------------------------------------------------------------- page content
MAIN = (40, 120, 1250, 1010)
SIDE = (1280, 120, 1880, 1010)


def draw_content(im, d, page, t, lt, li, meta):
    """Left panel: what the page teaches. t = time in page, lt = list of (start, end) per line, li = current line."""
    typ, e = page["type"], page.get("ecran", {})
    x0, y0, x1, y1 = MAIN
    if typ == "regle":
        panel(d, MAIN, C["teal"], width=8)
        d.rectangle((x0 + 30, y1 - 40, x1 - 30, y1 - 28), fill="#5B4A36")          # chalk ledge
        banner(d, x0 + 60, y0 + 40, "RULE")
        d.text((x0 + 300, y0 + 52), e.get("titre", ""), font=font("serif", 40), fill=C["chalk"])
        p = (t - lt[0][0]) / max(1.0, lt[-1][1] - lt[0][0])
        text_block(d, (x0 + 70, y0 + 190), e.get("craie", ""), "serif_b", 64, C["chalk"], x1 - x0 - 140, max_lines=6, spacing=1.4, reveal=ease(p * 1.6))
        fx0, fy0, fx1, fy1 = x0 + 40, y0 + 160, x1 - 40, y1 - 140
        trace_path(d, [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1), (fx0, fy0)], (p - 0.55) / 0.35, C["chalk"], 4)
        if e.get("aide_fr") and p > 0.5:
            d.text((x0 + 70, y1 - 110), "FR : " + e["aide_fr"], font=font("sans_i", 32), fill=C["gold"])
        return
    panel(d, MAIN, C["white"])
    if typ == "accroche":
        banner(d, x0 + 50, y0 + 40, f"{meta['niveau']} · LESSON {meta['numero']}", bg=C["lime"])
        text_block(d, (x0 + 60, y0 + 200), meta["titre"], "serif_b", 86, C["teal"], x1 - x0 - 120, max_lines=4, spacing=1.15)
        if li >= 1:
            text_block(d, (x0 + 60, y0 + 600), "Today's question: can you say it right?", "sans_i", 40, C["teal2"], x1 - x0 - 120)
    elif typ in ("intuition", "partie"):
        tab = e.get("lignes") and e or e.get("tableau")
        if e.get("titre"):
            banner(d, x0 + 50, y0 + 40, e["titre"][:48], bg=C["lime"], size=34)
        if tab:
            heads, rows = tab["entetes"], tab["lignes"][:7]
            n = len(heads)
            cw = (x1 - x0 - 100) / n
            yy = y0 + 160
            for j, h in enumerate(heads):
                d.text((x0 + 50 + j * cw, yy), h, font=font("sans_b", 30), fill=C["teal2"])
            trace_path(d, [(x0 + 40, yy + 46), (x1 - 40, yy + 46)], (t - lt[0][0]) / 0.8, C["teal"], 4)
            yy += 56
            span = max(1.0, lt[-1][1] - lt[0][0])
            for i, r in enumerate(rows):
                ap = ease((t - lt[0][0] - i * span / (len(rows) + 1)) / 0.4)
                if ap <= 0:
                    break
                if i % 2 == 0:
                    d.rectangle((x0 + 40, yy - 8, x1 - 40, yy + 66), fill=C["mint"])
                for j, cell in enumerate(r):
                    col = C["ink"] if j != 1 else C["teal"]
                    f, ls, fs = fit(str(cell), "sans_b" if j in (1, 2) else "sans", 34, int(cw - 16), 2)
                    if len(ls) == 2:          # two lines: smaller so both fit in the row
                        f, ls, fs = fit(str(cell), "sans_b" if j in (1, 2) else "sans", 28, int(cw - 16), 2)
                    for k, txt in enumerate(ls):
                        d.text((x0 + 50 + j * cw, yy - (10 if len(ls) == 2 else 0) + k * int(fs * 1.1) + (1 - ap) * 20), txt, font=f, fill=col)
                yy += 84
        else:
            cur = page["lignes"][li]
            text_block(d, (x0 + 60, y0 + 180), cur.get("ecrit", cur["dit"]), "serif", 48, C["ink"], x1 - x0 - 120, max_lines=8, spacing=1.35)
    elif typ == "exemple":
        banner(d, x0 + 50, y0 + 40, "EXAMPLE", bg=C["lime"])
        p = (t - lt[0][0]) / max(0.5, lt[0][1] - lt[0][0])
        text_block(d, (x0 + 60, y0 + 260), e.get("phrase", ""), "serif_b", 80, C["teal"], x1 - x0 - 120, max_lines=4, spacing=1.2, reveal=ease(p))
        f, ls, sz = fit(e.get("phrase", ""), "serif_b", 80, x1 - x0 - 120, 4)
        if ls:                                       # hand-drawn wavy underline under the example
            uy, ux1 = y0 + 260 + int(len(ls) * sz * 1.2) + 6, x0 + 60 + int(max(f.getlength(l) for l in ls))
            wave = [(x, uy + 6 * math.sin((x - x0) / 18)) for x in range(x0 + 60, ux1, 12)]
            trace_path(d, wave, (p - 1.0) / 0.6, C["lime"], 6)
        if e.get("note") and li >= 1:
            text_block(d, (x0 + 60, y0 + 640), e["note"], "sans_i", 40, C["teal2"], x1 - x0 - 120, max_lines=3)
    elif typ == "prononciation":
        banner(d, x0 + 50, y0 + 40, "SAY IT", bg=C["gold"])
        text_block(d, (x0 + 60, y0 + 190), e.get("conseil", ""), "serif", 52, C["ink"], x1 - x0 - 120, max_lines=6, spacing=1.35)
        if li == len(lt) - 1 and t > lt[-1][0] + 0.2:
            g = 6 * (1 + math.sin(t * 6))
            d.rounded_rectangle((x0 + 330 - g, y1 - 200 - g, x1 - 330 + g, y1 - 90 + g), radius=60, fill=C["gold"], outline=C["ink"], width=4)
            text_block(d, (x0 + 330, y1 - 178), "Your turn: repeat", "sans_b", 46, C["ink"], x1 - x0 - 660, align="center")
    elif typ == "mot":
        banner(d, x0 + 50, y0 + 40, "WORD", bg=C["lime"])
        d.text((x0 + 60, y0 + 190), e.get("mot", ""), font=font("serif_b", 120), fill=C["teal"])
        text_block(d, (x0 + 60, y0 + 380), e.get("exemple", ""), "serif", 56, C["ink"], x1 - x0 - 120, max_lines=3)
        if li >= 1:
            text_block(d, (x0 + 60, y0 + 600), "= " + e.get("sens", ""), "sans_i", 44, C["teal2"], x1 - x0 - 120, max_lines=3)
    elif typ == "erreur":
        banner(d, x0 + 50, y0 + 40, "MISTAKE?", bg=C["rose"])
        f, ls, s = fit(e.get("faux", ""), "serif_b", 72, x1 - x0 - 140, 2)
        yy = y0 + 200
        for l in ls:
            d.text((x0 + 70, yy), l, font=f, fill=C["grey"] if li >= 1 else C["ink"])
            if li >= 1:
                pw = ease((t - lt[1][0]) / 0.5) * f.getlength(l)
                d.line((x0 + 64, yy + s * 0.55, x0 + 64 + pw, yy + s * 0.55), fill=C["red"], width=8)
            yy += int(s * 1.2)
        if li >= 1:
            stamp(im, "OOPS!", x1 - 200, y0 + 90, (t - lt[1][0]) / 0.45)
            ap = ease((t - lt[1][0] - 0.3) / 0.5)
            if ap > 0:
                d.rounded_rectangle((x0 + 50, y0 + 470, x1 - 50, y0 + 660), radius=26, fill=C["mint"], outline=C["teal"], width=4)
                text_block(d, (x0 + 90, y0 + 500), "✓ " + e.get("juste", ""), "serif_b", 66, C["teal"], x1 - x0 - 180, max_lines=2)
                fj, lj, _ = fit("✓ " + e.get("juste", ""), "serif_b", 66, x1 - x0 - 180, 2)
                ew = max(fj.getlength(l) for l in lj) if lj else 300
                trace_ellipse(d, (x0 + 66, y0 + 486, min(x1 - 66, x0 + 120 + ew), y0 + 644), (t - lt[1][0] - 0.8) / 0.9, C["gold"], 5)
        if li >= 2:
            text_block(d, (x0 + 60, y0 + 700), e.get("pourquoi", ""), "sans", 38, C["ink"], x1 - x0 - 120, max_lines=2)
            if e.get("aide_fr"):
                text_block(d, (x0 + 60, y0 + 800), "FR : " + e["aide_fr"], "sans_i", 32, C["teal2"], x1 - x0 - 120, max_lines=2)
    elif typ == "a-toi":
        banner(d, x0 + 50, y0 + 40, "YOUR TURN", bg=C["gold"])
        if page.get("consigne"):
            text_block(d, (x0 + 60, y0 + 160), page["consigne"], "sans_i", 36, C["teal2"], x1 - x0 - 120, max_lines=2)
        text_block(d, (x0 + 60, y0 + 280), e.get("question", ""), "serif_b", 72, C["ink"], x1 - x0 - 380, max_lines=4)
        q0, q1 = lt[-2][1], lt[-1][0]                # countdown between question and answer
        if q0 <= t <= q1 and q1 > q0:
            pp = (t - q0) / (q1 - q0)
            cx, cy, r = x1 - 170, y0 + 360, 100
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C["mint"], width=16)
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - pp), fill=C["gold"], width=16)
            n = str(max(1, math.ceil(q1 - t)))
            d.text((cx - font("sans_b", 80).getlength(n) / 2, cy - 50), n, font=font("sans_b", 80), fill=C["teal"])
        if li == len(lt) - 1:
            d.rounded_rectangle((x0 + 50, y0 + 620, x1 - 50, y0 + 790), radius=26, fill=C["mint"], outline=C["teal"], width=4)
            text_block(d, (x0 + 90, y0 + 655), "Answer: " + e.get("reponse", ""), "serif_b", 64, C["teal"], x1 - x0 - 180, max_lines=2)
    elif typ == "a-retenir":
        banner(d, x0 + 50, y0 + 40, "REMEMBER", bg=C["gold"])
        yy = y0 + 170
        for i, pt in enumerate(e.get("points", [])):
            if i > li:
                break
            d.ellipse((x0 + 60, yy + 14, x0 + 84, yy + 38), fill=C["lime"], outline=C["ink"], width=2)
            yy = text_block(d, (x0 + 110, yy), pt, "sans", 38, C["ink"], x1 - x0 - 170, max_lines=4) + 26
    elif typ == "fin":
        logo = meta["logo"]
        im.alpha_composite(logo, (int((x0 + x1 - logo.width) / 2), y0 + 60))
        text_block(d, (x0 + 60, y0 + 520), "Full lesson, exercises and homework:", "sans_b", 40, C["teal"], x1 - x0 - 120, align="center")
        text_block(d, (x0 + 60, y0 + 590), e.get("lien", ""), "sans", 32, C["teal2"], x1 - x0 - 120, align="center", max_lines=2)
        text_block(d, (x0 + 60, y0 + 720), "Clear English. For everyone.", "serif_b", 54, C["ink"], x1 - x0 - 120, align="center")


def draw_side(im, d, page, t, lt, li):
    """Right panel: the speaker of the current line, with the bubble."""
    panel(d, SIDE, C["mint"])
    line = page["lignes"][li]
    who = line["qui"]
    if who in PREFIX:
        sp = sprite(host_sprite(who, line.get("pose", "neutre")), 560)
    else:
        sp = sprite(PLACEHOLDER[0], 700)
    if sp.width > SIDE[2] - SIDE[0] - 20:
        sp = sp.resize((SIDE[2] - SIDE[0] - 20, int(sp.height * (SIDE[2] - SIDE[0] - 20) / sp.width)))
    bob = int(4 * math.sin(t * 7)) if lt[li][0] <= t <= lt[li][1] else 0     # the speaker moves while talking
    x = int((SIDE[0] + SIDE[2] - sp.width) / 2)
    im.alpha_composite(sp, (x, SIDE[3] - 8 - sp.height + bob))
    p = ease((t - lt[li][0]) / 0.25)
    text = line.get("ecrit", line["dit"])
    bubble(d, (SIDE[0] + 20, SIDE[1] + 20, SIDE[2] - 20, SIDE[1] + 380), text, (x + sp.width // 2, SIDE[3] - sp.height - 10), p,
           who=display_name(who), size=36)


def draw_dialogue(im, d, page, t, lt, li, mapping):
    box = (40, 120, 1880, 1010)
    panel(d, box, C["white"])
    d.text((80, 140), page.get("decor", ""), font=font("sans_i", 32), fill=C["teal2"])
    # same characters, same places, on every dialogue and shadowing page (two to four people)
    cast = page.get("personnages") or {}
    names = list(cast) or list(dict.fromkeys(l["qui"] for l in page["lignes"]))
    group = {n: n.split(" and ") for n in names if " and " in n and all(p in names for p in n.split(" and "))}
    shown = [n for n in names if n not in group][:4]
    h = 620 if len(shown) <= 2 else 560
    slots = [200, 1680] if len(shown) <= 2 else [120 + k * (1640 // (len(shown) - 1)) for k in range(len(shown))]
    pos = {}
    speaking = page["lignes"][li]["qui"]
    for k, n in enumerate(shown):
        sp = sprite(cast.get(n) or mapping.get(n, PLACEHOLDER[k % len(PLACEHOLDER)]), h)
        x = slots[k] if (len(shown) > 2 or k == 0) else slots[k] - sp.width
        x = max(60, min(x - (sp.width // 2 if len(shown) > 2 else 0), 1860 - sp.width))
        active = speaking == n or n in group.get(speaking, [])
        bob = int(4 * math.sin(t * 7)) if active and lt[li][0] <= t <= lt[li][1] else 0
        if not active:
            a = np.array(sp)
            a[..., :3] = (a[..., :3] * 0.8 + 255 * 0.2).astype(np.uint8)
            sp = Image.fromarray(a)
        im.alpha_composite(sp, (x, 1000 - sp.height + bob))
        pos[n] = (x + sp.width // 2, 1000 - sp.height)
    for g, parts in group.items():
        pos[g] = (sum(pos[p][0] for p in parts) // len(parts), min(pos[p][1] for p in parts))
    cur = page["lignes"][li]
    cx = pos.get(cur["qui"], (960, 400))[0]
    bx0 = 120 if cx < 960 else 820
    bubble(d, (bx0, 200, bx0 + 980, 420), cur.get("ecrit", cur["dit"]), (cx, pos.get(cur["qui"], (0, 380))[1] + 10),
           ease((t - lt[li][0]) / 0.25), who=cur["qui"], size=42)
    if page["type"] == "shadowing" and cur.get("pause") and t > lt[li][1]:
        g = 6 * (1 + math.sin(t * 6))
        d.rounded_rectangle((700 - g, 900 - g, 1220 + g, 990 + g), radius=50, fill=C["gold"], outline=C["ink"], width=4)
        text_block(d, (700, 918), "Your turn: say it", "sans_b", 42, C["ink"], 520, align="center")


def chrome(im, d, meta, g):
    im.alpha_composite(meta["logo_small"], (40, 18))
    d.text((140, 40), meta["label"], font=font("sans_b", 30), fill=C["teal"])
    d.rectangle((0, H - 10, int(W * g), H), fill=C["gold"])


def frame(page, t, lt, meta, g, mapping) -> Image.Image:
    im = paper().copy() if not meta.get("_paper") else meta["_paper"].copy()
    d = ImageDraw.Draw(im)
    li = max([i for i, (a, _) in enumerate(lt) if t >= a - 0.05] or [0])
    if page["type"] in ("dialogue", "shadowing"):
        draw_dialogue(im, d, page, t, lt, li, mapping)
    else:
        draw_content(im, d, page, t, lt, li, meta)
        draw_side(im, d, page, t, lt, li)
    chrome(im, d, meta, g)
    return im


# --------------------------------------------------------------------------- subtitles
def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


# --------------------------------------------------------------------------- main
def main() -> None:
    key = sys.argv[1]
    sheet = "--sheet-only" in sys.argv
    sb = json.loads((HERE / "storyboards" / f"{key}.json").read_text(encoding="utf-8"))
    if not sheet:
        missing = [f for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin") if not (VOICES / f).is_file()]
        if missing:
            raise SystemExit(f"Kokoro models missing in {VOICES}: {', '.join(missing)}")
    out = VIDEOS / "out"
    out.mkdir(exist_ok=True)
    meta = {"label": f"{sb['niveau']} · {sb['numero']:03d} · {sb['titre']}", "niveau": sb["niveau"], "numero": sb["numero"], "titre": sb["titre"],
            "logo": Image.open(ROOT / "tools/brand/logo-dark-512.png").convert("RGBA").resize((420, 420)),
            "logo_small": Image.open(ROOT / "tools/brand/logo-dark-96.png").convert("RGBA").resize((80, 80)),
            "_paper": paper()}
    mapping = {n: s for n, s in sb.get("personnages_secondaires", {}).items() if s != "?"}

    # 1. voice and timing: one clip per line, then its pause, then a short gap
    timeline, audio, subs, t = [], [], [], 0.0
    for page in sb["pages"]:
        lt, start = [], t
        for l in page["lignes"]:
            a = np.zeros(int(l["duree"] * SR), np.float32) if sheet else tts(l["dit"], voice_of(l["qui"], {**mapping, **page.get("personnages", {})}))
            dur = len(a) / SR
            lt.append((t - start, t - start + dur))
            subs.append((t, t + dur, re.sub(r"⟦([^⟧]*)⟧", r"/\1/", l.get("ecrit", l["dit"]))))
            audio += [a, np.zeros(int((l.get("pause", 0) + GAP_LINE) * SR), np.float32)]
            t += dur + l.get("pause", 0) + GAP_LINE
        audio.append(np.zeros(int(GAP_PAGE * SR), np.float32))
        t += GAP_PAGE
        timeline.append((page, start, t, lt))
    total = t

    if sheet:                                      # one thumbnail per page, at the end of its last line
        thumbs = [frame(p, lt[-1][1] - 0.01, lt, meta, (s + lt[-1][1]) / total, mapping).convert("RGB").resize((480, 270)) for p, s, e, lt in timeline]
        cols = 5
        rows = math.ceil(len(thumbs) / cols)
        sh = Image.new("RGB", (cols * 490 + 10, rows * 280 + 10), "#888")
        for i, th in enumerate(thumbs):
            sh.paste(th, (10 + i % cols * 490, 10 + i // cols * 280))
        sh.save(out / f"{key}-pages.png")
        print(f"{key}: {len(thumbs)} pages, about {total / 60:.1f} min -> {out / (key + '-pages.png')}")
        return

    wav = np.concatenate(audio)
    wav = (np.clip(wav / max(1e-6, np.abs(wav).max()) * 0.9, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(str(out / f"{key}.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR), w.writeframes(wav.tobytes())
    with open(out / f"{key}.srt", "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(subs, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")

    # 2. frames piped to ffmpeg, then the voice is muxed in
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(out / f"{key}.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", str(out / f"{key}.mp4")], stdin=subprocess.PIPE)
    n = int(total * FPS)
    k = 0
    for i in range(n):
        tt = i / FPS
        while k < len(timeline) - 1 and tt >= timeline[k][2]:
            k += 1
        page, s, e, lt = timeline[k]
        ff.stdin.write(frame(page, tt - s, lt, meta, tt / total, mapping).convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    (out / f"{key}.wav").unlink()
    print(f"{key}: {total / 60:.1f} min -> {out / (key + '.mp4')}")


if __name__ == "__main__":
    main()
