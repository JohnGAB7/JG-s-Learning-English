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
    {
        "titre": "Talking about your family",
        "decor": "Looking at family photos",
        "personnages": {"apprenante": "", "Grandma": "voisine-ainee-pied"},
        "scene": [
            ("Grandma", "Tell me about your family, Kemi.", "neutre"),
            ("apprenante", "I have two brothers. The older one lives in London.", "explique"),
            ("Grandma", "And do you see them often?", "neutre"),
            ("apprenante", "We call each other every Sunday. My little brother looks just like my dad.", "rire"),
            ("Grandma", "And your parents?", "neutre"),
            ("apprenante", "My parents are retired. They spend a lot of time in the garden.", "explique"),
        ],
        "modeles": [
            ["I have ___.", "I have one sister and two cousins."],
            ["We call each other every ___.", "We call each other every evening."],
            ["___ looks just like ___.", "My son looks just like his mother."],
            ["They spend a lot of time ___.", "They spend a lot of time with friends."],
        ],
        "a_toi": [
            ("I have ___.", ["one brother and one sister"]),
            ("We call each other every ___.", ["weekend"]),
            ("My ___ looks just like ___.", ["daughter", "me"]),
        ],
    },
    {
        "titre": "Shopping",
        "decor": "In a clothes shop",
        "personnages": {"john": "", "Julie": "serveuse-pied"},
        "scene": [
            ("Julie", "Hi! Are you looking for anything special?", "neutre"),
            ("john", "I'm just looking, thanks. Actually, do you have this in a larger size?", "explique"),
            ("Julie", "Let me check. Here's a large.", "neutre"),
            ("john", "Great. How much is it?", "explique"),
            ("Julie", "It's forty euros. It's on sale this week.", "neutre"),
            ("john", "Perfect. I'll take it. Can I pay by card?", "pouce"),
        ],
        "modeles": [
            ["I'm just looking, thanks.", "I'm just looking, thank you."],
            ["Do you have this in ___?", "Do you have this in blue?"],
            ["How much is ___?", "How much are these shoes?"],
            ["Can I pay by ___?", "Can I pay by phone?"],
        ],
        "a_toi": [
            ("Do you have this in ___?", ["a smaller size"]),
            ("How much is ___?", ["this bag"]),
            ("Can I pay ___?", ["in cash"]),
        ],
    },
    {
        "titre": "Getting around",
        "decor": "In a taxi",
        "personnages": {"apprenante": "", "Marc": "chauffeur-taxi-pied"},
        "scene": [
            ("Marc", "Good morning! Where to?", "neutre"),
            ("apprenante", "To the central station, please. My train leaves at nine.", "explique"),
            ("Marc", "No problem. Are you going far?", "neutre"),
            ("apprenante", "I'm going to Amsterdam for the weekend. I'm meeting a friend there.", "rire"),
            ("Marc", "Nice! The traffic is terrible today, but we're almost there.", "neutre"),
            ("apprenante", "Thank you. Could you stop just here, please?", "pouce"),
        ],
        "modeles": [
            ["To ___, please.", "To the airport, please."],
            ["My train leaves at ___.", "My flight leaves at ten."],
            ["I'm going to ___ for ___.", "I'm going to Paris for two days."],
            ["Could you stop ___, please?", "Could you stop at the corner, please?"],
        ],
        "a_toi": [
            ("To ___, please.", ["the hospital"]),
            ("My bus leaves at ___.", ["eight fifteen"]),
            ("I'm going to ___ for ___.", ["the coast", "a week"]),
        ],
    },
    {
        "titre": "At the doctor's",
        "decor": "At the doctor's",
        "personnages": {"john": "", "Doctor": "infirmiere-pied"},
        "scene": [
            ("Doctor", "Good morning. What seems to be the problem?", "neutre"),
            ("john", "I don't feel very well. I have a headache and a sore throat.", "gene"),
            ("Doctor", "How long have you had it?", "neutre"),
            ("john", "Since Tuesday. And my back hurts when I sit for too long.", "gene"),
            ("Doctor", "Are you taking anything for it?", "neutre"),
            ("john", "I'm taking paracetamol, but it doesn't help much.", "explique"),
        ],
        "modeles": [
            ["I don't feel very well.", "I don't feel very well today."],
            ["I have a ___.", "I have a cold and a cough."],
            ["My ___ hurts when I ___.", "My knee hurts when I walk."],
            ["I'm taking ___ for it.", "I'm taking vitamins for it."],
        ],
        "a_toi": [
            ("I have a ___.", ["stomach ache"]),
            ("My ___ hurts when I ___.", ["shoulder", "lift things"]),
            ("I'm taking ___.", ["some medicine"]),
        ],
    },
    {
        "titre": "At the restaurant",
        "decor": "In a small restaurant",
        "personnages": {"apprenante": "", "Thomas": "serveur-cafe-pied"},
        "scene": [
            ("Thomas", "Are you ready to order?", "neutre"),
            ("apprenante", "Yes. I'd like the chicken, please. Does it come with rice?", "explique"),
            ("Thomas", "It comes with rice or chips.", "neutre"),
            ("apprenante", "Rice, please. And I don't eat pork, so no bacon on the salad.", "explique"),
            ("Thomas", "No problem. Anything to drink?", "neutre"),
            ("apprenante", "Just water, thanks. This place smells amazing!", "rire"),
        ],
        "modeles": [
            ["I'd like ___, please.", "I'd like the fish, please."],
            ["Does it come with ___?", "Does it come with vegetables?"],
            ["I don't eat ___.", "I don't eat meat."],
            ["Just ___, thanks.", "Just a coffee, thanks."],
        ],
        "a_toi": [
            ("I'd like ___, please.", ["the soup"]),
            ("I don't eat ___.", ["fish"]),
            ("Does it come with ___?", ["salad"]),
        ],
    },
    {
        "titre": "Free time and sport",
        "decor": "After a football match",
        "personnages": {"john": "", "Bruno": "voisin-chemise-jaune-pied"},
        "scene": [
            ("Bruno", "What do you do in your free time?", "neutre"),
            ("john", "I go running three times a week. And I'm really into cooking at the moment.", "explique"),
            ("Bruno", "I love cooking too! I'm not very good at it, though.", "neutre"),
            ("john", "Me neither, but I enjoy it. What about you? Any sport?", "rire"),
            ("Bruno", "I play basketball on Saturdays. Do you want to join us?", "neutre"),
            ("john", "Sure! Count me in.", "pouce"),
        ],
        "modeles": [
            ["In my free time, I ___.", "In my free time, I read and I swim."],
            ["I go ___ three times a week.", "I go swimming twice a week."],
            ["I'm really into ___ at the moment.", "I'm really into photography at the moment."],
            ["I'm not very good at ___.", "I'm not very good at dancing."],
        ],
        "a_toi": [
            ("In my free time, I ___.", ["watch films"]),
            ("I'm really into ___ at the moment.", ["podcasts"]),
            ("I'm not very good at ___.", ["drawing"]),
        ],
    },
    {
        "titre": "On the phone",
        "decor": "A phone call",
        "personnages": {"apprenante": "", "Ama": "voisine-tresses-pied"},
        "scene": [
            ("Ama", "Hi Kemi, it's Ama. Is this a good time?", "neutre"),
            ("apprenante", "Sorry, I'm in a meeting. Can I call you back in ten minutes?", "explique"),
            ("Ama", "Of course. It's about Saturday.", "neutre"),
            ("apprenante", "Okay. I'll text you when I finish.", "explique"),
            ("Ama", "Great. I'm waiting for your message!", "neutre"),
        ],
        "modeles": [
            ["Is this a good time?", "Is this a good time to talk?"],
            ["Sorry, I'm ___.", "Sorry, I'm driving."],
            ["Can I call you back in ___?", "Can I call you back in five minutes?"],
            ["I'll text you when I ___.", "I'll text you when I get home."],
        ],
        "a_toi": [
            ("Sorry, I'm ___.", ["at the doctor's"]),
            ("Can I call you back in ___?", ["an hour"]),
            ("I'll text you when I ___.", ["arrive"]),
        ],
    },
    {
        "titre": "Giving your opinion",
        "decor": "Coffee with a friend",
        "personnages": {"john": "", "Daniel": "voisin-lunettes-pied"},
        "scene": [
            ("Daniel", "What do you think of the new café?", "neutre"),
            ("john", "I think it's great. The coffee is excellent and it's quiet.", "explique"),
            ("Daniel", "I'm not so sure. It's a bit expensive for me.", "neutre"),
            ("john", "I see what you mean. But I don't mind paying more for good coffee.", "explique"),
            ("Daniel", "Fair enough. I agree it's very quiet.", "neutre"),
        ],
        "modeles": [
            ["I think ___.", "I think it's a good idea."],
            ["I'm not so sure. ___", "I'm not so sure. It's too far for me."],
            ["I see what you mean, but ___.", "I see what you mean, but I like it."],
            ["I don't mind ___.", "I don't mind waiting."],
        ],
        "a_toi": [
            ("I think ___.", ["English is fun"]),
            ("I see what you mean, but ___.", ["I disagree"]),
            ("I don't mind ___.", ["working late"]),
        ],
    },
    {
        "titre": "Making plans",
        "decor": "Planning the weekend",
        "personnages": {"john": "", "apprenante": ""},
        "scene": [
            ("apprenante", "What are you doing this weekend?", "explique"),
            ("john", "I'm visiting my parents on Saturday. What about you?", "explique"),
            ("apprenante", "Nothing special. Do you want to go to the cinema on Sunday?", "explique"),
            ("john", "Good idea! The film starts at eight, right?", "pouce"),
            ("apprenante", "Yes. I'll book the tickets as soon as I get home.", "rire"),
            ("john", "Perfect. Let me know if you need help.", "pouce"),
        ],
        "modeles": [
            ["What are you doing ___?", "What are you doing tonight?"],
            ["I'm ___ on ___.", "I'm seeing a friend on Friday."],
            ["Do you want to ___?", "Do you want to go for a walk?"],
            ["I'll ___ as soon as I ___.", "I'll call you as soon as I land."],
        ],
        "a_toi": [
            ("I'm ___ on ___.", ["playing football", "Sunday"]),
            ("Do you want to ___?", ["have lunch together"]),
            ("I'll ___ as soon as I ___.", ["text you", "know"]),
        ],
    },
]
