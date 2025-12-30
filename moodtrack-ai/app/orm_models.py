# SQLAlchemy database models

from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from .db import Base


class JournalEntry(Base):
    # represents a journal entry in the database
    __tablename__ = "journal_entries"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    emotion_label = Column(String, nullable=False)
    emotion_score = Column(Float, nullable=False)
    tags = Column(String, nullable=True)

