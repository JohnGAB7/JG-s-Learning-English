#!/usr/bin/env python3
"""Builds the whole JG's Learning English site into docs/.

French is the default version (docs/, explanations in French); docs/en/ is the full English version
(same paths, explanations in English). Every page has a FR / EN switch to its twin page (JG, 2026-11-14).

Every page is generated: do not edit docs/ by hand.
Content: tools/data/fr/ and tools/data/en/ · Colours: tools/palette.css (single source of truth)
Theme: tools/theme/ (colours remapped and old brand comments removed at build time) + tools/extra.css
Logos: assets/brand/ (originals) → tools/brand/ (web sizes)
Usage: python3 tools/build.py
"""
import html
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote

import app_content  # noqa: E402
import site_audio  # noqa: E402
from spoken import spoken  # noqa: E402
import validate_lessons  # noqa: E402
from speaking import build_catalogue, validate_catalogue  # noqa: E402
from roleplay import BUY_TIME, RETURNS, SURPRISES  # noqa: E402
from studios import ACTIVITIES, validate_activities  # noqa: E402

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
# Public address of the "Grandir chaque jour" sign-up form; the sign-up block is shown only when it is set.
NEWSLETTER_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSfAcCZj0F3uXBQmFRVnf9lwqkfKmOMqKVgUzBlkwYft3cn1_Q/viewform"
CONTACT = "jgsteam.official@gmail.com"  # project address created by JG (2026-11-16) for the channels and the site
SITE = "JG's Learning English"
LANG = "fr"
OUT = DOCS
e = html.escape


def t(en, fr):
    """UI string in the language being built."""
    return fr if LANG == "fr" else en


def load(lang):
    """Loads one language's content into the module globals."""
    global REFS, LANG, OUT, NOTIONS, NIVEAUX, PAYS, PROGRAMME, ATELIERS, DIMENSIONS, NIVEAUX_DETAIL, METHODE_PARLER, THEMES, PROGRESSION_PARLER, NIV, EN, WS, NAV, NEWS, SPEAKING
    LANG, OUT = lang, (DOCS if lang == "fr" else DOCS / "en")
    d = ROOT / "data" / lang
    mods = {}
    for name in ("notions_a1_a2", "notions_b1_c1", "programme", "programme_complet", "espaces"):
        spec = importlib.util.spec_from_file_location(f"{lang}_{name}", d / f"{name}.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        mods[name] = m
    base = {n["n"]: n for n in mods["notions_a1_a2"].NOTIONS + mods["notions_b1_c1"].NOTIONS}
    for f in sorted((d / "lessons").glob("*.json")):  # complete lessons (2026-11-14) replace the short ones
        k = int(f.stem.split("-")[1])
        if validate_lessons.check("fr", k) or validate_lessons.check("en", k):
            continue  # not finished or not valid yet in both languages: keep the short version (if any)
        rich = json.loads(f.read_text(encoding="utf-8"))
        assert f.stem == f"{rich['niveau'].lower()}-{rich['n']:03d}", f
        base[rich["n"]] = rich
    NOTIONS = sorted(base.values(), key=lambda x: x["n"])
    NIVEAUX, PAYS = mods["programme"].NIVEAUX, mods["programme"].PAYS
    PROGRAMME = mods["programme_complet"].PROGRAMME
    es = mods["espaces"]
    ATELIERS, DIMENSIONS, NIVEAUX_DETAIL = es.ATELIERS, es.DIMENSIONS, es.NIVEAUX_DETAIL
    METHODE_PARLER, THEMES, PROGRESSION_PARLER = es.METHODE_PARLER, es.THEMES, es.PROGRESSION_PARLER
    SPEAKING = build_catalogue(THEMES, lang)
    validate_catalogue(SPEAKING)
    NIV = {lvl["code"]: lvl for lvl in NIVEAUX}
    EN = {lvl["code"]: lvl["nom"] for lvl in NIVEAUX}
    WS = {a[0]: a[1] for a in ATELIERS}
    REFS = json.loads((ROOT / "data" / "references.json").read_text(encoding="utf-8"))
    NEWS = json.loads((d / "actualites.json").read_text(encoding="utf-8"))
    NAV = [("path/", t("Path", "Parcours")), ("speak/", t("Speak", "Parler")), ("lessons/", t("Lessons", "Leçons")), ("studios/", "Studios"),
           ("review/", t("Review", "Réviser")), ("space/", t("My space", "Mon espace")), ("news/", t("News", "Actualités")), ("about/", t("About", "À propos"))]


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def news_source(text) -> str:
    """Source as shown on a card: the import writes 'Al Jazeera, 1er décembre'; the English page says '1 December'."""
    if LANG == "fr":
        return text
    text = re.sub(r"\b(\d+)(?:er)? (" + "|".join(MOIS) + r")\b", lambda m: f"{m[1]} {MONTHS[MOIS.index(m[2])]}", text)
    return text.replace("(avec ", "(with ").replace("(direct)", "(live)").replace("Commission européenne", "European Commission")


def jour_du_mois(d) -> str:
    """'1er' for the first day of the month in French, the plain number otherwise."""
    return "1er" if LANG == "fr" and int(d) == 1 else str(int(d))

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
OLD_DIRS = ("en", "parcours", "parler", "lecons", "ateliers", "reviser", "actualites", "a-propos", "apropos")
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


def clean(text):
    """Removes the previous brand's name from inherited comments."""
    text = re.sub(r"\(?ACTU-BASICS premium\)?|ACTU-BASICS|Actu-Basics", "JG's Learning English", text)
    return text.replace("palette JG's Learning English inchangée", "palette du site")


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
        if "sections" in n:
            for k in ("intro", "objectifs", "formule", "prononciation", "erreurs", "dialogue", "exercices", "a_retenir", "liens", "refs"):
                assert n.get(k), f"lesson {n['n']}: missing {k}"
            assert all(r in REFS for r in n["refs"]), f"lesson {n['n']}: unknown reference"
            assert sum(len(x["items"]) for x in n["exercices"]) >= 15, f"lesson {n['n']}: at least 15 exercise items"
        else:
            assert len(n["exercice"]) == len(n["corrige"]), f"lesson {n['n']}: exercise / answer key"
        assert len(n["mots"]) >= 5, f"lesson {n['n']}: at least 5 words"
        assert n["titre"] == PROGRAMME[n["n"]], f"lesson {n['n']}: title differs from the programme"
    assert len(PROGRAMME) == 290


def lid(n):
    return f"{n['niveau'].lower()}-{n['n']:03d}"


def cambridge(word):
    w = re.sub(r"[^a-z' -]", "", word.lower()).strip().replace(" ", "-")
    return f"https://dictionary.cambridge.org/dictionary/english/{w}"


def date_en(iso):
    y, m, d = iso.split("-")
    return f"{jour_du_mois(d)} {(MOIS if LANG == 'fr' else MONTHS)[int(m) - 1]} {y}"


def write(rel, content):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        p.write_bytes(content)
    else:
        p.write_text(content, encoding="utf-8")


def ws_chip(key):
    return f'<span class="ws-chip" data-ws="{key}">{e(WS[key])}</span>'


def theme_btn():
    lab = t("Switch light / dark theme", "Changer de thème clair / sombre")
    return (f'<button class="theme-toggle" type="button" data-theme-toggle aria-label="{lab}" title="{lab}">'
            '<svg class="ico-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
            '<svg class="ico-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg></button>')


def page(title, body, depth, rel, current="", desc=""):
    """rel: the page's path inside a language root ('' for home), used for the FR / EN switch."""
    up = "../" * depth
    aup = up + ("../" if LANG == "en" else "")  # shared assets live in docs/assets/
    fr_url, en_url = (f"{up}{rel}", f"{up}en/{rel}") if LANG == "fr" else (f"{up}../{rel}", f"{up}{rel}")
    cur_fr = ' aria-current="true"' if LANG == "fr" else f' href="{fr_url}"'
    cur_en = ' aria-current="true"' if LANG == "en" else f' href="{en_url}"'
    switch = (f'<div class="lang-switch" role="group" aria-label="{t("Language", "Langue")}">'
              f'<a lang="fr" hreflang="fr"{cur_fr} title="Explications en français">FR</a>'
              f'<a lang="en" hreflang="en"{cur_en} title="Everything in English">EN</a></div>')
    links = "".join(f'<a href="{up}{h}"{" aria-current=\"page\"" if h == current else ""}>{l}</a>' for h, l in NAV)
    foot = "".join(f'<a href="{up}{h}">{l}</a>' for h, l in NAV)
    site_search = (
        f'<details class="site-search"><summary aria-label="{t("Search the whole site", "Rechercher sur tout le site")}"><span aria-hidden="true">⌕</span></summary>'
        f'<div class="site-search-panel"><label for="site-search-input">{t("Search lessons and conversations", "Rechercher des leçons et des conversations")}</label>'
        f'<input id="site-search-input" type="search" data-site-search data-search-root="{up}" placeholder="{t("Type a topic or keyword…", "Saisis un sujet ou un mot-clé…")}">'
        f'<div class="site-search-results" data-site-search-results aria-live="polite"></div></div></details>'
    )
    base = "https://johngab7.github.io/JG-s-Learning-English/"   # Pages publishes the docs/ folder (JG, 2026-11-15)
    default_desc = t("Learn English from A1 to C1, entirely in English: complete lessons, exercises with answers, a speaking lab about real life, review cards and world news.",
                     "Apprendre l’anglais de A1 à C1 : leçons complètes expliquées en français, exercices corrigés, laboratoire pour parler de sa vie, cartes de révision et actualités.")
    return f"""<!doctype html>
<html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc or default_desc)}">
<meta name="theme-color" content="#173A36"><title>{e(title)}</title>
<link rel="alternate" hreflang="fr" href="{base}{rel}"><link rel="alternate" hreflang="en" href="{base}en/{rel}">
<link rel="icon" href="{aup}assets/img/favicon.ico" sizes="any"><link rel="icon" href="{aup}assets/img/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="{aup}assets/img/app-ios-180.png"><link rel="manifest" href="{aup}manifest.webmanifest"><meta name="apple-mobile-web-app-title" content="JG’s English">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=Inter:wght@400;500;600;700;850&display=swap">
<link rel="stylesheet" href="{aup}assets/css/tokens.css"><link rel="stylesheet" href="{aup}assets/css/main.css"><link rel="stylesheet" href="{aup}assets/css/premium.css"><link rel="stylesheet" href="{aup}assets/css/palette.css"><link rel="stylesheet" href="{aup}assets/css/jg.css"><link rel="stylesheet" href="{aup}assets/css/print.css" media="print">
<script>(function(){{try{{var t=localStorage.getItem("jg-learning-theme")||localStorage.getItem("ab-theme");if(t==="dark"||t==="light"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(e){{}}if(navigator.standalone||matchMedia("(display-mode: standalone)").matches)document.documentElement.classList.add("is-app");}})();</script>
</head>
<body><a class="skip-link" href="#content">{t("Skip to content", "Aller au contenu")}</a>
<header class="site-header"><div class="nav-wrap">
<a class="brand" href="{up}index.html" aria-label="{e(SITE)}, {t("home", "accueil")}"><img class="brand-logo brand-logo-light" src="{aup}assets/img/logo-light-96.png" width="46" height="46" alt=""><img class="brand-logo brand-logo-dark" src="{aup}assets/img/logo-dark-96.png" width="46" height="46" alt=""><span class="brand-name">JG’s <em>Learning English</em></span></a>
<nav id="site-navigation" class="nav-links" aria-label="{t("Main navigation", "Navigation principale")}">{links}</nav>
<div class="nav-actions">{site_search}<a class="space-link" href="{up}account/" aria-label="{t("Sign in", "Connexion")}" title="{t("Sign in", "Connexion")}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/></svg></a>{switch}{theme_btn()}<button class="menu-toggle" type="button" aria-controls="site-navigation" aria-expanded="false" aria-label="{t("Open menu", "Ouvrir le menu")}">☰</button></div>
</div></header>
<main id="content">{body}</main>
<footer class="footer"><div class="footer-inner">
<div><h3>{e(SITE)}</h3><p><strong>{t("Learn for life. Understand the world.", "Apprendre pour la vie. Comprendre le monde.")}</strong></p><p>{t("English from A1 to C1, one lesson at a time. Understand the rule, hear it, say it, then talk about your own life.", "L’anglais de A1 à C1, une leçon à la fois. Comprendre la règle, l’entendre, la dire, puis parler de sa propre vie.")}</p><p>{t("An independent learning project, companion to the “Grandir chaque jour” newsletter.", "Un projet d’apprentissage indépendant, compagnon de la newsletter « Grandir chaque jour ».")}</p><p><a class="text-link" lang="{t("fr", "en")}" href="{fr_url if LANG == "en" else en_url}">{t("Version française (explications en français) →", "English version (everything in English) →")}</a></p></div>
<div><h3>{t("Explore", "Explorer")}</h3><div class="footer-links">{foot}<a href="{up}account/">{t("Sign in", "Connexion")}</a><a href="{up}fiches/">{t("Summary sheets (PDF)", "Fiches résumé (PDF)")}</a><a class="install-link" href="{up}app/">{t("Install the app", "Installer l’application")}</a><a href="{up}privacy/">{t("Privacy", "Confidentialité")}</a><a href="{up}account/#privacy">{t("Delete my account", "Supprimer mon compte")}</a></div></div>
<div><h3>{t("Useful tools", "Outils utiles")}</h3><div class="footer-links"><a href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">Cambridge Dictionary ↗</a><a href="https://www.efset.org/" target="_blank" rel="noopener">{t("Test your level (EF SET)", "Tester son niveau (EF SET)")} ↗</a><a href="https://apps.ankiweb.net/" target="_blank" rel="noopener">Anki ↗</a><a href="https://www.youtube.com/@JGsLearningEnglish" target="_blank" rel="noopener">{t("Our YouTube channel", "Notre chaîne YouTube")} ↗</a><a href="https://www.instagram.com/jgs.learning.english/" target="_blank" rel="noopener">Instagram ↗</a><a href="https://www.tiktok.com/@jgs.learning.english" target="_blank" rel="noopener">TikTok ↗</a></div></div>
</div><div class="footer-bottom"><span>© {e(SITE)} · {t("Independent learning project", "Projet d’apprentissage indépendant")}</span><span>{t("Written with the help of Claude (AI) and reviewed by the author.", "Rédigé avec l’aide de Claude (IA) et relu par l’auteur.")}</span></div></footer>
<script src="{aup}assets/js/site.js" defer></script><script src="{aup}assets/js/account.js" defer></script></body></html>
"""


def hero_page(crumbs, eyebrow, h1, lead, depth):
    up = "../" * depth
    cr = f'<a href="{up}index.html">{t("Home", "Accueil")}</a>' + "".join(f" / {c}" for c in crumbs)
    return f'<section class="page-hero"><div class="container"><div class="breadcrumb">{cr}</div><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p>{lead}</p></div></section>'


# lesson id -> {"id": YouTube id, "from": ISO date-time of publication, optional}
VIDEOS = {k: v if isinstance(v, dict) else {"id": v} for k, v in json.loads((ROOT / "data" / "videos.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}


def listen(text, voice="", label=""):
    """Small round button that reads one English sentence (recorded clip when it exists, browser voice otherwise)."""
    say = spoken(text)
    if not say:
        return ""
    v = f' data-speak-voice="{voice}"' if voice else ""
    return f'<button class="phrase-audio" type="button" data-speak-text="{e(say)}"{v} aria-label="{label or t("Listen to this sentence", "Écouter cette phrase")}">▶</button> '


def word_say(word, sentence):
    """The word, then its example (just the example for patterns such as "as … as possible")."""
    say = spoken(sentence)
    return f"{word[0].upper() + word[1:]}. {say}" if re.fullmatch(r"[A-Za-z' ’-]+", word) else say


CHANNEL = "https://www.youtube.com/@JGsLearningEnglish"
INSTAGRAM = "https://www.instagram.com/jgs.learning.english/"
TIKTOK = "https://www.tiktok.com/@jgs.learning.english"
FICHES = {k: v for k, v in json.loads((ROOT / "data" / "fiches.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}


def fiche_size(f):
    return round((ROOT / "fiches" / f["file"]).stat().st_size / 1024)


def day_label(iso):
    """'3 January' / '3 janvier' from an ISO date-time."""
    y, m, d = iso[:10].split("-")
    return f"{jour_du_mois(d)} {(MOIS if LANG == 'fr' else MONTHS)[int(m) - 1]}"


def yt_lite(vid, title):
    """Light YouTube player: a thumbnail (about 20 KB) until the learner presses play, then the real player.
    Saves about 1 MB per page on a small phone or a slow connection."""
    return (f'<button class="yt-lite" type="button" data-yt="{vid}" aria-label="{t("Play the video", "Lire la vidéo")} : {e(title)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" srcset="https://i.ytimg.com/vi/{vid}/mqdefault.jpg 320w, https://i.ytimg.com/vi/{vid}/hqdefault.jpg 480w, https://i.ytimg.com/vi/{vid}/sddefault.jpg 640w" '
            f'sizes="(max-width:600px) 100vw, 760px" width="480" height="270" loading="lazy" decoding="async" alt="" onerror="this.remove()">'
            f'<span class="yt-lite-play" aria-hidden="true"></span></button>')


def all_sheets(k):
    """The lesson's own summary sheet (tools/fiches/lecons/, made by fiches_lecons.py) first, then evening and carousel sheets."""
    own = [{"file": f"lecons/{k}.pdf", "fr": "Fiche résumé de la leçon (en anglais)", "en": "Summary sheet of the lesson", "kind": "lesson"}] if (ROOT / "fiches" / "lecons" / f"{k}.pdf").exists() else []
    return own + FICHES.get(k, [])


def fiche_links(lesson, up="../../"):
    items = all_sheets(lesson or "")
    if not items:
        return ""
    root = up + ("../" if LANG == "en" else "")  # the PDFs live once, in docs/fiches/
    lis = "".join(f'<li><a href="{root}fiches/{f["file"]}" download>{e(f[LANG])}</a> <span class="muted">(PDF, {fiche_size(f)} {t("KB", "Ko")})</span></li>' for f in items)
    return f'<div class="fiche-box"><strong>{t("Summary sheet to download", "Fiche résumé à télécharger")}</strong><ul>{lis}</ul></div>'


def short_links():
    return (f'<p class="short-links"><strong>{t("Short format", "Format court")}</strong> · '
            f'{t("The Shorts of this lesson are on", "Les Shorts de cette leçon passent sur")} <a href="{CHANNEL}/shorts" target="_blank" rel="noopener">YouTube Shorts ↗</a>, '
            f'{socials_inline()}.</p>')


def socials_inline():
    tt = f'<a href="{TIKTOK}" target="_blank" rel="noopener">TikTok ↗</a>' if TIKTOK else "TikTok"
    return f'{tt} {t("and", "et")} <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram ↗</a>'


def video_slots(soon_text=None, lesson=None):
    yt = VIDEOS.get(lesson or "")
    fiche = fiche_links(lesson)
    player = ""
    if yt:
        title = t("Video lesson", "Leçon en vidéo")
        player = (f'<section class="video-section" data-ws="listening" aria-label="{title}"><h2>{title}</h2>'
                  f'<figure class="video-slot video-slot-yt video-slot-main"><div class="video-frame video-frame-16x9">{yt_lite(yt["id"], title)}</div>'
                  f'<figcaption class="video-caption">{t("In English, with English subtitles. French notes appear on screen.", "En anglais, avec sous-titres anglais. Les notes en français apparaissent à l’écran.")} '
                  f'<a href="https://www.youtube.com/watch?v={yt["id"]}" target="_blank" rel="noopener">{t("Watch on YouTube ↗", "Voir sur YouTube ↗")}</a></figcaption></figure>'
                  f'{short_links()}{fiche}</section>')
        if not yt.get("from"):
            return player
    # A scheduled video: the "coming soon" slot is replaced by the player, in the browser, once the date has passed.
    later = f' data-video-from="{yt["from"]}"' if yt else ""
    when = (t(f"Video out on {day_label(yt['from'])}", f"Vidéo en ligne le {day_label(yt['from'])}") if yt
            else (soon_text or t("Video coming soon", "Vidéo bientôt disponible")))
    return (f'<section class="video-section video-section-soon" data-ws="listening" aria-label="{t("Video", "Vidéo")}"{later}><h2>{t("Video lesson", "Leçon en vidéo")}</h2>'
            f'<div class="video-frame video-frame-16x9 video-frame-soon"><span class="video-soon">{when}</span></div>'
            f'<p class="muted"><small>{t("The video appears here on its publication day. Until then, the written lesson below is complete.", "La vidéo apparaîtra ici le jour de sa sortie. D’ici là, la leçon écrite ci-dessous est complète.")}</small></p>{fiche}'
            f'{f"<template>{player}</template>" if player else ""}</section>')


def video_badge(n):
    yt, soon, ready = VIDEOS.get(lid(n)), t("Video coming soon", "Vidéo bientôt"), t("Video lesson", "Leçon en vidéo")
    if yt and not yt.get("from"):
        return f'<span class="badge lesson-video">{ready}</span>'
    later = f' data-video-from="{yt["from"]}" data-video-badge="{ready}"' if yt else ""
    return f'<span class="badge lesson-upcoming"{later}>{soon}</span>'


def newsletter():
    if not NEWSLETTER_FORM:
        return ""
    return (f'<section class="section-tight"><div class="container"><div class="quote-panel newsletter"><div><span class="eyebrow">Grandir chaque jour</span><h2>{t("A little English in your inbox.", "Un peu d’anglais dans ta boîte mail.")}</h2>'
            f'<p>{t("The newsletter (in French): verified news, a concept from your field and an English point with its exercise, at the pace you choose. Reply STOP to leave.", "La newsletter : des actualités vérifiées, un concept de ton domaine et une notion d’anglais avec son exercice, au rythme que tu choisis. Réponds STOP pour la quitter.")}</p></div>'
            f'<a class="button button-primary" href="{e(NEWSLETTER_FORM)}" target="_blank" rel="noopener">{t("Sign up", "S’inscrire")} ↗</a></div></div></section>')


def lesson_card(n, up):
    return (f'<article class="card lesson-card" data-lesson data-category="{n["niveau"].lower()}" data-keywords="{e(" ".join(w for w, _, _ in n["mots"]))}">'
            f'<div class="card-top"><span class="lesson-code">{n["niveau"]} · {n["n"]:03d}</span></div><h3>{e(n["titre"])}</h3><p>{e(n["intro"])}</p>'
            f'<div class="card-badges"><span class="badge badge-level">{n["niveau"]} · {EN[n["niveau"]]}</span>{video_badge(n)}</div>'
            f'<div class="card-bottom"><a class="text-link" href="{up}lessons/{lid(n)}/">{t("Open the lesson", "Ouvrir la leçon")} →</a></div></article>')


def workshops(up):
    return "".join(
        f'<a class="card ws-card" data-ws="{k}" href="{up}studios/#{k}"><div class="card-top"><span class="icon-tile" aria-hidden="true">{e(icon)}</span><span class="tag">{i + 1:02d}</span></div>'
        f'<h3>{e(name)}</h3><p>{e(desc)}</p><span class="text-link">{t("Open the studio", "Ouvrir l’atelier")} →</span></a>'
        for i, (k, name, desc, href, where, icon, formats, live) in enumerate(ATELIERS))


def plural(k, en, fr):
    return f"{k} {t(en, fr)}{'s' if k > 1 else ''}"


def search_index():
    """Site-wide search index, written once per language as search-index.json and fetched only when the search opens.
    URLs are relative to the language root; extra.js prefixes them with the page's data-search-root."""
    return [
        {"kind": t("Lesson", "Leçon"), "title": n["titre"], "description": n["intro"],
         "keywords": " ".join(w for w, _, _ in n["mots"]), "url": f"lessons/{lid(n)}/"}
        for n in NOTIONS
    ] + [
        {"kind": t("Conversation", "Conversation"), "title": topic["title"], "description": topic["description"],
         "keywords": " ".join(topic["keywords"]), "url": f"speak/#{topic['id']}"}
        for topic in SPEAKING["topics"]
    ]


def published_videos(now=None):
    """Lessons whose long video is public at build time, newest first (a video with no date counts as already public)."""
    now = now or datetime.now(timezone.utc)
    out = []
    for k, v in VIDEOS.items():
        when = datetime.fromisoformat(v["from"]) if v.get("from") else None
        out.append((k, v, when))
    out.sort(key=lambda x: (x[2] or datetime(2000, 1, 1, tzinfo=timezone.utc), x[0]), reverse=True)
    return [x for x in out if x[2] is None or x[2] <= now], [x for x in reversed(out) if x[2] and x[2] > now]


def recent_videos():
    """Home block: the latest lessons in video, newest first. The browser re-checks the dates so that the block
    stays right between two builds (the site is rebuilt twice a day with the news)."""
    by_id = {lid(n): n for n in NOTIONS}
    pub, coming = published_videos()
    cards = []
    for rank, (k, v, when) in enumerate(pub + coming):
        n = by_id.get(k)
        if not n:
            continue
        hidden = "" if rank < 4 and rank < len(pub) else " hidden"
        frm = f' data-pub="{v["from"]}"' if v.get("from") else ' data-pub="2000-01-01T00:00:00Z"'
        new = " is-new" if rank == 0 and pub else ""
        cards.append(f'<a class="card vid-card{new}" href="lessons/{k}/"{frm}{hidden}><span class="vid-thumb"><img src="https://i.ytimg.com/vi/{v["id"]}/mqdefault.jpg" width="320" height="180" loading="lazy" decoding="async" alt="" onerror="this.remove()"><span class="yt-lite-play" aria-hidden="true"></span></span>'
                     f'<span class="vid-meta"><span class="lesson-code">{n["niveau"]} · {n["n"]:03d}</span><span class="badge lesson-video vid-new">{t("New", "Nouveau")}</span></span>'
                     f'<h3>{e(n["titre"])}</h3><span class="text-link">{t("Watch and practise", "Regarder et s’exercer")} →</span></a>')
    if not cards:
        return ""
    nxt = coming[0] if coming else None
    nxt_html = ""
    if nxt and nxt[0] in by_id:
        n = by_id[nxt[0]]
        nxt_html = (f'<p class="vid-next" data-vid-next="{nxt[1]["from"]}">{t("Next video:", "Prochaine vidéo :")} <a class="text-link" href="lessons/{nxt[0]}/">{n["niveau"]} · {n["n"]:03d} — {e(n["titre"])}</a>, '
                    f'{t("on", "le")} {day_label(nxt[1]["from"])}.</p>')
    fiches = (f'<p class="vid-fiches">{t("Short of data? Each lesson also exists as a written page that works offline once loaded, and some as a one-page PDF summary:", "Peu de données ? Chaque leçon existe aussi en page écrite, et certaines en fiche PDF d’une page :")} '
              f'<a class="text-link" href="fiches/">{t("the summary sheets", "les fiches résumé")} →</a></p>') if FICHES else ""
    return (f'<section class="section vid-section"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Lessons in video", "Leçons en vidéo")}</span>'
            f'<h2>{t("Today’s lesson, and the ones before.", "La leçon du jour, et les précédentes.")}</h2></div>'
            f'<p>{t("A new video lesson every day, in order, from A1 upwards. Each one comes with its written lesson, its exercises and its words to hear.", "Une nouvelle leçon en vidéo chaque jour, dans l’ordre, à partir de l’A1. Chacune a sa leçon écrite, ses exercices corrigés et ses mots à écouter.")} '
            f'<a class="text-link" href="{CHANNEL}" target="_blank" rel="noopener">{t("YouTube channel", "Chaîne YouTube")} ↗</a></p></div>'
            f'<div class="vid-grid" data-recent-videos>{"".join(cards)}</div>{nxt_html}{fiches}</div></section>')


# --------------------------------------------------------------------------- pages
def build_home():
    counts = {c: sum(1 for n in NOTIONS if n["niveau"] == c) for c in NIV}
    lv = "".join(
        f'<a class="card path-card" data-number="{l["code"]}" href="path/#{l["code"].lower()}"><div class="card-top"><span class="icon-tile">{l["code"]}</span><span class="tag">{EN[l["code"]]}</span></div>'
        f'<h3>{e(NIVEAUX_DETAIL[l["code"]]["titre"])}</h3><p>{e(l["themes"])}</p><span class="text-link">{t("See the level", "Voir le niveau")} · {plural(counts[l["code"]], "lesson", "leçon")} →</span></a>' for l in NIVEAUX)
    themes = "".join(
        f'<a class="card" href="speak/#universe-{i + 1:02d}"><div class="card-top"><span class="icon-tile">{i + 1:02d}</span><span class="tag">{t("Speak", "Parler")}</span></div><h3>{e(g)}</h3><p>{e(d)}</p><span class="text-link">{sum(1 for topic in SPEAKING["topics"] if topic["category_id"] == f"universe-{i+1:02d}")} {t("topics", "sujets")} →</span></a>'
        for i, (g, d, tp) in enumerate(THEMES[:3]))
    logo = t("../assets/img/logo-dark-512.png", "assets/img/logo-dark-512.png")
    speaking_count = len(SPEAKING["topics"])
    ready = sum(1 for topic in SPEAKING["topics"] for lv in SPEAKING["levels"] if topic["levels"][lv]["status"] == "published")
    ready_short = t(f"{ready} {'units' if ready > 1 else 'unit'} ready", f"{ready} {'unités prêtes' if ready > 1 else 'unité prête'}")
    home_speak_intro = t(f"Waking up, hobbies, work, family… {speaking_count} topics to build fluency, with model dialogues and guided practice.", f"Le réveil, les loisirs, le travail, la famille… {speaking_count} sujets pour gagner en aisance, avec des dialogues modèles et des activités guidées.") + " " + (t("Every topic has a complete unit at each level, from A1 to C1.", "Chaque sujet a une unité complète à chaque niveau, de A1 à C1.") if all(topic["levels"][lv]["status"] == "published" for topic in SPEAKING["topics"] for lv in SPEAKING["levels"]) else t(f"Every topic already has a complete unit ({ready_short}); the other levels follow.", f"Chaque sujet a déjà son unité complète ({ready_short}) ; les autres niveaux suivent.") if all(any(topic["levels"][lv]["status"] == "published" for lv in SPEAKING["levels"]) for topic in SPEAKING["topics"]) else t(f"{speaking_count} topics, {ready_short} for now: the others are being written.", f"{speaking_count} sujets, dont {ready_short} pour l’instant : les autres sont en cours d’écriture."))
    home_speak_link = t(f"See all {speaking_count} topics", f"Voir les {speaking_count} sujets")
    body = f"""{app_today()}<section class="hero"><div class="hero-inner"><div>
<p class="hero-greeting" lang="en">Hello and welcome to my world!</p>
<span class="eyebrow">{t("English · from A1 to C1", "Anglais · de A1 à C1")}</span>
<h1>{t("Learn English. <span>Speak your life.</span>", "Apprends l’anglais. <span>Parle de ta vie.</span>")}</h1>
<p class="lead">{t("Complete lessons to understand each point, exercises with answers to make it stick, and a conversation lab to talk about your real life, at your own pace. Everything here is in English, so you learn by living the language.",
                   "Des leçons complètes, expliquées en français, pour comprendre chaque notion, des exercices corrigés pour la retenir et un laboratoire de conversation pour parler de ta vraie vie, à ton rythme. Envie d’immersion totale ? Le bouton EN, en haut, passe tout le site en anglais.")}</p>
<div class="hero-actions"><a class="button button-primary" href="path/">{t("Discover the path", "Découvrir le parcours")} <span aria-hidden="true">→</span></a><a class="button button-light" href="lessons/">{t("Explore the lessons", "Explorer les leçons")}</a></div>
<div class="hero-proof"><span><strong>{len(NIVEAUX)}</strong> {t("levels, from A1 to C1", "niveaux, de A1 à C1")}</span><span><strong>{len(NOTIONS)}</strong> {t("lessons online", "leçons en ligne")}</span><span><strong>{len(SPEAKING["topics"])}</strong> {t("speaking topics", "sujets pour parler")} · {ready_short}</span><span><strong>{len(published_videos()[0])}</strong> {t("lessons in video so far", "leçons en vidéo à ce jour")}</span></div>
</div><aside class="hero-note"><img class="hero-logo" src="{logo}" srcset="{logo.replace("512", "192")} 192w, {logo} 512w" sizes="(max-width:600px) 1px, 280px" width="280" height="280" loading="lazy" alt="{t("JG’s Learning English logo", "Logo JG’s Learning English")}"><strong>{t("One promise: really speak.", "Une promesse : parler vraiment.")}</strong><p>{t("Understand the rule, hear it, repeat it, then use it to talk about yourself. Every lesson links grammar, vocabulary and pronunciation.", "Comprendre la règle, l’entendre, la répéter, puis s’en servir pour parler de soi. Chaque leçon relie grammaire, vocabulaire et prononciation.")}</p></aside></div></section>
{recent_videos()}
{install_band()}
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Start here", "Commencer ici")}</span><h2>{t("Choose your level.", "Choisis ton niveau.")}</h2></div><p>{t("Not sure of your level? The", "Pas sûr de ton niveau ? Le test")} <a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">EF SET ↗</a> {t("test measures it in about fifty minutes.", "le mesure en une cinquantaine de minutes.")}</p></div>
<div class="grid-3 grid-levels">{lv}</div></div></section>
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Speak English in Real Life</span><h2>{t("Talk about everyday life.", "Parler de la vie de tous les jours.")}</h2></div><p>{home_speak_intro}</p></div><div class="grid-3">{themes}</div><p style="margin-top:22px"><a class="button button-outline" href="speak/">{home_speak_link} →</a></p></div></section>
<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Six workshops", "Six ateliers")}</span><h2>{t("One environment, six ways to learn.", "Un seul univers, six façons d’apprendre.")}</h2></div><p>{t("Each workshop has its own colour. You will find the same colour on the cards, the lesson sections and the exercises that belong to it.", "Chaque atelier a sa couleur. Tu la retrouves sur les cartes, les rubriques des leçons et les exercices qui lui appartiennent.")} {t("Each workshop offers one activity per level, from A1 to C1.", "Chaque atelier propose une activité par niveau, de A1 à C1.")}</p></div>
<div class="grid-ws">{workshops("")}</div></div></section>
<section class="section-tight"><div class="container"><div class="quote-panel"><div><span class="eyebrow">{e(SITE)}</span><h2>{t("One lesson at a time.", "Une leçon à la fois.")}</h2><p>{t("You don't need to know everything to start. One lesson, a little regularity and the wish to speak are enough.", "Pas besoin de tout savoir pour commencer. Une leçon, un peu de régularité et l’envie de parler suffisent.")}</p></div><a class="button button-primary" href="about/">{t("About the project", "À propos du projet")} →</a></div></div></section>{newsletter()}"""
    write("index.html", page(f"{SITE} — {t('Learn English. Speak your life.', 'Apprends l’anglais. Parle de ta vie.')}", body, 0, ""))
    if LANG == "fr":      # read by the phone app to learn about new videos
        write("assets/videos.json", json.dumps({k: [v["id"], v.get("from", "")] for k, v in VIDEOS.items()}, separators=(",", ":")))
    write("search-index.json", json.dumps(search_index(), ensure_ascii=False, separators=(",", ":")))


def build_path():
    dims = "".join(f'<div class="pillar"{f" data-ws={chr(34)}{w}{chr(34)}" if w else ""}><span class="pillar-number">{i + 1:02d}</span><h2>{e(a)}</h2><p>{e(b)}</p>{ws_chip(w) if w else ""}</div>' for i, (a, b, w) in enumerate(DIMENSIONS))
    levels = []
    for l in NIVEAUX:
        c = l["code"]
        d = NIVEAUX_DETAIL[c]
        lo, hi = l["plage"]
        mine = [n for n in NOTIONS if n["niveau"] == c]
        blocs = "".join(f'<article class="card"{f" data-ws={chr(34)}{w}{chr(34)}" if w else ""}><h3>{e(x0)}</h3><p>{e(x)}</p>{ws_chip(w) if w else ""}</article>' for x0, w, x in d["blocs"])
        chips = "".join(f'<a href="../lessons/{lid(n)}/">{n["n"]} · {e(n["titre"])}</a>' for n in mine)
        levels.append(f'<section class="section level-block" id="{c.lower()}"><div class="container"><div class="section-head"><div><span class="eyebrow">{c} · {t("CEFR", "CECRL")} · {EN[c]} · {t("lessons", "leçons")} {lo} {t("to", "à")} {hi}</span><h2>{e(d["titre"])}</h2></div><p>{e(d["objectif"])}</p></div>'
                      f'<details class="fold" data-fold{" open" if c == "A1" else ""}><summary>{t(f"What you learn in {c}", f"Ce que tu apprends en {c}")}</summary><div class="grid-3">{blocs}</div></details>'
                      f'<div class="level-lessons"><details class="fold" data-fold><summary>{t("Lessons online", "Leçons en ligne")} ({len(mine)} {t("of", "sur")} {hi - lo + 1})</summary><div class="module-lessons">{chips}</div></details>'
                      f'<a class="button button-outline" href="../lessons/#{c.lower()}">{t(f"All {c} lessons", f"Toutes les leçons {c}")} →</a></div></div></section>')
    body = (hero_page([t("Path", "Parcours")], t("The complete path", "Le parcours complet"), t("Build your English, step by step.", "Construis ton anglais, étape par étape."),
                      t("A programme that develops every skill: understanding, reading, writing, pronouncing, interacting and expressing yourself precisely. Each level has its own goals and lessons, numbered from 1 to 290.",
                        "Un programme qui développe toutes les compétences : comprendre, lire, écrire, prononcer, interagir et s’exprimer avec précision. Chaque niveau a ses objectifs et ses leçons, numérotées de 1 à 290."), 1)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("One language · eight skills", "Une langue · huit compétences")}</span><h2>{t("Grammar is one pillar, not the whole programme.", "La grammaire est un pilier, pas tout le programme.")}</h2></div><p>{t("Each level links knowledge to real use. The coloured skills belong to one of the six workshops.", "Chaque niveau relie le savoir à l’usage réel. Les compétences en couleur appartiennent à l’un des six ateliers.")}</p></div><div class="pillars pillars-4">{dims}</div></div></section>'
            + f'<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Six workshops", "Six ateliers")}</span><h2>{t("Where each skill is practised.", "Là où chaque compétence s’entraîne.")}</h2></div><p>{t("The workshops run through every level, from A1 to C1.", "Les ateliers traversent tous les niveaux, de A1 à C1.")}</p></div><div class="grid-ws">{workshops("../")}</div></div></section>'
            + "".join(levels))
    write("path/index.html", page(f"{t('Path from A1 to C1', 'Parcours de A1 à C1')} — {SITE}", body, 1, "path/", "path/"))


def _speaking_unit(topic, level, unit):
    voices = site_audio.cast([a for a, _ in unit["dialogue"]], topic["id"] + level)
    dialogue = "".join(f'<p><strong>{e(a)}:</strong> {e(b)} <button class="phrase-audio" type="button" data-speak-text="{e(b)}" data-speak-voice="{voices[a]}" aria-label="{t("Listen to this line", "Écouter cette réplique")}">▶</button></p>' for a, b in unit["dialogue"])
    turns = e(json.dumps([[voices[a], b] for a, b in unit["dialogue"]], ensure_ascii=False))
    expressions = "".join(f"<li>{e(x)}</li>" for x in unit["expressions"])
    words = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in unit["vocabulary"])
    questions = "".join(f"<li>{e(x)}</li>" for x in unit["questions"])
    outcomes = "".join(f"<li>{e(x)}</li>" for x in unit["outcomes"])
    checks = "".join(f"<li>{e(x)}</li>" for x in unit["self_check"])
    speech = e(" ".join(line for _, line in unit["dialogue"]))
    key = topic["id"] + "-" + level.lower()
    related = [n for n in NOTIONS if n["n"] in unit.get("related_lesson_ids", topic.get("related_lesson_ids", []))]
    related_html = "".join(f'<li><a href="../lessons/{lid(n)}/">{n["n"]} · {e(n["titre"])}</a></li>' for n in related)
    related_block = f'<h4>{t("Related grammar lessons", "Leçons de grammaire liées")}</h4><ul>{related_html}</ul>' if related else ""
    return (
        f'<details class="speaking-unit" id="{key}"><summary>{level} · {t("Complete practice unit", "Unité de pratique complète")} <span class="badge badge-state">{t("Available", "Disponible")}</span></summary>'
        f'<div class="speaking-unit-body"><p class="eyebrow">{t("Real-life situation", "Situation réelle")}</p><p>{e(unit["scenario"])}</p>'
        f'<h4>{t("Your goals", "Tes objectifs")}</h4><ul>{outcomes}</ul>'
        f'<h4>{t("Model dialogue", "Dialogue modèle")}</h4><div class="dialogue-box" lang="en">{dialogue}</div>'
        f'<button class="button button-outline" type="button" data-speak-text="{speech}" data-speak-turns="{turns}">{t("Listen to the dialogue", "Écouter le dialogue")}</button><p class="muted">{t("Listen to each line, repeat it, then shadow the full dialogue.", "Écoute chaque réplique, répète-la, puis fais du shadowing sur le dialogue complet.")}</p>'
        f'<h4>{t("Natural expressions", "Expressions naturelles")}</h4><ul>{expressions}</ul>'
        f'<h4>{t("Vocabulary in context", "Vocabulaire en contexte")}</h4><div class="table-wrap"><table class="words"><thead><tr><th>{t("Expression", "Expression")}</th><th>{t("Example", "Exemple")}</th><th>{t("Meaning", "Sens")}</th></tr></thead><tbody>{words}</tbody></table></div>'
        f'<h4>{t("Useful grammar", "Grammaire utile")}</h4><p>{e(unit["grammar"])}</p>{related_block}'
        f'<h4>{t("Pronunciation focus", "Point de prononciation")}</h4><p>{e(unit["pronunciation"])}</p>'
        f'<h4>{t("Guided speaking", "Expression orale guidée")}</h4><ol>{questions}</ol>'
        f'<h4>{t("Role-play in two attempts", "Jeu de rôle en deux essais")}</h4><p>{e(unit["roleplay"])}</p><div class="roleplay" data-roleplay="{level}"></div>'
        f'<h4>{t("Free speaking", "Expression orale libre")}</h4><p>{e(unit["free_speaking"])}</p>'
        f'<h4>{t("Make it personal", "Personnalise ta réponse")}</h4><label class="activity-label" for="response-{key}">{t("Write notes for your answer", "Note les idées de ta réponse")}</label>'
        f'<textarea id="response-{key}" class="activity-response" rows="4" placeholder="{t("Use your own details…", "Utilise tes propres informations…")}"></textarea>'
        f'<p><small>{t("Your notes stay in this browser only when you choose Save.", "Tes notes restent dans ce navigateur uniquement si tu choisis de les enregistrer.")}</small></p>'
        f'<button class="button button-outline" type="button" data-save-response="{key}">{t("Save my notes", "Enregistrer mes notes")}</button><p class="save-feedback" data-save-feedback="{key}" aria-live="polite"></p>'
        f'<h4>{t("Short writing task", "Courte activité d’écriture")}</h4><p>{e(unit["writing"])}</p>'
        f'<h4>{t("Self-check", "Autoévaluation")}</h4><ul>{checks}</ul>'
        f'<button class="button button-primary" type="button" data-complete-unit="{key}" data-complete-label="{t("Mark this unit complete", "Marquer cette unité comme terminée")}" data-completed-label="{t("✓ Completed", "✓ Terminée")}">{t("Mark this unit complete", "Marquer cette unité comme terminée")}</button>'
        f'<p class="save-feedback" data-complete-feedback="{key}" aria-live="polite"></p></div></details>'
    )


def _roleplay_method():
    """The two-attempt method, once per page, with the surprise questions every unit draws from."""
    steps = [
        (t("Attempt 1: just speak", "Essai 1 : parle, c’est tout"),
         t("Play the scene for two minutes. Prepare five key words, not full sentences. Mistakes are welcome: they show you what to work on.", "Joue la scène pendant deux minutes. Prépare cinq mots-clés, pas des phrases entières. Les erreurs sont les bienvenues : elles montrent quoi travailler.")),
        (t("Check, then choose one thing", "Fais le point, puis choisis une priorité"),
         t("Tick what you really did. Reread the expressions and the grammar point of the unit. With a partner, swap roles once: you will hear other ways to say it.", "Coche ce que tu as vraiment fait. Relis les expressions et le point de grammaire de l’unité. À deux, échangez une fois les rôles : tu entendras d’autres façons de le dire.")),
        (t("Attempt 2: same scene, with the rules", "Essai 2 : la même scène, avec les règles"),
         t("Speak more slowly and calmly. Your partner, or the site, asks one surprise question: answer it in a sentence or two, then come back to your subject. When someone corrects you, say the correct sentence aloud at once.", "Parle plus lentement, calmement. Ton partenaire, ou le site, pose une question surprise : réponds en une ou deux phrases, puis reviens à ton sujet. Quand on te corrige, répète tout de suite la phrase juste à voix haute.")),
    ]
    cards = "".join(f'<article class="card"><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a, b in steps)
    levels = ""
    for lv in SPEAKING["levels"]:
        asks = "".join(f'<li><span lang="en">{e(q)}</span> <button class="phrase-audio" type="button" data-speak-text="{e(q)}" data-surprise="{lv}" aria-label="{t("Listen to this question", "Écouter cette question")}">▶</button></li>' for q in SURPRISES[lv])
        backs = " · ".join(e(x) for x in RETURNS[lv])
        levels += f'<h4>{lv}</h4><ul>{asks}</ul><p><strong>{t("To come back to your subject:", "Pour revenir à ton sujet :")}</strong> <span lang="en" data-return="{lv}">{backs}</span></p><p><strong>{t("To win time:", "Pour gagner du temps :")}</strong> <span lang="en" data-buy="{lv}">{" · ".join(e(x) for x in BUY_TIME[lv])}</span></p>'
    return (
        f'<section class="section band" id="two-attempts"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Method", "Méthode")}</span><h2>{t("Play every scene twice.", "Joue chaque scène deux fois.")}</h2></div>'
        f'<p>{t("Every unit ends with a role-play in two attempts, alone or with a partner.", "Chaque unité contient un jeu de rôle en deux essais, seul ou à deux.")}</p></div><div class="grid-3">{cards}</div>'
        f'<details class="fold roleplay-bank"><summary>{t("See all the surprise questions", "Voir toutes les questions surprises")}</summary>{levels}</details></div></section>'
    )


def build_speak():
    validate_catalogue(SPEAKING)
    entry = SPEAKING["entry_point"]
    zero = (
        '<section class="section band" id="start-from-zero"><div class="container">'
        f'<div class="section-head"><div><span class="eyebrow">Pre-A1 · {t("A gentle first step", "Un premier pas en douceur")}</span><h2>{e(entry["title"])}</h2></div><p>{e(entry["description"])} {t("This is an entry point, not a replacement for A1.", "C’est une porte d’entrée, pas un remplacement du niveau A1.")}</p></div>'
        f'<div class="grid-3"><article class="card"><h3>Hello!</h3><p lang="en">Hello. Hi. Good morning.</p><button class="button button-outline" type="button" data-speak-text="Hello. Hi. Good morning." data-speak-mode="repeat">{t("Listen and repeat", "Écouter et répéter")}</button></article>'
        f'<article class="card"><h3>{t("Say your name", "Dire son nom")}</h3><p lang="en">My name is… What is your name?</p><button class="button button-outline" type="button" data-speak-text="My name is… What is your name?" data-speak-mode="repeat">{t("Listen and repeat", "Écouter et répéter")}</button></article>'
        f'<article class="card"><h3>{t("Be polite", "Être poli")}</h3><p lang="en">Please. Thank you. Yes. No. Sorry.</p><button class="button button-outline" type="button" data-speak-text="Please. Thank you. Yes. No. Sorry." data-speak-mode="repeat">{t("Listen and repeat", "Écouter et répéter")}</button></article></div>'
        f'<p class="muted">{t("Press a button again to stop.", "Appuie de nouveau sur un bouton pour arrêter.")}</p></div></section>'
    )
    level_options = "".join('<option value="' + lv + '">' + lv + '</option>' for lv in SPEAKING["levels"])
    filters = (
        '<section class="section" id="catalogue"><div class="container">'
        f'<div class="section-head"><div><span class="eyebrow">{t("Conversation catalogue", "Catalogue de conversations")}</span><h2>{t("Choose a situation. Build your voice.", "Choisis une situation. Développe ta voix.")}</h2></div><p>{len(SPEAKING["topics"])} {t("topics across six universes. A unit is available only when its content is complete.", "sujets répartis dans six univers. Une unité est disponible uniquement lorsque son contenu est complet.")}</p></div>'
        f'<div class="catalog-tools"><input class="search-input" type="search" data-speaking-search placeholder="{t("Search a topic or expression…", "Rechercher un sujet ou une expression…")}" aria-label="{t("Search speaking topics", "Rechercher des sujets de conversation")}">'
        f'<select class="filter-select" data-speaking-level aria-label="{t("Filter by level", "Filtrer par niveau")}"><option value="all">{t("All levels", "Tous les niveaux")}</option>{level_options}</select>'
        f'<select class="filter-select" data-speaking-skill aria-label="{t("Filter by skill", "Filtrer par compétence")}"><option value="all">{t("All skills", "Toutes les compétences")}</option><option value="speaking">{t("Speaking", "Expression orale")}</option><option value="listening">{t("Listening", "Écoute")}</option><option value="pronunciation">{t("Pronunciation", "Prononciation")}</option><option value="vocabulary">{t("Vocabulary", "Vocabulaire")}</option><option value="writing">{t("Writing", "Écriture")}</option></select>'
        f'<select class="filter-select" data-speaking-status aria-label="{t("Filter by availability", "Filtrer par disponibilité")}"><option value="all">{t("All statuses", "Tous les statuts")}</option><option value="published">{t("Available units", "Unités disponibles")}</option><option value="planned">{t("Coming later", "À venir")}</option></select></div>'
        f'<p class="empty-state" data-speaking-empty hidden>{t("No topic matches these filters.", "Aucun sujet ne correspond à ces filtres.")}</p></div></section>'
    )
    groups = []
    for category in SPEAKING["categories"]:
        cards = []
        for topic in [x for x in SPEAKING["topics"] if x["category_id"] == category["id"]]:
            published = [lv for lv in SPEAKING["levels"] if topic["levels"][lv]["status"] == "published"]
            search_text = " ".join([topic["title"], topic["description"], *topic["keywords"]]).lower()
            level_html = "".join(
                _speaking_unit(topic, lv, topic["levels"][lv]) if topic["levels"][lv]["status"] == "published"
                else f'<p class="level-status"><strong>{lv}</strong> · {t("Learning unit planned", "Unité pédagogique prévue")}</p>'
                for lv in SPEAKING["levels"]
            )
            skills = "speaking,listening,pronunciation,vocabulary" + (",writing" if published else "")
            cards.append(
                f'<article class="card speaking-topic" id="{topic["id"]}" data-topic-card data-topic-search="{e(search_text)}" data-topic-levels="{",".join(published) if published else "none"}" data-topic-skills="{skills}" data-topic-status="{"published" if published else "planned"}">'
                f'<div class="card-top"><span class="tag">{e(topic["tag"])}</span><span class="badge lesson-upcoming">{" · ".join(published) if published else t("In development", "En préparation")}</span></div>'
                f'<h3>{e(topic["title"])}</h3><p>{e(topic["description"])}</p><p class="kw" lang="en">{e(" · ".join(topic["keywords"]))}</p>'
                f'<div class="topic-levels"><span class="eyebrow">{t("CEFR progression", "Progression CECRL")}</span>{level_html}</div></article>'
            )
        groups.append(
            f'<section class="section" id="{category["id"]}"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Conversation universe", "Univers de conversation")}</span><h2>{e(category["title"])}</h2></div><p>{e(category["description"])}</p></div><details class="fold" data-fold{" open" if not groups else ""}><summary>{t(f"Show the {len(cards)} topics", f"Voir les {len(cards)} sujets")}</summary><div class="grid-2">{"".join(cards)}</div></details></div></section>'
        )
    progression = [
        ("A1", t("Essential words and model sentences; short guided answers.", "Mots essentiels et phrases modèles ; réponses courtes et guidées.")),
        ("A2", t("Everyday exchanges, questions and connected simple ideas.", "Échanges quotidiens, questions et idées simples reliées.")),
        ("B1", t("Descriptions, stories, explanations and opinions.", "Descriptions, récits, explications et opinions.")),
        ("B2", t("Spontaneous interaction, argument and nuance.", "Interaction spontanée, argumentation et nuances.")),
        ("C1", t("Precision, subtlety, fluency and register.", "Précision, subtilité, aisance et registre.")),
    ]
    prog = "".join(f'<article class="card"><div class="card-top"><span class="icon-tile">{lv}</span></div><p>{desc}</p></article>' for lv, desc in progression)
    body = (
        hero_page([t("Speak", "Parler")], "Speak English in Real Life",
                  t("Don’t just learn English. <em>Live it.</em>", "N’apprends pas seulement l’anglais. <em>Vis-le.</em>"),
                  t("A practical conversation lab built around real situations. Start from zero, choose a topic, practise with model language and gradually make the conversation your own.",
                    "Un laboratoire de conversation autour de situations réelles. Commence de zéro, choisis un sujet, appuie-toi sur des modèles puis construis progressivement tes propres réponses."), 1)
        + zero + _roleplay_method() + filters + "".join(groups)
        + f'<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Progression", "Progression")}</span><h2>{t("Same situation, richer language.", "Même situation, langue plus riche.")}</h2></div><p>{t("Revisit familiar topics as your ability grows.", "Reviens sur les mêmes sujets à mesure que tu progresses.")}</p></div><div class="grid-4">{prog}</div></div></section>'
    )
    write("speak/index.html", page(f"{t('Speak', 'Parler')} — Speak English in Real Life — {SITE}", body, 1, "speak/", "speak/"))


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
        soon_list = f'<details class="soon-list"><summary>{t(f"{c} programme: the {len(todo)} other lessons coming soon", f"Programme {c} : les {len(todo)} autres leçons à venir")}</summary><ol class="soon-ol">{soon}</ol></details>' if todo else ""
        secs.append(f'<section class="module-section" id="{c.lower()}" data-module-section="{c}" data-category="{c.lower()}"><div class="module-head"><div class="module-head-text"><span class="eyebrow">{t("Level", "Niveau")} {c} · {t("lessons", "leçons")} {lo} {t("to", "à")} {hi}</span><h2>{c} · {EN[c]}</h2><p>{e(l["themes"])}</p></div><span class="module-count" data-visible-count>{len(mine)} {t("lessons", "leçons")}</span></div>'
                    f'<details class="fold" data-fold{" open" if c == "A1" else ""}><summary>{t(f"Show the {len(mine)} {c} lessons", f"Voir les {len(mine)} leçons {c}")}</summary><div class="grid-3 module-grid">{cards}</div></details>{soon_list}</section>')
    opts = "".join(f'<option value="{l["code"].lower()}">{l["code"]} · {EN[l["code"]]}</option>' for l in NIVEAUX)
    body = (hero_page([t("Lessons", "Leçons")], t("Library", "Bibliothèque"), t("Find a lesson, pick up where you like.", "Trouve une leçon, reprends où tu veux."),
                      t(f"The programme has 290 lessons, from A1 to C1. {"All of them are online" if len(NOTIONS) >= 290 else f"{len(NOTIONS)} are online"}, with the same numbers as in the “Grandir chaque jour” newsletter.",
                        f"Le programme compte 290 leçons, de A1 à C1. {"Elles sont toutes en ligne" if len(NOTIONS) >= 290 else f"{len(NOTIONS)} sont en ligne"}, avec les mêmes numéros que dans la newsletter « Grandir chaque jour »."), 1)
            + f'<section class="section"><div class="container"><div class="catalog-tools"><input class="search-input" type="search" placeholder="{t("Search a lesson or a word (passive, used to, afford…)", "Chercher une leçon ou un mot (passif, used to, afford…)")}" data-search aria-label="{t("Search a lesson", "Chercher une leçon")}"><select class="filter-select" data-filter aria-label="{t("Filter by level", "Filtrer par niveau")}"><option value="all">{t("All levels", "Tous les niveaux")}</option>{opts}<option value="video">{t("Lessons in video", "Leçons en vidéo")}</option></select></div>'
            + f'<p class="empty-state" data-empty hidden>{t("No lesson matches. Try another word, or choose all levels.", "Aucune leçon ne correspond. Essaie un autre mot ou choisis tous les niveaux.")}</p>'
            + "".join(secs) + "</div></section>")
    write("lessons/index.html", page(f"{t('Lesson library', 'Bibliothèque des leçons')} — {SITE}", body, 1, "lessons/", "lessons/"))


def lesson_nav(i):
    prev = NOTIONS[i - 1] if i > 0 else None
    nxt = NOTIONS[i + 1] if i + 1 < len(NOTIONS) else None
    nav = f'<nav class="module-nav" aria-label="{t("Nearby lessons", "Leçons voisines")}">'
    nav += f'<a class="module-nav-link module-nav-prev" href="../{lid(prev)}/"><span class="module-nav-label">← {t("Previous lesson", "Leçon précédente")}</span><span class="module-nav-title">{prev["n"]}. {e(prev["titre"])}</span></a>' if prev else "<span></span>"
    nav += f'<a class="module-nav-link module-nav-next" href="../{lid(nxt)}/"><span class="module-nav-label">{t("Next lesson", "Leçon suivante")} →</span><span class="module-nav-title">{nxt["n"]}. {e(nxt["titre"])}</span></a>' if nxt else "<span></span>"
    return nav + "</nav>"


def level_of(k):
    return next(l["code"] for l in NIVEAUX if l["plage"][0] <= k <= l["plage"][1])


def done_block(n):
    """'Lesson finished' button (stored in the browser, synced if signed in) + resume marker."""
    return (f'<div class="lesson-done" data-lesson-done="{lid(n)}">'
            f'<p><strong>{t("Finished this lesson?", "Tu as terminé cette leçon ?")}</strong> {t("Mark it to see it in My space and pick up where you left off.", "Marque-la pour la retrouver dans Mon espace et reprendre là où tu t’es arrêté·e.")}</p>'
            f'<button class="button button-primary" type="button" data-lesson-done-btn data-label-done="{t("Lesson finished ✓", "Leçon terminée ✓")}">{t("I’ve finished this lesson", "J’ai terminé cette leçon")}</button> '
            f'<a class="text-link" href="../../space/">{t("My space →", "Mon espace →")}</a>'
            f'<p class="lesson-done-note" data-lesson-done-note hidden>⚠ {t("Saved on this device only.", "Enregistré sur cet appareil seulement.")} '
            f'<a href="../../account/">{t("Sign in to keep it on all your devices →", "Connecte-toi pour le garder sur tous tes appareils →")}</a></p></div>')


def build_lesson_rich(i, n):
    c = n["niveau"]
    online = {x["n"] for x in NOTIONS}
    def table(tb):
        head = "".join(f"<th>{e(h)}</th>" for h in tb["entetes"])
        rows = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in tb["lignes"])
        return f'<div class="table-wrap"><table class="grammar-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    secs = ""
    for s_ in n["sections"]:
        secs += f'<h2>{e(s_["titre"])}</h2>' + "".join(f"<p>{e(p)}</p>" for p in s_.get("texte", []))
        if s_.get("tableau"):
            secs += table(s_["tableau"])
        if s_.get("exemples"):
            secs += '<ul class="examples">' + "".join(f'<li>{listen(a)}<strong lang="en">{e(a)}</strong><br><span class="example-note">{e(b)}</span></li>' for a, b in s_["exemples"]) + "</ul>"
        if s_.get("note"):
            secs += f'<div class="notice">{e(s_["note"])}</div>'
    obj = "".join(f"<li>{e(o)}</li>" for o in n["objectifs"])
    pron = "".join(f"<li>{e(p)}</li>" for p in n["prononciation"])
    err = "".join(f'<tr><td class="wrong" lang="en">✗ {e(a)}</td><td class="right" lang="en">✓ {e(b)}</td><td>{e(w)}</td></tr>' for a, b, w in n["erreurs"])
    nua = "".join(f'<tr><td lang="en">{e(a)}</td><td class="right" lang="en">{e(b)}</td><td>{e(w)}</td></tr>' for a, b, w in n.get("nuances") or [])
    nua_html = (f'<h3>{t("Usage nuances: correct, but different", "Nuances d’usage : correct, mais différent")}</h3><div class="table-wrap"><table class="mistakes nuances"><thead><tr><th>{t("Correct", "Correct")}</th><th>{t("Often better", "Souvent préférable")}</th><th>{t("Difference", "Différence")}</th></tr></thead><tbody>{nua}</tbody></table></div>') if nua else ""
    dl = n["dialogue"]
    cast = site_audio.cast([who for who, _, _ in dl["lignes"]], lid(n))
    dia = "".join(f'<div class="dialogue-line"><span class="dialogue-who">{e(who)}</span><p>{listen(line, cast[who], t("Listen to this line", "Écouter cette réplique"))}<strong lang="en">{e(line)}</strong><br><span class="example-note">{e(tr)}</span></p></div>' for who, line, tr in dl["lignes"])
    turns = [[cast[who], spoken(line)] for who, line, _ in dl["lignes"] if spoken(line)]
    speech = f'data-speak-text="{e(" ".join(x for _, x in turns))}" data-speak-turns="{e(json.dumps(turns, ensure_ascii=False))}"'
    dia_play = (f'<div class="dialogue-play"><button class="button button-primary" type="button" {speech}>▶ {t("Listen to the dialogue", "Écouter le dialogue")}</button> '
                f'<button class="button button-outline" type="button" {speech} data-speak-mode="repeat">{t("Listen and repeat", "Écouter et répéter")}</button></div>')
    traps = dict(n.get("mots_pieges") or [])
    mots = "".join(f'<tr><td><a class="text-link" lang="en" href="{cambridge(w)}" target="_blank" rel="noopener" title="{t("Listen on Cambridge Dictionary", "Écouter sur le Cambridge Dictionary")}">{e(w)} 🔊</a>'
                   + (f'<br><span class="word-trap">⚠ {e(traps[w])}</span>' if w in traps else "") + f'</td><td lang="en">{listen(word_say(w, s), label=t("Listen to the word and its example", "Écouter le mot et son exemple"))}{e(s)}</td><td>{e(d)}</td></tr>' for w, s, d in n["mots"])
    warm = "".join(f"<li>{e(q)}</li>" for q in n.get("echauffement") or [])
    warm_html = (f'<div class="warmup" data-ws="speaking"><h2>{t("Warm-up: talk about you", "Pour commencer : parle de toi")}</h2><p class="muted">{t("Answer out loud in English, in short sentences, before you read the lesson.", "Réponds à voix haute en anglais, en phrases courtes, avant de lire la leçon.")}</p><ol>{warm}</ol></div>') if warm else ""
    ms = n.get("mission")
    if ms:
        mph = "".join(f'<tr><td lang="en"><strong>{e(a)}</strong></td><td>{e(b)}</td></tr>' for a, b in ms["phrases"])
        mco = "".join(f"<li>{e(x)}</li>" for x in ms["consignes"])
        mission_html = (f'<h2>{t("Speaking mission", "Mission orale")}</h2><div class="mission" data-ws="speaking"><p><strong>{t("The situation:", "La situation :")}</strong> {e(ms["situation"])}</p>'
                        f'<p><strong>{t("Key sentences", "Phrases clés")}</strong></p><div class="table-wrap"><table class="words"><tbody>{mph}</tbody></table></div>'
                        f'<p><strong>{t("Your mission", "Ta mission")}</strong></p><ul>{mco}</ul></div>')
    else:
        mission_html = ""
    cans = "".join(f'<tr><td>{e(x)}</td>' + "".join(f'<td class="can-box"><input type="radio" name="can-{lid(n)}-{j}" aria-label="{e(lab)}"></td>' for lab in (t("Not yet", "Pas encore"), t("Almost", "Presque"), t("Yes", "Oui"))) + "</tr>" for j, x in enumerate(n.get("je_sais") or []))
    can_html = (f'<h2>{t("Check yourself: what can you do now?", "Je sais faire : où en es-tu ?")}</h2><div class="table-wrap"><table class="self-check"><thead><tr><th>{t("I can…", "Je sais…")}</th><th>{t("Not yet", "Pas encore")}</th><th>{t("Almost", "Presque")}</th><th>{t("Yes", "Oui")}</th></tr></thead><tbody>{cans}</tbody></table></div>') if cans else ""
    hw_html = (f'<div class="homework"><strong>{t("Homework (10 minutes)", "Petit devoir (10 minutes)")}</strong><p>{e(n["devoir"])}</p></div>') if n.get("devoir") else ""
    exos = ""
    for x in n["exercices"]:
        qs = "".join(f"<li>{e(q)}</li>" for q, _ in x["items"])
        ans = "".join(f"<li>{e(a)}</li>" for _, a in x["items"])
        exos += (f'<div class="exercise" data-ws="writing"><h3>{e(x["titre"])}</h3><p>{e(x["consigne"])}</p><ol>{qs}</ol>'
                 f'<details class="answer" data-ws="writing"><summary>{t("Show the answers", "Voir le corrigé")}</summary><ol>{ans}</ol></details></div>')
    keep = "".join(f"<li>{e(k)}</li>" for k in n["a_retenir"])
    rel = "".join((f'<li><a class="text-link" href="../{level_of(k).lower()}-{k:03d}/">{level_of(k)} · {k} — {e(PROGRAMME[k])}</a></li>' if k in online
                   else f'<li>{level_of(k)} · {k} — {e(PROGRAMME[k])} <span class="muted">({t("coming soon", "bientôt")})</span></li>') for k in n["liens"])
    refs = "".join(f'<li><a class="text-link" href="{REFS[r][1]}" target="_blank" rel="noopener">{e(REFS[r][0])} ↗</a></li>' for r in n["refs"])
    other = t('<p class="lang-note">Prefer explanations in French? <a class="text-link" lang="fr" href="../../../lessons/{id}/">Version française de cette leçon →</a></p>',
              '<p class="lang-note">Envie d’immersion ? <a class="text-link" lang="en" href="../../en/lessons/{id}/">This lesson in English →</a></p>').replace("{id}", lid(n))
    body = (f'<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../../index.html">{t("Home", "Accueil")}</a> / <a href="../index.html">{t("Lessons", "Leçons")}</a> / {c} · {n["n"]:03d}</div>'
            f'<span class="eyebrow">{c} · {EN[c]} · {t("lesson", "leçon")} {n["n"]}</span><h1>{e(n["titre"])}</h1><p>{e(n["intro"])}</p></div></section>'
            f'<section class="section"><div class="container lesson-layout"><article class="lesson-content">'
            f'<div class="lesson-meta"><span>⏱ <strong>30–45 min</strong></span><span>✎ {t("Written by", "Rédigé par")} <strong>JG</strong></span><span>◎ {t("Level", "Niveau")} <strong>{c}</strong></span></div>{other}'
            f'<div class="objectives"><strong>{t("By the end of this lesson, you will be able to:", "À la fin de cette leçon, tu sauras :")}</strong><ul>{obj}</ul></div>'
            f'{video_slots(lesson=lid(n))}{warm_html}{secs}'
            f'<h2>{t("The formula", "La formule")}</h2><div class="formula" lang="en">{e(n["formule"])}</div>'
            f'<h2>{t("Pronunciation", "Prononciation")}</h2><p class="ws-label" data-ws="pronunciation">{e(WS["pronunciation"])}</p><ul>{pron}</ul>'
            f'<h2>{t("Common mistakes", "Les erreurs fréquentes")}</h2><div class="table-wrap"><table class="mistakes"><thead><tr><th>{t("Don’t say", "À éviter")}</th><th>{t("Say", "À dire")}</th><th>{t("Why", "Pourquoi")}</th></tr></thead><tbody>{err}</tbody></table></div>{nua_html}'
            f'<h2>{t("In a conversation", "En situation")}</h2><p class="ws-label" data-ws="listening">{e(WS["listening"])}</p><p class="muted">{e(dl["contexte"])}</p>{dia_play}<div class="dialogue" data-ws="listening">{dia}</div>'
            f'<h2>{t("Words to remember", "Les mots à retenir")}</h2><p class="ws-label" data-ws="vocabulary">{e(WS["vocabulary"])}</p><p class="muted">{t("Press ▶ to hear the word and its example. Click the word for its British and American pronunciation.", "Appuie sur ▶ pour entendre le mot et son exemple. Clique sur le mot pour sa prononciation britannique et américaine.")}</p>'
            f'<div class="table-wrap"><table class="words" data-ws="vocabulary"><thead><tr><th>{t("Word", "Mot")}</th><th>{t("In context", "En contexte")}</th><th>{t("Meaning", "Sens")}</th></tr></thead><tbody>{mots}</tbody></table></div>'
            f'<h2>{t("Exercises", "Exercices")}</h2><p class="ws-label" data-ws="writing">{e(WS["writing"])}</p><p>{t("From easy to harder. Answer without looking at the lesson, then check each exercise.", "Du plus simple au plus difficile. Réponds sans regarder la leçon, puis vérifie chaque exercice.")}</p>{exos}{mission_html}{can_html}'
            f'<aside class="lesson-takeaway" aria-label="{t("Key points", "À retenir")}"><strong>{t("Key points", "À retenir")}</strong><ul>{keep}</ul></aside>{hw_html}'
            f'<h2>{t("Go further", "Pour aller plus loin")}</h2><p><strong>{t("Related lessons", "Leçons liées")}</strong></p><ul>{rel}</ul><p><strong>{t("Check it in the references", "Vérifier dans les références")}</strong></p><ul>{refs}</ul>'
            f'{done_block(n)}{lesson_nav(i)}</article>'
            f'<aside class="lesson-aside"><span class="tag">{t("Complete lesson", "Leçon complète")}</span><h3>{t("At a glance", "En bref")}</h3><p><strong>{t("Lesson", "Leçon")}</strong><br>{c} · {n["n"]:03d}</p>'
            f'<details class="toc-fold" data-toc-fold open><summary>{t("In this lesson", "Dans cette leçon")}</summary><nav data-lesson-toc aria-label="{t("In this lesson", "Dans cette leçon")}" class="lesson-toc"></nav></details>'
            f'<p><strong>{t("Method", "Méthode")}</strong><br>{t("Read, listen, do the exercises without looking, check. Come back in 3 days, then in 7.", "Lis, écoute, fais les exercices sans regarder, vérifie. Reviens dans 3 jours, puis dans 7.")}</p>'
            f'<button class="button button-dark" type="button" data-print>{t("Print the lesson", "Imprimer la leçon")}</button><a class="button button-outline" href="../../review/?lesson={lid(n)}">{t("Review the words", "Réviser les mots")}</a><a class="button button-outline" href="../index.html#{c.lower()}">{t(f"All {c} lessons", f"Toutes les leçons {c}")}</a></aside></div></section>')
    write(f"lessons/{lid(n)}/index.html", page(f"{c} · {n['n']} — {n['titre']} — {SITE}", body, 2, f"lessons/{lid(n)}/", "lessons/", n["intro"]))


def build_lesson(i, n):
    if "sections" in n:
        return build_lesson_rich(i, n)
    regle = "".join(f"<li>{e(r)}</li>" for r in n["regle"])
    ex = "".join(f'<li><strong lang="en">{e(a)}</strong><br><span class="example-note">{e(b)}</span></li>' for a, b in n["exemples"])
    mots = "".join(f'<tr><td><a class="text-link" lang="en" href="{cambridge(w)}" target="_blank" rel="noopener" title="{t("Listen on Cambridge Dictionary", "Écouter sur le Cambridge Dictionary")}">{e(w)} 🔊</a></td><td lang="en">{e(s)}</td><td>{e(d)}</td></tr>' for w, s, d in n["mots"])
    exo = "".join(f"<li>{e(q)}</li>" for q in n["exercice"])
    cor = "".join(f"<li>{e(c)}</li>" for c in n["corrige"])
    prev = NOTIONS[i - 1] if i > 0 else None
    nxt = NOTIONS[i + 1] if i + 1 < len(NOTIONS) else None
    nav = f'<nav class="module-nav" aria-label="{t("Nearby lessons", "Leçons voisines")}">'
    nav += f'<a class="module-nav-link module-nav-prev" href="../{lid(prev)}/"><span class="module-nav-label">← {t("Previous lesson", "Leçon précédente")}</span><span class="module-nav-title">{prev["n"]}. {e(prev["titre"])}</span></a>' if prev else "<span></span>"
    nav += f'<a class="module-nav-link module-nav-next" href="../{lid(nxt)}/"><span class="module-nav-label">{t("Next lesson", "Leçon suivante")} →</span><span class="module-nav-title">{nxt["n"]}. {e(nxt["titre"])}</span></a>' if nxt else "<span></span>"
    nav += "</nav>"
    c = n["niveau"]
    other = t('<p class="lang-note">Prefer explanations in French? <a class="text-link" lang="fr" href="../../../lessons/{id}/">Version française de cette leçon →</a></p>',
              '<p class="lang-note">Envie d’immersion ? <a class="text-link" lang="en" href="../../en/lessons/{id}/">This lesson in English →</a></p>').replace("{id}", lid(n))
    body = (f'<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../../index.html">{t("Home", "Accueil")}</a> / <a href="../index.html">{t("Lessons", "Leçons")}</a> / {c} · {n["n"]:03d}</div>'
            f'<span class="eyebrow">{c} · {EN[c]} · {t("lesson", "leçon")} {n["n"]}</span><h1>{e(n["titre"])}</h1><p>{e(n["intro"])}</p></div></section>'
            f'<section class="section"><div class="container lesson-layout"><article class="lesson-content">'
            f'<div class="lesson-meta"><span>⏱ <strong>10 min</strong> {t("of practice", "de pratique")}</span><span>✎ {t("Written by", "Rédigé par")} <strong>JG</strong></span><span>◎ {t("Level", "Niveau")} <strong>{c}</strong></span></div>{other}'
            f'{video_slots(lesson=lid(n))}'
            f'<h2>{t("The rule", "La règle")}</h2><ul>{regle}</ul><div class="formula" lang="en">{e(n["formule"])}</div>'
            f'<h2>{t("Examples", "Exemples")}</h2><ul class="examples">{ex}</ul>'
            f'<h2>{t("Five words to remember", "Cinq mots à retenir")}</h2><p class="ws-label" data-ws="vocabulary">{e(WS["vocabulary"])}</p><p class="muted">{t("Click a word to hear its British and American pronunciation.", "Clique sur un mot pour entendre sa prononciation britannique et américaine.")}</p>'
            f'<div class="table-wrap"><table class="words" data-ws="vocabulary"><thead><tr><th>{t("Word", "Mot")}</th><th>{t("In context", "En contexte")}</th><th>{t("Meaning", "Sens")}</th></tr></thead><tbody>{mots}</tbody></table></div>'
            f'<h2>{t("Exercise", "Exercice")}</h2><p class="ws-label" data-ws="writing">{e(WS["writing"])}</p><p>{t("Answer without looking at the rule, then check.", "Réponds sans regarder la règle, puis vérifie.")}</p><ol>{exo}</ol><details class="answer" data-ws="writing"><summary>{t("Show the answers", "Voir le corrigé")}</summary><ol>{cor}</ol></details>'
            f'<h2>{t("Watch out", "Attention")}</h2><div class="notice">{e(n["piege"])}</div>'
            f'<aside class="lesson-takeaway" aria-label="{t("Key point", "À retenir")}"><strong>{t("Key point", "À retenir")}</strong><p lang="en">{e(n["formule"])}</p></aside>{done_block(n)}{nav}</article>'
            f'<aside class="lesson-aside"><span class="tag">{t("Lesson available", "Leçon disponible")}</span><h3>{t("At a glance", "En bref")}</h3><p><strong>{t("Lesson", "Leçon")}</strong><br>{c} · {n["n"]:03d}</p>'
            f'<nav data-lesson-toc aria-label="{t("In this lesson", "Dans cette leçon")}" class="lesson-toc"><p><strong>{t("In this lesson", "Dans cette leçon")}</strong></p></nav>'
            f'<p><strong>{t("Method", "Méthode")}</strong><br>{t("Read, listen, do the exercise without looking, check. Come back in 3 days, then in 7.", "Lis, écoute, fais l’exercice sans regarder, vérifie. Reviens dans 3 jours, puis dans 7.")}</p>'
            f'<button class="button button-dark" type="button" data-print>{t("Print the summary", "Imprimer la fiche")}</button><a class="button button-outline" href="../../review/">{t("Review the words", "Réviser les mots")}</a><a class="button button-outline" href="../index.html#{c.lower()}">{t(f"All {c} lessons", f"Toutes les leçons {c}")}</a></aside></div></section>')
    write(f"lessons/{lid(n)}/index.html", page(f"{c} · {n['n']} — {n['titre']} — {SITE}", body, 2, f"lessons/{lid(n)}/", "lessons/", n["intro"]))


def build_studios():
    """Build the Practice Studios: one activity per Studio and per level (A1–C1), plus Memory & Review."""
    contract_errors = validate_activities(ACTIVITIES, NOTIONS)
    if contract_errors:
        raise ValueError("Invalid Studio activity contract: " + "; ".join(contract_errors))

    def source_lesson(number):
        return next((item for item in NOTIONS if item.get("n") == number), None)

    def dialogue_for(item):
        return [line for line in (((item or {}).get("dialogue") or {}).get("lignes") or []) if len(line) >= 2]

    def lesson_link(item):
        return f"../lessons/{lid(item)}/" if item else "../lessons/"

    def quiz_html(activity):
        quiz = activity["quiz"]
        key = activity["activity_id"]
        options = "".join(
            f'<label><input type="radio" name="{e(key)}" value="{e(option["id"])}"> {e(t(option["en"], option["fr"]))}</label>'
            for option in quiz["options"]
        )
        return (
            f'<div class="studio-quiz" data-studio-quiz><fieldset>'
            f'<legend>{e(t(quiz["prompt_en"], quiz["prompt_fr"]))}</legend>{options}</fieldset>'
            f'<button class="button button-outline" type="button" data-check-quiz="{e(key)}" '
            f'data-answer="{e(quiz["correct_option_id"])}" data-correct-feedback="{e(t(quiz["feedback_en"], quiz["feedback_fr"]))}" '
            f'data-retry-feedback="{e(t(quiz["retry_en"], quiz["retry_fr"]))}">{t("Check my answer", "Vérifier ma réponse")}</button>'
            f'<p class="studio-feedback" data-quiz-feedback="{e(key)}" aria-live="polite"></p></div>'
        )

    def completion_button(activity, label_en, label_fr):
        return f'<button class="button button-outline" type="button" data-complete-activity="{e(activity["activity_id"])}" disabled>{t(label_en, label_fr)}</button>'

    def checklist(activity, legend, items):
        boxes = "".join(f'<label><input type="checkbox"> {e(x)}</label>' for x in items)
        return f'<fieldset class="studio-self-check" data-activity-checklist="{activity["activity_id"]}"><legend>{legend}</legend>{boxes}</fieldset>'

    def card(activity, number, studio_label, title, intro, body, lesson):
        level = activity["level"]
        meta = (f'<span>{t("Source lesson", "Leçon source")} {lesson["n"]:03d}</span><span>·</span>' if lesson else "") + f'<span>{t(activity["duration_en"], activity["duration_fr"])}</span>'
        badge = (f'<span class="badge badge-level">{level}</span>' if level != "ALL" else f'<span class="badge badge-state">{t("All levels", "Tous niveaux")}</span>')
        return (
            f'<article class="card ws-card studio-card" data-ws="{activity["studio_id"]}" data-level="{level}" data-activity-id="{activity["activity_id"]}" data-completion-rule="{activity["completion_rule"]}">'
            f'<div class="studio-card-head"><span class="tag">{number} / {studio_label}</span>{badge}</div>'
            f'<h3>{title}</h3><p>{intro}</p>'
            f'<p class="studio-outcome"><strong>{t("You will practise:", "Objectif :")}</strong> {e(t(activity["outcome_en"], activity["outcome_fr"]))}</p>'
            f'<div class="studio-activity-meta">{meta}</div>'
            f'<p class="studio-progress" data-activity-status="{e(activity["activity_id"])}" role="status">{t("Not completed yet", "Pas encore terminée")}</p>'
            f'{body}</article>'
        )

    def listening(activity):
        lesson = source_lesson(activity["source_lesson_id"])
        lines = dialogue_for(lesson)
        voices = site_audio.cast([str(line[0]) for line in lines], "listening" if activity["level"] == "A2" else activity["activity_id"])
        text = " ".join(str(line[1]) for line in lines)
        turns = e(json.dumps([[voices[str(line[0])], str(line[1])] for line in lines], ensure_ascii=False))
        transcript = "".join(f'<p><strong>{e(str(line[0]))}:</strong> {e(str(line[1]))}</p>' for line in lines)
        body = (f'<div class="studio-task"><p class="eyebrow">{t("First listen · no transcript", "Première écoute · sans transcription")}</p>'
                f'<p>{t("Listen once without reading. Then answer the detail question below.", "Écoute une première fois sans lire. Réponds ensuite à la question de détail ci-dessous.")}</p>'
                f'<button class="button button-primary" type="button" data-speak-text="{e(text)}" data-speak-turns="{turns}" data-speak-rate="0.88">{t("Play the dialogue", "Écouter le dialogue")} <span aria-hidden="true">▶</span></button>'
                f'{quiz_html(activity)}'
                f'<details class="studio-reveal"><summary>{t("Reveal the transcript", "Afficher la transcription")}</summary><div class="dialogue-box" lang="en">{transcript}</div></details>'
                f'<a class="text-link" href="{lesson_link(lesson)}">{t("Study the lesson behind this dialogue", "Étudier la leçon liée à ce dialogue")} →</a></div>'
                f'<p class="studio-disclosure">{t("Press the button again to stop.", "Appuie de nouveau sur le bouton pour arrêter.")}</p>')
        return card(activity, "01", "LISTENING", "Listening Studio", t("Train focused listening and confidence with a real lesson dialogue.", "Entraîne ton écoute ciblée et ta confiance avec un dialogue issu d’une leçon."), body, lesson)

    def pronunciation(activity):
        lesson = source_lesson(activity["source_lesson_id"])
        line = str(dialogue_for(lesson)[0][1])
        tips = "".join(f"<li>{e(str(point))}</li>" for point in ((lesson or {}).get("prononciation") or [])[:4])
        body = (f'<div class="studio-task"><p class="eyebrow">{t("Listen · mark · repeat", "Écoute · repère · répète")}</p>'
                f'<p class="pronunciation-line" lang="en">{e(line)}</p>'
                f'<div class="studio-button-row"><button class="button button-primary" type="button" data-speak-text="{e(line)}" data-speak-rate="0.82">{t("Slow model", "Modèle lent")}</button><button class="button button-outline" type="button" data-speak-text="{e(line)}" data-speak-rate="1">{t("Natural speed", "Vitesse naturelle")}</button></div>'
                f'<p>{t("Repeat three times: first for accuracy, then for rhythm, then without looking.", "Répète trois fois : d’abord pour la précision, ensuite pour le rythme, enfin sans regarder.")}</p>'
                f'<details><summary>{t("Pronunciation focus from the lesson", "Points de prononciation de la leçon")}</summary><ul class="studio-focus-list">{tips}</ul></details>'
                + checklist(activity, t("My self-check", "Mon auto-évaluation"), [t("I stressed the key content words.", "J’ai accentué les mots porteurs de sens."), t("I kept the sentence groups smooth.", "J’ai gardé un rythme fluide entre les groupes de mots."), t("I repeated without reading the model.", "J’ai répété sans lire le modèle.")])
                + f'<a class="text-link" href="{lesson_link(lesson)}">{t("Open the source lesson", "Ouvrir la leçon source")} →</a></div>'
                f'{completion_button(activity, "Mark pronunciation practice complete", "Terminer la pratique de prononciation")}'
                f'<p class="studio-completion-hint">{t("Complete all three checks to record this practice.", "Coche les trois critères pour valider cette pratique.")}</p>'
                f'<p class="studio-disclosure">{t("This is guided self-assessment. The browser does not score your voice or accent.", "Il s’agit d’une auto-évaluation guidée. Le navigateur ne note pas ta voix ni ton accent.")}</p>')
        return card(activity, "02", "PRONUNCIATION", "Pronunciation Lab", t("Move from hearing a model to producing a clearer, more controlled sentence.", "Passe de l’écoute d’un modèle à une production plus claire et mieux maîtrisée."), body, lesson)

    def reading(activity):
        lesson = source_lesson(activity["source_lesson_id"])
        passage = "".join(f'<p><strong>{e(str(line[0]))}:</strong> {e(str(line[1]))}</p>' for line in dialogue_for(lesson))
        body = (f'<div class="studio-task"><p class="eyebrow">{t("Read for meaning", "Lire pour comprendre")}</p><h4>{e((lesson or {}).get("titre", ""))}</h4><div class="reading-passage" lang="en">{passage}</div>'
                f'{quiz_html(activity)}'
                f'<a class="text-link" href="{lesson_link(lesson)}">{t("Explore the language in its lesson", "Approfondir la langue dans la leçon")} →</a></div>')
        return card(activity, "03", "READING", "Reading Room", t("Read a lesson dialogue carefully and locate a specific detail in context.", "Lis attentivement un dialogue de leçon et retrouve une information précise dans son contexte."), body, lesson)

    def writing(activity):
        lesson = source_lesson(activity["source_lesson_id"])
        field = "studio-writing" if activity["activity_id"] == "writing-a2-041-recent-experience" else "studio-writing-" + activity["level"].lower()
        lo, hi = activity["min_words"], activity["max_words"]
        body = (f'<div class="studio-task"><p class="eyebrow">{t("Writing brief", "Consigne d’écriture")}</p><h4>{e(t(activity["brief_en"], activity["brief_fr"]))}</h4>'
                f'<p>{e(t(activity["task_en"], activity["task_fr"]))}</p>'
                f'<label class="activity-label" for="{field}">{t("Your draft", "Ton brouillon")}</label><textarea id="{field}" class="activity-response" rows="7" maxlength="2400" placeholder="{e(activity["placeholder"])}" data-draft-field="{field}"></textarea>'
                f'<p class="studio-word-count" data-word-count="{field}" data-min-words="{lo}" data-max-words="{hi}" role="status" aria-live="polite">0 / {hi} {t("words", "mots")} · {t(f"target: {lo}–{hi}", f"objectif : {lo}–{hi}")}</p>'
                + checklist(activity, t("Before you finish", "Avant de terminer"), [t(en, fr) for en, fr in activity["checks"]])
                + f'<button class="button button-outline" type="button" data-writing-save="{field}">{t("Save draft on this device", "Enregistrer le brouillon sur cet appareil")}</button><p class="studio-feedback" data-writing-feedback="{field}" aria-live="polite"></p>'
                f'{completion_button(activity, "Mark writing task complete", "Terminer l’activité d’écriture")}'
                f'<p class="studio-completion-hint">{t(f"Save {'an' if str(lo)[0] == '8' else 'a'} {lo}–{hi}-word draft and complete every self-check to finish.", f"Enregistre un brouillon de {lo} à {hi} mots et coche chaque critère pour terminer.")}</p>'
                f'<a class="text-link" href="{lesson_link(lesson)}">{t("Review the lesson for this task", "Réviser la leçon utile pour cette tâche")} →</a></div>'
                f'<p class="studio-disclosure">{t("Your draft stays in this browser. It is not sent for automatic correction.", "Ton brouillon reste dans ce navigateur. Il n’est pas envoyé pour une correction automatique.")}</p>')
        return card(activity, "04", "WRITING", "Writing Workshop", t("Write for a real purpose, then review your draft with a clear rubric.", "Écris avec un objectif réel, puis relis ton texte à l’aide d’une grille claire."), body, lesson)

    def vocabulary(activity):
        lesson = source_lesson(activity["source_lesson_id"])
        words = [w for w in ((lesson or {}).get("mots") or []) if len(w) >= 3][:8]
        items = "".join(f'<details class="studio-vocab-item"><summary>{e(str(w[0]))}</summary><p lang="en">{e(str(w[1]))}</p><p>{e(str(w[2]))}</p></details>' for w in words)
        field = "studio-vocab-sentence" + ("" if activity["level"] == "B1" else "-" + activity["level"].lower())
        example = str(words[0][1]) if words else ""
        body = (f'<div class="studio-task"><p class="eyebrow">{t("Active recall", "Rappel actif")} · {len(words)} {t("items", "éléments")}</p><p>{t("Try to explain each expression before opening it. Read the example aloud and make a new sentence of your own.", "Essaie d’expliquer chaque expression avant de l’ouvrir. Lis l’exemple à voix haute et crée ta propre phrase.")}</p>{items}'
                f'<label class="activity-label" for="{field}">{t("Write one new sentence with a lesson expression", "Écris une nouvelle phrase avec une expression de la leçon")}</label><input id="{field}" class="activity-response" type="text" maxlength="240" data-vocab-sentence placeholder="{e(example)}">'
                + checklist(activity, t("Check your sentence", "Vérifie ta phrase"), [t("I used a lesson expression accurately and checked the meaning in context.", "J’ai utilisé correctement une expression de la leçon et vérifié son sens en contexte.")])
                + f'{completion_button(activity, "Mark vocabulary practice complete", "Terminer la pratique du vocabulaire")}'
                f'<p class="studio-completion-hint">{t("Write a sentence of at least four words to demonstrate the expression in context.", "Écris une phrase d’au moins quatre mots pour utiliser l’expression en contexte.")}</p>'
                f'<a class="text-link" href="{lesson_link(lesson)}">{t("Study the full lesson", "Étudier la leçon complète")} →</a></div>')
        return card(activity, "05", "VOCABULARY", "Vocabulary &amp; Expressions", t("Build useful vocabulary from the lesson corpus, not from a disconnected word list.", "Développe ton vocabulaire à partir des leçons, pas d’une liste de mots déconnectée."), body, lesson)

    def memory(activity):
        body = (f'<div class="studio-task"><p class="eyebrow">{t("Your review system", "Ton système de révision")}</p>'
                f'<ul class="studio-focus-list"><li>{t("Retrieve before revealing the answer.", "Retrouve la réponse avant de la révéler.")}</li><li>{t("Mark difficult words honestly.", "Signale honnêtement les mots difficiles.")}</li><li>{t("Mix levels and revisit related lessons.", "Mélange les niveaux et reviens aux leçons liées.")}</li></ul>'
                f'<a class="button button-primary" href="../review/">{t("Open the review cards", "Ouvrir les cartes de révision")} →</a>'
                f'{completion_button(activity, "I completed a review session", "J’ai terminé une séance de révision")}</div>')
        return card(activity, "06", "MEMORY &amp; REVIEW", "Memory &amp; Review", t("Turn lesson vocabulary into repeated retrieval. Your local review history helps bring difficult words back.", "Transforme le vocabulaire des leçons en rappels réguliers. Ton historique local aide à faire revenir les mots difficiles."), body, None)

    render = {"listening": listening, "pronunciation": pronunciation, "reading": reading, "writing": writing, "vocabulary": vocabulary, "memory": memory}
    order = {lv: i for i, lv in enumerate(("A1", "A2", "B1", "B2", "C1", "ALL"))}
    sets = "".join(
        f'<div class="studio-set" id="{studio}">' + "".join(render[studio](a) for a in sorted((a for a in ACTIVITIES if a["studio_id"] == studio), key=lambda a: order[a["level"]])) + '</div>'
        for studio in ("listening", "pronunciation", "reading", "writing", "vocabulary", "memory")
    )
    total = len(ACTIVITIES)
    levels = "".join(f'<button type="button" class="studio-level-button" data-studio-level="{lv}" aria-pressed="false">{lv}</button>' for lv in ("A1", "A2", "B1", "B2", "C1"))
    level_bar = (f'<div class="studio-level-bar" data-studio-levels hidden><span>{t("My level:", "Mon niveau :")}</span>{levels}'
                 f'<button type="button" class="studio-level-button" data-studio-level="all" aria-pressed="false">{t("All", "Tous")}</button></div>')

    body = (hero_page([t("Studios", "Studios")], t("Six ways to make English yours", "Six façons de t’approprier l’anglais"),
                      t("Practise deliberately. <em>Make every skill usable.</em>", "Entraîne-toi avec méthode. <em>Rends chaque compétence vivante.</em>"),
                      t("Six focused practice spaces grounded in the lesson library, with one activity per level from A1 to C1. Choose your level, do one short task, check your understanding, then return to the source lesson or the review cards.", "Six espaces d’entraînement ciblés, ancrés dans la bibliothèque de leçons, avec une activité par niveau de A1 à C1. Choisis ton niveau, fais une activité courte, vérifie ta compréhension, puis retourne à la leçon source ou aux cartes de révision."), 1)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("The practice studios", "Les studios d’entraînement")}</span><h2>{t("One skill at a time. A stronger English.", "Une compétence à la fois. Un anglais plus solide.")}</h2></div><p>{t(f"{total} activities: five levels for listening, pronunciation, reading, writing and vocabulary, plus the review cards. Each one is linked to a lesson of the site.", f"{total} activités : cinq niveaux pour l’écoute, la prononciation, la lecture, l’écriture et le vocabulaire, plus les cartes de révision. Chacune est reliée à une leçon du site.")}</p></div>'
            + f'{level_bar}<div class="studio-progress-overview" data-studio-overview><div><strong data-studio-progress-count>0 / {total}</strong><span>{t("activities completed", "activités terminées")}</span></div><progress max="{total}" value="0" data-studio-progress-bar aria-label="{t("Studio activities completed", "Activités Studio terminées")}"></progress><small data-studio-storage-status role="status">{t("Progress is saved only in this browser.", "La progression est enregistrée uniquement dans ce navigateur.")}</small></div><div class="grid-ws">{sets}</div>'
            + f'<div class="quote-panel" style="margin-top:48px"><div><span class="eyebrow">{t("A learning loop", "Une boucle d’apprentissage")}</span><h2>{t("Learn it. Practise it. Retrieve it. Use it.", "Apprendre. S’entraîner. Retrouver. Utiliser.")}</h2><p>{t("A studio activity should never be an isolated click: it should send you back to a lesson, prepare you for a real conversation or strengthen your next review.", "Une activité de studio ne doit jamais être un clic isolé : elle doit te ramener vers une leçon, te préparer à une vraie conversation ou renforcer ta prochaine révision.")}</p></div><a class="button button-primary" href="../path/">{t("Explore the A1–C1 path", "Explorer le parcours A1–C1")} →</a></div></div></section>')
    write("studios/index.html", page(f"{t('Practice Studios', 'Studios d’entraînement')} — {SITE}", body, 1, "studios/", "studios/"))

def build_fiches():
    """fiches/: the summary sheet of every lesson, by level, plus the evening and carousel sheets.
    The PDFs are copied once, into docs/fiches/ (the English pages link to the same files)."""
    root = "../" if LANG == "en" else ""
    if LANG == "fr":
        for items in FICHES.values():
            for f in items:
                write(f"fiches/{f['file']}", (ROOT / "fiches" / f["file"]).read_bytes())
        for pdf in sorted((ROOT / "fiches" / "lecons").glob("*.pdf")):
            write(f"fiches/lecons/{pdf.name}", pdf.read_bytes())
    by_id = {lid(n): n for n in NOTIONS}
    extra = ""
    for k in sorted(FICHES, reverse=True):
        n = by_id.get(k)
        for f in FICHES[k]:
            kind = t("Carousel", "Carrousel") if f.get("kind") == "carousel" else t("Summary sheet", "Fiche résumé")
            extra += (f'<article class="card fiche-card"><div class="card-top"><span class="lesson-code">{k.upper().replace("-", " · ")}</span><span class="tag">{kind}</span></div>'
                      f'<h3>{e(f[LANG])}</h3><p class="muted">PDF · {fiche_size(f)} {t("KB", "Ko")}{f" · {date_en(f["date"])}" if f.get("date") else ""}</p>'
                      f'<div class="card-bottom"><a class="button button-dark" href="../{root}fiches/{f["file"]}" download>{t("Download", "Télécharger")}</a>'
                      f'{f' <a class="text-link" href="../lessons/{k}/">{t("The full lesson", "La leçon complète")} →</a>' if n else ""}</div></article>')
    levels = ""
    for c in NIV:
        rows = "".join(
            f'<li><a href="../{root}fiches/lecons/{lid(n)}.pdf" download><span class="lesson-code">{c} · {n["n"]:03d}</span> {e(n["titre"])}</a> '
            f'<span class="muted">PDF · {round((ROOT / "fiches" / "lecons" / f"{lid(n)}.pdf").stat().st_size / 1024)} {t("KB", "Ko")}</span> · <a class="text-link" href="../lessons/{lid(n)}/">{t("lesson", "leçon")} →</a></li>'
            for n in NOTIONS if n["niveau"] == c and (ROOT / "fiches" / "lecons" / f"{lid(n)}.pdf").exists())
        if rows:
            levels += (f'<details class="fold" data-fold id="{c.lower()}"{" open" if c == "A1" else ""}><summary>{c} · {e(EN[c])} — {rows.count("<li>")} {t("sheets", "fiches")}</summary>'
                       f'<ul class="sheet-list">{rows}</ul></details>')
    body = (hero_page([t("Summary sheets", "Fiches résumé")], t("Light PDF · one page", "PDF léger · une page"), t("Summary sheets", "Fiches résumé"),
                      t("One page per lesson, to keep on your phone and read without a connection: the rule, the key points, the common mistakes and a short exercise with its answers. The video and the full lesson stay on the lesson page.",
                        "Une page par leçon, à garder sur ton téléphone et à relire sans connexion : la règle, l’essentiel, les erreurs fréquentes et un petit exercice avec ses réponses. Les fiches sont en anglais ; la vidéo et la leçon complète restent sur la page de la leçon."), 1)
            + f'<section class="section"><div class="container">'
            + (f'<div class="section-head"><div><span class="eyebrow">{t("Carousels and summary sheets", "Carrousels et fiches résumé")}</span><h2>{t("Seen on social media", "Vues sur les réseaux")}</h2></div></div><div class="grid-3">{extra}</div>' if extra else "")
            + f'<div class="section-head" style="margin-top:56px"><div><span class="eyebrow">{t("Every lesson", "Toutes les leçons")}</span><h2>{t("One sheet per lesson", "Une fiche par leçon")}</h2></div></div>{levels}</div></section>')
    write("fiches/index.html", page(f"{t('Summary sheets', 'Fiches résumé')} — {SITE}", body, 1, "fiches/", "",
                                    t("One-page PDF summary of every English lesson, from A1 to C1, light for any phone.", "Fiche résumé PDF d’une page pour chaque leçon d’anglais, de A1 à C1, légère pour tous les téléphones.")))


def build_review():
    cards = []
    for n in NOTIONS:
        for w, s, d in n["mots"]:
            say = word_say(w, s)
            card = {"en": w, "ex": s, "def": d, "n": n["n"], "lvl": n["niveau"], "l": lid(n), "url": f"../lessons/{lid(n)}/", "say": say}
            clips = site_audio.recorded(say)
            cards.append({**card, "a": clips} if clips else card)
    data = json.dumps(cards, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    opts = "".join(f'<option value="{l["code"]}">{l["code"]}</option>' for l in NIVEAUX)
    fig = lambda key, label: f'<div class="space-stat"><span class="space-num" data-fc-{key}>0</span><span class="space-label">{label}</span></div>'
    body = (hero_page([t("Review", "Réviser")], "Memory &amp; Review", t("Review a little, remember a lot.", "Réviser un peu, retenir beaucoup."),
                      t(f"The {len(cards)} words from the lessons, as cards to flip. A word you know comes back after 3 days, then 7, then 30. A word you miss comes back in the same session.",
                        f"Les {len(cards)} mots des leçons, en cartes à retourner. Un mot su revient après 3 jours, puis 7, puis 30. Un mot raté revient dans la même séance."), 1)
            + f'<section class="section"><div class="container"><div class="space-grid fc-figures">{fig("due", t("to review today", "à revoir aujourd’hui"))}{fig("new", t("new words", "mots nouveaux"))}{fig("learnt", t("words learnt", "mots acquis"))}</div>'
            + f'<div class="catalog-tools"><select class="filter-select" data-review-level aria-label="{t("Words to review", "Mots à réviser")}"><option value="all">{t("All levels", "Tous les niveaux")}</option><option value="done">{t("My finished lessons", "Mes leçons terminées")}</option>{opts}</select><select class="filter-select" data-review-dir aria-label="{t("Direction", "Sens")}"><option value="en">{t("Word → meaning", "Anglais → français")}</option><option value="def">{t("Meaning → word", "Français → anglais")}</option></select></div>'
            + f'<div data-fc-panel><div class="flashcard" data-ws="memory" data-flashcard tabindex="0" role="button" aria-label="{t("Flip the card", "Retourner la carte")}"><span class="fc-meta" data-fc-meta></span><p class="fc-front" data-fc-front></p><div class="fc-back" data-fc-back hidden></div></div>'
            + f'<div class="fc-actions"><button class="button button-outline" type="button" data-fc-speak data-speak-text="">▶ {t("Listen", "Écouter")}</button><button class="button button-outline" type="button" data-fc-flip>{t("Flip", "Retourner")}</button><button class="button button-outline" type="button" data-fc-again>{t("Again", "À revoir")}</button><button class="button button-primary" type="button" data-fc-know>{t("I know it", "Je sais")}</button></div><p class="muted" data-fc-score role="status"></p></div>'
            + f'<div class="fc-end" data-fc-end hidden><p data-fc-endtext role="status"></p><button class="button button-primary" type="button" data-fc-more>{t("Learn 10 more words", "Apprendre 10 mots de plus")}</button></div>'
            + f'<p class="muted"><small>{t("Ten new words a day are suggested. Your cards are saved in this browser.", "Dix mots nouveaux par jour sont proposés. Tes cartes sont enregistrées dans ce navigateur.")}</small></p></div></section>'
            + f'<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">{t("Go further", "Aller plus loin")}</span><h2>{t("Reliable tools.", "Des outils fiables.")}</h2></div><p>{t("To go beyond the lessons without spending money.", "Pour aller au-delà des leçons sans dépenser d’argent.")}</p></div><div class="grid-3">'
            + f'<article class="card"><div class="card-top"><span class="icon-tile">◎</span><span class="tag">{t("Level", "Niveau")}</span></div><h3>{t("Test your level", "Tester son niveau")}</h3><p>{t("The EF SET test places you from A1 to C2 in about fifty minutes.", "Le test EF SET te situe de A1 à C2 en une cinquantaine de minutes.")}</p><a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">efset.org ↗</a></article>'
            + f'<article class="card" data-ws="pronunciation"><div class="card-top"><span class="icon-tile">🔊</span><span class="tag">{t("Pronunciation", "Prononciation")}</span></div><h3>{t("Hear a word", "Écouter un mot")}</h3><p>{t("The Cambridge Dictionary gives the British and American audio for every word.", "Le Cambridge Dictionary donne l’audio britannique et américain de chaque mot.")}</p><a class="text-link" href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">dictionary.cambridge.org ↗</a></article>'
            + f'<article class="card" data-ws="memory"><div class="card-top"><span class="icon-tile">↻</span><span class="tag">{t("Memory", "Mémoire")}</span></div><h3>{t("Anki cards", "Cartes Anki")}</h3><p>{t("Use the review cards on this site. No weekly Anki or Quizlet email is currently distributed.", "Utilise les cartes de révision du site. Aucun e-mail hebdomadaire Anki ou Quizlet n’est actuellement distribué.")}</p><a class="text-link" href="https://apps.ankiweb.net/" target="_blank" rel="noopener">apps.ankiweb.net ↗</a></article></div></div></section>'
            + f'<script>window.REVIEW_CARDS={data};</script>')
    write("review/index.html", page(f"{t('Review', 'Réviser')} — {SITE}", body, 1, "review/", "review/"))


def news_card(it):
    lang_note = " (in French)" if LANG == "en" and (it.get("lang") == "fr" or it.get("todo_en")) else ""
    learning_keys = ("resume", "pourquoi", "niveau", "vocabulaire", "questions", "question_discussion")
    has_learning = all(it.get(k) for k in learning_keys)
    learning = ""
    if has_learning:
        vocab = "".join(f'<li><strong>{e(word)}</strong> — {e(meaning)}</li>' for word, meaning in it["vocabulaire"])
        questions = "".join(f"<li>{e(q)}</li>" for q in it["questions"])
        learning = (f'<details class="news-learning"><summary>{t("Open the learning notes", "Ouvrir la fiche pédagogique")} · {e(it["niveau"])}</summary>'
                    f'<h4>{t("Levelled summary", "Résumé adapté au niveau")}</h4><p>{e(it["resume"])}</p>'
                    f'<h4>{t("Key vocabulary", "Vocabulaire essentiel")}</h4><ul>{vocab}</ul>'
                    f'<h4>{t("Comprehension", "Compréhension")}</h4><ol>{questions}</ol>'
                    f'<h4>{t("Discussion", "Discussion")}</h4><p>{e(it["question_discussion"])}</p></details>')
    else:
        learning = ""
    return (f'<article class="card news-card" data-ws="reading" data-pays="{it["pays"]}"><div class="card-top"><span class="tag">{e(PAYS[it["pays"]])}</span><span class="muted"><small>{date_en(it["date"])}</small></span></div>'
            f'<h3{" lang=fr" if LANG == "en" and it.get("todo_en") else ""}>{e(it["titre"])}</h3>'
            + (f'<p>{e(it["resume"])}</p>' if it.get("resume") else "")
            + (f'<p class="muted"><strong>{t("Why it matters:", "Pourquoi c’est important :")}</strong> {e(it["pourquoi"])}</p>' if it.get("pourquoi") else "")
            + learning
            + f'<a class="text-link" href="{e(it["url"])}" target="_blank" rel="noopener">{t("Read the source: ", "Lire la source : ")}{e(news_source(it["source"]))}{lang_note} ↗</a></article>')


def build_news():
    items = sorted(NEWS, key=lambda x: x["date"], reverse=True)
    for it in items:
        assert it["pays"] in PAYS and it["url"].startswith("https://"), it
        learning_keys = ("resume", "pourquoi", "niveau", "vocabulaire", "questions", "question_discussion")
        if any(it.get(key) for key in ("niveau", "vocabulaire", "questions", "question_discussion")):
            assert all(it.get(key) for key in learning_keys), f"Incomplete news learning card: {it.get('titre', 'untitled')}"
    tabs = f'<button class="tab" type="button" role="tab" data-tab="all" aria-selected="true">{t("All", "Tout")}</button>' + "".join(f'<button class="tab" type="button" role="tab" data-tab="{k}" aria-selected="false">{e(v)}</button>' for k, v in PAYS.items())
    days = sorted({it["date"] for it in items}, reverse=True)
    note = (f'<p class="muted" style="margin-top:22px"><small>{t("Headlines are short summaries; details, figures and context are in the source article. You choose the region yourself: there is no geolocation.", "Les titres sont de courts résumés ; détails, chiffres et contexte sont dans l’article source. Tu choisis toi-même la région : aucune géolocalisation.")}</small></p>')

    def archive(depth):
        """Links to every day, folded by month (the current month is open)."""
        months = {}
        for d in days:
            months.setdefault(d[:7], []).append(d)
        out = ""
        for k, (m, ds) in enumerate(months.items()):
            y, mm = m.split("-")
            links = " · ".join(f'<a class="text-link" href="{"../" * (depth - 1)}{d}/">{date_en(d)}</a>' for d in ds)
            out += f'<details class="soon-list"{" open" if k == 0 else ""}><summary>{(MOIS if LANG == "fr" else MONTHS)[int(mm) - 1].capitalize()} {y} · {plural(len(ds), "day", "jour")}</summary><p>{links}</p></details>'
        return f'<h2>{t("All the days", "Tous les jours")}</h2>{out}'

    def section(cards, depth):
        return (f'<section class="section"><div class="container"><div class="tabs" role="tablist" aria-label="{t("Choose a region", "Choisir une région")}">{tabs}</div><p class="empty-state" data-news-empty hidden>{t("No recent news for this country. Older news is in the days below.", "Pas d’actualité récente pour ce pays. Les plus anciennes sont dans les jours ci-dessous.")}</p>{cards}{note}{archive(depth)}</div></section>')

    # The page keeps the last seven days, one fold per day, plus the latest five stories of every country.
    recent = days[:7]
    shown = [it for it in items if it["date"] in recent]
    older = [it for k in PAYS for it in [x for x in items if x["pays"] == k][:5] if it["date"] not in recent]
    latest = "".join(f'<details class="news-day" data-news-day{" open" if k == 0 else ""}><summary>{date_en(d)} <span class="muted">· {plural(sum(1 for x in shown if x["date"] == d), "story", "actualité") if LANG == "fr" or sum(1 for x in shown if x["date"] == d) == 1 else str(sum(1 for x in shown if x["date"] == d)) + " stories"}</span></summary><div class="grid-2">{"".join(news_card(x) for x in shown if x["date"] == d)}</div></details>' for k, d in enumerate(recent))
    if older:
        latest += f'<div class="news-day" data-news-older hidden><h2>{t("Earlier", "Plus tôt")}</h2><div class="grid-2">{"".join(news_card(x) for x in sorted(older, key=lambda x: x["date"], reverse=True))}</div></div>'
    body = (hero_page([t("News", "Actualités")], t("The world, in context", "Le monde, en contexte"), t("The world, and your country.", "Le monde, et ton pays."),
                      t("Important stories from the newsletter, each dated and linked to its source. Choose a tab: “World” for international news, or your country. Your choice is remembered on this device.",
                        "Les grandes actualités de la newsletter, chacune datée et reliée à sa source. Choisis un onglet : « Monde » pour l’international, ou ton pays. Ton choix est retenu sur cet appareil."), 1)
            + section(latest, 1))
    write("news/index.html", page(f"{t('World and country news', 'Actualités du monde et par pays')} — {SITE}", body, 1, "news/", "news/"))
    for d in days:
        sel = [it for it in items if it["date"] == d]
        body = (f'<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../../index.html">{t("Home", "Accueil")}</a> / <a href="../index.html">{t("News", "Actualités")}</a> / {date_en(d)}</div>'
                f'<span class="eyebrow">{t("News of the day", "Les actualités du jour")}</span><h1>{date_en(d)}</h1><p>{t("The stories of this edition, each linked to its source.", "Les actualités de cette édition, chacune reliée à sa source.")}</p></div></section>'
                + section(f'<div class="grid-2">{"".join(news_card(it) for it in sel)}</div>', 2))
        write(f"news/{d}/index.html", page(f"{t('News', 'Actualités')} · {date_en(d)} — {SITE}", body, 2, f"news/{d}/", "news/"))


def build_about():
    body = (hero_page([t("About", "À propos")], t("The project", "Le projet"), t("A library, not an inbox.", "Une bibliothèque, pas une boîte mail."),
                      t("The English lessons of the “Grandir chaque jour” newsletter were getting lost in emails. Here, every lesson has its own page, always available; the email keeps the exercises, the answers and the reminders.",
                        "Les leçons d’anglais de la newsletter « Grandir chaque jour » se perdaient dans les e-mails. Ici, chaque leçon a sa page, toujours disponible ; l’e-mail garde les exercices, les corrigés et les rappels."), 1)
            + '<section class="section"><div class="container"><div class="pillars pillars-4">'
            + f'<div class="pillar"><span class="pillar-number">01</span><h2>{t("A guided path", "Un parcours guidé")}</h2><p>{t("The content follows the Common European Framework of Reference (CEFR), from A1 to C1, and keeps the numbers of the lessons already sent.", "Le contenu suit le Cadre européen commun de référence (CECRL), de A1 à C1, et garde les numéros des leçons déjà envoyées.")}</p></div>'
            + f'<div class="pillar"><span class="pillar-number">02</span><h2>{t("Your language, your choice", "Ta langue, ton choix")}</h2><p>{t("This English version explains everything in English. The French version (FR button) explains the same lessons in French.", "Les explications sont en français, les exemples en anglais. Le bouton EN donne la version entièrement en anglais, pour l’immersion totale.")}</p></div>'
            + f'<div class="pillar"><span class="pillar-number">03</span><h2>{t("Remember for the long term", "Retenir sur la durée")}</h2><p>{t("The review cards come back after 3, 7, 30 then 90 days: that is how a word stays in your memory.", "Les cartes de révision reviennent après 3, 7, 30 puis 90 jours : c’est ainsi qu’un mot reste en mémoire.")}</p></div>'
            + f'<div class="pillar"><span class="pillar-number">04</span><h2>{t("A video for every lesson", "Une vidéo par leçon")}</h2><p>{t("Each lesson gets its own video in English, one a day in order, from A1 upwards, with its Shorts to practise in a few seconds.", "Chaque leçon a sa vidéo en anglais, une par jour dans l’ordre à partir de l’A1, avec ses Shorts pour s’entraîner en quelques secondes.")}</p></div>'
            + f'</div><div class="narrow lesson-content" style="margin-top:56px"><h2>{t("Our commitments", "Nos engagements")}</h2><ul>'
            + f'<li><strong>{t("Accuracy.", "Exactitude.")}</strong> {t("Every word links to the Cambridge Dictionary; every news item links to its original article.", "Chaque mot renvoie au Cambridge Dictionary ; chaque actualité renvoie à son article d’origine.")}</li>'
            + f'<li><strong>{t("Transparency.", "Transparence.")}</strong> {t("The content is written with the help of Claude (AI) and reviewed. Found a mistake? Reply to the newsletter and it will be corrected.", "Le contenu est rédigé avec l’aide de Claude (IA) et relu. Une erreur ? Réponds à la newsletter et elle sera corrigée.")}</li>'
            + f'<li><strong>{t("Privacy.", "Confidentialité.")}</strong> {t("No advertising cookies, no tracking. Your theme, your news tab and your progress are saved in your own browser. An account is optional: it only keeps your email address and the list of activities you have completed, so you can find them on another device (see “My account”).", "Aucun cookie publicitaire, aucun pistage. Ton thème, ton onglet d’actualités et ta progression sont enregistrés dans ton propre navigateur. Le compte est facultatif : il ne garde que ton adresse e-mail et la liste des activités terminées, pour les retrouver sur un autre appareil (voir « Mon compte »).")}</li>'

            + f'<li><strong>{t("For every phone.", "Pour tous les téléphones.")}</strong> {t("Learning should never depend on a big data plan. The written lessons are light; a video only loads when you press play; the one-page PDF summaries can be read without a connection.", "Apprendre ne doit jamais dépendre d’un gros forfait. Les leçons écrites sont légères ; une vidéo ne se charge que quand tu appuies dessus ; les fiches résumé PDF d’une page se relisent sans connexion.")} <a class="text-link" href="../fiches/">{t("Summary sheets", "Fiches résumé")} →</a></li></ul>'
            + f'<h2>{t("Follow the lessons", "Suivre les leçons")}</h2><p>{t("A new lesson every day on", "Une nouvelle leçon chaque jour sur")} <a class="text-link" href="{CHANNEL}" target="_blank" rel="noopener">YouTube ↗</a>, '
            + f'{t("with its Shorts on YouTube Shorts,", "avec ses Shorts sur YouTube Shorts,")} {socials_inline()}. {t("The newsletter “Grandir chaque jour” (in French) brings a little English to your inbox.", "La newsletter « Grandir chaque jour » apporte un peu d’anglais dans ta boîte mail.")}'
            + (f' <a class="text-link" href="{e(NEWSLETTER_FORM)}" target="_blank" rel="noopener">{t("Sign up", "S’inscrire")} ↗</a>' if NEWSLETTER_FORM else "") + '</p></div></div></section>')
    write("about/index.html", page(f"{t('About', 'À propos')} — {SITE}", body, 1, "about/", "about/"))


def build_account():
    """Sign-in page (Supabase magic link). Progress itself is shown in My space (space/)."""
    body = (hero_page([t("Sign in", "Connexion")], t("Your account", "Ton compte"), t("Keep your progress on every device.", "Garde ta progression sur tous tes appareils."),
                      t("No password: you receive a sign-in code by email.", "Sans mot de passe : tu reçois un code de connexion par e-mail."), 1)
            + '<section class="section section-tight" id="connexion"><div class="container"><div class="narrow lesson-content account" data-account>'
            + f'<h2>{t("Sign in to keep your progress", "Connecte-toi pour garder ta progression")}</h2>'
            + f'<div class="account-warning" data-account-warning role="note"><strong>⚠ {t("Your progress is only saved on this device.", "Ta progression n’est enregistrée que sur cet appareil.")}</strong> '
            + f'{t("If you clear your browser, change phone or use another computer, it is lost. Sign in (no password) to save it and find it on all your devices.", "Si tu vides ton navigateur, changes de téléphone ou utilises un autre ordinateur, elle est perdue. Connecte-toi (sans mot de passe) pour la sauvegarder et la retrouver sur tous tes appareils.")}</div>'
            + f'<p class="account-status" data-account-status role="status" aria-live="polite">{t("This page needs JavaScript to sign in.", "Cette page a besoin de JavaScript pour se connecter.")}</p>'
            + f'<form class="account-form" data-account-form hidden><label for="account-email">{t("Your email address", "Ton adresse e-mail")}</label>'
            + f'<input id="account-email" type="email" autocomplete="email" required placeholder="{t("you@example.com", "toi@exemple.com")}">'
            + f'<button class="button button-primary" type="submit">{t("Send me a sign-in code", "Recevoir un code de connexion")}</button>'
            + f'<p class="account-hint">{t("No password: we email you a code to type here.", "Pas de mot de passe : tu reçois par e-mail un code à taper ici.")}</p></form>'
            + f'<form class="account-form" data-account-code hidden><label for="account-code">{t("Code sent to", "Code envoyé à")} <strong data-account-sent></strong></label>'
            + f'<input id="account-code" type="text" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]{{6,12}}" maxlength="12" required>'
            + f'<button class="button button-primary" type="submit">{t("Sign in", "Se connecter")}</button>'
            + f'<p class="account-hint">{t("You can read the email on another device: type the code here and do not open the link, which only signs in the device that opens it.", "Tu peux lire l’e-mail sur un autre appareil : tape le code ici, sans ouvrir le lien, qui ne connecte que l’appareil où il s’ouvre.")}</p>'
            + f'<p><button class="button" type="button" data-account-again>{t("Send a new code or change the address", "Recevoir un nouveau code ou changer d’adresse")}</button></p></form>'
            + f'<div class="account-signed" data-account-signed hidden><p>{t("Signed in as", "Connecté·e avec")} <strong data-account-email></strong></p>'
            + f'<p><a class="button button-primary" href="../space/">{t("See my progress →", "Voir mes progrès →")}</a></p>'
            + f'<p><button class="button button-primary" type="button" data-account-sync>{t("Sync now", "Synchroniser maintenant")}</button> '
            + f'<button class="button" type="button" data-account-signout>{t("Sign out", "Se déconnecter")}</button></p>'
            + f'<p><button class="button" type="button" data-account-delete>{t("Delete my account", "Supprimer mon compte")}</button></p>'
            + f'<div class="account-warning" data-account-delete-sure hidden><p>{t("Delete your account and the progress saved on it? This cannot be undone.", "Supprimer ton compte et la progression qui y est enregistrée ? C’est définitif.")}</p>'
            + f'<p><button class="button" type="button" data-account-delete-no>{t("Cancel", "Annuler")}</button> <button class="button button-primary" type="button" data-account-delete-yes>{t("Yes, delete", "Oui, supprimer")}</button></p></div></div>'
            + f'<details class="account-more"><summary>{t("What is synced, privacy", "Ce qui est synchronisé, confidentialité")}</summary><h3>{t("What is synced", "Ce qui est synchronisé")}</h3><ul>'
            + f'<li>{t("Lessons you marked as finished.", "Les leçons marquées comme terminées.")}</li>'
            + f'<li>{t("Completed Practice Studio activities.", "Les activités terminées des Ateliers.")}</li>'
            + f'<li>{t("Completed Speak English units.", "Les unités terminées de Speak English.")}</li></ul>'
            + f'<p>{t("Your notes, writing drafts and review scores stay in this browser only: they are never sent to the account.", "Tes notes, brouillons d’écriture et scores de révision restent uniquement dans ce navigateur : ils ne sont jamais envoyés sur le compte.")}</p>'
            + '</details>'
            + f'<h3 id="privacy">{t("Privacy and account deletion", "Confidentialité et suppression du compte")}</h3><ul>'
            + f'<li>{t("Stored: your email address (to send the sign-in code) and, for each finished item, its identifier and the date. Nothing else: no name, no profile, no tracking.", "Stocké : ton adresse e-mail (pour envoyer le code de connexion) et, pour chaque élément terminé, son identifiant et la date. Rien d’autre : ni nom, ni profil, ni pistage.")}</li>'
            + f'<li>{t("Hosted by Supabase. Each learner can only read and change their own progress (row-level security).", "Hébergé par Supabase. Chaque apprenant ne peut lire et modifier que sa propre progression (sécurité par ligne).")}</li>'
            + f'<li>{t("Never shared, never sold, never used for advertising.", "Jamais partagé, jamais vendu, jamais utilisé pour de la publicité.")}</li>'
            + f'<li>{t("How long: your data is kept as long as your account exists. You can delete it yourself at any time from this page: the account and its progress are erased at once. By email, it takes up to 30 days.", "Durée de conservation : tes données sont gardées tant que ton compte existe. Tu peux le supprimer toi-même à tout moment depuis cette page : le compte et sa progression sont effacés aussitôt. Par e-mail, il faut compter 30 jours au plus.")}</li></ul>'
            + f'<h3>{t("Counting in the installed app", "Comptage dans l’application installée")}</h3><p>{t("Only if you say yes at the first launch, the app adds 1 to a daily total when it is installed, then if you come back after 1, 7 and 30 days. The dates stay on your phone. The total contains no name, no identifier and no address, and serves only to know whether the app is useful. As with any request on the internet, our host Supabase sees your IP address in its technical logs; we do not use it to count.", "Seulement si tu dis oui au premier lancement, l’application ajoute 1 à un total par jour quand elle est installée, puis si tu reviens après 1, 7 et 30 jours. Les dates restent sur ton téléphone. Le total ne contient ni nom, ni identifiant, ni adresse, et sert seulement à savoir si l’application est utile. Comme pour toute requête sur internet, notre hébergeur Supabase voit ton adresse IP dans ses journaux techniques ; nous ne l’utilisons pas pour compter.")}</p>'
            + f'<div data-app-count hidden><p><strong data-app-count-state role="status"></strong></p><p><button class="button button-outline" type="button"></button></p></div>'
            + f'<div class="account-delete"><p><strong>{t("Delete your account", "Supprimer ton compte")}</strong><br>{t("Sign in above, then press “Delete my account”. You can also send an email from the address you use to sign in. No justification needed; you will get a confirmation once it is done.", "Connecte-toi plus haut, puis touche « Supprimer mon compte ». Tu peux aussi envoyer un e-mail depuis l’adresse avec laquelle tu te connectes. Aucune justification n’est demandée ; tu reçois une confirmation une fois la suppression faite.")}</p>'
            + f'<p><a class="button button-outline" href="mailto:{CONTACT}?subject={quote(t("Delete my account", "Supprimer mon compte"))}">{t("Ask for deletion by email", "Demander la suppression par e-mail")}</a></p>'
            + f'<p class="muted">{t("Contact:", "Contact :")} <a href="mailto:{CONTACT}">{CONTACT}</a>. {t("To erase what is stored on this device only, clear this site’s data in your browser settings.", "Pour effacer ce qui est stocké sur cet appareil seulement, supprime les données de ce site dans les réglages de ton navigateur.")}</p></div>'
            + '</div></div></section>')
    write("account/index.html", page(f"{t('Sign in', 'Connexion')} — {SITE}", body, 1, "account/", "",
                                     t("Sign in, with no password, to keep your learning progress on every device.", "Connecte-toi, sans mot de passe, pour garder ta progression sur tous tes appareils.")))


def build_privacy():
    """privacy/: the privacy policy of the site and of the app; its address is given to Google Play and the App Store."""
    L = lambda *items: "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"
    body = (hero_page([t("Privacy", "Confidentialité")], t("Privacy policy", "Politique de confidentialité"), t("Your data stays yours.", "Tes données restent à toi."),
                      t("For the website and the JG’s Learning English app. Last updated: 1 January 2027.", "Pour le site et l’application JG’s Learning English. Dernière mise à jour : 1er janvier 2027."), 1)
            + '<section class="section section-tight"><div class="container"><div class="narrow lesson-content">'
            + f'<h2>{t("In short", "En bref")}</h2><p>{t("You can use everything without an account. There is no advertising and no tracking, and nothing is sold or shared.", "Tu peux tout utiliser sans compte. Il n’y a ni publicité ni pistage, et rien n’est vendu ni partagé.")}</p>'
            + f'<h2>{t("What stays on your device", "Ce qui reste sur ton appareil")}</h2>'
            + L(t("Your progress, review cards, notes, writing drafts and settings.", "Ta progression, tes cartes de révision, tes notes, tes brouillons et tes réglages."),
                t("In the app, your voice recordings: they stay on the phone, are sent nowhere and are erased when you leave the screen.", "Dans l’application, tes enregistrements de voix : ils restent sur le téléphone, ne sont envoyés nulle part et sont effacés quand tu quittes l’écran."),
                t("In the app, the time of your daily reminder: your phone shows it by itself.", "Dans l’application, l’heure de ton rappel quotidien : ton téléphone l’affiche tout seul."))
            + f'<h2>{t("If you create an account", "Si tu crées un compte")}</h2><p>{t("We keep your email address, to send you the sign-in code, and the list of lessons and activities you have finished, with their dates, so that you find them on your other devices. They are kept until you delete your account.", "Nous gardons ton adresse e-mail, pour t’envoyer le code de connexion, et la liste des leçons et activités terminées, avec leurs dates, pour que tu les retrouves sur tes autres appareils. Elles sont gardées jusqu’à la suppression de ton compte.")}</p>'
            + f'<p>{t("To delete it, sign in, then press “Delete my account” on the", "Pour le supprimer, connecte-toi, puis touche « Supprimer mon compte » sur la")} <a href="../account/">{t("Sign in page", "page Connexion")}</a>{t(": the account and its progress are erased at once. You can also write to us.", " : le compte et sa progression sont effacés aussitôt. Tu peux aussi nous écrire.")}</p>'
            + f'<h2>{t("If you agree to be counted", "Si tu acceptes d’être compté·e")}</h2><p>{t("Only in the version installed from the site, and after a yes at the first launch: it adds 1 to a daily total when it is installed, then if you come back after 1, 7 and 30 days. The Google Play app counts nothing. The total contains no name and no identifier. You can change your mind on the Sign in page.", "Seulement dans la version installée depuis le site, et après un oui au premier lancement : elle ajoute 1 à un total par jour quand elle est installée, puis si tu reviens après 1, 7 et 30 jours. L’application Google Play ne compte rien. Le total ne contient ni nom ni identifiant. Tu peux changer d’avis sur la page Connexion.")}</p>'
            + f'<h2>{t("Who else is involved", "Qui d’autre intervient")}</h2>'
            + L(t("Supabase hosts the accounts and the totals, in the European Union.", "Supabase héberge les comptes et les totaux, dans l’Union européenne."),
                t("Cloudflare and GitHub deliver the pages and the sounds; YouTube plays the videos when you start one; the website loads its fonts from Google. Like any internet service, they see your IP address.", "Cloudflare et GitHub livrent les pages et les sons ; YouTube lit les vidéos quand tu en lances une ; le site charge ses polices chez Google. Comme tout service internet, ils voient ton adresse IP."))
            + f'<h2>{t("Your rights", "Tes droits")}</h2><p>{t("You can ask to see, correct or erase your data, or object to its use, by writing to", "Tu peux demander à voir, corriger ou effacer tes données, ou t’opposer à leur usage, en écrivant à")} <a href="mailto:{CONTACT}">{CONTACT}</a>. {t("You can also complain to your country’s data protection authority.", "Tu peux aussi t’adresser à l’autorité de protection des données de ton pays.")}</p>'
            + '</div></div></section>')
    write("privacy/index.html", page(f"{t('Privacy policy', 'Politique de confidentialité')} — {SITE}", body, 1, "privacy/", "",
                                     t("What the site and the app keep, where, for how long, and how to delete it.", "Ce que le site et l’application gardent, où, combien de temps, et comment le supprimer.")))


def build_space():
    """My space: progress dashboard read from this browser (synced by account.js when signed in)."""
    n_studio = len(re.findall(r'data-activity-id="', (OUT / "studios/index.html").read_text(encoding="utf-8")))
    n_speak = len(re.findall(r'data-complete-unit="', (OUT / "speak/index.html").read_text(encoding="utf-8")))
    titles = {lid(n): [f"{lid(n)[:2].upper()} · {n['n']:03d}", n["titre"], lid(n)[:2].upper()] for n in NOTIONS}
    levels = []
    for code in ("A1", "A2", "B1", "B2", "C1"):
        total = sum(1 for v in titles.values() if v[2] == code)
        if total:
            levels.append(f'<div class="space-level" data-space-level="{code}"><div class="space-level-head"><strong>{code}</strong><span><span data-space-level-done>0</span> / {total}</span></div>'
                          f'<div class="space-bar" role="progressbar" aria-label="{code}" aria-valuemin="0" aria-valuemax="{total}" aria-valuenow="0"><span data-space-level-bar style="width:0%"></span></div></div>')
    stat = lambda key, label, total=None: (f'<div class="space-stat"><span class="space-num" data-space="{key}">0</span>'
                                          + (f'<span class="space-total"> / {total}</span>' if total else '') + f'<span class="space-label">{label}</span></div>')
    body = (hero_page([t("My space", "Mon espace")], t("Your progress", "Ta progression"), t("See how far you’ve come. Choose what’s next.", "Vois tes progrès. Choisis la suite."),
                      t("Everything you have finished, level by level, and where to go next.", "Tout ce que tu as terminé, niveau par niveau, et où aller ensuite."), 1)
            + '<section class="section"><div class="container"><div data-space-dashboard>'
            + f'<p class="space-auth" data-space-auth hidden></p>'
            + f'<div class="space-continue"><div class="space-resume"><h2>{t("Pick up where you left off", "Reprendre")}</h2><p data-space-resume>{t("You haven’t opened a lesson on this device yet.", "Aucune leçon n’a encore été ouverte sur cet appareil.")}</p></div>'
            + f'<div class="space-resume"><h2>{t("Next lesson", "Prochaine leçon")}</h2><p data-space-next><a class="button button-outline" href="../lessons/a1-001/">{t("Start with A1 · 001 →", "Commencer par A1 · 001 →")}</a></p></div></div>'
            + f'<h2>{t("Your activity", "Ton activité")}</h2><div class="space-grid">'
            + stat("lessons", t("lessons finished", "leçons terminées"), len(NOTIONS))
            + stat("studios", t("Practice Studio activities", "activités des Ateliers"), n_studio)
            + stat("speak", t("Speak English units", "unités Speak English"), n_speak)
            + stat("exercises", t("exercise answers right", "réponses justes aux exercices"))
            + stat("review", t("words learnt with the cards", "mots acquis avec les cartes"))
            + stat("review-hard", t("words to review today", "mots à revoir aujourd’hui"))
            + stat("drafts", t("writing drafts saved", "brouillons d’écriture"))
            + '</div>'
            + f'<h2>{t("Progress by level", "Progression par niveau")}</h2><div class="space-levels">{"".join(levels)}</div>'
            + f'<h2>{t("Lessons you have finished", "Leçons terminées")}</h2><ol class="space-done" data-space-done></ol>'
            + f'<p class="muted" data-space-done-empty>{t("None yet. Press “I’ve finished this lesson” at the end of a lesson.", "Aucune pour l’instant. Clique sur « J’ai terminé cette leçon » à la fin d’une leçon.")}</p>'
            + f'<h2>{t("A useful next step", "Une prochaine étape utile")}</h2><p class="space-next">'
            + f'<a class="button button-outline" href="../path/">{t("Explore the path", "Explorer le parcours")}</a> <a class="button button-outline" href="../studios/">{t("Open the Studios", "Ouvrir les Ateliers")}</a> '
            + f'<a class="button button-outline" href="../speak/">{t("Practise speaking", "Pratiquer l’oral")}</a> <a class="button button-outline" href="../review/">{t("Review words", "Réviser des mots")}</a></p>'
            + '</div>'
            + f'<script>window.SPACE_LESSONS={json.dumps(titles, ensure_ascii=False)};</script>'
            + '</div></section>')
    write("space/index.html", page(f"{t('My space', 'Mon espace')} — {SITE}", body, 1, "space/", "space/",
                                   t("Your learning progress: lessons finished by level, Studios, Speak units and what to do next.", "Ta progression : leçons terminées par niveau, Ateliers, unités Speak et prochaine étape.")))


def app_today():
    """First block of the home page inside the installed app (hidden on the site; filled by tools/app/app.js)."""
    return (f'<section class="app-today" data-app-today hidden><div class="container"><span class="eyebrow">{t("Today", "Aujourd’hui")}</span><h2>{t("Ready for some English?", "Un peu d’anglais ?")}</h2><div class="app-today-grid">'
            f'<a class="is-main" href="lessons/a1-001/" data-app-lesson><strong>{t("Start with A1 · 001", "Commencer par A1 · 001")}</strong><span>{t("Your lesson, its exercises and its words to hear", "Ta leçon, ses exercices et ses mots à écouter")}</span></a>'
            f'<a href="review/" data-app-words><strong>{t("Review words", "Réviser des mots")}</strong><span>{t("A few cards, a few minutes", "Quelques cartes, quelques minutes")}</span></a>'
            f'<a href="speak/"><strong>{t("Speak", "Parler")}</strong><span>{t("One topic, said out loud", "Un sujet, à voix haute")}</span></a></div></div></section>')


def install_band():
    """Home page invitation (hidden inside the app). The button opens the phone's install window when there is one, else the steps."""
    img = t("../", "") + "assets/img/app-192.png"
    return (f'<section class="section-tight install-band"><div class="container"><div class="quote-panel"><img src="{img}" width="96" height="96" loading="lazy" alt="">'
            f'<div><span class="eyebrow">{t("On your phone", "Sur ton téléphone")}</span><h2>{t("Keep your English within reach.", "Garde ton anglais à portée de main.")}</h2>'
            f'<p>{t("Put the site on your home screen, with its own icon. Lessons you have already opened can be read again without a connection.", "Mets le site sur ton écran d’accueil, avec son icône. Les leçons déjà ouvertes se relisent sans connexion.")}</p></div>'
            f'<a class="button button-primary" href="app/" data-install>{t("Install the app", "Installer l’application")}</a></div></div></section>')


def build_app():
    """app/: how to install, per device. offline/: shown by the service worker when a page is not saved on the phone."""
    shared = t("../../", "../")
    step = lambda items: "<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"
    ios = step([t("Open this page in <strong>Safari</strong>.", "Ouvre cette page dans <strong>Safari</strong>."),
                t("Tap the <strong>three dots</strong> next to the address, then <strong>Share</strong>. On an older iPhone, tap the Share button (a square with an arrow pointing up) at the bottom of the screen.",
                  "Touche les <strong>trois points</strong> à côté de l’adresse, puis <strong>Partager</strong>. Sur un iPhone plus ancien, touche le bouton Partager (un carré avec une flèche vers le haut) en bas de l’écran."),
                t("Scroll down and tap <strong>Add to Home Screen</strong>.", "Fais défiler et touche <strong>Sur l’écran d’accueil</strong>."),
                t("Leave <strong>Open as Web App</strong> switched on if you see it, then tap <strong>Add</strong>.", "Laisse l’option d’ouverture en <strong>app web</strong> activée si elle apparaît, puis touche <strong>Ajouter</strong>.")])
    android = step([t("Open this page in <strong>Chrome</strong>.", "Ouvre cette page dans <strong>Chrome</strong>."),
                    t("Tap the <strong>three dots</strong> at the top right.", "Touche les <strong>trois points</strong> en haut à droite."),
                    t("Tap <strong>Add to home screen</strong>, then <strong>Install</strong>.", "Touche <strong>Ajouter à l’écran d’accueil</strong>, puis <strong>Installer</strong>.")])
    computer = step([t("Open this page in <strong>Chrome</strong> or <strong>Edge</strong>.", "Ouvre cette page dans <strong>Chrome</strong> ou <strong>Edge</strong>."),
                     t("Click the install icon at the right-hand end of the address bar, then <strong>Install</strong>.", "Clique sur l’icône d’installation, à droite dans la barre d’adresse, puis sur <strong>Installer</strong>.")])
    steps = "".join(f'<details data-install-steps="{k}"><summary>{n}</summary>{s}</details>' for k, n, s in
                    (("android", t("Android phone", "Téléphone Android"), android), ("ios", "iPhone, iPad", ios), ("computer", t("Computer", "Ordinateur"), computer)))
    body = (hero_page([t("App", "Application")], t("The app", "L’application"), t("Your English, one tap away.", "Ton anglais, à un geste."),
                      t("The same site, with its own icon and the whole screen. Nothing to download from a store.", "Le même site, avec son icône et tout l’écran. Rien à télécharger dans un magasin d’applications."), 1)
            + '<section class="section section-tight"><div class="container"><div class="narrow lesson-content">'
            + f'<div class="install-head"><img src="{shared}assets/img/app-192.png" width="96" height="96" alt="{t("App icon", "Icône de l’application")}"><div><p><strong>{e(SITE)}</strong></p>'
            + f'<p data-install-now hidden><button class="button button-primary" type="button" data-install>{t("Install the app", "Installer l’application")}</button></p>'
            + f'<p data-install-done role="status" hidden>{t("Done: look for the icon on your home screen.", "C’est fait : cherche l’icône sur ton écran d’accueil.")}</p></div></div>'
            + f'<h2>{t("How to install it", "Comment l’installer")}</h2>'
            + f'<p>{t("If you came here from Instagram, TikTok or Facebook, first open this page in your phone’s own browser.", "Si tu arrives d’Instagram, de TikTok ou de Facebook, ouvre d’abord cette page dans le navigateur de ton téléphone.")}</p>'
            + f'<div class="install-steps"><div>{steps}</div></div>'
            + f'<h2>{t("Good to know", "Bon à savoir")}</h2><ul>'
            + f'<li>{t("Lessons you have opened and sentences you have played stay available without a connection. Videos need one.", "Les leçons déjà ouvertes et les phrases déjà écoutées restent disponibles sans connexion. Les vidéos en ont besoin.")}</li>'
            + f'<li>{t("The app updates itself: there is nothing to do.", "L’application se met à jour toute seule : tu n’as rien à faire.")}</li>'
            + f'<li>{t("On iPhone and iPad, the app keeps its own progress, separate from Safari: what you finished in Safari does not appear in it.", "Sur iPhone et iPad, l’application garde sa propre progression, séparée de Safari : ce que tu as terminé dans Safari n’y apparaît pas.")}</li>'
            + f'<li>{t("To remove it, press and hold the icon and delete it, like any other app.", "Pour l’enlever, appuie longtemps sur l’icône et supprime-la, comme une autre application.")}</li></ul>'
            + '</div></div></section>')
    write("app/index.html", page(f"{t('Install the app', 'Installer l’application')} — {SITE}", body, 1, "app/", "",
                                 t("Put JG’s Learning English on your phone’s home screen: steps for Android, iPhone and computer.", "Mets JG’s Learning English sur l’écran d’accueil de ton téléphone : étapes pour Android, iPhone et ordinateur.")))
    body = (f'<section class="section"><div class="container"><div class="narrow lesson-content"><span class="eyebrow">{t("No connection", "Pas de connexion")}</span><h1>{t("This page is not saved on your phone yet.", "Cette page n’est pas encore enregistrée sur ton téléphone.")}</h1>'
            + f'<p>{t("It will open as soon as the connection is back. Meanwhile, here are the pages you can read now.", "Elle s’ouvrira dès que la connexion revient. En attendant, voici les pages que tu peux lire maintenant.")}</p>'
            + f'<p><button class="button button-primary" type="button" data-offline-retry>{t("Try again", "Réessayer")}</button></p><ul data-offline-list></ul>'
            + f'<p class="muted" data-offline-empty>{t("No page saved yet: open a lesson while you are connected and it will be here.", "Aucune page enregistrée pour l’instant : ouvre une leçon quand tu es connecté·e, et tu la retrouveras ici.")}</p></div></div></section>')
    write("offline/index.html", page(f"{t('No connection', 'Pas de connexion')} — {SITE}", body, 1, "offline/", "", t("Page shown when the phone has no connection.", "Page affichée quand le téléphone n’a pas de connexion.")))


def build_assets():
    th = ROOT / "theme"
    write("assets/css/tokens.css", clean((th / "tokens.css").read_text(encoding="utf-8")))
    for f in ("main.css", "premium.css", "print.css"):
        write(f"assets/css/{f}", clean(remap((th / f).read_text(encoding="utf-8"))))
    write("assets/css/palette.css", (ROOT / "palette.css").read_text(encoding="utf-8"))
    write("assets/css/jg.css", (ROOT / "extra.css").read_text(encoding="utf-8") + (ROOT / "app" / "app.css").read_text(encoding="utf-8"))
    write("assets/js/site.js", clean((th / "site.js").read_text(encoding="utf-8")) + "\n" + (ROOT / "practice.js").read_text(encoding="utf-8") + "\n" + (ROOT / "extra.js").read_text(encoding="utf-8")
          + "\n" + (ROOT / "app" / "app.js").read_text(encoding="utf-8"))
    write("assets/js/account.js", (ROOT / "account.js").read_text(encoding="utf-8"))
    for img in sorted((ROOT / "brand").iterdir()):
        write(f"assets/img/{img.name}", img.read_bytes())
    for f in ("manifest.webmanifest", "sw.js"):  # at the root: a service worker only covers its own folder and below
        write(f, (ROOT / "app" / f).read_text(encoding="utf-8"))
    write(".nojekyll", "")


def build_language(lang):
    load(lang)
    check()
    build_home()
    build_path()
    build_speak()
    build_library()
    build_studios()
    for i, n in enumerate(NOTIONS):
        build_lesson(i, n)
    build_review()
    build_fiches()
    build_news()
    build_about()
    build_account()
    build_space()
    build_app()
    build_privacy()
    print(f"OK: {lang} version built, {len(NOTIONS)} lessons")


def build_legacy_redirects():
    """Old links (sent by email before 2026-11-15) contain /docs/. Once Pages publishes the docs/ folder,
    /docs/<page> is served from docs/docs/<page>: a tiny page that forwards to the same page without /docs/."""
    legacy = DOCS / "docs"
    shutil.rmtree(legacy, ignore_errors=True)
    for p in sorted(DOCS.rglob("index.html")):
        rel = p.parent.relative_to(DOCS)
        if rel.parts[:1] == ("docs",):
            continue
        depth = len(rel.parts) + 1
        target = "../" * depth + ("/".join(rel.parts) + "/" if rel.parts else "")
        q = target.replace('"', "")
        html = (f'<!doctype html><html><head><meta charset="utf-8"><title>JG’s Learning English</title>'
                f'<meta name="robots" content="noindex"><link rel="canonical" href="{q}">'
                f'<meta http-equiv="refresh" content="0; url={q}">'
                f'<script>location.replace("{q}"+location.search+location.hash);</script></head>'
                f'<body><a href="{q}">JG’s Learning English</a></body></html>')
        out = legacy / rel / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")


def main():
    for d in ("path", "speak", "lessons", "studios", "review", "news", "about", "account", "space", "app", "offline", "privacy", "docs", "fiches") + OLD_DIRS + ("assets",):
        shutil.rmtree(DOCS / d, ignore_errors=True)
    (DOCS / "index.html").unlink(missing_ok=True)
    load("fr")
    build_assets()
    build_language("fr")
    build_language("en")
    build_legacy_redirects()
    app_content.publish(DOCS / "assets" / "app")
    print(f"OK: recorded voice wired on {site_audio.wire(DOCS)} button(s)")
    files = sum(1 for p in DOCS.rglob("*") if p.is_file())
    assert files < 19500, f"{files} files in docs/: Cloudflare Pages (free plan) refuses more than 20,000"
    leftovers = [str(p) for p in DOCS.rglob("*") if p.suffix in (".css", ".js", ".html") and re.search(r"actu.?basics", p.read_text(encoding="utf-8"), re.I)]
    assert not leftovers, f"old brand name still in: {leftovers}"


if __name__ == "__main__":
    main()
