# MindEase — AI-Powered Mental Health Companion

**BCA Major Project | Rishu Raj | O23BCA110227 | Chandigarh University**

MindEase is a web application that uses NLP-based emotion detection to provide empathetic, context-aware mental health support. It detects what a user is feeling from their text, responds accordingly, tracks mood over time, and has a multi-layer crisis detection system that surfaces helpline information when needed.

---

## Features

- **Emotion Detection** — Classifies user input into 8 emotion clusters (anxious, sad, angry, positive, guilty, lonely, confused, neutral) using a rule-based engine designed to plug directly into `distilroberta-base` fine-tuned on GoEmotions
- **Empathetic Chat** — Generates context-aware responses and recommends research-based CBT coping strategies matched to the detected emotion
- **Crisis Detection** — Multi-keyword safety layer that intercepts high-risk inputs and immediately shows iCall India, Vandrevala Foundation, and emergency contacts — before any other processing
- **Mood Tracking** — Daily mood logging (1–10 scale) with optional journal notes
- **Mood Dashboard** — 7-day and 30-day trend charts, weekly summary, streak counter
- **JWT Authentication** — Secure login/register with bcrypt password hashing
- **Privacy** — No third-party data sharing; users can delete all data

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, FastAPI 0.110, Uvicorn |
| Database | SQLite + SQLAlchemy 2.0 |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Emotion Engine | Rule-based classifier (distilroberta-base integration ready) |
| Frontend | React 18, React Router v6 |
| Charts | Recharts |
| HTTP Client | Axios |

---

## Project Structure

```
mindease/
├── backend/
│   ├── main.py                  # FastAPI app, CORS, startup
│   ├── database.py              # SQLAlchemy models (User, ChatMessage, MoodLog)
│   ├── config/
│   │   ├── settings.py          # Environment config
│   │   └── emotion_engine.py    # Emotion classifier, response templates, crisis detection
│   ├── middleware/
│   │   └── auth.py              # JWT creation and verification
│   ├── routers/
│   │   ├── auth_router.py       # /api/auth/* (register, login, me, delete)
│   │   ├── chat_router.py       # /api/chat/* (message, history, delete)
│   │   └── mood_router.py       # /api/mood/* (log, trends, summary)
│   └── requirements.txt
└── frontend/
    └── src/
        ├── api/mindease_api.js  # Axios API client with JWT interceptors
        ├── context/AuthContext.jsx
        ├── components/Nav.jsx
        └── pages/
            ├── Auth.jsx         # Login + Register
            ├── Chat.jsx         # Chat UI + mood log panel
            └── Dashboard.jsx    # Mood trends + weekly summary
```

---

## Running Locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # Set JWT_SECRET
uvicorn main:app --reload --port 8000
```

API docs available at `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm start                    # Opens http://localhost:3000
```

Make sure the backend is running on port 8000 before starting the frontend.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | /api/auth/register | No | Create account |
| POST | /api/auth/login | No | Login, get JWT |
| GET | /api/auth/me | Yes | Get current user |
| POST | /api/chat/message | Yes | Send message, get emotion + response |
| GET | /api/chat/history | Yes | Get chat history |
| DELETE | /api/chat/history | Yes | Clear chat history |
| POST | /api/mood/log | Yes | Log today's mood (1-10) |
| GET | /api/mood/trends | Yes | Get mood trend data (?days=7 or 30) |
| GET | /api/mood/summary | Yes | Get weekly summary |
| GET | /api/health | No | Health check |

Full interactive docs: `http://localhost:8000/docs`

---

## Crisis Detection

Every message is screened against a keyword list before any ML inference. If a high-risk phrase is detected, the system:

1. Skips the emotion classifier entirely
2. Returns a pre-written crisis response
3. Shows direct contact numbers for iCall India (9152987821), Vandrevala Foundation (1860-2662-345), and Emergency (112)
4. Logs the event with anonymised user ID for safety audit

This layer cannot be bypassed by any other part of the system.

---

## Note on Emotion Engine

The current build uses a rule-based keyword classifier that returns the same JSON schema as a transformer model would. This is intentional — it lets the app run without downloading a 300MB model and makes the codebase easy to understand. To swap in `distilroberta-base` fine-tuned on GoEmotions, replace the `classify_emotion()` function in `config/emotion_engine.py` with:

```python
from transformers import pipeline

_clf = pipeline("text-classification",
                model="joeddav/distilbert-base-uncased-go-emotions-student",
                top_k=1)

def classify_emotion(text: str) -> dict:
    result = _clf(text[:512])[0][0]
    cluster = EMOTION_TO_CLUSTER.get(result["label"], "neutral")
    return {"primary_emotion": result["label"], "emotion_cluster": cluster,
            "confidence": round(result["score"], 3)}
```

---

## Student Details

| Field | Value |
|---|---|
| Name | Rishu Raj |
| UID / Roll Number | O23BCA110227 |
| Program | Bachelor of Computer Applications (BCA) |
| University | Chandigarh University, Punjab |
| Project Guide | Self-Guided Project |
| Submission | May 2026 |

---

## Mental Health Resources

If you or someone you know needs help:

- **iCall India**: 9152987821 (Mon-Sat, 8am-10pm)
- **Vandrevala Foundation**: 1860-2662-345 (24/7, free)
- **Emergency**: 112
