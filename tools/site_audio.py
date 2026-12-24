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
from multiprocessing import Pool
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


WOMEN = set("Ama Amina Aminata Amélie Anna Awa Aya Aïcha Aïssatou Bintou Chloé Claire Clara Clarisse Clémence Divine Elena Esther Fatima Fatou Grace Grandma Grâce Hannah Hélène "
            "Ingrid Inès Jasmine Joanne Joëlle Julie Kemi Laura Laure Leïla Lina Linda Lucie Léa Mariam Marie Martine Mathilde Maya Mia Mireille Moana Nadia Nadine Nadège Nathalie "
            "Ngono Nina Nora Priya Rachel Rose Sabrina Samira Sandra Sandrine Sarah Sofia Sophie Valérie Wanjiru Yasmina Yasmine Zoé Élodie Émilie Mama Mme Mrs Ms Miss Mum".split())
MEN = set("Adama Ahmed Ali Ben Brice Bruno Daniel David Didier Emmanuel Eric Gabriel Hugo Ibrahim Ibrahima Jake Jean-Paul Jonathan Joseph Joël Julien Jérôme Karim Kevin Koffi Kofi Kwame Kévin "
          "Liam Luc Lucas Malik Marc Marco Martin Maxime Moussa Nicolas Olivier Omar Ousmane Patrick Paul Pierre Pieter Rachid Ryan Sami Samuel Serge Thomas Théo Tom Tunde Victor Yanis Youssef Étienne "
          "M. Mr Dad Grandpa".split())


def cast(speakers: list[str], key: str) -> dict[str, str]:
    """Speaker -> voice for a dialogue: the voice follows the first name when it is known, otherwise genders
    alternate; accents (US / UK) alternate and two speakers never share a voice while one is free."""
    us_f, uk_f, us_m, uk_m = ("af_heart", "af_bella"), ("bf_emma",), ("am_michael", "am_fenrir"), ("bm_george",)
    h = _h(key)
    first_us, first_female = h % 2 == 0, (h >> 1) % 2 == 0
    out = {}
    for name in speakers:
        if name not in out:
            i, first = len(out), name.split()[0]
            us = first_us if i % 2 == 0 else not first_us
            female = first in WOMEN or (first not in MEN and (first_female if i % 2 == 0 else not first_female))
            near, far = ((us_f, uk_f) if us else (uk_f, us_f)) if female else ((us_m, uk_m) if us else (uk_m, us_m))
            k = (h >> 2) % len(near)
            pool = [*near[k:], *near[:k], *far]
            out[name] = next((v for v in pool if v not in out.values()), pool[0])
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


def recorded(text: str) -> str:
    """Clip ids of a sentence read by its default voice, or "" while one is missing (review cards)."""
    ids = [clip_id(s, voice_for(text)) for s in sentences(text)]
    return " ".join(ids) if ids and all((CLIPS / f"{i}.mp3").is_file() for i in ids) else ""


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
    CLIPS.mkdir(exist_ok=True)
    jobs = os.cpu_count() or 1
    with Pool(jobs, initializer=_start) as pool:
        for k, _ in enumerate(pool.imap_unordered(_record, [(i, *v) for i, v in todo.items()], chunksize=4), 1):
            if k % 100 == 0 or k == len(todo):
                print(f"{k} / {len(todo)}", flush=True)
    print(f"OK: {len(todo)} clip(s) generated")
    return 0


def _start():
    """One Kokoro model per process, one thread each: faster than one process using every core."""
    global KOKORO
    import onnxruntime
    from kokoro_onnx import Kokoro
    opts = onnxruntime.SessionOptions()
    opts.intra_op_num_threads = 1
    KOKORO = Kokoro.from_session(onnxruntime.InferenceSession(str(VOICES / "kokoro-v1.0.onnx"), opts, providers=["CPUExecutionProvider"]), str(VOICES / "voices-v1.0.bin"))


def _record(job):
    import wave
    import numpy as np
    i, voice, s, speed = job
    audio, sr = KOKORO.create(s, voice=voice, speed=speed, lang="en-gb" if voice.startswith("b") else "en-us")
    with tempfile.TemporaryDirectory() as tmp:
        wav, mp3 = Path(tmp) / "a.wav", Path(tmp) / "a.mp3"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
        # 32 kbit/s mono is clear for speech and light on mobile data (about 10 KB per sentence)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                        "-ac", "1", "-b:a", "32k", str(mp3)], check=True)
        shutil.move(mp3, CLIPS / f"{i}.mp3")  # a clip only appears once it is complete
    return i


if __name__ == "__main__":
    sys.exit(main())
