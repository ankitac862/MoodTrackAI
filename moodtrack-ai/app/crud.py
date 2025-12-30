# database operations for journal entries

import os
from sqlalchemy.orm import Session
from typing import List
from .orm_models import JournalEntry
from .models import JournalCreate
from .emotion_analyzer import detect_emotion_rule_based, extract_tags
from .hf_emotion_analyzer import detect_emotion_hf

# you can set AI_MODE env variable to switch between modes
aiMode = os.getenv("AI_MODE", "rule_based").lower()

if aiMode not in ["rule_based", "huggingface"]:
    print(f"WARNING: invalid AI_MODE '{aiMode}', using rule_based")
    aiMode = "rule_based"

print(f"✓ AI Mode: {aiMode}")


def create_journal_entry(db: Session, entryData: JournalCreate, requestedMode: str = None) -> JournalEntry:
    # creates a new journal entry with emotion analysis
    userText = entryData.text
    
    # figure out which AI mode to use
    selectedMode = aiMode
    
    if requestedMode is not None:
        modeNormalized = requestedMode.lower().strip()
        if modeNormalized in ["rule_based", "huggingface"]:
            selectedMode = modeNormalized
        else:
            print(f"WARNING: invalid mode '{requestedMode}', using {aiMode}")
    
    # detect emotion
    if selectedMode == "huggingface":
        try:
            emotionLabel, emotionScore = detect_emotion_hf(userText)
        except Exception as e:
            print(f"WARNING: HF failed: {e}")
            print("using rule-based instead")
            emotionLabel, emotionScore = detect_emotion_rule_based(userText)
    else:
        emotionLabel, emotionScore = detect_emotion_rule_based(userText)
    
    # extract tags
    tagsList = extract_tags(userText)
    tagsString = ",".join(tagsList) if tagsList else None
    
    # save to database
    dbEntry = JournalEntry(
        text=userText,
        emotion_label=emotionLabel,
        emotion_score=emotionScore,
        tags=tagsString
    )
    
    db.add(dbEntry)
    db.commit()
    db.refresh(dbEntry)
    
    return dbEntry


def get_latest_entries(db: Session, limit: int = 20) -> List[JournalEntry]:
    # gets recent entries, newest first
    return db.query(JournalEntry)\
             .order_by(JournalEntry.created_at.desc())\
             .limit(limit)\
             .all()


def get_all_entries(db: Session) -> List[JournalEntry]:
    # gets all entries from db
    return db.query(JournalEntry).all()

