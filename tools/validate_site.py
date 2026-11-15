#!/usr/bin/env python3
"""Check the generated site before publishing (standard library only, no network).

    python3 tools/validate_site.py

For every HTML page under docs/ (except the docs/docs/ redirects): lang fr|en, a title, a meta description,
exactly one <h1>, no duplicate id, every <img> has alt, and every local link / script / stylesheet / image
points to an existing file (and an existing #fragment on local pages). Exit code 1 on any problem.
"""
from __future__ import annotations

import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

DOCS = Path(__file__).resolve().parents[1] / "docs"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang, self.title, self.desc, self.h1 = "", "", "", 0
        self.ids, self.refs, self.noalt = [], [], 0
        self._t = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang") or ""
        elif tag == "title":
            self._t = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.desc = a.get("content") or ""
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "img" and "alt" not in a:
            self.noalt += 1
        for k in ("href", "src"):
            if a.get(k) and not (tag == "link" and a.get("rel") in ("preconnect", "alternate")):
                self.refs.append(a[k])

    def handle_endtag(self, tag):
        if tag == "title":
            self._t = False

    def handle_data(self, data):
        if self._t:
            self.title += data


def main() -> int:
    pages = [p for p in sorted(DOCS.rglob("*.html")) if not p.relative_to(DOCS).parts[:1] == ("docs",)]
    parsed: dict[Path, Page] = {}
    for p in pages:
        pp = Page()
        pp.feed(p.read_text(encoding="utf-8"))
        parsed[p] = pp
    problems = []
    for p, pp in parsed.items():
        r = p.relative_to(DOCS)
        if r.name != "index.html" and r.parts[0] not in ("lessons",):
            pass
        if pp.lang not in ("fr", "en"):
            problems.append(f"{r}: lang={pp.lang!r}")
        if not pp.title.strip():
            problems.append(f"{r}: empty <title>")
        if not pp.desc.strip():
            problems.append(f"{r}: no meta description")
        if pp.h1 != 1:
            problems.append(f"{r}: {pp.h1} <h1>")
        dup = [i for i, c in Counter(pp.ids).items() if c > 1]
        if dup:
            problems.append(f"{r}: duplicate id {dup[:3]}")
        if pp.noalt:
            problems.append(f"{r}: {pp.noalt} <img> without alt")
        for ref in pp.refs:
            u = urlsplit(ref)
            if u.scheme or ref.startswith("//") or ref.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            target = (p.parent / unquote(u.path)).resolve() if u.path else p
            if u.path and (target.is_dir() or u.path.endswith("/")):
                target = target / "index.html"
            if not target.exists():
                problems.append(f"{r}: broken link {ref}")
                continue
            if u.fragment and target.suffix == ".html":
                tp = parsed.get(target)
                if tp is not None and u.fragment not in tp.ids:
                    problems.append(f"{r}: missing #{u.fragment} in {target.relative_to(DOCS)}")
    for line in problems[:60]:
        print(line)
    print(f"{'FAIL' if problems else 'OK'}: {len(pages)} pages checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
