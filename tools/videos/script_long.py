#!/usr/bin/env python3
"""Generate the script + storyboard of a LONG horizontal (16:9) lesson video from the lesson JSON.

    python3 tools/videos/script_long.py a1-001 [b1-091 ...]   -> tools/videos/long/<id>.md

Rules (JG, 2026-11-15): English voice only (Kokoro af_heart), French only as on-screen captions,
own brand (JG's Learning English logo + palette), animated scenes, every sentence from the lesson.
The opening and the closing are fixed; the body follows the lesson section by section.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "tools" / "data"
OUT = Path(__file__).resolve().parent / "long"

GREETING = "Hello! Let's make English clearer, more natural, and easier to use in everyday life."
SIGN_OFF = "JG's Learning English. Clear English. For everyone."
WPM = 140            # af_heart at speed 0.95, measured on the A1-001 test sentence
ITEMS_PER_EXERCISE = 3
ANSWER_PAUSE = 4      # seconds of silence for the learner to answer
REPEAT_PAUSE = 3      # seconds of silence for listen-and-repeat
OPEN_TASK_PAUSE = 20  # seconds for an open production task, before the model answer


def lesson(lang: str, key: str) -> dict:
    return json.loads((DATA / lang / "lessons" / f"{key}.json").read_text(encoding="utf-8"))


def programme_title(key: str) -> str | None:
    """Title of a lesson in the programme (used for the next-video card)."""
    f = DATA / "en" / "lessons" / f"{key}.json"
    return json.loads(f.read_text(encoding="utf-8"))["titre"] if f.exists() else None


def say(text: str) -> float:
    return len(text.split()) / WPM * 60


class Script:
    def __init__(self):
        self.rows: list[tuple[str, str, str, float]] = []
        self.scenes: list[dict] = []   # structured scenes for tools/videos/render.py
        self.stage = "opening"         # pedagogical function (tools/videos/STANDARD.md §1)

    def add(self, visual: str, screen: str, voice: str, pause: float = 0.0, kind: str = "text", **fields):
        self.rows.append((self.stage, visual, screen, voice, say(voice) + pause + 0.6))
        self.scenes.append({"kind": kind, "stage": self.stage, "voice": voice, "pause": pause, "screen": screen, **fields})

    def total(self) -> float:
        return sum(r[4] for r in self.rows)


def pairs(en_list, fr_list, what: str, key: str):
    """Pair EN/FR items, refusing silent truncation when the two editions differ."""
    if len(en_list) != len(fr_list):
        raise SystemExit(f"{key}: {what} count differs between EN ({len(en_list)}) and FR ({len(fr_list)})")
    return list(zip(en_list, fr_list))


def spoken_row(headers, row, where="") -> str:
    """One table row as clean spoken English: 'Subject: I. Full form: I am. …'.
    A row whose cell count differs from the headers is an error: zip() would silently drop cells."""
    if len(headers) != len(row):
        raise SystemExit(f"{where}: table row has {len(row)} cells but {len(headers)} headers: {row}")
    parts = []
    for h, c in zip(headers, row):
        c = str(c).strip().rstrip(".")
        if c:
            parts.append(f"{h}: {c}." if h else f"{c}.")
    return " ".join(parts)


MODEL_PREFIXES = ("example answer", "model answer", "sample answer")


def esc(s: str) -> str:
    return str(s).replace("|", "/").replace("\n", " ")


FAMILIES = ("grammar", "vocabulary", "pronunciation", "listening", "speaking", "reading", "writing", "review")


def family(key: str, en: dict) -> str:
    """Video family (see tools/videos/STANDARD.md §2). Lessons may set "famille"; the A1-C1 Foundations
    lessons are grammar & sentence building unless they say otherwise."""
    f = en.get("famille", "grammar")
    if f not in FAMILIES:
        raise SystemExit(f"{key}: unknown famille {f!r}")
    return f


def build(key: str) -> str:
    en, fr = lesson("en", key), lesson("fr", key)
    lvl, n = key.split("-")
    nxt = f"{lvl}-{int(n) + 1:03d}"
    nxt_title = programme_title(nxt) or "the next lesson"
    fam = family(key, en)
    s = Script()
    d = en["dialogue"]
    speakers = sorted({x[0] for x in d["lignes"]})
    exercises = en["exercices"]
    closed = [ex for ex in exercises if not any(q.strip().lower().startswith(MODEL_PREFIXES) for q, _ in ex["items"])]
    # items kept back for warm-up and knowledge check (never shown in guided practice)
    warm = closed[0]["items"][0] if closed else None
    checks = [(*ex["items"][ITEMS_PER_EXERCISE], ex["consigne"]) for ex in closed if len(ex["items"]) > ITEMS_PER_EXERCISE][:3]

    def stage(name):
        s.stage = name

    # 1. Opening / Hook -----------------------------------------------------------------------------
    stage("opening")
    s.add("Logo animation (own brand), warm background; the greeting types in.", GREETING, GREETING, kind="greeting", text=GREETING)
    first = d["lignes"][:2]
    s.add("Hook: two lines of the lesson's real dialogue pop in; a question mark pulses.",
          " / ".join(f"{w}: {l}" for w, l, *_ in first),
          " ".join(l for _, l, *_ in first) + " By the end of this video, you can say this too.",
          kind="hook", lines=[[w, l] for w, l, *_ in first], speakers=speakers, context=d["contexte"])
    # 2. Learning goals -----------------------------------------------------------------------------
    stage("goals")
    s.add("Level badge + lesson number; title builds word by word.",
          f"{en['niveau']} · {int(n):03d} — {en['titre']}  ·  FR: {fr['titre']}", f"Today: {en['titre']}. {en['intro']}",
          kind="title", level=en["niveau"], num=f"{int(n):03d}", title=en["titre"], title_fr=fr["titre"], intro=en["intro"])
    s.add("Checklist: each objective ticks in.", " · ".join(en["objectifs"]),
          "By the end of this video, you will be able to: " + " ".join(en["objectifs"]),
          kind="list", heading="Today's goals", heading_fr="Objectifs", items=en["objectifs"])
    # 3. Warm-up / prediction: answer withheld until the knowledge check ----------------------------
    if warm:
        stage("warmup")
        s.add("Warm-up: a question with a countdown; the answer is NOT shown yet ('we'll check later').",
              f"{warm[0]} → ?", f"Before we start, try this. {closed[0]['consigne']} {warm[0].replace('___', 'blank')} … Keep your answer in mind. We'll check it later.",
              ANSWER_PAUSE, kind="question", q=warm[0], a=warm[1], reveal=False, label="Warm-up", instruction=closed[0]["consigne"])
    # 4. Context / Model: the dialogue, listen only ----------------------------------------------------
    stage("model")
    s.add("Scene illustration of the dialogue setting; speaker name tags.", d["contexte"], d["contexte"] + " Listen.", kind="context", text=d["contexte"])
    for who, line, *_ in d["lignes"]:
        s.add(f"Chat bubble for {who} pops in; a speaking indicator moves with the voice.", f"{who}: {line}", line, kind="bubble", who=who, line=line, repeat=False, speakers=speakers)
    # 5. Understand the point ----------------------------------------------------------------------------
    stage("understand")
    if en.get("formule"):
        s.add("The formula assembles piece by piece; arrows link each subject to its verb form.", en["formule"],
              "Here is the key pattern. " + re.sub(r"\s*·\s*", ", ", en["formule"]), kind="formula", text=en["formule"])
    for i, (se, sf) in enumerate(pairs(en["sections"], fr["sections"], "sections", key), 1):
        texte = " ".join(se.get("texte") or [])
        s.add(f"Section {i} title card (workshop colour), then the explanation as animated key phrases.",
              f"{se['titre']}  ·  FR: {sf['titre']}", texte, kind="section", heading=se["titre"], heading_fr=sf["titre"], body=se.get("texte") or [], index=i)
        if se.get("tableau"):
            t = se["tableau"]
            heads = t.get("entetes") or [""] * len(t["lignes"][0])
            for ri, r in enumerate(t["lignes"], 1):
                s.add("Table row builds cell by cell in sync with the voice; the cell being read is highlighted.",
                      " – ".join(map(str, r)), spoken_row(heads, r, f"{key}, section {i} ({se['titre']}), row {ri}"), kind="row", heads=heads, cells=[str(c) for c in r], heading=se["titre"])
        for ex in se.get("exemples") or []:
            sent, note = (ex if isinstance(ex, list) else [ex, ""])[:2]
            s.add("Example sentence assembles word by word with an illustration; the note appears after.", f"{sent}  ·  {note}", sent, REPEAT_PAUSE, kind="example", sentence=sent, note=note)
        if se.get("note"):
            s.add("Tip card (lightbulb) flips in.", se["note"], se["note"], kind="tip", text=se["note"])
    s.add("Section card: Words to remember.", "Words to remember  ·  FR: Vocabulaire", "Words to remember.", kind="heading", text="Words to remember", text_fr="Vocabulaire")
    for (w_en, ex_en, def_en), (_, _, def_fr) in pairs(en["mots"], fr["mots"], "mots", key):
        s.add("Word card with an illustration; the word is highlighted inside its example.", f"{w_en} — {def_en}  ·  FR: {def_fr}", f"{w_en}. {def_en}. {ex_en}", 1, kind="word", word=w_en, definition=def_en, example=ex_en, fr=def_fr)
    # 6. Notice the language: sound, nuance -----------------------------------------------------------------
    stage("notice")
    for p in en.get("prononciation") or []:
        s.add("Pronunciation card: the sound is spoken, IPA shown; repeat cue.", p, p, REPEAT_PAUSE, kind="pron", text=p)
    for (a, b, why), (_, _, why_fr) in pairs(en.get("nuances") or [], fr.get("nuances") or [], "nuances", key):
        s.add("Nuance: two correct forms side by side, the difference below.", f"{a} / {b}  ·  FR: {why_fr}",
              f"Both are correct. {a} {b} {why}", kind="nuance", a=a, b=b, why=why, why_fr=why_fr)
    # 7. Common mistakes / contrast (grammar family: contrast BEFORE practice, so the
    #    'correct the mistake' exercise practises what was just shown; STANDARD.md §2) ---------------------------------------------------------------------------
    stage("mistakes")
    s.add("Section card: Common mistakes.", "Common mistakes  ·  FR: Erreurs fréquentes", "Now, the most common mistakes.", kind="heading", text="Common mistakes", text_fr="Erreurs fréquentes")
    for (wrong, right, why), (_, _, why_fr) in pairs(en["erreurs"], fr["erreurs"], "erreurs", key):
        s.add("Wrong sentence on red, struck out; after a beat the correction assembles on green.",
              f"✗ {wrong} → ✓ {right}  ·  FR: {why_fr}", f"Not: {wrong} Say: {right} {why}",
              kind="mistake", wrong=wrong, right=right, why=why, why_fr=why_fr)
    # 8. Guided practice ---------------------------------------------------------------------------------------
    stage("practice")
    s.add("Section card: Practice. Pause icon explains the timer.", "Your turn  ·  FR: À toi !",
          "Your turn. Pause the video if you need more time.", kind="heading", text="Your turn", text_fr="À toi !")
    for ex in closed:
        s.add("Exercise card.", f"{ex['titre']} — {ex['consigne']}", ex["consigne"], kind="exercise", title=ex["titre"], instruction=ex["consigne"])
        for q, a in ex["items"][:ITEMS_PER_EXERCISE]:
            if [q, a] == list(warm or []):
                continue
            s.add("Question with a countdown ring, then the answer drops in and is highlighted.", f"{q} → {a}",
                  f"{q.replace('___', 'blank')} … {a}", ANSWER_PAUSE, kind="question", q=q, a=a)
    # 9. Real-life transfer: say the dialogue, then produce -----------------------------------------------------
    stage("transfer")
    s.add("'Your turn' badge; a progress bar shows the pause.", "Listen and repeat", "Now listen and repeat each line.", kind="heading", text="Listen and repeat", text_fr="Écoute et répète")
    for who, line, *_ in d["lignes"]:
        s.add(f"{who}'s bubble highlights; then a 'repeat' cue pulses.", f"{who}: {line}", line, REPEAT_PAUSE + 1, kind="bubble", who=who, line=line, repeat=True, speakers=speakers)
    for ex in exercises:
        model = [(q, a) for q, a in ex["items"] if q.strip().lower().startswith(MODEL_PREFIXES)]
        if model:
            s.add("Open task: the brief stays on screen with a long timer; a notepad icon.", ex["consigne"],
                  f"Now, about you. {ex['consigne']} Pause the video and do it now.", OPEN_TASK_PAUSE, kind="open", instruction=ex["consigne"])
            for q, a in model:
                s.add("'Example answer' card fades in, read line by line.", f"{q}: {a}", f"Here is an example answer. {a}", kind="model", text=a)
    # 10. Knowledge check: the warm-up answer, then unseen items --------------------------------------------------
    stage("check")
    if warm or checks:
        s.add("Section card: Quick check.", "Quick check  ·  FR: Vérifie", "Quick check. No notes!", kind="heading", text="Quick check", text_fr="Vérifie")
    if warm:
        s.add("The warm-up question returns; the answer is revealed and highlighted.", f"{warm[0]} → {warm[1]}",
              f"Remember the first question? {warm[0].replace('___', 'blank')} … {warm[1]}", 2, kind="question", q=warm[0], a=warm[1], label="Remember?")
    for q, a, consigne in checks:   # out of its exercise, so the instruction is repeated (spoken and on screen)
        s.add("Instruction, then the question with a countdown ring, then the answer.", f"{consigne} {q} → {a}",
              f"{consigne} {q.replace('___', 'blank')} … {a}", ANSWER_PAUSE, kind="question", q=q, a=a, label="Quick check", instruction=consigne)
    # 11. Recap ---------------------------------------------------------------------------------------------------------
    stage("recap")
    s.add("Recap: the key points stack up as cards.", " · ".join(en["a_retenir"]), "Let's recap. " + " ".join(en["a_retenir"]),
          kind="list", heading="Let's recap", heading_fr="À retenir", items=en["a_retenir"])
    # 12. Next step / closing (fixed; no URL in any video) ------------------------------------------------------------
    stage("closing")
    s.add("'Link in the description' card, next-video card, like / comment / subscribe animate.",
          f"Lesson + practice: link in the description (no URL in the video)  ·  Next: {nxt.upper()} {nxt_title}",
          f"You'll find the lesson and practice materials in the link in the description. Next, watch: {nxt_title}. "
          "If you enjoyed this video, like it, leave a comment and subscribe!",
          kind="closing", key=key, next_key=nxt.upper(), next_title=nxt_title)
    s.add("Final card: logo centred, sign-off types in under it.", SIGN_OFF, SIGN_OFF, kind="signoff", text=SIGN_OFF)

    m, sec = divmod(round(s.total()), 60)
    head = (f"# Long video {key.upper()} — {en['titre']} (16:9, estimated ≈ {m} min {sec:02d} s before render)\n\n"
            f"Family: {fam}. Structure: tools/videos/STANDARD.md. Generated by `tools/videos/script_long.py` from `tools/data/{{en,fr}}/lessons/{key}.json`. "
            f"Voice: Kokoro af_heart (English only). FR = on-screen caption only. "
            f"Duration is an estimate at {WPM} words/min; the real length is in tools/videos/out/<id>-meta.json after render. "
            f"Exercises: first {ITEMS_PER_EXERCISE} items of each, {ANSWER_PAUSE} s answer pause; all items are on the site.\n\n"
            "| # | Stage | Visual / animation | On screen | Voice-over (EN) | ≈ s |\n|---|---|---|---|---|---|\n")
    body = "".join(f"| {i} | {st} | {esc(v)} | {esc(t)} | {esc(vo)} | {d:.0f} |\n" for i, (st, v, t, vo, d) in enumerate(s.rows))
    return head + body, s.scenes


def main(keys: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    for k in keys:
        text, scenes = build(k)
        (OUT / f"{k}.md").write_text(text, encoding="utf-8")
        (OUT / f"{k}.json").write_text(json.dumps(scenes, ensure_ascii=False, indent=1), encoding="utf-8")
        print(k, text.splitlines()[0].split("(")[-1].rstrip(")"))


if __name__ == "__main__":
    main(sys.argv[1:] or ["a1-001", "a2-041", "b1-091", "b2-151", "c1-221"])
