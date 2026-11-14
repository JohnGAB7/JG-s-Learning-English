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
- Explanation in English only (simple English at A1/A2, richer from B1; JG, 2026-11-14)
- Clear rule and form/usage notes
- Affirmative, negative and question forms where relevant
- Short examples with a brief English note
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
- **The whole site is in English, explanations included (JG, 2026-11-14).** No French on learner-facing pages; A1–A2 use short, simple English.
- Every page is generated by `python3 tools/build.py` from `tools/data/` (notions_a1_a2.py, notions_b1_c1.py, programme.py, programme_complet.py, espaces.py, actualites.json). Never hand-edit `docs/`.
- URLs: path/, speak/, lessons/<a1-001>/, studios/, review/, news/, about/. The old French paths (parcours, parler, lecons, ateliers, reviser, actualites, apropos) are gone.
- The 30 lessons (A1 1-8, A2 41-48, B1 91-96, B2 151-157, C1 221) were written for the site from the email programme, keeping the original numbering; they are not verbatim copies of the sent emails.
- Colours: `tools/palette.css` is the single source of truth (JG's palette + six workshop colours). See README "Visual identity". Logos in `assets/brand/` (originals) and `tools/brand/` (web sizes, favicon from the dark logo).
- The Studios page integrates the "Practice Studios" hub JG added on master (commit 3e6c074), translated to English.

## Deployment
- GitHub Pages is set to "Deploy from a branch" (master, **root folder**), so the site lives at https://johngab7.github.io/JG-s-Learning-English/docs/ and the root `index.html` redirects there. If JG switches the Pages folder to /docs, the URL drops "/docs/" and the root redirect becomes unused. The built-in "pages build and deployment" run publishes the site. The custom `pages.yml` workflow failed on every push (it needs Source = GitHub Actions), so its push trigger was removed; it is manual-only. Do not run it.


## Speak implementation status — 2026-11-14

- Structured catalogue lives in `tools/speaking.py`; the original 24 topics are retained and 19 additional non-duplicate topics are added, for 43 total.
- Six conversation universes use stable category IDs. Topic slugs are used as canonical anchors.
- Start from zero is a pre-A1 entry point, not a CEFR level.
- Only A1 My morning routine and A2 Food, cooking & restaurants are complete published pilots. Other topic/level combinations must remain visibly planned.
- Each pilot contains a model dialogue, outcomes, expressions, contextual vocabulary, useful grammar, pronunciation guidance, guided questions, role-play, writing prompt and self-check. Browser speech synthesis is an optional generated voice, not recorded audio.
- Six Studios each have one first activity. These are starter exercises, not a complete graded resource library.
- News learning notes render only when summary, level, vocabulary, comprehension questions and a discussion question are present. Current records are headlines with source links only.
- Review is active recall with local weighting, not a scheduled 3/7/30-day spaced-repetition engine.
- Validate with `python3 tools/validate_speaking.py`, then build locally with `python3 tools/build.py`. Do not run GitHub Actions or deploy.
