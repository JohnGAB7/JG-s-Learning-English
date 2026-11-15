#!/usr/bin/env python3
"""Recorded synthetic voice for the site's "Listen" buttons (Kokoro af_heart, the same voice as the videos).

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
ATTR = re.compile(r'data-speak-text="([^"]*)"')


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?…])\s+", " ".join(text.split()))
    return [p for p in parts if re.search(r"[A-Za-z]", p)]


def clip_id(sentence: str) -> str:
    return hashlib.sha1(f"af_heart|{SPEED}|{sentence}".encode()).hexdigest()[:12]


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
            ids = [clip_id(s) for s in sentences(html.unescape(m.group(1)))]
            if not ids or not all((CLIPS / f"{i}.mp3").is_file() for i in ids):
                return m.group(0)
            for i in ids:
                if not (out / f"{i}.mp3").exists():
                    shutil.copyfile(CLIPS / f"{i}.mp3", out / f"{i}.mp3")
            wired += 1
            return f'{m.group(0)} data-speak-clips="{" ".join(ids)}"'

        new = ATTR.sub(add, src)
        if new != src:
            page.write_text(new, encoding="utf-8")
    return wired


def main() -> int:
    todo = {}
    for page in DOCS.rglob("*.html"):
        for m in ATTR.finditer(page.read_text(encoding="utf-8")):
            for s in sentences(html.unescape(m.group(1))):
                if not (CLIPS / f"{clip_id(s)}.mp3").is_file():
                    todo[clip_id(s)] = s
    if not todo:
        print("OK: every clip exists")
        return 0
    from kokoro_onnx import Kokoro
    import wave
    import numpy as np
    k = Kokoro(str(VOICES / "kokoro-v1.0.onnx"), str(VOICES / "voices-v1.0.bin"))
    CLIPS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for i, s in todo.items():
            audio, sr = k.create(s, voice="af_heart", speed=SPEED, lang="en-us")
            wav = Path(tmp) / f"{i}.wav"
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
                w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                            "-ac", "1", "-b:a", "64k", str(CLIPS / f"{i}.mp3")], check=True)
            print(i, s)
    print(f"OK: {len(todo)} clip(s) generated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
