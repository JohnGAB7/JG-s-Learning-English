# JG's Learning English

A guided English-learning library from A1 to C1, with self-paced lessons and a curated world-news desk.

## Product direction

This repository powers a static website. Learners can open lessons directly without relying on crowded email threads. Email remains a lightweight notification channel; the site is the canonical home for learning content.

## Main areas

- **Learning paths** — CEFR levels A1, A2, B1, B2 and C1.
- **Lessons** — one page per notion, with explanation, examples, vocabulary, audio links, practice, answer key and common mistakes.
- **News** — important world stories plus a country selector for country-focused coverage.
- **About** — method, editorial standards and how to use the platform.

## Initial lesson migration

The first migration set is based on lessons previously distributed by email:
- A1: 1–8
- A2: 41–48
- B1: 91–96
- B2: 151–157

Do not invent or silently rewrite source lessons. Import the original teaching content, then edit with a clear review trail.

## Architecture

- Static HTML/CSS/JavaScript; no framework required for the first release.
- Lesson data stored separately from page templates.
- News stored as structured records with publication date, country tags and source URLs.
- Country selection is a client-side filter, not a geolocation feature.
- GitHub Pages serves the `docs/` directory of `master` ("Deploy from a branch"). The custom workflow in `.github/workflows/pages.yml` is manual-only.

## Content quality

- The whole site is in English (immersive), explanations included: short, simple sentences at A1–A2, richer language from B1. Decision of JG, 2026-11-14.
- Every vocabulary item includes a Cambridge Dictionary UK/US pronunciation link where available.
- Every news item must cite a reliable original source and show its publication date and relevant geography.
- Clearly label editorial context separately from reported facts.
- No fake live news, no fabricated links, and no implication that the news feed updates automatically unless a verified data pipeline exists.

## Site map
| Area | Path | Content | Source |
|---|---|---|---|
| Home | `docs/index.html` | overview, workshops, levels | `tools/build.py` |
| Path | `docs/path/` | full A1–C1 programme by skill | `tools/data/espaces.py`, `programme_complet.py` |
| Speak | `docs/speak/` | real-life topics, videos to imitate, shadowing | `tools/data/espaces.py` (videos to add) |
| Lessons | `docs/lessons/<level>-<number>/` | one page per lesson, e.g. `lessons/b1-096/` | `tools/data/notions_*.py` |
| Studios | `docs/studios/` | the six practice studios | `tools/data/espaces.py` (`ATELIERS`) |
| Review | `docs/review/` | flip cards for every lesson word | built from the lessons |
| News | `docs/news/` | world + country tabs, each item sourced | `tools/data/actualites.json` |
| About | `docs/about/` | method, commitments | `tools/build.py` |

Every page is generated: never edit `docs/` by hand. Add a lesson or a news item in `tools/data/`, then run `python3 tools/build.py`.

## Visual identity
- **All colours live in `tools/palette.css`** (`:root` variables): Forest Green `#173A36`, Ivory `#F7F5EF`, Soft Gold `#C9A96E`, Sage Green `#A8B8A2`, Deep Teal `#315C57`, Warm White `#FFFEFA`, Charcoal `#292D2B`, Muted Grey `#777D77`.
- Workshop colours: Listening Studio `#7896A8`, Pronunciation Lab `#B97858`, Reading Room `#8FA58A`, Writing Workshop `#B98268`, Vocabulary & Expressions `#C9A96E`, Memory & Review `#547F80` (`--ws-*`). Use them through `data-ws="<key>"`, never as raw hex.
- Forest green + ivory are the base; gold is for accents only; text and buttons must keep WCAG AA contrast.
- The theme files in `tools/theme/` come from Actu-Basics unchanged; the build rewrites their hard-coded colours to palette variables (`COLOUR_MAP` in `tools/build.py`).
- Logos: originals in `assets/brand/`; web sizes and favicon (dark logo) in `tools/brand/`. Light logo on light theme, dark logo on dark theme.

## Repository status

40 lessons online (A1 1–10, A2 41–50, B1 91–98, B2 151–159, C1 221–223); 250 lessons listed as coming soon.


## Speak catalogue and practice studios

- The original 24 conversation topics are retained and extended into a catalogue of 43 stable topic records across six conversation universes.
- Topic records have stable slugs, category references, descriptions, contextual expressions and explicit A1–C1 editorial states.
- **Start from zero** is a separate pre-A1 entry point; it does not replace CEFR A1.
- Only authored, validated topic-level units are labelled available. The first complete pilots are A1 *My morning routine* and A2 *Food, cooking & restaurants*; all other topic/level combinations remain planned.
- The first activity in each of the six Practice Studios is usable. Browser speech synthesis is clearly labelled as generated browser voice, not recorded course audio.
- Speaking filters combine text search, CEFR level, skill and publication status. Practice notes are saved only when the learner chooses to save, in local browser storage.
- News records remain source-linked headlines until a checked levelled summary, vocabulary list, comprehension questions and discussion prompt are supplied. The renderer supports those fields but does not invent them.
- Run `python3 tools/build.py` to generate the site from source. Run `python3 tools/validate_speaking.py` to validate the speaking catalogue. Generated `docs/` files must never be edited manually.
