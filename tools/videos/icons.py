"""Keyword -> illustration (Noto Color Emoji, SIL OFL 1.1) for video scenes.

A picture next to a word or an example sentence gives the brain a second channel (dual coding).
Only concrete, unambiguous meanings get an icon; when nothing matches, the scene has no icon.
"""
from __future__ import annotations

import re

ICONS = {
    # people, jobs, studies
    "student": "🎓", "students": "🎓", "teacher": "🧑‍🏫", "nurse": "🩺", "doctor": "🩺", "engineer": "👷",
    "developer": "💻", "accountant": "🧮", "chef": "🧑‍🍳", "cook": "🧑‍🍳", "driver": "🚗", "brother": "👦",
    "sister": "👧", "mother": "👩", "father": "👨", "parents": "👪", "family": "👪", "friends": "🤝",
    "friend": "🤝", "baby": "👶", "children": "🧒", "course": "📚", "class": "📚", "school": "🏫",
    "university": "🏛️", "office": "🏢", "work": "💼", "job": "💼", "meeting": "👥", "team": "👥",
    "client": "🤝", "boss": "👔", "manager": "👔", "interview": "🗣️",
    # feelings and states
    "happy": "😊", "sad": "😢", "tired": "😴", "sleepy": "😴", "hungry": "🍽️", "thirsty": "🥤",
    "cold": "🥶", "hot": "🥵", "afraid": "😨", "scared": "😨", "angry": "😠", "busy": "📅",
    "ready": "✅", "late": "⏰", "early": "🌅", "sick": "🤒", "ill": "🤒", "bored": "🥱", "surprised": "😮",
    "nervous": "😬", "excited": "🤩", "right": "✅", "wrong": "❌", "important": "❗",
    # places
    "home": "🏠", "house": "🏠", "room": "🛋️", "kitchen": "🍳", "city": "🏙️", "town": "🏘️",
    "beach": "🏖️", "park": "🌳", "station": "🚉", "airport": "✈️", "hotel": "🏨", "restaurant": "🍽️",
    "shop": "🛍️", "supermarket": "🛒", "market": "🛒", "hospital": "🏥", "bank": "🏦", "library": "📚",
    "here": "📍", "far": "🗺️", "near": "📍", "yaoundé": "📍", "douala": "📍", "brussels": "📍",
    "paris": "📍", "london": "📍", "lyon": "📍",
    # time and weather
    "o'clock": "🕘", "time": "🕘", "morning": "🌅", "evening": "🌆", "night": "🌙", "tonight": "🌙",
    "today": "📅", "tomorrow": "📅", "yesterday": "📅", "weekend": "📅", "week": "📅", "year": "📅",
    "sunny": "☀️", "rain": "🌧️", "raining": "🌧️", "snow": "❄️", "windy": "💨", "weather": "⛅",
    # things and actions
    "eat": "🍽️", "food": "🍽️", "breakfast": "🥐", "lunch": "🥗", "dinner": "🍲", "coffee": "☕",
    "tea": "🍵", "water": "💧", "car": "🚗", "bus": "🚌", "train": "🚆", "plane": "✈️", "bike": "🚲",
    "phone": "📱", "call": "📞", "email": "📧", "message": "💬", "computer": "💻", "book": "📖",
    "read": "📖", "write": "✍️", "music": "🎵", "sport": "⚽", "football": "⚽", "money": "💶",
    "price": "🏷️", "cost": "💶", "euros": "💶", "budget": "💶", "project": "📊", "report": "📄",
    "small": "🔹", "big": "🔷", "new": "✨", "french": "🇫🇷", "english": "🇬🇧", "cameroon": "🇨🇲",
    "belgium": "🇧🇪", "canada": "🇨🇦", "name": "🏷️", "age": "🎂", "birthday": "🎂", "years": "🎂",
    "door": "🚪", "window": "🪟", "shoes": "👟", "dress": "👗", "doctor's": "🩺",
}


def icon_for(*texts: str) -> str | None:
    """First concrete keyword found, in reading order (the head word first)."""
    for text in texts:
        for w in re.findall(r"[A-Za-zÀ-ÿ']+", str(text).lower()):
            w = w.strip("'")
            if w in ICONS:
                return ICONS[w]
            if w.endswith("s") and w[:-1] in ICONS:
                return ICONS[w[:-1]]
    return None
