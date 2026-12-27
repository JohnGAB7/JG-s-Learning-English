"""Block 3 of the series "English in Real Life": talking about the past in every part of daily life.

Same format as present.py and futur.py (JG, 2026-12-24 to 27). Rules taken from lessons A2-041, A2-042, A2-043,
A2-044, B1-091 and B1-093 of the site (past simple, past continuous, used to, present perfect or past simple,
past perfect).
"""

BLOC = {
    "id": "vie-passe",
    "niveau": "A1–B2",
    "numero": 3,
    "titre": "The past in real life",
}

OUVERTURE = {
    "accroche": [
        ("john", "Hello! Let's make English clearer, more natural, and easier to use in everyday life.", "salue"),
        ("apprenante", "I have seen Leo yesterday. He didn't went to work, there is two days.", "inquiete"),
        ("marvette", "Almost! Three mistakes in two short sentences, and all three are about the past.", "presente"),
        ("john", "Today, we tell stories in English: our weekend, our childhood, our work, our travels, our little accidents.", "explique"),
        ("marvette", "By the end, you will choose the right past every time, and tell your stories naturally.", "pouce"),
    ],
    "journee": {
        "titre": "John's last week",
        "entetes": ["John says…", "Which past?"],
        "lignes": [
            ["I visited my parents on Sunday.", "past simple: finished time"],
            ["I saw Leo two days ago.", "irregular verb + ago"],
            ["I was cooking when Kemi called.", "past continuous + past simple"],
            ["I used to live in Liège.", "used to: old habit"],
            ["When I arrived, the film had started.", "past perfect: earlier past"],
            ["I've been to Canada twice.", "present perfect: no time given"],
        ],
        "dit": [
            ("john", "Here's my week. I visited my parents on Sunday. I saw Leo two days ago. I was cooking when Kemi called.", "montre"),
            ("marvette", "He used to live in Liège. When he arrived at the cinema, the film had started. And he's been to Canada twice.", "presente"),
            ("john", "Six sentences about the past, and five different forms. Let's see when to use each one.", "reflechi"),
        ],
    },
}

CARTE = {
    "titre": "Map of the past",
    "craie": "I went = finished. I was going = in progress. I had gone = before another past.",
    "aide_fr": "Le passé composé français ≠ present perfect anglais.",
    "dit": [
        ("marvette", "The past simple, I worked, I went, tells a finished action at a finished time: yesterday, last week, in 2019.", "presente"),
        ("john", "The past continuous, I was working, shows an action in progress. And the past perfect, I had left, goes back to an even earlier past.", "explique"),
    ],
    "tableau": {
        "titre": "Five ways to talk about the past",
        "entetes": ["Use", "Example"],
        "lignes": [
            ["finished action, time given", "I called her yesterday."],
            ["in progress, interrupted", "I was driving when it started."],
            ["old habit, not now", "I used to smoke."],
            ["earlier past", "The bus had left when I arrived."],
            ["experience, no time given", "I've seen this film."],
        ],
        "dit": [
            ("john", "Be careful with French. J'ai vu looks like a present perfect, but with yesterday, last week or ago, English uses the past simple: I saw him yesterday.", "montre"),
            ("marvette", "Keep this map in mind. Now, let's tell the story of a whole week.", "pouce"),
        ],
    },
}

CHAPITRES = [
    {
        "titre": "Last weekend",
        "decor": "Monday morning, at the coffee machine",
        "personnages": {"apprenante": "", "john": ""},
        "scene": [
            ("john", "How was your weekend?", "explique"),
            ("apprenante", "Great! I went to the market on Saturday and I bought some fresh fish.", "rire"),
            ("john", "Did you cook it?", "explique"),
            ("apprenante", "Yes, I invited two friends. We stayed up until midnight. And you?", "explique"),
            ("john", "I didn't do much. I watched a film and I slept a lot!", "rire"),
        ],
        "pourquoi": [
            ["How was your weekend?", "be in the past: was / were"],
            ["I went to the market.", "irregular verb: go → went"],
            ["Did you cook it?", "question: did + base verb"],
            ["I invited two friends.", "regular verb: -ed"],
            ["I didn't do much.", "didn't + base verb"],
        ],
        "regle": {
            "titre": "The past simple",
            "craie": "I worked / I went. Did you go? — Yes, I did. I didn't go. (did + base verb)",
            "aide_fr": "Après did / didn't : verbe à la base, sans -ed.",
            "dit": [
                ("marvette", "Regular verbs take -ed: worked, invited, stayed. Irregular verbs have their own form: went, bought, slept.", "presente"),
                ("john", "In questions and negatives, did carries the past, so the verb goes back to its base form: did you go? I didn't go.", "explique"),
            ],
        },
        "erreurs": [
            ("Did you went out?", "Did you go out?", "After did, use the base verb.", "Après did : base verbale."),
            ("I didn't saw the film.", "I didn't see the film.", "After didn't, use the base verb.", "Après didn't : base verbale."),
        ],
        "atoi": {
            "consigne": "Put the verb in the past simple.",
            "items": [
                ("Yesterday, I ___ (buy) a new phone.", "bought"),
                ("___ you ___ (enjoy) the party?", "Did … enjoy"),
                ("She ___ (not come) to the meeting.", "didn't come"),
            ],
        },
    },
    {
        "titre": "Childhood memories",
        "decor": "Looking at old photos",
        "personnages": {"apprenante": "", "Grandma": "voisine-ainee-pied"},
        "scene": [
            ("Grandma", "Look at this photo! You used to have such long hair.", "neutre"),
            ("apprenante", "Ha! And we used to spend every summer at your house.", "rire"),
            ("Grandma", "Yes. Every morning, you would wake up early and run to the garden.", "neutre"),
            ("apprenante", "I didn't use to like vegetables, but I loved your tomatoes!", "explique"),
            ("Grandma", "I was born in this village, you know. Things were very different then.", "neutre"),
        ],
        "pourquoi": [
            ["You used to have long hair.", "used to: true before, not now"],
            ["We used to spend every summer…", "used to: old habit"],
            ["You would wake up early.", "would: repeated action in a story"],
            ["I didn't use to like vegetables.", "negative: didn't use to"],
            ["I was born in this village.", "born: always was / were"],
        ],
        "regle": {
            "titre": "Used to",
            "craie": "I used to play football (not now). I didn't use to like it. I was born in 1990.",
            "aide_fr": "Used to = « avant, je… » ; je suis né = I was born.",
            "dit": [
                ("marvette", "Used to talks about habits and situations that were true in the past but are not true now: I used to play football.", "presente"),
                ("john", "In negatives and questions, it's use to, without d: I didn't use to like it. And for your birth, always the past: I was born in 1990.", "explique"),
            ],
        },
        "erreurs": [
            ("I am born in Douala.", "I was born in Douala.", "Born is always in the past: was or were.", "Je suis né = I was born."),
            ("As a kid, I use to swim.", "As a kid, I used to swim.", "Used to always ends with -d.", "Used to : toujours avec -d."),
        ],
        "atoi": {
            "consigne": "Complete with used to.",
            "items": [
                ("I ___ (live) in a small village. Now I live in Brussels.", "used to live"),
                ("He ___ (not like) coffee, but now he drinks three a day.", "didn't use to like"),
            ],
        },
    },
    {
        "titre": "Your career",
        "decor": "Job interview",
        "personnages": {"john": "", "Mrs Gagnon": "responsable-pied"},
        "scene": [
            ("Mrs Gagnon", "Tell me about your experience.", "neutre"),
            ("john", "I worked in a bank from 2019 to 2022. Then I joined an insurance company.", "explique"),
            ("Mrs Gagnon", "And how long have you been there?", "neutre"),
            ("john", "I've worked there for two years. Last year, I managed my first big project.", "explique"),
            ("Mrs Gagnon", "Have you ever worked abroad?", "neutre"),
            ("john", "Not yet, but I spent six months in Ottawa as a student.", "pouce"),
        ],
        "pourquoi": [
            ["I worked in a bank from 2019 to 2022.", "finished period: past simple"],
            ["I've worked there for two years.", "still true now: present perfect"],
            ["Last year, I managed a project.", "finished time: past simple"],
            ["Have you ever worked abroad?", "experience, no time: present perfect"],
            ["I spent six months in Ottawa.", "finished: past simple"],
        ],
        "regle": {
            "titre": "Past simple or present perfect?",
            "craie": "Finished time (yesterday, ago) → past simple. No time, or still true → present perfect.",
            "aide_fr": "Avec yesterday, last year, ago : jamais le present perfect.",
            "dit": [
                ("marvette", "When the time is finished, use the past simple: I worked in a bank from 2019 to 2022. Last year, I managed a project.", "presente"),
                ("john", "When there is no time, or when it is still true now, use the present perfect: I've worked there for two years. Have you ever worked abroad?", "explique"),
            ],
        },
        "erreurs": [
            ("I have finished my studies in 2020.", "I finished my studies in 2020.", "With a finished date, use the past simple.", "Date passée précise : prétérit."),
        ],
        "atoi": {
            "consigne": "Past simple or present perfect?",
            "items": [
                ("I ___ (start) this job three years ago.", "started"),
                ("___ you ever ___ (give) a presentation in English?", "Have … given"),
            ],
        },
    },
    {
        "titre": "Shopping problems",
        "decor": "Back at the shop",
        "personnages": {"apprenante": "", "Thomas": "serveur-cafe-pied"},
        "scene": [
            ("apprenante", "Hello. I bought this kettle here last week, and it broke yesterday.", "explique"),
            ("Thomas", "I'm sorry to hear that. What happened?", "neutre"),
            ("apprenante", "I was making tea when it suddenly stopped. I didn't drop it.", "explique"),
            ("Thomas", "Did you keep the receipt?", "neutre"),
            ("apprenante", "Yes, here it is. I paid by card.", "pouce"),
        ],
        "pourquoi": [
            ["I bought this kettle last week.", "finished time: past simple"],
            ["It broke yesterday.", "irregular: break → broke"],
            ["What happened?", "question with what as subject: no did"],
            ["I was making tea when it stopped.", "action in progress, interrupted"],
            ["Did you keep the receipt?", "did + base verb"],
        ],
        "regle": {
            "titre": "Questions about the past",
            "craie": "Did you keep it? · What did you buy? · What happened? (no did: what is the subject)",
            "aide_fr": "Pas de did quand who / what est le sujet.",
            "dit": [
                ("marvette", "Most questions about the past need did: did you keep the receipt? What did you buy?", "presente"),
                ("john", "But when who or what is the subject, there's no did: what happened? Who broke it?", "explique"),
            ],
        },
        "erreurs": [
            ("What did happen?", "What happened?", "What is the subject: no did.", "What = sujet : pas de did."),
        ],
        "atoi": {
            "consigne": "Make the question.",
            "items": [
                ("(you / pay) How ___?", "did you pay"),
                ("(break / the window) Who ___?", "broke the window"),
            ],
        },
    },
    {
        "titre": "A travel story",
        "decor": "Telling a travel story",
        "personnages": {"john": "", "Bruno": "voisin-chemise-jaune-pied"},
        "scene": [
            ("Bruno", "So, how was Montreal?", "neutre"),
            ("john", "Amazing, but the first day was crazy. I was waiting for my bag when the alarm went off.", "explique"),
            ("Bruno", "No way! What were you doing when it happened?", "neutre"),
            ("john", "I was talking to my mother on the phone. Everybody ran outside.", "explique"),
            ("Bruno", "And then?", "neutre"),
            ("john", "While we were standing in the snow, a man offered us hot chocolate!", "rire"),
        ],
        "pourquoi": [
            ["I was waiting when the alarm went off.", "long action + short action"],
            ["What were you doing?", "action in progress at that moment"],
            ["Everybody ran outside.", "short, finished action"],
            ["While we were standing in the snow…", "while + past continuous"],
        ],
        "regle": {
            "titre": "Past continuous",
            "craie": "was / were + -ing = in progress. I was sleeping when the phone rang.",
            "aide_fr": "L'imparfait (action en cours) = past continuous.",
            "dit": [
                ("marvette", "The past continuous, was or were plus -ing, shows an action in progress: I was waiting for my bag.", "presente"),
                ("john", "Then a short action interrupts it, in the past simple: when the alarm went off. While goes with the long action: while we were standing in the snow.", "explique"),
            ],
        },
        "erreurs": [
            ("I was sleep when you called.", "I was sleeping when you called.", "Past continuous: was + -ing.", "Was / were + verbe en -ing."),
        ],
        "atoi": {
            "consigne": "Past simple or past continuous?",
            "items": [
                ("I ___ (walk) home when it started to rain.", "was walking"),
                ("While she was reading, the lights ___ (go) out.", "went"),
            ],
        },
    },
    {
        "titre": "A little accident",
        "decor": "At the doctor's",
        "personnages": {"apprenante": "", "Doctor": "infirmiere-pied"},
        "scene": [
            ("Doctor", "So, what happened to your ankle?", "neutre"),
            ("apprenante", "I fell down the stairs two days ago. I was carrying a big box.", "inquiete"),
            ("Doctor", "Did you put ice on it?", "neutre"),
            ("apprenante", "Yes, I did. And I had already taken a painkiller before I called you.", "explique"),
            ("Doctor", "Good. Nothing is broken. You were lucky.", "neutre"),
        ],
        "pourquoi": [
            ["I fell two days ago.", "ago = il y a: past simple"],
            ["I was carrying a big box.", "in progress at that moment"],
            ["Did you put ice on it?", "did + base verb"],
            ["I had already taken a painkiller before I called.", "past perfect: first action"],
            ["You were lucky.", "be: were with you"],
        ],
        "regle": {
            "titre": "Ago and the earlier past",
            "craie": "two days ago (il y a deux jours) · I had taken a pill before I called. (had + past participle)",
            "aide_fr": "« Il y a deux jours » = two days ago, à la fin.",
            "dit": [
                ("marvette", "Il y a deux jours is two days ago, at the end of the sentence, with the past simple: I fell two days ago.", "presente"),
                ("john", "To show that one past action happened before another, use the past perfect, had plus the past participle: I had taken a painkiller before I called.", "explique"),
            ],
        },
        "erreurs": [
            ("I fell there is two days.", "I fell two days ago.", "Il y a + time = time + ago.", "Il y a deux jours = two days ago."),
            ("I have fallen yesterday.", "I fell yesterday.", "Yesterday is finished: past simple.", "Yesterday : prétérit."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("I met her three years ___.", "ago"),
                ("When we arrived, the film ___ (already start).", "had already started"),
            ],
        },
    },
    {
        "titre": "Cooking disaster",
        "decor": "A burnt dinner",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("apprenante", "What's that smell? What did you do?", "explique"),
            ("john", "I forgot the rice! I was answering an email and I didn't hear the timer.", "gene"),
            ("apprenante", "Oh no. Did you add water?", "explique"),
            ("john", "I did, but I didn't add enough. Then I left it on high heat.", "gene"),
            ("apprenante", "Never mind. We ordered pizza last time too!", "rire"),
        ],
        "pourquoi": [
            ["What did you do?", "did + do (two verbs!)"],
            ["I forgot the rice!", "irregular: forget → forgot"],
            ["I was answering an email.", "in progress"],
            ["I didn't hear the timer.", "didn't + base verb"],
            ["I left it on high heat.", "irregular: leave → left"],
        ],
        "regle": {
            "titre": "Irregular verbs of the kitchen",
            "craie": "forget → forgot · leave → left · eat → ate · drink → drank · make → made",
            "aide_fr": "Les verbes irréguliers les plus utiles s'apprennent par cœur.",
            "dit": [
                ("marvette", "The most common verbs are irregular. In the kitchen: forget, forgot. Leave, left. Eat, ate. Drink, drank. Make, made.", "presente"),
                ("john", "And with did: what did you do? Here, do is the main verb, so you need both: did and do.", "explique"),
            ],
        },
        "erreurs": [
            ("What you did yesterday?", "What did you do yesterday?", "Question: did + subject + base verb.", "Question : did + sujet + base verbale."),
        ],
        "atoi": {
            "consigne": "Put the verb in the past simple.",
            "items": [
                ("We ___ (eat) too much at dinner.", "ate"),
                ("He ___ (make) a cake for her birthday.", "made"),
            ],
        },
    },
    {
        "titre": "The match",
        "decor": "Talking about last night's match",
        "personnages": {"john": "", "Daniel": "voisin-lunettes-pied"},
        "scene": [
            ("Daniel", "Did you watch the match last night?", "neutre"),
            ("john", "Yes! They were losing two nil at half-time.", "explique"),
            ("Daniel", "And they won three two, right?", "neutre"),
            ("john", "Exactly. Leo scored in the last minute. Everybody was jumping!", "rire"),
            ("Daniel", "I missed it. I fell asleep before the second half!", "neutre"),
        ],
        "pourquoi": [
            ["Did you watch the match?", "question: did"],
            ["They were losing at half-time.", "situation at that moment"],
            ["They won three two.", "irregular: win → won"],
            ["Leo scored in the last minute.", "short, finished action"],
            ["Everybody was jumping!", "scene in progress"],
        ],
        "regle": {
            "titre": "Telling a match",
            "craie": "Background → past continuous: they were losing. Events → past simple: he scored, they won.",
            "aide_fr": "Décor : past continuous. Événements : prétérit.",
            "dit": [
                ("marvette", "To tell a match or any story, the background is in the past continuous: they were losing, everybody was jumping.", "presente"),
                ("john", "The events, one after the other, are in the past simple: Leo scored, they won.", "explique"),
            ],
        },
        "erreurs": [],
        "atoi": {
            "consigne": "Complete the story.",
            "items": [
                ("It ___ (rain) when the match started.", "was raining"),
                ("In the 90th minute, she ___ (score) the winning goal.", "scored"),
            ],
        },
    },
    {
        "titre": "Missed calls",
        "decor": "Calling back",
        "personnages": {"apprenante": "", "Ama": "voisine-tresses-pied"},
        "scene": [
            ("Ama", "Hi! I called you three times this morning!", "neutre"),
            ("apprenante", "Sorry, I was driving when you called. Did you leave a message?", "explique"),
            ("Ama", "Yes. Did you get it?", "neutre"),
            ("apprenante", "Not yet. I only saw your missed calls when I arrived.", "explique"),
            ("Ama", "No problem. I just wanted to invite you to dinner!", "neutre"),
        ],
        "pourquoi": [
            ["I called you three times this morning.", "this morning is finished"],
            ["I was driving when you called.", "in progress + interruption"],
            ["Did you get it?", "did + base verb"],
            ["I only saw them when I arrived.", "two short past actions"],
            ["I just wanted to invite you.", "polite past: wanted"],
        ],
        "regle": {
            "titre": "Explaining what you were doing",
            "craie": "Sorry, I was driving when you called. · I was in a meeting. · I didn't hear my phone.",
            "aide_fr": "Pour s'excuser : I was + -ing when you called.",
            "dit": [
                ("marvette", "To explain why you missed a call, say what was in progress: sorry, I was driving when you called.", "presente"),
                ("john", "And I just wanted to is a soft, polite way to say why you called: I just wanted to invite you.", "explique"),
            ],
        },
        "erreurs": [
            ("Sorry, I drove when you called.", "Sorry, I was driving.", "An action in progress: past continuous.", "Action en cours : past continuous."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("Sorry, I ___ (sleep) when you called.", "was sleeping"),
                ("___ you ___ (get) my message?", "Did … get"),
            ],
        },
    },
    {
        "titre": "Feelings",
        "decor": "Talking about a hard day",
        "personnages": {"john": "", "Omar": "etudiant-pied"},
        "scene": [
            ("Omar", "You look happy! Yesterday you were so stressed.", "neutre"),
            ("john", "I was! I had an exam and I was really nervous.", "explique"),
            ("Omar", "How did it go?", "neutre"),
            ("john", "It went well. I felt relieved when I finished.", "rire"),
            ("Omar", "Were you surprised?", "neutre"),
            ("john", "A little. I didn't expect such easy questions.", "explique"),
        ],
        "pourquoi": [
            ["You were so stressed.", "be: were with you, we, they"],
            ["I was really nervous.", "be: was with I, he, she, it"],
            ["How did it go?", "did + go"],
            ["I felt relieved.", "irregular: feel → felt"],
            ["Were you surprised?", "question with be: no did"],
        ],
        "regle": {
            "titre": "Was / were",
            "craie": "I / he / she / it was · you / we / they were · Were you tired? (no did with be)",
            "aide_fr": "Avec be : pas de did. Were you…? / I wasn't…",
            "dit": [
                ("marvette", "The verb be has two past forms: was for I, he, she and it; were for you, we and they.", "presente"),
                ("john", "With be, no did: were you surprised? I wasn't nervous. Not: did you be.", "explique"),
            ],
        },
        "erreurs": [
            ("Did you be tired?", "Were you tired?", "With be, no did.", "Avec be : pas de did."),
        ],
        "atoi": {
            "consigne": "Was or were?",
            "items": [
                ("We ___ very happy with the result.", "were"),
                ("___ she at the party?", "Was"),
            ],
        },
    },
    {
        "titre": "Telling a story",
        "decor": "Story time",
        "personnages": {"marvette": "", "Omar": "etudiant-pied"},
        "scene": [
            ("Omar", "So, did you get to the concert on time?", "neutre"),
            ("marvette", "No! When I arrived, the concert had already started.", "presente"),
            ("Omar", "Oh no. What had happened?", "neutre"),
            ("marvette", "I had left my ticket at home, so I went back to get it.", "presente"),
            ("Omar", "Classic! And was it good?", "neutre"),
            ("marvette", "Amazing. I'd never seen them live before.", "rire"),
        ],
        "pourquoi": [
            ["When I arrived, it had already started.", "past perfect: before I arrived"],
            ["I had left my ticket at home.", "earlier action"],
            ["So I went back.", "next event: past simple"],
            ["I'd never seen them live before.", "experience before that moment"],
        ],
        "regle": {
            "titre": "The past perfect",
            "craie": "had + past participle = earlier past. When I arrived, the film had started.",
            "aide_fr": "Plus-que-parfait = past perfect (had + participe).",
            "dit": [
                ("marvette", "In a story, when you go back to an earlier moment, use had plus the past participle: I had left my ticket at home.", "presente"),
                ("john", "Compare: when I arrived, the film started means it started as I came in. When I arrived, the film had started means I missed the beginning.", "explique"),
            ],
        },
        "erreurs": [
            ("When I arrived, the train already left.", "The train had already left.", "Before another past action: past perfect.", "Action antérieure : past perfect."),
        ],
        "atoi": {
            "consigne": "Complete with the past perfect.",
            "items": [
                ("She was tired because she ___ (not sleep).", "hadn't slept"),
                ("I ___ never ___ (eat) sushi before that day.", "had … eaten"),
            ],
        },
    },
    {
        "titre": "Then and now",
        "decor": "Back in the old neighbourhood",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("apprenante", "Did you use to live here?", "explique"),
            ("john", "Yes, ten years ago. There used to be a cinema on this corner.", "explique"),
            ("apprenante", "And now it's a supermarket. Do you miss it?", "explique"),
            ("john", "A bit. But I'm used to the city now. I didn't like noise at first.", "rire"),
            ("apprenante", "And now you love it!", "rire"),
        ],
        "pourquoi": [
            ["Did you use to live here?", "question: did + use to"],
            ["There used to be a cinema.", "there used to be = autrefois il y avait"],
            ["I'm used to the city now.", "be used to = être habitué (present!)"],
            ["I didn't like noise at first.", "finished: past simple"],
        ],
        "regle": {
            "titre": "Used to or be used to?",
            "craie": "I used to live here (autrefois). I'm used to the noise (je suis habitué).",
            "aide_fr": "Used to + verbe = autrefois ; be used to + nom / -ing = habitué.",
            "dit": [
                ("marvette", "Used to plus a verb is about the past: I used to live here. There used to be a cinema.", "presente"),
                ("john", "Be used to means être habitué, and it's followed by a noun or -ing: I'm used to the noise. I'm used to getting up early.", "explique"),
            ],
        },
        "erreurs": [
            ("I was used to play football.", "I used to play football.", "Old habit: used to + base verb, no be.", "Autrefois : used to + base verbale."),
        ],
        "atoi": {
            "consigne": "Used to or be used to?",
            "items": [
                ("There ___ be a bakery here.", "used to"),
                ("I've lived in Canada for years. I ___ the cold.", "am used to"),
            ],
        },
    },
]

BILAN = {
    "consigne": "Quick check: choose the right past.",
    "fin": "Now it's your turn: tell us about your last weekend in the comments, in two or three sentences.",
    "pieges": {
        "titre": "The traps of the past",
        "entetes": ["✗ Don't say", "✓ Say"],
        "lignes": [
            ["I have seen him yesterday.", "I saw him yesterday."],
            ["Did you went?", "Did you go?"],
            ["I didn't saw it.", "I didn't see it."],
            ["There is two days.", "Two days ago."],
            ["I am born in 1990.", "I was born in 1990."],
            ["Did you be tired?", "Were you tired?"],
            ["I was used to play.", "I used to play."],
        ],
        "dit": [
            ("marvette", "Let's check the traps. On the left, mistakes we hear every day. On the right, natural English.", "presente"),
            ("john", "With a finished time, the past simple. After did and didn't, the base verb. Ago at the end. Was born. And no did with be.", "montre"),
            ("marvette", "And for old habits: I used to play, without was.", "presente"),
        ],
    },
    "quiz": [
        ("I ___ (see) Leo last week.", "saw"),
        ("___ you ___ (go) out on Saturday?", "Did … go"),
        ("I ___ (cook) when the phone rang.", "was cooking"),
        ("When we arrived, they ___ (leave).", "had left"),
        ("She ___ (live) in Paris. Now she lives here.", "used to live"),
    ],
    "a_retenir": [
        "Past simple = finished action, finished time (yesterday, last year, ago).",
        "Did / didn't + base verb; with be: was / were, no did.",
        "Past continuous = action in progress, often interrupted.",
        "Past perfect (had + participle) = the earlier past in a story.",
        "Used to = old habits; be used to = être habitué.",
    ],
}
