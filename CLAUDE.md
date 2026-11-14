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
2. Parcours A1–C1
3. Lessons library, searchable/filterable
4. News: world coverage + country selector (Cameroon, Belgium, France, Canada initially)
5. About / method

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

## Technical next steps
1. Run link and mobile checks across all pages.
2. Confirm GitHub Pages availability for this private repository and its Actions permissions.
3. Import and verify the exact lesson source texts.
4. Replace placeholder news cards with sourced, timestamped records.
5. Add search indexing and a lesson catalogue data model.
6. Test accessibility, keyboard navigation, broken links and responsive layout.

## Current scaffold
- docs/index.html
- docs/parcours/index.html
- docs/lecons/index.html
- docs/lecons/a1-001/index.html (sample; requires source verification)
- docs/lecons/a2-041/index.html (placeholder)
- docs/actualites/index.html
- docs/apropos/index.html
- docs/assets/css/main.css
- docs/assets/js/site.js
