# Speak catalogue — source and editorial rules

The shared data model is in `tools/speaking.py`. It assigns language-independent
IDs to the original 24 topics and adds 18 complementary topics (42 total).
Localized titles, descriptions and existing topic definitions come from
`tools/data/fr/espaces.py` and `tools/data/en/espaces.py`.

## Editorial states

- `planned`: topic/level reserved; no learner unit is advertised.
- `draft`: content being written.
- `needs_review`: content written, awaiting review.
- `reviewed`: checked and ready to publish.
- `published`: complete learner-facing unit.

Every topic carries all five CEFR level states. Pre-A1 **Start from zero** is
an entry point, not a sixth CEFR level or a replacement for A1.

## Unit standard

Real-life situation, outcomes, model dialogue, natural expressions,
contextual vocabulary, useful grammar, pronunciation focus, guided questions,
role-play, personalisation, writing task and self-check. Media assets are
separate: browser speech synthesis is not described as recorded human audio.

The first pilots were A1 **Daily routine** and A2 **Food and dining out**
(`PILOTS` in `tools/speaking.py`). Since 2026-12-30 (JG: "the site must be
almost complete, only the videos may be missing") all 42 topics have a complete unit at every level A1–C1 (210 units). The other units live in `tools/data/speak/*.json` (one list of
units per universe), with French and English in the same record:

- text fields are `[english, french]`;
- `expressions` and `questions` are `[english, french translation]` (the French
  page shows "english — french");
- `vocabulary` rows are `[expression, example, meaning in English, sens en français]`;
- `dialogue` lines are `[speaker, English line]` (the same in both editions);
- `related` lists the numbers of the lessons that teach the grammar used.

A new level of a topic is a new record with the same `topic` and another
`level`. Topic/level combinations without a record stay planned.

## Role-play in two attempts (2026-12-31)

The `roleplay` text of a unit is only the situation. The page adds the method: attempt 1, checklist, attempt 2
with a surprise question. The questions per level are in `tools/roleplay.py`; run `tools/site_audio.py` after changing one.

## Validation

Run `python3 tools/validate_speaking.py` to check bilingual topic-ID parity,
six universes, topic count, published-unit completeness, at least one unit per
topic and the no-abbreviation rule (someone, something in full). The normal site
build also validates each language catalogue.
