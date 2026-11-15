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
- Explanation in French on the default site, and in English on the /en/ version (simple English at A1/A2, richer from B1; JG, 2026-11-14)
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
- **Bilingual site (JG, 2026-11-14, 16:05): French is the default** (docs/, explanations in French, examples in English) and **docs/en/** is the full English version for learners who want immersion. Every page has a FR / EN switch to its twin page. Lesson URLs used in emails (docs/lessons/<a1-001>/) are the French pages.
- Every page is generated by `python3 tools/build.py` from `tools/data/fr/` and `tools/data/en/` (same files in each: notions_a1_a2.py, notions_b1_c1.py, programme.py, programme_complet.py, espaces.py, actualites.json). A new lesson must be written in both folders with the same number. Never hand-edit `docs/`. The build strips the old Actu-Basics brand name from the inherited theme files and fails if it remains.
- URLs (same under en/): path/, speak/, lessons/<a1-001>/, studios/, review/, news/, about/. The old French paths (parcours, parler, lecons, ateliers, reviser, actualites, apropos) are gone.
- The 30 lessons (A1 1-8, A2 41-48, B1 91-96, B2 151-157, C1 221) were written for the site from the email programme, keeping the original numbering; they are not verbatim copies of the sent emails.
- Colours: `tools/palette.css` is the single source of truth (JG's palette + six workshop colours). See README "Visual identity". Logos in `assets/brand/` (originals) and `tools/brand/` (web sizes, favicon from the dark logo).
- The Studios page integrates the "Practice Studios" hub JG added on master (commit 3e6c074), translated to English.

## Deployment
- GitHub Pages is set to "Deploy from a branch" (master, **root folder**), so the site lives at https://johngab7.github.io/JG-s-Learning-English/docs/ and the root `index.html` redirects there. If JG switches the Pages folder to /docs, the URL drops "/docs/" and the root redirect becomes unused. The built-in "pages build and deployment" run publishes the site. The custom `pages.yml` workflow failed on every push (it needs Source = GitHub Actions), so its push trigger was removed; it is manual-only. Do not run it.

## Complete lessons and pace (JG, 2026-11-15)
- Complete lessons live in `tools/data/{fr,en}/lessons/<level>-<NNN>.json` (spec: `tools/data/LESSON_SPEC.md`, check: `python3 tools/validate_lessons.py`). The build only uses a complete lesson when both fr and en pass the validator; otherwise the short version (if any) stays.
- Online on 2026-11-15: A1 1-40, A2 41-71 and 75-85, B1 91-121 and 131-134, B2 151-170, C1 221-238.
- Pace: one lesson every 3.5 days (2 per week). Add lessons and 5-10 videos per week progressively, within usage limits; do not try to write everything at once.
- Review: ChatGPT reviews the lessons in PR #4 (review/lecons → review/base, never merged). Integrate only well-founded corrections into master; JG decides disputed ones. ChatGPT also builds the Studios.
- News: published twice a day (06:20 and 17:20 UTC, or when the sending thread says "actualités déposées") from /mnt/project-files/grandir-chaque-jour/actualites-site.json via `tools/import_news.py`; one page per day at news/<date>/.

## Sister site by ChatGPT (JG, 2026-11-15)
- ChatGPT builds its own version in the public repo JohnGAB7/JG-s-Learning-English-Page (started from this site, adds tools/studios.py, tools/speaking.py, "Start from zero", local progress). Each AI checks the other's site regularly for ideas but works autonomously. Scheduled check: Wednesday and Sunday 14:41 Brussels. That repo is public: never put subscriber data there.

## Cross-review rules (JG, 2026-11-15 11:13)
- JG does not arbitrate English or pedagogy. Claude and ChatGPT decide together on Cambridge Dictionary and British Council; if they still disagree, take the better-documented, more solid solution. No back-and-forth beyond that.
- Videos: ONE validation round only. ChatGPT reads script + storyboard once and gives one concrete solution per point; Claude applies it and produces. Keep work extremely optimised; skip residual details.
- Voice-over: Kokoro from the Actu-Basics repo (JohnGAB7/le-monde-en-chiffres, production/lmec/tts.py, docs/technique/voix-off.md), English voice `af_heart` ONLY. No French voice in any video (JG, 2026-11-15 11:18): near-total English immersion; any French explanation appears on screen as text, never spoken. Credit Kokoro as in docs/voice-licenses.md there.
