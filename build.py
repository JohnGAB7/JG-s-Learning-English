#!/usr/bin/env python3
"""Génère le site statique dans docs/ à partir des fichiers de data/.

Usage : python3 build.py
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "data"))

from notions_a1_a2 import NOTIONS as N1  # noqa: E402
from notions_b1_c1 import NOTIONS as N2  # noqa: E402
from programme import NIVEAUX, PAYS  # noqa: E402

DOCS = ROOT / "docs"
SITE = "JG's Learning English"
NOTIONS = sorted(N1 + N2, key=lambda x: x["n"])
NIV = {lvl["code"]: lvl for lvl in NIVEAUX}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]

e = html.escape


def check():
    seen = set()
    for n in NOTIONS:
        assert n["n"] not in seen, f"notion {n['n']} en double"
        seen.add(n["n"])
        lo, hi = NIV[n["niveau"]]["plage"]
        assert lo <= n["n"] <= hi, f"notion {n['n']} hors plage {n['niveau']}"
        assert len(n["exercice"]) == len(n["corrige"]), f"notion {n['n']} : exercice et corrigé"
        for k in ("titre", "intro", "regle", "formule", "exemples", "mots", "piege"):
            assert n.get(k), f"notion {n['n']} : champ {k} vide"


def slug(n):
    return f"{n:03d}"


def date_fr(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MOIS[int(m) - 1]} {y}"


def cambridge(word):
    w = re.sub(r"[^a-z' -]", "", word.lower()).strip().replace(" ", "-")
    return f"https://dictionary.cambridge.org/dictionary/english/{w}"


def page(title, body, depth, current="", desc=""):
    up = "../" * depth
    nav = [("parcours/", "Parcours"), ("videos/", "Vidéos"), ("actualites/", "Actualités"), ("a-propos/", "À propos")]
    links = "".join(
        f'<a href="{up}{href}"{" aria-current=page" if current == href else ""}>{label}</a>'
        for href, label in nav
    )
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc or 'Apprendre l’anglais de A1 à C1 : une notion à la fois, avec exemples, vocabulaire, exercices corrigés et actualités.')}">
<meta name="theme-color" content="#123524">
<title>{e(title)}</title>
<link rel="stylesheet" href="{up}assets/css/main.css">
</head>
<body>
<a class="skip-link" href="#contenu">Aller au contenu</a>
<header class="site-header"><div class="nav-wrap">
<a class="brand" href="{up}index.html"><span class="brand-mark">JG</span><span class="brand-fallback">{e(SITE)}</span></a>
<nav class="nav-links" aria-label="Navigation principale">{links}</nav>
<div class="nav-actions"><button class="menu-toggle" type="button" aria-expanded="false" aria-label="Ouvrir le menu">☰</button></div>
</div></header>
<main id="contenu">
{body}
</main>
<footer class="footer"><div class="footer-inner">
<div><h3>{e(SITE)}</h3><p>L’anglais de A à Z, une notion à la fois. Un compagnon de la lettre « Grandir chaque jour ».</p></div>
<div><h3>Explorer</h3><div class="footer-links"><a href="{up}parcours/">Parcours</a><a href="{up}videos/">Vidéos</a><a href="{up}actualites/">Actualités</a><a href="{up}a-propos/">À propos</a></div></div>
<div><h3>Écouter les mots</h3><div class="footer-links"><a href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">Cambridge Dictionary ↗</a><a href="https://www.efset.org/" target="_blank" rel="noopener">Tester son niveau (EF SET) ↗</a></div></div>
</div><div class="footer-bottom"><span>© {e(SITE)} · Projet éducatif indépendant</span><span>Rédigé avec l’aide de l’IA Claude et relu par l’auteur.</span></div></footer>
<script src="{up}assets/js/site.js" defer></script>
</body>
</html>
"""


def write(rel, content):
    p = DOCS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def notion_card(n, up):
    return (f'<a class="card lesson-card" data-lesson data-category="{n["niveau"]}" href="{up}notions/{slug(n["n"])}/">'
            f'<div class="card-top"><span class="lesson-code">{n["niveau"]} · NOTION {n["n"]}</span><span class="tag">Disponible</span></div>'
            f'<h3>{e(n["titre"])}</h3><p>{e(n["intro"])}</p><span class="text-link card-bottom">Ouvrir la notion →</span></a>')


def build_home():
    counts = {c: sum(1 for n in NOTIONS if n["niveau"] == c) for c in NIV}
    levels = "".join(
        f'<a class="card path-card" data-number="{lvl["code"]}" href="parcours/#{lvl["code"]}"><div class="card-top"><span class="icon-tile">{lvl["code"]}</span>'
        f'<span class="tag">{counts[lvl["code"]]} notion{"s" if counts[lvl["code"]] > 1 else ""}</span></div><h3>{e(lvl["nom"])}</h3><p>{e(lvl["themes"])}</p>'
        f'<span class="text-link">Voir le niveau →</span></a>' for lvl in NIVEAUX)
    latest = sorted(NOTIONS, key=lambda n: n["n"])
    picks = [max((n for n in latest if n["niveau"] == c), key=lambda n: n["n"]) for c in NIV if counts[c]]
    cards = "".join(notion_card(n, "") for n in picks)
    body = f"""<section class="hero"><div class="hero-inner"><div>
<span class="eyebrow">Anglais · de A1 à C1</span>
<h1>Une notion à la fois. <span>Retenue pour de bon.</span></h1>
<p class="lead">Toutes les notions de la lettre « Grandir chaque jour » au même endroit : la règle, des exemples, cinq mots à écouter, un exercice et sa correction. Fini de chercher dans ta boîte mail.</p>
<div class="hero-actions"><a class="button button-primary" href="parcours/">Voir le parcours →</a><a class="button button-light" href="actualites/">Les actualités</a></div>
</div><aside class="hero-note"><strong>Comment ça marche ?</strong><p>Jour 1 : tu découvres la règle. Jour 2 : tu l’utilises. Trois et sept jours plus tard : tu la revois. Chaque notion a sa page, que tu peux relire ou imprimer quand tu veux.</p></aside></div></section>
<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">Les niveaux</span><h2>Choisis ton point de départ.</h2></div><p>Tu ne connais pas ton niveau ? Le test gratuit <a class="text-link" href="https://www.efset.org/" target="_blank" rel="noopener">EF SET ↗</a> te le dira en 50 minutes.</p></div>
<div class="grid-3 grid-5">{levels}</div></div></section>
<section class="section band"><div class="container"><div class="section-head"><div><span class="eyebrow">Dernières notions</span><h2>Les plus récentes, par niveau.</h2></div><a class="text-link" href="parcours/">Toutes les notions →</a></div>
<div class="grid-3">{cards}</div></div></section>
<section class="section-tight"><div class="container"><div class="quote-panel"><div><span class="eyebrow">Actualités</span><h2>Lire le monde, et ton pays.</h2><p>Les faits importants de la semaine, avec un onglet par pays et un lien vers chaque source.</p></div><a class="button button-primary" href="actualites/">Ouvrir les actualités →</a></div></div></section>"""
    write("index.html", page(f"{SITE} — l’anglais de A à Z", body, 0))


def build_parcours():
    blocks = []
    for lvl in NIVEAUX:
        mine = [n for n in NOTIONS if n["niveau"] == lvl["code"]]
        cards = "".join(notion_card(n, "../") for n in mine) or '<p class="empty-state">Les premières notions de ce niveau arrivent bientôt.</p>'
        soon = "".join(f"<li>{e(t)}</li>" for t in lvl["a_venir"])
        lo, hi = lvl["plage"]
        blocks.append(f"""<section class="level" id="{lvl['code']}" data-level="{lvl['code']}"><div class="section-head"><div><span class="eyebrow">Notions {lo} à {hi}</span><h2>{lvl['code']} · {e(lvl['nom'])}</h2></div><p>{e(lvl['themes'])}</p></div>
<div class="grid-3">{cards}</div>
<details class="soon"><summary>Prochaines notions prévues</summary><ul>{soon}</ul></details></section>""")
    opts = "".join(f'<option value="{lvl["code"]}">{lvl["code"]} · {e(lvl["nom"])}</option>' for lvl in NIVEAUX)
    body = f"""<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../">Accueil</a> / Parcours</div>
<span class="eyebrow">Le parcours</span><h1>De A1 à C1.</h1><p>{len(NOTIONS)} notions déjà en ligne. Les notions sont numérotées comme dans la lettre : A1 = 1 à 40, A2 = 41 à 90, B1 = 91 à 150, B2 = 151 à 220, C1 = 221 à 290.</p></div></section>
<section class="section"><div class="container">
<div class="catalog-tools"><input class="search-input" type="search" placeholder="Chercher une notion (ex. passif, used to, conditionnel)" data-search aria-label="Chercher une notion"><select class="filter-select" data-filter aria-label="Filtrer par niveau"><option value="all">Tous les niveaux</option>{opts}</select></div>
{''.join(blocks)}
</div></section>"""
    write("parcours/index.html", page(f"Parcours · {SITE}", body, 1, "parcours/"))


def build_notion(i, n):
    lvl = NIV[n["niveau"]]
    regle = "".join(f"<li>{e(r)}</li>" for r in n["regle"])
    ex = "".join(f'<li><span lang="en">{e(a)}</span><br><span class="muted">{e(b)}</span></li>' for a, b in n["exemples"])
    mots = "".join(
        f'<tr><td><a href="{cambridge(w)}" target="_blank" rel="noopener" lang="en" title="Écouter sur Cambridge Dictionary">{e(w)} 🔊</a></td>'
        f'<td lang="en">{e(s)}</td><td>{e(fr)}</td></tr>' for w, s, fr in n["mots"])
    exo = "".join(f"<li>{e(q)}</li>" for q in n["exercice"])
    cor = "".join(f"<li>{e(c)}</li>" for c in n["corrige"])
    prev = NOTIONS[i - 1] if i > 0 else None
    nxt = NOTIONS[i + 1] if i + 1 < len(NOTIONS) else None
    pn = '<div class="pager">'
    pn += f'<a class="button button-outline" href="../{slug(prev["n"])}/">← {prev["n"]}. {e(prev["titre"])}</a>' if prev else "<span></span>"
    pn += f'<a class="button button-outline" href="../{slug(nxt["n"])}/">{nxt["n"]}. {e(nxt["titre"])} →</a>' if nxt else "<span></span>"
    pn += "</div>"
    body = f"""<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../../">Accueil</a> / <a href="../../parcours/#{n['niveau']}">Parcours {n['niveau']}</a> / Notion {n['n']}</div>
<span class="eyebrow">{n['niveau']} · {e(lvl['nom'])} · Notion {n['n']}</span><h1>{e(n['titre'])}</h1><p>{e(n['intro'])}</p></div></section>
<section class="section"><div class="container lesson-layout"><article class="lesson-content">
<h2>La règle</h2><ul>{regle}</ul>
<div class="formula" lang="en">{e(n['formule'])}</div>
<h2>Exemples</h2><ul class="examples">{ex}</ul>
<h2>Cinq mots à retenir</h2><p class="muted">Clique sur un mot pour écouter sa prononciation britannique et américaine.</p>
<div class="table-wrap"><table class="words"><thead><tr><th>Mot</th><th>En contexte</th><th>Sens</th></tr></thead><tbody>{mots}</tbody></table></div>
<h2>Exercice</h2><ol>{exo}</ol>
<details class="answer"><summary>Voir la correction</summary><ol>{cor}</ol></details>
<div class="notice"><strong>Piège à éviter :</strong> {e(n['piege'])}</div>
{pn}
</article>
<aside class="lesson-aside"><span class="tag">Niveau {n['niveau']}</span><h3>En bref</h3>
<p><strong>Notion</strong><br>{n['n']} · {e(n['titre'])}</p>
<p><strong>Méthode</strong><br>Lis la règle, dis les exemples à voix haute, fais l’exercice sans regarder, puis vérifie.</p>
<button class="button button-dark" type="button" data-print>Imprimer le mémo</button>
<a class="button button-outline" href="../../parcours/#{n['niveau']}">Toutes les notions {n['niveau']}</a></aside>
</div></section>"""
    write(f"notions/{slug(n['n'])}/index.html", page(f"{n['n']}. {n['titre']} · {SITE}", body, 2, desc=n["intro"]))


def build_actus():
    items = json.loads((ROOT / "data" / "actualites.json").read_text(encoding="utf-8"))
    items.sort(key=lambda x: x["date"], reverse=True)
    for it in items:
        assert it["pays"] in PAYS, f"pays inconnu : {it['pays']}"
        assert it["url"].startswith("https://"), f"lien non sécurisé : {it['url']}"
    tabs = '<button class="tab" type="button" role="tab" data-tab="tout" aria-selected="true">Tout</button>' + "".join(
        f'<button class="tab" type="button" role="tab" data-tab="{k}" aria-selected="false">{e(v)}</button>' for k, v in PAYS.items())
    cards = "".join(
        f'<article class="card news" data-pays="{it["pays"]}"><div class="card-top"><span class="tag">{e(PAYS[it["pays"]])}</span><span class="muted small">{date_fr(it["date"])}</span></div>'
        f'<h3>{e(it["titre"])}</h3><a class="text-link" href="{e(it["url"])}" target="_blank" rel="noopener">Lire la source : {e(it["source"])} ↗</a></article>'
        for it in items)
    body = f"""<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../">Accueil</a> / Actualités</div>
<span class="eyebrow">Actualités</span><h1>Le monde, et ton pays.</h1><p>Les faits importants servis dans la lettre, avec leur source. Choisis un onglet pour ne voir qu’un pays ou une région ; ton choix est retenu sur cet appareil.</p></div></section>
<section class="section"><div class="container">
<div class="tabs" role="tablist" aria-label="Choisir un pays">{tabs}</div>
<p class="empty-state" data-empty hidden>Pas encore d’actualité pour ce pays. Elles arrivent au fil des éditions.</p>
<div class="grid-2 news-grid">{cards}</div>
<p class="muted small">Les titres sont des résumés en français ; le détail, les chiffres et le contexte sont dans l’article source.</p>
</div></section>"""
    write("actualites/index.html", page(f"Actualités · {SITE}", body, 1, "actualites/"))


def build_videos():
    vids = json.loads((ROOT / "data" / "videos.json").read_text(encoding="utf-8"))
    by_n = {n["n"]: n for n in NOTIONS}
    cards = []
    for v in vids:
        assert v["youtube_id"] and re.fullmatch(r"[A-Za-z0-9_-]{11}", v["youtube_id"]), f"identifiant YouTube invalide : {v}"
        link = f'<a class="text-link" href="../notions/{slug(v["notion"])}/">Notion {v["notion"]} : {e(by_n[v["notion"]]["titre"])} →</a>' if v.get("notion") in by_n else ""
        cards.append(f'<article class="card video"><div class="video-frame"><iframe src="https://www.youtube-nocookie.com/embed/{v["youtube_id"]}" title="{e(v["titre"])}" loading="lazy" allowfullscreen></iframe></div><h3>{e(v["titre"])}</h3>{link}</article>')
    grid = f'<div class="grid-2">{"".join(cards)}</div>' if cards else '<p class="empty-state">Les premières vidéos arrivent bientôt : une notion expliquée en quelques minutes, avec la page du site pour s’entraîner.</p>'
    body = f"""<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../">Accueil</a> / Vidéos</div>
<span class="eyebrow">Vidéos</span><h1>Voir, écouter, répéter.</h1><p>Chaque vidéo explique une notion en quelques minutes. La page de la notion te permet ensuite de t’entraîner et de vérifier tes réponses.</p></div></section>
<section class="section"><div class="container">{grid}</div></section>"""
    write("videos/index.html", page(f"Vidéos · {SITE}", body, 1, "videos/"))


def build_about():
    body = f"""<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="../">Accueil</a> / À propos</div>
<span class="eyebrow">À propos</span><h1>Pourquoi ce site ?</h1><p>Apprendre l’anglais de A1 à C1, une notion à la fois. Les leçons de la lettre « Grandir chaque jour » se perdaient dans les boîtes mail : ici, elles sont rangées, numérotées et toujours accessibles, en texte et bientôt en vidéo.</p></div></section>
<section class="section"><div class="narrow lesson-content">
<h2>La méthode</h2><ul>
<li><strong>Une notion = deux jours</strong> (trois pour les plus difficiles) : découvrir, puis produire ses propres phrases.</li>
<li><strong>Révisions espacées</strong> : chaque notion revient trois jours, sept jours puis trente jours plus tard.</li>
<li><strong>Des mots en contexte</strong> : chaque mot est donné dans une phrase utile, avec un lien pour l’écouter.</li>
<li><strong>Corriger pour progresser</strong> : fais l’exercice sans regarder, puis compare avec la correction.</li></ul>
<h2>Les niveaux</h2><p>Les niveaux suivent le Cadre européen commun de référence (CECR) : A1 et A2 (utilisateur élémentaire), B1 et B2 (utilisateur indépendant), C1 (utilisateur expérimenté).</p>
<h2>Les sources</h2><p>La prononciation renvoie au <a class="text-link" href="https://dictionary.cambridge.org/" target="_blank" rel="noopener">Cambridge Dictionary</a>. Chaque actualité renvoie à son article d’origine. Les contenus sont rédigés avec l’aide de l’IA Claude ; signale toute erreur en répondant à la lettre.</p>
<h2>Vie privée</h2><p>Ce site ne contient aucune donnée sur les abonnés et ne dépose aucun cookie. Seul ton choix d’onglet dans les actualités est retenu, dans ton navigateur.</p>
</div></section>"""
    write("a-propos/index.html", page(f"À propos · {SITE}", body, 1, "a-propos/"))


def build_assets():
    css = (ROOT / "src" / "base.css").read_text(encoding="utf-8") + (ROOT / "src" / "extra.css").read_text(encoding="utf-8")
    write("assets/css/main.css", css)
    write("assets/js/site.js", (ROOT / "src" / "site.js").read_text(encoding="utf-8"))
    write(".nojekyll", "")


def main():
    check()
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir()
    build_assets()
    build_home()
    build_parcours()
    for i, n in enumerate(NOTIONS):
        build_notion(i, n)
    build_videos()
    build_actus()
    build_about()
    print(f"OK : {len(NOTIONS)} notions, site généré dans docs/")


if __name__ == "__main__":
    main()
