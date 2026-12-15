#!/usr/bin/env python3
"""Imports the newsletter's news into the site data.

Source: /mnt/project-files/grandir-chaque-jour/actualites-site.json (written by the sending thread before each slot,
in French). Each new item (by url and title) is added to tools/data/fr/actualites.json, and to tools/data/en/actualites.json
with "todo_en": true until its English title / summary are written. Prints the items that still need English.
"""
import json
import sys
from pathlib import Path

SRC = Path("/mnt/project-files/grandir-chaque-jour/actualites-site.json")
D = Path(__file__).resolve().parent / "data"
KEYS = ("date", "pays", "titre", "resume", "pourquoi", "source", "url", "lang")
PAYS = {"monde", "afrique", "belgique", "cameroun", "canada", "france"}
# Regions the site has no filter for are world news.
MONDE = {"europe", "moyen-orient", "asie", "ameriques", "amerique", "oceanie", "amerique-latine"}


def main():
    if not SRC.exists():
        print("no source file")
        return
    src = json.loads(SRC.read_text(encoding="utf-8"))
    # New = not yet in the French file, which keeps the source titles. Key = url + title:
    # one briefing url can carry several stories. The English file follows the French one.
    fr_items = json.loads((D / "fr" / "actualites.json").read_text(encoding="utf-8"))
    seen = {(it["url"], it["titre"].casefold()) for it in fr_items}   # casefold: a fixed capital letter is not a new item
    new = []
    for it in src:
        if it.get("pays") in MONDE:
            it = dict(it, pays="monde")
        key = (it.get("url"), str(it.get("titre", "")).casefold())
        if it.get("pays") not in PAYS or not str(it.get("url", "")).startswith("https://") or not it.get("titre") or key in seen:
            continue
        seen.add(key)
        new.append({k: it[k] for k in KEYS if it.get(k)})
    for lang in ("fr", "en"):
        p = D / lang / "actualites.json"
        items = json.loads(p.read_text(encoding="utf-8"))
        items += [dict(rec, todo_en=True) if lang == "en" else rec for rec in new]
        p.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{lang}: {len(new)} added")
    todo = [it for it in json.loads((D / "en" / "actualites.json").read_text(encoding="utf-8")) if it.get("todo_en")]
    print(f"{len(todo)} item(s) still need English in tools/data/en/actualites.json")
    sys.exit(0)


if __name__ == "__main__":
    main()
