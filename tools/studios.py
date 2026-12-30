"""Canonical contracts for the Practice Studio activities: one per Studio and per level, plus Memory & Review.

The lesson corpus remains the source of truth for language content. This module
stores only the practice design, source references, interaction type and editorial
availability of each Studio activity.
"""

STUDIO_IDS = (
    "listening",
    "pronunciation",
    "reading",
    "writing",
    "vocabulary",
    "memory",
)

COMPLETION_RULES = {
    "listening": "correct_quiz",
    "pronunciation": "self_check_all",
    "reading": "correct_quiz",
    "writing": "saved_draft_word_range_and_self_check",
    "vocabulary": "learner_example_min_4_words_and_self_check",
    "memory": "manual_review_confirmation",
}

SUPPORTED_INTERACTIONS = {
    "listen_quiz_transcript",
    "listen_repeat_self_check",
    "dialogue_reading_comprehension",
    "guided_writing_local_draft",
    "active_recall",
    "lesson_corpus_review",
}

ACTIVITIES = [
    {
        "activity_id": "listening-a2-041-weekend-dialogue",
        "studio_id": "listening",
        "completion_rule": "correct_quiz",
        "level": "A2",
        "source_lesson_id": 41,
        "duration_minutes": 5,
        "duration_en": "3–5 min",
        "duration_fr": "3–5 min",
        "outcome_en": "Identify a key event in a short conversation before revealing its transcript.",
        "outcome_fr": "Repérer un événement important dans un court échange avant d’en afficher la transcription.",
        "interaction_type": "listen_quiz_transcript",
        "content_status": "published",
        "media_status": "browser_speech_synthesis",
        "quiz": {
            "prompt_en": "Where did Daniel and his cousin go on Saturday?",
            "prompt_fr": "Où Daniel et son cousin sont-ils allés samedi ?",
            "options": [
                {"id": "a", "en": "To the Grand-Place", "fr": "À la Grand-Place"},
                {"id": "b", "en": "To the office", "fr": "Au bureau"},
                {"id": "c", "en": "To the cinema", "fr": "Au cinéma"},
            ],
            "correct_option_id": "a",
            "evidence": "Grand-Place",
            "feedback_en": "Correct: Daniel and his cousin walked around the Grand-Place on Saturday.",
            "feedback_fr": "Bonne réponse : Daniel et son cousin se sont promenés autour de la Grand-Place samedi.",
            "retry_en": "Try again. Listen for the place mentioned after “On Saturday”.",
            "retry_fr": "Réessaie. Repère le lieu mentionné après « On Saturday ».",
        },
    },
    {
        "activity_id": "pronunciation-b1-091-present-perfect",
        "studio_id": "pronunciation",
        "completion_rule": "self_check_all",
        "level": "B1",
        "source_lesson_id": 91,
        "duration_minutes": 5,
        "duration_en": "4–6 min",
        "duration_fr": "4–6 min",
        "outcome_en": "Notice sentence stress and connected speech, then repeat and shadow a model sentence.",
        "outcome_fr": "Repérer l’accentuation et les liaisons, puis répéter et imiter une phrase modèle.",
        "interaction_type": "listen_repeat_self_check",
        "content_status": "published",
        "media_status": "browser_speech_synthesis",
    },
    {
        "activity_id": "reading-b1-091-present-perfect-dialogue",
        "studio_id": "reading",
        "completion_rule": "correct_quiz",
        "level": "B1",
        "source_lesson_id": 91,
        "duration_minutes": 6,
        "duration_en": "5–7 min",
        "duration_fr": "5–7 min",
        "outcome_en": "Find explicit information in a dialogue and connect a time expression to its meaning.",
        "outcome_fr": "Retrouver une information explicite dans un dialogue et interpréter une expression de durée.",
        "interaction_type": "dialogue_reading_comprehension",
        "content_status": "published",
        "media_status": "none",
        "quiz": {
            "prompt_en": "How long has Amina been in Brussels?",
            "prompt_fr": "Depuis combien de temps Amina est-elle à Bruxelles ?",
            "options": [
                {"id": "a", "en": "For eight months", "fr": "Depuis huit mois"},
                {"id": "b", "en": "For eight weeks", "fr": "Depuis huit semaines"},
                {"id": "c", "en": "For eight years", "fr": "Depuis huit ans"},
            ],
            "correct_option_id": "a",
            "evidence": "eight months",
            "feedback_en": "Correct: Amina says she has been in Brussels for eight months.",
            "feedback_fr": "Bonne réponse : Amina dit qu’elle est à Bruxelles depuis huit mois.",
            "retry_en": "Try again. Look for the duration Amina gives after “I’ve been here”.",
            "retry_fr": "Réessaie. Repère la durée donnée par Amina après « I’ve been here ».",
        },
    },
    {
        "activity_id": "writing-a2-041-recent-experience",
        "studio_id": "writing",
        "completion_rule": "saved_draft_word_range_and_self_check",
        "level": "A2",
        "source_lesson_id": 41,
        "duration_minutes": 12,
        "duration_en": "10–15 min",
        "duration_fr": "10–15 min",
        "outcome_en": "Write a short account of a recent experience using the past simple and a clear sequence.",
        "outcome_fr": "Raconter brièvement une expérience récente au prétérit en respectant une chronologie claire.",
        "interaction_type": "guided_writing_local_draft",
        "content_status": "published",
        "media_status": "none",
    },
    {
        "activity_id": "vocabulary-b1-091-present-perfect",
        "studio_id": "vocabulary",
        "completion_rule": "learner_example_min_4_words_and_self_check",
        "level": "B1",
        "source_lesson_id": 91,
        "duration_minutes": 6,
        "duration_en": "5–8 min",
        "duration_fr": "5–8 min",
        "outcome_en": "Retrieve the meaning of lesson vocabulary, inspect its example and produce a new sentence.",
        "outcome_fr": "Retrouver le sens du vocabulaire de la leçon, observer son exemple et produire une nouvelle phrase.",
        "interaction_type": "active_recall",
        "content_status": "published",
        "media_status": "none",
    },
    {
        "activity_id": "memory-review-validated-lesson-corpus",
        "studio_id": "memory",
        "completion_rule": "manual_review_confirmation",
        "level": "ALL",
        "source_lesson_id": None,
        "source_collection": "validated_lesson_vocabulary",
        "duration_minutes": 5,
        "duration_en": "5 min or more",
        "duration_fr": "5 min ou plus",
        "outcome_en": "Retrieve vocabulary across the validated lesson corpus and mark difficult items for more frequent review.",
        "outcome_fr": "Retrouver le vocabulaire des leçons validées et signaler les éléments difficiles pour les revoir plus souvent.",
        "interaction_type": "lesson_corpus_review",
        "content_status": "published",
        "media_status": "none",
    },
]




LEVELS = ("A1", "A2", "B1", "B2", "C1")


def _quiz(prompt, options, correct, evidence, feedback, retry):
    """prompt, feedback, retry: (en, fr); options: [(id, en, fr)]."""
    return {"prompt_en": prompt[0], "prompt_fr": prompt[1],
            "options": [{"id": i, "en": en, "fr": fr} for i, en, fr in options],
            "correct_option_id": correct, "evidence": evidence,
            "feedback_en": feedback[0], "feedback_fr": feedback[1], "retry_en": retry[0], "retry_fr": retry[1]}


def _activity(studio, level, lesson, minutes, duration, outcome, **extra):
    interaction, media = {
        "listening": ("listen_quiz_transcript", "recorded_audio"),
        "pronunciation": ("listen_repeat_self_check", "recorded_audio"),
        "reading": ("dialogue_reading_comprehension", "none"),
        "writing": ("guided_writing_local_draft", "none"),
        "vocabulary": ("active_recall", "none"),
    }[studio]
    return {"activity_id": f"{studio}-{level.lower()}-{lesson:03d}-{extra.pop('slug')}", "studio_id": studio,
            "completion_rule": COMPLETION_RULES[studio], "level": level, "source_lesson_id": lesson,
            "duration_minutes": minutes, "duration_en": duration, "duration_fr": duration,
            "outcome_en": outcome[0], "outcome_fr": outcome[1], "interaction_type": interaction,
            "content_status": "published", "media_status": media, **extra}


# One activity per Studio and per level (JG, 2026-12-30: "the site must be almost complete"). The pilots above
# keep their IDs so that learners' saved progress stays valid.
ACTIVITIES += [
    _activity("listening", "A1", 21, 4, "3–4 min", ("Catch a time and a platform number in a short station conversation.", "Repérer une heure et un numéro de quai dans un court échange à la gare."), slug="station-time",
              quiz=_quiz(("What time is the next train to Paris?", "À quelle heure part le prochain train pour Paris ?"),
                         [("a", "At five fifteen", "À cinq heures et quart"), ("b", "At twenty to five", "À cinq heures moins vingt"), ("c", "At eight p.m.", "À vingt heures")], "a", "five fifteen",
                         ("Correct: the next train is at five fifteen, from platform 3.", "Bonne réponse : le prochain train part à cinq heures et quart, quai 3."),
                         ("Try again. Twenty to five is the time now; listen to Tom's answer about the train.", "Réessaie. Cinq heures moins vingt, c’est l’heure actuelle ; écoute la réponse de Tom sur le train."))),
    _activity("listening", "B1", 125, 5, "4–6 min", ("Follow a funny personal story and identify its turning point.", "Suivre une anecdote drôle et repérer son rebondissement."), slug="wrong-wedding",
              quiz=_quiz(("Why did Daniel leave the church after the first song?", "Pourquoi Daniel a-t-il quitté l’église après le premier chant ?"),
                         [("a", "He had walked into the wrong wedding", "Il s’était trompé de mariage"), ("b", "He was late for the meal", "Il était en retard pour le repas"), ("c", "The sun was too hot", "Il faisait trop chaud")], "a", "wrong wedding",
                         ("Correct: he had walked into the wrong wedding, so he left quietly.", "Bonne réponse : il s’était trompé de mariage, alors il est sorti discrètement."),
                         ("Try again. Listen to what Daniel realised when he sat down.", "Réessaie. Écoute ce que Daniel comprend en s’asseyant."))),
    _activity("listening", "B2", 195, 6, "5–7 min", ("Track the figures in a negotiation and identify the final agreement.", "Suivre les chiffres d’une négociation et repérer l’accord final."), slug="rent-negotiation",
              quiz=_quiz(("What monthly rent do Prosper and Mrs Keating finally agree on?", "Sur quel loyer mensuel Prosper et Mrs Keating se mettent-ils finalement d’accord ?"),
                         [("a", "Twelve hundred dollars", "Mille deux cents dollars"), ("b", "Eleven hundred dollars", "Mille cent dollars"), ("c", "A thousand dollars", "Mille dollars")], "b", "eleven hundred",
                         ("Correct: they meet halfway at eleven hundred, with two months paid in advance.", "Bonne réponse : ils coupent la poire en deux à mille cent, avec deux mois payés d’avance."),
                         ("Try again. A thousand was refused; listen to the compromise and Prosper's final confirmation.", "Réessaie. Mille a été refusé ; écoute le compromis et la confirmation finale de Prosper."))),
    _activity("listening", "C1", 282, 6, "5–7 min", ("Pick out a decision in a fast, interrupted video meeting.", "Repérer une décision dans une réunion en ligne rapide et interrompue."), slug="video-meeting",
              quiz=_quiz(("When can the printer deliver?", "Quand l’imprimeur peut-il livrer ?"),
                         [("a", "On the second", "Le 2"), ("b", "On the ninth", "Le 9"), ("c", "By Friday", "D’ici vendredi")], "b", "the ninth",
                         ("Correct: Aoife says the printer can deliver on the ninth, not the second.", "Bonne réponse : Aoife dit que l’imprimeur peut livrer le 9, et non le 2."),
                         ("Try again. Aoife was on mute at first: listen to what she says after “Sorry!”.", "Réessaie. Aoife avait coupé son micro : écoute ce qu’elle dit après « Sorry! »."))),

    _activity("pronunciation", "A1", 21, 4, "3–5 min", ("Say times clearly and stress the numbers.", "Dire l’heure clairement en accentuant les nombres."), slug="telling-time"),
    _activity("pronunciation", "A2", 41, 5, "4–6 min", ("Hear and produce the three endings of regular past verbs: /t/, /d/ and /ɪd/.", "Entendre et produire les trois terminaisons des verbes réguliers au passé : /t/, /d/ et /ɪd/."), slug="ed-endings"),
    _activity("pronunciation", "B2", 215, 6, "5–7 min", ("Use sentence stress to correct and emphasise information.", "Utiliser l’accent de phrase pour corriger une information et insister."), slug="contrastive-stress"),
    _activity("pronunciation", "C1", 276, 6, "5–8 min", ("Work on rhythm, weak forms and chunking for fluent speech.", "Travailler le rythme, les formes faibles et le découpage pour un débit fluide."), slug="rhythm-fluency"),

    _activity("reading", "A1", 26, 4, "3–5 min", ("Find a simple detail in a short dialogue about food.", "Retrouver un détail simple dans un court dialogue sur la nourriture."), slug="lunch-douala",
              quiz=_quiz(("What drink does Hannah choose?", "Quelle boisson Hannah choisit-elle ?"),
                         [("a", "A bottle of water", "Une bouteille d’eau"), ("b", "Mango juice", "Un jus de mangue"), ("c", "Coffee", "Un café")], "b", "mango juice",
                         ("Correct: Hannah chooses a mango juice; the water is for Brice.", "Bonne réponse : Hannah choisit un jus de mangue ; l’eau est pour Brice."),
                         ("Try again. Read Hannah's last line.", "Réessaie. Lis la dernière réplique d’Hannah."))),
    _activity("reading", "A2", 79, 5, "4–6 min", ("Understand a reason given in a restaurant conversation.", "Comprendre une raison donnée dans une conversation au restaurant."), slug="restaurant-allergy",
              quiz=_quiz(("Why doesn't Grace order the mussels?", "Pourquoi Grace ne commande-t-elle pas les moules ?"),
                         [("a", "She is allergic to shellfish", "Elle est allergique aux fruits de mer"), ("b", "She doesn't like chips", "Elle n’aime pas les frites"), ("c", "They are too expensive", "Elles sont trop chères")], "a", "allergic to shellfish",
                         ("Correct: Grace says she is allergic to shellfish, so she orders the vegetable lasagne.", "Bonne réponse : Grace est allergique aux fruits de mer, alors elle commande les lasagnes aux légumes."),
                         ("Try again. Read what Grace says just before she asks for the lasagne.", "Réessaie. Lis ce que dit Grace juste avant de demander les lasagnes."))),
    _activity("reading", "B2", 213, 6, "5–7 min", ("Follow cause and effect in a conversation about a school's environmental choices.", "Suivre les causes et les effets dans un échange sur les choix écologiques d’une école."), slug="solar-school",
              quiz=_quiz(("What happens to the money the school saves?", "À quoi sert l’argent que l’école économise ?"),
                         [("a", "It pays for a new generator", "Il paie un nouveau générateur"), ("b", "It goes to the library", "Il va à la bibliothèque"), ("c", "It buys trees", "Il sert à acheter des arbres")], "b", "goes to the library",
                         ("Correct: Sènami says the money they save goes to the library.", "Bonne réponse : Sènami dit que l’argent économisé va à la bibliothèque."),
                         ("Try again. Look at Sènami's answer to “And now?”.", "Réessaie. Regarde la réponse de Sènami à « And now? »."))),
    _activity("reading", "C1", 268, 6, "5–8 min", ("Read between the lines: spot what an opinion column leaves out.", "Lire entre les lignes : repérer ce qu’une chronique passe sous silence."), slug="opinion-column",
              quiz=_quiz(("What does Noémie say the columnist never mentions?", "Selon Noémie, qu’est-ce que le chroniqueur ne mentionne jamais ?"),
                         [("a", "That lorries were worse", "Que les camions faisaient pire"), ("b", "That he lives on page 14", "Qu’il habite page 14"), ("c", "That cyclists are noisy", "Que les cyclistes font du bruit")], "a", "lorries were worse",
                         ("Correct: she accepts his point but notes that lorries were worse, which he leaves out.", "Bonne réponse : elle admet son argument mais rappelle que les camions faisaient pire, ce qu’il omet."),
                         ("Try again. Read Noémie's answer to “Fair point, no?”.", "Réessaie. Lis la réponse de Noémie à « Fair point, no? »."))),

    _activity("writing", "A1", 2, 8, "8–10 min", ("Write a short introduction with the verb be and simple personal details.", "Écrire une courte présentation avec le verbe be et des informations personnelles simples."), slug="introduce-yourself",
              brief_en="Introduce yourself", brief_fr="Te présenter",
              task_en="Write 30–50 words to a new pen friend. Say your name, where you are from, where you live, your job or studies and one thing you like.",
              task_fr="Écris 30 à 50 mots à un nouveau correspondant. Donne ton nom, ton pays, ta ville, ton métier ou tes études et une chose que tu aimes.",
              placeholder="Hello! My name is…", min_words=30, max_words=50,
              checks=[("I used I'm / I am correctly.", "J’ai utilisé correctement I'm / I am."), ("I wrote at least four different pieces of information.", "J’ai donné au moins quatre informations différentes."), ("Every sentence starts with a capital letter and ends with a full stop.", "Chaque phrase commence par une majuscule et finit par un point.")]),
    _activity("writing", "B1", 128, 15, "12–15 min", ("Write a clear professional email with a purpose, details and a polite close.", "Écrire un e-mail professionnel clair : objet, détails et formule de politesse."), slug="professional-email",
              brief_en="A professional email", brief_fr="Un e-mail professionnel",
              task_en="Write 80–100 words to a client to confirm a meeting next week. Give the date, time and place, ask them to confirm, and end politely.",
              task_fr="Écris 80 à 100 mots à un client pour confirmer un rendez-vous la semaine prochaine. Donne la date, l’heure et le lieu, demande une confirmation et termine poliment.",
              placeholder="Dear Ms…,", min_words=80, max_words=100,
              checks=[("My first sentence says why I am writing.", "Ma première phrase dit pourquoi j’écris."), ("I gave the date, the time and the place clearly.", "J’ai donné clairement la date, l’heure et le lieu."), ("I used a polite request (Could you…? / I would be grateful if…).", "J’ai fait une demande polie (Could you…? / I would be grateful if…)."), ("I used a suitable greeting and closing.", "J’ai utilisé une salutation et une formule finale adaptées.")]),
    _activity("writing", "B2", 201, 20, "18–25 min", ("Build a structured argumentative paragraph with a thesis, support and a counter-argument.", "Construire un paragraphe argumentatif : thèse, arguments et contre-argument."), slug="argument-paragraph",
              brief_en="An argumentative paragraph", brief_fr="Un paragraphe argumentatif",
              task_en="Write 120–150 words: Should public transport be free? State your position, give two supported arguments, answer one counter-argument and conclude.",
              task_fr="Écris 120 à 150 mots : les transports publics devraient-ils être gratuits ? Donne ta position, deux arguments étayés, réponds à un contre-argument et conclus.",
              placeholder="In my view, …", min_words=120, max_words=150,
              checks=[("My position is clear in the first sentence.", "Ma position est claire dès la première phrase."), ("Each argument has an example or a figure.", "Chaque argument a un exemple ou un chiffre."), ("I answered a counter-argument (Although… / Admittedly…).", "J’ai répondu à un contre-argument (Although… / Admittedly…)."), ("I used formal linkers and no contractions.", "J’ai utilisé des connecteurs soutenus et aucune contraction.")]),
    _activity("writing", "C1", 252, 25, "20–30 min", ("Write a tactful email that handles a sensitive situation with precise, diplomatic language.", "Écrire un e-mail plein de tact pour gérer une situation délicate avec un langage précis et diplomatique."), slug="sensitive-email",
              brief_en="A sensitive email", brief_fr="Un e-mail délicat",
              task_en="Write 150–200 words to a colleague whose part of a shared report arrived late and incomplete. Acknowledge their situation, state the problem and its impact, propose a solution and keep the relationship positive.",
              task_fr="Écris 150 à 200 mots à un collègue dont la partie d’un rapport commun est arrivée en retard et incomplète. Reconnais sa situation, expose le problème et ses effets, propose une solution et préserve une bonne relation.",
              placeholder="Hi…, I hope…", min_words=150, max_words=200,
              checks=[("I described facts, not the person.", "J’ai décrit des faits, pas la personne."), ("I softened the criticism (I wonder whether…, it might help to…).", "J’ai atténué la critique (I wonder whether…, it might help to…)."), ("I proposed a concrete next step with a date.", "J’ai proposé une prochaine étape concrète avec une date."), ("The tone stays warm from the first line to the last.", "Le ton reste chaleureux de la première à la dernière ligne.")]),

    _activity("vocabulary", "A1", 23, 5, "4–6 min", ("Recall family words and use one in a sentence about your own family.", "Retrouver les mots de la famille et en utiliser un dans une phrase sur ta famille."), slug="family-words"),
    _activity("vocabulary", "A2", 83, 6, "5–7 min", ("Recall job vocabulary and describe a job you know.", "Retrouver le vocabulaire des métiers et décrire un métier que tu connais."), slug="work-jobs"),
    _activity("vocabulary", "B2", 209, 7, "6–8 min", ("Recall finance and economics terms and use one precisely.", "Retrouver des termes de finance et d’économie et en employer un avec précision."), slug="finance-terms"),
    _activity("vocabulary", "C1", 270, 8, "6–9 min", ("Recall the vocabulary of actuarial science and risk and use it in context.", "Retrouver le vocabulaire de l’actuariat et du risque et l’employer en contexte."), slug="actuarial-risk"),
]

# The A2 writing pilot keeps its original brief.
for _a in ACTIVITIES:
    if _a["activity_id"] == "writing-a2-041-recent-experience":
        _a.update(brief_en="A short account of a recent experience", brief_fr="Raconter une expérience récente",
                  task_en="Write 50–70 words about something you did recently. Include when it happened, what you did, who was involved and how you felt. Use the past simple accurately.",
                  task_fr="Écris 50 à 70 mots sur une expérience récente. Précise quand elle a eu lieu, ce que tu as fait, avec qui et ce que tu as ressenti. Utilise correctement le past simple.",
                  placeholder="Last weekend, I…", min_words=50, max_words=70,
                  checks=[("My text has a clear beginning, middle and end.", "Mon texte a un début, un développement et une fin clairs."), ("I used past forms consistently.", "J’ai utilisé les formes du passé de manière cohérente."), ("I checked irregular verbs and time expressions.", "J’ai vérifié les verbes irréguliers et les expressions de temps."), ("I used linking words to guide the reader.", "J’ai utilisé des connecteurs pour guider le lecteur.")])


def validate_activities(activities, lessons):
    """Return contract violations for a list of activities and lesson records."""
    errors = []
    seen_ids = set()
    seen_studios = set()
    lessons_by_id = {item.get("n"): item for item in lessons}

    for activity in activities:
        activity_id = activity.get("activity_id", "<missing-id>")
        studio_id = activity.get("studio_id")

        if not activity.get("activity_id") or activity_id in seen_ids:
            errors.append(f"{activity_id}: missing or duplicate activity_id")
        seen_ids.add(activity_id)

        if studio_id not in STUDIO_IDS:
            errors.append(f"{activity_id}: unsupported studio_id {studio_id!r}")
        elif not str(activity_id).startswith(f"{studio_id}-"):
            errors.append(f"{activity_id}: activity_id must use the stable {studio_id}- prefix")
        elif (studio_id, activity.get("level")) in seen_studios:
            errors.append(f"{activity_id}: more than one activity for {studio_id} {activity.get('level')}")
        seen_studios.add((studio_id, activity.get("level")))

        if activity.get("interaction_type") not in SUPPORTED_INTERACTIONS:
            errors.append(f"{activity_id}: unsupported interaction_type")
        if activity.get("completion_rule") != COMPLETION_RULES.get(studio_id):
            errors.append(f"{activity_id}: completion_rule does not match its Studio")
        if activity.get("content_status") not in {"planned", "draft", "needs_review", "published", "blocked"}:
            errors.append(f"{activity_id}: invalid content_status")
        if not activity.get("duration_en") or not activity.get("duration_fr"):
            errors.append(f"{activity_id}: bilingual duration labels are required")
        if activity.get("level") not in {"A1", "A2", "B1", "B2", "C1", "ALL"}:
            errors.append(f"{activity_id}: unsupported CEFR level")
        if activity.get("media_status") not in {"none", "browser_speech_synthesis", "recorded_audio", "licensed_external"}:
            errors.append(f"{activity_id}: invalid media_status")
        requires_quiz = activity.get("interaction_type") in {"listen_quiz_transcript", "dialogue_reading_comprehension"}
        quiz = activity.get("quiz")
        if requires_quiz and not quiz:
            errors.append(f"{activity_id}: this interaction type requires a quiz")
        if quiz:
            for key in ("prompt_en", "prompt_fr", "feedback_en", "feedback_fr", "retry_en", "retry_fr", "evidence"):
                if not quiz.get(key):
                    errors.append(f"{activity_id}: quiz field {key} is required")
            for option in quiz.get("options") or []:
                if not option.get("id") or not option.get("en") or not option.get("fr"):
                    errors.append(f"{activity_id}: every quiz option needs an id and EN/FR labels")
        if not isinstance(activity.get("duration_minutes"), int) or activity["duration_minutes"] < 1:
            errors.append(f"{activity_id}: duration_minutes must be a positive integer")
        if not activity.get("outcome_en") or not activity.get("outcome_fr"):
            errors.append(f"{activity_id}: bilingual learning outcomes are required")

        source_id = activity.get("source_lesson_id")
        if source_id is None:
            if studio_id != "memory" or activity.get("source_collection") != "validated_lesson_vocabulary":
                errors.append(f"{activity_id}: a supported source lesson or source collection is required")
            elif not any(item.get("mots") for item in lessons):
                errors.append(f"{activity_id}: the validated lesson vocabulary collection is empty")
            continue

        lesson = lessons_by_id.get(source_id)
        if lesson is None:
            errors.append(f"{activity_id}: source lesson {source_id} does not exist")
            continue
        if activity.get("level") != lesson.get("niveau"):
            errors.append(
                f"{activity_id}: declared level {activity.get('level')} does not match "
                f"source lesson level {lesson.get('niveau')}"
            )

        dialogue = (lesson.get("dialogue") or {}).get("lignes") or []
        if studio_id in {"listening", "pronunciation", "reading"} and len(dialogue) < 2:
            errors.append(f"{activity_id}: source lesson needs a usable dialogue")
        if studio_id == "pronunciation" and not (lesson.get("prononciation") or []):
            errors.append(f"{activity_id}: source lesson needs pronunciation guidance")
        if studio_id == "vocabulary" and len(lesson.get("mots") or []) < 5:
            errors.append(f"{activity_id}: source lesson needs at least five vocabulary items")
        if studio_id == "writing" and not (lesson.get("exercices") or []):
            errors.append(f"{activity_id}: source lesson needs writing/grammar support")
        if studio_id == "writing":
            for key in ("brief_en", "brief_fr", "task_en", "task_fr", "placeholder", "checks"):
                if not activity.get(key):
                    errors.append(f"{activity_id}: writing field {key} is required")
            if not 0 < activity.get("min_words", 0) < activity.get("max_words", 0):
                errors.append(f"{activity_id}: writing word range is invalid")

        quiz = activity.get("quiz")
        if quiz:
            options = quiz.get("options") or []
            option_ids = [option.get("id") for option in options]
            if not 2 <= len(options) <= 5:
                errors.append(f"{activity_id}: quizzes must have between two and five options")
            if len(option_ids) != len(set(option_ids)) or quiz.get("correct_option_id") not in option_ids:
                errors.append(f"{activity_id}: quiz options or correct_option_id are invalid")
            evidence = str(quiz.get("evidence") or "").casefold()
            transcript = " ".join(str(line[1]) for line in dialogue if len(line) >= 2).casefold()
            if not evidence or evidence not in transcript:
                errors.append(f"{activity_id}: quiz evidence is not present in the source dialogue")
            correct_option = next((option for option in options if option.get("id") == quiz.get("correct_option_id")), None)
            if correct_option and evidence and evidence not in str(correct_option.get("en", "")).casefold():
                errors.append(f"{activity_id}: the correct option does not contain the declared evidence")

    expected = {(studio, level) for studio in STUDIO_IDS if studio != "memory" for level in LEVELS} | {("memory", "ALL")}
    errors.extend(f"missing activity for {studio} {level}" for studio, level in sorted(expected - seen_studios))
    return errors
