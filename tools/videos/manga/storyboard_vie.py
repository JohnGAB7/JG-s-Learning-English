#!/usr/bin/env python3
"""Storyboards of the series "English in Real Life": one long video (35 to 40 min) per block of notions, applied to
every part of daily life (JG, 2026-12-24, 22:10 and 22:17 Brussels). Plan: /mnt/project-files/videos-vie-quotidienne/PLAN-SERIE.md.

    python3 tools/videos/manga/storyboard_vie.py present

Content is written by hand in tools/videos/manga/vie/<block>.py. The video is cut into chapters, each one its own
storyboard (<block id>-00, -01, ...), so render-videos.yml (parts=manga) renders them in parallel, one job per
chapter, well under the job time limit; the chapters are then joined into one video with YouTube chapters.
Same engine, same page types and same charter as the lesson videos; the engine itself is not changed.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import storyboard as sbm  # noqa: E402  (line, sentence, bare, end_page, markdown, ABBREV)

line, sentence, bare = sbm.line, sbm.sentence, sbm.bare


def load(block: str):
    spec = importlib.util.spec_from_file_location(f"vie_{block}", HERE / "vie" / f"{block}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def L(t: tuple, **extra) -> dict:
    who, say, pose = t
    return line(who, say, pose, **extra)


def table_page(titre: str, entetes, lignes, dit) -> dict:
    return {"type": "partie", "lignes": [L(x) for x in dit],
            "ecran": {"titre": titre, "tableau": {"entetes": entetes, "lignes": lignes}}}


def why_page(rows) -> dict:
    """Every verb of the scene and the reason for its tense; one voice line per row, so rows appear in rhythm."""
    dit = [("john", "Why this tense? Let's look at the scene again.", "montre")]
    for i, (phrase, why) in enumerate(rows):
        dit.append(("marvette" if i % 2 == 0 else "john", f"{sentence(phrase)} {why[:1].upper() + why[1:]}.", "explique"))
    return table_page("WHY THIS TENSE?", ["In the scene", "Why?"], rows, dit)


def rule_page(r: dict) -> dict:
    return {"type": "regle", "decor": "salle de classe, tableau à la craie", "lignes": [L(x) for x in r["dit"]],
            "ecran": {"bandeau": "RULE", "craie": r["craie"], "titre": r["titre"], "aide_fr": r["aide_fr"]}}


def mistake_page(e) -> dict:
    wrong, right, why, fr = e
    return {"type": "erreur", "lignes": [
        line("apprenante", wrong, "explique"),
        line("john", f"Oops! Say: {sentence(right)}", "montre", tampon="OOPS!"),
        line("marvette", why, "presente"),
    ], "ecran": {"faux": wrong, "juste": right, "pourquoi": why, "aide_fr": fr}}


def your_turn(consigne: str, items) -> list[dict]:
    pages = []
    for k, (q, a) in enumerate(items):
        ask = ([line("marvette", f"Your turn. {sentence(consigne)}", "presente")] if k == 0 else []) + \
              [line("john", q.replace("___", "…"), "reflechi", pause=5)]
        pages.append({"type": "a-toi", "consigne": consigne,
                      "lignes": ask + [line("marvette", f"The answer is “{bare(a)}”.", "pouce")],
                      "ecran": {"question": q, "reponse": a, "compte_a_rebours": 5}})
    return pages


def title_page(n: int, titre: str, decor: str = "") -> dict:
    say = f"Chapter {n}. {titre}." + (f" {sentence(decor)}" if decor else "")
    return {"type": "partie", "lignes": [line("marvette", say, "presente")],
            "ecran": {"titre": f"CHAPTER {n} · {titre.upper()}"}}


def chapter(n: int, c: dict) -> list[dict]:
    pages = [title_page(n, c["titre"], c["decor"]),
             {"type": "dialogue", "decor": c["decor"], "personnages": c["personnages"],
              "lignes": [L(x) for x in c["scene"]]},
             why_page(c["pourquoi"]),
             rule_page(c["regle"])]
    pages += [mistake_page(e) for e in c["erreurs"]]
    pages += your_turn(c["atoi"]["consigne"], c["atoi"]["items"])
    return pages


SAY = [(re.compile(r"no -s\b"), "no s"), (re.compile(r"(?<![\w-])-s\b"), "an s"), (re.compile(r"(?<![\w-])-ing\b"), "the i-n-g form"),
       (re.compile(r"\bverb-ing\b"), "verb with i-n-g"), (re.compile(r"\bbe \+ -ing\b"), "be plus i-n-g")]


def voiced(pages: list[dict]) -> None:
    """Endings written "-s" and "-ing" are read as words by the voice ("an s"); the screen keeps the written form."""
    for p in pages:
        for l in p["lignes"]:
            said = l["dit"]
            for rx, rep in SAY:
                said = rx.sub(rep, said)
            if said != l["dit"]:
                l.setdefault("ecrit", l["dit"])
                l["dit"] = said


def storyboard(bloc: dict, key: str, titre: str, pages: list[dict], cast: dict) -> dict:
    voiced(pages)
    total = round(sum(l["duree"] + l.get("pause", 0) for p in pages for l in p["lignes"]) + 3 * len(pages), 0)
    short = [i for i, p in enumerate(pages) if p["type"] == "dialogue"][:1] + \
            [i for i, p in enumerate(pages) if p["type"] == "regle"][:1] + \
            [i for i, p in enumerate(pages) if p["type"] == "erreur"][:1]
    sb = {"id": key, "serie": "English in Real Life", "bloc": bloc["id"], "niveau": bloc["niveau"],
          "numero": bloc["numero"], "titre": titre, "etat": "relu-auteur", "duree_estimee_s": total,
          "personnages_secondaires": cast, "pages": pages, "short": short}
    if sbm.ABBREV.search(json.dumps(sb, ensure_ascii=False)):
        raise SystemExit(f"{key}: abbreviation found (charter, section 6)")
    return sb


def build(block: str) -> list[dict]:
    m = load(block)
    b = m.BLOC
    out = []
    # 00: opening, John's day, the map of the present
    o, c = m.OUVERTURE, m.CARTE
    pages = [{"type": "accroche", "decor": "", "lignes": [L(x, **({"bulle": "erreur"} if x[0] == "apprenante" else {})) for x in o["accroche"]],
              "ecran": {"titre": b["titre"], "niveau": b["niveau"], "numero": b["numero"]}},
             table_page(o["journee"]["titre"].upper(), o["journee"]["entetes"], o["journee"]["lignes"], o["journee"]["dit"]),
             {"type": "regle", "lignes": [L(x) for x in c["dit"]],
              "ecran": {"bandeau": "RULE", "craie": c["craie"], "titre": c["titre"], "aide_fr": c["aide_fr"]}},
             table_page(c["tableau"]["titre"].upper(), c["tableau"]["entetes"], c["tableau"]["lignes"], c["tableau"]["dit"])]
    out.append(storyboard(b, f"{b['id']}-00", b["titre"], pages, {}))
    # 01 to 12: one chapter per part of life
    for n, ch in enumerate(m.CHAPITRES, 1):
        cast = {k: v for k, v in ch["personnages"].items() if v}
        out.append(storyboard(b, f"{b['id']}-{n:02d}", f"{b['titre']} · {ch['titre']}", chapter(n, ch), cast))
    # last: the traps, a quick check, the summary and the end
    z = m.BILAN
    n = len(m.CHAPITRES) + 1
    pages = [title_page(n, "Big check"),
             table_page(z["pieges"]["titre"].upper(), z["pieges"]["entetes"], z["pieges"]["lignes"], z["pieges"]["dit"])]
    pages += your_turn(z.get("consigne", "Quick check: put the verb in the right present."), z["quiz"])
    pages.append({"type": "a-retenir", "lignes": [line("marvette", t, "presente") for t in z["a_retenir"]],
                  "ecran": {"bandeau": "REMEMBER", "points": z["a_retenir"]}})
    end = sbm.end_page()
    end["lignes"][0] = line("john", z.get("fin", "Now it's your turn: write one sentence about your day in the comments, with both presents.") + " We read every comment.", "explique")
    pages.append(end)
    out.append(storyboard(b, f"{b['id']}-{n:02d}", f"{b['titre']} · Big check", pages, {}))
    return out


def build_phrases(block: str) -> list[dict]:
    """"Say it your way" (JG, 2026-12-24, 23:46): scenes and phrases to reuse, no grammar. One storyboard per
    situation, plus an opening (00) and the end (last)."""
    m = load(block)
    b = m.BLOC
    out = [storyboard(b, f"{b['id']}-00", b["titre"], [
        {"type": "accroche", "decor": "", "lignes": [L(x) for x in m.INTRO],
         "ecran": {"titre": b["titre"], "niveau": b["niveau"], "numero": b["numero"]}}], {})]
    for n, s in enumerate(m.SITUATIONS, 1):
        pages = [title_page(n, s["titre"], s["decor"]),
                 {"type": "dialogue", "decor": s["decor"], "personnages": s["personnages"], "lignes": [L(x) for x in s["scene"]]}]
        dit = [("marvette", "Make it yours. Here are the phrases from the scene, with other ideas.", "presente")]
        for i, (pattern, versions) in enumerate(s["modeles"]):
            dit.append(("john" if i % 2 == 0 else "marvette", versions, "explique"))
        pages.append(table_page("MAKE IT YOURS", ["Phrase", "Examples"], s["modeles"], dit))
        rep = [line("marvette", "Listen and repeat.", "ecoute")]
        rep += [line(who, say, "neutre", pause=round(sbm.secs(say) + 1.5, 1)) for who, say, _ in s["scene"]]
        pages.append({"type": "shadowing", "personnages": s["personnages"], "lignes": rep})
        for k, (q, parts) in enumerate(s["a_toi"]):
            full, a = q, " … ".join(parts)
            for x in parts:
                full = full.replace("___", x, 1)
            ask = ([line("marvette", "Your turn. Say it about your own life.", "presente")] if k == 0 else []) + \
                  [line("john", q.replace("___", "…"), "reflechi", pause=7)]
            pages.append({"type": "a-toi", "consigne": "Say it about your own life.",
                          "lignes": ask + [line("marvette", f"For example: {full}", "pouce")],
                          "ecran": {"question": q, "reponse": a, "compte_a_rebours": 7}})
        cast = {k: v for k, v in s["personnages"].items() if v}
        out.append(storyboard(b, f"{b['id']}-{n:02d}", f"{b['titre']} · {s['titre']}", pages, cast))
    end = sbm.end_page()
    end["lignes"][0] = line("john", "Now it's your turn: write one of today's phrases about your own life in the comments. We read every comment.", "explique")
    out.append(storyboard(b, f"{b['id']}-{len(m.SITUATIONS) + 1:02d}", b["titre"], [end], {}))
    return out


def main(args: list[str]) -> None:
    sbm.OUT.mkdir(exist_ok=True)
    for block in args or ["present"]:
        sbs = build_phrases(block) if block.startswith("phrases") else build(block)
        md = []
        for sb in sbs:
            (sbm.OUT / f"{sb['id']}.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            md.append(sbm.markdown(sb))
            print(f"{sb['id']}: {len(sb['pages'])} pages, about {sb['duree_estimee_s'] / 60:.1f} min")
        total = sum(sb["duree_estimee_s"] for sb in sbs)
        head = f"# {sbs[0]['titre']} (série English in Real Life)\n\n{len(sbs)} chapitres · durée estimée {total / 60:.0f} min\n\n"
        (sbm.OUT / f"{sbs[0]['bloc']}.md").write_text(head + "\n\n".join(md), encoding="utf-8")
        print(f"{sbs[0]['bloc']}: {len(sbs)} storyboards, about {total / 60:.1f} min in total")


if __name__ == "__main__":
    main(sys.argv[1:])
