#!/usr/bin/env python3
"""Render a LONG 16:9 lesson video from tools/videos/long/<id>.json (made by script_long.py).

    python3 tools/videos/render.py a1-001 [--preview N]   -> tools/videos/out/<id>.mp4 (+ .srt, -scenes.png, -meta.json)
    python3 tools/videos/render.py a1-001 --sheet-only    -> tools/videos/out/<id>-scenes.png only (no voice, fast layout check)

Kokoro models: set JGLE_KOKORO_DIR to the folder holding kokoro-v1.0.onnx and voices-v1.0.bin (default: the
Actu-Basics checkout next to this repo, ../le-monde-en-chiffres/production/voix). They are not copied here:
download them with le-monde-en-chiffres/production/telecharger_voix.py; licences in that repo's docs/voice-licenses.md.

Own brand only (JG's Learning English logo + palette, Source Serif 4 + Inter). English voice only:
Kokoro `af_heart` (models: le-monde-en-chiffres/production/voix, see CLAUDE.md). French appears only
as on-screen captions. Every scene is animated: elements slide/fade in timed to the voice, mistakes
are struck through, questions get a countdown ring, a gold progress bar runs along the bottom.
"""
from __future__ import annotations

import json
import math
import os
import re

from icons import icon_for
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VOICES = Path(os.environ.get("JGLE_KOKORO_DIR") or HERE.parents[2] / "le-monde-en-chiffres" / "production" / "voix")
VOICE_FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")
W, H, FPS, SR = 1920, 1080, 30, 24000
LEAD, TAIL, SLIDE = 0.4, 0.8, 0.45
SPEED = 0.9            # Kokoro speed (pilot v1 used 0.95; JG asked for a slightly calmer pace)
# extra breathing room after the voice, at pedagogically important moments (new concept, model, contrast, prompt)
BEAT = {"section": 1.2, "formula": 1.0, "example": 0.8, "mistake": 1.4, "exercise": 1.2, "word": 0.8, "row": 0.6,
        "pron": 0.6, "tip": 0.8, "title": 0.6, "list": 0.8, "context": 0.6}

C = dict(forest="#173A36", ivory="#F7F5EF", gold="#C9A96E", sage="#A8B8A2", teal="#315C57",
         white="#FFFEFA", ink="#292D2B", grey="#777D77", wrong="#B97858", forest_deep="#0F2926",
         hl="#EFE3C8", wrong_bg="#F3E1D8", right_bg="#DCE7E1", listening="#7896A8", pron="#B97858", reading="#8FA58A", writing="#B98268", vocab="#C9A96E", memory="#547F80")
RING = None           # (cx, cy, r) of the countdown ring; the vertical Shorts renderer moves it
WS = [C["listening"], C["reading"], C["writing"], C["memory"], C["vocab"], C["pron"]]


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- fonts
SERIF = HERE / "fonts" / "SourceSerif4[opsz,wght].ttf"
SERIF_I = HERE / "fonts" / "SourceSerif4-Italic[opsz,wght].ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_I = "/usr/share/fonts/opentype/inter/Inter-Italic.otf"
_fc: dict = {}


def font(kind: str, size: int):
    k = (kind, size)
    if k not in _fc:
        if kind in ("serif", "serif_b", "serif_i"):
            f = ImageFont.truetype(str(SERIF_I if kind == "serif_i" else SERIF), size)
            try:
                f.set_variation_by_name("Semibold" if kind == "serif_b" else "Regular")
            except Exception:
                pass
        elif kind == "ipa":
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        else:
            f = ImageFont.truetype({"sans": INTER, "sans_b": INTER_SB, "sans_i": INTER_I}[kind], size)
        _fc[k] = f
    return _fc[k]


def wrap(text: str, f, width: int) -> list[str]:
    lines, cur = [], ""
    for word in str(text).split():
        t = (cur + " " + word).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def words_el(text, kind, size, color, width, spacing=1.25):
    """Animation primitive 'assemble': one element per word, with its position inside the wrapped block.
    Returns (list of (img, dx, dy, word), block height)."""
    f = font(kind, size)
    lh = int(size * spacing)
    out = []
    for i, line in enumerate(wrap(text, f, width)):
        x = 0.0
        for w in line.split():
            out.append((text_el(w, kind, size, color, 10 ** 5), int(x), i * lh, w))
            x += f.getlength(w + " ")
    n_lines = (out[-1][2] // lh + 1) if out else 1
    return out, n_lines * lh + int(size * 0.3)


def assemble(S, words, x, y, t0, t1, mode="slide"):
    """Reveal words in reading order between t0 and t1 (weighted by word length, like speech)."""
    lens = [len(w) + 2 for *_, w in words]
    tot, acc = sum(lens) or 1, 0
    times = []
    for (img, dx, dy, w), L in zip(words, lens):
        ti = t0 + (t1 - t0) * acc / tot
        S.add(img, x + dx, y + dy, ti, mode)
        times.append(ti)
        acc += L
    return times


def norm(w):
    return re.sub(r"[^a-z']", "", w.lower().replace("’", "'"))


_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"   # Noto Color Emoji, SIL OFL 1.1


def icon_img(emoji: str, size: int = 220, disc: str | None = None):
    """Illustration primitive: a Noto emoji on a soft disc (dual coding: word + picture)."""
    f = ImageFont.truetype(_EMOJI, 109)
    im = Image.new("RGBA", (160 * max(1, len(emoji)), 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), emoji, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    k = size * 0.62 / max(im.width, im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size - 1, size - 1), fill=disc or C["hl"])
    out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out


def text_el(text, kind, size, color, width, spacing=1.25, align="left"):
    """Pre-render wrapped text as an RGBA element."""
    if re.search(r"[\u0250-\u02af\u02d0]", text):   # IPA: Inter / Source Serif lack some symbols
        kind = "ipa"
    f = font(kind, size)
    lines = wrap(text, f, width)
    lh = int(size * spacing)
    w = int(max((f.getlength(l) for l in lines), default=1)) + 4
    im = Image.new("RGBA", (max(w, 1), max(lh * len(lines), 1) + int(size * 0.3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - f.getlength(l)) / 2 if align == "center" else 0
        d.text((x, i * lh), l, font=f, fill=color)
    return im


def pill(text, bg, fg, size=30, pad=(22, 10)):
    f = font("sans_b", size)
    w = int(f.getlength(text)) + 2 * pad[0]
    h = size + 2 * pad[1] + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg)
    d.text((pad[0], pad[1] - 2), text, font=f, fill=fg)
    return im


def card(w, h, fill=C["white"], radius=28, border=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w - 1, h - 1), radius=radius, fill=(0, 0, 0, 22))  # soft shadow
    d.rounded_rectangle((0, 0, w - 7, h - 11), radius=radius, fill=fill, outline=border, width=3 if border else 0)
    return im


# ---------------------------------------------------------------- voice
_kokoro = None


def tts(text: str) -> np.ndarray:
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(VOICES / "kokoro-v1.0.onnx"), str(VOICES / "voices-v1.0.bin"))
    t = clean_voice(text)
    if not t:
        return np.zeros(0, dtype=np.float32)
    if "⟦" in t:   # IPA sounds are spoken as raw phonemes, the rest is phonemized normally
        ph = []
        for i, part in enumerate(re.split(r"⟦([^⟧]*)⟧", t)):
            part = part.strip()
            if part:
                ph.append(part if i % 2 else _kokoro.tokenizer.phonemize(part, "en-us"))
        a, sr = _kokoro.create(" ".join(ph), voice="af_heart", speed=SPEED, lang="en-us", is_phonemes=True)
    else:
        a, sr = _kokoro.create(t, voice="af_heart", speed=SPEED, lang="en-us")
    assert sr == SR
    return a.astype(np.float32)


def clean_voice(t: str) -> str:
    def ipa(m):                                    # IPA is voiced as phonemes (see tts)
        return f"⟦{m.group(1)}⟧"
    t = re.sub(r"/([^/\s]{1,12})/", ipa, str(t))
    t = t.replace("___", "blank").replace(" / ", ", or ").replace("/", " or ")
    t = re.sub(r"[“”«»]", '"', t).replace("’", "'")
    t = re.sub(r"\s*·\s*", ", ", t)
    t = t.replace("→", "becomes").replace("≠", "is not").replace("✗", "").replace("✓", "")
    t = re.sub(r"\.,", ",", t)
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- scene layout
class Scene:
    def __init__(self, dark=False):
        self.dark = dark
        self.variant = "open"          # dark background composition: open | close | section
        self.els: list[tuple] = []     # (img, x, y, t_in, mode)
        self.draws: list = []          # per-frame vector animation drawn over the elements
        self.under: list = []          # highlights drawn under the elements: (x, y, w, h, t_in, t_out, colour)

    def mark(self, x, y, w, h, t_in, t_out=1e9, colour=None):
        """Animation primitive 'highlight': a soft marker that sweeps in under a word, a cell or a line."""
        self.under.append((int(x), int(y), int(w), int(h), t_in, t_out, colour or C["hl"]))

    def add(self, img, x, y, t_in=0.0, mode="slide"):
        self.els.append((img, int(x), int(y), t_in, mode))
        return img


STAGES = [("goals", "Goals"), ("warmup", "Warm-up"), ("model", "Listen"), ("understand", "Understand"),
          ("notice", "Notice"), ("mistakes", "Mistakes"), ("practice", "Practice"), ("transfer", "Real life"),
          ("check", "Quick check"), ("recap", "Recap")]


def chrome(base: Image.Image, meta: dict, dark: bool, stage: str | None = None):
    logo = meta["logo_dark" if dark else "logo_light"]
    base.alpha_composite(logo, (60, 40))
    lab = meta["label"]
    f = font("sans", 26)
    d = ImageDraw.Draw(base)
    d.text((W - 60 - f.getlength(lab), 50), lab, font=f, fill=C["sage"] if dark else C["grey"])
    keys = [k for k, _ in STAGES]
    if stage in keys:   # the lesson map: one dot per stage, the current one filled and named
        i = keys.index(stage)
        name = dict(STAGES)[stage]
        fb = font("sans_b", 24)
        x1 = W - 60
        d.text((x1 - fb.getlength(name), 92), name, font=fb, fill=C["gold"] if dark else C["teal"])
        x = x1 - fb.getlength(name) - 30 - 22 * len(keys)
        for j in range(len(keys)):
            cx = x + j * 22
            col = C["gold"] if j == i else (C["sage"] if j < i else (C["forest_deep"] if dark else "#DAD8CF"))
            r = 7 if j == i else 5
            d.ellipse((cx - r, 106 - r, cx + r, 106 + r), fill=col)


def stagger(n, start, end):
    if n <= 1:
        return [start]
    return [start + (end - start) * i / (n - 1) for i in range(n)]


def layout(sc: dict, sp: list[float], meta: dict, history: list) -> Scene:
    """sp = [start, end] times (s) of each speech part inside the scene."""
    k = sc["kind"]
    s0, s_end = sp[0][0], sp[-1][1]
    dark = k in ("greeting", "heading", "signoff", "formula")
    S = Scene(dark)
    S.variant = {"greeting": "open", "signoff": "close"}.get(k, "section")
    tx = 160
    if k == "greeting":
        logo = meta["logo_big_dark"]
        S.add(logo, (W - logo.width) / 2, 170, 0.0, "fade")
        el = text_el(sc["text"], "serif", 58, C["ivory"], 1300, align="center")
        S.add(el, (W - el.width) / 2, 640, s0 + 0.3)
    elif k == "hook":
        S.add(pill("Can you say this?", C["gold"], C["forest"], 30), tx, 180, 0.0)
        y = 290
        n_all = max(len(sc["voice"].split()), 1)
        acc = 0
        for idx, (who, line) in enumerate(sc["lines"]):
            side = sc["speakers"].index(who) % 2 if who in sc["speakers"] else idx % 2
            el = bubble_img(who, line, side, faded=False)
            t_in = s0 + (s_end - s0) * acc / n_all
            acc += len(line.split())
            t_out = s0 + (s_end - s0) * acc / n_all
            bx = 160 if side == 0 else W - 160 - el.width
            S.add(el, bx, y, t_in, "pop")
            S.draws.append(("speak", bx + el.width + 24 if side == 0 else bx - 60, y + el.height / 2, t_in, t_out))
            y += el.height + 30
        S.draws.append(("qmark", W / 2, y + 150, t_out + 0.2))
    elif k == "title":
        S.add(pill(f"{sc['level']} · {sc['num']}", C["gold"], C["forest"], 34), tx, 250, 0.0)
        t = text_el(sc["title"], "serif_b", 96, C["forest"], 1500)
        S.add(t, tx, 340, 0.15)
        y = 340 + t.height + 10
        fr = text_el("FR · " + sc["title_fr"], "sans_i", 36, C["teal"], 1500)
        S.add(fr, tx, y, 0.4)
        intro = text_el(sc["intro"], "sans", 40, C["ink"], 1450, 1.4)
        S.add(intro, tx, y + fr.height + 50, s0 + (s_end - s0) * 0.25)
    elif k == "list":
        S.add(text_el(sc["heading"], "serif_b", 72, C["forest"], 1500), tx, 190, 0.0)
        S.add(text_el("FR · " + sc["heading_fr"], "sans_i", 32, C["teal"], 1500), tx, 290, 0.2)
        y = 380
        items = sc["items"]
        times = stagger(len(items), s0 + 1.2, s0 + (s_end - s0) * 0.8)
        size = 38 if len(items) <= 4 else 32
        for it, ti in zip(items, times):
            el = text_el(it, "sans", size, C["ink"], 1450, 1.35)
            dot = Image.new("RGBA", (22, 22), (0, 0, 0, 0))
            ImageDraw.Draw(dot).ellipse((0, 0, 21, 21), fill=C["gold"])
            S.add(dot, tx, y + size * 0.35, ti)
            S.add(el, tx + 50, y, ti)
            y += el.height + 26
    elif k == "formula":
        S.add(text_el("The key pattern", "sans_b", 34, C["gold"], 1500), tx, 260, 0.0)
        parts = [p.strip() for p in re.split(r"\s*·\s*", sc["text"]) if p.strip()]
        times = stagger(len(parts), s0 + 0.8, s0 + (s_end - s0) * 0.85)
        y = 340
        size = 64 if len(parts) <= 5 else 52
        subj_w = max(font("serif_b", size).getlength(" ".join(p.split()[:-1])) for p in parts) + 40
        for p, ti in zip(parts, times):
            words = p.split()
            if len(words) >= 2:   # shape primitive 'link': subject  --arrow-->  verb form
                sj = S.add(text_el(" ".join(words[:-1]), "serif_b", size, C["ivory"], 1000), tx, y, ti)
                vb = text_el(words[-1], "serif_b", size, C["gold"], 600)
                ax = tx + subj_w
                S.draws.append(("arrow", ax, y + size * 0.62, ax + 110, ti + 0.25))
                S.add(vb, ax + 150, y, ti + 0.55)
                y += sj.height + 18
            else:
                el = S.add(text_el(p, "serif_b", size, C["ivory"], 1600), tx, y, ti)
                y += el.height + 18
    elif k == "section":
        col = WS[(sc.get("index", 1) - 1) % len(WS)]
        bar = Image.new("RGBA", (14, 150), col)
        S.add(bar, tx - 50, 175, 0.0, "fade")
        h = text_el(sc["heading"], "serif_b", 68, C["forest"], 1500)
        S.add(h, tx, 170, 0.0)
        fr = text_el("FR · " + sc["heading_fr"], "sans_i", 32, C["teal"], 1500)
        S.add(fr, tx, 180 + h.height, 0.2)
        y = 220 + h.height + fr.height
        body = sc["body"]
        times = stagger(len(body), s0 + 0.6, s0 + (s_end - s0) * 0.6)
        for b, ti in zip(body, times):
            el = text_el(b, "sans", 38, C["ink"], 1550, 1.4)
            S.add(el, tx, y, ti)
            y += el.height + 30
    elif k == "row":
        S.add(text_el(sc["heading"], "sans_b", 30, C["teal"], 1500), tx, 170, 0.0, "fade")
        # a long cell wraps: each row takes the height of its text, so rows never overlap
        size = 54
        els = [text_el(cell, "serif_b", size, C["forest"], 1050) for cell in sc["cells"]]
        if sum(max(110, el.height + 40) for el in els) > 760:      # keep the card on screen
            size = 44
            els = [text_el(cell, "serif_b", size, C["forest"], 1050) for cell in sc["cells"]]
        steps = [max(110, el.height + 40) for el in els]
        c = card(1600, 70 + sum(steps))
        S.add(c, tx, 240, 0.0, "bg")
        y = 290
        lens = [len(f"{h} {c}".split()) for h, c in zip(sc["heads"], sc["cells"])]   # cells follow the voice
        times = [s0 + (s_end - s0) * sum(lens[:i]) / max(sum(lens), 1) for i in range(len(lens))]
        ends = times[1:] + [s_end + 0.4]
        for hd, el, step, ti, te in zip(sc["heads"], els, steps, times, ends):
            if hd:
                S.add(text_el(hd, "sans_b", 30, C["grey"], 420), tx + 60, y + 14, ti)
            S.add(el, tx + 520, y, ti)
            S.mark(tx + 520, y - 6, el.width, el.height + 4, ti, te)
            y += step
    elif k in ("example", "pron", "tip", "context", "model"):
        label = {"example": "Example", "pron": "Pronunciation", "tip": "Tip", "context": "The situation", "model": "Example answer"}[k]
        col = {"example": C["teal"], "pron": C["pron"], "tip": C["gold"], "context": C["listening"], "model": C["writing"]}[k]
        S.add(pill(label, col, C["white"], 30), tx, 200, 0.0)
        main = sc.get("sentence") or sc.get("text")
        big = k == "example"
        if big:
            words, hgt = words_el(main, "serif_b", 76, C["forest"], 1250, 1.3)
            assemble(S, words, tx, 300, s0, s0 + (s_end - s0) * 0.85)
            y = 300 + hgt + 30
        else:
            el = text_el(main, "sans", 56 if k == "pron" else 44, C["ink"], 1550, 1.3)
            S.add(el, tx, 300, 0.15)
            y = 300 + el.height + 30
        if sc.get("note"):
            S.add(text_el(sc["note"], "sans_i", 36, C["teal"], 1500), tx, y, s_end + 0.2 if big else s0 + 0.4)
        # incidental words only illustrate concrete A1-A2 sentences; from B1, idioms and abstractions get no picture
        ic = icon_for(main) if k in ("example", "context") and meta.get("level") in ("a1", "a2") else None
        if ic:
            S.add(icon_img(ic, 240), W - 160 - 240, 260, s0 + 0.2, "pop")
        if sc.get("pause", 0) >= 2 and k in ("example", "pron"):
            S.draws.append(("repeat", s_end + 0.2, s_end + sc["pause"]))
    elif k == "heading":
        el = text_el(sc["text"], "serif_b", 110, C["ivory"], 1600, align="center")
        S.add(el, (W - el.width) / 2, 380, 0.0)
        fr = text_el("FR · " + sc["text_fr"], "sans_i", 40, C["gold"], 1600, align="center")
        S.add(fr, (W - fr.width) / 2, 400 + el.height, 0.3)
    elif k == "mistake":
        S.add(pill("Common mistake", C["wrong"], C["white"], 30), tx, 180, 0.0)
        wr = text_el(sc["wrong"], "serif_b", 66, C["wrong"], 1550)
        S.add(wr, tx, 270, 0.1)
        S.mark(tx, 268, wr.width, wr.height, 0.1, 1e9, C["wrong_bg"])
        n_all = max(len(sc["voice"].split()), 1)
        n_not = len(("Not: " + sc["wrong"]).split())
        n_say = n_not + len(("Say: " + sc["right"]).split())
        t_say = s0 + (s_end - s0) * n_not / n_all
        t_why = s0 + (s_end - s0) * n_say / n_all
        S.draws.append(("strike", tx, 270, wr, t_say - 0.4))
        words, hgt = words_el("✓ " + sc["right"], "serif_b", 66, C["teal"], 1550)
        yr = 300 + wr.height
        assemble(S, words, tx, yr, t_say + 0.15, max(t_say + 0.4, t_why - 0.3))
        last = max((dx + im.width for im, dx, dy, w in words if dy == 0), default=0)
        S.mark(tx, yr - 2, last, min(hgt, 96), t_why - 0.2, 1e9, C["right_bg"])
        y = 340 + wr.height + hgt
        S.add(text_el(sc["why"], "sans", 36, C["ink"], 1500, 1.35), tx, y, t_why)
        S.add(text_el("FR · " + sc["why_fr"], "sans_i", 30, C["teal"], 1500, 1.3), tx, y + 120, t_why + 0.6)
    elif k == "bubble":
        speakers = sc.get("speakers") or [sc["who"]]
        side = speakers.index(sc["who"]) % 2 if sc["who"] in speakers else 0
        y = 200
        for (who, line, sd) in history[-3:]:
            el = bubble_img(who, line, sd, faded=True)
            S.add(el, 160 if sd == 0 else W - 160 - el.width, y, 0.0, "none")
            y += el.height + 18
        el = bubble_img(sc["who"], sc["line"], side, faded=False)
        bx = 160 if side == 0 else W - 160 - el.width
        S.add(el, bx, y, 0.0, "pop")
        S.draws.append(("speak", bx + el.width + 24 if side == 0 else bx - 60, y + el.height / 2, s0, s_end))
        if sc.get("repeat"):
            S.add(pill("Listen and repeat", C["gold"], C["forest"], 26), W - 460, 130, 0.0, "fade")
            S.draws.append(("repeat", s_end + 0.2, s_end + sc["pause"]))
        history.append((sc["who"], sc["line"], side))
    elif k == "nuance":
        S.add(pill("Both correct: different use", C["memory"], C["white"], 30), tx, 180, 0.0)
        n_all = max(len(sc["voice"].split()), 1)
        t_b = s0 + (s_end - s0) * (3 + len(sc["a"].split())) / n_all
        t_w = s0 + (s_end - s0) * (3 + len(sc["a"].split()) + len(sc["b"].split())) / n_all
        for j, (txt, ti) in enumerate([(sc["a"], s0 + 0.6), (sc["b"], t_b)]):
            c = card(760, 260, C["white"])
            dd = ImageDraw.Draw(c)
            for li, l in enumerate(wrap("✓ " + txt, font("serif_b", 46), 680)[:3]):
                dd.text((40, 40 + li * 60), l, font=font("serif_b", 46), fill=C["teal"])
            S.add(c, tx + j * 840, 270, ti)
        S.add(text_el(sc["why"], "sans", 38, C["ink"], 1550, 1.35), tx, 590, t_w)
        S.add(text_el("FR · " + sc["why_fr"], "sans_i", 30, C["teal"], 1500, 1.3), tx, 740, t_w + 0.6)
    elif k == "word":
        S.add(pill("Words to remember", C["vocab"], C["forest"], 28), tx, 190, 0.0)
        wd = text_el(sc["word"], "serif_b", 110, C["forest"], 1300)
        S.add(wd, tx, 260, 0.1)
        ic = icon_for(sc["word"])          # the head word only: an idiom's example words would mislead
        if ic:
            S.add(icon_img(ic, 280), W - 160 - 280, 230, s0 + 0.3, "pop")
        y = 270 + wd.height
        S.add(text_el(sc["definition"], "sans", 42, C["ink"], 1500), tx, y, s0 + 0.6)
        t_ex = s0 + (s_end - s0) * 0.45
        words, hgt = words_el("“" + sc["example"] + "”", "serif_i", 50, C["teal"], 1500)
        times = assemble(S, words, tx, y + 90, t_ex, t_ex + (s_end - t_ex) * 0.8, "fade")
        target = norm(sc["word"].split()[0])
        for (im, dx, dy, w), ti in zip(words, times):
            if target and norm(w).startswith(target[: max(3, len(target) - 1)]):
                S.mark(tx + dx, y + 88 + dy, im.width - 4, 62, s_end - 0.1)
        S.add(text_el("FR · " + sc["fr"], "sans_i", 32, C["grey"], 1500), tx, y + 200, s0 + 0.8)
    elif k in ("exercise", "open"):
        S.add(pill("Your turn", C["writing"], C["white"], 30), tx, 200, 0.0)
        if sc.get("title"):
            S.add(text_el(sc["title"], "serif_b", 64, C["forest"], 1500), tx, 280, 0.1)
        S.add(text_el(sc["instruction"], "sans", 44, C["ink"], 1500, 1.35), tx, 400, 0.3)
        if k == "open":
            S.draws.append(("timer", s_end + 0.2, s_end + sc["pause"]))
    elif k == "question":
        S.add(pill(sc.get("label", "Quick check"), C["gold"] if sc.get("label") == "Warm-up" else C["teal"],
                   C["forest"] if sc.get("label") == "Warm-up" else C["white"], 30), tx, 200, 0.0)
        q = sc["q"].replace("___", "_____")
        qy = 300
        if sc.get("instruction"):
            ins = S.add(text_el(sc["instruction"], "sans", 36, C["teal"], 1400, 1.3), tx, 280, 0.05)
            qy = 300 + ins.height + 10
        el = text_el(q, "serif_b", 70, C["forest"], 1400, 1.3)
        S.add(el, tx, qy, 0.1)
        t_ans = sp[-1][0]
        S.draws.append(("ring", sp[0][1] + 0.1, t_ans - 0.1))
        if sc.get("reveal", True):
            ans = S.add(text_el("→ " + sc["a"], "serif_b", 70, C["teal"], 1400), tx, qy + 20 + el.height, t_ans)
            S.mark(tx, qy + 16 + el.height, ans.width, min(ans.height, 96), t_ans + 0.3, 1e9, C["right_bg"])
        else:
            S.add(text_el("Keep your answer in mind. We'll check it later.", "sans_i", 40, C["teal"], 1400), tx, qy + 30 + el.height, t_ans)
    elif k == "closing":
        S.add(text_el("Keep going", "serif_b", 80, C["forest"], 1500), tx, 160, 0.0)
        c1 = card(760, 330, C["white"])
        d = ImageDraw.Draw(c1)
        d.text((50, 50), "Lesson + practice", font=font("sans_b", 34), fill=C["teal"])
        for i, l in enumerate(["Link in the description", "below this video"]):   # no URL in the video (JG, 15/11)
            d.text((50, 120 + i * 62), l, font=font("serif_b" if i == 0 else "sans", 42 if i == 0 else 32), fill=C["forest"] if i == 0 else C["grey"])
        S.add(c1, tx, 300, s0)
        c2 = card(760, 330, C["forest"])
        d = ImageDraw.Draw(c2)
        d.text((50, 50), "Next video", font=font("sans_b", 34), fill=C["gold"])
        d.text((50, 110), sc["next_key"], font=font("sans_b", 30), fill=C["sage"])
        for i, l in enumerate(wrap(sc["next_title"], font("serif_b", 48), 660)[:3]):
            d.text((50, 160 + i * 58), l, font=font("serif_b", 48), fill=C["ivory"])
        S.add(c2, tx + 820, 300, s0 + (s_end - s0) * 0.35)
        t_cta = s0 + (s_end - s0) * 0.62
        px = tx
        for i, lab in enumerate(["Like", "Comment", "Subscribe"]):
            pl = pill(lab, C["gold"] if i == 2 else C["teal"], C["forest"] if i == 2 else C["white"], 40, (40, 16))
            S.add(pl, px, 720, t_cta + i * 0.5, "pop")
            px += pl.width + 36
    elif k == "signoff":
        logo = meta["logo_big_dark"]
        S.add(logo, (W - logo.width) / 2, 160, 0.0, "fade")
        el = text_el(sc["text"], "serif", 62, C["ivory"], 1500, align="center")
        S.add(el, (W - el.width) / 2, 640, s0)
    else:
        S.add(text_el(sc.get("screen", ""), "sans", 44, C["ink"], 1500), tx, 300, 0.0)
    return S


def bubble_img(who, line, side, faded):
    f = font("sans", 40)
    lines = wrap(line, f, 1050)
    w = int(max(f.getlength(l) for l in lines)) + 80
    w = max(w, int(font("sans_b", 28).getlength(who)) + 80)
    h = 70 + 54 * len(lines) + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill = C["teal"] if side == 0 else C["white"]
    fg = C["white"] if side == 0 else C["forest"]
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=fill, outline=None if side == 0 else C["sage"], width=0 if side == 0 else 3)
    d.text((40, 18), who, font=font("sans_b", 28), fill=C["gold"] if side == 0 else C["teal"])
    for i, l in enumerate(lines):
        d.text((40, 66 + i * 54), l, font=f, fill=fg)
    if faded:
        a = np.array(im)
        a[..., 3] = (a[..., 3] * 0.35).astype(np.uint8)
        im = Image.fromarray(a)
    return im


# ---------------------------------------------------------------- frames
def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


_DARK = None


def _dark_base():
    """Deep teal gradient with a soft turquoise halo (computed once)."""
    global _DARK
    if _DARK is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = np.array(rgb(C["forest_deep"]), np.float32)
        b = np.array(rgb(C["forest"]), np.float32)
        tq = np.array(rgb("#2F7F78"), np.float32)
        k = np.clip((xx / W) * 0.55 + (1 - yy / H) * 0.45, 0, 1)[..., None]
        img = a + (b - a) * k
        for cx, cy, r, w in ((W * 0.82, H * 0.18, 700, 0.35), (W * 0.1, H * 0.95, 600, 0.18)):
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            img += (tq - img) * (w * np.exp(-(d / r) ** 2))[..., None]
        _DARK = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    return _DARK


def dark_bg(t: float, variant: str = "open") -> Image.Image:
    """Opening / closing / section background (direction chosen by JG, 15/11): translucent flowing
    ribbons in turquoise tones that drift slowly, plus one fine gold arc that draws itself."""
    fr = _dark_base().copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    flip = variant == "close"
    xs = np.linspace(-50, W + 50, 120)
    ribbons = [(0.30, 70, 90, "#3E9A90", 46, 0.0), (0.42, 110, 60, "#5FB3A6", 34, 1.7), (0.55, 60, 120, "#A8D5C8", 22, 3.1)]
    for base_y, amp, width, col, alpha, ph in ribbons:
        cy = H * (1 - base_y if flip else base_y) * (0.55 if variant == "section" else 1.0) + (0 if variant != "section" else H * 0.5)
        k = 2 * math.pi / (W * 1.3)
        top = cy + amp * np.sin(k * xs + ph + 0.12 * t) + (xs / W) * (-160 if not flip else 160)
        wid = width * (0.6 + 0.4 * np.sin(k * 1.7 * xs + ph * 2 + 0.08 * t))
        pts = list(zip(xs, top)) + list(zip(xs[::-1], (top + wid)[::-1]))
        r_, g_, b_ = rgb(col)
        d.polygon(pts, fill=(r_, g_, b_, alpha))
        d.line(list(zip(xs, top)), fill=(r_, g_, b_, min(255, alpha * 3)), width=2)
    # fine gold arc, traced progressively over the first 1.6 s
    p = ease(t / 1.6)
    if p > 0:
        cx, cy, r = (W * 0.5, H * 0.36, 300) if variant != "section" else (W * 0.5, H * 0.45, 520)
        if flip:          # closing: the arc traces the other way, framing the logo from above
            d.arc((cx - r, cy - r, cx + r, cy + r), 340 - 140 * p, 340, fill=rgb(C["gold"]) + (200,), width=3)
        else:
            d.arc((cx - r, cy - r, cx + r, cy + r), 200, 200 + 140 * p, fill=rgb(C["gold"]) + (200,), width=3)
    fr.alpha_composite(lay)
    return fr


def draw_frame(base: Image.Image, S: Scene, t: float, g: float) -> Image.Image:
    if S.dark:
        fr = dark_bg(t, S.variant)
        fr.alpha_composite(base)
    else:
        fr = base.copy()
    for img, x, y, t_in, mode in S.els:     # background cards first, so highlights sit on them
        if mode == "bg" and t >= t_in:
            p = ease((t - t_in) / SLIDE)
            a = np.array(img)
            a[..., 3] = (a[..., 3] * p).astype(np.uint8)
            fr.alpha_composite(Image.fromarray(a), (x, y))
    if S.under:
        du = ImageDraw.Draw(fr)
        for x, y, w, h, t_in, t_out, col in S.under:
            if t_in <= t <= t_out + 0.3:
                p = ease((t - t_in) / 0.4) * (1 - ease((t - t_out) / 0.3))
                if p > 0.02:
                    du.rounded_rectangle((x - 12, y, x - 12 + (w + 24) * min(1.0, ease((t - t_in) / 0.4)), y + h), radius=12, fill=col)
    for img, x, y, t_in, mode in S.els:
        if t < t_in or mode == "bg":
            continue
        p = ease((t - t_in) / SLIDE) if mode != "none" else 1.0
        if p >= 1.0:
            fr.alpha_composite(img, (x, y))
            continue
        im = img
        if mode == "pop":
            sc = 0.85 + 0.15 * p
            im = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))))
            x2, y2 = x + (img.width - im.width) // 2, y + (img.height - im.height) // 2
        else:
            x2, y2 = x, y + (0 if mode == "fade" else int(24 * (1 - p)))
        a = np.array(im)
        a[..., 3] = (a[..., 3] * p).astype(np.uint8)
        fr.alpha_composite(Image.fromarray(a), (x2, y2))
    d = ImageDraw.Draw(fr)
    for spec in S.draws:
        if spec[0] == "strike":
            _, x, y, wr, t0 = spec
            p = ease((t - t0) / 0.5)
            if p > 0:
                f = font("serif_b", 66)
                first = wrap_first_width(wr)
                yy = y + 40
                d.line((x - 6, yy, x - 6 + first * p, yy), fill=C["wrong"], width=7)
        elif spec[0] == "arrow":   # shape primitive: an arrow that draws itself from left to right
            _, x0, y0, x1, t0 = spec
            p = ease((t - t0) / 0.35)
            if p > 0:
                xe = x0 + (x1 - x0) * p
                d.line((x0, y0, xe, y0), fill=C["gold"], width=6)
                if p > 0.6:
                    d.polygon([(xe + 4, y0), (xe - 18, y0 - 13), (xe - 18, y0 + 13)], fill=C["gold"])
        elif spec[0] == "qmark":   # shape primitive: a question disc that appears, then breathes gently
            _, cx, cy, t0 = spec
            if t >= t0:
                p = ease((t - t0) / 0.4)
                r = (70 + 4 * math.sin((t - t0) * 3)) * p
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C["gold"])
                if p > 0.7:
                    f = font("serif_b", 96)
                    d.text((cx - f.getlength("?") / 2, cy - 62), "?", font=f, fill=C["forest"])
        elif spec[0] == "speak":
            _, x, y, t0, t1 = spec
            if t0 <= t <= t1:
                for i in range(3):   # three small bars that breathe while the line is spoken
                    hh = 10 + 12 * abs(math.sin(t * 5 + i * 1.1))
                    d.rounded_rectangle((x + i * 14, y - hh / 2, x + i * 14 + 8, y + hh / 2), radius=4, fill=C["gold"])
        elif spec[0] in ("ring", "repeat", "timer"):
            _, t0, t1 = spec
            if t0 <= t <= t1 + 0.3 and t1 > t0:
                p = min(1.0, (t - t0) / (t1 - t0))
                if spec[0] == "ring":
                    cx, cy, r = RING or (W - 260, 540, 90)
                    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=C["sage"], width=14)
                    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - p), fill=C["gold"], width=14)
                    n = str(max(0, math.ceil((t1 - t))))
                    f = font("sans_b", 70)
                    d.text((cx - f.getlength(n) / 2, cy - 44), n, font=f, fill=C["forest"])
                elif spec[0] == "repeat":
                    f = font("sans_b", 36)
                    tw = f.getlength("Your turn: repeat")
                    g = 6 * (1 + math.sin(t * 6))
                    cx, cy = W - 200 - tw / 2, H - 220
                    d.rounded_rectangle((cx - tw / 2 - 40 - g, cy - 38 - g, cx + tw / 2 + 40 + g, cy + 38 + g), radius=46, fill=C["gold"])
                    d.text((cx - tw / 2, cy - 22), "Your turn: repeat", font=f, fill=C["forest"])
                else:
                    x0, y0, x1 = 160, H - 230, W - 160
                    d.rounded_rectangle((x0, y0, x1, y0 + 18), radius=9, fill=C["sage"])
                    d.rounded_rectangle((x0, y0, x0 + (x1 - x0) * (1 - p), y0 + 18), radius=9, fill=C["gold"])
                    d.text((x0, y0 - 56), "Pause the video if you need more time", font=font("sans_i", 32), fill=C["teal"])
    d.rectangle((0, H - 10, int(W * g), H), fill=C["gold"])
    return fr


def wrap_first_width(img):
    return img.width - 4


# ---------------------------------------------------------------- main
def one_line_cues(a, b, text, maxc=84):
    """Subtitle cues of at most two lines (maxc characters in all; JG, 2026-11-16): whole sentences stay
    together while they fit, only long blocks are cut (at punctuation when possible). Each cue is timed
    by its share of the characters and shown on two balanced lines when longer than one line."""
    def cut_long(sent):
        k = -(-len(sent) // maxc)                      # number of pieces, each about the same length
        words, out, cur = sent.split(), [], []
        target = len(sent) / k
        for w in words:
            cur.append(w)
            ln = len(" ".join(cur))
            if len(out) < k - 1 and (ln >= target or (w[-1] in ",;:" and ln >= target * 0.7)):
                out.append(" ".join(cur)); cur = []
        if cur:
            out.append(" ".join(cur))
        return out
    pieces = []
    for sent in re.split(r"(?<=[.?!…])\s+", text.strip()):
        pieces += [sent] if len(sent) <= maxc else cut_long(sent)
    groups = []
    for p in pieces:
        if groups and len(groups[-1]) + 1 + len(p) <= maxc:
            groups[-1] += " " + p
        else:
            groups.append(p)
    tot = sum(len(g) for g in groups) or 1
    out, t = [], a
    for g in groups:
        d = (b - a) * len(g) / tot
        out.append((t, t + d, two_lines(g)))
        t += d
    return out


def two_lines(txt, width=42):
    """Break a cue into two balanced lines when it is longer than one line."""
    if len(txt) <= width:
        return txt
    words = txt.split()
    best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:])))
                                                   - (4 if words[k - 1][-1] in ",;:.?!" else 0))
    return " ".join(words[:best]) + "\n" + " ".join(words[best:])


def pad_cues(cues, least=1.0):
    """Keep a very short cue on screen up to `least` seconds when the next cue has not started yet."""
    out = []
    for i, (a, b, t) in enumerate(cues):
        nxt = cues[i + 1][0] if i + 1 < len(cues) else b + least
        out.append((a, max(b, min(a + least, nxt)), t))
    return out


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    key = sys.argv[1]
    preview = int(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
    scenes = json.loads((HERE / "long" / f"{key}.json").read_text(encoding="utf-8"))
    sheet_only = "--sheet-only" in sys.argv
    subs_only = "--subs-only" in sys.argv   # real voice timings, writes only the .srt (no frames, meta unchanged)
    if preview:
        scenes = scenes[:preview] + scenes[-2:]
    missing = [f for f in VOICE_FILES if not (VOICES / f).is_file()]
    if missing and not sheet_only:
        raise SystemExit(f"Kokoro models missing in {VOICES}: {', '.join(missing)}. "
                         "Set JGLE_KOKORO_DIR or run le-monde-en-chiffres/production/telecharger_voix.py.")
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    en = json.loads((ROOT / "tools/data/en/lessons" / f"{key}.json").read_text(encoding="utf-8"))
    lvl, num = key.split("-")
    meta = {
        "label": f"{lvl.upper()} · {num} · {en['titre']}",
        "level": lvl,
        "logo_light": Image.open(ROOT / "tools/brand/logo-light-96.png").convert("RGBA"),
        "logo_dark": Image.open(ROOT / "tools/brand/logo-dark-96.png").convert("RGBA"),
        "logo_big_dark": Image.open(ROOT / "tools/brand/logo-dark-512.png").convert("RGBA").resize((400, 400)),
    }
    # 1. voice + timing
    audio, timeline, subs, t = [], [], [], 0.0
    for i, sc in enumerate(scenes):
        parts = sc["voice"].split(" … ") if sc["kind"] == "question" else [sc["voice"]]
        segs, cur = [], LEAD
        chunks = [np.zeros(int(LEAD * SR), np.float32)]
        for j, ptxt in enumerate(parts):
            a = np.zeros(int(len(ptxt.split()) / 2.3 * SR), np.float32) if sheet_only else tts(ptxt)
            segs.append((cur, cur + len(a) / SR))
            subs += one_line_cues(t + cur, t + cur + len(a) / SR, re.sub(r"[⟦⟧]", "/", clean_voice(ptxt)))   # IPA shown as /…/
            chunks.append(a)
            cur += len(a) / SR
            if j < len(parts) - 1:          # question: think time BETWEEN question and answer
                chunks.append(np.zeros(int(sc["pause"] * SR), np.float32))
                cur += sc["pause"]
        if len(parts) == 1 and sc.get("pause"):
            chunks.append(np.zeros(int(sc["pause"] * SR), np.float32))
            cur += sc["pause"]
        tail = TAIL + BEAT.get(sc["kind"], 0.0)
        chunks.append(np.zeros(int(tail * SR), np.float32))
        cur += tail
        clip = np.concatenate(chunks)
        n_frames = int(round(len(clip) / SR * FPS))
        clip = np.pad(clip, (0, max(0, int(n_frames * SR / FPS) - len(clip))))[: int(n_frames * SR / FPS)]
        audio.append(clip)
        timeline.append((sc, segs, n_frames))
        t += n_frames / FPS
        print(f"voice {i + 1}/{len(scenes)} {sc['kind']} {n_frames / FPS:.1f}s", flush=True)
    total = sum(n for *_, n in timeline)
    pcm = (np.clip(np.concatenate(audio), -1, 1) * 32767).astype("<i2")
    wav = out / f"{key}.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    with open(out / f"{key}.srt", "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(pad_cues(subs), 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")
    if subs_only:
        print("OK", out / f"{key}.srt")
        return
    if sheet_only:
        thumbs = [render_scene(sc, segs, n, meta, [], n - 1, 0.5) for sc, segs, n in timeline]
        save_sheet(thumbs, out / f"{key}-scenes.png")
        print("OK", out / f"{key}-scenes.png", f"estimated {total / FPS:.0f}s")
        return
    # 2. frames -> ffmpeg
    mp4 = out / f"{key}{'-preview' if preview else ''}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4)],
                          stdin=subprocess.PIPE)
    history: list = []
    thumbs: list = []
    done = 0
    prev_kind = None
    for sc, segs, n in timeline:
        if sc["kind"] != "bubble":
            history = []
        elif prev_kind == "heading":
            history = []
        prev_kind = sc["kind"]
        S = layout(sc, segs, meta, history)
        base = Image.new("RGBA", (W, H), (0, 0, 0, 0) if S.dark else C["ivory"])   # dark: animated ribbons, see dark_bg
        if sc["kind"] not in ("greeting", "signoff"):
            chrome(base, meta, S.dark, sc.get("stage"))
        static_until = max([e[3] + SLIDE for e in S.els] + [u[4] + 0.5 for u in S.under]
                           + [u[5] + 0.4 for u in S.under if u[5] < 1e8] + [0])
        cache = None
        for fi in range(n):
            tt = fi / FPS
            g = (done + fi) / total
            if tt > static_until and not S.draws and not S.dark:
                if cache is None:
                    cache = draw_frame(base, S, tt, g).convert("RGB")
                fr = cache.copy()
                ImageDraw.Draw(fr).rectangle((0, H - 10, int(W * g), H), fill=C["gold"])
            else:
                fr = draw_frame(base, S, tt, g).convert("RGB")
            ff.stdin.write(fr.tobytes())
            if fi == n - 1:
                thumbs.append(fr.resize((W // 5, H // 5)))
        done += n
        print(f"frames {done}/{total}", flush=True)
    ff.stdin.close()
    ff.wait()
    save_sheet(thumbs, out / f"{key}{'-preview' if preview else ''}-scenes.png")
    starts, acc = [], 0
    for sc, segs, n in timeline:
        starts.append({"i": len(starts), "kind": sc["kind"], "stage": sc.get("stage"), "start_s": round(acc / FPS, 2)})
        acc += n
    if not preview:   # real timings: used by tools/videos/quiz.py for YouTube quiz timestamps
        (out / f"{key}-meta.json").write_text(json.dumps({"id": key, "duration_s": round(total / FPS, 1), "scenes": starts,
                                                           "voice": f"Kokoro af_heart {SPEED}"}, indent=1))
    print("OK", mp4, f"{total / FPS:.1f}s")


def render_scene(sc, segs, n, meta, history, fi, g):
    S = layout(sc, segs, meta, history)
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0) if S.dark else C["ivory"])   # dark: animated ribbons, see dark_bg
    if sc["kind"] not in ("greeting", "signoff"):
        chrome(base, meta, S.dark, sc.get("stage"))
    return draw_frame(base, S, fi / FPS, g).convert("RGB").resize((W // 5, H // 5))


def save_sheet(thumbs, path, cols=6):
    """Contact sheet: the last frame of every scene, numbered, to check layout and overflow."""
    tw, th = W // 5, H // 5
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 8) + 8), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(thumbs):
        x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 8)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th - 18), str(i), font=font("sans_b", 14), fill=(200, 60, 60))
    sheet.save(path)


if __name__ == "__main__":
    main()
