#!/usr/bin/env python3
"""Génère tout le site JG's Learning English dans docs/ (design repris d'Actu-Basics).

Toutes les pages sont générées : ne pas les modifier à la main.
Contenu : tools/data/ · Thème : tools/theme/ (tokens, main, premium, print, site.js) + tools/extra.css
Usage : python3 tools/build.py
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
from espaces import DIMENSIONS, NIVEAUX_DETAIL, METHODE_PARLER, THEMES, PROGRESSION_PARLER  # noqa: E402

SITE = "JG's Learning English"
NOTIONS = sorted(N1 + N2, key=lambda x: x["n"])
NIV = {lvl["code"]: lvl for lvl in NIVEAUX}
EN = {"A1": "Beginner", "A2": "Elementary", "B1": "Intermediate", "B2": "Upper intermediate", "C1": "Advanced"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
NAV = [("parcours/", "Parcours"), ("parler/", "Parler"), ("lecons/", "Leçons"), ("reviser/", "Réviser"), ("actualites/", "Actualités"), ("a-propos/", "À propos")]
e = html.escape


# --------------------------------------------------------------------------- outils
def check():
    seen = set()
    for n in NOTIONS:
        assert n["n"] not in seen, f"notion {n['n']} en double"
        seen.add(n["n"])
        lo, hi = NIV[n["niveau"]]["plage"]
        assert lo <= n["n"] <= hi, f"notion {n['n']} hors plage"
        assert len(n["exercice"]) == len(n["corrige"]), f"notion {n['n']} : exercice / corrigé"
        assert len(n["mots"]) == 5, f"notion {n['n']} : 5 mots"
    assert len(PROGRAMME) == 290


def lid(n):
    return f"{n['niveau'].lower()}-{n['n']:03d}"


def cambridge(word):
    w = re.sub(r"[^a-z' -]", "", word.lower()).strip().replace(" ", "-")
    return f"https://dictionary.cambridge.org/dictionary/english/{w}"


def date_fr(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MOIS[int(m) - 1]} {y}"


def write(rel, content):
    p = DOCS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


THEME_BTN = ('<button class="theme-toggle" type="button" data-theme-toggle aria-label="Changer de thème" title="Changer de thème">'
             '<svg class="ico-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
             '<svg class="ico-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg></button>')


def page(title, body, depth, current="", desc="", extra_head=""):
    up = "../" * depth
    links = "".join(f'<a href="{up}{h}"{" aria-current=\"page\"" if h == current else ""}>{l}</a>' for h, l in NAV)
    foot = "".join(f'<a href="{up}{h}">{l}</a>' for h, l in NAV)
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc or "Apprendre l’anglais de A1 à C1 : une notion à la fois, des leçons complètes, des exercices corrigés, un laboratoire pour parler de sa vie et l’actualité par pays.")}">
<meta name="theme-color" content="#0f2130"><title>{e(title)}</title>
<link rel="icon" href="{up}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=Inter:wght@400;500;600;700;850&display=swap">
<link rel="stylesheet" href="{up}assets/css/tokens.css"><link rel="stylesheet" href="{up}assets/css/main.css"><link rel="stylesheet" href="{up}assets/css/premium.css"><link rel="stylesheet" href="{up}assets/css/jg.css"><link rel="stylesheet" href="{up}assets/css/print.css" media="print">
<script>(function(){{try{{var t=localStorage.getItem("ab-theme");if(t==="dark"||t==="light"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(e){{}}}})();</script>{extra_head}
</head>
<body><a class="skip-link" href="#contenu">Aller au contenu</a>
<header class="site-header"><div class="nav-wrap">
<a class="brand" href="{up}index.html" aria-label="{e(SITE)}"><span class="jg-mark" aria-hidden="true">JG</span><span class="brand-name">JG’s <em>Learning English</em></span></a>
<nav id="site-navigation" class="nav-links" aria-label="Navigation principale">{links}</nav>
<div class="nav-actions">{THEME_BTN}<button class="menu-toggle" type="button" aria-controls="site-navigation" aria-expanded="false" aria-label="Ouvrir le menu">☰</button></div>
</div></header>
<main id="contenu">{body}</main>
<footer class="footer"><div class="footer-inner">
<div><h3>{e(SITE)}</h3><p>L’anglais de A1 à C1, une notion à la fois. Comprendre la règle, l’entendre, la dire, puis parler de sa propre vie.</p><p>Un projet éducatif indépendant, compagnon de la lettre « Grandir chaque jour ».</p></div>
<div><h3>Explorer</h3><div class="footer-links">{foot}</div></div>
<div><h3>Outils gratuits</h3><div class="footer-links"><a href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">Cambridge Dictionary ↗</a><a href="https://www.efset.org/" target="_blank" rel="noopener">Tester son niveau (EF SET) ↗</a><a href="https://apps.ankiweb.net/" target="_blank" rel="noopener">Anki ↗</a></div></div>
</div><div class="footer-bottom"><span>© {e(SITE)} · Projet éducatif indépendant</span><span>Contenus rédigés avec l’aide de l’IA Claude et relus par l’auteur.</span></div></footer>
<script src="{up}assets/js/site.js" defer></script></body></html>
"""


def hero_page(crumbs, eyebrow, h1, lead, depth):
    up = "../" * depth
    cr = f'<a href="{up}index.html">Accueil</a>' + "".join(f" / {c}" for c in crumbs)
    return f'<section class="page-hero"><div class="container"><div class="breadcrumb">{cr}</div><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p>{lead}</p></div></section>'


def video_slots(soon_text="Vidéo en préparation"):
    return ('<section class="video-section" aria-label="Vidéos"><h2>Vidéos</h2><div class="video-grid">'
            f'<figure class="video-slot video-slot-yt"><figcaption class="video-caption">YouTube · explication</figcaption><div class="video-frame video-frame-16x9 video-frame-soon"><span class="video-soon">{soon_text}</span></div></figure>'
            f'<figure class="video-slot video-slot-tt"><figcaption class="video-caption">Format court · à imiter</figcaption><div class="video-frame video-frame-9x16 video-frame-soon"><span class="video-soon">{soon_text}</span></div></figure>'
            '</div><p class="muted"><small>Les vidéos apparaîtront ici dès leur publication.</small></p></section>')


def lesson_card(n, up):
    return (f'<article class="card lesson-card" data-lesson data-category="{n["niveau"].lower()}" data-keywords="{e(" ".join(w for w, _, _ in n["mots"]))}">'
            f'<div class="card-top"><span class="lesson-code">{n["niveau"]} · {n["n"]:03d}</span></div><h3>{e(n["titre"])}</h3><p>{e(n["intro"])}</p>'
            f'<div class="card-badges"><span class="badge badge-level">{n["niveau"]} · {EN[n["niveau"]]}</span><span class="badge badge-state badge-state-lesson">Leçon disponible</span><span class="badge lesson-upcoming">Vidéo en préparation</span></div>'
            f'<div class="card-bottom"><a class="text-link" href="{up}lecons/{lid(n)}/">Ouvrir la leçon →</a></div></article>')


# --------------------------------------------------------------------------- pages
def build_home():
    counts = {c: sum(1 for n in NOTIONS if n["niveau"] == c) for c in NIV}
    lv = "".join(
        f'<a class="card path-card" data-number="{l["code"]}" href="parcours/#{l["code"].lower()}"><div class="card-top"><span class="icon-tile">{l["code"]}</span><span class="tag">{EN[l["code"]]}</span></div>'
        f'<h3>{e(NIVEAUX_DETAIL[l["code"]]["titre"])}</h3><p>{e(l["themes"])}</p><span class="text-link">Voir le niveau · {counts[l["code"]]} leçon{"s" if counts[l["code"]] > 1 else ""} →</span></a>' for l in NIVEAUX)
    une = next(n for n in NOTIONS if n["n"] == 96)
    themes = "".join(
        f'<a class="card" href="parler/#theme-{i + 1}"><div class="card-top"><span class="icon-tile">{i + 1:02d}</span><span class="tag">Parler</span></div><h3 lang="en">{e(g)}</h3><p>{e(d)}</p><span class="text-link">{len(t)} thèmes →</span></a>'
        for i, (g, d, t) in enumerate(THEMES[:3]))
    body = f"""<section class="hero"><div class="hero-inner"><div>
<span class="eyebrow">Anglais · de A1 à C1</span>
<h1>Learn English. <span>Speak your life.</span></h1>
<p class="lead">Des leçons complètes pour comprendre chaque notion, des exercices corrigés pour la fixer, et un laboratoire de conversation pour parler de ta vraie vie, à ton rythme.</p>
<div class="hero-actions"><a class="button button-primary" href="parcours/">Découvrir le parcours <span aria-hidden="true">→</span></a><a class="button button-light" href="lecons/">Explorer les leçons</a></div>
<div class="hero-proof"><span><strong>290</strong> notions au programme</span><span><strong>{len(NOTIONS)}</strong> leçons en ligne</span><span><strong>24</strong> thèmes pour parler</span></div>
</div><aside class="hero-note"><strong>Une même exigence : parler vraiment.</strong><p>Comprendre la règle, l’entendre, la répéter, puis l’utiliser pour parler de toi. Chaque leçon relie grammaire, vocabulaire et prononciation.</p></aside></div></section>
<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">La méthode</span><h2>Une notion, plusieurs façons d’apprendre.</h2></div><p>Lis la leçon, écoute les mots, fais l’exercice sans regarder, puis parle. Les révisions reviennent 3, 7 et 30 jours plus tard.</p></div>
<div class="grid-3">
<article class="card"><div class="card-top"><span class="icon-tile">Aa</span><span class="tag">Comprendre</span></div><h3>Les leçons</h3><p>La règle, des exemples traduits, cinq mots à écouter, un exercice corrigé et le piège à éviter, sur une seule page.</p><a class="text-link" href="lecons/">Parcourir la bibliothèque →</a></article>
<article class="card"><div class="card-top"><span class="icon-tile">“</span><span class="tag">Parler</span></div><h3>Le laboratoire</h3><p>Des situations de la vie courante, des vidéos à imiter, des répétitions guidées et des réponses personnelles.</p><a class="text-link" href="parler/">Entrer dans le laboratoire →</a></article>
<article class="card"><div class="card-top"><span class="icon-tile">✓</span><span class="tag">Retenir</span></div><h3>Les révisions</h3><p>Les mots de toutes les leçons en cartes à retourner : ce que tu rates revient plus souvent.</p><a class="text-link" href="reviser/">Commencer à réviser →</a></article>
</div></div></section>
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Commencer ici</span><h2>Choisis ton niveau.</h2></div><p>Tu ne connais pas ton niveau ? Le test gratuit <a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">EF SET ↗</a> le mesure en une cinquantaine de minutes.</p></div>
<div class="grid-3 grid-levels">{lv}</div></div></section>
<section class="section feature-section"><div class="container"><div class="feature-panel"><div class="feature-copy"><span class="eyebrow">À la une · B1 · {une["n"]}</span><span class="feature-kicker">Imaginer, rêver, conseiller</span><h2>{e(une["titre"])}</h2><p>{e(une["intro"])} « If I were you… », « What would you do if… » : la structure qu’on entend partout, en entretien comme entre amis.</p><div class="feature-meta"><span>Règle et exemples</span><span>5 mots à écouter</span><span>Exercice corrigé</span></div><a class="button button-primary" href="lecons/{lid(une)}/">Explorer la leçon <span aria-hidden="true">→</span></a></div>
<div class="feature-visual" aria-hidden="true"><div class="feature-visual-top"><span>SECOND CONDITIONAL</span><span>B1</span></div><div class="feature-sentence"><p><b>If</b> I <em>had</em> more time,</p><p>I <em>would</em> learn Spanish.</p><small>If + prétérit → would + base verbale</small></div><div class="feature-visual-foot"><strong>If I were you…</strong><span>à ta place…</span></div></div></div></div></section>
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Speak English in Real Life</span><h2>Parler de la vie de tous les jours.</h2></div><p>Le réveil, les passions, le travail, la famille… 24 thèmes pour gagner en fluidité, avec des vidéos à imiter et à répéter.</p></div><div class="grid-3">{themes}</div><p style="margin-top:22px"><a class="button button-outline" href="parler/">Voir les 24 thèmes →</a></p></div></section>
<section class="section-tight"><div class="container"><div class="quote-panel"><div><span class="eyebrow">{e(SITE)}</span><h2>Une notion à la fois.</h2><p>Pas besoin de tout savoir pour commencer. Il suffit d’une leçon, d’un peu de régularité et de l’envie de parler.</p></div><a class="button button-primary" href="a-propos/">Découvrir le projet →</a></div></div></section>"""
    write("index.html", page(f"{SITE} — Learn English. Speak your life.", body, 0))


def build_parcours():
    dims = "".join(f'<div class="pillar"><span class="pillar-number">{i + 1:02d}</span><h2 lang="en">{e(a)}</h2><p>{e(b)}</p></div>' for i, (a, b) in enumerate(DIMENSIONS))
    levels = []
    for l in NIVEAUX:
        c = l["code"]
        d = NIVEAUX_DETAIL[c]
        lo, hi = l["plage"]
        mine = [n for n in NOTIONS if n["niveau"] == c]
        blocs = "".join(f'<article class="card"><h3>{e(t)}</h3><p>{e(x)}</p></article>' for t, x in d["blocs"])
        chips = "".join(f'<a href="../lecons/{lid(n)}/">{n["n"]} · {e(n["titre"])}</a>' for n in mine)
        levels.append(f'<section class="section level-block" id="{c.lower()}"><div class="container"><div class="section-head"><div><span class="eyebrow">{c} · CEFR · {EN[c]} · notions {lo} à {hi}</span><h2 lang="en">{e(d["titre"])}</h2></div><p>{e(d["objectif"])}</p></div>'
                      f'<div class="grid-3">{blocs}</div><div class="level-lessons"><p><strong>Leçons en ligne ({len(mine)} sur {hi - lo + 1})</strong></p><div class="module-lessons">{chips}</div>'
                      f'<a class="button button-outline" href="../lecons/#{c.lower()}">Toutes les notions {c} →</a></div></div></section>')
    body = (hero_page(["Parcours"], "Le parcours complet", "Construis ton anglais, étape par étape.", "Un programme qui développe toutes les compétences : comprendre, lire, écrire, prononcer, interagir et s’exprimer avec précision. Chaque niveau a ses objectifs et ses leçons, numérotées de 1 à 290.", 1)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">Une langue · huit dimensions</span><h2>La grammaire est un pilier, pas tout le programme.</h2></div><p>Chaque niveau associe les connaissances à leur usage réel.</p></div><div class="pillars pillars-4">{dims}</div></div></section>'
            + "".join(levels))
    write("parcours/index.html", page(f"Parcours A1 à C1 — {SITE}", body, 1, "parcours/"))


def build_parler():
    steps = "".join(f'<div class="pillar"><span class="pillar-number">{i + 1:02d}</span><h2 lang="en">{e(a)}</h2><p>{e(b)}</p></div>' for i, (a, b) in enumerate(METHODE_PARLER))
    groups = []
    k = 0
    for gi, (g, d, topics) in enumerate(THEMES):
        cards = ""
        for tag, title, desc, kw in topics:
            k += 1
            cards += (f'<article class="card"><div class="card-top"><span class="icon-tile">{k:02d}</span><span class="tag">{e(tag)}</span></div><h3 lang="en">{e(title)}</h3><p>{e(desc)}</p>'
                      f'<p class="kw" lang="en">{e(kw)}</p><div class="card-badges"><span class="badge lesson-upcoming">Vidéo en préparation</span></div></article>')
        groups.append(f'<section class="section{" band" if gi % 2 else ""}" id="theme-{gi + 1}"><div class="container"><div class="section-head"><div><span class="eyebrow">Domaine {gi + 1:02d}</span><h2 lang="en">{e(g)}</h2></div><p>{e(d)}</p></div><div class="grid-2">{cards}</div></div></section>')
    prog = "".join(f'<article class="card"><div class="card-top"><span class="icon-tile">{e(a)}</span></div><p>{e(b)}</p></article>' for a, b in PROGRESSION_PARLER)
    body = (hero_page(["Parler"], "Speak English in Real Life", "Ne fais pas qu’apprendre l’anglais. <em>Vis-le.</em>", "Apprends à parler de ta vraie vie : tes habitudes, tes goûts, ton travail, tes projets, tes relations et tes idées. Écoute, observe, imite, répète, puis réponds avec tes propres mots.", 1)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">La méthode</span><h2>Écouter. Imiter. Se l’approprier.</h2></div><p>Chaque thème est un mini-parcours oral. La vidéo sert de modèle vivant : rythme, prononciation, expressions naturelles et réponses possibles.</p></div><div class="pillars pillars-4">{steps}</div>'
            + f'<div class="lesson-content" style="margin-top:48px">{video_slots("Premières vidéos en préparation")}</div></div></section>'
            + "".join(groups)
            + f'<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">Progression</span><h2>Même thème, expression plus riche.</h2></div><p>Un thème revient à chaque niveau, avec des objectifs plus ambitieux.</p></div><div class="grid-4">{prog}</div></div></section>')
    write("parler/index.html", page(f"Parler — Speak English in Real Life — {SITE}", body, 1, "parler/"))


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
        secs.append(f'<section class="module-section" id="{c.lower()}" data-module-section="{c}" data-category="{c.lower()}"><div class="module-head"><div class="module-head-text"><span class="eyebrow">Niveau {c} · notions {lo} à {hi}</span><h2>{c} · {EN[c]}</h2><p>{e(l["themes"])}</p></div><span class="module-count" data-visible-count>{len(mine)} leçons</span></div>'
                    f'<div class="grid-3 module-grid">{cards}</div><details class="soon-list"><summary>Programme {c} : les {len(todo)} autres notions en préparation</summary><ol class="soon-ol">{soon}</ol></details></section>')
    opts = "".join(f'<option value="{l["code"].lower()}">{l["code"]} · {EN[l["code"]]}</option>' for l in NIVEAUX)
    body = (hero_page(["Leçons"], "Bibliothèque", "Retrouve une notion, reprends où tu veux.", f"Le programme compte 290 notions, de A1 à C1. {len(NOTIONS)} leçons sont en ligne, les autres arrivent au fil des semaines, avec la même numérotation que dans la lettre « Grandir chaque jour ».", 1)
            + f'<section class="section"><div class="container"><div class="catalog-tools"><input class="search-input" type="search" placeholder="Chercher une notion ou un mot (passif, used to, afford…)" data-search aria-label="Chercher une notion"><select class="filter-select" data-filter aria-label="Filtrer par niveau"><option value="all">Tous les niveaux</option>{opts}</select></div>'
            + '<p class="empty-state" data-empty hidden>Aucune leçon en ligne ne correspond. Regarde dans le programme en préparation de chaque niveau.</p>'
            + "".join(secs) + "</div></section>")
    write("lecons/index.html", page(f"Bibliothèque des leçons — {SITE}", body, 1, "lecons/"))


def build_lesson(i, n):
    regle = "".join(f"<li>{e(r)}</li>" for r in n["regle"])
    ex = "".join(f'<li><span lang="en"><strong>{e(a)}</strong></span><br><span class="muted">{e(b)}</span></li>' for a, b in n["exemples"])
    mots = "".join(f'<tr><td><a class="text-link" href="{cambridge(w)}" target="_blank" rel="noopener" lang="en" title="Écouter sur Cambridge Dictionary">{e(w)} 🔊</a></td><td lang="en">{e(s)}</td><td>{e(fr)}</td></tr>' for w, s, fr in n["mots"])
    exo = "".join(f"<li>{e(q)}</li>" for q in n["exercice"])
    cor = "".join(f"<li>{e(c)}</li>" for c in n["corrige"])
    prev = NOTIONS[i - 1] if i > 0 else None
    nxt = NOTIONS[i + 1] if i + 1 < len(NOTIONS) else None
    nav = '<nav class="module-nav" aria-label="Leçons voisines">'
    nav += f'<a class="module-nav-link module-nav-prev" href="../{lid(prev)}/"><span class="module-nav-label">← Leçon précédente</span><span class="module-nav-title">{prev["n"]}. {e(prev["titre"])}</span></a>' if prev else "<span></span>"
    nav += f'<a class="module-nav-link module-nav-next" href="../{lid(nxt)}/"><span class="module-nav-label">Leçon suivante →</span><span class="module-nav-title">{nxt["n"]}. {e(nxt["titre"])}</span></a>' if nxt else "<span></span>"
    nav += "</nav>"
    c = n["niveau"]
    body = (f'<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../../index.html">Accueil</a> / <a href="../index.html">Leçons</a> / {c} · {n["n"]:03d}</div>'
            f'<span class="eyebrow">{c} · {EN[c]} · notion {n["n"]}</span><h1>{e(n["titre"])}</h1><p>{e(n["intro"])}</p></div></section>'
            f'<section class="section"><div class="container lesson-layout"><article class="lesson-content">'
            f'<div class="lesson-meta"><span>⏱ <strong>10 min</strong> de travail</span><span>✎ Rédigé par <strong>JG</strong></span><span>◎ Niveau <strong>{c}</strong></span></div>'
            f'{video_slots()}'
            f'<h2>La règle</h2><ul>{regle}</ul><div class="formula" lang="en">{e(n["formule"])}</div>'
            f'<h2>Exemples</h2><ul class="examples">{ex}</ul>'
            f'<h2>Cinq mots à retenir</h2><p class="muted">Clique sur un mot pour écouter sa prononciation britannique et américaine.</p>'
            f'<div class="table-wrap"><table class="words"><thead><tr><th>Mot</th><th>En contexte</th><th>Sens</th></tr></thead><tbody>{mots}</tbody></table></div>'
            f'<h2>Exercice</h2><p>Réponds sans regarder la règle, puis vérifie.</p><ol>{exo}</ol><details class="answer"><summary>Voir la correction</summary><ol>{cor}</ol></details>'
            f'<h2>Piège à éviter</h2><div class="notice">{e(n["piege"])}</div>'
            f'<aside class="lesson-takeaway" aria-label="À retenir"><strong>À retenir</strong><p lang="en">{e(n["formule"])}</p></aside>{nav}</article>'
            f'<aside class="lesson-aside"><span class="tag">Leçon disponible</span><h3>En bref</h3><p><strong>Notion</strong><br>{c} · {n["n"]:03d}</p>'
            f'<nav data-lesson-toc aria-label="Dans cette leçon" class="lesson-toc"><p><strong>Dans cette leçon</strong></p></nav>'
            f'<p><strong>Méthode</strong><br>Lis, écoute, fais l’exercice sans regarder, vérifie. Reviens dans 3 jours, puis dans 7.</p>'
            f'<button class="button button-dark" type="button" data-print>Imprimer le mémo</button><a class="button button-outline" href="../../reviser/">Réviser les mots</a><a class="button button-outline" href="../index.html#{c.lower()}">Toutes les leçons {c}</a></aside></div></section>')
    write(f"lecons/{lid(n)}/index.html", page(f"{c} · {n['n']} — {n['titre']} — {SITE}", body, 2, "lecons/", n["intro"]))


def build_review():
    cards = [{"en": w, "ex": s, "fr": fr, "n": n["n"], "lvl": n["niveau"], "url": f"../lecons/{lid(n)}/"} for n in NOTIONS for w, s, fr in n["mots"]]
    data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    opts = "".join(f'<option value="{l["code"]}">{l["code"]}</option>' for l in NIVEAUX)
    body = (hero_page(["Réviser"], "Review &amp; remember", "Révise un peu, retiens beaucoup.", f"Les {len(cards)} mots des leçons en cartes à retourner : regarde le mot, dis sa traduction à voix haute, retourne la carte. Les mots ratés reviennent plus souvent.", 1)
            + f'<section class="section"><div class="container"><div class="catalog-tools"><select class="filter-select" data-review-level aria-label="Niveau"><option value="all">Tous les niveaux</option>{opts}</select><select class="filter-select" data-review-dir aria-label="Sens"><option value="en">Anglais → français</option><option value="fr">Français → anglais</option></select></div>'
            + '<div class="flashcard" data-flashcard tabindex="0" role="button" aria-label="Retourner la carte"><span class="fc-meta" data-fc-meta></span><p class="fc-front" data-fc-front></p><div class="fc-back" data-fc-back hidden></div></div>'
            + '<div class="fc-actions"><button class="button button-outline" type="button" data-fc-flip>Retourner</button><button class="button button-outline" type="button" data-fc-again>À revoir</button><button class="button button-primary" type="button" data-fc-know>Je sais</button></div><p class="muted" data-fc-score></p></div></section>'
            + '<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Aller plus loin</span><h2>Des outils gratuits et fiables.</h2></div><p>Pour compléter les leçons sans dépenser.</p></div><div class="grid-3">'
            + '<article class="card"><div class="card-top"><span class="icon-tile">◎</span><span class="tag">Niveau</span></div><h3>Tester son niveau</h3><p>Le test EF SET, gratuit, situe ton niveau de A1 à C2 en une cinquantaine de minutes.</p><a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">efset.org ↗</a></article>'
            + '<article class="card"><div class="card-top"><span class="icon-tile">🔊</span><span class="tag">Prononciation</span></div><h3>Écouter un mot</h3><p>Le Cambridge Dictionary donne l’audio britannique et américain de chaque mot.</p><a class="text-link" href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">dictionary.cambridge.org ↗</a></article>'
            + '<article class="card"><div class="card-top"><span class="icon-tile">↻</span><span class="tag">Mémoire</span></div><h3>Cartes Anki</h3><p>Chaque dimanche, la lettre joint les cartes de la semaine, à importer dans Anki ou Quizlet.</p><a class="text-link" href="https://apps.ankiweb.net/" target="_blank" rel="noopener">apps.ankiweb.net ↗</a></article></div></div></section>'
            + f'<script>window.REVIEW_CARDS={data};</script>')
    write("reviser/index.html", page(f"Réviser — {SITE}", body, 1, "reviser/"))


def build_news():
    items = json.loads((ROOT / "data" / "actualites.json").read_text(encoding="utf-8"))
    items.sort(key=lambda x: x["date"], reverse=True)
    for it in items:
        assert it["pays"] in PAYS and it["url"].startswith("https://"), it
    tabs = '<button class="tab" type="button" role="tab" data-tab="tout" aria-selected="true">Tout</button>' + "".join(f'<button class="tab" type="button" role="tab" data-tab="{k}" aria-selected="false">{e(v)}</button>' for k, v in PAYS.items())
    cards = "".join(f'<article class="card news-card" data-pays="{it["pays"]}"><div class="card-top"><span class="tag">{e(PAYS[it["pays"]])}</span><span class="muted"><small>{date_fr(it["date"])}</small></span></div><h3>{e(it["titre"])}</h3><a class="text-link" href="{e(it["url"])}" target="_blank" rel="noopener">Lire la source : {e(it["source"])} ↗</a></article>' for it in items)
    body = (hero_page(["Actualités"], "The world, in context", "Le monde, et ton pays.", "Les faits importants servis dans la lettre, chacun daté et relié à sa source. Choisis un onglet : « Monde » pour l’international, ou ton pays. Ton choix est retenu sur cet appareil.", 1)
            + f'<section class="section"><div class="container"><div class="tabs" role="tablist" aria-label="Choisir un pays">{tabs}</div><p class="empty-state" data-news-empty hidden>Pas encore d’actualité pour ce pays : elles arrivent au fil des éditions.</p><div class="grid-2">{cards}</div>'
            + '<p class="muted" style="margin-top:22px"><small>Les titres sont des résumés en français ; le détail, les chiffres et le contexte sont dans l’article source. Le pays est choisi par toi, sans géolocalisation.</small></p></div></section>')
    write("actualites/index.html", page(f"Actualités du monde et par pays — {SITE}", body, 1, "actualites/"))


def build_about():
    body = (hero_page(["À propos"], "Le projet", "Une bibliothèque, pas une boîte mail.", "Les leçons d’anglais de la lettre « Grandir chaque jour » se perdaient dans les e-mails. Ici, chaque notion a sa page, toujours accessible ; l’e-mail garde les exercices, les corrections et les rappels.", 1)
            + '<section class="section"><div class="container"><div class="pillars">'
            + '<div class="pillar"><span class="pillar-number">01</span><h2>Une progression guidée</h2><p>Le contenu suit le Cadre européen commun de référence, de A1 à C1, et garde les numéros des notions déjà envoyées.</p></div>'
            + '<div class="pillar"><span class="pillar-number">02</span><h2>Apprendre pour parler</h2><p>La grammaire donne les outils, le laboratoire « Parler » donne la liberté : des thèmes de la vie courante, des vidéos à imiter, des réponses personnelles.</p></div>'
            + '<div class="pillar"><span class="pillar-number">03</span><h2>Retenir dans la durée</h2><p>Chaque notion revient 3, 7 puis 30 jours plus tard ; les cartes de révision insistent sur ce qui est raté.</p></div>'
            + '</div><div class="narrow lesson-content" style="margin-top:56px"><h2>Nos engagements</h2><ul>'
            + '<li><strong>Exactitude.</strong> Chaque mot renvoie au Cambridge Dictionary ; chaque actualité renvoie à son article d’origine.</li>'
            + '<li><strong>Transparence.</strong> Les contenus sont rédigés avec l’aide de l’IA Claude et relus. Une erreur ? Réponds à la lettre, elle sera corrigée.</li>'
            + '<li><strong>Vie privée.</strong> Aucun cookie, aucune donnée d’abonné. Seuls ton thème, ton onglet d’actualités et tes révisions sont retenus, dans ton navigateur.</li>'
            + '<li><strong>Gratuité.</strong> Les leçons sont gratuites ; les outils conseillés le sont aussi.</li></ul></div></div></section>')
    write("a-propos/index.html", page(f"À propos — {SITE}", body, 1, "a-propos/"))


def build_assets():
    t = ROOT / "theme"
    for f in ("tokens.css", "main.css", "premium.css", "print.css"):
        write(f"assets/css/{f}", (t / f).read_text(encoding="utf-8"))
    write("assets/css/jg.css", (ROOT / "extra.css").read_text(encoding="utf-8"))
    write("assets/js/site.js", (t / "site.js").read_text(encoding="utf-8") + "\n" + (ROOT / "extra.js").read_text(encoding="utf-8"))
    write("assets/img/favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#0f2130"/><text x="32" y="42" font-family="Georgia,serif" font-size="28" fill="#d9a54a" text-anchor="middle">JG</text></svg>')
    write(".nojekyll", "")
    # ancienne adresse de la page À propos : redirection
    write("apropos/index.html", '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../a-propos/"><link rel="canonical" href="../a-propos/"><title>À propos</title></head><body><a href="../a-propos/">À propos</a></body></html>\n')


def main():
    check()
    for d in ("lecons", "parcours", "parler", "reviser", "actualites", "a-propos", "apropos", "assets"):
        shutil.rmtree(DOCS / d, ignore_errors=True)
    (DOCS / "index.html").unlink(missing_ok=True)
    build_assets()
    build_home()
    build_parcours()
    build_parler()
    build_library()
    for i, n in enumerate(NOTIONS):
        build_lesson(i, n)
    build_review()
    build_news()
    build_about()
    print(f"OK : site complet généré, {len(NOTIONS)} leçons")


if __name__ == "__main__":
    main()
