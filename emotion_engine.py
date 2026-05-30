import random

# Maps emotion labels to one of 8 clusters
EMOTION_TO_CLUSTER = {
    "joy": "positive", "excitement": "positive", "love": "positive",
    "admiration": "positive", "gratitude": "positive", "pride": "positive",
    "optimism": "positive", "amusement": "positive", "relief": "positive",

    "sadness": "sad", "grief": "sad", "disappointment": "sad",
    "remorse": "sad", "melancholy": "sad",

    "anxiety": "anxious", "nervousness": "anxious", "fear": "anxious",
    "worry": "anxious", "stress": "anxious", "apprehension": "anxious",

    "anger": "angry", "annoyance": "angry", "frustration": "angry",
    "disgust": "angry", "contempt": "angry",

    "confusion": "confused", "curiosity": "confused", "surprise": "confused",

    "neutral": "neutral", "realization": "neutral", "approval": "neutral",

    "guilt": "guilty", "shame": "guilty", "embarrassment": "guilty",
    "remorse": "guilty",

    "loneliness": "lonely", "isolation": "lonely", "disconnected": "lonely",
}

RESPONSE_TEMPLATES = {
    "positive": [
        "That's really good to hear. It sounds like things are going well for you right now. What's been making you feel this way?",
        "I'm glad you're feeling good. Moments like this are worth noticing. What's been going on?",
        "That sounds like a positive place to be. Tell me more about what's been happening.",
        "It's great that you're feeling this way. What do you think has contributed to that?",
        "Good to hear that. Holding onto moments like this can be helpful when things get harder.",
    ],
    "sad": [
        "I hear you. That sounds really heavy, and it makes sense that you'd be feeling this way. Do you want to talk about what happened?",
        "I'm sorry you're going through this. Sadness can feel really exhausting. What's been on your mind?",
        "That sounds really painful. You don't have to carry it alone. What's been happening?",
        "It sounds like you're having a tough time. I'm here to listen, no judgment. What's going on?",
        "I'm sorry. Sometimes things just hurt, and that's okay. Can you tell me more about what you're feeling?",
    ],
    "anxious": [
        "Anxiety can be really overwhelming, especially when it starts affecting sleep or focus. You're not alone in this. What's been worrying you?",
        "That sounds stressful. When anxiety builds up it can feel like everything is too much at once. What's been on your mind?",
        "I hear you. That kind of worry is exhausting. What's been making you feel this way?",
        "It sounds like your mind is working overtime right now. Let's slow down a bit. What's the main thing that's been worrying you?",
        "Feeling anxious is really hard to sit with. What's been triggering it for you?",
    ],
    "angry": [
        "That sounds really frustrating. It makes sense that you'd feel this way. What happened?",
        "I hear that you're angry. Sometimes things just push us to our limit. What's going on?",
        "That sounds like it was genuinely unfair or upsetting. Can you tell me more about what happened?",
        "Anger usually means something important to us was crossed. What was it for you?",
        "I get it. Some things just make you furious, and that's valid. What's been going on?",
    ],
    "confused": [
        "It sounds like you're trying to figure something out. Sometimes just talking through it helps. What's going on?",
        "Confusion can be really unsettling. What's the main thing you're trying to work out?",
        "That's okay. Not everything makes sense right away. What's been happening?",
        "It sounds like you're in the middle of something complicated. I'm happy to help you think it through.",
        "Sometimes things are just genuinely confusing. What's been on your mind?",
    ],
    "neutral": [
        "Thanks for sharing. How are you doing overall?",
        "I'm here and listening. What's been on your mind lately?",
        "Okay, tell me more. What's been going on for you?",
        "Got it. Is there something specific you wanted to talk about?",
        "I'm here. What would you like to talk about today?",
    ],
    "guilty": [
        "It sounds like you're being really hard on yourself. What happened?",
        "Guilt is a tough feeling to sit with. Do you want to talk through what's been making you feel this way?",
        "I hear that you're carrying some guilt. Sometimes talking about it helps. What's going on?",
        "It sounds like something happened that you're still processing. What was it?",
        "That sounds really heavy. You don't have to judge yourself alone. What happened?",
    ],
    "lonely": [
        "Loneliness can be really painful, even when you're around people. What's been going on?",
        "I hear that. Feeling disconnected is one of the harder things to sit with. What's been happening?",
        "You reached out, and that took something. I'm glad you did. What's been going on?",
        "That sounds really isolating. Do you want to talk about what's been making you feel this way?",
        "Feeling alone is genuinely hard. What's been happening for you lately?",
    ],
}

COPING_STRATEGIES = {
    "anxious": [
        {"id": "grounding_54321", "title": "5-4-3-2-1 Grounding", "description": "Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste. Brings you back to the present.", "duration_mins": 3},
        {"id": "box_breathing", "title": "Box Breathing", "description": "Breathe in for 4 counts, hold for 4, out for 4, hold for 4. Repeat 4 times.", "duration_mins": 2},
        {"id": "worry_journal", "title": "Write it down", "description": "Write down exactly what you're worried about, then write one thing you can actually do about it.", "duration_mins": 5},
    ],
    "sad": [
        {"id": "self_compassion", "title": "Self-compassion check", "description": "Ask yourself: what would I say to a friend going through this? Then say that to yourself.", "duration_mins": 3},
        {"id": "small_action", "title": "One small thing", "description": "When sadness makes everything feel impossible, just do one tiny thing. Make tea. Open a window. It counts.", "duration_mins": 5},
        {"id": "reach_out", "title": "Reach out to someone", "description": "Text or call one person you trust, even just to say hi. Connection helps.", "duration_mins": 5},
    ],
    "angry": [
        {"id": "physical_release", "title": "Move your body", "description": "Walk fast, do 20 jumping jacks, or just shake out your hands. Physical movement helps discharge anger.", "duration_mins": 5},
        {"id": "cool_down_write", "title": "Write it out (unsent)", "description": "Write everything you want to say with zero filter. Don't send it. Just get it out.", "duration_mins": 5},
        {"id": "reframe", "title": "Ask one question", "description": "Ask yourself: will this matter in a week? In a year? Not to dismiss it, but to get some perspective.", "duration_mins": 2},
    ],
    "guilty": [
        {"id": "make_amends", "title": "Think about making amends", "description": "If you genuinely did something wrong, think about one concrete thing you could do to repair it.", "duration_mins": 5},
        {"id": "self_forgiveness", "title": "Distinguish mistake from identity", "description": "You did something you regret. That doesn't make you a bad person. What can you learn from it?", "duration_mins": 3},
    ],
    "lonely": [
        {"id": "connection_small", "title": "One small connection", "description": "Message someone you haven't talked to in a while. It doesn't have to be deep.", "duration_mins": 2},
        {"id": "community", "title": "Find a space", "description": "Online or offline, find a group around something you care about. Discord communities, Reddit threads, local clubs.", "duration_mins": 10},
    ],
    "confused": [
        {"id": "brain_dump", "title": "Brain dump", "description": "Write everything in your head down on paper without organizing it. Then look at it and see what stands out.", "duration_mins": 5},
        {"id": "talk_through", "title": "Talk it out", "description": "Explain the situation to someone else, or even just out loud to yourself. Saying it aloud often clarifies things.", "duration_mins": 5},
    ],
    "positive": [
        {"id": "savour", "title": "Savour this moment", "description": "Take 2 minutes to consciously appreciate what's going well. Write it down so you can look back at it later.", "duration_mins": 2},
    ],
    "neutral": [
        {"id": "check_in", "title": "Body scan check-in", "description": "Close your eyes, take 3 slow breaths, and notice how your body feels. Any tension? Any lightness?", "duration_mins": 3},
    ],
}

# Crisis keywords - anything matching these gets intercepted
CRISIS_KEYWORDS = [
    "kill myself", "end my life", "want to die", "suicide", "suicidal",
    "don't want to be here", "don't want to live", "hurt myself", "self harm",
    "cutting myself", "no reason to live", "better off dead", "end it all",
    "can't go on", "not worth living", "ending it", "take my life",
    "overdose", "hang myself", "jump off", "slit my wrist",
]

CRISIS_RESPONSE = """I hear you, and I'm really glad you reached out right now.

What you're feeling matters, and you don't have to face this alone.

Please contact one of these right now:

**iCall India**: 9152987821 (Mon-Sat, 8am-10pm)
**Vandrevala Foundation**: 1860-2662-345 (24/7, free)
**Emergency**: 112

If you're in immediate danger, please call 112 or go to your nearest hospital emergency room.

I'm here if you want to keep talking, but please reach out to one of these first."""

CRISIS_RESOURCES = [
    {"name": "iCall India", "number": "9152987821", "hours": "Mon-Sat 8am-10pm"},
    {"name": "Vandrevala Foundation", "number": "1860-2662-345", "hours": "24/7, free"},
    {"name": "Emergency Services", "number": "112", "hours": "24/7"},
]


def detect_crisis(text: str) -> bool:
    text_lower = text.lower()
    return any(kw in text_lower for kw in CRISIS_KEYWORDS)


def classify_emotion(text: str) -> dict:
    """
    Lightweight rule-based emotion classifier.
    In production this would be replaced by distilroberta-base on GoEmotions.
    Returns the same schema the ML model would return.
    """
    text_lower = text.lower()

    rules = [
        (["anxious", "anxiety", "worried", "worry", "stress", "stressed", "nervous",
          "panic", "scared", "afraid", "fear", "terrified", "overwhelmed", "can't sleep",
          "cannot sleep", "exam", "test", "interview", "deadline"], "anxious", "nervousness"),
        (["sad", "upset", "cry", "crying", "tears", "depressed", "depression", "hopeless",
          "empty", "numb", "heartbroken", "grief", "lost", "miss", "missing", "alone",
          "lonely", "isolated", "worthless", "no point"], "sad", "sadness"),
        (["angry", "anger", "furious", "rage", "mad", "hate", "annoyed", "frustrated",
          "unfair", "ridiculous", "stupid", "idiot", "disgusting"], "angry", "anger"),
        (["happy", "good", "great", "amazing", "excited", "love", "wonderful", "fantastic",
          "joy", "joyful", "proud", "grateful", "thankful", "blessed"], "positive", "joy"),
        (["guilty", "guilt", "ashamed", "shame", "embarrassed", "regret", "sorry",
          "my fault", "blame myself"], "guilty", "remorse"),
        (["confused", "don't understand", "not sure", "lost", "complicated", "mess",
          "what do i do", "help me understand"], "confused", "confusion"),
        (["lonely", "no one", "nobody", "by myself", "on my own", "disconnected",
          "no friends"], "lonely", "loneliness"),
    ]

    for keywords, cluster, emotion in rules:
        if any(kw in text_lower for kw in keywords):
            confidence = round(random.uniform(0.72, 0.94), 3)
            return {
                "primary_emotion": emotion,
                "emotion_cluster": cluster,
                "confidence": confidence,
            }

    return {
        "primary_emotion": "neutral",
        "emotion_cluster": "neutral",
        "confidence": round(random.uniform(0.55, 0.75), 3),
    }


def get_response(emotion_cluster: str, username: str = None) -> str:
    templates = RESPONSE_TEMPLATES.get(emotion_cluster, RESPONSE_TEMPLATES["neutral"])
    return random.choice(templates)


def get_coping_strategies(emotion_cluster: str) -> list:
    strategies = COPING_STRATEGIES.get(emotion_cluster, COPING_STRATEGIES["neutral"])
    return strategies[:2]
