"""Two-attempt role-play used by every Speak unit (JG, 2026-12-31).

Attempt 1 is free and shows what is missing; attempt 2 replays the same scene with the unit's rules and one
surprise question, so the learner practises coming back to the subject. The unit page only carries the
situation and its level: tools/extra.js builds the checklist, and the texts below exist once per page.
"""

# level -> off-script questions the partner may ask (they must fit any situation) and sentences to steer back
SURPRISES = {
    "A1": ["What do you do at the weekend?", "Do you have any brothers or sisters?", "What is your favourite food?",
           "Are you tired today?", "Where do you live?", "Do you like your town?"],
    "A2": ["Did you sleep well last night?", "What are you doing this weekend?", "Have you ever been to London?",
           "What did you have for lunch yesterday?", "Why are you learning English?", "Do you know a good restaurant near here?"],
    "B1": ["Sorry, could you explain that in a different way?", "How long have you been learning English?",
           "What would you do if you had a free week?", "Is everything all right? You look busy.",
           "Haven't we met before?", "What's the best advice you've ever been given?"],
    "B2": ["Hold on. Isn't that the opposite of what you said earlier?", "Between you and me, do you actually enjoy this?",
           "What if it doesn't work out?", "Can you give me a concrete example?",
           "What would your best friend say about that?", "Could you sum that up in one sentence?"],
    "C1": ["With respect, aren't you oversimplifying things?", "Suppose you're wrong. What then?",
           "How would you put that to someone who knows nothing about it?", "Is that your own view, or what people expect you to say?",
           "If you had to argue the other side, what would you say?", "What is it you're not telling me?"],
}
RETURNS = {
    "A1": ["Good question! And you?", "OK. Now, about today…"],
    "A2": ["Good question! Anyway, …", "So, where were we?"],
    "B1": ["Anyway, as I was saying, …", "Can we talk about that later? I wanted to ask you…"],
    "B2": ["That's a good point, but let me come back to…", "We're getting off the subject. The main thing is…"],
    "C1": ["I'd happily get into that, but to return to my point, …", "Let's park that for a moment and go back to…"],
}
# sentences that win a few seconds or ask again, instead of repeating words or giving up
BUY_TIME = {
    "A1": ["Let me think…", "Sorry, can you repeat that, please?"],
    "A2": ["Let me think for a second.", "Sorry, I didn't catch the end. Could you say that again?"],
    "B1": ["How can I put it?", "What I mean is…", "Sorry, do you mean that…?"],
    "B2": ["That's a fair question. Let me think for a second.", "Let me put it another way."],
    "C1": ["That's a tricky one. Let me take a step back.", "If I've understood you correctly, you're asking whether…"],
}
