#!/usr/bin/env python3
"""Génère les pages de contenu de JG's Learning English dans docs/.

Pages générées (ne pas les modifier à la main, modifier tools/data/ puis relancer) :
- docs/lecons/index.html et docs/lecons/<niveau>-<numéro>/index.html
- docs/actualites/index.html
- docs/reviser/index.html
Pages écrites à la main (non touchées) : accueil, parcours, parler, à propos.

Usage : python3 tools/build.py
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
sys.path.insert(0, str(ROOT / "data"))

from notions_a1_a2 import NOTIONS as N1  # noqa: E402
from notions_b1_c1 import NOTIONS as N2  # noqa: E402
from programme import NIVEAUX, PAYS  # noqa: E402
from programme_complet import PROGRAMME  # noqa: E402

NOTIONS = sorted(N1 + N2, key=lambda x: x["n"])
NIV = {lvl["code"]: lvl for lvl in NIVEAUX}
EN = {"A1": "Beginner", "A2": "Elementary", "B1": "Intermediate", "B2": "Upper intermediate", "C1": "Advanced"}
# Clés pays de l'onglet Actualités -> valeurs data-countries du script du site
PAYS_JS = {"monde": "world", "afrique": "africa", "belgique": "belgium", "cameroun": "cameroon", "canada": "canada", "france": "france"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
e = html.escape


def check():
    seen = set()
    for n in NOTIONS:
        assert n["n"] not in seen, f"notion {n['n']} en double"
        seen.add(n["n"])
        lo, hi = NIV[n["niveau"]]["plage"]
        assert lo <= n["n"] <= hi, f"notion {n['n']} hors plage {n['niveau']}"
        assert len(n["exercice"]) == len(n["corrige"]), f"notion {n['n']} : exercice et corrigé"
        assert len(n["mots"]) == 5, f"notion {n['n']} : il faut 5 mots"


def lid(n):
    return f"{n['niveau'].lower()}-{n['n']:03d}"


def cambridge(word):
    w = re.sub(r"[^a-z' -]", "", word.lower()).strip().replace(" ", "-")
    return f"https://dictionary.cambridge.org/dictionary/english/{w}"


def date_fr(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MOIS[int(m) - 1]} {y}"


NAV = [("parcours/", "Parcours"), ("parler/", "Parler"), ("lecons/", "Leçons"), ("reviser/", "Réviser"), ("actualites/", "Actualités"), ("apropos/", "À propos")]


def page(title, body, depth, current="", tag="FR / EN", desc=""):
    up = "../" * depth
    links = "".join(f'<a href="{up}{h}"{" aria-current=\"page\"" if h == current else ""}>{l}</a>' for h, l in NAV)
    foot = "".join(f'<a href="{up}{h}">{l}</a>' for h, l in NAV)
    return (f'<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="description" content="{e(desc or "Apprendre l’anglais de A1 à C1 avec JG’s Learning English.")}"><title>{e(title)}</title>'
            f'<link rel="stylesheet" href="{up}assets/css/main.css"></head>\n<body><a class="skip-link" href="#main">Aller au contenu</a>'
            f'<header class="site-header"><div class="nav-wrap"><a class="brand" href="{up}index.html"><span class="brand-mark">J<span>·</span></span><span class="brand-name">JG\'S<br><b>LEARNING ENGLISH</b></span></a>'
            f'<nav class="nav-links">{links}</nav><div class="nav-actions"><span class="language-tag">{e(tag)}</span><button class="menu-toggle" aria-label="Ouvrir le menu" aria-expanded="false">☰</button></div></div></header>\n'
            f'<main id="main">{body}</main>\n'
            f'<footer class="footer"><div class="footer-top"><a class="brand brand-footer" href="{up}index.html"><span class="brand-mark">J<span>·</span></span><span class="brand-name">JG\'S<br><b>LEARNING ENGLISH</b></span></a>'
            f'<p>Learn with purpose.<br>Understand the world.</p><nav>{foot}</nav></div><div class="footer-bottom"><span>© 2026 JG\'s Learning English</span><span>Contenus rédigés avec l’aide de l’IA Claude.</span></div></footer>'
            f'<script src="{up}assets/js/site.js" defer></script></body></html>\n')


def write(rel, content):
    p = DOCS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def build_library():
    rows = []
    for lvl in NIVEAUX:
        mine = [n for n in NOTIONS if n["niveau"] == lvl["code"]]
        lo, hi = lvl["plage"]
        items = "".join(
            f'<a class="lesson-item" data-card data-countries="{n["niveau"].lower()}" href="{lid(n)}/"><span class="lesson-id">{n["niveau"]} · {n["n"]:02d}</span>'
            f'<span><b>{e(n["titre"])}</b><small>{e(n["intro"])}</small></span><span class="lesson-status">Ouvrir →</span></a>' for n in mine)
        have = {n["n"] for n in mine}
        todo = [k for k in range(lo, hi + 1) if k not in have]
        soon = "".join(
            f'<div class="lesson-item is-soon" data-card data-countries="{lvl["code"].lower()}"><span class="lesson-id">{lvl["code"]} · {k:02d}</span><span><b>{e(PROGRAMME[k])}</b><small>Leçon en préparation</small></span><span class="lesson-status">Bientôt</span></div>'
            for k in todo)
        soon = f'<details class="soon-list"><summary>Voir les {len(todo)} autres notions du programme {lvl["code"]}</summary><div class="lesson-list">{soon}</div></details>' if todo else ""
        rows.append(f'<section class="library-level" id="{lvl["code"].lower()}"><div class="library-head"><span class="eyebrow">Notions {lo} à {hi}</span><h2>{lvl["code"]} · {EN[lvl["code"]]}</h2><p>{e(lvl["themes"])}</p></div><div class="lesson-list">{items}</div>{soon}</section>')
    opts = "".join(f'<option value="{l["code"].lower()}">{l["code"]}</option>' for l in NIVEAUX)
    body = (f'<section class="page-hero"><div class="inner"><span class="eyebrow">Lesson library</span><h1>Retrouve une notion.<br><em>Reprends où tu veux.</em></h1>'
            f'<p>Le programme complet compte 290 notions, de A1 à C1 ; {len(NOTIONS)} sont déjà en ligne et les autres arrivent au fil des semaines. Même numérotation que dans la lettre « Grandir chaque jour » : A1 = 1 à 40, A2 = 41 à 90, B1 = 91 à 150, B2 = 151 à 220, C1 = 221 à 290.</p></div></section>'
            f'<div class="content-wrap"><div class="toolbar"><input data-search type="search" placeholder="Rechercher une notion (passif, used to, conditionnel…)" aria-label="Rechercher une notion">'
            f'<select data-country aria-label="Filtrer par niveau"><option value="all">Tous les niveaux</option>{opts}</select></div>{"".join(rows)}'
            f'<p class="empty-state">Ces pages sont rédigées pour le site à partir du programme des e-mails, avec la même numérotation. Une erreur ? Réponds simplement à la lettre.</p></div>')
    write("lecons/index.html", page("Bibliothèque des leçons — JG's Learning English", body, 1, "lecons/"))


def build_lesson(i, n):
    regle = "".join(f"<li>{e(r)}</li>" for r in n["regle"])
    ex = "".join(f'<div class="example"><p lang="en">{e(a)}</p><small>{e(b)}</small></div>' for a, b in n["exemples"])
    mots = "".join(
        f'<div class="lesson-item word"><span class="lesson-id"><a href="{cambridge(w)}" target="_blank" rel="noopener" lang="en">{e(w)}</a></span>'
        f'<span><b lang="en">{e(s)}</b><small>{e(fr)}</small></span><a class="lesson-status" href="{cambridge(w)}" target="_blank" rel="noopener" aria-label="Écouter {e(w)} sur Cambridge Dictionary">Écouter UK/US ↗</a></div>'
        for w, s, fr in n["mots"])
    exo = "".join(f"<li>{e(q)}</li>" for q in n["exercice"])
    cor = "".join(f"<li>{e(c)}</li>" for c in n["corrige"])
    prev = NOTIONS[i - 1] if i > 0 else None
    nxt = NOTIONS[i + 1] if i + 1 < len(NOTIONS) else None
    pager = '<nav class="pager" aria-label="Notions voisines">'
    pager += f'<a href="../{lid(prev)}/"><small>← Notion précédente</small><b>{prev["n"]}. {e(prev["titre"])}</b></a>' if prev else "<span></span>"
    pager += f'<a href="../{lid(nxt)}/" class="next"><small>Notion suivante →</small><b>{nxt["n"]}. {e(nxt["titre"])}</b></a>' if nxt else "<span></span>"
    pager += "</nav>"
    sec = lambda k, t: f'<span class="eyebrow">{k}</span><h2 class="lesson-h2">{t}</h2>'
    body = (f'<section class="page-hero"><div class="inner"><span class="eyebrow">{n["niveau"]} · {EN[n["niveau"]]} · Notion {n["n"]}</span><h1>{e(n["titre"])}</h1><p>{e(n["intro"])}</p></div></section>'
            f'<div class="content-wrap lesson-layout"><article class="lesson-body">'
            f'{sec("1 — The rule", "La règle")}<ul class="rule-list">{regle}</ul><div class="formula" lang="en">{e(n["formule"])}</div>'
            f'{sec("2 — Examples", "Des exemples")}<div class="article-card examples">{ex}</div>'
            f'{sec("3 — Vocabulary", "Cinq mots à retenir")}<p class="muted">Clique sur un mot pour écouter sa prononciation britannique et américaine.</p><div class="lesson-list">{mots}</div>'
            f'{sec("4 — Practice", "À toi de jouer")}<p>Réponds sans regarder la règle, puis vérifie.</p><ol class="exercise">{exo}</ol>'
            f'<details class="answer"><summary>Voir la correction</summary><ol>{cor}</ol></details>'
            f'<div class="pitfall"><strong>Piège à éviter</strong><p>{e(n["piege"])}</p></div>{pager}</article>'
            f'<aside class="lesson-aside"><span class="eyebrow">En bref</span><p><b>Niveau</b><br>{n["niveau"]} · {EN[n["niveau"]]}</p><p><b>Méthode</b><br>Lis la règle, dis les exemples à voix haute, fais l’exercice sans regarder, puis vérifie. Reviens dans 3 jours, puis dans 7 jours.</p>'
            f'<button class="button button-primary" type="button" data-print>Imprimer le mémo</button><a class="button button-ghost" href="../../reviser/">Réviser les mots</a><a class="text-link" href="../#{n["niveau"].lower()}">Toutes les notions {n["niveau"]} →</a></aside></div>')
    write(f"lecons/{lid(n)}/index.html", page(f"{n['niveau']} · {n['n']} — {n['titre']} — JG's Learning English", body, 2, "lecons/", f"{n['niveau']} · NOTION {n['n']}", n["intro"]))


def build_news():
    items = json.loads((ROOT / "data" / "actualites.json").read_text(encoding="utf-8"))
    items.sort(key=lambda x: x["date"], reverse=True)
    cards = []
    for it in items:
        assert it["pays"] in PAYS and it["url"].startswith("https://"), it
        cards.append(f'<article class="article-card" data-card data-countries="{PAYS_JS[it["pays"]]}"><span class="article-meta">{e(PAYS[it["pays"]].upper())} · {date_fr(it["date"])}</span>'
                     f'<h3>{e(it["titre"])}</h3><a class="text-link" href="{e(it["url"])}" target="_blank" rel="noopener">Lire la source : {e(it["source"])} ↗</a></article>')
    opts = "".join(f'<option value="{PAYS_JS[k]}">{e(v)}</option>' for k, v in PAYS.items() if k != "monde")
    body = (f'<section class="page-hero"><div class="inner"><span class="eyebrow">The world, in context</span><h1>Stay curious.<br><em>Stay informed.</em></h1>'
            f'<p>Les faits importants servis dans la lettre, chacun daté et relié à sa source. Choisis un pays : tu verras l’actualité mondiale et celle de ce pays.</p></div></section>'
            f'<div class="content-wrap"><div class="toolbar"><select data-country aria-label="Choisir un pays"><option value="all">Tout afficher</option>{opts}</select>'
            f'<input data-search type="search" placeholder="Rechercher un sujet…" aria-label="Rechercher un sujet"></div>'
            f'<div class="article-grid">{"".join(cards)}</div><p class="muted" style="margin-top:22px">Les titres sont des résumés en français ; le détail, les chiffres et le contexte sont dans l’article source. Ce filtre ne collecte pas ta position.</p></div>')
    write("actualites/index.html", page("Actualités du monde et par pays — JG's Learning English", body, 1, "actualites/", "ENGLISH DESK"))


def build_review():
    cards = [{"en": w, "ex": s, "fr": fr, "n": n["n"], "lvl": n["niveau"], "url": f"../lecons/{lid(n)}/"} for n in NOTIONS for w, s, fr in n["mots"]]
    data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    opts = "".join(f'<option value="{l["code"]}">{l["code"]}</option>' for l in NIVEAUX)
    body = (f'<section class="page-hero"><div class="inner"><span class="eyebrow">Review & remember</span><h1>Révise un peu.<br><em>Retiens beaucoup.</em></h1>'
            f'<p>Les {len(cards)} mots des leçons en cartes à retourner : regarde le mot, dis sa traduction à voix haute, puis retourne la carte. Marque ce que tu sais : les mots ratés reviennent plus souvent.</p></div></section>'
            f'<div class="content-wrap"><div class="toolbar"><select data-review-level aria-label="Niveau"><option value="all">Tous les niveaux</option>{opts}</select>'
            f'<select data-review-dir aria-label="Sens"><option value="en">Anglais → français</option><option value="fr">Français → anglais</option></select></div>'
            f'<div class="flashcard" data-flashcard tabindex="0" role="button" aria-label="Retourner la carte"><span class="article-meta" data-fc-meta></span><p class="fc-front" data-fc-front></p><div class="fc-back" data-fc-back hidden></div></div>'
            f'<div class="fc-actions"><button class="button button-ghost" type="button" data-fc-flip>Retourner</button><button class="button button-ghost" type="button" data-fc-again>À revoir</button><button class="button button-primary" type="button" data-fc-know>Je sais</button></div>'
            f'<p class="muted" data-fc-score></p>'
            f'<div class="section-heading" style="margin-top:60px"><div><span class="eyebrow">Other tools</span><h2 style="font-size:2.2rem">Aller plus loin</h2></div><p>Des outils gratuits et fiables pour compléter les leçons.</p></div>'
            f'<div class="article-grid"><article class="article-card"><span class="article-meta">NIVEAU</span><h3>Tester son niveau</h3><p>Le test EF SET (gratuit, environ 50 minutes) situe ton niveau sur l’échelle A1 à C2.</p><a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">efset.org ↗</a></article>'
            f'<article class="article-card"><span class="article-meta">PRONONCIATION</span><h3>Écouter un mot</h3><p>Le Cambridge Dictionary donne l’audio britannique et américain de chaque mot.</p><a class="text-link" href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">dictionary.cambridge.org ↗</a></article>'
            f'<article class="article-card"><span class="article-meta">MÉMOIRE</span><h3>Cartes Anki</h3><p>Chaque dimanche, la lettre joint un fichier de cartes de la semaine à importer dans Anki ou Quizlet.</p><a class="text-link" href="https://apps.ankiweb.net/" target="_blank" rel="noopener">apps.ankiweb.net ↗</a></article></div></div>'
            f'<script>window.REVIEW_CARDS={data};</script>')
    write("reviser/index.html", page("Réviser — JG's Learning English", body, 1, "reviser/", "REVIEW"))


def patch_manual_pages():
    """Ajoute « Réviser » dans le menu des pages écrites à la main (idempotent)."""
    for p in [DOCS / "index.html", *(DOCS / d / "index.html" for d in ("parcours", "parler", "apropos"))]:
        s = p.read_text(encoding="utf-8")
        if "reviser/" in s:
            continue
        up = "" if p.parent == DOCS else "../"
        s = re.sub(r'(<a href="(?:\.\./)?lecons/"[^>]*>Leçons</a>)', rf'\1<a href="{up}reviser/">Réviser</a>', s)
        p.write_text(s, encoding="utf-8")


def main():
    check()
    build_library()
    for i, n in enumerate(NOTIONS):
        build_lesson(i, n)
    build_news()
    build_review()
    patch_manual_pages()
    print(f"OK : {len(NOTIONS)} leçons, actualités, révision")


if __name__ == "__main__":
    main()
