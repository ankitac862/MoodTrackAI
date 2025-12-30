# main FastAPI app - handles all the API endpoints

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
from collections import Counter

from .db import engine, get_db, Base
from .models import JournalCreate, JournalResponse, StatsSummary
from .crud import create_journal_entry, get_latest_entries, get_all_entries, aiMode

# setup database tables
Base.metadata.create_all(bind=engine)

# initialize the app
app = FastAPI(
    title="MoodTrack AI",
    description="Emotion Detection Journal - Analyze your mood from journal entries",
    version="1.0.0"
)

# setup static files and templates for the web UI
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/")
def rootEndpoint():
    # welcome message with basic info
    return {
        "message": "Welcome to MoodTrack AI - Emotion Detection Journal",
        "version": "1.0.0",
        "ai_mode": aiMode,
        "endpoints": {
            "GET /ui": "Interactive web interface",
            "POST /api/journal": "Create a new journal entry",
            "GET /api/journal": "Get recent journal entries",
            "GET /api/stats/summary": "Get statistics summary",
            "GET /health": "Health check"
        }
    }


@app.get("/ui")
def getUI(request: Request):
    # serves the web interface
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/journal", response_model=JournalResponse)
def createJournal(
    entry: JournalCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    # creates a new journal entry with emotion analysis
    # you can override AI mode with X-AI-Mode header
    try:
        modeOverride = request.headers.get("X-AI-Mode", None)
        
        dbEntry = create_journal_entry(db, entry, requestedMode=modeOverride)
        
        tagsList = dbEntry.tags.split(",") if dbEntry.tags else []
        
        return JournalResponse(
            id=dbEntry.id,
            text=dbEntry.text,
            created_at=dbEntry.created_at,
            emotion_label=dbEntry.emotion_label,
            emotion_score=dbEntry.emotion_score,
            tags=tagsList
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating entry: {str(e)}")


@app.get("/api/journal", response_model=List[JournalResponse])
def getJournals(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    # gets recent journal entries
    try:
        entries = get_latest_entries(db, limit=limit)
        
        responseEntries = []
        for entry in entries:
            tagsList = entry.tags.split(",") if entry.tags else []
            responseEntries.append(
                JournalResponse(
                    id=entry.id,
                    text=entry.text,
                    created_at=entry.created_at,
                    emotion_label=entry.emotion_label,
                    emotion_score=entry.emotion_score,
                    tags=tagsList
                )
            )
        
        return responseEntries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving entries: {str(e)}")


@app.get("/api/stats/summary", response_model=StatsSummary)
def getStats(db: Session = Depends(get_db)):
    # calculates statistics from all journal entries
    try:
        allEntries = get_all_entries(db)
        
        totalEntries = len(allEntries)
        
        emotionList = [entry.emotion_label for entry in allEntries]
        emotionCounts = dict(Counter(emotionList))
        
        mostCommonEmotion = None
        if emotionCounts:
            mostCommonEmotion = max(emotionCounts, key=emotionCounts.get)
        
        allTags = []
        for entry in allEntries:
            if entry.tags:
                tags = entry.tags.split(",")
                allTags.extend(tags)
        
        tagCounter = Counter(allTags)
        mostCommonTags = [tag for tag, count in tagCounter.most_common(5)]
        
        return StatsSummary(
            total_entries=totalEntries,
            emotion_counts=emotionCounts,
            most_common_emotion=mostCommonEmotion,
            most_common_tags=mostCommonTags
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating stats: {str(e)}")


@app.get("/health")
def healthCheck():
    # simple health check endpoint
    return {
        "status": "ok",
        "default_ai_mode": aiMode
    }

