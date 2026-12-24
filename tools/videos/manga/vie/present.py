"""Block 1 of the series "English in Real Life": the present tenses, applied to every part of daily life.

Content written by hand (JG, 2026-12-24, 22:10 Brussels: long videos that apply the lessons to everyday life,
one block of notions per video; 22:17: one video of 35 to 40 minutes per block). Rules taken from lessons
A1-006, A1-008, A1-009, A2-050, B1-091, B1-099 and C1-234 of the site. Read by storyboard_vie.py.

Each chapter: a real-life scene, "Why this tense?" (every verb of the scene and its reason), the rule on the
chalkboard, the typical mistake of a French speaker (OOPS!), then "Your turn" with a pause.
Speakers: "john", "marvette", "apprenante" (Kemi) or a secondary first name from casting.json.
"""

BLOC = {
    "id": "vie-present",
    "niveau": "A1–B2",
    "numero": 1,
    "titre": "The present tenses in real life",
    "sous_titre": "Never get them wrong again",
}

# Chapter 0: opening (accroche page, then John's day told with every present form)
OUVERTURE = {
    "accroche": [
        ("john", "Hello! Let's make English clearer, more natural, and easier to use in everyday life.", "salue"),
        ("apprenante", "I live in Brussels since two years and I am knowing everybody here.", "inquiete"),
        ("marvette", "Almost! Two mistakes in one sentence. And they're the two most common mistakes French speakers make.", "presente"),
        ("john", "Today, we take the present tenses into every part of daily life: home, family, work, shopping, travel, health, food, sport, the phone, opinions, stories and plans.", "explique"),
        ("marvette", "Fourteen short chapters. By the end, you will choose the right present every time, without thinking.", "pouce"),
    ],
    "journee": {
        "titre": "A day with John",
        "entetes": ["John's day", "Which present?"],
        "lignes": [
            ["I get up at seven every day.", "present simple: habit"],
            ["Right now, I'm making coffee.", "present continuous: now"],
            ["I'm working from home this week.", "present continuous: temporary"],
            ["My train leaves at 6:15 tomorrow.", "present simple: timetable"],
            ["I'm meeting Kemi on Friday.", "present continuous: arrangement"],
            ["When I get home, I'll call you.", "present after when"],
            ["I've lived here for five years.", "trap: “depuis” = present perfect"],
        ],
        "dit": [
            ("john", "Here is my day. I get up at seven every day. Right now, I'm making coffee. I'm working from home this week.", "montre"),
            ("marvette", "And there's more. His train leaves at six fifteen tomorrow. He's meeting Kemi on Friday. When he gets home, he'll call you.", "presente"),
            ("john", "And the last one is a trap: I've lived here for five years. In French, that's a present. In English, it's not. We'll see why.", "reflechi"),
        ],
    },
}

CARTE = {
    "titre": "Map of the present",
    "craie": "I work = life in general. I'm working = now, or for a while.",
    "aide_fr": "Le français a un seul présent ; l'anglais en a deux.",
    "dit": [
        ("marvette", "French has one present: je travaille. English has two.", "presente"),
        ("john", "The present simple, I work, looks at life in general: habits, facts, things that last. The present continuous, I'm working, looks at the moment: now, or only for a while.", "explique"),
    ],
    "tableau": {
        "titre": "Five ways to use the present",
        "entetes": ["Use", "Example"],
        "lignes": [
            ["habit, fact", "She works in a bank."],
            ["now, temporary", "She's working late tonight."],
            ["timetable (future)", "The film starts at eight."],
            ["arrangement (future)", "We're having dinner with Leo on Saturday."],
            ["after when, if, as soon as", "Call me when you arrive."],
        ],
        "dit": [
            ("john", "And the present does even more. It also talks about the future: timetables and arrangements. And after when, if and as soon as, English uses the present where French uses the future.", "montre"),
            ("marvette", "Keep this map in mind. Now, let's live a whole day in English.", "pouce"),
        ],
    },
}

CHAPITRES = [
    {
        "titre": "Morning routine",
        "decor": "Kitchen, 7 a.m.",
        "personnages": {"apprenante": "", "john": ""},
        "scene": [
            ("apprenante", "You look tired. What time do you usually get up?", "explique"),
            ("john", "I usually get up at six. My alarm rings at six, and I always switch it off twice!", "rire"),
            ("apprenante", "Does your sister get up early too?", "explique"),
            ("john", "No, she doesn't. She works at night, so she sleeps until noon.", "explique"),
            ("apprenante", "And what are you doing now?", "explique"),
            ("john", "I'm making coffee. Do you want some?", "pouce"),
        ],
        "pourquoi": [
            ["What time do you usually get up?", "habit: do + base verb"],
            ["My alarm rings at six.", "habit: -s with he, she, it"],
            ["I always switch it off.", "always before the verb"],
            ["She doesn't work during the day.", "doesn't + base verb, without -s"],
            ["I'm making coffee.", "happening now"],
        ],
        "regle": {
            "titre": "Habits: present simple",
            "craie": "he / she / it + s: she works. do / does + base verb. I always get up early.",
            "aide_fr": "he, she, it : -s. Always, usually, never : avant le verbe.",
            "dit": [
                ("marvette", "For habits, use the present simple. With he, she and it, add an s: she works, he watches, she studies.", "presente"),
                ("john", "Frequency words go before the verb: I always get up early. But after the verb be: I'm always late.", "explique"),
            ],
        },
        "erreurs": [
            ("He get up at six.", "He gets up at six.", "With he, she and it, the verb takes -s.", "Avec he, she, it, le verbe prend un -s."),
            ("I go always to work by bus.", "I always go to work by bus.", "Always, usually and never go before the main verb.", "Always, usually, never se placent avant le verbe."),
        ],
        "atoi": {
            "consigne": "Put the verb in the right form.",
            "items": [
                ("My brother ___ (wash) the dishes every evening.", "washes"),
                ("___ your mother ___ (drink) coffee in the morning?", "Does … drink"),
                ("Shh! The baby ___ (sleep).", "is sleeping"),
            ],
        },
    },
    {
        "titre": "Family",
        "decor": "Sunday lunch at Grandma's",
        "personnages": {"apprenante": "", "Grandma": "voisine-ainee-pied"},
        "scene": [
            ("Grandma", "So, Kemi, do you know my grandson Leo?", "neutre"),
            ("apprenante", "Yes, I know him well. He has two children, right?", "explique"),
            ("Grandma", "That's right. They live in Canada now. I miss them so much.", "neutre"),
            ("apprenante", "Where is Leo today?", "explique"),
            ("Grandma", "He's having lunch with his wife's family. And look at his son on this photo: he's being very silly!", "neutre"),
            ("apprenante", "Ha! He looks just like his father.", "rire"),
        ],
        "pourquoi": [
            ["Do you know my grandson?", "know: state verb, never -ing"],
            ["He has two children.", "have = possess: state"],
            ["He's having lunch.", "have = eat: action, so -ing is fine"],
            ["I miss them.", "feeling: state verb"],
            ["He's being silly.", "be + -ing: behaviour right now"],
        ],
        "regle": {
            "titre": "State verbs",
            "craie": "know, like, want, need, belong: no -ing. I know her. Not: I'm knowing her.",
            "aide_fr": "Les verbes d'état n'ont pas de forme en -ing.",
            "dit": [
                ("marvette", "Some verbs describe a state, not an action: know, like, love, want, need, understand, belong. They stay in the present simple, even right now.", "presente"),
                ("john", "But some verbs have two meanings. I have a car is a state. I'm having lunch is an action. He's silly is his character. He's being silly is what he's doing now.", "explique"),
            ],
        },
        "erreurs": [
            ("I am knowing her since school.", "I've known her since school.", "Know is a state verb, and “since” needs the present perfect.", "Know n'a pas de forme en -ing ; « depuis » se dit avec le present perfect."),
            ("This bag is belonging to my mother.", "This bag belongs to my mother.", "Belong is a state verb: present simple only.", "Belong est un verbe d'état : présent simple."),
        ],
        "atoi": {
            "consigne": "Present simple or present continuous?",
            "items": [
                ("My cousin ___ (want) a new phone.", "wants"),
                ("Shh, we ___ (have) dinner!", "are having"),
                ("I ___ (not understand) this word.", "don't understand"),
            ],
        },
    },
    {
        "titre": "At work",
        "decor": "First day at the office",
        "personnages": {"john": "", "Mrs Gagnon": "responsable-pied"},
        "scene": [
            ("Mrs Gagnon", "Welcome! So, what do you do exactly?", "neutre"),
            ("john", "I'm an analyst. I work with data and I write reports for the sales team.", "explique"),
            ("Mrs Gagnon", "Great. And what are you working on at the moment?", "neutre"),
            ("john", "I'm preparing a big report on customer satisfaction this month.", "explique"),
            ("Mrs Gagnon", "Perfect. The team meeting starts at nine every Monday. Does that suit you?", "neutre"),
            ("john", "Yes, it does. Monday mornings work for me.", "pouce"),
        ],
        "pourquoi": [
            ["What do you do?", "= What is your job?"],
            ["I work with data.", "permanent situation"],
            ["What are you working on?", "project in progress"],
            ["I'm preparing a report this month.", "temporary, for a while"],
            ["The meeting starts at nine.", "timetable, schedule"],
        ],
        "regle": {
            "titre": "Permanent or temporary?",
            "craie": "What do you do? = your job. I work in sales. I'm working in Liège this month.",
            "aide_fr": "« What do you do? » demande le métier.",
            "dit": [
                ("marvette", "What do you do? asks about your job. What are you doing? asks about this moment.", "presente"),
                ("john", "For your permanent job, use the present simple. For a project or a situation that only lasts for a while, use the present continuous.", "explique"),
            ],
        },
        "erreurs": [
            ("She doesn't works on Fridays.", "She doesn't work on Fridays.", "After does or doesn't, the verb has no -s ending.", "Après does / doesn't, le verbe est à la base verbale, sans -s."),
            ("What do you do? — I'm writing an email.", "What do you do? — I'm an engineer.", "What do you do? asks about your job.", "« What do you do? » = quel est ton métier ?"),
        ],
        "atoi": {
            "consigne": "Answer or complete.",
            "items": [
                ("I usually work in Brussels, but this month I ___ (work) in Liège.", "am working"),
                ("___ she ___ (speak) Spanish at work?", "Does … speak"),
            ],
        },
    },
    {
        "titre": "Shopping and money",
        "decor": "In a clothes shop",
        "personnages": {"apprenante": "", "Thomas": "serveur-cafe-pied"},
        "scene": [
            ("Thomas", "Hello! Can I help you?", "neutre"),
            ("apprenante", "Yes, please. I'm looking for a warm jacket.", "explique"),
            ("Thomas", "This one is very popular. It costs ninety euros.", "neutre"),
            ("apprenante", "It looks nice. How much does the blue one cost?", "explique"),
            ("Thomas", "Seventy. And we accept cards, of course.", "neutre"),
            ("apprenante", "Great. I need it for my trip, so I'll take the blue one.", "pouce"),
        ],
        "pourquoi": [
            ["I'm looking for a jacket.", "action in progress"],
            ["It costs ninety euros.", "fact: price"],
            ["How much does it cost?", "question: does + base verb"],
            ["It looks nice.", "look = seem: state verb"],
            ["I need it.", "need: state verb"],
        ],
        "regle": {
            "titre": "Questions in the present",
            "craie": "How much does it cost? Who sells this? (no do) Do you know how much it costs?",
            "aide_fr": "Do / does dans la question, sauf si who est le sujet.",
            "dit": [
                ("marvette", "Questions need do or does: How much does it cost? Do you accept cards?", "presente"),
                ("john", "Two exceptions. When who or what is the subject, there's no do: Who sells this? And in an indirect question, the order stays normal: Do you know how much it costs?", "explique"),
            ],
        },
        "erreurs": [
            ("How much it costs?", "How much does it cost?", "A question in the present simple needs do or does.", "Une question au présent simple a besoin de do / does."),
            ("Do you know where does the shop open?", "Do you know when the shop opens?", "In an indirect question, no does, and normal word order.", "Question indirecte : pas de does, ordre sujet + verbe."),
        ],
        "atoi": {
            "consigne": "Make the question.",
            "items": [
                ("(the shoes / cost) How much ___?", "do the shoes cost"),
                ("(sell / bread) Who ___ here?", "sells bread"),
            ],
        },
    },
    {
        "titre": "Travel",
        "decor": "In a taxi, to the station",
        "personnages": {"apprenante": "", "Marc": "chauffeur-taxi-pied"},
        "scene": [
            ("Marc", "Where are you going today?", "neutre"),
            ("apprenante", "To the station, please. My train leaves at six fifteen.", "explique"),
            ("Marc", "No problem. Are you going on holiday?", "neutre"),
            ("apprenante", "Yes! I'm flying to Montreal on Friday, and I'm visiting Toronto next week.", "rire"),
            ("Marc", "Lucky you! So, we go straight on, then we turn left at the lights, and the station is on the right.", "neutre"),
            ("apprenante", "Perfect. Thank you!", "pouce"),
        ],
        "pourquoi": [
            ["My train leaves at 6:15.", "timetable: present simple"],
            ["I'm flying to Montreal on Friday.", "arrangement: present continuous"],
            ["Where are you going?", "now, on the way"],
            ["We go straight on, then we turn left.", "directions, steps"],
        ],
        "regle": {
            "titre": "The present for the future",
            "craie": "Timetable: the train leaves at 6:15. Arrangement: I'm flying on Friday.",
            "aide_fr": "Horaire : présent simple. Rendez-vous fixé : présent continu.",
            "dit": [
                ("marvette", "Timetables and official schedules use the present simple, even for the future: the train leaves at six fifteen tomorrow.", "presente"),
                ("john", "Personal arrangements, already organised, use the present continuous with a time: I'm flying to Montreal on Friday.", "explique"),
            ],
        },
        "erreurs": [
            ("The plane will leave at nine.", "The plane leaves at nine.", "A timetable uses the present simple.", "Un horaire officiel se dit au présent simple."),
            ("I meet my friend tonight, it's organised.", "I'm meeting my friend tonight.", "A fixed arrangement uses the present continuous.", "Un rendez-vous fixé se dit au présent continu."),
        ],
        "atoi": {
            "consigne": "Timetable or arrangement?",
            "items": [
                ("The museum ___ (open) at ten tomorrow.", "opens"),
                ("We ___ (have) dinner with Leo on Saturday.", "are having"),
            ],
        },
    },
    {
        "titre": "Health",
        "decor": "At the doctor's",
        "personnages": {"john": "", "Doctor": "infirmiere-pied"},
        "scene": [
            ("Doctor", "Good morning. How are you feeling today?", "neutre"),
            ("john", "Not great. I feel tired, and my back hurts.", "gene"),
            ("Doctor", "How long have you had this pain?", "neutre"),
            ("john", "I've had it since Monday. And I've been coughing for three days.", "gene"),
            ("Doctor", "Do you smoke?", "neutre"),
            ("john", "No, I don't. I never smoke.", "explique"),
        ],
        "pourquoi": [
            ["How are you feeling? / I feel tired.", "feel: both forms are fine"],
            ["My back hurts. / My back is hurting.", "hurt: both forms are fine"],
            ["I've had it since Monday.", "“depuis”: present perfect"],
            ["I've been coughing for three days.", "“depuis” + action: perfect continuous"],
            ["Do you smoke?", "habit"],
        ],
        "regle": {
            "titre": "The “depuis” trap",
            "craie": "Depuis → present perfect: I've had this pain since Monday… for three days.",
            "aide_fr": "« Depuis » + présent = present perfect en anglais.",
            "dit": [
                ("marvette", "Here's the biggest trap for French speakers. When something started in the past and continues now, French uses the present with depuis. English uses the present perfect.", "presente"),
                ("john", "I've had this pain since Monday. I've been coughing for three days. For with a duration, since with a starting point.", "explique"),
            ],
        },
        "erreurs": [
            ("I have this cough since Monday.", "I've had this cough since Monday.", "Started in the past and still true: present perfect.", "« Depuis » + présent → present perfect en anglais."),
            ("I live here for five years.", "I've lived here for five years.", "For a situation that continues up to now, use the present perfect.", "Une situation qui dure jusqu'à maintenant : present perfect."),
        ],
        "atoi": {
            "consigne": "Complete with the present perfect.",
            "items": [
                ("I have a fever. It started yesterday. → I ___ a fever since yesterday.", "have had"),
                ("She is waiting. She started twenty minutes ago. → She ___ for twenty minutes.", "has been waiting"),
            ],
        },
    },
    {
        "titre": "Food and cooking",
        "decor": "Cooking at home",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("john", "First, you cut the onions. Then you add the tomatoes and you cook them for ten minutes.", "montre"),
            ("apprenante", "What are you doing now?", "explique"),
            ("john", "I'm tasting the sauce. Mmm, it tastes great!", "rire"),
            ("apprenante", "It smells amazing too. What's in it?", "explique"),
            ("john", "Garlic, ginger and a little chilli. Water boils at a hundred degrees, so wait for the bubbles before you add the rice.", "explique"),
        ],
        "pourquoi": [
            ["First, you cut the onions.", "instructions, recipes"],
            ["I'm tasting the sauce.", "taste = action now"],
            ["It tastes great.", "taste = quality: state"],
            ["It smells amazing.", "smell = quality: state"],
            ["Water boils at 100 °C.", "general truth"],
        ],
        "regle": {
            "titre": "Senses: state or action?",
            "craie": "It tastes good. (state) I'm tasting it. (action) I can see you.",
            "aide_fr": "Le goût, l'odeur : présent simple. Goûter, sentir : -ing.",
            "dit": [
                ("marvette", "Taste, smell and look describe a quality: it tastes great, it smells amazing. That's a state, so present simple.", "presente"),
                ("john", "When you do it on purpose, it's an action: I'm tasting the sauce. And for what you see or hear by chance, use can: I can see the bubbles.", "explique"),
            ],
        },
        "erreurs": [
            ("This soup is tasting good.", "This soup tastes good.", "Taste as a quality is a state verb.", "Taste au sens « avoir un goût » : présent simple."),
        ],
        "atoi": {
            "consigne": "Choose the right form.",
            "items": [
                ("Mmm, this cake ___ (smell) wonderful!", "smells"),
                ("Don't disturb him, he ___ (cook).", "is cooking"),
            ],
        },
    },
    {
        "titre": "Sport and free time",
        "decor": "Watching a football match",
        "personnages": {"john": "", "Bruno": "voisin-chemise-jaune-pied"},
        "scene": [
            ("Bruno", "Do you like football?", "neutre"),
            ("john", "I love watching it, but I don't play anymore. I go swimming twice a week.", "explique"),
            ("Bruno", "Look! Number nine gets the ball, he passes to Leo, Leo shoots, and he scores!", "neutre"),
            ("john", "Goal! What a match! They're playing really well tonight.", "rire"),
            ("Bruno", "Here comes the second half. Do you want a drink?", "neutre"),
        ],
        "pourquoi": [
            ["I love watching it.", "love / like + -ing"],
            ["I go swimming twice a week.", "habit, how often"],
            ["He passes, Leo shoots, he scores!", "sports commentary: fast actions"],
            ["They're playing well tonight.", "now, only tonight"],
            ["Here comes the second half.", "here comes + subject"],
        ],
        "regle": {
            "titre": "Hobbies and commentary",
            "craie": "I like / love / enjoy swimming. Commentary: he passes, he shoots, he scores!",
            "aide_fr": "Like, love, enjoy + -ing pour parler de ses goûts.",
            "dit": [
                ("marvette", "To talk about hobbies: I like, I love, I enjoy, plus the -ing form. I go swimming, I go running.", "presente"),
                ("john", "And sports commentators use the present simple for quick, complete actions: he passes, he shoots, he scores!", "explique"),
            ],
        },
        "erreurs": [
            ("I like to swimming.", "I like swimming.", "Like + -ing, or like + to + base verb, never to + -ing.", "Like + -ing (ou like to swim), jamais « to swimming »."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("She ___ (go) running every Sunday.", "goes"),
                ("Look! They ___ (win)!", "are winning"),
            ],
        },
    },
    {
        "titre": "Phone and messages",
        "decor": "A phone call",
        "personnages": {"apprenante": "", "Ama": "voisine-tresses-pied"},
        "scene": [
            ("Ama", "Hi Kemi! Can you hear me? The line is terrible.", "neutre"),
            ("apprenante", "I can hear you now. I'm driving, so I'll call you back in ten minutes.", "explique"),
            ("Ama", "Okay. Quick question: I hear you're moving to a new flat?", "neutre"),
            ("apprenante", "Yes! I'm packing all my things this week. It's crazy.", "rire"),
            ("Ama", "Text me the address. I'm waiting for your message!", "neutre"),
        ],
        "pourquoi": [
            ["Can you hear me?", "hear by chance: can, not -ing"],
            ["I'm driving.", "happening now"],
            ["I hear you're moving.", "I hear = people tell me"],
            ["I'm packing this week.", "temporary activity"],
            ["I'm waiting for your message.", "now"],
        ],
        "regle": {
            "titre": "On the phone",
            "craie": "Can you hear me? I'm driving, I'll call you back. I hear that… = on m'a dit que…",
            "aide_fr": "« Tu m'entends ? » = Can you hear me?",
            "dit": [
                ("marvette", "On the phone, say Can you hear me? not Are you hearing me? For what you perceive without trying, English uses can.", "presente"),
                ("john", "To explain why you can't talk, use the present continuous: I'm driving, I'm in a meeting. And I hear that means someone told me.", "explique"),
            ],
        },
        "erreurs": [
            ("Are you hearing me?", "Can you hear me?", "Hear is a state verb; use can.", "« Tu m'entends ? » = Can you hear me?"),
        ],
        "atoi": {
            "consigne": "Complete the message.",
            "items": [
                ("Sorry, I can't talk, I ___ (cook) dinner.", "am cooking"),
                ("___ you ___ (see) the bus? It's behind you!", "Can … see"),
            ],
        },
    },
    {
        "titre": "Opinions and emotions",
        "decor": "A discussion between friends",
        "personnages": {"john": "", "Daniel": "voisin-lunettes-pied"},
        "scene": [
            ("Daniel", "What do you think of the new mayor?", "neutre"),
            ("john", "I think she's doing a good job. I agree with her plan for the parks.", "explique"),
            ("Daniel", "Really? I'm thinking about it, but I'm not sure.", "neutre"),
            ("john", "You're always saying that! You never decide.", "rire"),
            ("Daniel", "Okay, okay. I do like her ideas on transport.", "neutre"),
        ],
        "pourquoi": [
            ["I think she's doing a good job.", "think = opinion: state"],
            ["I'm thinking about it.", "think = reflect: action"],
            ["I agree.", "agree is a verb, no be"],
            ["You're always saying that!", "always + -ing: annoyance"],
            ["I do like her ideas.", "do for emphasis"],
        ],
        "regle": {
            "titre": "Opinions",
            "craie": "I think = opinion. I'm thinking = reflecting. I agree. You're always saying that!",
            "aide_fr": "« Je suis d'accord » = I agree, sans « am ».",
            "dit": [
                ("marvette", "For an opinion: I think. When your brain is working on a question: I'm thinking about it.", "presente"),
                ("john", "And with always, the present continuous shows annoyance: you're always saying that! To insist, add do: I do like her ideas.", "explique"),
            ],
        },
        "erreurs": [
            ("I am agree with you.", "I agree with you.", "Agree is a verb: no am.", "« Être d'accord » = to agree, sans be."),
        ],
        "atoi": {
            "consigne": "Choose.",
            "items": [
                ("I ___ (think) English is easier than French.", "think"),
                ("Please be quiet, I ___ (think)!", "am thinking"),
            ],
        },
    },
    {
        "titre": "Stories and news",
        "decor": "Telling a story",
        "personnages": {"marvette": "", "Omar": "etudiant-pied"},
        "scene": [
            ("Omar", "Listen to this one. So, a man walks into a library and asks for a book about paranoia.", "neutre"),
            ("marvette", "And what does the librarian say?", "presente"),
            ("Omar", "She whispers: it's right behind you!", "neutre"),
            ("marvette", "Ha! Did you see the headline today? Prices rise again in Europe.", "rire"),
            ("Omar", "I know. And in the film I'm watching, the hero loses everything in the first scene.", "neutre"),
        ],
        "pourquoi": [
            ["A man walks into a library…", "jokes, lively stories"],
            ["Prices rise again.", "newspaper headlines"],
            ["The hero loses everything.", "summaries of films and books"],
        ],
        "regle": {
            "titre": "The present in stories",
            "craie": "Jokes: a man walks into a bar… Headlines: Prices rise again. Films: the hero loses everything.",
            "aide_fr": "Le présent rend un récit vivant.",
            "dit": [
                ("marvette", "English often tells jokes and lively stories in the present simple. It makes the listener feel inside the story.", "presente"),
                ("john", "Headlines use it too, for recent news: Prices rise again. And so do summaries of films and books.", "explique"),
            ],
        },
        "erreurs": [],
        "atoi": {
            "consigne": "Tell it in the present.",
            "items": [
                ("In the film, the hero ___ (find) a secret door.", "finds"),
                ("So, this woman ___ (walk) into a shop and ___ (ask) for…", "walks … asks"),
            ],
        },
    },
    {
        "titre": "Plans and conditions",
        "decor": "Planning a trip to Canada",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("apprenante", "When we arrive in Montreal, what do we do first?", "explique"),
            ("john", "As soon as we land, I'll text the hotel. If it rains, we'll visit the museum.", "explique"),
            ("apprenante", "And if you heat maple water, it turns into syrup, right?", "rire"),
            ("john", "Exactly! We won't leave until we try some.", "rire"),
            ("apprenante", "Great. I'll pack before I go to bed.", "pouce"),
        ],
        "pourquoi": [
            ["When we arrive, …", "present after when (future idea)"],
            ["As soon as we land, I'll text…", "present after as soon as"],
            ["If it rains, we'll visit…", "present after if"],
            ["If you heat it, it turns into syrup.", "general truth: if + present, present"],
            ["…until we try some.", "present after until, before"],
        ],
        "regle": {
            "titre": "When, if, as soon as",
            "craie": "when / if / as soon as / until + present: When I arrive, I'll call you.",
            "aide_fr": "« Quand j'arriverai » = When I arrive.",
            "dit": [
                ("marvette", "After when, if, as soon as, until, before and after, English uses the present, even for the future.", "presente"),
                ("john", "When I arrive, I'll call you. Never: when I will arrive. The future goes in the other part of the sentence.", "explique"),
            ],
        },
        "erreurs": [
            ("When I will arrive, I call you.", "When I arrive, I'll call you.", "Present after when; will in the main clause.", "Après when : présent ; le futur va dans l'autre partie."),
            ("I'll wait until you will come.", "I'll wait until you come.", "Present after until.", "Après until : présent."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("As soon as she ___ (get) the results, she'll tell us.", "gets"),
                ("If you ___ (mix) red and blue, you get purple.", "mix"),
            ],
        },
    },
]

# Final chapter: the traps in one table, a quick check, John's day again, summary and end
BILAN = {
    "pieges": {
        "titre": "The traps of the present",
        "entetes": ["✗ Don't say", "✓ Say"],
        "lignes": [
            ["He get up at six.", "He gets up at six."],
            ["She doesn't works.", "She doesn't work."],
            ["How much it costs?", "How much does it cost?"],
            ["I am knowing her.", "I know her."],
            ["I live here since 2020.", "I've lived here since 2020."],
            ["When I will arrive…", "When I arrive…"],
            ["Are you hearing me?", "Can you hear me?"],
        ],
        "dit": [
            ("marvette", "Let's check the traps. Every sentence on the left is a real mistake we hear every day. On the right, the correct version.", "presente"),
            ("john", "The s with he, she and it. No s after doesn't. Do or does in questions. No -ing with state verbs. Present perfect for depuis. Present after when. And can with hear.", "montre"),
            ("marvette", "Three more: I am agree becomes I agree, I go always becomes I always go, and the plane will leave at nine becomes the plane leaves at nine.", "presente"),
        ],
    },
    "quiz": [
        ("My sister ___ (live) in Canada.", "lives"),
        ("Look! It ___ (snow)!", "is snowing"),
        ("This coffee ___ (taste) strange.", "tastes"),
        ("I ___ (work) here since March.", "have worked / have been working"),
        ("Call me when you ___ (get) home.", "get"),
    ],
    "a_retenir": [
        "Present simple = habits, facts, permanent situations, timetables, state verbs.",
        "Present continuous = now, temporary situations, changes, fixed arrangements.",
        "State verbs (know, want, need, belong…) do not take -ing.",
        "“Depuis” + present in French = present perfect in English.",
        "After when, if, as soon as, until: present, even for the future.",
    ],
}
