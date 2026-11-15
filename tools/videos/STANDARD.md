# Video Production & Pedagogy Standard — JG's Learning English

This standard applies to every video in the A1–C1 programme (decided by JG and ChatGPT on PR #5, 2026-11-15). The A1-001 pilot is where it gets validated. It is a working framework, not a fixed formula: each video keeps the **pedagogical functions** below, but the order and the activities serve the content.

Each item is tagged with its status:
- **[implemented]**: the engine does it automatically.
- **[prepared]**: the data is generated, but a person enters it by hand (YouTube Studio).
- **[manual]**: a person decides or checks it.

## 0. Fixed decisions (do not reopen)
- **Voice:** English only, Kokoro `af_heart`. French appears only as small on-screen captions (`FR · …`).
- **Brand:** the brand is JG's Learning English only: its own logo, its green / cream / gold palette, Source Serif 4 and Inter. There is never any Actu-Basics branding.
- **Opening:** "Hello! Let's make English clearer, more natural, and easier to use in everyday life."
- **Closing:**
  - spoken: "You'll find the lesson and practice materials in the link in the description.", then the next video, then like / comment / subscribe;
  - signature: "JG's Learning English. Clear English. For everyone."
- **No URL, domain or page path in any video**, spoken or on screen. The link lives in the video description, so it can change without a new export.
- **Content:** all teaching content comes from the lesson (`tools/data/en/lessons/<id>.json`). The only original lines are editorial: greeting, transitions, prompts and closing.
- **Website integration** is done at the end of the project, the same way as in Le Monde en chiffres. It is out of scope here.

## 1. The twelve pedagogical functions

The generator (`script_long.py`) stores each scene's function in its `stage` field. On screen, a discreet lesson map appears under the lesson label: one dot per stage, with the current stage named. This makes the structure recognisable from one video to the next **[implemented]**.

| # | Function | `stage` | What the engine does for a lesson (grammar family) |
|---|---|---|---|
| 1 | Opening / Hook | `opening` | Greeting, then **two real lines from the lesson dialogue**, with "Can you say this?" and "By the end of this video, you can say this too." |
| 2 | Learning goals | `goals` | CEFR level + number + title, then the lesson objectives ticking in one by one. |
| 3 | Warm-up / Retrieval | `warmup` | One item from the first exercise, timed, **with the answer withheld** ("We'll check it later"). It is revealed in step 10. |
| 4 | Context / Model | `model` | The situation (with an illustration), then the full dialogue, **listen only**, with a speaking indicator. |
| 5 | Understand the point | `understand` | Pattern (subject → verb arrows), sections, tables read cell by cell, examples that assemble word by word with an illustration, tips, vocabulary cards. |
| 6 | Notice the language | `notice` | Pronunciation (IPA shown and **spoken as real phonemes**), and the lesson's "nuances" (two correct forms, different use) when it has them. |
| 7 | Common mistakes / Contrast | `mistakes` | The wrong form is tinted and struck out; after a beat, the correction assembles on green, then the reason. |
| 8 | Guided practice | `practice` | One instruction at a time, a countdown ring for thinking time, then the answer, highlighted. |
| 9 | Real-life transfer | `transfer` | Listen and repeat the dialogue line by line, then the personal open task (20 s timer), then the model answer. |
| 10 | Knowledge check | `check` | The warm-up answer, then **items not shown before** (active recall). Native YouTube quizzes go here too (§4). |
| 11 | Recap | `recap` | The lesson's takeaways. |
| 12 | Next step / Closing | `closing` | "Link in the description" card, next video, like / comment / subscribe, signature. |

**Adaptation already applied (grammar family): steps 7 and 8 are swapped.** The contrast comes *before* practice, so the "Correct the mistake" exercise practises what the learner has just seen. A function with no content is skipped: no fake "mistakes" section, and no "nuances" if the lesson has none.

## 2. Video families

Lessons can set `"famille"` in their JSON. When it is missing, the value is `grammar`, which is correct for the A1–C1 Foundations corpus. The generator rejects any unknown family **[implemented]**. The variants below describe what changes. The `grammar` engine is **[implemented]**; the other families are **[prepared: rules written, engine variants to add when the first lesson of that family goes into production]**.

| Family | Typical activities | Specific scenes | Assessment | Quality criterion |
|---|---|---|---|---|
| grammar | build, transform, complete, reorder, correct | pattern with arrows, tables, contrast | gap-fill, choose the form, correct | the rule is seen in context before it is formalised |
| vocabulary | meaning, collocation, use in a sentence | word card + illustration, collocation grid | choose the word, complete the collocation | each word is heard in a sentence and reused |
| pronunciation | hear, compare, repeat, minimal pairs | sound card (spoken IPA), pair A/B, stress mark | "which word do you hear?" | the learner **hears** and **compares**, it's not just text |
| listening | anticipate, listen for gist, listen for detail | full audio with no text first, then with text | questions before listening, answers after | a real first listen with no transcript |
| speaking | model, shadowing, role-play, personal answer | split dialogue, "your line" with a timer | timed oral answers + model | the learner **speaks** (pauses long enough) |
| reading | predict, skim, scan, vocabulary in context | text revealed paragraph by paragraph | comprehension questions | the text is read on screen at a readable pace |
| writing | model, analyse, plan, write | annotated model, checklist | open task + model answer | criteria visible before writing |
| review | spaced recall, mixed practice | questions from several lessons | retrieval with no help first | no new teaching |

## 3. CEFR progression
- **A1–A2:**
  - very clear instructions and concrete examples;
  - FR captions for rules and pitfalls;
  - 4 s answer pause, repeat pauses;
  - voice at Kokoro speed 0.9.
- **B1–B2:**
  - explanations in English (B1 lessons and above are already richer);
  - FR captions limited to pitfalls;
  - fewer guided items, more open tasks.
- **C1:**
  - register, nuance and idiom; the lesson "nuances" are prominent;
  - open, argued tasks;
  - FR captions optional.

Difficulty comes from the content, the density and the autonomy asked of the learner, **not** from the voice speed. The speed stays the same for every level **[implemented]**.

## 4. YouTube interactivity (native quizzes)
- **Format:** each video can have a manifest `tools/videos/quiz/<id>.json`, separate from the rendering. Each entry has:
  - `after_stage`;
  - `question`, `choices` (2–4), `answer`, `explanation`;
  - `objective`, `difficulty`.
- **Timestamps:** `python3 tools/videos/quiz.py <id>` checks YouTube's limits (≤ 10 quizzes, 2–4 choices, answer among the choices). It then calculates each **real** timestamp from the render (`out/<id>-meta.json`, the end of the stage) and writes `out/<id>-quiz.md`, ready to copy **[implemented]**.
- **Entry:** quizzes are added in YouTube Studio by a person. Once saved, a quiz cannot be edited, only deleted and recreated. The engine publishes nothing **[manual]**.
- **How many:**
  - 2–4 well-placed checkpoints: after the main notion, after the contrast, and before the final check;
  - never a quota.
- **Built-in questions:** the questions built into the video work without YouTube (pause, then answer). The native quiz reinforces them; it does not replace them.

## 5. Pace, motion, visuals
- **Voice:** speed 0.9. A breathing beat is added after key moments:
  - section 1.2 s, contrast 1.4 s, instruction 1.2 s;
  - example 0.8 s, word 0.8 s, tip 0.8 s;
  - table row 0.6 s.

  Repeat pauses are 3–4 s, answers 4 s, open task 20 s **[implemented]**.
- **Animation primitives** (`render.py`), each with a cognitive function **[implemented]**:
  - `assemble`: the sentence builds in reading order, in sync with the voice.
  - `highlight` (`Scene.mark`): a marker sweeps under the cell, word or line being read.
  - Table focus: the cells of a row appear and are highlighted in the order they are read.
  - `strike` + correction after a beat, on a red tint, then a green tint.
  - `speak`: an indicator of who is speaking next to the active bubble.
  - Delayed answer: a countdown ring, then the answer is revealed and highlighted.
  - Shapes: `arrow` (subject → form), `qmark` (hook question), lesson map (stage dots).
  - Illustrations: `icon_img` (Noto Color Emoji, OFL) through `icons.py`. Only concrete meanings are illustrated, otherwise there is no icon (dual coding). A word card is illustrated only from its head word. Example sentences are illustrated only at A1–A2: from B1 on, idioms and abstract ideas get no picture, because a literal icon would mislead.
- **Restraint:**
  - one main movement at a time;
  - no bounce, spin or permanent decorative motion;
  - entrances last 0.45 s, with an ease-out.
- **Mobile:**
  - main text ≥ 36 px, labels and FR captions 30 px, titles ≥ 64 px at 1920×1080, readable on a phone in landscape;
  - side margins of 160 px;
  - the contact sheet is the check (§7).

## 6. Production architecture (in the repo)
| Piece | File | Status |
|---|---|---|
| Source content | `tools/data/{en,fr}/lessons/<id>.json` | [implemented] |
| Standard script (scenes + `stage` + family) | `tools/videos/script_long.py` → `long/<id>.md` (human-readable) + `long/<id>.json` (engine) | [implemented] |
| Rendering engine + primitives | `tools/videos/render.py` (`--sheet-only` for a quick check) | [implemented] |
| Illustrations | `tools/videos/icons.py` | [implemented] |
| YouTube quizzes | `tools/videos/quiz/<id>.json` + `tools/videos/quiz.py` | [implemented] / entry [manual] |
| Kokoro voice | `JGLE_KOKORO_DIR` (models not copied here; see the top of `render.py`) | [implemented] |
| Shorts 9:16 | `tools/videos/shorts/<id>.json` (scenes, from the lesson) + `tools/videos/render_short.py` → `out/short-<id>.mp4` + `.srt`; burned-in subtitles; safe zones (content y 300–1330, subtitles y≈1380) | [implemented] |

## 7. Process and quality checklist
1. **Script:**
   - run `python3 tools/videos/script_long.py <id>`;
   - read `long/<id>.md`: one stage per scene, nothing invented.
2. **Educational validation:** check the lesson against Cambridge / British Council if in doubt **[manual]**.
3. **Layout check:** run `python3 tools/videos/render.py <id> --sheet-only`. In `out/<id>-scenes.png`, check that:
   - nothing spills over or overlaps;
   - text is readable;
   - margins are respected.
4. **Render:** run `python3 tools/videos/render.py <id>`. It produces:
   - `out/<id>.mp4`, `.srt` and `-scenes.png`;
   - `-meta.json`, which holds the real duration and the scene start times.
5. **Audio and visual check** **[manual]**, to be listened to all the way through:
   - pronunciation (IPA, names);
   - pauses long enough;
   - subtitles in sync;
   - animations neither distracting nor too fast.
6. **Quizzes:** write `quiz/<id>.json`, then run `python3 tools/videos/quiz.py <id>`, which writes `out/<id>-quiz.md`.
7. **Publishing [manual]:**
   - YouTube: title, description with the lesson link and the credit "Synthetic voice: Kokoro-82M (Apache-2.0)", the .srt subtitles, and the quizzes from `-quiz.md`.
   - Site integration is done at the end of the project.

## 8. Known limits
- Native YouTube quizzes cannot be created automatically, so entry stays manual.
- The engine reads one voice (af_heart) for every character in the dialogues. Different speakers are shown visually (bubbles, side, indicator).
- Illustrations come from a keyword table: a word with no clear icon has none, by design.
- Family variants other than `grammar` are documented but not yet coded (§2). They will be built with the first lesson of each family.
