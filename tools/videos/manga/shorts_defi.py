#!/usr/bin/env python3
""""One take" Shorts (JG, 2026-12-29, from his TikTok Creator Insights): 20 to 30 seconds, John alone.

    python3 tools/videos/manga/shorts_defi.py [a1-006 ...]

Format (charter, section 13):
1. a challenge from the first second, on screen and spoken: "Can you say this in one take?";
2. ONE sentence from an already published lesson, said three times, with a pause to repeat after each;
3. one word changes, and the new sentence is said once more, with its pause;
4. the end asks the viewer to write their own sentence in the comments (no "link in bio" card, no promise).

Each entry only reuses a sentence of its lesson (tools/data/en/lessons/<id>.json): nothing is invented. Writes
tools/videos/manga/storyboards/defi-<id>.json; render it with render-videos.yml (parts=manga, ids=defi-<id>)
and keep only defi-<id>-short.mp4 and .srt (the 16:9 file of the same run is not used).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import storyboard as sbm

HERE = Path(__file__).resolve().parent

DEFIS = {
    "a1-006": {
        "lecon": "a1-006",
        "niveau": "A1",
        "phrase": "I get up at six every day.",
        "mot": ("six", "seven"),
        "decor": "Morning, at home",
    },
}


def build(key: str) -> dict:
    d = DEFIS[key]
    old, new = d["mot"]
    second = d["phrase"].replace(old, new, 1)
    assert second != d["phrase"], key
    say = sbm.secs(d["phrase"])
    cast = {"john": ""}
    rep = lambda n: [sbm.line("john", d["phrase"], "neutre", pause=round(say * 0.8, 1)) for _ in range(n)]
    pages = [
        {"type": "dialogue", "decor": d["decor"], "personnages": cast,
         "lignes": [sbm.line("john", "Can you say this in one take?", "explique")]},
        {"type": "shadowing", "personnages": cast, "lignes": rep(3)},
        {"type": "dialogue", "decor": d["decor"], "personnages": cast,
         "lignes": [sbm.line("john", f"Now change one word: {new}.", "explique")]},
        {"type": "shadowing", "personnages": cast,
         "lignes": [sbm.line("john", second, "neutre", pause=round(sbm.secs(second) * 0.8, 1))]},
        {"type": "dialogue", "decor": d["decor"], "personnages": cast,
         "lignes": [sbm.line("john", "Your turn: write your own sentence in the comments!", "pouce")]},
    ]
    sb = {"id": f"defi-{key}", "serie": "One take", "lecon": d["lecon"], "niveau": d["niveau"], "numero": int(d["lecon"][3:]),
          "titre": "Can you say this in one take?", "etat": "relu-auteur", "personnages_secondaires": {},
          "pages": pages, "short": list(range(len(pages))),
          "fin_short": ["Write your own sentence in the comments!", "Follow for more English!"]}
    sb["duree_estimee_s"] = round(sum(l["duree"] + l.get("pause", 0) + 0.4 for p in pages for l in p["lignes"]) + 3, 1)
    text = json.dumps(sb, ensure_ascii=False)
    if sbm.ABBREV.search(text):
        raise SystemExit(f"{key}: abbreviation found (charter, section 6)")
    lesson = json.dumps(sbm.load("en", d["lecon"]), ensure_ascii=False)
    if d["phrase"].rstrip(".") not in lesson:
        print(f"note: '{d['phrase']}' is not written as such in {d['lecon']}; check it matches the lesson")
    return sb


def main(keys: list[str]) -> None:
    for key in keys or list(DEFIS):
        sb = build(key)
        (sbm.OUT / f"{sb['id']}.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{sb['id']}: {len(sb['pages'])} pages, about {sb['duree_estimee_s']:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
