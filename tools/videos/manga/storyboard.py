#!/usr/bin/env python3
"""Draft the manga storyboard of a lesson video from the lesson's validated content (charter, section 2).

    python3 tools/videos/manga/storyboard.py a1-001 [a1-002 ...]      (or: a1 / a2 for a whole level)

Writes tools/videos/manga/storyboards/<id>.json (read by the render engine) and <id>.md (for the review by the
other Claude account and by JG). Voice and screen are in English; a few short French notes may appear on screen
("aide_fr": the rule's title and the reason of each mistake), never spoken (JG, 2026-12-14). Content comes from
tools/data/en/lessons/<id>.json and, for those notes, tools/data/fr/lessons/<id>.json: nothing is invented. A draft is then polished by hand; a polished storyboard has "etat": "relu-auteur".
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "tools/data"
OUT = Path(__file__).resolve().parent / "storyboards"
CASTING = json.loads((Path(__file__).resolve().parent / "casting.json").read_text(encoding="utf-8"))
SITE = "https://johngab7.github.io/JG-s-Learning-English"
OPENING = "Hello! Let's make English clearer, more natural, and easier to use in everyday life."
SIGNATURE = "JG's Learning English. Clear English. For everyone."
WPM = 140                      # speaking rate used to estimate durations (Kokoro, slowed a little)
ABBREV = re.compile(r"\b(sb|sth|smb|qqn|qqch)\b", re.I)


def load(lang: str, lid: str) -> dict:
    return json.loads((DATA / lang / "lessons" / f"{lid}.json").read_text(encoding="utf-8"))


def secs(text: str) -> float:
    return round(len(text.split()) * 60 / WPM, 1)


IPA_SAID = {"s": "an s sound", "z": "a z sound", "ɪz": "an extra syllable, iz", "t": "a t sound", "d": "a d sound",
            "ɪd": "an extra syllable, id", "θ": "a soft th sound", "ð": "a voiced th sound", "ə": "a short uh sound",
            "h": "an h sound", "w": "a w sound", "v": "a v sound", "ŋ": "an ng sound"}
LETTER = {"p": "p", "b": "b", "t": "t", "d": "d", "k": "k", "g": "g", "f": "f", "v": "v", "s": "s", "z": "z",
          "ʃ": "sh", "tʃ": "ch", "dʒ": "j", "m": "m", "n": "n", "l": "l", "r": "r", "h": "h", "w": "w", "j": "y",
          "ɪd": "id", "ɪz": "iz"}
IPA = re.compile(r"\s*/([^/\s\d()][^/\d()]{0,25}?)/")


def spoken(text: str) -> str:
    """What the voice reads. Phonetic symbols stay on screen: after "like", "as" or "sounds" they become words
    (an s sound, an extra syllable, iz...) or are voiced as phonemes (⟦aɪm⟧), elsewhere they are dropped. Board symbols are said with words."""
    def ipa(m: re.Match) -> str:
        before = text[:m.start()].rstrip().lower()
        after = text[m.end():m.end() + 2]
        k = m.group(1).strip("ː")
        last = re.findall(r"[a-zà-ÿ'’-]+$", before)
        if last and last[0] not in ("like", "as", "sounds", "sound", "is", "pronounced", "say", "after", "or", "and",
                                          "usually", "often", "also", "only", "then", "becomes"):
            return ""                                    # transcription of the word just before: screen only
        if after.startswith(",") or re.search(r"(,|:|\(|\bafter|\bor|\band)$", before):
            return " " + LETTER[k] if k in LETTER else f" ⟦{m.group(1)}⟧"   # a list of sounds: "after p, k, f..."
        if re.search(r"(like|as|sounds?|is|pronounced|say|usually|often|also|only|then|becomes|≈)$", before):
            k = m.group(1).strip("ː")
            return " " + IPA_SAID[k] if k in IPA_SAID else f" ⟦{m.group(1)}⟧"   # the engine voices ⟦…⟧ as phonemes
        return ""
    t = IPA.sub(ipa, text).replace("≈", "sounds like")
    t = re.sub(r"\b(?:sounds like|is pronounced|is)\s+⟦[^⟧]*⟧\s*[,:]?\s*(?:like|rhymes with)\s+", "rhymes with ", t)
    t = re.sub(r"\b(?:sounds like|is pronounced|is)\s+⟦[^⟧]*⟧\s*[,:]\s*the word\s+", "sounds like the word ", t)
    t = t.replace("[", "").replace("]", "")
    t = re.sub(r"\s*→\s*", ", so ", t)
    t = re.sub(r"\s*=\s*", " means ", t)
    t = re.sub(r"\s*\+\s*", " plus ", t)
    t = t.replace(" · ", ", ").replace("·", ",")
    t = re.sub(r"\s+/\s+", " or ", t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"([.!?])[.]+", r"\1", t)          # "you.." -> "you."
    t = re.sub(r"\?\.", "?", t)
    t = re.sub(r",\s*([.!?])", r"\1", t)
    t = re.sub(r"\s*…\s*\?", "?", t)
    t = re.sub(r"([.!?]\s+[“\"‘]?)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    return re.sub(r"\s{2,}", " ", t).strip()


def model_words(tip: str) -> list[str]:
    """Words John says again, slowly, before the repeat pause (principal's review, 2026-12-14): the quoted words
    of the tip, else the short list after the last colon (worked, stopped, watched)."""
    clean = re.sub(r"/[^/]*/", "", tip)
    out = [q.strip(" .,") for q in re.findall(r"[“\"]([^”\"]{1,30})[”\"]", clean)]
    if not out and ":" in clean:
        tail = clean.rsplit(":", 1)[1]
        tail = re.sub(r"\([^)]*\)", "", tail).split(".")[0]
        out = [w.strip() for w in re.split(r",| or | and ", tail) if 0 < len(w.split()) <= 3]
        if any(re.match(r"(?i)(only|after|before|in|on|at|with|when|if)\b", w) or len(w) < 2 for w in out):
            out = []
    seen, res = set(), []
    for w in out:
        k = w.lower()
        if re.search(r"[a-z][A-Z]|[A-Z]{2}[a-z]", w):      # stress in capitals (WORking, caNAdian): plain for the voice
            w = w.lower()
        if w and k not in seen and not re.search(r"[ɐ-ʯθðŋəː/|…]", w) and not re.match(r"(?i)(-|a short|a long)", w):
            seen.add(k)
            res.append(w[:1].upper() + w[1:])
    return res[:5]


def bare(x: str) -> str:
    """A value inserted into a sentence: no final full stop (avoids "verb?." or "you..")."""
    return str(x).strip().rstrip(".")


def sentence(x: str) -> str:
    x = str(x).strip()
    return x if x[-1:] in ".!?" else x + "."


def line(who: str, say: str, pose: str = "neutre", **extra) -> dict:
    said = spoken(say)
    said = re.sub(r"^([“\"‘']*)([a-z])", lambda m: m.group(1) + m.group(2).upper(), said)  # capital letter first
    d = {"qui": who, "dit": said, "pose": pose, "duree": secs(say)}
    if re.search(r"(,\s*,|:\s*,|\(\s*,)", d["dit"]) or (IPA.search(say) and re.search(r"(\blike|≈)\s*[.,:;]", d["dit"])):
        raise SystemExit(f"broken spoken line (a phonetic symbol was dropped): {d['dit']}")
    if d["dit"] != say:
        d["ecrit"] = say
    d.update(extra)
    return d


def sprite_for(name: str) -> str:
    for sprite, names in CASTING["secondaires"].items():
        if name in names:
            return sprite
    return "?"


def video_names(dlg: dict) -> dict:
    """Dialogue names used in the video (casting.json, prenoms_video): speakers and the same names in the lines."""
    m = CASTING.get("prenoms_video", {})
    if not dlg or not m:
        return dlg
    sub = lambda t: re.sub(r"\b(" + "|".join(map(re.escape, m)) + r")\b", lambda x: m[x.group(1)], t)  # noqa: E731
    return {"contexte": sub(dlg.get("contexte", "")),
            "lignes": [[m.get(n, n), sub(t), sub(note)] for n, t, note in dlg.get("lignes", [])]}


def cast_sprites(names) -> dict:
    """Sprite per speaker; two speakers never share a sprite (the second takes the next free one of the same pool)."""
    out, used = {}, set()
    pools = CASTING.get("pools", {})
    for n in names:
        sp = sprite_for(n)
        if sp in used:
            pool = next((v for v in pools.values() if sp in v), [])
            sp = next((x for x in pool[pool.index(sp) + 1:] + pool if x not in used), sp)
        used.add(sp)
        out[n] = sp
    return out


def end_page() -> dict:
    """Last page (JG, 2026-12-14): no link in the video. A question for the comments, where to find more
    (full lesson, audio, exercises: link in the description), like, share, subscribe, then the signature."""
    return {"type": "fin", "lignes": [
        line("john", "Now it's your turn: write one sentence with today's rule in the comments. We read every comment.", "explique"),
        line("marvette", "Want more practice? On our website, you'll find the full lesson with audio, more exercises and review cards. The link is in the description.", "presente"),
        line("john", "If this lesson helped you, like the video, share it with a friend, and subscribe so you don't miss the next lesson.", "pouce"),
        line("marvette", SIGNATURE, "salue"),
    ], "ecran": {"logo": True}}


def examples(en: dict) -> list[list[str]]:
    out = []
    for s in en["sections"]:
        out += s.get("exemples", [])
    if len(out) < 3:
        for s in en["sections"]:
            for row in s.get("tableau", {}).get("lignes", []):
                out.append([row[-1], ""])
    return out[:6]


def build(lid: str) -> dict:
    en, fr = load("en", lid), load("fr", lid)
    level = en["niveau"]
    dlg = video_names(en.get("dialogue", {}))
    cast = list(dict.fromkeys(who for who, *_ in dlg.get("lignes", [])))
    url = f"{SITE}/en/lessons/{lid}/"
    pages = []

    # 1. Hook (about 30 s): the learner is stuck in a real situation and makes the classic mistake
    wrong, right, why = en["erreurs"][0]
    pages.append({"type": "accroche", "decor": dlg.get("contexte", ""), "lignes": [
        line("john", OPENING, "salue"),
        line("apprenante", wrong, "inquiete", bulle="erreur"),
        line("marvette", f"Almost! Today's lesson: {en['titre']}.", "presente"),
        line("john", f"By the end of this video, you can say it right: {sentence(right)}", "pouce"),
    ], "ecran": {"titre": en["titre"], "niveau": level, "numero": en["n"]}})

    # 2. The rule, formally first (RULE banner, chalkboard)
    first = en["sections"][0]
    pages.append({"type": "regle", "decor": "salle de classe, tableau à la craie", "lignes": [
        line("marvette", first["texte"][0], "presente"),
        line("john", f"Look at the board. {sentence(en['formule'])}", "explique"),
    ], "ecran": {"bandeau": "RULE", "craie": en["formule"], "titre": first["titre"], "aide_fr": fr["sections"][0]["titre"]}})

    # 3. Intuition in vector graphics: the table builds itself line by line, key parts light up in gold
    tab = next((s["tableau"] for s in en["sections"] if s.get("tableau")), None)
    if tab:
        pages.append({"type": "intuition", "animation": "tableau-construit", "lignes": [
            line("john", " ".join(sentence(r[-1]) for r in tab["lignes"][:5]), "montre"),
        ], "ecran": {"entetes": tab["entetes"], "lignes": tab["lignes"], "or": "colonne-forme"}})

    # 2b. Each part of the lesson, explained in turn (text from the lesson, with its first examples)
    for sec in en["sections"][1:]:
        ls = [line("marvette" if j % 2 else "john", t, "explique") for j, t in enumerate(sec["texte"][:2])]
        if sec.get("note"):
            ls.append(line("john", sec["note"], "reflechi"))
        pages.append({"type": "partie", "lignes": ls, "ecran": {"titre": sec["titre"], "tableau": sec.get("tableau")}})

    # 4. Up to six worked examples in context, one per panel, two voices (JG, 2026-12-14: longer, more examples)
    for i, (ex, note) in enumerate(examples(en)):
        who = "marvette" if i % 2 else "john"
        pages.append({"type": "exemple", "lignes": [line(who, ex, "explique")] + ([line("john" if who == "marvette" else "marvette", note, "presente")] if note else []),
                      "ecran": {"phrase": ex, "note": note}})

    # 5. Pronunciation: listen, then a pause so the viewer repeats too
    for tip in en.get("prononciation", [])[:4]:
        models = model_words(tip)
        rep = "Your turn. Repeat after me: " + ". ".join(models) + "." if models else "Your turn. Repeat after me."
        pages.append({"type": "prononciation", "lignes": [line("marvette", tip, "ecoute"), line("john", rep, "explique", pause=4)],
                      "ecran": {"conseil": tip}})

    # 5b. Words of the lesson, in context (all of them, up to ten)
    for w, ex, meaning in en.get("mots", [])[:10]:
        pages.append({"type": "mot", "lignes": [line("john", f"{w}. {ex}", "explique"), line("marvette", f"{w} means {meaning}.", "presente")],
                      "ecran": {"mot": w, "exemple": ex, "sens": meaning}})

    # 6. Frequent mistakes: wrong sentence, OOPS! stamp, correction right below (never the mistake alone)
    for (wrong, right, why), fr_err in zip(en["erreurs"][:5], fr["erreurs"][:5]):
        pages.append({"type": "erreur", "lignes": [
            line("apprenante", wrong, "explique"),
            line("john", f"Oops! Say: {sentence(right)}", "montre", tampon="OOPS!"),
            line("marvette", why, "presente"),
        ], "ecran": {"faux": wrong, "juste": right, "pourquoi": why, "aide_fr": fr_err[2]}})

    # 7. Mini comic dialogue, then shadowing (the viewer imitates)
    if dlg:
        pages.append({"type": "dialogue", "decor": dlg["contexte"], "personnages": cast_sprites(cast),
                      "lignes": [line(n, t, "neutre", note=note) for n, t, note in dlg["lignes"]]})
        pages.append({"type": "shadowing", "personnages": cast_sprites(cast), "lignes": [line("marvette", "Now listen again and say each line with them.", "ecoute")]
                      + [line(n, t, "neutre", pause=round(secs(t) + 1, 1)) for n, t, _ in dlg["lignes"][:4]]})

    # 8. Your turn: two exercises of the lesson, three questions each, a countdown, then the answer
    #    (no homework in the video: the other exercises stay on the site)
    for exo in [x for x in en["exercices"] if len(x.get("items", [])) >= 2][:2]:
        for k, (q, a) in enumerate(exo["items"][:3]):
            ask = ([line("marvette", f"Your turn. {sentence(exo['consigne'])}", "presente")] if k == 0 else []) + \
                  [line("john", q.replace("___", "…"), "reflechi", pause=5)]
            pages.append({"type": "a-toi", "consigne": exo["consigne"], "lignes": ask + [line("marvette", f"The answer is “{bare(a)}”.", "pouce")],
                "ecran": {"question": q, "reponse": a, "compte_a_rebours": 5}})

    # 9. Summary, question to the audience, call to action, signature and logo
    pages.append({"type": "a-retenir", "lignes": [line("marvette", t, "presente") for t in en["a_retenir"][:4]],
                  "ecran": {"bandeau": "REMEMBER", "points": en["a_retenir"][:4]}})
    pages.append(end_page())

    total = round(sum(l["duree"] + l.get("pause", 0) for p in pages for l in p["lignes"]) + 3 * len(pages), 0)
    short = [p for p in pages if p["type"] in ("accroche", "regle")] + [next(p for p in pages if p["type"] == "erreur")] + \
            ([next(p for p in pages if p["type"] == "dialogue")] if dlg else [])
    sb = {"id": lid, "niveau": level, "numero": en["n"], "titre": en["titre"], "etat": "brouillon-genere",
          "duree_estimee_s": total, "personnages_secondaires": cast_sprites(cast), "pages": pages,
          "short": [pages.index(p) for p in short], "lien": url}
    text = json.dumps(sb, ensure_ascii=False)
    if ABBREV.search(text):
        raise SystemExit(f"{lid}: abbreviation found (charter, section 6)")
    return sb


def markdown(sb: dict) -> str:
    m = [f"# {sb['id'].upper()} · {sb['titre']}", "",
         f"Niveau {sb['niveau']} · durée estimée {int(sb['duree_estimee_s'] // 60)} min {int(sb['duree_estimee_s'] % 60):02d} s · état : {sb['etat']}", ""]
    sec = sb["personnages_secondaires"]
    if sec:
        m.append("Personnages du dialogue : " + ", ".join(f"{n} → `{s}`" for n, s in sec.items()) + "\n")
    for i, p in enumerate(sb["pages"], 1):
        m.append(f"## Page {i} · {p['type']}" + (" (Short)" if i - 1 in sb["short"] else ""))
        if p.get("decor"):
            m.append(f"*Décor : {p['decor']}*")
        for l in p["lignes"]:
            who = CASTING["animateurs"].get(l["qui"], {}).get("nom") or ("Apprenante" if l["qui"] == "apprenante" else l["qui"])
            extra = "".join(f" [{k} : {l[k]}]" for k in ("tampon", "pause") if k in l)
            m.append(f"- **{who or 'Apprenante'}** ({l['pose']}) : {l['dit']}{extra}")
        if p.get("ecran"):
            m.append(f"- *Écran* : `{json.dumps(p['ecran'], ensure_ascii=False)[:300]}`")
        m.append("")
    return "\n".join(m)


def main(args: list[str]) -> None:
    ids = []
    for a in args:
        if a.startswith("--"):
            continue
        ids += sorted(f.stem for f in (DATA / "en/lessons").glob(f"{a}-*.json")) if a in ("a1", "a2") else [a]
    OUT.mkdir(exist_ok=True)
    force = "--force" in args
    for lid in ids:
        old = OUT / f"{lid}.json"
        if not force and old.exists() and json.loads(old.read_text(encoding="utf-8")).get("etat") == "relu-auteur":
            print(f"{lid}: polished by hand (relu-auteur), kept; use --force to overwrite")
            continue
        sb = build(lid)
        (OUT / f"{lid}.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (OUT / f"{lid}.md").write_text(markdown(sb), encoding="utf-8")
        print(f"{lid}: {len(sb['pages'])} pages, about {sb['duree_estimee_s'] / 60:.1f} min, cast {sb['personnages_secondaires']}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["a1-001"])
