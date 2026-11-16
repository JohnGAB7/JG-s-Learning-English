#!/usr/bin/env python3
"""Recorded synthetic voices for the site's "Listen" buttons (Kokoro, several voices; the videos use af_heart only).

    python3 tools/build.py              # first build: finds every data-speak-text in docs/
    python3 tools/site_audio.py         # generates the missing clips in tools/audio/ (needs Kokoro models)
    python3 tools/build.py              # second build: copies the clips and wires them into the pages

Each button's text is split into sentences; one MP3 clip per sentence, named by a hash of its text, so the
player can stop between sentences and leave a pause for "listen and repeat". A button keeps the browser's
speech synthesis as a fallback when a clip is missing. Kokoro is a synthetic voice: never present it as a human.
Models: JGLE_KOKORO_DIR, or le-monde-en-chiffres/production/voix (see tools/videos/render.py).
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
CLIPS = ROOT / "audio"
VOICES = Path(os.environ.get("JGLE_KOKORO_DIR") or ROOT.parents[1] / "le-monde-en-chiffres" / "production" / "voix")
SPEED = 0.9
# English Kokoro voices graded C+ or better in hexgrad/Kokoro-82M VOICES.md (af_heart A, af_bella A-, bf_emma B-,
# am_michael / am_fenrir C+) plus bm_george (C, the best British male) so learners hear US and UK accents.
# Videos stay on af_heart only (JG, 2026-11-15 22:17).
FEMALE = ("af_heart", "af_bella", "bf_emma")
MALE = ("am_michael", "am_fenrir", "bm_george")
ALL = ("af_heart", "am_michael", "bf_emma", "bm_george", "af_bella", "am_fenrir")
TAG = re.compile(r'<button\b[^>]*\bdata-speak-text="[^"]*"[^>]*>')
ATTR = re.compile(r'([\w-]+)="([^"]*)"')


def _h(text: str) -> int:
    return int(hashlib.sha1(text.encode()).hexdigest(), 16)


def voice_for(text: str) -> str:
    return ALL[_h(text) % len(ALL)]


def cast(speakers: list[str], key: str) -> dict[str, str]:
    """Speaker -> voice for a dialogue: alternate gender AND accent (US / UK), varied from one dialogue to the next."""
    us_f, uk_f, us_m, uk_m = ("af_heart", "af_bella"), ("bf_emma",), ("am_michael", "am_fenrir"), ("bm_george",)
    h = _h(key)
    first_us, first_female = h % 2 == 0, (h >> 1) % 2 == 0
    out = {}
    for name in speakers:
        if name not in out:
            i = len(out)
            us = first_us if i % 2 == 0 else not first_us
            female = first_female if i % 2 == 0 else not first_female
            pool = (us_f if us else uk_f) if female else (us_m if us else uk_m)
            out[name] = pool[(h >> 2) % len(pool)] if i < 2 else pool[(h + i) % len(pool)]
    return out


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?…])\s+", " ".join(text.split()))
    return [p for p in parts if re.search(r"[A-Za-z]", p)]


def clip_id(sentence: str, voice: str = "af_heart", speed: float = SPEED) -> str:
    return hashlib.sha1(f"{voice}|{speed}|{sentence}".encode()).hexdigest()[:12]


def plan(tag: str) -> list[tuple[str, str, str, float]]:
    """(clip id, voice, sentence, speed) for one button tag."""
    a = {k: html.unescape(v) for k, v in ATTR.findall(tag)}
    try:
        speed = round(min(1.1, max(0.75, float(a.get("data-speak-rate") or SPEED))), 2)
    except ValueError:
        speed = SPEED
    if a.get("data-speak-turns"):
        turns = [(v, t) for v, t in json.loads(a["data-speak-turns"])]
    else:
        turns = [(a.get("data-speak-voice") or voice_for(a["data-speak-text"]), a["data-speak-text"])]
    return [(clip_id(s, v, speed), v, s, speed) for v, t in turns for s in sentences(t)]


def wire(docs: Path = DOCS) -> int:
    """Copy clips to docs/assets/audio and add data-speak-clips to every button whose clips all exist."""
    out = docs / "assets" / "audio"
    out.mkdir(parents=True, exist_ok=True)
    wired = 0
    for page in docs.rglob("*.html"):
        if page.relative_to(docs).parts[:1] == ("docs",):
            continue
        src = page.read_text(encoding="utf-8")

        def add(m):
            nonlocal wired
            ids = [p[0] for p in plan(m.group(0))]
            if not ids or not all((CLIPS / f"{i}.mp3").is_file() for i in ids):
                return m.group(0)
            for i in ids:
                if not (out / f"{i}.mp3").exists():
                    shutil.copyfile(CLIPS / f"{i}.mp3", out / f"{i}.mp3")
            wired += 1
            return m.group(0)[:-1] + f' data-speak-clips="{" ".join(ids)}">'

        new = TAG.sub(add, src)
        if new != src:
            page.write_text(new, encoding="utf-8")
    return wired


def main() -> int:
    todo = {}
    for page in DOCS.rglob("*.html"):
        for m in TAG.finditer(page.read_text(encoding="utf-8")):
            for cid, voice, sent, speed in plan(m.group(0)):
                if not (CLIPS / f"{cid}.mp3").is_file():
                    todo[cid] = (voice, sent, speed)
    if not todo:
        print("OK: every clip exists")
        return 0
    from kokoro_onnx import Kokoro
    import wave
    import numpy as np
    k = Kokoro(str(VOICES / "kokoro-v1.0.onnx"), str(VOICES / "voices-v1.0.bin"))
    CLIPS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for i, (voice, s, speed) in todo.items():
            audio, sr = k.create(s, voice=voice, speed=speed, lang="en-gb" if voice.startswith("b") else "en-us")
            wav = Path(tmp) / f"{i}.wav"
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
                w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                            "-ac", "1", "-b:a", "64k", str(CLIPS / f"{i}.mp3")], check=True)
            print(i, voice, speed, s)
    print(f"OK: {len(todo)} clip(s) generated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
