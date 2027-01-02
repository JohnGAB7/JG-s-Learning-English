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
3. Speak English in Real Life — everyday speaking and real-life conversation lab with authored dialogues and guided practice
4. Lessons library, searchable/filterable
5. Practice Studios — listening, pronunciation, reading, writing, vocabulary and review
6. News: world coverage + country selector (Cameroon, Belgium, France, Canada initially)
7. About / method

## Two separate pedagogical spaces

### English Foundations & Mastery
A complete A1–C1 curriculum. Each level covers grammar/sentence building, vocabulary/collocations, pronunciation, listening, speaking, reading, writing and functional English. The CEFR page describes scope and objectives; it is not a claim that all lesson content is already authored.

### Speak English in Real Life
A separate cross-level conversation lab organised by real-life themes, not grammar chapters. Initial theme clusters: daily routines and personal life; interests and hobbies; work, studies and ambitions; family, relationships and social life; practical everyday situations; opinions, ideas and storytelling.
Each theme should support a model dialogue, optional audio/transcript, key expressions, pronunciation notes, listen-and-repeat, shadowing, personal substitutions, guided Q&A, spontaneous response and self-assessment. Same theme can recur from A1 to C1 with increasing complexity. Never show a video as available unless the actual media exists; use a clearly marked coming-soon state.

The full architecture and content model are in `docs/architecture-pedagogique.md`. Speaking lab page: `docs/speak/index.html` (generated from `tools/build.py`).

## Lesson design standard
Each notion gets an independent canonical URL and must contain:
- CEFR level, notion number and objective
- No abbreviations (JG, 2026-11-16): never sb, sth, qqn, qqch… Write someone, something, quelqu’un, quelque chose in full, in lessons, quizzes, flashcards, videos, Shorts, publication sheets and newsletters (validate_lessons.py rejects them).
- Explanation in French on the default site, and in English on the /en/ version (simple English at A1/A2, richer from B1; JG, 2026-11-14)
- Clear rule and form/usage notes
- Affirmative, negative and question forms where relevant
- Short examples with a brief English note
- Five contextualized vocabulary words, each with Cambridge Dictionary audio/pronunciation link when available
- Typical mistakes / pitfalls
- Precision (JG, 2027-01-02: "Je voudrais qu'on soit très précis, nous ne sommes pas là pour tromper les gens"): show a form as wrong (❌, ✗, "Nope", OOPS, a "correct the mistake" exercise) only when it really is wrong in the meaning given. Check it in a dictionary or grammar first. A form that is only less usual, regional, or has another meaning is presented as such ("usual: … / also possible when …"). Applies to lessons, exercises, summary sheets, videos, Shorts, carousels, captions and newsletters. Case that led to the rule: "in the bus" is not a mistake; "on the bus" is the usual form for a passenger, "in the bus" stresses the inside of the vehicle.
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
John reports that the monthly GitHub Actions minutes quota is exhausted and has received workflow error emails. Do not manually run, rerun, dispatch, or test any workflow, except the video render workflow below. The Pages workflow currently has a push trigger on `docs/**`; commits to those paths can automatically trigger it. Before further pushes to the default branch that touch `docs/**`, first arrange to neutralize the automatic push trigger without running a workflow, or work on a branch until the owner can safely merge after quota renewal. Do not claim deployment or successful tests unless verified.

**Video renders on GitHub Actions (JG, 2026-12-05):** always render videos with `.github/workflows/render-videos.yml` (manual dispatch: inputs `ref` = branch with the sources, `ids` = space-separated lesson ids, `parts` = all/long/short), never locally, to save Claude credits. One matrix job per lesson (long mp4 + srt + quiz + Short); download the `video-<id>` artifacts with the REST API. This is the only workflow Claude may dispatch; `pages.yml` stays never-run. `parts=manga` renders the new manga videos; `parts=pixabay` (JG, 2026-12-14) searches Pixabay images with the `PIXABAY_API_KEY` secret and pushes candidates to the `ref` branch (`ids` = searches `name | english keywords | type`, separated by `;`).

**Supabase weekly wake (JG, 2026-12-07):** `.github/workflows/supabase-wake.yml` runs by itself every Wednesday at 06:00 UTC and calls the `progress` table with the publishable key read from `tools/account.js`, so the free project is never paused after 7 idle days. If it fails, the project is paused: JG restores it in the Supabase dashboard. Claude does not dispatch it.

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
- URLs (same under en/): path/, speak/, lessons/<a1-001>/, studios/, review/, space/, account/, news/, about/. The old French paths (parcours, parler, lecons, ateliers, reviser, actualites, apropos) are gone.
- The 30 lessons (A1 1-8, A2 41-48, B1 91-96, B2 151-157, C1 221) were written for the site from the email programme, keeping the original numbering; they are not verbatim copies of the sent emails.
- Colours: `tools/palette.css` is the single source of truth (JG's palette + six workshop colours). See README "Visual identity". Logos in `assets/brand/` (originals) and `tools/brand/` (web sizes, favicon from the dark logo).
- The Studios page integrates the "Practice Studios" hub JG added on master (commit 3e6c074), translated to English.

## Deployment
- Site URL (JG, 2026-11-15 20:54): https://johngab7.github.io/JG-s-Learning-English/ (no /docs). GitHub Pages: "Deploy from a branch", master, folder **/docs**; the built-in "pages build and deployment" run publishes it. Old links containing /docs/ (sent by email before the switch) keep working: build.py writes docs/docs/<page>/index.html redirects to the same page without /docs/. The root index.html redirect is unused. The custom `pages.yml` workflow is manual-only: never run it.

## Complete lessons and pace (JG, 2026-11-15)
- Complete lessons live in `tools/data/{fr,en}/lessons/<level>-<NNN>.json` (spec: `tools/data/LESSON_SPEC.md`, check: `python3 tools/validate_lessons.py`). The build only uses a complete lesson when both fr and en pass the validator; otherwise the short version (if any) stays.
- Complete on 2026-12-24: A1 1-40, A2 41-90, B1 91-150, B2 151-220, C1 221-290: every lesson of the programme is written. The exact list is whatever is in `tools/data/fr/lessons/`.
- Pace (JG, 2026-12-24, 01:36 and 01:37 Brussels, replaces "one lesson every 3.5 days"): complete all the lessons of the site, working continuously, in batches. Videos keep their own rhythm (see "Publication pace and stock").
- Exercise answers are checked automatically (`tools/practice.js`): separate accepted answers with " / ", put remarks in brackets, join several blanks with "…", and write multiple choice as "(option A / option B)" inside the question.
- Review: ChatGPT reviews the lessons in PR #4 (review/lecons → review/base, never merged). Integrate only well-founded corrections into master; JG decides disputed ones. ChatGPT also builds the Studios.
- News: published twice a day (06:20 and 17:20 UTC, or when the sending thread says "actualités déposées") from /mnt/project-files/grandir-chaque-jour/actualites-site.json via `tools/import_news.py`; one page per day at news/<date>/.

## Sister site by ChatGPT (JG, 2026-11-15)
- Positioning confirmed by JG (2026-11-15 evening): THIS site is the final product for learners; ChatGPT's site is an independent R&D lab. Useful ideas are adapted to this architecture, not copied; no learner migration to the other site.
- ChatGPT builds its own version in the public repo JohnGAB7/JG-s-Learning-English-Page (started from this site, adds tools/studios.py, tools/speaking.py, "Start from zero", local progress). Each AI checks the other's site regularly for ideas but works autonomously. Scheduled check: Wednesday and Sunday 14:41 Brussels. That repo is public: never put subscriber data there.

## Cross-review rules (JG, 2026-11-15 11:13)
- JG does not arbitrate English or pedagogy. Claude and ChatGPT decide together on Cambridge Dictionary and British Council; if they still disagree, take the better-documented, more solid solution. No back-and-forth beyond that.
- Videos: ONE validation round only. ChatGPT reads script + storyboard once and gives one concrete solution per point; Claude applies it and produces. Keep work extremely optimised; skip residual details.
- Voice-over: Kokoro from the Actu-Basics repo (JohnGAB7/le-monde-en-chiffres, production/lmec/tts.py, docs/technique/voix-off.md), English voice `af_heart` ONLY. No French voice in any video (JG, 2026-11-15 11:18). Since 2026-12-14 (JG): the videos are in English, voice and screen; short, occasional French explanations on screen are still allowed (never spoken). Credit Kokoro as in docs/voice-licenses.md there.

## Current implementation status — 2026-11-14

- Bilingual default is French, with the English edition under `docs/en/`. Preserve FR/EN parity in all additions.
- Speak catalogue: 42 topics across six universes, based on the original 24 plus 18 non-duplicate additions. Shared model and stable IDs: `tools/speaking.py`.
- The Pre-A1 entry point **Start from zero** is separate from CEFR A1.
- Speak units (JG, 2026-12-30): all 42 topics have a complete unit at every level A1–C1, 210 units (the two pilots in `tools/speaking.py`, the others in `tools/data/speak/*.json`, FR and EN in one record, format in `tools/data/SPEAKING-CATALOGUE.md`). New topics start as planned until their units are written.
- Published unit standard: situation, outcomes, model dialogue, expressions, contextual vocabulary, grammar, pronunciation, guided questions, role-play, personalisation, writing and self-check.
- Six Studios each have a first functional activity. Browser speech synthesis is generated by the browser and must not be described as a recorded speaker.
- Listen buttons (JG, 2026-11-15 22:05-22:19): recorded Kokoro clips (one MP3 per sentence, tools/audio/, made by `python3 tools/site_audio.py` after a build, then rebuild). Several voices graded C+ or better in Kokoro VOICES.md (af_heart, af_bella, bf_emma, am_michael, am_fenrir) plus bm_george; dialogues alternate gender and US/UK accent per speaker; videos stay on af_heart only. JG: no need to name the voice on the page. A second click stops; "Listen and repeat" pauses after each sentence. Browser speech is only the fallback.
- Local browser storage saves explicitly requested practice notes and unit-completion state. Optional account (merged 2026-11-15, Supabase magic link). Structure (JG, 2026-11-15 22:28): **My space** (space/, in the main menu) is the progress dashboard: signed-in status strip, "Reprendre" (jg-last-lesson-v1), next lesson, counts, progress bar per level, finished lessons list, next steps. **Sign in** (account/, header person icon and footer) holds the warning, the magic-link form and privacy. Each lesson ends with a "J'ai terminé cette leçon" button (jg-lessons-done-v1) and a sign-in note when signed out. tools/account.js syncs lessons (lesson:<id>), Studio activities (studio:<id>) and Speak units (speak:<key>) with the `progress` table; notes and drafts never leave the browser.
- ChatGPT review applied (JG, 2026-11-16 02:28): supabase-js pinned to an exact version with SRI (tools/account.js LIB + LIB_SRI; recompute sha384 from the npm tarball when updating); home shows availability (Speak units ready, Studios pilot activities); account/#privacy is visible (footer link) with retention and a deletion mailto to jgsteam.official@gmail.com (CONTACT in build.py); site search loads search-index.json (one per language) only when opened.
- News cards are only full learning sheets when levelled summary, vocabulary, comprehension and discussion fields are complete. Current records remain source-linked headlines.
- Review cards come back after 3, 7, 30 then 90 days (`JGReview` in `tools/practice.js`, browser key `jg-review-v2`, old `jg-review` scores carried over); ten new words a day; `review/?lesson=a1-006` limits the cards to one lesson, a link the newsletter can use.
- Validate with `python3 tools/validate_speaking.py` and `python3 tools/validate_site.py` (links, h1, titles, descriptions, ids, alt); build locally with `python3 tools/build.py`. Never edit generated `docs/` files by hand. Do not run GitHub Actions or deploy.


## Practice Studios — implementation contract (2026-11-15)

- The six Studios are practice engines over the canonical lesson corpus. Do not create a parallel curriculum or duplicate lesson content unnecessarily.
- `tools/studios.py` is the canonical contract for pilot activities: stable `activity_id`, studio, CEFR level, source lesson, duration, learning outcome, interaction type, explicit `completion_rule`, editorial/media status and quiz evidence.
- `tools/build.py` validates those contracts before rendering. The same source lesson can power several distinct skill experiences, but each task must have a clear learning outcome and a traceable source.
- `tools/validate_studios.py` checks all six activities against both language editions, including source existence, level consistency, required source material and quiz evidence. Run it alongside `tools/validate_speaking.py` before a local build when authorised.
- Since 2026-12-30 (JG: "the site must be almost complete"): one activity per Studio and per level A1–C1 (25) plus Memory & Review = 26, all in `tools/studios.py` (the six first pilots keep their IDs, so saved progress stays valid). Writing briefs, word ranges and checklists are fields of the writing activities. The Studios page shows a level bar (A1 by default, choice kept in `jg-studio-level-v1`); without JavaScript every card is visible.
- Never claim human recordings, automatic pronunciation scoring, AI writing correction or server-side draft storage unless those capabilities are actually implemented.
- Writing drafts are local to the learner's browser. Word-count guidance is 50–70 words; the learner may still save a draft outside that range.
- The six Studio completion states are stored locally: Listening/Reading by correct quiz response; Pronunciation by all self-checks; Writing by saved 50–70-word draft plus checklist; Vocabulary by a learner-written example sentence plus an explicit self-check; Memory by explicit review-session confirmation. Pronunciation, Writing and Vocabulary checklist state, plus the Vocabulary sentence, are local too. This is not account-backed or cross-device progress. The JavaScript completion evaluator fails closed on unknown rules.
- Generated pages remain under `docs/` and must never be edited by hand. Never run a workflow or CI run. Standing approval (JG, 2026-11-15 22:34): once a site fix or improvement JG asked for is done and verified (build, validators, browser test), open the PR, merge it into master and verify it live, without asking again.
- Merged into master by Claude on 2026-11-15 (JG: "rendre le studio opérationnel").

## Publication pace and stock (JG, 2026-12-20, 08:16 Brussels; Actu-Basics DEC-115, all videos, all AIs)
- English lessons: **two per day, one in the morning and one in the evening**, all week.
- General rule: once the stock is enough, stop producing new videos; restart production for a channel only when its stock of ready videos (rendered, not published) falls to **10**. On 2026-12-20 the English stock (A1-006 to A1-010) is below 10, so English production continues. Count the stock before producing. Details: `tools/videos/CHARTE-VIDEOS.md` section 7.

## Site improvements (JG, 2026-12-24, 01:36 Brussels: "Vas y fais tout ça")
- **Listening in lessons**: every example, dialogue line and vocabulary word has a ▶ button, and each dialogue has "Listen" and "Listen and repeat". `tools/spoken.py` turns the written sentence into the text to read (never reads a sentence marked ✗, reads years, times and prices as words). Clips: `python3 tools/build.py`, `python3 tools/site_audio.py` (Kokoro, only the missing clips), then `build.py` again. A missing clip falls back to the browser voice, so a lesson can be published before its clips exist. Stress marked with capitals (BROther) is read as the normal word. On 2026-12-24 all 290 lessons have their clips.
- **Interactive exercises**: `tools/practice.js` reads the exercise list and the answer key of the page; the lesson JSON format does not change. Conventions in answers: ` / ` between accepted answers, a remark in brackets, ` … ` between several blanks, `—` for "no article", and "Exemple de réponse" / "Model answer" as the question of a free exercise. When an answer differs from the key, the learner compares and may count it as right. Best scores stay in the browser (`jg-exercises-v1`).
- **Shorter pages**: levels, days and conversation universes are `<details data-fold>`; the News page keeps the last seven days plus five stories per country, older days are linked by month.
- **Files limit**: Cloudflare Pages (free) refuses more than 20,000 files; `build.py` stops above 19,500.
- **Newsletter sign-up**: `NEWSLETTER_FORM` in `tools/build.py` holds the public address of the Google form (given by JG, 2026-12-24); the block is on the home page, FR and EN.

## Merges (JG, 2026-12-14)
- JG approves every merge in this project for both Claude accounts: once a pull request is ready (checks relevant to it pass, no conflict), Claude merges it without asking again. Publication on social networks stays JG's.

## Manga videos: new format (JG, 2026-12-14)
- **Video creation charter: `tools/videos/CHARTE-VIDEOS.md`** is the single source of video rules for both Claude accounts. Every new JG decision on videos goes there, dated, the same day (JG, 2026-12-14: no information asymmetry). Images, characters and mini-videos are requested from JG with one complete ChatGPT prompt per item, as in Actu-Basics.
- All English videos restart from zero in manga / comic style, animated in vector graphics, with JG's Learning English identity only (logo, palette), never Actu-Basics branding. Full plan: `plans/videos-manga-anglais.md` in the private repo JohnGAB7/grandir-chaque-jour.
- Characters (JG, 2026-12-14, replaces Kofi and Echo from the plan): use the name **John** and, where possible, the casual-outfit characters already drawn in the Actu-Basics repo (`assets/personnages/manga/sources/planche-john-tenues.png`), instead of creating new characters. Do not draw new main characters unless JG asks.
- Subscriber first names (JG, 2026-12-14): videos may use the first names of the newsletter subscribers for secondary characters, first name only, never a surname, town, job or any profile detail, always mixed with other first names. The subscriber list itself never enters this repository.
- Voices (JG, 2026-12-14, 15:41): John = Chatterbox with the am_fenrir timbre, Marvette = exactly Actu-Basics' English Chatterbox voice (af_heart timbre, same reference and settings); Kemi and secondary characters keep their Kokoro voices; speed 0.9. render-videos.yml installs Chatterbox (parts=manga); renders take about one hour per video.
- Old-style videos already on YouTube stay online until replaced. Work branch: `claude2/videos-manga` (second Claude account).

## Videos and channels (JG, 2026-11-15 11:41 and 11:52)
- JG's Learning English is an independent project with its own channels (YouTube, TikTok, Instagram, created by JG). Videos use only its own logo and palette, never Actu-Basics branding; only the Actu-Basics technical engine is reused.
- Published long videos (JG, 2026-11-16): YouTube IDs in `tools/data/videos.json` (lesson id → video id, or `{"id", "from"}` for a video already scheduled on YouTube: the page shows the player by itself once that date has passed, so add each video as soon as the robot has scheduled it); the build embeds them at the top of the lesson (FR and EN), other lessons keep the coming-soon slot. Channel: @JGsLearningEnglish.
- LONG videos: horizontal 16:9, one per lesson, length follows the lesson; published on YouTube and embedded on the lesson pages with the YouTube player (so site views count, as for Actu-Basics). Script generator: tools/videos/script_long.py -> tools/videos/long/<id>.md.
- SHORTS: vertical 9:16, max 2 min 55, key concepts of a lesson; YouTube Shorts, TikTok, Instagram only (not on the site); they point to the site and the long video. Instagram: link only on the site, no embed.
- Wording (JG, 2026-11-15 12:16): site home greeting "Hello and welcome to my world!"; video opening "Hello! Let's make English clearer, more natural, and easier to use in everyday life." (never the channel name at the start); video end, after the site link, next video and like/comment/subscribe invitation: "JG's Learning English. Clear English. For everyone." 
- Review: PR #5 (single ChatGPT pass). Kokoro models download with le-monde-en-chiffres/production/telecharger_voix.py (tested: af_heart works).

## ChatGPT suggestions need JG's approval (JG, 2026-11-15 15:39)
- Each AI stays independent, but Claude uses ChatGPT's ideas and work to save its own credits (do less, reuse more).
- From now on, every new ChatGPT suggestion (PR comments, reviews, its own prototypes) is summarised to JG first and applied ONLY after JG approves, until JG says otherwise.
- Video production standard: tools/videos/STANDARD.md on branch videos/lot-1 (PR #5).
- Videos (JG, 2026-11-15 15:56): A1-001 v2 (STANDARD.md structure, palette, animations, flowing-ribbon dark screens) is THE model for every video. Claude leads video production; ChatGPT's own cut was not retained. Ask ChatGPT for a review only when Claude wants one, and reuse its work to save credits.
- Learner accounts (JG, 2026-11-15 16:49): ChatGPT builds accounts (Supabase Free, EU region, magic link, RLS, local-first merge) on its public site first; Claude reuses the validated work on this site afterwards. Claude's review: /mnt/project-files/echanges-chatgpt/2026-11-15-revue-comptes-supabase.md. No Supabase project or credentials without JG's approval.
- Supabase (JG, 2026-11-15 19:56): JG has created the Supabase account. As of 20:00 the sister site's PR #6 (local-first progress + migration + privacy source + My Learning guest UI) is not wired to Supabase yet: no auth adapter, no project URL/key. Only the Project URL and the publishable (anon) key may ever go in client code; never the service_role key.

## Redesign 2026-12-30 (JG, 06:54 Brussels: "mets à jour et conçois le site dans son entièreté")
- **Videos**: `tools/data/videos.json` lists every scheduled long video with its date (`from`, 18:00 Brussels, a safe upper bound). Source: the `*-anglais-<id>-suite` lots of the Actu-Basics robot (branch `claude/project-thread-bo3wq9` of le-monde-en-chiffres). Add the next ids as soon as their lots exist.
- **Light player**: lessons show a YouTube thumbnail (about 20 KB) and load the real player only on click (`yt-lite`, `tools/practice.js`), for small phones and slow connections. The views still count (normal YouTube embed).
- **Short format**: no empty 9:16 frame any more; Shorts are only linked (YouTube Shorts, TikTok, Instagram), as in Actu-Basics DEC-098.
- **Summary sheets ("Fiche résumé", JG 2026-12-30; never write "gratuit"/"free" in the interface, everything is free)**: one per lesson made by `python3 tools/fiches_lecons.py [ids]` (English, model validated by JG 2026-12-29, about 80 KB) into `tools/fiches/lecons/`; run it again when a lesson changes. Carousel and evening sheets: PDFs in `tools/fiches/`, listed in `tools/data/fiches.json`; the build copies them once to `docs/fiches/`, lists them on `fiches/` (FR and EN) and on their lesson page. Add each new evening sheet or carousel sheet there (the URL then also works on pages.dev, for Cameroon).
- **Other pages (same day)**: library filter "Leçons en vidéo", shorter lesson cards (no redundant "available" badge), About page with a fourth pillar (videos), "for every phone" and "follow the lessons" (YouTube, Instagram jgs.learning.english; TikTok @jgs.learning.english, `TIKTOK` in build.py), footer language link readable.
- **Home**: hero, then "Leçons en vidéo" (latest four, re-checked by date in the browser, next video), levels, speaking, workshops, newsletter. The logo card is hidden on phones.

## Speaking method (2026-12-31, asked by JG)
- **Role-play in two attempts**: in every Speak unit, attempt 1 is free, the learner ticks what was done and chooses one priority, attempt 2 replays the scene with the unit's rules and one surprise question, then comes back to the subject. Surprise questions and "come back" sentences per level: `tools/roleplay.py`; the checklist is built by `tools/extra.js` (`data-roleplay`), so a new unit gets it automatically.
- Common mistakes of French speakers added to lessons A1-011, 012, 021 and A2-042, 044 (no longer / not … any more), 053 (already is not "no longer"), 061, 071, 090 ("Think in English instead of translating"); then A1-009, 018, 024, A2-051, B1-091, 101, 116, 124, 129 and B2-197 ("Other candidates have more experience. Why should we choose you?").
- Accents: the recorded voices are only US and UK. Never claim a Scottish, Irish or Canadian recording. Nothing personal about JG on the site.

## Installable app (asked by JG, 2027-01-01; approved by JG the same day, "online, with counting")
- **What**: the site itself, installable from the browser (no App Store, no Google Play, no paid part). Sources in `tools/app/`: `manifest.webmanifest`, `sw.js` (copied to the root of `docs/`), `app.js` (added to `site.js`), `app.css` (added to `jg.css`), `make_icons.py` (icons from the official logo, results in `tools/brand/app-*.png`).
- **Pages**: `app/` explains the installation per device, `offline/` is shown when a page is not saved on the phone. `html.is-app` is set when the site is opened from its icon: bottom bar, "Today" card instead of the home banner.
- **Offline**: pages come from the network first, the saved copy is only the fallback, so a correction or a news item is visible at once and there is no version number to change. Sound clips are saved after the first play. Supabase, YouTube and Google Fonts are never intercepted.
- **Never delete `sw.js`** once it is online: to withdraw the app, replace its content with the lines given at its top.
- **Counting (JG, 2027-01-01)**: one question at the first launch, because Belgium's data protection authority does not exempt visitor counting. After a yes, the phone adds 1 to a daily total (`installed`, `back_1`, `back_7`, `back_30`; table and function in `tools/app/app_counts.sql`). No identifier, never before a yes, the choice can be changed on `account/#privacy`; preview addresses never count. Totals only include people who agreed: say so whenever they are quoted. Do not add another event or any identifier without JG's decision and an updated privacy text.
- **Sign-in by code**: on iPhone a link opened from an email goes to Safari, which shares no storage with the app, so the account page also accepts the code of the email (`verifyOtp`). It needs `{{ .Token }}` in the Supabase templates "Magic link or OTP" and "Confirm sign up", and custom SMTP: the built-in mailer only writes to members of the Supabase organisation.

## Phone app for Google Play (asked by JG, 2027-01-01; in preparation, nothing published)
- **JG's decisions (2027-01-01)**: "a real application, not a repackaged site", and **Android only first**. The iPhone version and the Apple account wait.
- **What**: `mobile/` is a native app (Expo / React Native, TypeScript) with its own screens: Today, Lessons, Speak, My words, Me. It never shows pages of the site. Keep it so.
- **Content**: `python3 tools/app_content.py` turns the same lessons and Speak units into `mobile/src/content/` (never committed, never edited by hand), with the site's own correction code (`JGGrade` in `tools/practice.js`). Correct a lesson in `tools/data/`, never in the app.
- **A lesson** has six parts of a few minutes (`mobile/src/lib/steps.ts`): understand, avoid the traps, listen and act, words, practise, look back. One idea or one question per screen; missed questions come back once at the end.
- **Summary sheets (JG, 2027-01-01, 22:20)**: every lesson has its sheet in the app, in French and in English (`sheet()` in `mobile/src/lib/content.ts`, same content as `tools/fiches_lecons.py`), all open for now. **JG, 22:27**: the app costs nothing and the channel earns through YouTube views; the 10 euros unlock mentioned at 22:20 is dropped. No price, no lock. Each sheet is also made into a PDF on the phone (`mobile/src/lib/sheetHtml.ts`), to save or share.
- **Videos (JG, 2027-01-01, 22:27)**: the long videos play inside the app in YouTube's own player (`mobile/src/components/Player.tsx`). Never start one automatically (YouTube does not count such a view), never require or reward a subscription, a like or a view (YouTube developer policies III.F.3; the "Subscribe" button only opens the channel), never cover the player, always keep the app's ID as the page address. The list comes from `tools/data/videos.json`, completed by `assets/videos.json` on the site, so a new video needs no new version of the app.
- **On the phone**: every text and the A1 sounds are inside; other sounds are kept after the first play, per lesson or per level. Recordings, drafts, words and reminders never leave the phone. No usage statistics in the app.
- **Account**: same Supabase project and item ids as the site (`lesson:<id>`, `speak:<topic>-<level>`), sign-in with the code sent by email.
- **Every text is written in French and English side by side**: `t('…', '…')`. Never "gratuit" or "free" in the interface.
- **Try it**: in `mobile/`, `npm ci`, `npm run types`, `npm run web` (preview in a browser). `.github/workflows/mobile.yml` builds the Android test file and goes through the app on a virtual phone (`scripts/try_android.py`). JG agreed to these builds on 2027-01-01. They publish nothing.
- **App ID** `com.jgslearningenglish.app`: permanent after the first release. Listing texts, pictures and privacy answers: `mobile/store/`.
- **Before going live**: JG sets the SMTP and both email templates; `tools/app/account_delete.sql` is applied to Supabase (Google requires account deletion in the app).
- **Only JG** opens the developer account, pays, keeps the signing key and sends the app. Never commit a key.

## Lessons sent to the phone app (2027-01-02, JG: "une application correcte, à jour")
- `tools/build.py` also writes `docs/assets/app/v1/` (lessons and Speak units, by `tools/app_content.py`) and `docs/assets/videos.json`. The phone app (`mobile/src/lib/updates.ts`) fetches from there the lessons corrected since it was made. So a lesson corrected in `tools/data/`, built and merged also reaches the phones, without a new version of the app.
- Nothing more to do when correcting a lesson. Never remove or rename `assets/app/v1/`: installed apps read it. A change of format goes to `v2/`, beside it.
