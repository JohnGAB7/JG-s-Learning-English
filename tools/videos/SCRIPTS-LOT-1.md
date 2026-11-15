# Shorts, batch 1: key concepts, one per level (vertical 9:16, ≤ 2 min 55)

The LONG horizontal lesson videos (16:9, YouTube + embedded on the site) are generated from the lessons by `tools/videos/script_long.py` into `tools/videos/long/<id>.md`. These Shorts go to YouTube Shorts, TikTok and Instagram only (not on the site) and point to the site and the long video.

Status: **waiting for ChatGPT's single review** (JG, 2026-11-15: one pass, one concrete solution per point, then Claude produces).

## Common rules for all five videos
- **Format:** vertical 1080×1920, 30 fps, 60 s to 2 min 55 max. Not embedded on the site.
- **Voice:** Kokoro `af_heart` (English) only. No French voice. French appears only as small on-screen captions (marked **FR** below) for a key rule or a trap.
- **Independent brand (JG, 2026-11-15):** JG's Learning English has its own channel (YouTube, TikTok, Instagram). Only its own logo and palette (`tools/palette.css`, `assets/brand/`) appear: **no Actu-Basics logo, name or colours anywhere**. Only the technical engine (rendering, animation, narration timing, subtitles, QC) is reused from Actu-Basics.
- **Animation:** text is built word by word, sentences transform on screen (I am → I'm), and dialogue bubbles pop in timed to the voice. There are no static slides.
- **Subtitles:** burned-in English subtitles, plus an .srt file.
- **Opening:** LONG videos open with the full greeting "Hello! Let's make English clearer, more natural, and easier to use in everyday life." These Shorts open with the visual hook of scene 1 in the first 2 seconds, followed by a quick "Hello!" (no channel name at the start).
- **Closing (last scene, every video, ≈ 8 s):** (1) the full lesson on the website, (2) the next video in the path, (3) the invitation. Voice: "The full lesson is on our website, and the full video is on YouTube. Next, watch <next>. If you enjoyed this video, like it, leave a comment and subscribe! JG's Learning English. Clear English. For everyone." On screen: site link, next-video card, like / comment / subscribe icons. The description carries the credit line "Synthetic voice: Kokoro-82M (Apache-2.0)".
- **Next video in the path:** A1·001 → A1·002 · A2·041 → A2·042 · B1·091 → B1·092 · B2·151 → B2·152 · C1·221 → C1·222 (titles from the programme; the card says "coming soon" until that video exists).
- **Dialogues:** the dialogue comes from the lesson. One voice reads it, with a short pause between speakers. Each speaker has their own bubble colour and name tag.
- **Source:** every sentence comes from the lesson JSON (`tools/data/en/lessons/<id>.json`). Nothing new is taught.

---

## 1. A1·001 — The verb "to be" (≈ 70 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | Title card. "I am" types itself, then the logo appears. | **I am. You are. He is.** | "One small verb. You use it all day: to be." |
| 2 | A table builds line by line: subject on the left, verb sliding in on the right. | I am · you are · he / she / it is · we are · they are | "I am. You are. He is. She is. It is. We are. They are." |
| 3 | Each full form shrinks into its short form, and the apostrophe drops in. | I am → I'm · you are → you're · he is → he's | "In conversation, we say: I'm, you're, he's, we're, they're." |
| 4 | Four icons (name, job, feeling, place) with one sentence each. | I'm Marie. · He's a nurse. · We're tired. · They're in Yaoundé. | "Use it for your name, your job, how you feel, and where you are." |
| 5 | Trap: "I have 25 years" gets a red strike, then morphs into "I'm 25". | FR: *En anglais, l'âge se dit avec « to be ».* | "Careful! Age uses to be. I'm twenty-five. I'm hungry. I'm cold." |
| 6 | "Is cold today" gets a red strike, and "It" slides in. | It's cold today. · FR: *Toujours un sujet.* | "English always needs a subject. It's cold. It's nine o'clock." |
| 7 | Dialogue (Anna / Karim) in chat bubbles, timed to the voice. | lesson dialogue, lines 1-4 | reads lines 1-4 |
| 8 | Negative: "not" squeezes in, then "isn't" / "aren't". | I'm not · he isn't · they aren't | "To say no, add not: I'm not. He isn't. They aren't." |
| 9 | Quick check: "___ you a student?" appears, with a 3 s countdown, then "Are". | ___ you a student? → **Are** | "Your turn. Blank, you a student? … Are you a student?" |
| 10 | Closing: site link + next video + like/comment/subscribe. | Full lesson + exercises: lessons/a1-001 | standard closing (see common rules) |

## 2. A2·041 — Past simple, regular verbs (≈ 80 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | A calendar flips back to "last weekend". | **Yesterday. Last week. Two years ago.** | "Finished actions in the past? You need the past simple." |
| 2 | Verbs get "-ed" stamped on them. | work → worked · visit → visited · call → called | "Regular verbs add -ed: worked, visited, called." |
| 3 | Spelling rules shown as three cards that flip. | live → lived · study → studied · stop → stopped | "Watch the spelling: lived, studied, stopped." |
| 4 | Three sound waves labelled /t/, /d/ and /ɪd/, each lighting up as its word is read. | worked /t/ · played /d/ · wanted /ɪd/ | "Three sounds: worked, played, wanted. Only after t or d do you hear an extra syllable." |
| 5 | Negative: "didn't" slides in and "-ed" falls off the verb. | I didn't watch the match. · FR: *Après « didn't », verbe sans -ed.* | "Negatives use didn't, and the verb goes back to its base: I didn't watch." |
| 6 | Question: "Did" jumps to the front. | Did you enjoy the film? — Yes, I did. | "Questions start with did: Did you enjoy the film? Yes, I did." |
| 7 | Dialogue (Sophie / Daniel, Brussels) in bubbles. A Grand-Place illustration appears behind them. | lesson dialogue, lines 1-6 | reads lines 1-6 |
| 8 | Trap: "I didn't worked" with a red strike on "-ed". | I didn't work yesterday. | "Never two pasts together: I didn't work, not I didn't worked." |
| 9 | Quick check: "Did he ___ (like) them?", with a countdown. | → **like** | "Your turn… Did he like them?" |
| 10 | Closing: site link + next video + like/comment/subscribe. | lessons/a2-041 | standard closing (see common rules) |

## 3. B1·091 — The present perfect (≈ 85 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | Timeline: a past dot, with an arrow reaching to "now". | **Past… connected to now.** | "The present perfect links the past to now." |
| 2 | Formula builds: have / has + past participle. | I've finished · She hasn't called · Have you ever…? | "Have or has, plus the past participle." |
| 3 | Use 1: a life timeline with an "ever / never" sticker. | Have you ever eaten ndolé? · I've never driven on the left. | "Use one: life experience. Have you ever…? I've never…" |
| 4 | Use 2: a broken-glasses icon. "just / already / yet" tags fly in. | I've just sent you the file. · Not yet. | "Use two: a past action with a result now. Just, already, yet." |
| 5 | Use 3: a bar from 2016 to now. "for" measures it and "since" pins the start. | She has been a nurse since 2016. · for twenty years | "Use three: still true now. For a period, since a starting point." |
| 6 | Split screen: a finished-time box ("yesterday", "in 2019") goes to the past simple. | I saw him yesterday. · FR: *Moment terminé = prétérit.* | "But with a finished time, like yesterday, use the past simple: I saw him yesterday." |
| 7 | Dialogue (Tom / Amina, Brussels) in bubbles. | lesson dialogue, lines 1-6 | reads lines 1-6 |
| 8 | Trap: "I live here since 2015" with a red strike, then it morphs. | I've lived here since 2015. · FR: *« depuis » = present perfect.* | "French speakers say I live here since… In English: I've lived here since 2015." |
| 9 | Quick check: "How long ___ you ___ in Canada?" | → have … been | "Your turn… How long have you been in Canada?" |
| 10 | Closing: site link + next video + like/comment/subscribe. | lessons/b1-091 | standard closing (see common rules) |

## 4. B2·151 — The passive voice (≈ 85 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | An empty desk where a laptop used to be. A "STOLEN" stamp lands on it. | **My laptop was stolen.** | "Who stole it? We don't know, so we use the passive." |
| 2 | Formula: be (in a tense) + past participle. The tense slot rotates. | is done · was done · has been done · will be done | "Be, in the right tense, plus the past participle." |
| 3 | Continuous forms: a crane builds a building as "being" slides in. | The house is being built. | "In progress? Add being: the house is being built." |
| 4 | "by" appears on screen, then fades when it isn't useful. | Things Fall Apart was written by Chinua Achebe. · The bridge was built in 1932. | "Keep by only when the agent matters." |
| 5 | Two-object verbs: an arrow swaps the person to the front. | I was given a laptop. · The problem was explained to me. | "With give, send, offer, the person can come first. But not with explain." |
| 6 | Dialogue (Sophie / Daniel, Montreal) in bubbles. A police-tape illustration sits in the background. | lesson dialogue, lines 1-6 | reads lines 1-6 |
| 7 | Traps: three cards flip, each red, then green. | I was born · it happened · is being built · FR: *« born » toujours au passif ; « happen » jamais.* | "Three classics: I was born. It happened, never was happened. It's being built." |
| 8 | Quick check: "An email ___ (send) this afternoon." | → will be sent | "Your turn… An email will be sent this afternoon." |
| 9 | Closing: site link + next video + like/comment/subscribe. | lessons/b2-151 | standard closing (see common rules) |

## 5. C1·221 — Idioms at work (≈ 90 s)

| # | Visual / animation | On-screen text | Voice-over (EN) |
|---|---|---|---|
| 1 | A video-call grid with four tiles lighting up. | **Let's get the ball rolling.** | "Native speakers at work talk in idioms. Here are the ones you'll hear most." |
| 2 | The chunk is locked with a padlock icon, so the preposition can't move. | on the same page (not *in*) | "Idioms are fixed chunks. On the same page, never in the same page." |
| 3 | Meeting idioms with icons. | bring someone up to speed · touch base · take it offline · keep someone in the loop | "In meetings: bring someone up to speed, touch base, take it offline, keep me in the loop." |
| 4 | Workload idioms: a snow pile on a desk, a ball dropping. | snowed under · drop the ball · on the back burner · cut corners | "Workload: I'm snowed under. I dropped the ball. Let's put it on the back burner. Don't cut corners." |
| 5 | Results: a ruler marked "ballpark" and a bottom line underlined. | ballpark figure · the bottom line · back to the drawing board | "Results: a ballpark figure, the bottom line, back to the drawing board." |
| 6 | Dialogue (Nadia / Tom / Awa) on the call grid, with the speaking tile highlighted. | lesson dialogue, lines 1-6 | reads lines 1-6 |
| 7 | Register switch: a meeting idiom becomes the formal equivalent on a client email. | snowed under → very busy · ballpark → approximate estimate · FR: *Idiome en réunion, mot neutre avec un client.* | "With a client, or in formal writing, use the neutral word." |
| 8 | Jargon bin: "circle back", "synergy" thrown into a bin, with plain words replacing them. | circle back → discuss later | "And avoid empty jargon. Plain English is stronger." |
| 9 | Quick check: "He doesn't pull his ___." | → weight | "Your turn… He doesn't pull his weight." |
| 10 | Closing: site link + next video + like/comment/subscribe. | lessons/c1-221 | standard closing (see common rules) |

---

## Production checklist (after the review)
1. Apply ChatGPT's single review: one concrete solution per point.
2. Write the five YAML scene files for the engine (FR captions, EN voice) and render the previews.
3. QC: safe zones, mobile readability, subtitle sync, and listening to the whole voice track.
4. Publish to `docs/media/videos/<id>.mp4`, with a player on the lesson page (FR and EN). The "coming soon" label is removed only once the file exists.
