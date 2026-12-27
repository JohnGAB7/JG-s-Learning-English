"""Series "Say it your way", block 3: ready-made phrases to tell what happened, no grammar explanation (JG, 2026-12-24,
23:46; JG 2026-12-27: go on with the past). Same format as phrases_present.py. Read by storyboard_vie.py.
"""

BLOC = {
    "id": "phrases-passe",
    "niveau": "A1–B2",
    "numero": 3,
    "titre": "Say it your way: telling what happened",
}

INTRO = [
    ("john", "Hello! Let's make English clearer, more natural, and easier to use in everyday life.", "salue"),
    ("marvette", "No rules today. Only real phrases to tell your day, your weekend, your memories and your little problems.", "presente"),
    ("john", "Listen to the scene, repeat the phrases, then change one or two words to tell your own story.", "explique"),
]

SITUATIONS = [
    {
        "titre": "Your weekend",
        "decor": "Monday morning",
        "personnages": {"apprenante": "", "john": ""},
        "scene": [
            ("john", "Did you have a good weekend?", "explique"),
            ("apprenante", "Yes, thanks! I went to the market on Saturday and I cooked for my friends.", "rire"),
            ("john", "Nice. I didn't do much. I just stayed at home.", "explique"),
            ("apprenante", "That sounds relaxing too!", "rire"),
        ],
        "modeles": [
            ["Did you have a good ___?", "Did you have a good holiday?"],
            ["I went to ___ on ___.", "I went to the cinema on Friday."],
            ["I didn't do much. I just ___.", "I didn't do much. I just watched TV."],
            ["That sounds ___!", "That sounds amazing!"],
        ],
        "a_toi": [
            ("I went to ___ on ___.", ["the park", "Sunday"]),
            ("I didn't do much. I just ___.", ["read a book"]),
        ],
    },
    {
        "titre": "Your day at work",
        "decor": "Back home in the evening",
        "personnages": {"john": "", "marvette": ""},
        "scene": [
            ("marvette", "How was your day?", "presente"),
            ("john", "Long! I had three meetings and I didn't have time for lunch.", "explique"),
            ("marvette", "Oh no. Did anything good happen?", "presente"),
            ("john", "Yes, actually. My boss liked my presentation.", "rire"),
        ],
        "modeles": [
            ["How was your ___?", "How was your exam?"],
            ["I had ___ and I didn't have time for ___.", "I had a lot of work and I didn't have time for a break."],
            ["Did anything ___ happen?", "Did anything funny happen?"],
            ["My ___ liked my ___.", "My teacher liked my essay."],
        ],
        "a_toi": [
            ("I had ___ and I didn't have time for ___.", ["two classes", "breakfast"]),
            ("Did anything ___ happen?", ["interesting"]),
        ],
    },
    {
        "titre": "Childhood memories",
        "decor": "Looking at old photos",
        "personnages": {"apprenante": "", "Grandma": "voisine-ainee-pied"},
        "scene": [
            ("apprenante", "Is that me? I used to have such short hair!", "rire"),
            ("Grandma", "Yes! And you used to follow your brother everywhere.", "neutre"),
            ("apprenante", "When I was little, I wanted to be a pilot.", "explique"),
            ("Grandma", "I remember. You were born in this house, you know.", "neutre"),
        ],
        "modeles": [
            ["I used to ___.", "I used to play football every Saturday."],
            ["When I was little, I wanted to be ___.", "When I was little, I wanted to be a doctor."],
            ["I remember ___.", "I remember my first day at school."],
            ["I was born in ___.", "I was born in Yaoundé."],
        ],
        "a_toi": [
            ("I used to ___.", ["climb trees"]),
            ("When I was little, I wanted to be ___.", ["a singer"]),
            ("I was born in ___.", ["a small town"]),
        ],
    },
    {
        "titre": "A small accident",
        "decor": "At the doctor's",
        "personnages": {"apprenante": "", "Doctor": "infirmiere-pied"},
        "scene": [
            ("Doctor", "What happened?", "neutre"),
            ("apprenante", "I fell off my bike two days ago. I hurt my wrist.", "inquiete"),
            ("Doctor", "How did it happen?", "neutre"),
            ("apprenante", "I was riding in the rain and the road was slippery.", "explique"),
        ],
        "modeles": [
            ["I ___ two days ago.", "I cut my finger two days ago."],
            ["I hurt my ___.", "I hurt my back."],
            ["I was ___ and ___.", "I was running and I slipped."],
            ["It happened ___.", "It happened last night."],
        ],
        "a_toi": [
            ("I hurt my ___.", ["knee"]),
            ("I was ___ and ___.", ["cooking", "I burnt my hand"]),
        ],
    },
    {
        "titre": "Returning something",
        "decor": "At the shop",
        "personnages": {"john": "", "Thomas": "serveur-cafe-pied"},
        "scene": [
            ("john", "Hello. I bought this shirt here last week, but it's too small.", "explique"),
            ("Thomas", "No problem. Did you keep the receipt?", "neutre"),
            ("john", "Yes, here it is. I paid by card.", "explique"),
            ("Thomas", "Perfect. Would you like a bigger size?", "neutre"),
        ],
        "modeles": [
            ["I bought this ___ here ___.", "I bought this lamp here yesterday."],
            ["It worked for ___, then it stopped.", "It worked for a week, then it stopped."],
            ["I paid by ___.", "I paid by cash."],
            ["Did you keep ___?", "Did you keep the box?"],
        ],
        "a_toi": [
            ("I bought this ___ here ___.", ["phone", "two days ago"]),
            ("It worked for ___, then it stopped.", ["a month"]),
        ],
    },
    {
        "titre": "A missed call",
        "decor": "Calling back",
        "personnages": {"apprenante": "", "Ama": "voisine-tresses-pied"},
        "scene": [
            ("apprenante", "Sorry I missed your call. I was driving.", "explique"),
            ("Ama", "No problem! I just wanted to ask about Saturday.", "neutre"),
            ("apprenante", "I saw your message, but I forgot to answer. Sorry!", "gene"),
            ("Ama", "Don't worry. It happens to everybody.", "neutre"),
        ],
        "modeles": [
            ["Sorry I missed your call. I was ___.", "Sorry I missed your call. I was in a meeting."],
            ["I just wanted to ___.", "I just wanted to say thank you."],
            ["I saw your message, but I forgot to ___.", "I saw your message, but I forgot to reply."],
            ["It happens to ___.", "It happens to me all the time."],
        ],
        "a_toi": [
            ("Sorry I missed your call. I was ___.", ["at the gym"]),
            ("I just wanted to ___.", ["check you were okay"]),
        ],
    },
    {
        "titre": "A trip",
        "decor": "Back from holiday",
        "personnages": {"john": "", "Bruno": "voisin-chemise-jaune-pied"},
        "scene": [
            ("Bruno", "Welcome back! How was the trip?", "neutre"),
            ("john", "Fantastic. We spent a week in Montreal and we visited the old town.", "rire"),
            ("Bruno", "What was the best part?", "neutre"),
            ("john", "The food! We ate in a different place every night.", "rire"),
        ],
        "modeles": [
            ["How was ___?", "How was the wedding?"],
            ["We spent ___ in ___.", "We spent three days in Paris."],
            ["The best part was ___.", "The best part was the beach."],
            ["We ___ every ___.", "We went swimming every morning."],
        ],
        "a_toi": [
            ("We spent ___ in ___.", ["a weekend", "the mountains"]),
            ("The best part was ___.", ["the people"]),
        ],
    },
    {
        "titre": "Telling news",
        "decor": "Meeting a friend",
        "personnages": {"marvette": "", "Omar": "etudiant-pied"},
        "scene": [
            ("Omar", "Guess what? I passed my driving test!", "neutre"),
            ("marvette", "Congratulations! When did you take it?", "rire"),
            ("Omar", "Yesterday morning. I was so nervous before.", "neutre"),
            ("marvette", "Well done! Did you celebrate?", "presente"),
        ],
        "modeles": [
            ["Guess what? I ___!", "Guess what? I got the job!"],
            ["When did you ___?", "When did you find out?"],
            ["I was so ___ before.", "I was so stressed before."],
            ["Did you ___?", "Did you tell your parents?"],
        ],
        "a_toi": [
            ("Guess what? I ___!", ["found a new flat"]),
            ("I was so ___ before.", ["worried"]),
        ],
    },
    {
        "titre": "Something went wrong",
        "decor": "Arriving late",
        "personnages": {"john": "", "Mrs Gagnon": "responsable-pied"},
        "scene": [
            ("john", "I'm so sorry I'm late. I missed the bus.", "gene"),
            ("Mrs Gagnon", "What happened?", "neutre"),
            ("john", "My alarm didn't go off, and when I got to the stop, the bus had already left.", "gene"),
            ("Mrs Gagnon", "Don't worry. We waited for you.", "neutre"),
        ],
        "modeles": [
            ["I'm so sorry I'm late. I ___.", "I'm so sorry I'm late. I got lost."],
            ["My ___ didn't ___.", "My phone didn't charge."],
            ["When I got there, ___ had already ___.", "When I got there, the shop had already closed."],
            ["We waited for ___.", "We waited for an hour."],
        ],
        "a_toi": [
            ("My ___ didn't ___.", ["car", "start"]),
            ("When I got there, ___ had already ___.", ["the film", "started"]),
        ],
    },
    {
        "titre": "Then and now",
        "decor": "In the old neighbourhood",
        "personnages": {"apprenante": "", "Daniel": "voisin-lunettes-pied"},
        "scene": [
            ("Daniel", "This street has changed a lot.", "neutre"),
            ("apprenante", "Yes! There used to be a bakery on the corner.", "explique"),
            ("Daniel", "I didn't use to like this area, but now I love it.", "neutre"),
            ("apprenante", "Me too. I'm used to the noise now!", "rire"),
        ],
        "modeles": [
            ["There used to be ___.", "There used to be a cinema here."],
            ["I didn't use to like ___, but now ___.", "I didn't use to like coffee, but now I drink it every day."],
            ["I'm used to ___ now.", "I'm used to the cold now."],
            ["___ has changed a lot.", "My town has changed a lot."],
        ],
        "a_toi": [
            ("There used to be ___.", ["a market in my street"]),
            ("I didn't use to like ___, but now ___.", ["running", "I run every week"]),
        ],
    },
]
