# pydantic models for API request/response validation

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Optional


class JournalCreate(BaseModel):
    # data needed to create a journal entry
    text: str = Field(..., min_length=1, description="The journal entry text")


class JournalResponse(BaseModel):
    # what gets returned after creating/fetching an entry
    id: int
    text: str
    created_at: datetime
    emotion_label: str
    emotion_score: float
    tags: List[str]

    class Config:
        from_attributes = True


class StatsSummary(BaseModel):
    # statistics summary response
    total_entries: int
    emotion_counts: Dict[str, int]
    most_common_emotion: Optional[str]
    most_common_tags: List[str]

