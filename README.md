# MoodTrack AI - Emotion Detection Journal

Hey! This is my emotion detection journal app. I built it because I wanted a personal journal that could automatically understand how I'm feeling when I write entries. Pretty cool right?

## What is this project?

So basically, it's a digital journal where you write your thoughts, and the app uses AI to detect what emotion you're experiencing. It also pulls out relevant tags like "work", "family", "health" etc so you can see patterns in your life.

I wanted something that would help me track my mental health over time and see what triggers different emotions. Like, am I always stressed when I write about work? Is my family making me happy? That kind of stuff.

## The Goal

The main goal was to create something that:
- Lets me journal easily without overthinking
- Automatically understands my emotions (instead of me having to pick from a dropdown manually)
- Shows me patterns and statistics over time
- Has both a simple keyword-based system AND a fancy AI model
- Actually looks good and is easy to use

I also wanted to learn FastAPI and work with transformer models, so this was a perfect project for that.

## How I implemented it

### The Tech Stack

I went with:
- **FastAPI** for the backend because it's fast and modern
- **SQLAlchemy** for the database (using SQLite to keep things simple)
- **Transformers** library from Hugging Face for the AI emotion detection
- **Vanilla JS** for the frontend (no React or anything, just wanted to keep it simple)

### The Architecture

Here's how it works:

1. **Two emotion detection modes:**
   - **Rule-based**: I manually created lists of keywords for each emotion (joy, sadness, anger, fear, stress). It just counts how many keywords match and picks the emotion with the most matches. Super simple but surprisingly effective!
   - **Hugging Face model**: Uses a pre-trained transformer model (`j-hartmann/emotion-english-distilroberta-base`) that was trained on tons of emotional text. Way more accurate but also slower.

2. **Tag extraction**: This always uses the rule-based approach. I made keyword lists for categories like work, family, health, study, and social. If any keywords match, it adds that tag.

3. **Database**: Each journal entry gets stored with:
   - The text you wrote
   - Detected emotion and confidence score
   - Tags
   - Timestamp

4. **API endpoints**:
   - `POST /api/journal` - Creates a new entry
   - `GET /api/journal` - Gets your recent entries
   - `GET /api/stats/summary` - Shows statistics
   - `GET /ui` - The web interface
   - `GET /health` - Health check

5. **Per-request AI mode**: You can choose which detection method to use for each entry by sending an `X-AI-Mode` header. If you don't specify, it uses whatever you set in the `AI_MODE` environment variable (defaults to rule-based).

### Why two modes?

I built both because:
- Rule-based is **fast** and doesn't need to download huge models
- It's also **explainable** - you can see exactly which keywords triggered which emotion
- But it's kinda basic and misses nuance

The transformer model is way better at understanding context and subtle emotions, but it's slower and needs more resources. So I let users pick!

### The fallback system

I added a smart fallback system:
1. First tries your requested mode (rule-based or huggingface)
2. If you didn't specify, uses the environment variable
3. If Hugging Face fails (like model not downloaded or out of memory), automatically falls back to rule-based
4. Rule-based always works as the ultimate fallback

This way the app never completely breaks.

## Features

### What it can do:

✅ Write journal entries  
✅ Automatic emotion detection (7 emotions: joy, sadness, anger, fear, stress, surprise, neutral)  
✅ Automatic tag extraction (5 categories: work, family, health, study, social)  
✅ Beautiful web UI to write and view entries  
✅ Statistics dashboard showing emotion trends  
✅ Recent entries view  
✅ Switch between AI modes on-the-fly  
✅ REST API if you want to build your own client  

### The emotions it detects:

- **Joy** - happiness, excitement, gratitude
- **Sadness** - depression, loneliness, disappointment
- **Anger** - frustration, rage, irritation
- **Fear** - anxiety, worry, dread
- **Stress** - overwhelm, pressure, burnout
- **Neutral** - when there's no clear emotion
- **Surprise** (Hugging Face only)

## How to run this

### First time setup:

```bash
# 1. Navigate to the project folder
cd "/Users/ankitac862/Documents/ANKITA /FProject/Moodtrack/moodtrack-ai"

# 2. Create a virtual environment
python3 -m venv venv

# 3. Activate it
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

This will take a few minutes because it needs to download PyTorch and Transformers.

### Running the app:

```bash
# Make sure you're in the project folder and venv is activated
source venv/bin/activate

# Start the server
uvicorn app.main:app --reload
```

That's it! Now open your browser and go to: **http://127.0.0.1:8000/ui**

### Choosing the AI mode:

**Option 1: Set environment variable (applies to all requests by default)**

```bash
# For rule-based (fast)
export AI_MODE=rule_based
uvicorn app.main:app --reload

# For Hugging Face (accurate)
export AI_MODE=huggingface
uvicorn app.main:app --reload
```

**Option 2: Choose in the UI (per-request)**

Just use the dropdown in the web interface! It sends the mode with each request.

**Option 3: Send header with API calls**

```bash
curl -X POST http://127.0.0.1:8000/api/journal \
  -H "Content-Type: application/json" \
  -H "X-AI-Mode: huggingface" \
  -d '{"text": "I am so happy today! Everything is going great!"}'
```

## Project Structure

```
moodtrack-ai/
├── app/
│   ├── main.py                 # FastAPI app and all endpoints
│   ├── crud.py                 # Database operations
│   ├── db.py                   # Database setup
│   ├── models.py               # Pydantic models for API
│   ├── orm_models.py           # SQLAlchemy models for DB
│   ├── emotion_analyzer.py     # Rule-based emotion detection
│   ├── hf_emotion_analyzer.py  # Hugging Face emotion detection
│   ├── templates/
│   │   └── index.html          # Web UI
│   └── static/
│       ├── app.js              # Frontend JavaScript
│       └── style.css           # Styling
├── moodtrack.db                # SQLite database (created on first run)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── QUICKSTART.md               # Quick reference guide
```

## API Documentation

Once the server is running, check out the automatic API docs at:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

You can test all the endpoints directly from there.

## Example Usage

### Using the Web UI:

1. Go to http://127.0.0.1:8000/ui
2. Write your journal entry in the text area
3. Choose AI mode (rule-based or huggingface)
4. Click "Analyze & Save"
5. See your emotion, confidence score, and tags
6. Check out recent entries and stats below

### Using the API:

**Create an entry:**
```bash
curl -X POST http://127.0.0.1:8000/api/journal \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Had an amazing day at work! My presentation went perfectly and the boss was really happy. Feeling grateful and excited!"
  }'
```

Response:
```json
{
  "id": 1,
  "text": "Had an amazing day at work! ...",
  "created_at": "2025-12-30T10:30:00",
  "emotion_label": "joy",
  "emotion_score": 0.95,
  "tags": ["work"]
}
```

**Get recent entries:**
```bash
curl http://127.0.0.1:8000/api/journal?limit=5
```

**Get statistics:**
```bash
curl http://127.0.0.1:8000/api/stats/summary
```

## What I learned

Building this taught me a lot:
- How to work with transformer models and the Hugging Face ecosystem
- FastAPI is really nice for building APIs quickly
- SQLAlchemy makes database stuff way easier
- Emotion detection is harder than it looks! Context matters a lot
- Sometimes simple keyword matching works better than you'd expect
- Fallback systems are super important for reliability

## Future improvements

Things I might add later:
- Export journal entries to PDF or JSON
- More detailed emotion analysis (like detecting mixed emotions)
- Charts and graphs for emotion trends over time
- Search functionality
- User authentication (right now it's single-user)
- Mobile app version
- Voice journal entries with speech-to-text

## Troubleshooting

**"ModuleNotFoundError"**: Make sure you activated the virtual environment (`source venv/bin/activate`)

**"Address already in use"**: The port 8000 is taken. Use a different port:
```bash
uvicorn app.main:app --reload --port 8001
```

**Hugging Face model takes forever to load**: First time it runs, it downloads the model (about 200MB). After that it's cached.

**"Out of memory" with Hugging Face**: Use rule-based mode instead, or close other apps to free up RAM.

## License

Do whatever you want with this code. No restrictions.

## Contact

If you have questions or suggestions, feel free to reach out!

---

Built with ❤️ as a personal project to explore AI and mental health tracking.
