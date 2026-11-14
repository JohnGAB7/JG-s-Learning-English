#!/usr/bin/env python3
"""Builds the whole JG's Learning English site into docs/ (English-only, immersive).

Every page is generated: do not edit docs/ by hand.
Content: tools/data/ · Colours: tools/palette.css (single source of truth)
Theme: tools/theme/ (inherited from Actu-Basics, colours remapped at build time) + tools/extra.css
Logos: assets/brand/ (originals) → tools/brand/ (web sizes)
Usage: python3 tools/build.py
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
sys.path.insert(0, str(ROOT / "data"))

from notions_a1_a2 import NOTIONS as N1  # noqa: E402
from notions_b1_c1 import NOTIONS as N2  # noqa: E402
from programme import NIVEAUX, PAYS  # noqa: E402
from programme_complet import PROGRAMME  # noqa: E402
from espaces import ATELIERS, DIMENSIONS, NIVEAUX_DETAIL, METHODE_PARLER, THEMES, PROGRESSION_PARLER  # noqa: E402
from speaking import CATALOGUE, validate_catalogue  # noqa: E402

SITE = "JG's Learning English"
NOTIONS = sorted(N1 + N2, key=lambda x: x["n"])
NIV = {lvl["code"]: lvl for lvl in NIVEAUX}
EN = {lvl["code"]: lvl["nom"] for lvl in NIVEAUX}
WS = {a[0]: a[1] for a in ATELIERS}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NAV = [("path/", "Path"), ("speak/", "Speak"), ("lessons/", "Lessons"), ("studios/", "Studios"), ("review/", "Review"), ("news/", "News"), ("about/", "About")]
OLD_DIRS = ("parcours", "parler", "lecons", "ateliers", "reviser", "actualites", "a-propos", "apropos")
e = html.escape

# Inherited theme colours → palette variables (keeps tools/theme/ identical to its source).
COLOUR_MAP = [
    (r"background:\s*#fff\b", "background:var(--surface)"),
    (r"(?<![-\w])color:\s*#fff\b", "color:var(--on-dark)"),
    (r"(stroke|fill):\s*#fff\b", r"\1:var(--on-dark)"),
    (r"#176b70\b", "var(--teal)"), (r"#(d5e0e7|c7d4d9)\b", "var(--on-dark-muted)"),
    (r"#(f1eee7|f0eee7)\b", "var(--paper-2)"), (r"#(fffefa)\b", "var(--surface)"), (r"#(faf8f3|f7f6f1|fbf3e2)\b", "var(--surface-2)"),
    (r"#(102638|0f2130|112c3a)\b", "var(--forest)"), (r"#(0c1c26)\b", "var(--forest-deep)"), (r"#(1b3d50|173c4a|1d3a50)\b", "var(--forest-2)"),
    (r"#(eef3f2|edf3f0|edf2ef|cfe1e0)\b", "var(--teal-soft)"), (r"#(e8e4da|e9e5db|e8e3d8|e7e3d9|ded9ce)\b", "var(--line)"),
    (r"#(d6a24b)\b", "var(--gold)"), (r"#(f0c979|e7c383|efc27f)\b", "var(--gold-on-dark)"), (r"#(b57d27)\b", "var(--gold-2)"),
    (r"#(8a5a00)\b", "var(--gold-text)"), (r"#(f1d89e)\b", "var(--gold-line)"), (r"#(f7eedc)\b", "var(--gold-soft)"),
    (r"#(f5efe0)\b", "var(--on-dark)"), (r"#(657583)\b", "var(--muted)"),
    (r"rgba\(\s*16,\s*38,\s*56,", "rgba(var(--forest-rgb),"), (r"rgba\(\s*(200,\s*144,\s*70|233,\s*163,\s*35),", "rgba(var(--gold-rgb),"),
    (r"rgba\(\s*(21,\s*92,\s*99|37,\s*104,\s*111),", "rgba(var(--teal-rgb),"), (r"rgba\(\s*(245,\s*239,\s*224|255,\s*255,\s*255),", "rgba(var(--ivory-rgb),"),
    (r"#(fff2d7|f4ead5)\b", "var(--gold-soft)"), (r"#(ead9b8)\b", "var(--gold-line)"), (r"#(ffdd8a|f3c66f|f2c978|f4d18c|e6b75e)\b", "var(--gold-on-dark)"),
    (r"#(9a681c|8a6328|66490f)\b", "var(--gold-text)"), (r"#(f8f7f2|f6f4ed|f5f3ed|f2f0e9)\b", "var(--surface-2)"),
    (r"#(eaf3ea|dce9e2|cfe4cf)\b", "var(--teal-soft)"), (r"#(e9e6de|e9e4d9|dcd8ce)\b", "var(--line)"), (r"#(d7d0c1|cfc8bb)\b", "var(--line-2)"),
    (r"#(0c202c|0d2230)\b", "var(--forest-deep)"), (r"#(102c3d|153a48|16394a)\b", "var(--forest-2)"), (r"#(1f6a3a|286b69)\b", "var(--teal)"),
    (r"#(405766|647481)\b", "var(--muted)"), (r"#(5c4928)\b", "var(--gold-text)"),
    (r"#(d6e1e5|d4e0e4|c7d6d8|c5d6d8|c3d0d9|9eafb9)\b", "var(--on-dark-muted)"),
]


def remap(css):
    css = re.sub(r":root\{color-scheme:light;[^}]*\}", "", css)  # main.css's own palette: replaced by palette.css
    for pat, rep in COLOUR_MAP:
        css = re.sub(pat, rep, css)
    return css


# --------------------------------------------------------------------------- helpers
def check():
    seen = set()
    for n in NOTIONS:
        assert n["n"] not in seen, f"lesson {n['n']} appears twice"
        seen.add(n["n"])
        lo, hi = NIV[n["niveau"]]["plage"]
        assert lo <= n["n"] <= hi, f"lesson {n['n']} outside its level range"
        assert len(n["exercice"]) == len(n["corrige"]), f"lesson {n['n']}: exercise / answer key"
        assert len(n["mots"]) == 5, f"lesson {n['n']}: 5 words"
        assert n["titre"] == PROGRAMME[n["n"]], f"lesson {n['n']}: title differs from the programme"
    assert len(PROGRAMME) == 290
    assert validate_catalogue()


def lid(n):
    return f"{n['niveau'].lower()}-{n['n']:03d}"


def cambridge(word):
    w = re.sub(r"[^a-z' -]", "", word.lower()).strip().replace(" ", "-")
    return f"https://dictionary.cambridge.org/dictionary/english/{w}"


def date_en(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def write(rel, content):
    p = DOCS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        p.write_bytes(content)
    else:
        p.write_text(content, encoding="utf-8")


def ws_chip(key):
    return f'<span class="ws-chip" data-ws="{key}">{e(WS[key])}</span>'


THEME_BTN = ('<button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch light / dark theme" title="Switch light / dark theme">'
             '<svg class="ico-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
             '<svg class="ico-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg></button>')


def page(title, body, depth, current="", desc=""):
    up = "../" * depth
    links = "".join(f'<a href="{up}{h}"{" aria-current=\"page\"" if h == current else ""}>{l}</a>' for h, l in NAV)
    foot = "".join(f'<a href="{up}{h}">{l}</a>' for h, l in NAV)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc or "Learn English from A1 to C1, entirely in English: complete lessons, exercises with answers, a speaking lab about real life, review cards and world news.")}">
<meta name="theme-color" content="#173A36"><title>{e(title)}</title>
<link rel="icon" href="{up}assets/img/favicon.ico" sizes="any"><link rel="icon" href="{up}assets/img/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="{up}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=Inter:wght@400;500;600;700;850&display=swap">
<link rel="stylesheet" href="{up}assets/css/tokens.css"><link rel="stylesheet" href="{up}assets/css/main.css"><link rel="stylesheet" href="{up}assets/css/premium.css"><link rel="stylesheet" href="{up}assets/css/palette.css"><link rel="stylesheet" href="{up}assets/css/jg.css"><link rel="stylesheet" href="{up}assets/css/print.css" media="print">
<script>(function(){{try{{var t=localStorage.getItem("jg-learning-theme")||localStorage.getItem("ab-theme");if(t==="dark"||t==="light"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(e){{}}}})();</script>
</head>
<body><a class="skip-link" href="#content">Skip to content</a>
<header class="site-header"><div class="nav-wrap">
<a class="brand" href="{up}index.html" aria-label="{e(SITE)}, home"><img class="brand-logo brand-logo-light" src="{up}assets/img/logo-light-96.png" width="46" height="46" alt=""><img class="brand-logo brand-logo-dark" src="{up}assets/img/logo-dark-96.png" width="46" height="46" alt=""><span class="brand-name">JG’s <em>Learning English</em></span></a>
<nav id="site-navigation" class="nav-links" aria-label="Main navigation">{links}</nav>
<div class="nav-actions">{THEME_BTN}<button class="menu-toggle" type="button" aria-controls="site-navigation" aria-expanded="false" aria-label="Open menu">☰</button></div>
</div></header>
<main id="content">{body}</main>
<footer class="footer"><div class="footer-inner">
<div><h3>{e(SITE)}</h3><p><strong>Learn for life. Understand the world.</strong></p><p>English from A1 to C1, one lesson at a time. Understand the rule, hear it, say it, then talk about your own life.</p><p>An independent learning project, companion to the “Grandir chaque jour” newsletter.</p></div>
<div><h3>Explore</h3><div class="footer-links">{foot}</div></div>
<div><h3>Free tools</h3><div class="footer-links"><a href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">Cambridge Dictionary ↗</a><a href="https://www.efset.org/" target="_blank" rel="noopener">Test your level (EF SET) ↗</a><a href="https://apps.ankiweb.net/" target="_blank" rel="noopener">Anki ↗</a></div></div>
</div><div class="footer-bottom"><span>© {e(SITE)} · Independent learning project</span><span>Written with the help of Claude (AI) and reviewed by the author.</span></div></footer>
<script src="{up}assets/js/site.js" defer></script></body></html>
"""


def hero_page(crumbs, eyebrow, h1, lead, depth):
    up = "../" * depth
    cr = f'<a href="{up}index.html">Home</a>' + "".join(f" / {c}" for c in crumbs)
    return f'<section class="page-hero"><div class="container"><div class="breadcrumb">{cr}</div><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p>{lead}</p></div></section>'


def video_slots(soon_text="Video coming soon"):
    return ('<section class="video-section" data-ws="listening" aria-label="Videos"><h2>Videos</h2><div class="video-grid">'
            f'<figure class="video-slot video-slot-yt"><figcaption class="video-caption">YouTube · explanation</figcaption><div class="video-frame video-frame-16x9 video-frame-soon"><span class="video-soon">{soon_text}</span></div></figure>'
            f'<figure class="video-slot video-slot-tt"><figcaption class="video-caption">Short format · to imitate</figcaption><div class="video-frame video-frame-9x16 video-frame-soon"><span class="video-soon">{soon_text}</span></div></figure>'
            '</div><p class="muted"><small>Videos will appear here as soon as they are published.</small></p></section>')


def lesson_card(n, up):
    return (f'<article class="card lesson-card" data-lesson data-category="{n["niveau"].lower()}" data-keywords="{e(" ".join(w for w, _, _ in n["mots"]))}">'
            f'<div class="card-top"><span class="lesson-code">{n["niveau"]} · {n["n"]:03d}</span></div><h3>{e(n["titre"])}</h3><p>{e(n["intro"])}</p>'
            f'<div class="card-badges"><span class="badge badge-level">{n["niveau"]} · {EN[n["niveau"]]}</span><span class="badge badge-state badge-state-lesson">Lesson available</span><span class="badge lesson-upcoming">Video coming soon</span></div>'
            f'<div class="card-bottom"><a class="text-link" href="{up}lessons/{lid(n)}/">Open the lesson →</a></div></article>')


def workshops(up):
    return "".join(
        f'<a class="card ws-card" data-ws="{k}" href="{up}studios/#{k}"><div class="card-top"><span class="icon-tile" aria-hidden="true">{e(icon)}</span><span class="tag">{i + 1:02d}</span></div>'
        f'<h3>{e(name)}</h3><p>{e(desc)}</p><span class="text-link">Open the studio →</span></a>'
        for i, (k, name, desc, href, where, icon, formats, live) in enumerate(ATELIERS))


# --------------------------------------------------------------------------- pages
def build_home():
    counts = {c: sum(1 for n in NOTIONS if n["niveau"] == c) for c in NIV}
    lv = "".join(
        f'<a class="card path-card" data-number="{l["code"]}" href="path/#{l["code"].lower()}"><div class="card-top"><span class="icon-tile">{l["code"]}</span><span class="tag">{EN[l["code"]]}</span></div>'
        f'<h3>{e(NIVEAUX_DETAIL[l["code"]]["titre"])}</h3><p>{e(l["themes"])}</p><span class="text-link">See the level · {counts[l["code"]]} lesson{"s" if counts[l["code"]] > 1 else ""} →</span></a>' for l in NIVEAUX)
    une = next(n for n in NOTIONS if n["n"] == 96)
    themes = "".join(
        f'<a class="card" href="speak/#universe-{i + 1:02d}"><div class="card-top"><span class="icon-tile">{i + 1:02d}</span><span class="tag">Speak</span></div><h3>{e(g)}</h3><p>{e(d)}</p><span class="text-link">{sum(1 for topic in CATALOGUE["topics"] if topic["category_id"] == f"universe-{i + 1:02d}")} topics →</span></a>'
        for i, (g, d, t) in enumerate(THEMES[:3]))
    body = f"""<section class="hero"><div class="hero-inner"><div>
<span class="eyebrow">English · from A1 to C1</span>
<h1>Learn English. <span>Speak your life.</span></h1>
<p class="lead">Complete lessons to understand each point, exercises with answers to make it stick, and a conversation lab to talk about your real life, at your own pace. Everything here is in English, so you learn by living the language.</p>
<div class="hero-actions"><a class="button button-primary" href="path/">Discover the path <span aria-hidden="true">→</span></a><a class="button button-light" href="lessons/">Explore the lessons</a></div>
<div class="hero-proof"><span><strong>290</strong> lessons in the programme</span><span><strong>{len(NOTIONS)}</strong> lessons online</span><span><strong>{len(CATALOGUE["topics"])}</strong> speaking topics</span></div>
</div><aside class="hero-note"><img class="hero-logo" src="assets/img/logo-dark-512.png" width="280" height="280" alt="JG’s Learning English logo"><strong>One promise: really speak.</strong><p>Understand the rule, hear it, repeat it, then use it to talk about yourself. Every lesson links grammar, vocabulary and pronunciation.</p></aside></div></section>
<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">Six workshops</span><h2>One environment, six ways to learn.</h2></div><p>Each workshop has its own colour. You will find the same colour on the cards, the lesson sections and the exercises that belong to it.</p></div>
<div class="grid-ws">{workshops("")}</div></div></section>
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Start here</span><h2>Choose your level.</h2></div><p>Not sure of your level? The free <a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">EF SET ↗</a> test measures it in about fifty minutes.</p></div>
<div class="grid-3 grid-levels">{lv}</div></div></section>
<section class="section feature-section"><div class="container"><div class="feature-panel"><div class="feature-copy"><span class="eyebrow">Featured · B1 · {une["n"]}</span><span class="feature-kicker">Imagine, dream, advise</span><h2>{e(une["titre"])}</h2><p>{e(une["intro"])} “If I were you…”, “What would you do if…”: you hear this structure everywhere, in job interviews and among friends.</p><div class="feature-meta"><span>Rule and examples</span><span>5 words to hear</span><span>Exercise with answers</span></div><a class="button button-primary" href="lessons/{lid(une)}/">Explore the lesson <span aria-hidden="true">→</span></a></div>
<div class="feature-visual" aria-hidden="true"><div class="feature-visual-top"><span>SECOND CONDITIONAL</span><span>B1</span></div><div class="feature-sentence"><p><b>If</b> I <em>had</em> more time,</p><p>I <em>would</em> learn Spanish.</p><small>If + past simple → would + base verb</small></div><div class="feature-visual-foot"><strong>If I were you…</strong><span>giving advice</span></div></div></div></div></section>
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Speak English in Real Life</span><h2>Talk about everyday life.</h2></div><p>Waking up, hobbies, work, family… {len(CATALOGUE["topics"])} topics to build fluency, with model dialogues, browser-based listening and guided practice.</p></div><div class="grid-3">{themes}</div><p style="margin-top:22px"><a class="button button-outline" href="speak/">Explore all {len(CATALOGUE["topics"])} topics →</a></p></div></section>
<section class="section-tight"><div class="container"><div class="quote-panel"><div><span class="eyebrow">{e(SITE)}</span><h2>One lesson at a time.</h2><p>You don't need to know everything to start. One lesson, a little regularity and the wish to speak are enough.</p></div><a class="button button-primary" href="about/">About the project →</a></div></div></section>"""
    write("index.html", page(f"{SITE} — Learn English. Speak your life.", body, 0))


def build_path():
    dims = "".join(f'<div class="pillar"{f" data-ws={chr(34)}{w}{chr(34)}" if w else ""}><span class="pillar-number">{i + 1:02d}</span><h2>{e(a)}</h2><p>{e(b)}</p>{ws_chip(w) if w else ""}</div>' for i, (a, b, w) in enumerate(DIMENSIONS))
    levels = []
    for l in NIVEAUX:
        c = l["code"]
        d = NIVEAUX_DETAIL[c]
        lo, hi = l["plage"]
        mine = [n for n in NOTIONS if n["niveau"] == c]
        blocs = "".join(f'<article class="card"{f" data-ws={chr(34)}{w}{chr(34)}" if w else ""}><h3>{e(t)}</h3><p>{e(x)}</p>{ws_chip(w) if w else ""}</article>' for t, w, x in d["blocs"])
        chips = "".join(f'<a href="../lessons/{lid(n)}/">{n["n"]} · {e(n["titre"])}</a>' for n in mine)
        levels.append(f'<section class="section level-block" id="{c.lower()}"><div class="container"><div class="section-head"><div><span class="eyebrow">{c} · CEFR · {EN[c]} · lessons {lo} to {hi}</span><h2>{e(d["titre"])}</h2></div><p>{e(d["objectif"])}</p></div>'
                      f'<div class="grid-3">{blocs}</div><div class="level-lessons"><p><strong>Lessons online ({len(mine)} of {hi - lo + 1})</strong></p><div class="module-lessons">{chips}</div>'
                      f'<a class="button button-outline" href="../lessons/#{c.lower()}">All {c} lessons →</a></div></div></section>')
    body = (hero_page(["Path"], "The complete path", "Build your English, step by step.", "A programme that develops every skill: understanding, reading, writing, pronouncing, interacting and expressing yourself precisely. Each level has its own goals and lessons, numbered from 1 to 290.", 1)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">One language · eight skills</span><h2>Grammar is one pillar, not the whole programme.</h2></div><p>Each level links knowledge to real use. The coloured skills belong to one of the six workshops.</p></div><div class="pillars pillars-4">{dims}</div></div></section>'
            + f'<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Six workshops</span><h2>Where each skill is practised.</h2></div><p>The workshops run through every level, from A1 to C1.</p></div><div class="grid-ws">{workshops("../")}</div></div></section>'
            + "".join(levels))
    write("path/index.html", page(f"Path from A1 to C1 — {SITE}", body, 1, "path/"))


def _speaking_unit(topic, level, unit):
    dialogue = "".join(
        f'<p><strong>{e(speaker)}:</strong> {e(line)}</p>'
        for speaker, line in unit["dialogue"]
    )
    expressions = "".join(f"<li>{e(x)}</li>" for x in unit["expressions"])
    words = "".join(
        f'<tr><th scope="row">{e(word)}</th><td>{e(example)}</td><td>{e(meaning)}</td></tr>'
        for word, example, meaning in unit["vocabulary"]
    )
    questions = "".join(f'<li>{e(q)}</li>' for q in unit["questions"])
    checks = "".join(f'<li>{e(x)}</li>' for x in unit["self_check"])
    speech_text = " ".join(line for _, line in unit["dialogue"])
    speech = e(speech_text).replace("'", "&#39;")
    return (
        f'<details class="speaking-unit" id="{topic["id"]}-{level.lower()}" data-level-unit="{level}">'
        f'<summary>{level} · Complete practice unit <span class="badge badge-state">Available</span></summary>'
        f'<div class="speaking-unit-body"><p class="eyebrow">Real-life situation</p><p>{e(unit["scenario"])}</p>'
        f'<h4>Your goals</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in unit["outcomes"])}</ul>'
        f'<h4>Model dialogue</h4><div class="dialogue-box" lang="en">{dialogue}</div>'
        f'<button class="button button-outline" type="button" data-speak-text="{speech}">Listen to the dialogue</button>'
        f'<h4>Natural expressions</h4><ul>{expressions}</ul>'
        f'<h4>Vocabulary in context</h4><div class="table-wrap"><table class="words"><thead><tr><th>Expression</th><th>Example</th><th>Meaning</th></tr></thead><tbody>{words}</tbody></table></div>'
        f'<h4>Useful grammar</h4><p>{e(unit["grammar"])}</p>'
        f'<h4>Pronunciation focus</h4><p>{e(unit["pronunciation"])}</p>'
        f'<h4>Guided speaking</h4><ol>{questions}</ol>'
        f'<h4>Role-play</h4><p>{e(unit["roleplay"])}</p>'
        f'<h4>Make it personal</h4><label class="activity-label" for="response-{topic["id"]}-{level.lower()}">Write notes for your answer</label>'
        f'<textarea id="response-{topic["id"]}-{level.lower()}" class="activity-response" rows="4" placeholder="Use your own details…"></textarea>'
        f'<p><small>Your notes stay in this browser only when you choose Save.</small></p>'
        f'<button class="button button-outline" type="button" data-save-response="{topic["id"]}-{level.lower()}">Save my notes</button>'
        f'<p class="save-feedback" data-save-feedback="{topic["id"]}-{level.lower()}" aria-live="polite"></p>'
        f'<h4>Short writing task</h4><p>{e(unit["writing"])}</p>'
        f'<h4>Self-check</h4><ul class="self-check">{"".join(f"<li>{e(x)}</li>" for x in unit["self_check"])}</ul>'
        f'</div></details>'
    )


def build_speak():
    validate_catalogue()
    entry = CATALOGUE["entry_point"]
    entry_html = (
        '<section class="section band" id="start-from-zero"><div class="container">'
        '<div class="section-head"><div><span class="eyebrow">A gentle first step · Pre-A1</span>'
        '<h2>Start from zero.</h2></div><p>You do not need to know any English to begin. Learn a few useful words, listen, repeat and build confidence one small step at a time. This is an entry point, not a replacement for A1.</p></div>'
        '<div class="grid-3"><article class="card"><h3>Hello!</h3><p lang="en">Hello. Hi. Good morning.</p><button class="button button-outline" type="button" data-speak-text="Hello. Hi. Good morning.">Listen and repeat</button></article>'
        '<article class="card"><h3>Say your name</h3><p lang="en">My name is… What is your name?</p><button class="button button-outline" type="button" data-speak-text="My name is… What is your name?">Listen and repeat</button></article>'
        '<article class="card"><h3>Be polite</h3><p lang="en">Please. Thank you. Yes. No. Sorry.</p><button class="button button-outline" type="button" data-speak-text="Please. Thank you. Yes. No. Sorry.">Listen and repeat</button></article></div>'
        '<p class="muted">Audio uses your browser’s speech voice when available. No recorded human audio is supplied here.</p></div></section>'
    )
    controls = (
        '<section class="section" id="catalogue"><div class="container">'
        '<div class="section-head"><div><span class="eyebrow">Conversation catalogue</span><h2>Choose a situation. Build your voice.</h2></div>'
        f'<p>{len(CATALOGUE["topics"])} topics across six universes. The catalogue grows as complete learning units are written and reviewed.</p></div>'
        '<div class="catalog-tools"><input class="search-input" type="search" data-speaking-search placeholder="Search a topic, situation or expression…" aria-label="Search speaking topics">'
        '<select class="filter-select" data-speaking-level aria-label="Filter by CEFR level"><option value="all">All levels</option>'
        + "".join(f'<option value="{lv}">{lv}</option>' for lv in CATALOGUE["levels"])
        + '</select><select class="filter-select" data-speaking-skill aria-label="Filter by skill"><option value="all">All skills</option><option value="speaking">Speaking</option><option value="listening">Listening</option><option value="pronunciation">Pronunciation</option><option value="vocabulary">Vocabulary</option><option value="writing">Writing</option></select><select class="filter-select" data-speaking-status aria-label="Filter by availability"><option value="all">All statuses</option><option value="published">Available units</option><option value="planned">Coming later</option></select></div>'
        '<p class="empty-state" data-speaking-empty hidden>No topic matches these filters.</p></div></section>'
    )
    groups = []
    for category in CATALOGUE["categories"]:
        cards = []
        for topic in [t for t in CATALOGUE["topics"] if t["category_id"] == category["id"]]:
            statuses = [topic["levels"][lv]["status"] for lv in CATALOGUE["levels"]]
            published = [lv for lv in CATALOGUE["levels"] if topic["levels"][lv]["status"] == "published"]
            search_text = " ".join([topic["title"], topic["description"], *topic["keywords"]]).lower()
            level_html = "".join(
                _speaking_unit(topic, lv, topic["levels"][lv])
                if topic["levels"][lv]["status"] == "published"
                else f'<p class="level-status"><strong>{lv}</strong> · Learning unit planned</p>'
                for lv in CATALOGUE["levels"]
            )
            cards.append(
                f'<article class="card speaking-topic" id="{topic["id"]}" data-topic-card data-topic-search="{e(search_text)}" '
                f'data-topic-levels="{",".join(published) if published else "none"}" data-topic-skills="speaking,listening,pronunciation,vocabulary{",writing" if published else ""}" data-topic-status="{"published" if published else "planned"}">'
                f'<div class="card-top"><span class="tag">{e(topic["tag"])}</span><span class="badge lesson-upcoming">{"Unit available" if published else "In development"}</span></div>'
                f'<h3>{e(topic["title"])}</h3><p>{e(topic["description"])}</p>'
                f'<p class="kw">{e(" · ".join(topic["keywords"]))}</p>'
                f'<div class="topic-levels"><span class="eyebrow">CEFR progression</span>{level_html}</div></article>'
            )
        groups.append(
            f'<section class="section" id="{category["id"]}"><div class="container">'
            f'<div class="section-head"><div><span class="eyebrow">Conversation universe</span><h2>{e(category["title"])}</h2></div>'
            f'<p>{e(category["description"])}</p></div><div class="grid-2">{"".join(cards)}</div></div></section>'
        )
    prog = "".join(
        f'<article class="card"><div class="card-top"><span class="icon-tile">{lv}</span></div><p>{desc}</p></article>'
        for lv, desc in [
            ("A1", "Use essential words and model sentences. Give short, guided answers."),
            ("A2", "Handle everyday exchanges, ask questions and connect simple ideas."),
            ("B1", "Describe experiences, explain choices and develop opinions."),
            ("B2", "Interact spontaneously, argue a point and express nuance."),
            ("C1", "Speak precisely, adapt your register and understand subtle meaning."),
        ]
    )
    body = (
        hero_page(["Speak"], "Speak English in Real Life", "Don’t just learn English. <em>Live it.</em>",
                  "A practical conversation lab built around real situations. Start from zero, choose a topic, practise with model language and gradually make the conversation your own.", 1)
        + entry_html + controls + "".join(groups)
        + f'<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Progression</span><h2>Same situation, richer language.</h2></div><p>Revisit familiar topics as your ability grows.</p></div><div class="grid-4">{prog}</div></div></section>'
    )
    write("speak/index.html", page(f"Speak — Speak English in Real Life — {SITE}", body, 1, "speak/"))


def build_library():
    secs = []
    for l in NIVEAUX:
        c = l["code"]
        lo, hi = l["plage"]
        mine = [n for n in NOTIONS if n["niveau"] == c]
        have = {n["n"] for n in mine}
        todo = [k for k in range(lo, hi + 1) if k not in have]
        cards = "".join(lesson_card(n, "../") for n in mine)
        soon = "".join(f'<li><span class="lesson-code">{c} · {k:03d}</span> {e(PROGRAMME[k])}</li>' for k in todo)
        secs.append(f'<section class="module-section" id="{c.lower()}" data-module-section="{c}" data-category="{c.lower()}"><div class="module-head"><div class="module-head-text"><span class="eyebrow">Level {c} · lessons {lo} to {hi}</span><h2>{c} · {EN[c]}</h2><p>{e(l["themes"])}</p></div><span class="module-count" data-visible-count>{len(mine)} lessons</span></div>'
                    f'<div class="grid-3 module-grid">{cards}</div><details class="soon-list"><summary>{c} programme: the {len(todo)} other lessons coming soon</summary><ol class="soon-ol">{soon}</ol></details></section>')
    opts = "".join(f'<option value="{l["code"].lower()}">{l["code"]} · {EN[l["code"]]}</option>' for l in NIVEAUX)
    body = (hero_page(["Lessons"], "Library", "Find a lesson, pick up where you like.", f"The programme has 290 lessons, from A1 to C1. {len(NOTIONS)} are online; the others arrive week by week, with the same numbers as in the “Grandir chaque jour” newsletter.", 1)
            + f'<section class="section"><div class="container"><div class="catalog-tools"><input class="search-input" type="search" placeholder="Search a lesson or a word (passive, used to, afford…)" data-search aria-label="Search a lesson"><select class="filter-select" data-filter aria-label="Filter by level"><option value="all">All levels</option>{opts}</select></div>'
            + '<p class="empty-state" data-empty hidden>No online lesson matches. Have a look at the programme coming soon for each level.</p>'
            + "".join(secs) + "</div></section>")
    write("lessons/index.html", page(f"Lesson library — {SITE}", body, 1, "lessons/"))


def build_lesson(i, n):
    regle = "".join(f"<li>{e(r)}</li>" for r in n["regle"])
    ex = "".join(f'<li><strong>{e(a)}</strong><br><span class="example-note">{e(b)}</span></li>' for a, b in n["exemples"])
    mots = "".join(f'<tr><td><a class="text-link" href="{cambridge(w)}" target="_blank" rel="noopener" title="Listen on Cambridge Dictionary">{e(w)} 🔊</a></td><td>{e(s)}</td><td>{e(d)}</td></tr>' for w, s, d in n["mots"])
    exo = "".join(f"<li>{e(q)}</li>" for q in n["exercice"])
    cor = "".join(f"<li>{e(c)}</li>" for c in n["corrige"])
    prev = NOTIONS[i - 1] if i > 0 else None
    nxt = NOTIONS[i + 1] if i + 1 < len(NOTIONS) else None
    nav = '<nav class="module-nav" aria-label="Nearby lessons">'
    nav += f'<a class="module-nav-link module-nav-prev" href="../{lid(prev)}/"><span class="module-nav-label">← Previous lesson</span><span class="module-nav-title">{prev["n"]}. {e(prev["titre"])}</span></a>' if prev else "<span></span>"
    nav += f'<a class="module-nav-link module-nav-next" href="../{lid(nxt)}/"><span class="module-nav-label">Next lesson →</span><span class="module-nav-title">{nxt["n"]}. {e(nxt["titre"])}</span></a>' if nxt else "<span></span>"
    nav += "</nav>"
    c = n["niveau"]
    body = (f'<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../../index.html">Home</a> / <a href="../index.html">Lessons</a> / {c} · {n["n"]:03d}</div>'
            f'<span class="eyebrow">{c} · {EN[c]} · lesson {n["n"]}</span><h1>{e(n["titre"])}</h1><p>{e(n["intro"])}</p></div></section>'
            f'<section class="section"><div class="container lesson-layout"><article class="lesson-content">'
            f'<div class="lesson-meta"><span>⏱ <strong>10 min</strong> of practice</span><span>✎ Written by <strong>JG</strong></span><span>◎ Level <strong>{c}</strong></span></div>'
            f'{video_slots()}'
            f'<h2>The rule</h2><ul>{regle}</ul><div class="formula">{e(n["formule"])}</div>'
            f'<h2>Examples</h2><ul class="examples">{ex}</ul>'
            f'<h2>Five words to remember</h2><p class="ws-label" data-ws="vocabulary">{e(WS["vocabulary"])}</p><p class="muted">Click a word to hear its British and American pronunciation.</p>'
            f'<div class="table-wrap"><table class="words" data-ws="vocabulary"><thead><tr><th>Word</th><th>In context</th><th>Meaning</th></tr></thead><tbody>{mots}</tbody></table></div>'
            f'<h2>Exercise</h2><p class="ws-label" data-ws="writing">{e(WS["writing"])}</p><p>Answer without looking at the rule, then check.</p><ol>{exo}</ol><details class="answer" data-ws="writing"><summary>Show the answers</summary><ol>{cor}</ol></details>'
            f'<h2>Watch out</h2><div class="notice">{e(n["piege"])}</div>'
            f'<aside class="lesson-takeaway" aria-label="Key point"><strong>Key point</strong><p>{e(n["formule"])}</p></aside>{nav}</article>'
            f'<aside class="lesson-aside"><span class="tag">Lesson available</span><h3>At a glance</h3><p><strong>Lesson</strong><br>{c} · {n["n"]:03d}</p>'
            f'<nav data-lesson-toc aria-label="In this lesson" class="lesson-toc"><p><strong>In this lesson</strong></p></nav>'
            f'<p><strong>Method</strong><br>Read, listen, do the exercise without looking, check. Come back in 3 days, then in 7.</p>'
            f'<button class="button button-dark" type="button" data-print>Print the summary</button><a class="button button-outline" href="../../review/">Review the words</a><a class="button button-outline" href="../index.html#{c.lower()}">All {c} lessons</a></aside></div></section>')
    write(f"lessons/{lid(n)}/index.html", page(f"{c} · {n['n']} — {n['titre']} — {SITE}", body, 2, "lessons/", n["intro"]))


def build_studios():
    cards = (
        '<article class="card ws-card studio-card" id="listening" data-ws="listening"><span class="tag">01 / LISTENING</span><h3>Listening Studio</h3>'
        '<p>Listen to a short model dialogue, then check what you understood.</p>'
        '<div class="dialogue-box" lang="en"><p><strong>Sam:</strong> Are you free this Saturday?</p><p><strong>Lee:</strong> I think so. What do you have in mind?</p><p><strong>Sam:</strong> Would you like to try the new café near the station?</p><p><strong>Lee:</strong> That sounds great. What time shall we meet?</p></div>'
        '<button class="button button-outline" type="button" data-speak-text="Are you free this Saturday? I think so. What do you have in mind? Would you like to try the new café near the station? That sounds great. What time shall we meet?">Listen to the dialogue</button>'
        '<details><summary>Read the transcript</summary><p>Are you free this Saturday? I think so. What do you have in mind? Would you like to try the new café near the station? That sounds great. What time shall we meet?</p></details>'
        '<p class="studio-status"><span class="badge badge-state">Interactive activity available</span></p></article>'
        '<article class="card ws-card studio-card" id="pronunciation" data-ws="pronunciation"><span class="tag">02 / PRONUNCIATION</span><h3>Pronunciation Lab</h3>'
        '<p>Listen to a model and repeat the stressed words. Browser speech is used; no human recording is supplied.</p>'
        '<p class="pronunciation-line" lang="en">I would LIKE to GO, but I’m BUSY.</p>'
        '<button class="button button-outline" type="button" data-speak-text="I would like to go, but I’m busy.">Hear the sentence</button>'
        '<p class="muted">Notice the contrast between the stressed content words and the lighter grammar words.</p>'
        '<p class="studio-status"><span class="badge badge-state">Interactive activity available</span></p></article>'
        '<article class="card ws-card studio-card" id="reading" data-ws="reading"><span class="tag">03 / READING</span><h3>Reading Room</h3>'
        '<p>Read a short A2 text and check your understanding.</p><div class="reading-passage" lang="en"><h4>A different way to commute</h4>'
        '<p>For years, Maya travelled to work by car. Last month, she started taking the train twice a week. The journey takes a little longer, but she can read, avoid traffic and arrive less stressed. She still drives when she needs to carry heavy equipment.</p></div>'
        '<details><summary>Comprehension questions</summary><ol><li>What did Maya use before?</li><li>Why does she prefer the train on some days?</li><li>When does she still drive?</li></ol><p><strong>Suggested answers:</strong> She drove; she can read and avoid traffic; when she carries heavy equipment.</p></details>'
        '<p class="studio-status"><span class="badge badge-state">Interactive activity available</span></p></article>'
        '<article class="card ws-card studio-card" id="writing" data-ws="writing"><span class="tag">04 / WRITING</span><h3>Writing Workshop</h3>'
        '<p>Write a short message to suggest meeting a friend. Include a day, a place and a question.</p>'
        '<label class="activity-label" for="studio-writing">Your message</label><textarea id="studio-writing" class="activity-response" rows="6" placeholder="Hi… Are you free…"></textarea>'
        '<p class="muted">Check: Is your purpose clear? Did you include the key details? Is your tone appropriate?</p>'
        '<button class="button button-outline" type="button" data-writing-save="studio-writing">Save my draft</button><p data-writing-feedback="studio-writing" aria-live="polite"></p>'
        '<p class="studio-status"><span class="badge badge-state">Interactive activity available</span></p></article>'
        '<article class="card ws-card studio-card" id="vocabulary" data-ws="vocabulary"><span class="tag">05 / VOCABULARY</span><h3>Vocabulary & Expressions</h3>'
        '<p>Recall these useful expressions before revealing their meanings.</p>'
        '<details><summary>take up</summary><p>Start doing a new activity or hobby. <em>She took up running last year.</em></p></details>'
        '<details><summary>run into</summary><p>Meet someone unexpectedly or experience a problem. <em>We ran into a delay.</em></p></details>'
        '<details><summary>look forward to</summary><p>Feel happy about something that will happen. <em>I’m looking forward to the weekend.</em></p></details>'
        '<a class="text-link" href="../review/">Review lesson vocabulary →</a>'
        '<p class="studio-status"><span class="badge badge-state">Interactive activity available</span></p></article>'
        '<article class="card ws-card studio-card" id="memory" data-ws="memory"><span class="tag">06 / MEMORY & REVIEW</span><h3>Memory & Review</h3>'
        '<p>Review vocabulary from published lessons with active recall and a simple local difficulty score.</p>'
        '<a class="button button-primary" href="../review/">Open the review cards →</a>'
        '<p class="studio-status"><span class="badge badge-state">Available</span></p></article>'
    )
    body = (hero_page(["Studios"], "Six ways to make English yours", "Practice with purpose. <em>Grow with every skill.</em>", "Each studio now contains a first usable activity. Audio playback uses your browser's speech synthesis; it is not a substitute for recorded native-speaker audio.", 1)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">The practice studios</span><h2>One skill at a time. A stronger English.</h2></div><p>Start with one short activity, then return to the A1–C1 path to build depth.</p></div><div class="grid-ws">{cards}</div>'
            + '<div class="quote-panel" style="margin-top:48px"><div><span class="eyebrow">How to use the studios</span><h2>Choose a skill, then practise at your level.</h2><p>These are first activities, not yet a complete graded library for every level.</p></div><a class="button button-primary" href="../path/">See the A1–C1 path →</a></div></div></section>')
    write("studios/index.html", page(f"Practice Studios — {SITE}", body, 1, "studios/"))


def build_review():
    cards = [{"en": w, "ex": s, "def": d, "n": n["n"], "lvl": n["niveau"], "url": f"../lessons/{lid(n)}/"} for n in NOTIONS for w, s, d in n["mots"]]
    data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    opts = "".join(f'<option value="{l["code"]}">{l["code"]}</option>' for l in NIVEAUX)
    body = (hero_page(["Review"], "Memory &amp; Review", "Review a little, remember a lot.", f"The {len(cards)} words from the lessons, as cards to flip: look at the word, say its meaning out loud, then flip the card. The words you miss come back more often.", 1)
            + f'<section class="section"><div class="container"><div class="catalog-tools"><select class="filter-select" data-review-level aria-label="Level"><option value="all">All levels</option>{opts}</select><select class="filter-select" data-review-dir aria-label="Direction"><option value="en">Word → meaning</option><option value="def">Meaning → word</option></select></div>'
            + '<div class="flashcard" data-ws="memory" data-flashcard tabindex="0" role="button" aria-label="Flip the card"><span class="fc-meta" data-fc-meta></span><p class="fc-front" data-fc-front></p><div class="fc-back" data-fc-back hidden></div></div>'
            + '<div class="fc-actions"><button class="button button-outline" type="button" data-fc-flip>Flip</button><button class="button button-outline" type="button" data-fc-again>Again</button><button class="button button-primary" type="button" data-fc-know>I know it</button></div><p class="muted" data-fc-score></p></div></section>'
            + '<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Go further</span><h2>Free and reliable tools.</h2></div><p>To go beyond the lessons without spending money.</p></div><div class="grid-3">'
            + '<article class="card"><div class="card-top"><span class="icon-tile">◎</span><span class="tag">Level</span></div><h3>Test your level</h3><p>The free EF SET test places you from A1 to C2 in about fifty minutes.</p><a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">efset.org ↗</a></article>'
            + '<article class="card" data-ws="pronunciation"><div class="card-top"><span class="icon-tile">🔊</span><span class="tag">Pronunciation</span></div><h3>Hear a word</h3><p>The Cambridge Dictionary gives the British and American audio for every word.</p><a class="text-link" href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">dictionary.cambridge.org ↗</a></article>'
            + '<article class="card" data-ws="memory"><div class="card-top"><span class="icon-tile">↻</span><span class="tag">Memory</span></div><h3>Anki cards</h3><p>Use the review cards on this site. No weekly Anki or Quizlet email is currently distributed.</p><a class="text-link" href="https://apps.ankiweb.net/" target="_blank" rel="noopener">apps.ankiweb.net ↗</a></article></div></div></section>'
            + f'<script>window.REVIEW_CARDS={data};</script>')
    write("review/index.html", page(f"Review — {SITE}", body, 1, "review/"))


def build_news():
    items = json.loads((ROOT / "data" / "actualites.json").read_text(encoding="utf-8"))
    items.sort(key=lambda x: x["date"], reverse=True)
    for it in items:
        assert it["pays"] in PAYS and it["url"].startswith("https://"), it
        learning_keys = ("summary", "level", "vocabulary", "questions", "discussion_question")
        if any(it.get(key) for key in learning_keys):
            assert all(it.get(key) for key in learning_keys), f"Incomplete news learning card: {it.get('titre', 'untitled')}"
    tabs = '<button class="tab" type="button" role="tab" data-tab="all" aria-selected="true">All</button>' + "".join(f'<button class="tab" type="button" role="tab" data-tab="{k}" aria-selected="false">{e(v)}</button>' for k, v in PAYS.items())
    def news_card(it):
        has_learning = all(it.get(k) for k in ("summary", "level", "vocabulary", "questions", "discussion_question"))
        learning = ""
        if has_learning:
            vocab = "".join(f'<li><strong>{e(v["term"])}</strong> — {e(v["meaning"])}</li>' for v in it["vocabulary"])
            questions = "".join(f"<li>{e(q)}</li>" for q in it["questions"])
            learning = (f'<details class="news-learning"><summary>Open the {e(it["level"])} learning notes</summary>'
                        f'<h4>Levelled summary</h4><p>{e(it["summary"])}</p><h4>Key vocabulary</h4><ul>{vocab}</ul>'
                        f'<h4>Comprehension</h4><ol>{questions}</ol><h4>Discuss</h4><p>{e(it["discussion_question"])}</p></details>')
        else:
            learning = '<p class="muted"><small>Learning notes in preparation · headline and source link only</small></p>'
        return (f'<article class="card news-card" data-ws="reading" data-pays="{e(it["pays"])}">'
                f'<div class="card-top"><span class="tag">{e(PAYS[it["pays"]])}</span><span class="muted"><small>{date_en(it["date"])}</small></span></div>'
                f'<h3>{e(it["titre"])}</h3>{learning}'
                f'<a class="text-link" href="{e(it["url"])}" target="_blank" rel="noopener">Read the source: {e(it["source"])}{" (in French)" if it.get("lang") == "fr" else ""} ↗</a></article>')
    cards = "".join(news_card(it) for it in items)
    body = (hero_page(["News"], "The world, in context", "The world, and your country.", "Dated headlines linked to their original sources. Full learning notes appear only when a levelled summary, vocabulary and questions have been prepared and checked. Choose a region; your choice is remembered on this device.", 1)
            + f'<section class="section"><div class="container"><div class="tabs" role="tablist" aria-label="Choose a region">{tabs}</div><p class="empty-state" data-news-empty hidden>No news for this country yet: it will come with the next editions.</p><div class="grid-2">{cards}</div>'
            + '<p class="muted" style="margin-top:22px"><small>Each headline links to its publisher. A headline alone is not presented as a complete learning summary. You choose the region yourself: there is no geolocation.</small></p></div></section>')
    write("news/index.html", page(f"World and country news — {SITE}", body, 1, "news/"))


def build_about():
    body = (hero_page(["About"], "The project", "A library, not an inbox.", "The English lessons of the “Grandir chaque jour” newsletter were getting lost in emails. Here, every lesson has its own page, always available; the email keeps the exercises, the answers and the reminders.", 1)
            + '<section class="section"><div class="container"><div class="pillars">'
            + '<div class="pillar"><span class="pillar-number">01</span><h2>A guided path</h2><p>The content follows the Common European Framework of Reference (CEFR), from A1 to C1, and keeps the numbers of the lessons already sent.</p></div>'
            + '<div class="pillar"><span class="pillar-number">02</span><h2>Fully in English</h2><p>Explanations, exercises and menus are all in English. Short, clear sentences at A1 and A2; richer language as you progress.</p></div>'
            + '<div class="pillar"><span class="pillar-number">03</span><h2>Remember for the long term</h2><p>The review cards use active recall and a local difficulty score; scheduled reminders are not currently implemented.</p></div>'
            + '</div><div class="narrow lesson-content" style="margin-top:56px"><h2>Our commitments</h2><ul>'
            + '<li><strong>Accuracy.</strong> Every word links to the Cambridge Dictionary; every news item links to its original article.</li>'
            + '<li><strong>Transparency.</strong> The content is written with the help of Claude (AI) and reviewed. Found a mistake? Reply to the newsletter and it will be corrected.</li>'
            + '<li><strong>Privacy.</strong> No cookies, no subscriber data. Only your theme, news tab, review difficulty and explicitly saved practice notes are stored in your browser.</li>'
            + '<li><strong>Free.</strong> The lessons are free, and so are the recommended tools.</li></ul></div></div></section>')
    write("about/index.html", page(f"About — {SITE}", body, 1, "about/"))


def build_assets():
    t = ROOT / "theme"
    write("assets/css/tokens.css", (t / "tokens.css").read_text(encoding="utf-8"))
    for f in ("main.css", "premium.css", "print.css"):
        write(f"assets/css/{f}", remap((t / f).read_text(encoding="utf-8")))
    write("assets/css/palette.css", (ROOT / "palette.css").read_text(encoding="utf-8"))
    write("assets/css/jg.css", (ROOT / "extra.css").read_text(encoding="utf-8"))
    write("assets/js/site.js", (t / "site.js").read_text(encoding="utf-8") + "\n" + (ROOT / "extra.js").read_text(encoding="utf-8"))
    for img in sorted((ROOT / "brand").iterdir()):
        write(f"assets/img/{img.name}", img.read_bytes())
    write(".nojekyll", "")


def main():
    check()
    for d in NAV:
        shutil.rmtree(DOCS / d[0], ignore_errors=True)
    for d in OLD_DIRS + ("assets",):
        shutil.rmtree(DOCS / d, ignore_errors=True)
    (DOCS / "index.html").unlink(missing_ok=True)
    build_assets()
    build_home()
    build_path()
    build_speak()
    build_library()
    build_studios()
    for i, n in enumerate(NOTIONS):
        build_lesson(i, n)
    build_review()
    build_news()
    build_about()
    print(f"OK: full site built, {len(NOTIONS)} lessons")


if __name__ == "__main__":
    main()
