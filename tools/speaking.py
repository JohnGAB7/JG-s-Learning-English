"""Structured catalogue for Speak English in Real Life.

The six original collections and 24 topics remain the foundation. New topics use
stable IDs; every level has an explicit editorial status. Only authored units
are rendered as available.
"""
import re
import unicodedata

from espaces import THEMES

LEVELS = ("A1", "A2", "B1", "B2", "C1")
ZERO_ENTRY = {
    "id": "start-from-zero",
    "title": "Start from zero",
    "description": "A calm first step for learners who cannot yet say anything in English.",
    "status": "published",
    "level": "pre-A1",
    "outcomes": ["Say hello", "Say your name", "Use yes, no and thank you", "Ask someone to repeat slowly"],
}

def slugify(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value)).strip("-")

# Additions are grouped into the existing six universes. Similar topics are
# merged into the existing topic rather than creating near-duplicates.
ADDITIONS = {
    0: [
        ("childhood-memories", "Childhood memories", "Describe childhood routines, places, people and memorable moments.", "Grow up · Used to · Remind me of"),
        ("immigration-experiences", "Moving abroad & immigration", "Explain why people move, describe settling in and share cross-cultural experiences.", "Move abroad · Settle in · Belong · Adapt"),
        ("neighbourhood", "Talking about your neighbourhood", "Describe local places, services, atmosphere and what makes an area pleasant.", "Within walking distance · Local amenities · Lively · Quiet"),
    ],
    1: [
        ("movies-tv", "Movies and TV", "Discuss genres, plots, characters, reviews and recommendations.", "Plot · Cast · Episode · Worth watching"),
        ("books", "Books and reading", "Describe books, reading habits, favourite authors and recommendations.", "Page-turner · Chapter · Fiction · Engaging"),
        ("outdoor-adventures", "Outdoor adventures", "Plan a walk or trip, describe landscapes and talk about an unexpected challenge.", "Trail · Hike · Viewpoint · Get lost"),
        ("sports-photography", "Sports and photography", "Talk about sport, taking photographs and capturing a decisive moment.", "Capture · Frame · Action shot · Competition"),
    ],
    2: [
        ("meetings-teamwork", "Meetings and teamwork", "Contribute to a meeting, clarify responsibilities and agree on next steps.", "Agenda · Follow up · Deadline · Take ownership"),
        ("collaborating-event", "Organising an event together", "Suggest ideas, divide tasks, compare options and coordinate an event.", "Venue · Budget · Arrange · Run through"),
        ("productivity-hacks", "Productivity and time management", "Explain routines, prioritise tasks and evaluate ways of working.", "Prioritise · Focus time · Get things done · Procrastinate"),
        ("goals-achievements", "Goals and achievements", "Set goals, describe progress, explain setbacks and celebrate results.", "Milestone · Achieve · Setback · Make progress"),
    ],
    3: [
        ("managing-stress", "Managing stress", "Describe pressure, explain what helps and discuss healthy ways to respond.", "Under pressure · Cope with · Take a break · Overwhelmed"),
        ("social-media", "Social media and digital life", "Discuss online habits, digital communication, privacy and influence.", "Feed · Scroll · Privacy settings · Misinformation"),
        ("relationships-boundaries", "Relationships and boundaries", "Express expectations, negotiate boundaries and handle sensitive conversations.", "Respect · Boundary · Misunderstanding · Bring up"),
    ],
    4: [
        ("online-shopping", "Online shopping", "Compare products, check delivery details, return an item and request a refund.", "Delivery slot · In stock · Return policy · Refund"),
        ("commuting-transport", "Commuting and transport", "Describe a commute, compare transport options and explain disruptions.", "Commute · Rush hour · Transfer · Service disruption"),
        ("dining-out", "Dining out", "Choose a restaurant, order politely, explain dietary needs and ask for the bill.", "Could I have…? · Still or sparkling · Side dish · The bill"),
        ("making-plans", "Making plans and organising activities", "Suggest an activity, check availability and agree on a practical plan.", "Are you free…? · How about…? · Works for me · Reschedule"),
    ],
    5: [
        ("news-discussion", "Discussing the news", "Summarise a story, distinguish fact from opinion and discuss its implications.", "According to · Reportedly · Evidence · Point of view"),
        ("future", "The future and possible scenarios", "Talk about predictions, intentions, uncertainty and possible changes.", "Likely to · In the long run · Scenario · Tend to"),
    ],
}

# Fully authored pilot units. Other topic/level combinations remain planned
# until the dialogue, tasks and answer guidance have actually been written.
PILOT_UNITS = {
    ("daily-routine", "A1"): {
        "status": "published",
        "scenario": "You meet a new classmate and explain a normal weekday.",
        "outcomes": ["Say when you get up", "Describe three daily actions", "Ask a simple question about another person's routine"],
        "dialogue": [
            ["Mia", "What time do you get up?"],
            ["Alex", "I get up at seven. I have breakfast at half past seven."],
            ["Mia", "Do you go to work by bus?"],
            ["Alex", "Yes, I do. I leave home at eight."],
        ],
        "expressions": ["I usually get up at…", "I have breakfast at…", "I leave home at…", "How about you?"],
        "vocabulary": [
            ["get up", "I get up at seven.", "leave your bed"],
            ["get dressed", "I get dressed after breakfast.", "put your clothes on"],
            ["have breakfast", "I have breakfast at home.", "eat the first meal of the day"],
            ["leave home", "I leave home at eight.", "go out of your home"],
            ["usually", "I usually walk to work.", "in most situations"],
        ],
        "grammar": "Present simple: I/you/we/they + base verb. Use do/does to ask questions: What time do you get up?",
        "pronunciation": "Stress the important time words: I get UP at SEVen. Keep get up connected when you speak naturally.",
        "questions": ["What time do you get up?", "What do you do before work or school?", "How do you travel there?"],
        "roleplay": "Student A asks about a weekday. Student B answers with three true details, then asks the same questions.",
        "writing": "Write four short sentences about your morning.",
        "self_check": ["I can say what time I get up.", "I can describe three actions.", "I can ask about another person's routine."],
    },
    ("dining-out", "A2"): {
        "status": "published",
        "scenario": "You are at a restaurant. You order a meal, ask about a dish and request the bill.",
        "outcomes": ["Ask for a table and a menu", "Order food politely", "Ask for information and the bill"],
        "dialogue": [
            ["Server", "Good evening. Do you have a reservation?"],
            ["Guest", "No, we don't. Do you have a table for two?"],
            ["Server", "Certainly. Here are your menus. Would you like something to drink?"],
            ["Guest", "Still water, please. What do you recommend?"],
            ["Server", "The grilled salmon is very popular."],
            ["Guest", "That sounds lovely. I'll have that, please. Could we have the bill when you're ready?"],
        ],
        "expressions": ["Do you have a table for two?", "Could I see the menu, please?", "What do you recommend?", "I'll have…", "Could we have the bill, please?"],
        "vocabulary": [
            ["menu", "Could I see the menu, please?", "the list of food and drinks"],
            ["starter", "I'll have soup for a starter.", "the first small course"],
            ["main course", "The fish is my main course.", "the principal dish"],
            ["recommend", "What would you recommend?", "suggest something as a good choice"],
            ["bill", "Could we have the bill, please?", "the amount you need to pay"],
        ],
        "grammar": "Use would like / could for polite requests. Use I'll have… when choosing from a menu.",
        "pronunciation": "In polite requests, keep the tone friendly and let please fall gently at the end. Link could you and could we smoothly.",
        "questions": ["What do you usually order at a restaurant?", "Do you prefer eating in or taking food away?", "What would you recommend to a visitor?"],
        "roleplay": "Take turns being the server and the guest. Order a main course, ask one question and request the bill.",
        "writing": "Write a short online review of a restaurant you know.",
        "self_check": ["I can order politely.", "I can ask about a dish.", "I can request the bill."],
    },
}

def build_catalogue():
    categories = []
    topics = []
    for index, (name, description, source_topics) in enumerate(THEMES):
        category_id = f"universe-{index + 1:02d}"
        category = {"id": category_id, "slug": slugify(name), "title": name, "description": description, "order": index + 1}
        categories.append(category)
        seen = set()
        for tag, title, desc, keywords in source_topics:
            topic_id = slugify(title)
            if topic_id in seen:
                continue
            seen.add(topic_id)
            topics.append({
                "id": topic_id, "slug": topic_id, "category_id": category_id,
                "tag": tag, "title": title, "description": desc,
                "keywords": [x.strip() for x in keywords.split("·")],
                "levels": {level: {"status": "planned"} for level in LEVELS},
            })
        for topic_id, title, desc, keywords in ADDITIONS.get(index, []):
            if topic_id in seen:
                continue
            seen.add(topic_id)
            topics.append({
                "id": topic_id, "slug": topic_id, "category_id": category_id,
                "tag": "Real-life conversation", "title": title, "description": desc,
                "keywords": [x.strip() for x in keywords.split("·")],
                "levels": {level: {"status": "planned"} for level in LEVELS},
            })
    for topic in topics:
        for level in LEVELS:
            unit = PILOT_UNITS.get((topic["id"], level))
            if unit:
                topic["levels"][level] = unit
    return {"version": 1, "levels": list(LEVELS), "entry_point": ZERO_ENTRY, "categories": categories, "topics": topics}

CATALOGUE = build_catalogue()

def validate_catalogue():
    category_ids = {c["id"] for c in CATALOGUE["categories"]}
    topic_ids = set()
    for topic in CATALOGUE["topics"]:
        assert topic["id"] not in topic_ids, f"Duplicate speaking topic: {topic['id']}"
        topic_ids.add(topic["id"])
        assert topic["category_id"] in category_ids, f"Unknown category for {topic['id']}"
        assert set(topic["levels"]) == set(LEVELS), f"Missing CEFR level for {topic['id']}"
        for level, unit in topic["levels"].items():
            assert unit["status"] in {"planned", "draft", "needs_review", "reviewed", "published"}
            if unit["status"] == "published":
                required = {"scenario", "outcomes", "dialogue", "expressions", "vocabulary", "grammar", "pronunciation", "questions", "roleplay", "writing", "self_check"}
                assert required.issubset(unit), f"Incomplete published unit: {topic['id']} / {level}"
                assert unit["dialogue"] and unit["vocabulary"] and unit["questions"]
    return True
