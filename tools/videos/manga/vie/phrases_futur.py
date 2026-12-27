"""Series "Say it your way", block 2: ready-made phrases about the future, no grammar explanation (JG, 2026-12-24,
23:46; essai validated 2026-12-25). Same format as phrases_present.py. Read by storyboard_vie.py.
"""

BLOC = {
    "id": "phrases-futur",
    "niveau": "A1–B2",
    "numero": 2,
    "titre": "Say it your way: plans and the future",
}

INTRO = [
    ("john", "Hello! Let's make English clearer, more natural, and easier to use in everyday life.", "salue"),
    ("marvette", "No rules today. Only real phrases to talk about your plans, your week and your future.", "presente"),
    ("john", "Listen to the scene, repeat the phrases, then change one or two words to talk about your own plans.", "explique"),
]

SITUATIONS = [
    {
        "titre": "Your plans for the weekend",
        "decor": "Friday evening",
        "personnages": {"apprenante": "", "john": ""},
        "scene": [
            ("john", "Any plans for the weekend?", "explique"),
            ("apprenante", "I'm going to relax at home on Saturday. On Sunday, I'm having lunch with my sister.", "explique"),
            ("john", "Sounds nice. I'm thinking of going hiking.", "explique"),
            ("apprenante", "Lucky you! Send me some photos.", "rire"),
            ("john", "I will. Have a good weekend!", "pouce"),
        ],
        "modeles": [
            ["Any plans for ___?", "Any plans for tonight?"],
            ["I'm going to ___ on ___.", "I'm going to clean the flat on Saturday."],
            ["I'm having ___ with ___.", "I'm having dinner with friends."],
            ["I'm thinking of ___.", "I'm thinking of going to the beach."],
        ],
        "a_toi": [
            ("I'm going to ___ on ___.", ["visit my parents", "Sunday"]),
            ("I'm having ___ with ___.", ["coffee", "a friend"]),
            ("I'm thinking of ___.", ["learning the guitar"]),
        ],
    },
    {
        "titre": "Offering help",
        "decor": "Moving day",
        "personnages": {"john": "", "Ryan": "voisin-cles-pied"},
        "scene": [
            ("Ryan", "These boxes are so heavy!", "neutre"),
            ("john", "I'll help you. Shall I take the big one?", "explique"),
            ("Ryan", "Thanks! Could you hold the door too?", "neutre"),
            ("john", "Sure. Don't worry, I'll be careful with the glasses.", "pouce"),
            ("Ryan", "You're a star. I'll buy you a pizza tonight!", "neutre"),
        ],
        "modeles": [
            ["I'll help you.", "I'll help you with that."],
            ["Shall I ___?", "Shall I open the window?"],
            ["Don't worry, I'll ___.", "Don't worry, I'll be on time."],
            ["I'll buy you ___.", "I'll buy you a coffee."],
        ],
        "a_toi": [
            ("Shall I ___?", ["carry your bag"]),
            ("Don't worry, I'll ___.", ["call you tomorrow"]),
            ("I'll buy you ___.", ["lunch"]),
        ],
    },
    {
        "titre": "Making an appointment",
        "decor": "Calling the dentist",
        "personnages": {"apprenante": "", "Receptionist": "serveuse-pied"},
        "scene": [
            ("Receptionist", "Good morning, how can I help?", "neutre"),
            ("apprenante", "I'd like to make an appointment, please. Are you free on Thursday?", "explique"),
            ("Receptionist", "We have a slot at ten thirty.", "neutre"),
            ("apprenante", "Sorry, I'm working until noon. Is the afternoon possible?", "explique"),
            ("Receptionist", "Three fifteen?", "neutre"),
            ("apprenante", "Perfect. See you on Thursday at three fifteen.", "pouce"),
        ],
        "modeles": [
            ["I'd like to make an appointment.", "I'd like to make an appointment for next week."],
            ["Are you free on ___?", "Are you free on Monday morning?"],
            ["Sorry, I'm ___ until ___.", "Sorry, I'm in a meeting until two."],
            ["See you on ___ at ___.", "See you on Friday at nine."],
        ],
        "a_toi": [
            ("Are you free on ___?", ["Wednesday"]),
            ("Sorry, I'm ___ until ___.", ["at work", "six"]),
            ("See you on ___ at ___.", ["Monday", "ten"]),
        ],
    },
    {
        "titre": "Promises",
        "decor": "Borrowing money",
        "personnages": {"john": "", "Daniel": "voisin-lunettes-pied"},
        "scene": [
            ("john", "Could you lend me twenty euros? I'll pay you back on Friday.", "gene"),
            ("Daniel", "Sure, no problem.", "neutre"),
            ("john", "Thanks. I won't forget, I promise.", "explique"),
            ("Daniel", "I know you won't. And don't forget my party!", "neutre"),
            ("john", "I'll be there at eight. I'll bring some drinks.", "pouce"),
        ],
        "modeles": [
            ["I'll pay you back on ___.", "I'll pay you back next week."],
            ["I won't forget, I promise.", "I won't be late, I promise."],
            ["I'll be there at ___.", "I'll be there at seven."],
            ["I'll bring ___.", "I'll bring a cake."],
        ],
        "a_toi": [
            ("I won't ___, I promise.", ["be late"]),
            ("I'll be there at ___.", ["half past six"]),
            ("I'll bring ___.", ["some fruit"]),
        ],
    },
    {
        "titre": "Predicting the weather",
        "decor": "Looking out of the window",
        "personnages": {"apprenante": "", "Grandma": "voisine-ainee-pied"},
        "scene": [
            ("Grandma", "Look at those dark clouds. It's going to rain.", "neutre"),
            ("apprenante", "Oh no. I think I'll take an umbrella.", "explique"),
            ("Grandma", "Good idea. The radio says it'll be sunny tomorrow.", "neutre"),
            ("apprenante", "Great! I hope it stays dry for the market.", "rire"),
        ],
        "modeles": [
            ["It's going to ___.", "It's going to snow."],
            ["I think I'll ___.", "I think I'll stay at home."],
            ["It'll be ___ tomorrow.", "It'll be cold tomorrow."],
            ["I hope it ___.", "I hope it doesn't rain."],
        ],
        "a_toi": [
            ("I think I'll ___.", ["take a coat"]),
            ("It'll be ___ tomorrow.", ["warm"]),
            ("I hope it ___.", ["stays sunny"]),
        ],
    },
    {
        "titre": "At the restaurant",
        "decor": "Ordering dinner",
        "personnages": {"john": "", "Julie": "serveuse-pied"},
        "scene": [
            ("Julie", "What can I get you?", "neutre"),
            ("john", "I'll have the steak, please. Medium.", "explique"),
            ("Julie", "And to drink?", "neutre"),
            ("john", "I'll have a lemonade. Shall we look at the desserts later?", "explique"),
            ("Julie", "Of course. I'll be right back with your drink.", "neutre"),
        ],
        "modeles": [
            ["I'll have ___, please.", "I'll have the vegetable curry, please."],
            ["Shall we ___?", "Shall we order now?"],
            ["I'll be right back.", "I'll be right back with the menu."],
        ],
        "a_toi": [
            ("I'll have ___, please.", ["the pasta"]),
            ("Shall we ___?", ["share a pizza"]),
        ],
    },
    {
        "titre": "Messages and calls",
        "decor": "A voice message",
        "personnages": {"apprenante": "", "Ama": "voisine-tresses-pied"},
        "scene": [
            ("Ama", "Hi Kemi, it's Ama. Call me when you get this.", "neutre"),
            ("apprenante", "Hi Ama! Sorry, I'm on the train. I'll call you when I get home.", "explique"),
            ("Ama", "No rush. I'll be up late.", "neutre"),
            ("apprenante", "Perfect. I'll let you know if I'm late.", "pouce"),
        ],
        "modeles": [
            ["Call me when you ___.", "Call me when you finish work."],
            ["I'll call you when I ___.", "I'll call you when I land."],
            ["I'll let you know if ___.", "I'll let you know if I can come."],
        ],
        "a_toi": [
            ("I'll call you when I ___.", ["get to the office"]),
            ("I'll let you know if ___.", ["I need help"]),
        ],
    },
    {
        "titre": "Your goals",
        "decor": "New Year's resolutions",
        "personnages": {"john": "", "Bruno": "voisin-chemise-jaune-pied"},
        "scene": [
            ("Bruno", "Any resolutions for next year?", "neutre"),
            ("john", "I'm going to run a half marathon. And I'm going to read one book a month.", "explique"),
            ("Bruno", "Ambitious! I'm going to stop eating sugar.", "neutre"),
            ("john", "Really? I bet you won't last a week!", "rire"),
            ("Bruno", "You'll see. By March, I'll have lost five kilos.", "neutre"),
        ],
        "modeles": [
            ["I'm going to ___.", "I'm going to learn Spanish."],
            ["I'm going to stop ___.", "I'm going to stop smoking."],
            ["By ___, I'll have ___.", "By June, I'll have saved a thousand euros."],
        ],
        "a_toi": [
            ("Next year, I'm going to ___.", ["travel more"]),
            ("I'm going to stop ___.", ["going to bed late"]),
            ("By ___, I'll have ___.", ["summer", "finished my course"]),
        ],
    },
    {
        "titre": "Your future",
        "decor": "Talking about dreams",
        "personnages": {"apprenante": "", "Omar": "etudiant-pied"},
        "scene": [
            ("Omar", "Where do you see yourself in ten years?", "neutre"),
            ("apprenante", "I hope I'll be running my own business.", "explique"),
            ("Omar", "Cool! Where?", "neutre"),
            ("apprenante", "Maybe abroad. I'll probably be living in a big city.", "explique"),
            ("Omar", "I'm sure you'll do it.", "neutre"),
        ],
        "modeles": [
            ["In ten years, I'll be ___.", "In ten years, I'll be working in a hospital."],
            ["I'll probably ___.", "I'll probably live near the sea."],
            ["I'm sure you'll ___.", "I'm sure you'll pass the exam."],
        ],
        "a_toi": [
            ("In five years, I'll be ___.", ["living in a new city"]),
            ("I'll probably ___.", ["have two children"]),
            ("I'm sure you'll ___.", ["find a great job"]),
        ],
    },
    {
        "titre": "If and when",
        "decor": "Planning a picnic",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("apprenante", "What if it rains on Sunday?", "explique"),
            ("john", "If it rains, we'll go to the museum instead.", "explique"),
            ("apprenante", "Good plan. I'll make sandwiches as soon as I wake up.", "rire"),
            ("john", "And when we get there, I'll find a nice spot under a tree.", "pouce"),
        ],
        "modeles": [
            ["If it rains, we'll ___.", "If it rains, we'll watch a film."],
            ["I'll ___ as soon as I ___.", "I'll call you as soon as I arrive."],
            ["When we get there, I'll ___.", "When we get there, I'll buy the tickets."],
        ],
        "a_toi": [
            ("If I have time, I'll ___.", ["go for a run"]),
            ("I'll ___ as soon as I ___.", ["text you", "leave"]),
            ("When I get home, I'll ___.", ["cook dinner"]),
        ],
    },
]
