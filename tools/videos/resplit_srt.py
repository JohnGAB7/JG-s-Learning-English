#!/usr/bin/env python3
"""Re-cut existing .srt files into one-line cues (JG, 2026-11-16), without re-rendering the video.
    python3 tools/videos/resplit_srt.py file.srt [...]   (in place; max 42 characters per cue)"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import one_line_cues, pad_cues, srt_time  # noqa: E402


def t2s(x):
    h, m, s = x.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def resplit(path, maxc=42):
    blocks = [b for b in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8").strip()) if b.strip()]
    cues = []
    for b in blocks:
        lines = b.strip().split("\n")
        a, z = [t2s(x.strip()) for x in lines[1].split("-->")]
        cues += one_line_cues(a, z, " ".join(lines[2:]), maxc)
    Path(path).write_text("".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(pad_cues(cues), 1)), encoding="utf-8")
    return len(blocks), len(cues), max(len(t) for *_, t in cues)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, *resplit(p))
