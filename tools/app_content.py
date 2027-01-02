#!/usr/bin/env python3
"""Content of the phone app (mobile/), made from the same lessons and Speak units as the site.

    python3 tools/app_content.py      # writes mobile/src/content/ (never committed, never edited by hand)

One small file per lesson and per Speak topic, in French and in English, with the recorded clips of every sentence.
tools/build.py also calls publish(): the same content goes on the site (assets/app/), where the app fetches the lessons
corrected since it was made. The sounds of level A1 go inside the app; the others are downloaded from the site lesson by lesson.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import site_audio  # noqa: E402
import speaking  # noqa: E402
from roleplay import BUY_TIME, RETURNS, SURPRISES  # noqa: E402
from spoken import spoken  # noqa: E402
from validate_speaking import load_themes  # noqa: E402

OUT = ROOT.parent / "mobile" / "src" / "content"
LEVELS = ("A1", "A2", "B1", "B2", "C1")
INSIDE = "A1"                                  # level whose sounds are in the app
missing: set[str] = set()
inside: set[str] = set()


def clips(text: str, voice: str = "", level: str = "") -> list[str]:
    """Recorded clips of a text already made readable, or [] (the phone's own voice reads it then)."""
    if not text:
        return []
    ids = [site_audio.clip_id(s, voice or site_audio.voice_for(text)) for s in site_audio.sentences(text)]
    if not ids or not all((site_audio.CLIPS / f"{i}.mp3").is_file() for i in ids):
        missing.add(text)
        return []
    if level == INSIDE:
        inside.update(ids)
    return ids


def word_say(word: str, sentence: str) -> str:      # same text as tools/build.py, so that the clip exists
    say = spoken(sentence)
    return f"{word[0].upper() + word[1:]}. {say}" if re.fullmatch(r"[A-Za-z' ’-]+", word) else say


def lesson(d: dict) -> dict:
    lv, lid = d["niveau"], f"{d['niveau'].lower()}-{d['n']:03d}"
    dl, traps = d["dialogue"], dict(d.get("mots_pieges") or [])
    cast = site_audio.cast([x[0] for x in dl["lignes"]], lid)
    m = d.get("mission")
    return {
        "id": lid, "n": d["n"], "level": lv, "title": d["titre"], "intro": d["intro"], "goals": d["objectifs"],
        "warmup": d.get("echauffement") or [],
        "sections": [{"title": s["titre"], "text": s["texte"],
                      "table": {"head": s["tableau"]["entetes"], "rows": s["tableau"]["lignes"]} if s.get("tableau") else None,
                      "examples": [{"en": a, "note": b, "say": spoken(a), "clips": clips(spoken(a), "", lv)} for a, b in s.get("exemples") or []],
                      "note": s.get("note") or ""} for s in d["sections"]],
        "formula": d["formule"], "sound": d["prononciation"],
        "mistakes": [{"wrong": a, "right": b, "why": c} for a, b, c in d["erreurs"]],
        "nuances": [{"ok": a, "better": b, "why": c} for a, b, c in d.get("nuances") or []],
        "dialogue": {"scene": dl["contexte"], "lines": [{"who": w, "en": a, "tr": b, "say": spoken(a), "clips": clips(spoken(a), cast[w], lv)} for w, a, b in dl["lignes"]]},
        "words": [{"w": w, "ex": s, "def": x, "trap": traps.get(w, ""), "say": word_say(w, s), "clips": clips(word_say(w, s), "", lv)} for w, s, x in d["mots"]],
        "exercises": [{"title": re.sub(r"^\d+\.\s*", "", x["titre"]), "brief": x["consigne"], "items": x["items"]} for x in d["exercices"]],
        "mission": {"scene": m["situation"], "lines": [{"en": a, "tr": b, "clips": clips(spoken(a), "", lv), "say": spoken(a)} for a, b in m["phrases"]], "todo": m["consignes"]} if m else None,
        "can": d.get("je_sais") or [], "homework": d.get("devoir") or "", "keep": d["a_retenir"], "links": d["liens"],
    }


def pair(text: str) -> dict:
    a, _, b = text.partition(" — ")
    return {"en": a, "tr": b}


def unit(topic: dict, level: str, u: dict) -> dict:
    cast = site_audio.cast([a for a, _ in u["dialogue"]], topic["id"] + level)
    return {
        "level": level, "scene": u["scenario"], "goals": u["outcomes"],
        "lines": [{"who": a, "en": b, "say": b, "clips": clips(b, cast[a], level)} for a, b in u["dialogue"]],
        "phrases": [pair(x) for x in u["expressions"]], "words": [{"w": a, "ex": b, "def": c} for a, b, c in u["vocabulary"]],
        "grammar": u["grammar"], "sound": u["pronunciation"], "questions": [pair(x) for x in u["questions"]],
        "roleplay": u["roleplay"], "free": u["free_speaking"], "writing": u["writing"], "can": u["self_check"],
    }


def videos() -> dict:
    """Lesson id -> [YouTube id, date from which the video is public, or '']. The same list is on the site (assets/videos.json), where the app looks for new ones."""
    data = json.loads((ROOT / "data" / "videos.json").read_text(encoding="utf-8"))
    return {k: [v, ""] if isinstance(v, str) else [v["id"], v.get("from", "")] for k, v in data.items() if not k.startswith("_")}


def put(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump(data), encoding="utf-8")


def dump(data) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def mark(data) -> str:
    """Short fingerprint: tells the app that a lesson has changed."""
    return hashlib.sha256(dump(data).encode()).hexdigest()[:10]


def everything(lang: str) -> tuple[list[dict], dict, dict]:
    """(lessons in order, catalogue of Speak, topic id -> units)."""
    lessons = [lesson(json.loads(p.read_text(encoding="utf-8"))) for p in sorted((ROOT / "data" / lang / "lessons").glob("*.json"), key=lambda p: int(p.stem[3:]))]
    cat = speaking.build_catalogue(load_themes(lang), lang)
    return lessons, cat, {t["id"]: {lv: unit(t, lv, u) for lv, u in t["levels"].items() if u["status"] == "published"} for t in cat["topics"]}


def publish(out: Path) -> None:
    """Content for the apps already installed: packs of ten lessons or topics, and list.json with the fingerprint of each one.
    The folder v1 is the format: an app that reads v1 must always find it there. A change of format goes to v2, beside it."""
    listing = {}
    for lang in ("fr", "en"):
        lessons, _, topics = everything(lang)
        for kind, items in (("l", [(x["id"], x) for x in lessons]), ("t", sorted(topics.items()))):
            for i in range(0, len(items), 10):
                name = f"{lang}-{kind}{i // 10 + 1:02d}"
                put(out / "v1" / f"{name}.json", dict(items[i:i + 10]))
                listing[name] = {k: mark(v) for k, v in items[i:i + 10]}
    put(out / "v1" / "list.json", listing)


def main() -> int:
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    index, loaders, marks = {}, [], {}
    for lang in ("fr", "en"):
        lessons = []
        whole, cat, units_of = everything(lang)
        marks[lang] = {x["id"]: mark(x) for x in whole} | {k: mark(v) for k, v in units_of.items()}
        for one in whole:
            put(OUT / lang / "lessons" / f"{one['id']}.json", one)
            lessons.append({k: one[k] for k in ("id", "n", "level", "title")} | {"goal": one["goals"][0], "words": [w["w"] for w in one["words"]]})
        topics = []
        for t in cat["topics"]:
            units = units_of[t["id"]]
            put(OUT / lang / "topics" / f"{t['id']}.json", units)
            topics.append({"id": t["id"], "universe": t["category_id"], "title": t["title"], "about": t["description"], "levels": list(units)})
        index[lang] = {"lessons": lessons, "topics": topics, "universes": [{"id": c["id"], "title": c["title"], "about": c["description"]} for c in cat["categories"]]}
        put(OUT / lang / "index.json", index[lang])
        loaders.append(f"  {lang}: {{\n    index: () => require('./{lang}/index.json'),\n    lessons: {{\n"
                       + "".join(f"      '{x['id']}': () => require('./{lang}/lessons/{x['id']}.json'),\n" for x in lessons) + "    },\n    topics: {\n"
                       + "".join(f"      '{x['id']}': () => require('./{lang}/topics/{x['id']}.json'),\n" for x in topics) + "    },\n  },\n")
    assert [x["id"] for x in index["fr"]["lessons"]] == [x["id"] for x in index["en"]["lessons"]]
    put(OUT / "roleplay.json", {lv: {"surprises": SURPRISES[lv], "returns": RETURNS[lv], "time": BUY_TIME[lv]} for lv in LEVELS})
    (OUT / "load.js").write_text("// Made by tools/app_content.py. One loader per file, so that the app only reads what is open.\nmodule.exports = {\n" + "".join(loaders) + "};\n", encoding="utf-8")
    sounds = OUT / "sounds"
    sounds.mkdir()
    for i in sorted(inside):
        shutil.copyfile(site_audio.CLIPS / f"{i}.mp3", sounds / f"s{i}.mp3")       # Android names must start with a letter
    (OUT / "sounds.js").write_text("// Made by tools/app_content.py: the sounds of level A1, inside the app.\nmodule.exports = {\n" + "".join(f"  '{i}': require('./sounds/s{i}.mp3'),\n" for i in sorted(inside)) + "};\n", encoding="utf-8")
    put(OUT / "marks.json", marks)
    put(OUT / "videos.json", videos())
    logo = base64.b64encode((ROOT / "brand" / "logo-dark-96.png").read_bytes()).decode()
    (OUT / "logo.js").write_text(f"// Made by tools/app_content.py: the logo of the PDF sheets.\nmodule.exports = 'data:image/png;base64,{logo}';\n", encoding="utf-8")
    # The app corrects exercises with the very same code as the site.
    src = (ROOT / "practice.js").read_text(encoding="utf-8")
    grade = src[src.index("const JGGrade="):src.index("if(typeof module!==")]
    (OUT / "grade.js").write_text("// Copied from tools/practice.js by tools/app_content.py.\n" + grade + "module.exports=JGGrade;\n", encoding="utf-8")
    size = sum(p.stat().st_size for p in sounds.iterdir()) / 1e6
    print(f"OK: {len(index['fr']['lessons'])} lessons and {len(index['fr']['topics'])} topics in two languages, {len(inside)} sounds inside the app ({size:.0f} MB), {len(missing)} texts without a clip")
    for m in sorted(missing)[:5]:
        print("   ", m[:90])
    return 0


if __name__ == "__main__":
    sys.exit(main())
