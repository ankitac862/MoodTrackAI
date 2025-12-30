# Simple rule-based emotion detector
# Just matches keywords to figure out the mood

from typing import Tuple, List

# I collected these emotion keywords from common expressions
emotionKeywords = {
    "joy": [
        "happy", "excited", "great", "wonderful", "amazing", "love", "perfect",
        "fantastic", "excellent", "delighted", "cheerful", "glad", "joyful",
        "thrilled", "blessed", "grateful", "awesome", "brilliant", "fabulous"
    ],
    "sadness": [
        "sad", "depressed", "unhappy", "miserable", "lonely", "hurt", "crying",
        "tears", "disappointed", "hopeless", "down", "blue", "grief", "sorrow",
        "melancholy", "heartbroken", "upset", "gloomy", "devastated"
    ],
    "anger": [
        "angry", "mad", "furious", "annoyed", "irritated", "frustrated", "hate",
        "rage", "outraged", "pissed", "enraged", "livid", "bitter", "hostile",
        "resentful", "agitated", "infuriated", "aggravated"
    ],
    "stress": [
        "stressed", "anxious", "worried", "nervous", "overwhelmed", "pressure",
        "tense", "panic", "frantic", "exhausted", "tired", "burnout", "hectic",
        "overworked", "deadline", "rush", "chaos", "frazzled", "strain"
    ],
    "fear": [
        "afraid", "scared", "fearful", "terrified", "anxious", "worried",
        "frightened", "panic", "dread", "horror", "nervous", "uneasy",
        "alarmed", "threatened", "paranoid", "phobia", "intimidated"
    ],
    "neutral": []
}

# tag keywords for categorizing entries
tagKeywords = {
    "work": [
        "work", "job", "office", "boss", "colleague", "meeting", "project",
        "deadline", "career", "business", "professional", "client", "task"
    ],
    "family": [
        "family", "mom", "dad", "parent", "child", "son", "daughter", "brother",
        "sister", "husband", "wife", "spouse", "kids", "grandparent", "relative"
    ],
    "health": [
        "health", "sick", "doctor", "hospital", "pain", "injury", "medicine",
        "exercise", "fitness", "diet", "sleep", "tired", "energy", "wellness"
    ],
    "study": [
        "study", "school", "college", "university", "exam", "test", "homework",
        "assignment", "class", "lecture", "student", "learning", "course", "grade"
    ],
    "social": [
        "friend", "party", "social", "date", "relationship", "meet", "hang out",
        "gathering", "event", "celebration", "wedding", "birthday", "dinner"
    ]
}


def detect_emotion_rule_based(text: str) -> Tuple[str, float]:
    # basically just counts how many emotion words appear in the text
    textLower = text.lower()
    
    emotionScores = {}
    
    for emotion, keywords in emotionKeywords.items():
        if emotion == "neutral":
            continue
            
        matchCount = sum(1 for keyword in keywords if keyword in textLower)
        emotionScores[emotion] = matchCount
    
    if not emotionScores or max(emotionScores.values()) == 0:
        return ("neutral", 0.5)
    
    detectedEmotion = max(emotionScores, key=emotionScores.get)
    matchCount = emotionScores[detectedEmotion]
    
    # more matches = higher confidence
    confidence = min(0.5 + (matchCount * 0.1), 1.0)
    
    return (detectedEmotion, round(confidence, 2))


def extract_tags(text: str) -> List[str]:
    # looks for category keywords to tag the entry
    textLower = text.lower()
    matchedTags = []
    
    for tag, keywords in tagKeywords.items():
        if any(keyword in textLower for keyword in keywords):
            matchedTags.append(tag)
    
    return matchedTags

