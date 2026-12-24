"""Series "Say it your way": ready-made phrases for daily life, no grammar explanation (JG, 2026-12-24, 23:46
Brussels: "une vidéo ou bande dessinée qui applique cela directement sans revenir sur les explications ; des
tournures de phrase que chacun pourrait réadapter à sa situation de tous les jours").

Each situation: a real-life scene, "Make it yours" (the phrase pattern and two personal versions), listen and
repeat, then "Your turn": the viewer says the pattern about their own life, during a pause. Read by storyboard_vie.py.
"""

BLOC = {
    "id": "phrases-present",
    "niveau": "A1–B2",
    "numero": 1,
    "titre": "Say it your way: everyday life",
}

INTRO = [
    ("john", "Hello! Let's make English clearer, more natural, and easier to use in everyday life.", "salue"),
    ("marvette", "No rules today. Only real phrases you can use tomorrow morning.", "presente"),
    ("john", "Listen to the scene, repeat the phrases, then change one or two words to talk about your own life.", "explique"),
]

SITUATIONS = [
    {
        "titre": "Talking about your morning",
        "decor": "Kitchen, 7 a.m.",
        "personnages": {"apprenante": "", "john": ""},
        "scene": [
            ("apprenante", "Morning! You're up early.", "explique"),
            ("john", "I usually get up at six. I need an hour to wake up.", "rire"),
            ("apprenante", "Me too. The first thing I do is check my phone.", "explique"),
            ("john", "I never skip breakfast. I always have eggs and a big coffee.", "explique"),
            ("apprenante", "I'm running late today. I'm taking the bus at seven thirty.", "inquiete"),
            ("john", "Go, go! See you tonight.", "pouce"),
        ],
        "modeles": [
            ["I usually ___ at ___.", "I usually start work at nine."],
            ["The first thing I do is ___.", "The first thing I do is open the window."],
            ["I never skip ___.", "I never skip my workout."],
            ["I'm running late today.", "I'm running a bit late, sorry!"],
        ],
        "a_toi": [
            ("I usually ___ at ___.", ["leave home", "eight"]),
            ("The first thing I do is ___.", ["make tea"]),
            ("I never skip ___.", ["my morning walk"]),
        ],
    },
    {
        "titre": "Talking about your job",
        "decor": "Coffee break at work",
        "personnages": {"john": "", "Hannah": "responsable-pied"},
        "scene": [
            ("Hannah", "So, what do you do here?", "neutre"),
            ("john", "I work in the finance team. I'm in charge of the monthly reports.", "explique"),
            ("Hannah", "Nice. And what are you working on at the moment?", "neutre"),
            ("john", "I'm working on a new budget tool. It takes a lot of time, but I enjoy it.", "explique"),
            ("Hannah", "Do you work from home sometimes?", "neutre"),
            ("john", "Yes, I work from home twice a week. It saves me two hours of travel.", "pouce"),
        ],
        "modeles": [
            ["I work in ___.", "I work in a hospital."],
            ["I'm in charge of ___.", "I'm in charge of new clients."],
            ["At the moment, I'm working on ___.", "At the moment, I'm working on a big project."],
            ["I work from home ___ a week.", "I work from home once a week."],
        ],
        "a_toi": [
            ("I work in ___.", ["a small company"]),
            ("I'm in charge of ___.", ["customer service"]),
            ("At the moment, I'm working on ___.", ["my English"]),
        ],
    },
]
