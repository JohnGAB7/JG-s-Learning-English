"""Block 2 of the series "English in Real Life": talking about the future in every part of daily life.

Same format as present.py (JG, 2026-12-24 and 25: one long video per block, about 30 minutes, rhythm validated on
the present). Rules taken from lessons A2-045, A2-050, B1-094, B1-095 and C1-234 of the site.
"""

BLOC = {
    "id": "vie-futur",
    "niveau": "A1–B2",
    "numero": 2,
    "titre": "The future in real life",
}

OUVERTURE = {
    "accroche": [
        ("john", "Hello! Let's make English clearer, more natural, and easier to use in everyday life.", "salue"),
        ("apprenante", "Tomorrow I go to the bank, and when I will have the money, I call you.", "inquiete"),
        ("marvette", "Almost! Three mistakes in one sentence, and all three are about the future.", "presente"),
        ("john", "French has one main future. English has several, and each one has its own job.", "explique"),
        ("marvette", "Today, we take the future into every part of daily life. By the end, you will choose the right one every time.", "pouce"),
    ],
    "journee": {
        "titre": "John's week ahead",
        "entetes": ["John says…", "Which future?"],
        "lignes": [
            ["The phone's ringing. I'll get it!", "will: decision now"],
            ["I'm going to paint the kitchen.", "going to: plan"],
            ["I'm seeing the dentist on Monday.", "present continuous: arrangement"],
            ["My flight leaves at 7:40.", "present simple: timetable"],
            ["Look at those clouds! It's going to rain.", "going to: evidence"],
            ["When I get home, I'll call you.", "present after when"],
        ],
        "dit": [
            ("john", "Here's my week. The phone's ringing: I'll get it! I'm going to paint the kitchen. I'm seeing the dentist on Monday.", "montre"),
            ("marvette", "His flight leaves at seven forty. Look at those clouds: it's going to rain. And when he gets home, he'll call you.", "presente"),
            ("john", "Six sentences about the future, and five different forms. Let's see when to use each one.", "reflechi"),
        ],
    },
}

CARTE = {
    "titre": "Map of the future",
    "craie": "will = decide now, promise, offer, opinion. going to = plan, evidence. I'm meeting = arrangement.",
    "aide_fr": "« Je vais » ne se traduit pas toujours par going to.",
    "dit": [
        ("marvette", "Will is for what you decide right now, promises, offers and opinions about the future.", "presente"),
        ("john", "Going to is for plans you already have, and predictions you can see coming. And for arrangements with other people, use the present continuous.", "explique"),
    ],
    "tableau": {
        "titre": "Six ways to talk about the future",
        "entetes": ["Use", "Example"],
        "lignes": [
            ["decision now, offer", "I'll help you."],
            ["plan, intention", "I'm going to learn to drive."],
            ["arrangement", "We're meeting at six."],
            ["timetable", "The bus leaves at 8:10."],
            ["in progress then", "This time tomorrow, I'll be flying."],
            ["finished by then", "By June, I'll have finished."],
        ],
        "dit": [
            ("john", "Two more forms for later in the video: I'll be flying, for an action in progress at a future moment, and I'll have finished, for something done before a deadline.", "montre"),
            ("marvette", "Keep this map in mind. Now, let's plan a whole week in English.", "pouce"),
        ],
    },
}

CHAPITRES = [
    {
        "titre": "At home",
        "decor": "Living room, Saturday morning",
        "personnages": {"apprenante": "", "john": ""},
        "scene": [
            ("apprenante", "Someone's at the door!", "explique"),
            ("john", "I'll get it. Oh, and the bin is full. I'll take it out.", "explique"),
            ("apprenante", "Thanks. Shall I make some coffee?", "explique"),
            ("john", "Yes, please. I'll do the dishes after that, I promise.", "rire"),
            ("apprenante", "You always say that!", "rire"),
        ],
        "pourquoi": [
            ["I'll get it.", "decision at this moment"],
            ["I'll take it out.", "offer, decided now"],
            ["Shall I make some coffee?", "shall I = offer (question)"],
            ["I'll do the dishes, I promise.", "promise"],
        ],
        "regle": {
            "titre": "Decide, offer, promise",
            "craie": "I'll get it! (decision now) · Shall I help you? (offer) · I'll call you, I promise.",
            "aide_fr": "Décision sur le moment : will, pas going to.",
            "dit": [
                ("marvette", "When you decide at the moment of speaking, use will: I'll get it! I'll take it out.", "presente"),
                ("john", "Will is also for promises. And to offer help, ask a question with shall: Shall I make some coffee?", "explique"),
            ],
        },
        "erreurs": [
            ("Someone's at the door. I go!", "Okay, I'll go!", "A decision made now uses will.", "Décision sur le moment : I'll go."),
            ("Do I open the window?", "Shall I open the window?", "To offer help, use shall I.", "Proposer son aide : Shall I…?"),
        ],
        "atoi": {
            "consigne": "React with will or shall.",
            "items": [
                ("It's cold in here. — ___ close the window.", "I'll"),
                ("___ I carry your bag?", "Shall"),
            ],
        },
    },
    {
        "titre": "Family",
        "decor": "A family announcement",
        "personnages": {"apprenante": "", "Grandma": "voisine-ainee-pied"},
        "scene": [
            ("Grandma", "Kemi, I have news. Your cousin Ama is going to have a baby!", "neutre"),
            ("apprenante", "That's wonderful! When is the baby due?", "rire"),
            ("Grandma", "In May. And they're going to move to a bigger flat.", "neutre"),
            ("apprenante", "I think she'll be a great mother.", "explique"),
            ("Grandma", "Me too. Oh, look at your uncle. He's going to fall asleep on the sofa again!", "neutre"),
        ],
        "pourquoi": [
            ["She's going to have a baby.", "going to: we can see it coming"],
            ["They're going to move.", "going to: plan already decided"],
            ["I think she'll be a great mother.", "will: opinion, I think"],
            ["He's going to fall asleep!", "going to: evidence now"],
        ],
        "regle": {
            "titre": "Predictions",
            "craie": "Evidence now → going to: It's going to rain. Opinion → will: I think it'll rain.",
            "aide_fr": "Indice visible : going to. Simple avis : I think + will.",
            "dit": [
                ("marvette", "When you can see the future coming, use going to: look at those clouds, it's going to rain.", "presente"),
                ("john", "When it's only your opinion, use will, often with I think, probably or I'm sure: I think she'll be a great mother.", "explique"),
            ],
        },
        "erreurs": [
            ("Look! It will rain.", "Look! It's going to rain.", "We can see it coming: going to.", "Un indice visible : going to."),
        ],
        "atoi": {
            "consigne": "Will or going to?",
            "items": [
                ("Careful! That glass ___ (fall).", "is going to fall"),
                ("I'm sure you ___ (love) the film.", "will love"),
            ],
        },
    },
    {
        "titre": "At work",
        "decor": "Monday meeting",
        "personnages": {"john": "", "Mrs Gagnon": "responsable-pied"},
        "scene": [
            ("Mrs Gagnon", "What are your plans for this quarter?", "neutre"),
            ("john", "I'm going to improve our monthly reports and train two new colleagues.", "explique"),
            ("Mrs Gagnon", "Good. Are you free on Thursday?", "neutre"),
            ("john", "Sorry, I'm meeting a client in Ghent on Thursday. I'm free on Friday.", "explique"),
            ("Mrs Gagnon", "Friday then. The meeting starts at ten.", "neutre"),
            ("john", "Perfect. I'll send you the figures before then.", "pouce"),
        ],
        "pourquoi": [
            ["I'm going to improve our reports.", "intention, decided before"],
            ["I'm meeting a client on Thursday.", "arrangement in the diary"],
            ["The meeting starts at ten.", "schedule"],
            ["I'll send you the figures.", "decision / promise now"],
        ],
        "regle": {
            "titre": "Plan or arrangement?",
            "craie": "Intention → I'm going to ask for training. Arrangement → I'm meeting the client at 3.",
            "aide_fr": "Rendez-vous fixé avec quelqu'un : présent continu.",
            "dit": [
                ("marvette", "For an intention, something you've decided to do, use going to: I'm going to improve our reports.", "presente"),
                ("john", "For an arrangement with another person, at a fixed time, use the present continuous: I'm meeting a client on Thursday.", "explique"),
            ],
        },
        "erreurs": [
            ("I will meet him at three, it's planned.", "I'm meeting him at three.", "A fixed arrangement: present continuous.", "Un rendez-vous prévu : présent continu."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("Next year, I ___ (ask) for a promotion.", "am going to ask"),
                ("We ___ (have) a video call with Montreal at four.", "are having"),
            ],
        },
    },
    {
        "titre": "Money and shopping",
        "decor": "At the bank, then in a shop",
        "personnages": {"apprenante": "", "Thomas": "serveur-cafe-pied"},
        "scene": [
            ("Thomas", "This laptop is three hundred euros. It's our best price.", "neutre"),
            ("apprenante", "Hmm. Okay, I'll take it.", "explique"),
            ("Thomas", "Great choice. Will you pay by card?", "neutre"),
            ("apprenante", "Yes. And next month, I'm going to save two hundred euros, I promise myself!", "rire"),
            ("Thomas", "Good luck! The sale ends on Sunday, if your friends need one too.", "neutre"),
        ],
        "pourquoi": [
            ["I'll take it.", "decision in the shop"],
            ["Will you pay by card?", "will in a question"],
            ["I'm going to save 200 euros.", "plan, intention"],
            ["The sale ends on Sunday.", "fixed date, schedule"],
        ],
        "regle": {
            "titre": "In the shop",
            "craie": "I'll take it. (decision) · I'll pay you back tomorrow. (promise) · I'm going to save. (plan)",
            "aide_fr": "« Je le prends » = I'll take it.",
            "dit": [
                ("marvette", "In a shop, when you decide to buy: I'll take it. Not I take it.", "presente"),
                ("john", "To promise: I'll pay you back tomorrow. And for a money plan you've already made: I'm going to save every month.", "explique"),
            ],
        },
        "erreurs": [
            ("Okay, I take it.", "Okay, I'll take it.", "A decision at this moment uses will.", "Décision au moment où l'on parle : I'll take it."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("Can you lend me ten euros? I ___ (pay) you back tomorrow.", "will pay"),
                ("I ___ (buy) a car next year. I'm saving for it.", "am going to buy"),
            ],
        },
    },
    {
        "titre": "Travel",
        "decor": "At the airport",
        "personnages": {"john": "", "Agent": "responsable-pied"},
        "scene": [
            ("Agent", "Your flight leaves at seven forty from gate twelve.", "neutre"),
            ("john", "Thank you. Is it on time?", "explique"),
            ("Agent", "Yes. Boarding is about to start, so please go straight to the gate.", "neutre"),
            ("john", "Great. This time tomorrow, I'll be lying on a beach!", "rire"),
            ("Agent", "Lucky you! Have a nice trip.", "neutre"),
        ],
        "pourquoi": [
            ["Your flight leaves at 7:40.", "timetable: present simple"],
            ["Boarding is about to start.", "be about to: very soon"],
            ["This time tomorrow, I'll be lying on a beach.", "future continuous: in progress then"],
        ],
        "regle": {
            "titre": "Timetables and very soon",
            "craie": "The train leaves at 6. · The film is about to start. · This time tomorrow, I'll be flying.",
            "aide_fr": "Be about to = être sur le point de.",
            "dit": [
                ("marvette", "Timetables use the present simple: the flight leaves at seven forty. For something that will happen in a moment: it's about to start.", "presente"),
                ("john", "And to imagine yourself in the middle of an action at a future time: this time tomorrow, I'll be lying on a beach.", "explique"),
            ],
        },
        "erreurs": [
            ("The train will leave at six.", "The train leaves at six.", "Timetables use the present simple.", "Horaire : présent simple."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("Hurry up! The film ___ (start).", "is about to start"),
                ("At nine tomorrow, I ___ (drive) to Paris.", "will be driving"),
            ],
        },
    },
    {
        "titre": "Health",
        "decor": "At the doctor's",
        "personnages": {"john": "", "Doctor": "infirmiere-pied"},
        "scene": [
            ("Doctor", "It's only a virus. You'll feel better in a few days.", "neutre"),
            ("john", "Good. Will I need antibiotics?", "explique"),
            ("Doctor", "No, you won't. Just rest and drink a lot of water.", "neutre"),
            ("john", "Okay. And from Monday, I'm going to walk to work every day.", "explique"),
            ("Doctor", "Excellent. You won't regret it.", "neutre"),
        ],
        "pourquoi": [
            ["You'll feel better.", "will: prediction, reassurance"],
            ["Will I need antibiotics?", "will in a question"],
            ["No, you won't.", "short answer: won't"],
            ["I'm going to walk to work.", "resolution, plan"],
        ],
        "regle": {
            "titre": "Will: forms",
            "craie": "I'll / you'll / she'll + verb · won't = will not · Will you…? — Yes, I will. / No, I won't.",
            "aide_fr": "Won't = will not (et non « want »).",
            "dit": [
                ("marvette", "The negative of will is won't: you won't need antibiotics. Be careful: won't is not want.", "presente"),
                ("john", "Short answers: Will I need them? Yes, you will, or no, you won't. And a resolution is a plan: I'm going to walk to work.", "explique"),
            ],
        },
        "erreurs": [
            ("I don't will smoke anymore.", "I won't smoke anymore.", "The negative is won't, never don't will.", "Négation : won't (will not)."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("Don't worry, it ___ (not hurt).", "won't hurt"),
                ("___ you ___ (be) at home tonight?", "Will … be"),
            ],
        },
    },
    {
        "titre": "At the restaurant",
        "decor": "Ordering dinner",
        "personnages": {"apprenante": "", "Julie": "serveuse-pied"},
        "scene": [
            ("Julie", "Are you ready to order?", "neutre"),
            ("apprenante", "Yes. I'll have the fish, please, and a green salad.", "explique"),
            ("Julie", "Anything to drink?", "neutre"),
            ("apprenante", "I'll just have water, thanks. Shall we share a dessert later?", "rire"),
            ("Julie", "Of course. I'll bring two spoons.", "neutre"),
        ],
        "pourquoi": [
            ["I'll have the fish.", "ordering: decision now"],
            ["I'll just have water.", "ordering"],
            ["Shall we share a dessert?", "shall we = suggestion"],
            ["I'll bring two spoons.", "offer"],
        ],
        "regle": {
            "titre": "Ordering and suggesting",
            "craie": "I'll have the soup, please. · Shall we order? · Shall I ask for the bill?",
            "aide_fr": "« Je vais prendre le poisson » = I'll have the fish.",
            "dit": [
                ("marvette", "In a restaurant, French says je vais prendre. English says I'll have: I'll have the fish, please.", "presente"),
                ("john", "To suggest something to the group: shall we? Shall we share a dessert? Shall we order?", "explique"),
            ],
        },
        "erreurs": [
            ("I'm going to take the fish.", "I'll have the fish, please.", "To order, say I'll have.", "Commander : I'll have…"),
        ],
        "atoi": {
            "consigne": "Order or suggest.",
            "items": [
                ("I ___ the chicken, please.", "will have"),
                ("It's late. ___ we ask for the bill?", "Shall"),
            ],
        },
    },
    {
        "titre": "Sport",
        "decor": "Watching a match",
        "personnages": {"john": "", "Bruno": "voisin-chemise-jaune-pied"},
        "scene": [
            ("Bruno", "Who do you think will win tonight?", "neutre"),
            ("john", "I think Lyon will win. They've got a better team.", "explique"),
            ("Bruno", "Eighty-five minutes, and it's three nil for Lyon!", "neutre"),
            ("john", "Paris is going to lose, that's for sure.", "rire"),
            ("Bruno", "Next season, I'm going to buy a season ticket.", "neutre"),
        ],
        "pourquoi": [
            ["I think Lyon will win.", "opinion before the match"],
            ["Paris is going to lose.", "evidence: 3-0 at 85 minutes"],
            ["I'm going to buy a season ticket.", "plan"],
        ],
        "regle": {
            "titre": "Opinion or evidence?",
            "craie": "Before the match: I think they'll win. · 3-0 at 85': They're going to win!",
            "aide_fr": "Avant le match : will. Quand c'est presque sûr : going to.",
            "dit": [
                ("marvette", "Before the match, it's an opinion: I think Lyon will win.", "presente"),
                ("john", "At eighty-five minutes, three nil, we can see it coming: Paris is going to lose.", "explique"),
            ],
        },
        "erreurs": [],
        "atoi": {
            "consigne": "Will or going to?",
            "items": [
                ("I hope our team ___ (win) the cup one day.", "will win"),
                ("He's running so fast! He ___ (score)!", "is going to score"),
            ],
        },
    },
    {
        "titre": "Phone and messages",
        "decor": "A phone call",
        "personnages": {"apprenante": "", "Ama": "voisine-tresses-pied"},
        "scene": [
            ("Ama", "Hi! Can you talk now?", "neutre"),
            ("apprenante", "Not really. I'll call you back in five minutes.", "explique"),
            ("Ama", "Okay. I'll be at home all evening.", "neutre"),
            ("apprenante", "Perfect. I'll text you when I leave the office.", "explique"),
            ("Ama", "Great, I'll be waiting!", "neutre"),
        ],
        "pourquoi": [
            ["I'll call you back.", "promise, decision now"],
            ["I'll be at home all evening.", "will be: state in the future"],
            ["I'll text you when I leave.", "present after when"],
            ["I'll be waiting.", "in progress at that time"],
        ],
        "regle": {
            "titre": "On the phone",
            "craie": "I'll call you back. (not I call you back) · I'll text you when I arrive.",
            "aide_fr": "« Je te rappelle » = I'll call you back.",
            "dit": [
                ("marvette", "French says je te rappelle, in the present. English needs will: I'll call you back.", "presente"),
                ("john", "And after when: I'll text you when I leave, not when I will leave.", "explique"),
            ],
        },
        "erreurs": [
            ("I call you back soon.", "I'll call you back soon.", "A promise about the future needs will.", "Promesse : will."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("I'm busy. I ___ (call) you back later.", "will call"),
                ("I'll text you when the train ___ (arrive).", "arrives"),
            ],
        },
    },
    {
        "titre": "Feelings and hopes",
        "decor": "Talking with a friend",
        "personnages": {"john": "", "Daniel": "voisin-lunettes-pied"},
        "scene": [
            ("Daniel", "Are you coming to my party on Saturday?", "neutre"),
            ("john", "I'll probably come, but I'll definitely be late.", "explique"),
            ("Daniel", "No problem. I hope you can stay for dinner.", "neutre"),
            ("john", "I hope so too. I probably won't stay very late, though.", "explique"),
            ("Daniel", "I'm sure you'll love my new flat!", "neutre"),
        ],
        "pourquoi": [
            ["I'll probably come.", "probably after will"],
            ["I probably won't stay.", "probably before won't"],
            ["I hope you can stay.", "hope + present"],
            ["I'm sure you'll love it.", "I'm sure + will"],
        ],
        "regle": {
            "titre": "Probably, definitely, hope",
            "craie": "I'll probably come. · I probably won't come. · I hope it's sunny tomorrow.",
            "aide_fr": "Probably : après will, mais avant won't.",
            "dit": [
                ("marvette", "Probably and definitely go after will: I'll probably come. But before won't: I probably won't stay.", "presente"),
                ("john", "After I hope, English often uses the present for the future: I hope it's sunny tomorrow.", "explique"),
            ],
        },
        "erreurs": [
            ("I will come probably.", "I'll probably come.", "Probably goes between will and the verb.", "Probably se place entre will et le verbe."),
        ],
        "atoi": {
            "consigne": "Put the words in order.",
            "items": [
                ("(definitely / I'll / be) ___ there.", "I'll definitely be"),
                ("(won't / probably / she) ___ come.", "She probably won't"),
            ],
        },
    },
    {
        "titre": "Studies and career",
        "decor": "Career advice",
        "personnages": {"apprenante": "", "Omar": "etudiant-pied"},
        "scene": [
            ("Omar", "Where do you see yourself in five years?", "neutre"),
            ("apprenante", "In five years, I'll be working abroad, I hope.", "explique"),
            ("Omar", "And your English course?", "neutre"),
            ("apprenante", "By June, I'll have finished it. Then I'm going to take the exam.", "explique"),
            ("Omar", "Impressive! You'll have improved a lot by then.", "neutre"),
        ],
        "pourquoi": [
            ["I'll be working abroad.", "future continuous: situation then"],
            ["By June, I'll have finished it.", "future perfect: done before a date"],
            ["I'm going to take the exam.", "plan"],
        ],
        "regle": {
            "titre": "Further into the future",
            "craie": "will be + -ing: In 2030, I'll be living abroad. · will have + past participle: By June, I'll have finished.",
            "aide_fr": "By + date = d'ici à ; will have + participe passé.",
            "dit": [
                ("marvette", "For an activity in progress at a future time: in five years, I'll be working abroad.", "presente"),
                ("john", "For something finished before a deadline, use will have plus the past participle: by June, I'll have finished the course.", "explique"),
            ],
        },
        "erreurs": [
            ("By June, I will finish.", "By June, I'll have finished.", "With by and a deadline, use will have + past participle.", "By + date limite : future perfect."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("By ten o'clock, we ___ (finish) dinner.", "will have finished"),
                ("Next year, she ___ (study) in Toronto.", "will be studying"),
            ],
        },
    },
    {
        "titre": "Plans and conditions",
        "decor": "Organising a trip",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("apprenante", "When will we know the price of the tickets?", "explique"),
            ("john", "I'll tell you as soon as I know. If they're too expensive, we'll take the train.", "explique"),
            ("apprenante", "And when we've booked the hotel, I'll send everyone the plan.", "explique"),
            ("john", "Great. We won't leave until everybody says yes.", "pouce"),
        ],
        "pourquoi": [
            ["as soon as I know", "present after as soon as"],
            ["If they're too expensive, we'll…", "present after if, will in the other part"],
            ["when we've booked the hotel", "present perfect: finished first"],
            ["until everybody says yes", "present after until"],
        ],
        "regle": {
            "titre": "When, if, as soon as",
            "craie": "When I arrive, I'll call you. · When I've finished, I'll call you. (quand j'aurai fini)",
            "aide_fr": "« Quand j'aurai fini » = When I've finished.",
            "dit": [
                ("marvette", "After when, if, as soon as and until, use the present, even for the future: when I arrive, I'll call you.", "presente"),
                ("john", "And when the first action must be finished first, use the present perfect: when I've finished, I'll call you.", "explique"),
            ],
        },
        "erreurs": [
            ("If it will rain, we will stay home.", "If it rains, we'll stay home.", "No will after if.", "Pas de will après if."),
            ("When I will have eaten, I call you.", "When I've eaten, I'll call.", "Present perfect after when; will in the main part.", "Quand j'aurai fini = When I've finished."),
        ],
        "atoi": {
            "consigne": "Complete.",
            "items": [
                ("I'll call you as soon as I ___ (land).", "land"),
                ("When you ___ (read) the book, give it back to me.", "have read"),
            ],
        },
    },
]

BILAN = {
    "consigne": "Quick check: choose the right future.",
    "fin": "Now it's your turn: write one sentence about your plans for next week in the comments.",
    "pieges": {
        "titre": "The traps of the future",
        "entetes": ["✗ Don't say", "✓ Say"],
        "lignes": [
            ["Someone's at the door. I go!", "I'll go!"],
            ["I call you back.", "I'll call you back."],
            ["I'm going to take the fish.", "I'll have the fish."],
            ["Look! It will rain.", "It's going to rain."],
            ["If it will rain…", "If it rains…"],
            ["When I will have finished…", "When I've finished…"],
            ["I will come probably.", "I'll probably come."],
        ],
        "dit": [
            ("marvette", "Let's check the traps. On the left, real mistakes we hear every day. On the right, the natural English.", "presente"),
            ("john", "Will for decisions and promises: I'll go, I'll call you back, I'll have the fish. Going to when you can see it coming. No will after if or when.", "montre"),
            ("marvette", "And probably goes after will: I'll probably come.", "presente"),
        ],
    },
    "quiz": [
        ("The phone's ringing. — I ___ (answer) it!", "will answer"),
        ("We ___ (meet) Leo at six. It's arranged.", "are meeting"),
        ("Look at that car! It ___ (crash)!", "is going to crash"),
        ("Call me when you ___ (arrive).", "arrive"),
        ("By Friday, I ___ (finish) the report.", "will have finished"),
    ],
    "a_retenir": [
        "will = decision now, promise, offer, opinion (I think…).",
        "going to = plan already made, or evidence now.",
        "Present continuous = arrangement; present simple = timetable.",
        "After when, if, as soon as, until: present (or present perfect).",
        "will be + -ing = in progress then; will have + participle = done by then.",
    ],
}
