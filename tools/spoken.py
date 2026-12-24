#!/usr/bin/env python3
"""Turn a written example into the sentence a voice should read (used by tools/build.py for the Listen buttons).

Lesson examples carry marks made for the eye: "(US)", "✗", "→", "7.15", "2 p.m.", "£12.50". The recorded voice must
not read them aloud, and must never read a sentence marked as wrong (✗).

    python3 tools/spoken.py     # runs the checks at the bottom of this file
"""
from __future__ import annotations

import re

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen").split()
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def two(n: int) -> str:
    return ONES[n] if n < 20 else TENS[n // 10] + (f"-{ONES[n % 10]}" if n % 10 else "")


def year(n: int) -> str:
    hi, lo = divmod(n, 100)
    if 2000 <= n <= 2009:
        return "two thousand" + (f" and {ONES[lo]}" if lo else "")
    if lo == 0:
        return f"{two(hi)} hundred"
    return f"{two(hi)} {'oh ' if lo < 10 else ''}{two(lo)}"


def clock(h: str, m: str) -> str:
    mm = int(m)
    return two(int(h)) + ("" if mm == 0 else f" {'oh ' if mm < 10 else ''}{two(mm)}")


def _money(m: re.Match) -> str:
    unit = {"£": "pounds", "€": "euros", "$": "dollars"}[m[1]]
    return f"{m[2]} {unit}" + (f" {two(int(m[3]))}" if m[3] else "")


def _stress(m: re.Match) -> str:
    """Capitals that show the stressed syllable (reserVAtion, BROther): a voice would spell them out."""
    word = m[0]
    return word.lower() if len(re.findall(r"[a-z]", word)) > 1 and re.search(r"[A-Z]{2}", word) else word


def spoken(text: str) -> str:
    """The text to read aloud, or "" when nothing should be read."""
    s = " ".join(text.split())
    s = re.sub(r"[\w.]+@\w+\.\w+:\s*", "", s)                       # an address followed by its spelling
    s = s.replace("(…)", "…")                                        # words the listener did not catch
    s = re.sub(r"\s*\([^)]*\)", "", s)                               # (US), (that), (2022)
    s = re.sub(r"\s*[✓↗↘]", "", s)
    parts = [p.strip() for p in re.split(r"\s*(?:→|=|\s/)\s+", s)]
    s = " ".join(re.sub(r"(?<=[^.!?…”✗])$", ".", p) if len(parts) > 1 else p for p in parts if p and "✗" not in p)
    s = re.sub(r"[“”«»]", "", s).replace("’", "'")
    s = re.sub(r"[A-Za-z]+", _stress, s)
    s = re.sub(r"\bet al\.?", "and colleagues", s)
    s = re.sub(r"\border [nN]o\. (\d)", r"order number \1", s)
    s = re.sub(r"\b(\d{1,2})[.:](\d{2})\b(?!\d|\s*(?:kilos|%))(?<![£€$]\d\d.\d\d)(?<![£€$]\d.\d\d)", lambda m: clock(m[1], m[2]), s)
    s = re.sub(r"([£€$])\s?(\d+)(?:\.(\d{2}))?", _money, s)
    s = re.sub(r"\s*°C\b", " degrees Celsius", s)
    s = re.sub(r"\s*%", " percent", s)
    s = re.sub(r"(?<![\d,.])(1[5-9]\d\d|20[0-4]\d)(?![\d%])(?!,\d)", lambda m: year(int(m[1])), s)
    s = re.sub(r"(\d),(\d{3})\b", r"\1\2", s)
    s = re.sub(r"\b([ap])\.m\.(?=\s+[A-Z]|$)", lambda m: f"{m[1].upper()}M.", s)
    s = re.sub(r"\b([ap])\.m\.", lambda m: f"{m[1].upper()}M", s)
    s = re.sub(r"\s+—\s+", " — ", s)
    s = re.sub(r"\s+([.,;:?!])", r"\1", " ".join(s.split())).strip()
    return s if re.search(r"[A-Za-z]", s) else ""


if __name__ == "__main__":
    CASES = {
        "The bus leaves at 7.15.": "The bus leaves at seven fifteen.",
        "I've just seen your message. (UK)": "I've just seen your message.",
        "I'm looking for a job. ✓ / I'm looking for a work. ✗": "I'm looking for a job.",
        "Are you agree? ✗ → Do you agree? ✓": "Do you agree?",
        "She was born in 1998.": "She was born in nineteen ninety-eight.",
        "In 2023, exports rose by 4 %; in 2024, by 7 %.": "In twenty twenty-three, exports rose by 4 percent; in twenty twenty-four, by 7 percent.",
        "The ticket is £12.50.": "The ticket is 12 pounds fifty.",
        "You can check in from 2 p.m.": "You can check in from 2 PM.",
        "At 9 p.m. yesterday, I was watching the news.": "At 9 PM yesterday, I was watching the news.",
        "The baby weighs 3.2 kilos.": "The baby weighs 3.2 kilos.",
        "She left Paris in 2018.": "She left Paris in twenty eighteen.",
        "I'll never forget 2020, when we all stayed at home.": "I'll never forget twenty twenty, when we all stayed at home.",
        "They needn't have printed 2,000 brochures.": "They needn't have printed 2000 brochures.",
        "I know the 1998 floods.": "I know the nineteen ninety-eight floods.",
        "Chen et al. (2022) report similar results in Kenya.": "Chen and colleagues report similar results in Kenya.",
        "“Do you speak French?” → She asked me if I spoke French.": "Do you speak French? She asked me if I spoke French.",
        "I love cooking. / I love to cook.": "I love cooking. I love to cook.",
        "I said fifTEEN, not FIFty.": "I said fifteen, not fifty.",
        "It costs (…) euros. (UK)": "It costs … euros.",
        "Two CVs and a PhD.": "Two CVs and a PhD.",
        "Water boils at 100 °C.": "Water boils at 100 degrees Celsius.",
    }
    bad = [(k, spoken(k), v) for k, v in CASES.items() if spoken(k) != v]
    for b in bad:
        print("DIFFERENT", b)
    print("OK" if not bad else f"{len(bad)} problem(s)")
    raise SystemExit(bool(bad))
