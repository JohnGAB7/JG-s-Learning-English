# Shorts, batch 1: key concepts, one per level (vertical 9:16, ≤ 2 min 55)

The LONG horizontal lesson videos (16:9, YouTube + embedded on the site) are generated from the lessons by `tools/videos/script_long.py` into `tools/videos/long/<id>.md`. These Shorts go to YouTube Shorts, TikTok and Instagram only (not on the site) and point to the site and the long video.

Status (2026-11-15, 15:30): the **Video Production & Pedagogy Standard** (`tools/videos/STANDARD.md`) now governs every video. Long-video pilot A1-001 v2 rendered under it (12 functions, calmer pace, motion primitives, illustrations, YouTube quiz manifest). A2/B1/B2/C1 long videos: scripts regenerated under the standard, layout checked with `--sheet-only`; rendering after JG validates the pilot. Shorts (2026-11-15, 19:40): vertical renderer `render_short.py` built; the five Shorts are in `shorts/<id>.json`, each part of the voice timed to its on-screen element. Changes from the tables below: only lesson sentences are used (e.g. B2 hook "My car was stolen last night."), the closing points to the full video lesson on the channel (not to the next lesson), and scenes with no source in the lesson (C1 jargon bin) were dropped.

## Common rules for all five videos
- **Format:** vertical 1080×1920, 30 fps, 60 s to 2 min 55 max. Not embedded on the site.
- **Voice:** Kokoro `af_heart` (English) only. No French voice. French appears only as small on-screen captions (marked **FR** below) for a key rule or a trap.
- **Independent brand (JG, 2026-11-15):** JG's Learning English has its own channel (YouTube, TikTok, Instagram). Only its own logo and palette (`tools/palette.css`, `assets/brand/`) appear: **no Actu-Basics logo, name or colours anywhere**. Only the technical engine (rendering, animation, narration timing, subtitles, QC) is reused from Actu-Basics.
- **Animation:** text is built word by word, sentences transform on screen (I am → I'm), and dialogue bubbles pop in timed to the voice. There are no static slides.
- **Subtitles:** burned-in English subtitles, plus an .srt file.
- **Opening (every video, Shorts included; JG, 2026-11-15):** logo animation + the full greeting "Hello! Let's make English clearer, more natural, and easier to use in everyday life." (no channel name at the start).
- **Closing (last scene, every video, ≈ 8 s):** (1) the lesson and practice via the link in the description, (2) the next video in the path, (3) the invitation. **No URL, domain or page path in any video, spoken or on screen** (JG, 2026-11-15: videos stay evergreen; the link lives in the description). Voice: "You'll find the lesson and practice materials in the link in the description. Next, watch <next>. If you enjoyed this video, like it, leave a comment and subscribe! JG's Learning English. Clear English. For everyone." On screen: \"Link in the description\" card, next-video card, like / comment / subscribe icons. The description carries the credit line "Synthetic voice: Kokoro-82M (Apache-2.0)".
- **Next video in the path:** A1·001 → A1·002 · A2·041 → A2·042 · B1·091 → B1·092 · B2·151 → B2·152 · C1·221 → C1·222 (titles from the programme; the card says "coming soon" until that video exists).
- **Dialogues:** the dialogue comes from the lesson. One voice reads it, with a short pause between speakers. Each speaker has their own bubble colour and name tag.
- **Source:** all teaching content (rule, example, trap, dialogue, exercise) comes from the source lesson (`tools/data/en/lessons/<id>.json`) or is a strictly faithful rewording of it. The only original sentences are the fixed editorial elements: opening, neutral transitions, participation prompts and closing. Nothing new is taught.

---

## 1. A1·001 — The verb "to be" (≈ 70 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | Title card. "I am" types itself, then the logo appears. | **I am. You are. He is.** | "One small verb. You use it all day: to be." |
| 2 | A table builds line by line: subject on the left, verb sliding in on the right. | I am · you are · he / she / it is · we are · they are | "I am. You are. He is. She is. It is. We are. They are." |
| 3 | Each full form shrinks into its short form, and the apostrophe drops in. | I am → I'm · you are → you're · he is → he's | "In conversation, we say: I'm, you're, he's, we're, they're." |
| 4 | Four icons (name, job, feeling, place) with one sentence each. | I'm Marie. · He's a nurse. · We're tired. · They're in Yaoundé. | "Use it for your name, your job, how you feel, and where you are." |
| 5 | Trap: "I have 25 years" gets a red strike, then morphs into "I'm 25". | FR: *En anglais, l'âge se dit avec « to be ».* | "Careful! Age uses to be. I'm twenty-five. I'm hungry. I'm cold." |
| 6 | "Is cold today" gets a red strike, and "It" slides in. | It's cold today. · FR: *Un sujet dans chaque phrase (sauf à l’impératif).* | "Most English sentences need a subject; the imperative is the exception. It's cold. It's nine o'clock." |
| 7 | Dialogue (Anna / Karim) in chat bubbles, timed to the voice. | Lines 1-4 of 6: Anna: Hi! I'm Anna. Are you new here? / Karim: Yes, I am. I'm Karim. I'm from Douala. / Anna: Nice to meet you, Karim. Are you a student? / Karim: No, I'm not. I'm a nurse. And you? | "Hi! I'm Anna. Are you new here? Yes, I am. I'm Karim. I'm from Douala. Nice to meet you, Karim. Are you a student? No, I'm not. I'm a nurse. And you?" |
| 8 | A job icon: "a" / "an" pops in before the job. | She's a nurse. · He's an engineer. · FR: *Devant un métier : a / an.* | "Before a job, use a or an: She's a nurse. He's an engineer." |
| 9 | Quick check: "___ you a student?" appears, with a 3 s countdown, then "Are". | ___ you a student? → **Are** | "Your turn. Blank, you a student? … Are you a student?" |
| 10 | Closing: link-in-description card + next video + like/comment/subscribe. | Lesson + practice: link in the description | standard closing (see common rules) |

## 2. A2·041 — Past simple, regular verbs (≈ 80 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | A calendar flips back to "last weekend". | **Yesterday. Last week. Two years ago.** | "Finished actions in the past? You need the past simple." |
| 2 | Verbs get "-ed" stamped on them. | work → worked · visit → visited · call → called | "Regular verbs add -ed: worked, visited, called." |
| 3 | Spelling rules shown as three cards that flip. | live → lived · study → studied · stop → stopped | "Watch the spelling: lived, studied, stopped." |
| 4 | Three sound waves labelled /t/, /d/ and /ɪd/, each lighting up as its word is read. | worked /t/ · played /d/ · wanted /ɪd/ | "Three sounds: worked, played, wanted. Only after t or d do you hear an extra syllable." |
| 5 | Negative: "didn't" slides in and "-ed" falls off the verb. | I didn't watch the match. · FR: *Après « didn't », verbe sans -ed.* | "Negatives use didn't, and the verb goes back to its base: I didn't watch." |
| 6 | Question: "Did" jumps to the front. | Did you enjoy the film? — Yes, I did. | "Questions start with did: Did you enjoy the film? Yes, I did." |
| 7 | Dialogue (Sophie / Daniel, Brussels) in bubbles. A Grand-Place illustration appears behind them. | Lines 1-6 of 8: Sophie: Hi Daniel! Did you enjoy your weekend? / Daniel: Yes, I did, thanks. My cousin visited us from Yaoundé. / Sophie: Oh, nice! What did you do? / Daniel: On Saturday we walked around the Grand-Place and we tried some Belgian waffles. / Sophie: Did he like them? / Daniel: He loved them! But it rained on Sunday, so we stayed at home and watched a film. | "Hi Daniel! Did you enjoy your weekend? Yes, I did, thanks. My cousin visited us from Yaoundé. Oh, nice! What did you do? On Saturday we walked around the Grand-Place and we tried some Belgian waffles. Did he like them? He loved them! But it rained on Sunday, so we stayed at home and watched a film." |
| 8 | Trap: "I didn't worked" with a red strike on "-ed". | I didn't work yesterday. | "Never two pasts together: I didn't work, not I didn't worked." |
| 9 | Quick check: "Did he ___ (like) them?", with a countdown. | → **like** | "Your turn… Did he like them?" |
| 10 | Closing: link-in-description card + next video + like/comment/subscribe. | Lesson + practice: link in the description | standard closing (see common rules) |

## 3. B1·091 — The present perfect (≈ 85 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | Timeline: a past dot, with an arrow reaching to "now". | **Past… connected to now.** | "The present perfect links the past to now." |
| 2 | Formula builds: have / has + past participle. | I've finished · She hasn't called · Have you ever…? | "Have or has, plus the past participle." |
| 3 | Use 1: a life timeline with an "ever / never" sticker. | Have you ever eaten ndolé? · I've never driven on the left. | "Use one: life experience. Have you ever…? I've never…" |
| 4 | Use 2: a broken-glasses icon. "just / already / yet" tags fly in. | I've just sent you the file. · Not yet. | "Use two: a past action with a result now. Just, already, yet." |
| 5 | Use 3: a bar from 2016 to now. "for" measures it and "since" pins the start. | She has been a nurse since 2016. · for twenty years | "Use three: still true now. For a period, since a starting point." |
| 6 | Split screen: a finished-time box ("yesterday", "in 2019") goes to the past simple. | I saw him yesterday. · FR: *Moment terminé = prétérit.* | "But with a finished time, like yesterday, use the past simple: I saw him yesterday." |
| 7 | Dialogue (Tom / Amina, Brussels) in bubbles. | Lines 1-6 of 8: Tom: So, how long have you been in Brussels now? / Amina: I've been here for eight months. I arrived in March. / Tom: Have you visited Bruges yet? / Amina: No, not yet, but I've been to Ghent twice. I went there last weekend. / Tom: Have you ever tried waterzooi? / Amina: Never! What is it? | "So, how long have you been in Brussels now? I've been here for eight months. I arrived in March. Have you visited Bruges yet? No, not yet, but I've been to Ghent twice. I went there last weekend. Have you ever tried waterzooi? Never! What is it?" |
| 8 | Trap: "I live here since 2015" with a red strike, then it morphs. | I've lived here since 2015. · FR: *« depuis » = present perfect.* | "French speakers say I live here since… In English: I've lived here since 2015." |
| 9 | Quick check: "How long ___ you ___ in Canada?" | → have … been | "Your turn… How long have you been in Canada?" |
| 10 | Closing: link-in-description card + next video + like/comment/subscribe. | Lesson + practice: link in the description | standard closing (see common rules) |

## 4. B2·151 — The passive voice (≈ 85 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | An empty desk where a laptop used to be. A "STOLEN" stamp lands on it. | **My laptop was stolen.** | "The passive puts the action, or what it affects, first, not the doer. The doer may be unknown, obvious or unimportant: My laptop was stolen." |
| 2 | Formula: be (in a tense) + past participle. The tense slot rotates. | is done · was done · has been done · will be done | "Be, in the right tense, plus the past participle." |
| 3 | Continuous forms: a crane builds a building as "being" slides in. | The house is being built. | "In progress? Add being: the house is being built." |
| 4 | "by" appears on screen, then fades when it isn't useful. | Things Fall Apart was written by Chinua Achebe. · The bridge was built in 1932. | "Keep by only when the agent matters." |
| 5 | Two-object verbs: an arrow swaps the person to the front. | I was given a laptop. · The problem was explained to me. | "With give, send and offer, the person who receives can become the subject: I was given a laptop. With explain, the thing explained stays the subject, and we keep to before the person: The problem was explained to me." |
| 6 | Dialogue (Sophie / Daniel, Montreal) in bubbles. A police-tape illustration sits in the background. | Lines 1-6 of 8: Sophie: Why are the police here? What happened? / Daniel: The office was broken into over the weekend. Three laptops were stolen. / Sophie: Oh no! Was anything else taken? / Daniel: Not as far as we know. The back door was forced open, and the alarm was switched off. / Sophie: And our client files? Were they on those laptops? / Daniel: Don't worry, everything is backed up every night. The data is being restored right now. | "Why are the police here? What happened? The office was broken into over the weekend. Three laptops were stolen. Oh no! Was anything else taken? Not as far as we know. The back door was forced open, and the alarm was switched off. And our client files? Were they on those laptops? Don't worry, everything is backed up every night. The data is being restored right now." |
| 7 | Traps: three cards flip, each red, then green. | I was born · it happened · is being built · FR: *« born » toujours au passif ; « happen » jamais.* | "Three classics: I was born. It happened, never was happened. It's being built." |
| 8 | Quick check: "An email ___ (send) this afternoon." | → will be sent | "Your turn… An email will be sent this afternoon." |
| 9 | Closing: link-in-description card + next video + like/comment/subscribe. | Lesson + practice: link in the description | standard closing (see common rules) |

## 5. C1·221 — Idioms at work (≈ 90 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | A video-call grid with four tiles lighting up. | **Let's get the ball rolling.** | "Native speakers at work talk in idioms. Here are the ones you'll hear most." |
| 2 | The chunk is locked with a padlock icon, so the preposition can't move. | on the same page (not *in*) | "Idioms are fixed chunks. On the same page, never in the same page." |
| 3 | Meeting idioms with icons. | bring someone up to speed · touch base · take it offline · keep someone in the loop | "In meetings: bring someone up to speed, touch base, take it offline, keep me in the loop." |
| 4 | Workload idioms: a snow pile on a desk, a ball dropping. | snowed under · drop the ball · on the back burner · cut corners | "Workload: I'm snowed under. I dropped the ball. Let's put it on the back burner. Don't cut corners." |
| 5 | Results: a ruler marked "ballpark" and a bottom line underlined. | ballpark figure · the bottom line · back to the drawing board | "Results: a ballpark figure, the bottom line, back to the drawing board." |
| 6 | Dialogue (Nadia / Tom / Awa) on the call grid, with the speaking tile highlighted. | Lines 1-6 of 8: Nadia: Morning, everyone. Let's get the ball rolling. Tom, can you bring us up to speed on the Lyon project? / Tom: Sure. The bottom line is that the client didn't like the prototype, so it's back to the drawing board. / Nadia: Oh dear. Do we have a ballpark figure for the extra cost? / Tom: Ballpark, around twelve thousand euros. But we can't cut corners on testing. / Awa: Agreed. And honestly, I'm snowed under with the Douala launch, so I can't take on much more. / Nadia: Understood. Let's put the website update on the back burner, then. | "Morning, everyone. Let's get the ball rolling. Tom, can you bring us up to speed on the Lyon project? Sure. The bottom line is that the client didn't like the prototype, so it's back to the drawing board. Oh dear. Do we have a ballpark figure for the extra cost? Ballpark, around twelve thousand euros. But we can't cut corners on testing. Agreed. And honestly, I'm snowed under with the Douala launch, so I can't take on much more. Understood. Let's put the website update on the back burner, then." |
| 7 | Register switch: a meeting idiom becomes the formal equivalent on a client email. | snowed under → very busy · ballpark → approximate estimate · FR: *Idiome en réunion, mot neutre avec un client.* | "With a client, or in formal writing, use the neutral word." |
| 8 | Jargon bin: "circle back", "synergy" thrown into a bin, with plain words replacing them. | circle back → discuss later | "And avoid empty jargon. Plain English is stronger." |
| 9 | Quick check: "He doesn't pull his ___." | → weight | "Your turn… He doesn't pull his weight." |
| 10 | Closing: link-in-description card + next video + like/comment/subscribe. | Lesson + practice: link in the description | standard closing (see common rules) |

---

## Production checklist
1. Done: ChatGPT's single review applied.
2. Done: scene files (tools/videos/long/<id>.json) and the 16:9 renderer; pilot A1-001 rendered, contact sheet `--sheet-only`.
3. QC: safe zones, mobile readability, subtitle sync, and listening to the whole voice track.
4. Publish to `docs/media/videos/<id>.mp4`, with a player on the lesson page (FR and EN). The "coming soon" label is removed only once the file exists.
