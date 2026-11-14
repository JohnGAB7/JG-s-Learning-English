# Claude — project handover

## Identity and objective
Project name: **JG's Learning English**.
Build a polished, accessible English-learning platform from A1 to C1. The website is the canonical library of lessons; email should be reduced to concise notifications and reminders, not full lesson delivery.

## Repository facts
- Repository: JohnGAB7/JG-s-Learning-English
- Default branch: master
- GitHub Pages source: GitHub Actions workflow in .github/workflows/pages.yml
- Static site root: docs/
- The repository is currently private. GitHub Pages availability depends on the owner's plan and repository settings; do not assume deployment is enabled.

## Design direction
- Premium editorial learning platform: dark deep-teal hero, warm off-white background, muted green/lime accents, elegant serif headlines and clean sans-serif body text.
- Calm, confident, modern, readable. Avoid gamified clutter and dense dashboards.
- Mobile-first, accessible navigation and visible keyboard focus.
- The first scaffold is intentionally framework-free HTML/CSS/JS.

## Main navigation
1. Home
2. Parcours A1–C1 — full CEFR curriculum
3. Speak English in Real Life — everyday speaking and video-based shadowing lab
4. Lessons library, searchable/filterable
5. News: world coverage + country selector (Cameroon, Belgium, France, Canada initially)
6. About / method

## Two separate pedagogical spaces

### English Foundations & Mastery
A complete A1–C1 curriculum. Each level covers grammar/sentence building, vocabulary/collocations, pronunciation, listening, speaking, reading, writing and functional English. The CEFR page describes scope and objectives; it is not a claim that all lesson content is already authored.

### Speak English in Real Life
A separate cross-level conversation lab organised by real-life themes, not grammar chapters. Initial theme clusters: daily routines and personal life; interests and hobbies; work, studies and ambitions; family, relationships and social life; practical everyday situations; opinions, ideas and storytelling.
Each theme should support a model video, transcript/subtitles, key expressions, pronunciation notes, listen-and-repeat, shadowing, personal substitutions, guided Q&A, spontaneous response and self-assessment. Same theme can recur from A1 to C1 with increasing complexity. Never show a video as available unless the actual media exists; use a clearly marked coming-soon state.

The full architecture and content model are in `docs/architecture-pedagogique.md`. Speaking lab page: `docs/parler/index.html`.

## Lesson design standard
Each notion gets an independent canonical URL and must contain:
- CEFR level, notion number and objective
- Explanation in learner-appropriate French/English mix (A1/A2 French support; progressively more English at B1–C1)
- Clear rule and form/usage notes
- Affirmative, negative and question forms where relevant
- Short examples with translations at lower levels
- Five contextualized vocabulary words, each with Cambridge Dictionary audio/pronunciation link when available
- Typical mistakes / pitfalls
- Active-recall exercises and progressive practice
- Collapsible answer key and explanation
- Related lessons and spaced-revision links

## Migration set from earlier email editions
- A1: 1–8
- A2: 41–48
- B1: 91–96
- B2: 151–157
Preserve original numbering. Import full original lesson content from source messages/files; do not invent content or claim reconstructed material is the original. The A1.01 page in the scaffold is a proposed introductory sample and should be cross-checked against the actual sent lesson before marking it as migrated. The A2.41 page is explicitly a placeholder.

## News standard
- Separate world news from country-tagged news.
- Country selection is explicit UI selection; do not geolocate.
- Every item must show publication date, source publisher, source link, countries/tags, concise summary and why it matters.
- No false live-feed claims. Do not publish a story unless sources are current and verified.
- Keep content records separated from templates, preferably JSON data files.

## Operational constraint — GitHub Actions
John reports that the monthly GitHub Actions minutes quota is exhausted and has received workflow error emails. Do not manually run, rerun, dispatch, or test any workflow. The Pages workflow currently has a push trigger on `docs/**`; commits to those paths can automatically trigger it. Before further pushes to the default branch that touch `docs/**`, first arrange to neutralize the automatic push trigger without running a workflow, or work on a branch until the owner can safely merge after quota renewal. Do not claim deployment or successful tests unless verified.

## Technical next steps
1. Run link and mobile checks across all pages.
2. Confirm GitHub Pages availability for this private repository and its Actions permissions.
3. Import and verify the exact lesson source texts.
4. Replace placeholder news cards with sourced, timestamped records.
5. Add search indexing and a lesson catalogue data model.
6. Test accessibility, keyboard navigation, broken links and responsive layout.

## Generated content (Claude, 2026-11-14)
- Content data lives in `tools/data/` (notions_a1_a2.py, notions_b1_c1.py, programme.py, actualites.json). Run `python3 tools/build.py` to regenerate `docs/lecons/**`, `docs/actualites/index.html` and `docs/reviser/index.html`. Do not hand-edit generated pages.
- The 30 notions (A1 1-8, A2 41-48, B1 91-96, B2 151-157, C1 221) were written for the site from the email programme, keeping the original numbering; they are not verbatim copies of the sent emails (the library page says so).
- New space « Réviser » (docs/reviser/): flashcards of every lesson word, weighted so missed words come back more often (stored in the browser only).
- Hand-written pages (home, parcours, parler, apropos) only get the « Réviser » menu link patched in by the build.

## Current scaffold
- docs/index.html
- docs/parcours/index.html
- docs/parler/index.html
- docs/architecture-pedagogique.md
- docs/lecons/index.html
- docs/lecons/a1-001/index.html (sample; requires source verification)
- docs/lecons/a2-041/index.html (placeholder)
- docs/actualites/index.html
- docs/apropos/index.html
- docs/assets/css/main.css
- docs/assets/js/site.js

## Circular brand identity — draft, 14 November 2026
A proposed circular mark has been added on branch feature/brand-identity (based on claude/integration-contenu). The symbol combines an open book, a speech bubble and a rising muted-gold stroke/star. Assets: docs/assets/brand/mark-light.svg, mark-dark.svg and favicon.svg. The CSS applies the light mark to headers and the dark mark to footers; site.js supplies the favicon on existing pages, and tools/build.py emits the favicon and explicit logo images for newly generated pages. Palette: deep teal #123B3A, warm ivory #F7F4EA, sage #AFC8B1 and muted gold #D8AD62. This remains a proposal pending John's approval.
