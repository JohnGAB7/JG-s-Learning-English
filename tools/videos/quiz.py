#!/usr/bin/env python3
"""Check a YouTube quiz manifest and resolve its timestamps from the real render.

    python3 tools/videos/quiz.py a1-001   -> tools/videos/out/a1-001-quiz.md (to type into YouTube Studio)

YouTube Studio quizzes (long videos): at most 10 per video, 2-4 choices, one correct answer, optional
explanation. They are added by hand in YouTube Studio (Editor > Quizzes) and cannot be edited once saved:
delete and recreate. Nothing here publishes to YouTube.
Each quiz sits at the END of a pedagogical stage ("after_stage"), i.e. at the start of the next stage.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def mmss(t: float) -> str:
    m, s = divmod(int(t), 60)
    return f"{m}:{s:02d}"


def main(key: str) -> None:
    man = json.loads((HERE / "quiz" / f"{key}.json").read_text(encoding="utf-8"))
    meta = json.loads((HERE / "out" / f"{key}-meta.json").read_text(encoding="utf-8"))
    scenes = meta["scenes"]
    qs = man["quizzes"]
    errors = []
    if len(qs) > 10:
        errors.append(f"{len(qs)} quizzes: YouTube allows 10 per video")
    rows = []
    for n, q in enumerate(qs, 1):
        if not 2 <= len(q["choices"]) <= 4:
            errors.append(f"quiz {n}: {len(q['choices'])} choices (2-4 allowed)")
        if q["answer"] not in q["choices"]:
            errors.append(f"quiz {n}: answer not among the choices")
        idx = [s["i"] for s in scenes if s["stage"] == q["after_stage"]]
        if not idx:
            errors.append(f"quiz {n}: stage {q['after_stage']!r} not in the render")
            continue
        nxt = idx[-1] + 1
        t = scenes[nxt]["start_s"] if nxt < len(scenes) else meta["duration_s"] - 5
        rows.append((t, n, q))
    if errors:
        raise SystemExit("\n".join(errors))
    lines = [f"# YouTube quizzes — {key.upper()} (video {mmss(meta['duration_s'])})", "",
             "Add by hand in YouTube Studio > Content > the video > Editor > Quizzes. Saved quizzes cannot be edited.", ""]
    for t, n, q in sorted(rows, key=lambda r: r[0]):
        lines += [f"## Quiz {n} at {mmss(t)} (after: {q['after_stage']})", "",
                  f"**Question:** {q['question']}", ""]
        lines += [f"- {'**' + c + '** (correct)' if c == q['answer'] else c}" for c in q["choices"]]
        lines += ["", f"**Explanation:** {q['explanation']}", "",
                  f"Objective: {q['objective']} · difficulty: {q['difficulty']}", ""]
    out = HERE / "out" / f"{key}-quiz.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("OK", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "a1-001")
