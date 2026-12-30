#!/usr/bin/env python3
"""Validate bilingual Speak catalogue parity and publication completeness."""
import importlib.util
from pathlib import Path

from speaking import build_catalogue, validate_catalogue

ROOT = Path(__file__).resolve().parent


def load_themes(lang):
    path = ROOT / "data" / lang / "espaces.py"
    spec = importlib.util.spec_from_file_location(f"{lang}_speaking_espaces", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.THEMES


def main():
    fr = build_catalogue(load_themes("fr"), "fr")
    en = build_catalogue(load_themes("en"), "en")
    validate_catalogue(fr)
    validate_catalogue(en)
    fr_ids = [x["id"] for x in fr["topics"]]
    en_ids = [x["id"] for x in en["topics"]]
    assert fr_ids == en_ids, "FR/EN topic IDs or order differ"
    assert len(fr["categories"]) == len(en["categories"]) == 6
    assert len(fr_ids) == len(en_ids) == 42
    published = lambda cat: {(topic["id"], level) for topic in cat["topics"] for level, unit in topic["levels"].items() if unit["status"] == "published"}
    assert published(fr) == published(en), "FR/EN published units differ"
    missing = [topic["id"] for topic in fr["topics"] if not any(u["status"] == "published" for u in topic["levels"].values())]
    assert not missing, f"Topics without any complete unit: {missing}"
    import json, re
    for cat in (fr, en):
        for topic in cat["topics"]:
            for level, unit in topic["levels"].items():
                if unit["status"] != "published":
                    continue
                text = json.dumps(unit, ensure_ascii=False)
                abbr = re.findall(r"\b(sb|sth|sbd|smb|smth|qqn|qqch|qch)\b", text)
                assert not abbr, f"Abbreviation {abbr} in {topic['id']} {level}"
                assert len(unit["dialogue"]) >= 4 and len(unit["vocabulary"]) >= 5 and len(unit["outcomes"]) >= 3, f"Thin unit {topic['id']} {level}"
                assert all(len(row) == 3 for row in unit["vocabulary"]), f"Bad vocabulary row in {topic['id']} {level}"
    assert fr["entry_point"]["id"] == en["entry_point"]["id"] == "start-from-zero"
    print(f"OK: FR/EN parity · 6 universes · 42 topics · {len(published(fr))} complete units, every topic has at least one")


if __name__ == "__main__":
    main()
