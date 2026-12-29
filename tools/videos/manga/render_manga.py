#!/usr/bin/env python3
"""Render a manga lesson video (16:9) from its storyboard (charter tools/videos/CHARTE-VIDEOS.md).

    python3 tools/videos/manga/render_manga.py a1-001              -> tools/videos/out/<id>.mp4 + .srt
    python3 tools/videos/manga/render_manga.py a1-001 --sheet-only -> tools/videos/out/<id>-pages.png (no voice, layout check)

Storyboard: tools/videos/manga/storyboards/<id>.json (storyboard.py). Sprites: assets/personnages/manga/.
Voice: English only, voice per character from casting.json: Kokoro (JGLE_KOKORO_DIR = folder with
kokoro-v1.0.onnx and voices-v1.0.bin), or Chatterbox for John and Marvette ("chatterbox:<reference voice>",
JGLE_CHATTERBOX_PYTHON = Python of its own environment, server chatterbox_server.py). Renders run on GitHub Actions only (render-videos.yml, engine=manga).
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
SPEED = 1.0                    # Kokoro at its natural pace, then slowed without changing the pitch (atempo)
# Slower voice (JG, 2026-12-14, 12:43 and 12:51): exactly as in Actu-Basics (tts.yaml "debit" 0.9, DEC-058:
# atempo after synthesis). Longer breaths between lines and pages, so the learner can follow.
DEBIT = {"A1": 0.9, "A2": 0.9, "B1": 0.9, "B2": 0.9, "C1": 0.9}
GAP_LINE, GAP_PAGE = 0.6, 1.1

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
MIN_GAP = 760            # narrowest dialogue bubble between two characters (JG, 2026-12-25)
BUBBLE_TEXT, SIDE_TEXT = 50, 40   # bubble text sizes (JG, 2026-12-25: "les bulles étaient généralement très petites"; before: 40 and 32)
PLACEHOLDER = ["voisine-tresses-pied", "voisin-lunettes-pied", "voisine-ainee-pied", "voisin-chemise-jaune-pied"]


def sprite(name: str, height: int, flip: bool = False) -> Image.Image:
    k = (name, height, flip)
    if k not in _sprites:
        p = SPRITES / f"{name}.png"
        im = Image.open(p).convert("RGBA") if p.is_file() else Image.new("RGBA", (10, 10))
        r = height / im.height
        im = im.resize((max(1, int(im.width * r)), height), Image.LANCZOS)
        _sprites[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _sprites[k]


def variants(name: str) -> list[str]:
    """Mouth and eye states drawn for this sprite, as in Actu-Basics: <name>--parle (mouth half open), <name>--a
    (mouth open on "a"), <name>--cligne (eyes closed), same canvas as <name> (decoupe.py expressions)."""
    return [v for v in ("parle", "a", "cligne") if (SPRITES / f"{name}--{v}.png").is_file()]


# Voice loudness per video frame (0 = silence, 1 = loud), smoothed over three frames, and the current frame time:
# the mouth opens with the syllables instead of a fixed rhythm (JG, 2026-12-15).
_ENV = None
_TT = 0.0


def voice_envelope(wav: np.ndarray, n: int) -> np.ndarray:
    hop = SR / FPS
    env = np.array([math.sqrt(float(np.mean(np.square(wav[int(i * hop): int((i + 1) * hop)])))) if int(i * hop) < len(wav) else 0.0
                    for i in range(n)], np.float32)
    voiced = env[env > 0.01]
    ref = float(np.percentile(voiced, 90)) if len(voiced) else 1.0
    env = np.clip(env / max(ref, 1e-4), 0, 1)
    return np.convolve(env, np.ones(3, np.float32) / 3, mode="same")


def alive(name: str, height: int, t: float, talking: bool, flip: bool = False) -> Image.Image:
    """The character lives: while talking the mouth opens and closes (about 9 changes per second) and between
    lines the eyes blink every 3.7 s, when the drawing has its variants (JG, 2026-12-14: the mouths must move)."""
    vs = variants(name)
    state = ""
    if talking and ("parle" in vs or "a" in vs):
        if _ENV is not None:                     # mouth follows the voice (JG, 2026-12-15: mouths moved oddly)
            e = float(_ENV[min(len(_ENV) - 1, max(0, int(_TT * FPS)))])
            state = "" if e < 0.18 else ("parle" if e < 0.55 or "a" not in vs else "a")
        else:                                    # layout preview without voice
            seq = [("parle", "a", "parle", "")[(sum(map(ord, name)) * 7 + i * 3) % 4] for i in range(64)]
            state = seq[int(t * 9) % 64]
        state = state if (state in vs or not state) else ("parle" if "parle" in vs else "")
    elif "cligne" in vs and (t + 0.9) % 3.7 < 0.14:
        state = "cligne"
    base = sprite(f"{name}--{state}" if state else name, height, flip)
    k = round(math.sin(2 * math.pi * t / 2.4) * 4) / 4              # breathing: 1.5 % taller and back, feet fixed
    key = (name, height, flip, state, k)
    if key not in _breath:
        h2 = round(base.height * (1 + 0.015 * k))
        im = Image.new("RGBA", (base.width, base.height + 12), (0, 0, 0, 0))
        im.alpha_composite(base.resize((base.width, h2), Image.BILINEAR), (0, base.height + 12 - h2))
        _breath[key] = im
    return _breath[key]


_breath: dict = {}


def chunks(text: str, limit: int = 78) -> list[str]:
    """A long line is shown in short pieces, one after the other, so the bubble stays small (JG, 2026-12-14:
    no big bubbles). Pieces are sentences, then clauses, then groups of words."""
    out = []
    for sent in re.split(r"(?<=[.!?…])\s+", str(text).strip()):
        if len(sent) <= limit:
            out.append(sent)
            continue
        cur = ""
        for part in re.split(r"(?<=[,;:])\s+", sent):
            if cur and len(cur) + 1 + len(part) > limit:
                out.append(cur)
                cur = ""
            while len(part) > limit:
                cut = part.rfind(" ", 0, limit)
                cut = cut if cut > 20 else limit
                out.append((cur + " " + part[:cut]).strip())
                cur, part = "", part[cut:].strip()
            cur = (cur + " " + part).strip()
        if cur:
            out.append(cur)
    merged = []                       # very short pieces join their neighbour
    for c in out:
        if merged and len(merged[-1]) + 1 + len(c) <= limit and (len(c) < 22 or len(merged[-1]) < 22):
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged or [""]


def piece(text: str, t: float, span: tuple, limit: int = 78) -> str:
    """The piece of the line being spoken at time t (pieces share the clip in proportion to their length)."""
    cs = chunks(text, limit)
    if len(cs) == 1:
        return cs[0]
    a, b = span
    x = (t - a) / max(0.1, b - a) * sum(len(c) for c in cs)
    for c in cs:
        x -= len(c)
        if x < 0:
            return c
    return cs[-1]


TENUE: dict = {}          # outfit per host for this video, storyboard "tenues": {"john": "bleu"} -> john-bleu-* sprites


def host_sprite(who: str, pose: str) -> str:
    pose = POSES.get(who, {}).get(pose, pose)
    pre = PREFIX[who] + (TENUE[who] + "-" if TENUE.get(who) else "")
    name = pre + pose
    return name if (SPRITES / f"{name}.png").is_file() else pre + ("neutre" if who != "apprenante" else "explique")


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


# Chatterbox voices (JG, 2026-12-14, 15:41): John = Chatterbox with the am_fenrir timbre, Marvette = exactly the
# English voice of Actu-Basics (Chatterbox, af_heart timbre, same reference text and settings as its tts.yaml).
# casting.json writes them "chatterbox:<kokoro voice of the reference>". The timbre comes from a 10-second reference
# read by Kokoro (not versioned, rebuilt identically). Lines with phonetic symbols (⟦…⟧) stay on Kokoro with the
# reference voice, because Chatterbox cannot read phonemes. Each clip is cached (the Short reuses the long video's).
CB_REFERENCE = ("Paris. How many people live there? The national statistics institute publishes three answers. "
                "Two point one million. Eleven million. Thirteen point three million. Same institute, same year, same city. "
                "And yet, from the first to the last, we multiply by more than six. So, who got it wrong? Make a guess. "
                "Nobody. All three numbers are right. They simply don't answer the same question.")
CB_CACHE = VIDEOS / "out" / "voix-cache"
_cb = None


def _kokoro_engine():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(VOICES / "kokoro-v1.0.onnx"), str(VOICES / "voices-v1.0.bin"))
    return _kokoro


def _cb_reference(ref_voice: str) -> Path:
    CB_CACHE.mkdir(parents=True, exist_ok=True)
    path = CB_CACHE / f"reference-{ref_voice}.wav"
    if not path.exists():
        a, sr = _kokoro_engine().create(CB_REFERENCE, voice=ref_voice, speed=1.0, lang="en-us")
        write_wav(path, a[: int(10 * sr)], sr)
    return path


def write_wav(path: Path, a: np.ndarray, sr: int) -> None:
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def chatterbox(text: str, ref_voice: str) -> np.ndarray:
    import hashlib
    import wave
    global _cb
    key = hashlib.sha256(json.dumps([text, ref_voice, CB_REFERENCE, "v3", 0.6, 0.5, 7]).encode()).hexdigest()[:16]
    dest = CB_CACHE / f"cb-{key}.wav"
    if not dest.exists():
        ref = _cb_reference(ref_voice)
        if _cb is None:
            py = os.environ.get("JGLE_CHATTERBOX_PYTHON")
            if not py:
                raise SystemExit("Chatterbox voice needed: set JGLE_CHATTERBOX_PYTHON (render-videos.yml installs it)")
            _cb = subprocess.Popen([py, str(HERE / "chatterbox_server.py")], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, text=True)
            if not json.loads(_cb.stdout.readline() or "{}").get("ok"):
                raise SystemExit("Chatterbox server did not start")
        _cb.stdin.write(json.dumps({"texte": text, "reference": str(ref), "destination": str(dest)}) + "\n")
        _cb.stdin.flush()
        r = json.loads(_cb.stdout.readline() or "{}")
        if not r.get("ok"):
            raise SystemExit(f"Chatterbox failed on {text!r}: {r.get('error')}")
    with wave.open(str(dest), "rb") as w:
        sr, a = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
    if sr != SR:
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                            "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], input=a.tobytes(), capture_output=True, check=True)
        a = np.frombuffer(r.stdout, np.float32).copy()
    return a


def tts(text: str, voice: str) -> np.ndarray:
    if voice.startswith("chatterbox:"):
        voice = voice.split(":", 1)[1]
        if "⟦" not in text:
            t = re.sub(r"[“”«»]", '"', text).replace("’", "'")
            return slow(chatterbox(t, voice), _debit)
    _kokoro_engine()
    t = re.sub(r"[“”«»]", '"', text).replace("’", "'")
    if "⟦" in t:                       # ⟦aɪm⟧: phonetic symbols are voiced as raw phonemes, the rest is phonemized
        ph = [p.strip() if i % 2 else _kokoro.tokenizer.phonemize(p.strip(), "en-us") for i, p in enumerate(re.split(r"⟦([^⟧]*)⟧", t)) if p.strip()]
        a, sr = _kokoro.create(" ".join(ph), voice=voice, speed=SPEED, lang="en-us", is_phonemes=True)
    else:
        a, sr = _kokoro.create(t, voice=voice, speed=SPEED, lang="en-us")
    assert sr == SR
    return slow(a.astype(np.float32), _debit)


_debit = 1.0


def slow(a: np.ndarray, debit: float) -> np.ndarray:
    """Slower voice, same pitch (ffmpeg atempo), as Actu-Basics does after synthesis (DEC-058)."""
    if abs(debit - 1.0) < 1e-6:
        return a
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-filter:a", f"atempo={debit}", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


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
    if tx < x0 or tx > x1:            # speaker beside the bubble: the tail leaves from that side, at mid height
        ex = x0 + 4 if tx < x0 else x1 - 4
        my = min(max(ty, y0 + 50), y1 - 50)
        tri = [(ex, my - 26), (ex, my + 22), (tx, ty)]
        inner = [(ex + (3 if tx < x0 else -3), my - 22), (ex + (3 if tx < x0 else -3), my + 18), (tx + (8 if tx < x0 else -8), ty)]
    else:
        tri = [(min(max(tx - 30, x0 + 40), x1 - 90), y1 - 4), (min(max(tx + 20, x0 + 90), x1 - 40), y1 - 4), (tx, ty)]
        inner = [(min(max(tx - 26, x0 + 44), x1 - 86), y1 - 7), (min(max(tx + 16, x0 + 86), x1 - 44), y1 - 7), (tx, ty - 8)]
    d.polygon(tri, fill=fill, outline=C["ink"], width=5)
    d.rounded_rectangle((x0, y0, x1, y1), radius=34, fill=fill, outline=C["ink"], width=5)
    d.polygon(inner, fill=fill)
    if p >= 0.6:
        yy = y0 + 16
        if who:
            d.text((x0 + 28, yy), who, font=font("sans_b", 26), fill=C["teal2"])
            yy += 36
        text_block(d, (x0 + 28, yy), text, kind, size, C["ink"], int(x1 - x0 - 56), max_lines=max(1, int((y1 - yy - 10) // (size * 1.25))))


def bubble_height(text: str, width: int, size: int, who: str = "") -> int:
    """Height a bubble needs for its text: the bubble is never bigger than its words (JG, 2026-12-14)."""
    _, ls, s = fit(text, "sans", size, width - 56, 6)
    return 16 + (36 if who else 0) + int(max(1, len(ls)) * s * 1.25) + 14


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
# The characters stand on the left and the board is on their left hand, on the right of the screen: the drawings
# reach out to that side, so they are never flipped (JG, 2026-12-14, 12:46 and 12:51).
SIDE = (40, 120, 640, 1010)
MAIN = (670, 120, 1880, 1010)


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
            # column widths follow the longest text of each column (JG feedback 23/12: overlapping
            # headers in A1-009, tiny text in A1-008 when one column holds long sentences)
            wts = [max(12, min(40, max([len(str(heads[j]))] + [len(str(r[j])) for r in rows if j < len(r)]))) ** 0.8 for j in range(n)]
            tw = x1 - x0 - 100
            cws = [tw * w / sum(wts) for w in wts]
            cxs = [x0 + 50 + sum(cws[:j]) for j in range(n)]
            yy = y0 + 160
            hl = [fit(str(h), "sans_b", 30, int(cws[j] - 16), 2) for j, h in enumerate(heads)]
            hh = 46 if all(len(x[1]) < 2 for x in hl) else 76       # two-line headers push the rule down
            for j, (fh, lh, sh) in enumerate(hl):
                for k, txt in enumerate(lh):
                    d.text((cxs[j], yy + k * int(sh * 1.05)), txt, font=fh, fill=C["teal2"])
            trace_path(d, [(x0 + 40, yy + hh), (x1 - 40, yy + hh)], (t - lt[0][0]) / 0.8, C["teal"], 4)
            yy += hh + 10
            span = max(1.0, lt[-1][1] - lt[0][0])
            for i, r in enumerate(rows):
                ap = ease((t - lt[0][0] - i * span / (len(rows) + 1)) / 0.4)
                if ap <= 0:
                    break
                if i % 2 == 0:
                    d.rectangle((x0 + 40, yy - 8, x1 - 40, yy + 66), fill=C["mint"])
                for j, cell in enumerate(r):
                    col = C["ink"] if j != 1 else C["teal"]
                    if j >= n:
                        break
                    f, ls, fs = fit(str(cell), "sans_b" if j in (1, 2) else "sans", 34, int(cws[j] - 16), 2)
                    if len(ls) == 2:          # two lines: smaller so both fit in the row
                        f, ls, fs = fit(str(cell), "sans_b" if j in (1, 2) else "sans", 28, int(cws[j] - 16), 2)
                    for k, txt in enumerate(ls):
                        d.text((cxs[j], yy - (10 if len(ls) == 2 else 0) + k * int(fs * 1.1) + (1 - ap) * 20), txt, font=f, fill=col)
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
        # no link on screen (JG, 2026-12-14): what to do now, and where to find more (link in the description)
        banner(d, x0 + 50, y0 + 40, "BEFORE YOU GO", bg=C["gold"])
        rows = [("COMMENT", "Write one sentence with today's rule", C["lime"]),
                ("MORE PRACTICE", "Full lesson, audio, exercises: link in the description", C["mint"]),
                ("LIKE · SHARE · SUBSCRIBE", "See you in the next lesson!", C["gold"])]
        yy = y0 + 200
        for i, (head, sub, col) in enumerate(rows):
            if i > li:
                break
            ap = ease((t - lt[i][0]) / 0.4)
            dx = int((1 - ap) * 60)
            d.rounded_rectangle((x0 + 60 + dx, yy, x1 - 60 + dx, yy + 150), radius=30, fill=col, outline=C["ink"], width=4)
            d.text((x0 + 100 + dx, yy + 18), head, font=font("sans_b", 44), fill=C["ink"])
            text_block(d, (x0 + 100 + dx, yy + 80), sub, "sans", 34, C["teal"], x1 - x0 - 200, max_lines=1)
            yy += 185
        if li >= 3:
            text_block(d, (x0 + 60, y1 - 90), "Clear English. For everyone.", "serif_b", 48, C["ink"], x1 - x0 - 120, align="center")


def face_y(name: str, top: int, h: int) -> int:
    """Height of the mouth on a sprite: full-body drawings (-pied) have the face in the top tenth, busts lower."""
    return top + int(h * (0.09 if name.endswith("-pied") else 0.3))


def speed_lines(im, d, box, centre, t):
    """Manga concentration lines behind a character (surprise, mistake); they flicker to stay alive."""
    import random
    rnd = random.Random(int(t * 12))
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", (x1 - x0 - 12, y1 - y0 - 12), (0, 0, 0, 0))     # inside the panel only
    ld = ImageDraw.Draw(layer)
    cx, cy = centre[0] - x0 - 6, centre[1] - y0 - 6
    for _ in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        r0, r1 = rnd.uniform(170, 260), 900
        ld.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                fill=(30, 33, 32, 90), width=rnd.choice((2, 3, 4)))
    im.alpha_composite(layer, (x0 + 6, y0 + 6))


def draw_side(im, d, page, t, lt, li):
    """Right panel: a small bubble on top, the speaker fully visible below it, turned towards the board
    (JG, 2026-12-14: bubbles never hide a face or cut a head; characters point at the board, on their left)."""
    panel(d, SIDE, C["mint"])
    line = page["lignes"][li]
    who = line["qui"]
    bub = (SIDE[0] + 18, SIDE[1] + 18, SIDE[2] - 18, SIDE[1] + 300)    # largest bubble; the drawing stays below it
    room = SIDE[3] - 8 - (bub[3] + 40)                       # the sprite lives below the bubble, never under it
    name = host_sprite(who, line.get("pose", "neutre")) if who in PREFIX else PLACEHOLDER[0]
    h = min(560 if who in PREFIX else 590, room)
    probe = sprite(name, h)
    if probe.width > SIDE[2] - SIDE[0] - 40:
        h = int(h * (SIDE[2] - SIDE[0] - 40) / probe.width)
    talking = lt[li][0] <= t <= lt[li][1]
    sp = alive(name, h, t, talking)
    bob = int(3 * math.sin(t * 7)) if talking else 0      # the speaker moves while talking
    x = int((SIDE[0] + SIDE[2] - sp.width) / 2)
    top = SIDE[3] - 8 - sp.height
    prev = page["lignes"][li - 1]["qui"] if li else None
    if prev != who:                                        # a new speaker jumps in from below
        k = ease((t - lt[li][0] + 0.05) / 0.3)
        bob += int((1 - k) * 90)
    if page["type"] in ("erreur", "accroche") and (line.get("tampon") or line.get("bulle") == "erreur"):
        speed_lines(im, d, SIDE, (x + sp.width // 2, top + sp.height // 4), t)
    im.alpha_composite(sp, (x, top + bob))
    p = ease((t - lt[li][0]) / 0.25)
    text = piece(line.get("ecrit", line["dit"]), t, lt[li], 56)
    bh = min(bub[3] - bub[1], bubble_height(text, bub[2] - bub[0], SIDE_TEXT, "x"))
    bub = (bub[0], top - 34 - bh, bub[2], top - 34)                   # just above the head, short tail
    bubble(d, bub, text, (x + sp.width // 2, top - 6), p, who=display_name(who), size=SIDE_TEXT)


def draw_dialogue(im, d, page, t, lt, li, mapping):
    """Comic dialogue: every face stays visible. Two people: the bubble sits in the space between them, its tail
    towards the speaker's mouth. Three or four: smaller drawings and the bubble above the heads. Each character
    faces the middle of the scene (JG, 2026-12-14)."""
    box = (40, 120, 1880, 1010)
    panel(d, box, C["white"])
    d.text((80, 140), page.get("decor", ""), font=font("sans_i", 32), fill=C["teal2"])
    cast = page.get("personnages") or {}
    names = list(cast) or list(dict.fromkeys(l["qui"] for l in page["lignes"]))
    group = {n: n.split(" and ") for n in names if " and " in n and all(p in names for p in n.split(" and "))}
    shown = [n for n in names if n not in group][:4]
    two = len(shown) <= 2
    h = 800 if two else 470
    floor = 1000
    speaking = page["lignes"][li]["qui"]
    talking_now = lt[li][0] <= t <= lt[li][1]
    if two and len(shown) == 2:
        # JG, 2026-12-25: words came out of the bubble when two wide drawings (two hosts) left only a narrow gap.
        # The pair is drawn smaller until the gap between them holds a readable bubble, whatever pose they take.
        def widest(n: str, hh: int) -> int:
            if n in PREFIX:
                names = {host_sprite(n, l.get("pose", "neutre")) for l in page["lignes"] if l["qui"] == n} | {host_sprite(n, "neutre")}
            else:
                names = {cast.get(n) or mapping.get(n, PLACEHOLDER[shown.index(n) % len(PLACEHOLDER)])}
            return max(sprite(x, hh).width for x in names)
        while h > 520 and 1680 - widest(shown[0], h) - widest(shown[1], h) - 100 < MIN_GAP:
            h -= 40
    pos, boxes = {}, {}
    for k, n in enumerate(shown):
        name = cast.get(n) or mapping.get(n, PLACEHOLDER[k % len(PLACEHOLDER)])
        if n in PREFIX:
            name = host_sprite(n, page["lignes"][li].get("pose", "neutre") if n == speaking else "neutre")
        if two:
            right = k == 1
            sp0 = sprite(name, h)
            x = 1800 - sp0.width if right else 120
        else:
            sp0 = sprite(name, h)
            cx = 200 + k * (1520 // (len(shown) - 1))
            right = cx > 960
            x = max(60, min(cx - sp0.width // 2, 1860 - sp0.width))
        active = speaking == n or n in group.get(speaking, [])
        sp = alive(name, h, t + k * 1.3, active and talking_now, flip=right)
        bob = int(3 * math.sin(t * 7)) if active and talking_now else 0
        if not active:
            a = np.array(sp)
            a[..., :3] = (a[..., :3] * 0.82 + 255 * 0.18).astype(np.uint8)
            sp = Image.fromarray(a)
        top = floor - sp.height
        im.alpha_composite(sp, (x, top + bob))
        boxes[n] = (x, top, x + sp.width, floor)
        pos[n] = (x + sp.width // 2, face_y(name, top, sp.height), right)
    for g, parts in group.items():
        pos[g] = (sum(pos[p][0] for p in parts) // len(parts), min(pos[p][1] for p in parts), False)
        boxes[g] = (min(boxes[p][0] for p in parts), min(boxes[p][1] for p in parts), max(boxes[p][2] for p in parts), floor)
    cur = page["lignes"][li]
    sx, sy, sright = pos.get(cur["qui"], (960, 600, False))
    sb = boxes.get(cur["qui"], (sx - 100, sy - 60, sx + 100, floor))
    text = piece(cur.get("ecrit", cur["dit"]), t, lt[li], 80)
    if two and len(shown) in (1, 2):              # one character ("One take" Shorts, 2026-12-29): bubble on the right
        gx0 = boxes[shown[0]][2] + 50
        gx1 = boxes[shown[1]][0] - 50 if len(shown) == 2 else 1840
        bw = min(1000, gx1 - gx0)
        bx0 = (gx0 + gx1 - bw) // 2
        bh = bubble_height(text, bw, BUBBLE_TEXT, "x")
        by0 = max(270 if page["type"] == "shadowing" else 190, sy - 50)
        bbox = (bx0, by0, bx0 + bw, by0 + bh)
        tail = (sx + 75, sy + 10) if not sright else (sx - 75, sy + 10)     # stops beside the face, never on it
        if cur["qui"] not in pos:                     # the voice of a host who is not in the scene: no tail
            tail = ((bbox[0] + bbox[2]) // 2, bbox[3] - 2)
    else:
        top = min(b[1] for b in boxes.values()) if boxes else 600
        bw = 960
        bx0 = max(80, min(sx - bw // 2, 1840 - bw))
        bh = min(top - 50 - 190, bubble_height(text, bw, BUBBLE_TEXT, "x"))
        bbox = (bx0, top - 50 - bh, bx0 + bw, top - 50)
        tail = (sx, sb[1] - 8) if cur["qui"] in pos else (bx0 + bw // 2, top - 52)
    bubble(d, bbox, text, tail, ease((t - lt[li][0]) / 0.25), who=display_name(cur["qui"]) if cur["qui"] in CASTING["animateurs"] else cur["qui"], size=BUBBLE_TEXT)
    if page["type"] == "shadowing" and cur.get("pause") and t > lt[li][1]:
        g = 6 * (1 + math.sin(t * 6))
        # at the top of the scene, never on the bubble the learner reads (JG, 2026-12-27)
        d.rounded_rectangle((700 - g, 150 - g, 1220 + g, 240 + g), radius=50, fill=C["gold"], outline=C["ink"], width=4)
        text_block(d, (700, 168), "Your turn: say it", "sans_b", 42, C["ink"], 520, align="center")


def chrome(im, d, meta, g):
    """Lesson title only, no logo (JG, 2026-12-14, 12:51: YouTube adds its watermark at the bottom right)."""
    f = font("sans_b", 30)
    d.rounded_rectangle((30, 32, 58 + f.getlength(meta["label"]), 84), radius=24, fill=C["paper"])
    d.text((44, 40), meta["label"], font=f, fill=C["teal"])
    d.rectangle((0, H - 10, int(W * g), H), fill=C["gold"])


class Clip:
    """A short animated video inserted between pages to bring the lesson to life (JG, 2026-12-14, 12:51), e.g. a
    mini scene JG makes without voice, text or logo (charter, section 5). Read frame by frame with ffmpeg, in order,
    filling the 16:9 screen (cropped at the centre, as Actu-Basics does) and slowed down when the page is longer
    than the clip, so it never freezes. Its own sound is not used: the voice lines of the page play over it."""
    _open: dict = {}

    @staticmethod
    def length(path: str) -> float:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / path)],
                           capture_output=True, text=True)
        try:
            return float(r.stdout.strip())
        except ValueError:
            return 0.0

    @classmethod
    def frame(cls, path: str, i: int, dur: float = 0.0) -> Image.Image:
        st = cls._open.get(path)
        if st is None or i < st["i"]:
            if st:
                st["p"].kill()
            n = cls.length(path)
            slow = f"setpts=PTS*{max(1.0, dur / n):.4f}," if n and dur > n else ""
            p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(ROOT / path), "-an", "-vf",
                                  f"{slow}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                                  "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            st = cls._open[path] = {"p": p, "i": -1, "last": Image.new("RGBA", (W, H), C["paper"])}
        while st["i"] < i:
            raw = st["p"].stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                break
            st["last"] = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
            st["i"] += 1
        return st["last"].copy()


def draw_clip(page, t, lt, li, meta, g):
    im = Clip.frame(page["fichier"], int(t * FPS), lt[-1][1] + GAP_PAGE + 0.1)
    d = ImageDraw.Draw(im)
    if page["lignes"] and lt[li][0] <= t <= lt[li][1] + 0.6:     # the voice over the clip, as a caption bubble
        cur = page["lignes"][li]
        text = piece(cur.get("ecrit", cur["dit"]), t, lt[li], 80)
        bw = min(1300, max(520, int(font("sans", 40).getlength(text)) + 90))
        bh = bubble_height(text, bw, BUBBLE_TEXT, "x")
        bubble(d, (960 - bw // 2, 990 - bh, 960 + bw // 2, 990), text, (960, 990), 1.0, who=display_name(cur["qui"]) if cur["qui"] in CASTING["animateurs"] else cur["qui"], size=BUBBLE_TEXT)
    chrome(im, d, meta, g)
    return im


def frame(page, t, lt, meta, g, mapping) -> Image.Image:
    if page["type"] == "clip":
        li = max([i for i, (a, _) in enumerate(lt) if t >= a - 0.05] or [0])
        return draw_clip(page, t, lt, li, meta, g)
    im = paper().copy() if not meta.get("_paper") else meta["_paper"].copy()
    d = ImageDraw.Draw(im)
    li = max([i for i, (a, _) in enumerate(lt) if t >= a - 0.05] or [0])
    if page["type"] in ("dialogue", "shadowing"):
        draw_dialogue(im, d, page, t, lt, li, mapping)
    else:
        draw_content(im, d, page, t, lt, li, meta)
        draw_side(im, d, page, t, lt, li)
    chrome(im, d, meta, g)
    return camera(im, t, lt[-1][1] if lt else 1.0)


def camera(im: Image.Image, t: float, dur: float) -> Image.Image:
    """The camera lives (JG, 2026-12-14: extremely lively videos): each page arrives with a short punch-in, then
    the camera pushes in slowly until the next page."""
    z = 1 + 0.06 * (1 - ease(t / 0.4)) + 0.02 * min(1.0, max(0.0, t) / max(1.0, dur))
    if z <= 1.001:
        return im
    w, h = int(W / z), int(H / z)
    x, y = (W - w) // 2, (H - h) // 2 + 6
    return im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)


# --------------------------------------------------------------------------- subtitles
SW, SH, SHORT_MAX = 1080, 1920, 170.0


def vertical(page, t, lt, meta, g, mapping, caption: str) -> Image.Image:
    """9:16 Short (JG, 2026-12-14): no logo, no YouTube mention, the brand name only small; the 16:9 page in the
    middle, the lesson title above, the spoken line in big letters below, "Full lesson: link in bio" at the end."""
    im = Image.new("RGBA", (SW, SH), C["paper"])
    d = ImageDraw.Draw(im)
    text_block(d, (60, 150), meta["titre"], "serif_b", 76, C["teal"], SW - 120, max_lines=3, spacing=1.15, align="center")
    d.text((SW // 2, 110), f"English {meta['niveau']}", font=font("sans_b", 36), fill=C["teal2"], anchor="mm")
    if page["type"] == "fin-short":
        top, low = page.get("texte") or ("Full lesson, exercises and more: link in bio", "Follow for more English lessons!")
        text_block(d, (60, 760), top, "serif_b", 72, C["ink"], SW - 120, max_lines=4, align="center")
        text_block(d, (60, 1180), low, "sans_b", 54, C["teal"], SW - 120, max_lines=2, align="center")
    else:
        f = frame(page, t, lt, meta, g, mapping).convert("RGBA").resize((SW, int(SW * H / W)), Image.LANCZOS)
        im.alpha_composite(f, (0, 520))
        if caption:
            text_block(d, (60, 520 + f.height + 80), caption, "sans_b", 58, C["ink"], SW - 120, max_lines=6, spacing=1.25, align="center")
    d.text((SW // 2, SH - 120), "JG's Learning English", font=font("sans", 28), fill=C["teal2"], anchor="mm")
    d.rectangle((0, SH - 12, int(SW * g), SH), fill=C["gold"])
    return im


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


# --------------------------------------------------------------------------- main
def main() -> None:
    key = sys.argv[1]
    sheet = "--sheet-only" in sys.argv
    sb = json.loads((HERE / "storyboards" / f"{key}.json").read_text(encoding="utf-8"))
    short = "--short" in sys.argv
    if short:                                      # TikTok / YouTube Shorts (JG, 2026-12-14, 12:14): pages marked Short
        sb["pages"] = [p for i, p in enumerate(sb["pages"]) if i in set(sb.get("short", []))]
        key_out = f"{key}-short"
        if not sb["pages"]:                        # opening, final check, end: nothing to cut, no empty 3-second Short
            print(f"{key}: no page marked Short, no Short rendered")
            return
    else:
        key_out = key
    if not sheet:
        missing = [f for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin") if not (VOICES / f).is_file()]
        if missing:
            raise SystemExit(f"Kokoro models missing in {VOICES}: {', '.join(missing)}")
    out = VIDEOS / "out"
    out.mkdir(exist_ok=True)
    meta = {"label": f"{sb['niveau']} · {sb['numero']:03d} · {sb['titre']}", "niveau": sb["niveau"], "numero": sb["numero"], "titre": sb["titre"],
            "_paper": paper()}
    mapping = {n: s for n, s in sb.get("personnages_secondaires", {}).items() if s != "?"}
    global _debit
    _debit = DEBIT.get(sb["niveau"], 0.9)
    TENUE.update(sb.get("tenues", {}))

    # 1. voice and timing: one clip per line, then its pause, then a short gap
    timeline, audio, subs, t = [], [], [], 0.0
    for page in sb["pages"]:
        lt, start = [], t
        for l in page["lignes"]:
            a = np.zeros(int(l["duree"] / _debit * SR), np.float32) if sheet else tts(l["dit"], voice_of(l["qui"], {**mapping, **page.get("personnages", {})}))
            dur = len(a) / SR
            lt.append((t - start, t - start + dur))
            subs.append((t, t + dur, re.sub(r"⟦([^⟧]*)⟧", r"/\1/", l.get("ecrit", l["dit"]))))
            audio += [a, np.zeros(int((l.get("pause", 0) + GAP_LINE) * SR), np.float32)]
            t += dur + l.get("pause", 0) + GAP_LINE
        if not page["lignes"]:                    # a clip without voice: it lasts its "duree"
            dur = float(page.get("duree", 3))
            lt.append((0.0, dur))
            audio.append(np.zeros(int(dur * SR), np.float32))
            t += dur
        audio.append(np.zeros(int(GAP_PAGE * SR), np.float32))
        t += GAP_PAGE
        timeline.append((page, start, t, lt))
        if short and t > SHORT_MAX:
            break
    if short:                                      # closing card: the full lesson, link in bio (no logo, no YouTube)
        dur = 2.0 if sb.get("fin_short") else 3.0   # "One take": the comment call was already spoken
        timeline.append(({"type": "fin-short", "lignes": [], "texte": sb.get("fin_short")}, t, t + dur, [(0.0, dur)]))  # "One take" Shorts: own end card
        audio.append(np.zeros(int(dur * SR), np.float32))
        t += dur
    total = t

    if sheet:                                      # one thumbnail per page, at the end of its last line
        if short:
            thumbs = [vertical(p, lt[-1][1] - 0.01, lt, meta, (s + lt[-1][1]) / total, mapping, next((x for a, b, x in subs if s <= a < e), "")).convert("RGB").resize((270, 480)) for p, s, e, lt in timeline]
            sh = Image.new("RGB", (len(thumbs) * 280 + 10, 500), "#888")
            for i, th in enumerate(thumbs):
                sh.paste(th, (10 + i * 280, 10))
            sh.save(out / f"{key_out}-pages.png")
            print(f"{key_out}: {len(thumbs)} pages, about {total:.0f} s -> {out / (key_out + '-pages.png')}")
            return
        thumbs = [frame(p, lt[-1][1] - 0.01, lt, meta, (s + lt[-1][1]) / total, mapping).convert("RGB").resize((480, 270)) for p, s, e, lt in timeline]
        cols = 5
        rows = math.ceil(len(thumbs) / cols)
        sh = Image.new("RGB", (cols * 490 + 10, rows * 280 + 10), "#888")
        for i, th in enumerate(thumbs):
            sh.paste(th, (10 + i % cols * 490, 10 + i // cols * 280))
        sh.save(out / f"{key_out}-pages.png")
        print(f"{key}: {len(thumbs)} pages, about {total / 60:.1f} min -> {out / (key_out + '-pages.png')}")
        return

    wav = np.concatenate(audio)
    wav = (np.clip(wav / max(1e-6, np.abs(wav).max()) * 0.9, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(str(out / f"{key_out}.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR), w.writeframes(wav.tobytes())
    with open(out / f"{key_out}.srt", "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(subs, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")

    # 2. frames piped to ffmpeg, then the voice is muxed in
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}" if short else f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(out / f"{key_out}.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", str(out / f"{key_out}.mp4")], stdin=subprocess.PIPE)
    n = int(total * FPS)
    global _ENV, _TT
    _ENV = voice_envelope(wav.astype(np.float32) / 32767, n)
    k = 0
    for i in range(n):
        tt = i / FPS
        _TT = tt
        while k < len(timeline) - 1 and tt >= timeline[k][2]:
            k += 1
        page, s, e, lt = timeline[k]
        if short:
            cap = next((txt for a, b, txt in subs if a <= tt <= b), "")
            if not cap and page["type"] == "shadowing":   # the sentence to repeat stays on screen during the pause
                cap = next((txt for a, b, txt in reversed(subs) if s <= a and b <= tt), "")
            ff.stdin.write(vertical(page, tt - s, lt, meta, tt / total, mapping, cap).convert("RGB").tobytes())
        else:
            ff.stdin.write(frame(page, tt - s, lt, meta, tt / total, mapping).convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    (out / f"{key_out}.wav").unlink()
    print(f"{key}: {total / 60:.1f} min -> {out / (key_out + '.mp4')}")


if __name__ == "__main__":
    main()
