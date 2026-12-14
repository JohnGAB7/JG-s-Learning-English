#!/usr/bin/env python3
"""Render a vertical 9:16 SHORT (YouTube Shorts, TikTok, Instagram Reels) from tools/videos/shorts/<id>.json.

    python3 tools/videos/render_short.py a1-001 [--sheet-only]
        -> tools/videos/out/short-<id>.mp4 (+ .srt, -scenes.png)

Same engine, brand, voice (Kokoro af_heart) and motion primitives as the long videos (render.py), laid out
for 1080x1920. Every scene's "voice" is a list of parts: each part is voiced separately, so on-screen
elements appear exactly when their words are spoken. English subtitles are burned in and also written to .srt.

Safe zones (platform UI covers the top ~220 px, the bottom ~380 px and a ~140 px strip on the right):
content lives between y=300 and y=1330, x=80 and x=940; burned subtitles sit at y≈1370-1520.
No URL in the video: the closing points to the link in the description and to the full lesson video.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

import render as R

W, H = R.W, R.H = 1080, 1920
R.RING = (W - 200, 1150, 80)
FPS, SR = R.FPS, R.SR
C = R.C
X0, CW = 80, 860            # left margin, content width
GAP = 0.35                  # silence between two voice parts
BEAT = {"hook": 0.8, "forms": 0.8, "morph": 0.8, "uses": 0.8, "mistake": 1.2, "dialogue": 0.6, "question": 0.6,
        "closing": 0.4, "greeting": 0.4, "signoff": 0.6}
font, text_el, pill, card = R.font, R.text_el, R.pill, R.card


def bubble(who, line, side, maxw=700):
    f = font("sans", 40)
    lines = R.wrap(line, f, maxw)
    w = max(int(max(f.getlength(l) for l in lines)) + 80, int(font("sans_b", 28).getlength(who)) + 80)
    h = 70 + 54 * len(lines) + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill, fg = (C["teal"], C["white"]) if side == 0 else (C["white"], C["forest"])
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=fill, outline=None if side == 0 else C["sage"], width=0 if side == 0 else 3)
    d.text((40, 18), who, font=font("sans_b", 28), fill=C["gold"] if side == 0 else C["teal"])
    for i, l in enumerate(lines):
        d.text((40, 66 + i * 54), l, font=f, fill=fg)
    return im


def centred(S, el, y, t, mode="slide"):
    S.add(el, (W - el.width) / 2, y, t, mode)
    return el


def layout(sc, sp, meta):
    """sp = [(start, end)] of each voice part inside the scene."""
    k = sc["kind"]
    S = R.Scene(k in ("greeting", "signoff"))
    S.variant = {"greeting": "open", "signoff": "close"}.get(k, "section")
    st = [a for a, _ in sp]
    if k in ("greeting", "signoff"):
        logo = meta["logo_big_dark"]
        S.add(logo, (W - logo.width) / 2, 430, 0.0, "fade")
        centred(S, text_el(sc["text"], "serif", 58, C["ivory"], 900, 1.3, "center"), 920, st[0] + 0.2)
    elif k == "hook":
        S.add(pill(meta["pill"], C["gold"], C["forest"], 32), X0, 330, 0.0)
        words, hgt = R.words_el(sc["big"], "serif_b", 120, C["forest"], CW, 1.15)
        R.assemble(S, words, X0, 440, st[0], sp[0][1])
        y = 460 + hgt
        sub = S.add(text_el(sc["sub"], "serif_b", 64, C["teal"], CW), X0, y, st[1])
        S.add(text_el(sc["fr"], "sans_i", 34, C["grey"], CW), X0, y + sub.height + 10, st[1] + 0.4)
        y += sub.height - 90
        S.draws.append(("qmark", W - 200, y + 300, sp[-1][1] + 0.1))
    elif k == "forms":
        S.add(text_el(sc["heading"], "serif_b", 72, C["forest"], CW), X0, 330, 0.0)
        S.add(card(CW + 20, 120 + 150 * len(sc["rows"])), X0 - 10, 450, 0.0, "bg")
        y = 500
        subj_w = max(font("serif_b", 64).getlength(s) for s, _ in sc["rows"]) + 40
        for (subj, verb), (a, b) in zip(sc["rows"], sp):
            S.add(text_el(subj, "serif_b", 64, C["forest"], 600), X0 + 40, y, a)
            ax = X0 + 40 + subj_w
            S.draws.append(("arrow", ax, y + 40, ax + 90, a + 0.15))
            vb = S.add(text_el(verb, "serif_b", 64, C["teal"], 300), ax + 130, y, a + 0.35)
            S.mark(ax + 130, y - 4, vb.width, vb.height, a + 0.35, b + 0.2)
            y += 150
    elif k == "morph":
        S.add(text_el(sc["heading"], "serif_b", 72, C["forest"], CW), X0, 330, 0.0)
        S.add(text_el(sc["fr"], "sans_i", 34, C["teal"], CW), X0, 430, 0.3)
        y = 540
        for (full, short), (a, b) in zip(sc["pairs"], sp[1:]):
            el = S.add(text_el(full, "serif", 60, C["grey"], 420), X0 + 20, y, max(0.0, a - 0.6))
            S.draws.append(("arrow", X0 + 420, y + 38, X0 + 510, a - 0.1))
            sh = S.add(text_el(short, "serif_b", 72, C["forest"], 380), X0 + 550, y - 6, a, "pop")
            S.mark(X0 + 550, y - 8, sh.width, sh.height, a + 0.1, 1e9, C["right_bg"])
            y += el.height + 50
    elif k == "uses":
        S.add(text_el(sc["heading"], "serif_b", 72, C["forest"], CW), X0, 330, 0.0)
        y = 480
        for (lab, emo, sent), (a, b) in zip(sc["items"], [(sp[0][0], sp[1][1])] + sp[2:]):
            S.add(R.icon_img(emo, 170), X0, y, a, "pop")
            S.add(pill(lab, C["teal"], C["white"], 28), X0 + 200, y + 10, a)
            words, _ = R.words_el(sent, "serif_b", 54, C["forest"], CW - 200)
            R.assemble(S, words, X0 + 200, y + 80, a + 0.3, b)
            y += 205
    elif k == "mistake":
        S.add(pill("Common mistake", C["wrong"], C["white"], 30), X0, 330, 0.0)
        yw = 430
        for li, line in enumerate(R.wrap(sc["wrong"], font("serif_b", 66), CW)):   # one strike per line
            wr = text_el(line, "serif_b", 66, C["wrong"], CW)
            S.add(wr, X0, yw, st[0] + 0.3)
            S.mark(X0, yw - 2, wr.width, wr.height, st[0] + 0.3, 1e9, C["wrong_bg"])
            S.draws.append(("strike", X0, yw, wr, sp[0][1] + 0.05 + 0.3 * li))
            yw += 86
        words, hgt = R.words_el("✓ " + sc["right"], "serif_b", 80, C["teal"], CW)
        yr = yw + 40
        R.assemble(S, words, X0, yr, st[1], sp[1][1])
        for ly in sorted({dy for *_, dy, _ in words}):     # a green tint under every line of the correction
            last = max(dx + im.width for im, dx, dy, w in words if dy == ly)
            S.mark(X0, yr + ly - 2, last, 100, sp[1][1], 1e9, C["right_bg"])
        y = yr + hgt + 50
        fr = S.add(text_el(sc["fr"], "sans_i", 36, C["teal"], CW, 1.35), X0, y, st[2])
        if sc.get("extra"):
            S.add(text_el(sc["extra"], "serif_i", 50, C["forest"], CW), X0, y + fr.height + 40, st[2] + (sp[2][1] - st[2]) * 0.55)
    elif k == "lines":       # a heading, then one sentence per voice part (an optional first part is the intro)
        h = S.add(text_el(sc["heading"], "serif_b", 66, C["forest"], CW), X0, 330, 0.0)
        y = 340 + h.height
        if sc.get("fr"):
            fr = S.add(text_el(sc["fr"], "sans_i", 34, C["teal"], CW, 1.3), X0, y, 0.3)
            y += fr.height + 10
        y += 40
        parts = sp[1:] if sc.get("intro") else sp
        size = 52 if len(sc["lines"]) <= 3 else 46
        for line, (a, b) in zip(sc["lines"], parts):
            dot = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
            ImageDraw.Draw(dot).ellipse((0, 0, 19, 19), fill=C["gold"])
            S.add(dot, X0, y + size * 0.42, a, "pop")
            words, hgt = R.words_el(line, "serif_b", size, C["forest"], CW - 50)
            R.assemble(S, words, X0 + 44, y, a, b)
            S.mark(X0 + 44, y - 4, max(im.width + dx for im, dx, dy, w in words if dy == 0), int(size * 1.25), a + 0.1, b + 0.2)
            y += hgt + 40
    elif k == "dialogue":
        S.add(pill("Listen", C["listening"], C["white"], 30), X0, 330, 0.0)
        ctx = S.add(text_el(sc["context"], "sans_i", 34, C["grey"], CW), X0, 410, 0.2)
        y = 410 + ctx.height + 30
        side, prev = 1, None
        for idx, ((who, line), (a, b)) in enumerate(zip(sc["lines"], sp)):
            if who != prev:          # speakers alternate left / right, whatever their number
                side, prev = 1 - side, who
            el = bubble(who, line, side)
            bx = X0 if side == 0 else X0 + CW - el.width
            S.add(el, bx, y, a, "pop")
            S.draws.append(("speak", bx + el.width + 20 if side == 0 else bx - 56, y + el.height / 2, a, b))
            y += el.height + 26
    elif k == "question":
        S.add(pill("Your turn", C["writing"], C["white"], 30), X0, 330, 0.0)
        q = S.add(text_el(sc["q"].replace("___", "_____"), "serif_b", 84, C["forest"], CW, 1.25), X0, 450, 0.1)
        S.draws.append(("ring", sp[0][1] + 0.1, st[1] - 0.1))
        ans = S.add(text_el("→ " + sc["a"], "serif_b", 96, C["teal"], CW), X0, 500 + q.height, st[1])
        S.mark(X0, 496 + q.height, ans.width, min(ans.height, 120), st[1] + 0.3, 1e9, C["right_bg"])
    elif k == "closing":
        S.add(text_el("Keep going", "serif_b", 84, C["forest"], CW), X0, 320, 0.0)
        c1 = card(CW, 250, C["white"])
        d = ImageDraw.Draw(c1)
        d.text((44, 40), "Full lesson + practice", font=font("sans_b", 32), fill=C["teal"])
        d.text((44, 100), "Link in the description", font=font("serif_b", 48), fill=C["forest"])
        S.add(c1, X0, 450, st[0])
        c2 = card(CW, 290, C["forest"])
        d = ImageDraw.Draw(c2)
        d.text((44, 40), "Full video lesson", font=font("sans_b", 32), fill=C["gold"])
        for i, l in enumerate(R.wrap(meta["long_title"], font("serif_b", 50), CW - 100)[:2]):
            d.text((44, 100 + i * 62), l, font=font("serif_b", 50), fill=C["ivory"])
        d.text((44, 226), "on the channel", font=font("sans", 30), fill=C["sage"])
        S.add(c2, X0, 730, st[1])
        px, py = X0, 1080
        for i, lab in enumerate(["Like", "Comment", "Subscribe"]):
            pl = pill(lab, C["gold"] if i == 2 else C["teal"], C["forest"] if i == 2 else C["white"], 38, (34, 16))
            S.add(pl, px, py, st[2] + i * 0.5, "pop")
            px += pl.width + 24
    return S


def centre_block(S, top=300, bottom=1330):
    """Vertically centre a light scene's content in the safe zone (a phone screen is tall)."""
    if S.dark or not S.els:
        return S
    y0 = min(y for _, _, y, _, _ in S.els)
    y1 = max([y + im.height for im, _, y, _, _ in S.els] + [d[2] + 80 for d in S.draws if d[0] == "qmark"])
    off = int(max(0, ((top + bottom) - (y0 + y1)) / 2 - 20))
    if not off:
        return S
    S.els = [(im, x, y + off, t, m) for im, x, y, t, m in S.els]
    S.under = [(x, y + off, w, h, a, b, c) for x, y, w, h, a, b, c in S.under]
    moved = []
    for d in S.draws:
        if d[0] in ("arrow", "strike", "speak", "qmark"):
            d = (d[0], d[1], d[2] + off) + tuple(d[3:])
        moved.append(d)
    S.draws = moved
    return S


def chrome(base, meta, dark):
    base.alpha_composite(meta["logo_dark" if dark else "logo_light"], (X0, 170))
    ImageDraw.Draw(base).text((X0 + 116, 205), meta["label"], font=font("sans", 28), fill=C["sage"] if dark else C["grey"])


def sub_chunks(text, a, b, n=7):
    """Split one voice part into short subtitle lines, timed by word weight."""
    words = text.split()
    groups = [words[i:i + n] for i in range(0, len(words), n)]
    if len(groups) > 1 and len(groups[-1]) <= 2:
        last = groups.pop()
        groups[-1] += last
    tot = sum(len(" ".join(g)) for g in groups) or 1
    out, t = [], a
    for g in groups:
        d = (b - a) * len(" ".join(g)) / tot
        out.append((t, t + d, " ".join(g)))
        t += d
    return out


def draw_sub(fr, txt):
    f = font("sans_b", 44)
    lines = R.wrap(txt, f, CW - 40)
    d = ImageDraw.Draw(fr)
    y = 1380
    for l in lines[:2]:
        w = f.getlength(l)
        x = (W - w) / 2 - 30
        d.rounded_rectangle((x - 20, y - 8, x + w + 20, y + 58), radius=14, fill=(15, 41, 38, 215))
        d.text((x, y), l, font=f, fill=C["ivory"])
        y += 72


def main():
    key = sys.argv[1]
    sheet_only = "--sheet-only" in sys.argv
    subs_only = "--subs-only" in sys.argv   # real voice timings, writes only the .srt
    spec = json.loads((R.HERE / "shorts" / f"{key}.json").read_text(encoding="utf-8"))
    scenes = spec["scenes"]
    if not sheet_only:
        missing = [f for f in R.VOICE_FILES if not (R.VOICES / f).is_file()]
        if missing:
            raise SystemExit(f"Kokoro models missing in {R.VOICES}: {', '.join(missing)}.")
    out = R.HERE / "out"
    out.mkdir(exist_ok=True)
    lvl, num = key.split("-")
    meta = {"label": spec["long_title"], "pill": f"{lvl.upper()} · {num}", "long_title": spec["long_title"],
            "logo_light": Image.open(R.ROOT / "tools/brand/logo-light-96.png").convert("RGBA"),
            "logo_dark": Image.open(R.ROOT / "tools/brand/logo-dark-96.png").convert("RGBA"),
            "logo_big_dark": Image.open(R.ROOT / "tools/brand/logo-dark-512.png").convert("RGBA").resize((400, 400))}
    audio, timeline, subs, t = [], [], [], 0.0
    for i, sc in enumerate(scenes):
        segs, cur, chunks = [], R.LEAD, [np.zeros(int(R.LEAD * SR), np.float32)]
        for j, ptxt in enumerate(sc["voice"]):
            a = np.zeros(int(len(ptxt.split()) / 2.3 * SR), np.float32) if sheet_only else R.tts(ptxt)
            segs.append((cur, cur + len(a) / SR))
            subs += [(t + x, t + y, s) for x, y, s in sub_chunks(R.clean_voice(ptxt).replace("blank", "___"), cur, cur + len(a) / SR)]
            chunks.append(a)
            cur += len(a) / SR
            if j < len(sc["voice"]) - 1:
                gap = sc.get("pause", GAP) if sc["kind"] == "question" else GAP
                chunks.append(np.zeros(int(gap * SR), np.float32))
                cur += gap
        tail = R.TAIL + BEAT.get(sc["kind"], 0.4)
        chunks.append(np.zeros(int(tail * SR), np.float32))
        clip = np.concatenate(chunks)
        n = int(round(len(clip) / SR * FPS))
        clip = np.pad(clip, (0, max(0, int(n * SR / FPS) - len(clip))))[: int(n * SR / FPS)]
        audio.append(clip)
        timeline.append((sc, segs, n, t))
        t += n / FPS
        print(f"voice {i + 1}/{len(scenes)} {sc['kind']} {n / FPS:.1f}s", flush=True)
    total = sum(n for _, _, n, _ in timeline)
    stem = f"short-{key}"
    with open(out / f"{stem}.srt", "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(R.pad_cues(subs), 1):
            f.write(f"{i}\n{R.srt_time(a)} --> {R.srt_time(b)}\n{txt}\n\n")
    if subs_only:
        print("OK", out / f"{stem}.srt")
        return

    def frame(sc, segs, n, t0, fi, done):
        S = centre_block(layout(sc, segs, meta))
        base = Image.new("RGBA", (W, H), (0, 0, 0, 0) if S.dark else C["ivory"])
        if not S.dark:
            chrome(base, meta, False)
        return S, base

    if sheet_only:
        thumbs = []
        for sc, segs, n, t0 in timeline:
            S, base = frame(sc, segs, n, t0, n - 1, 0)
            thumbs.append(R.draw_frame(base, S, (n - 1) / FPS, 0.5).convert("RGB").resize((W // 5, H // 5)))
        R.save_sheet(thumbs, out / f"{stem}-scenes.png")
        print("OK sheet", f"estimated {total / FPS:.0f}s")
        return
    pcm = (np.clip(np.concatenate(audio), -1, 1) * 32767).astype("<i2")
    wav = out / f"{stem}.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    mp4 = out / f"{stem}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4)],
                          stdin=subprocess.PIPE)
    thumbs, done = [], 0
    for sc, segs, n, t0 in timeline:
        S, base = frame(sc, segs, n, t0, 0, done)
        for fi in range(n):
            tt = fi / FPS
            fr = R.draw_frame(base, S, tt, (done + fi) / total).convert("RGBA")
            now = t0 + tt
            cur = next((s for a, b, s in subs if a <= now < b + 0.15), None)
            if cur and sc["kind"] not in ("greeting", "signoff"):
                draw_sub(fr, cur)
            fr = fr.convert("RGB")
            ff.stdin.write(fr.tobytes())
            if fi == n - 1:
                thumbs.append(fr.resize((W // 5, H // 5)))
        done += n
        print(f"frames {done}/{total}", flush=True)
    ff.stdin.close()
    ff.wait()
    R.save_sheet(thumbs, out / f"{stem}-scenes.png")
    print("OK", mp4, f"{total / FPS:.1f}s")


if __name__ == "__main__":
    main()
