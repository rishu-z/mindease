from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from database import get_db, User, MoodLog
from middleware.auth import get_current_user

router = APIRouter(prefix="/api/mood", tags=["mood"])


class MoodLogRequest(BaseModel):
    mood_score: int
    notes: Optional[str] = None
    primary_emotion: Optional[str] = None

    @classmethod
    def __get_validators__(cls):
        yield cls.validate_score

    def validate_score(cls, v):
        if not 1 <= v.mood_score <= 10:
            raise ValueError("Mood score must be between 1 and 10")
        return v


class MoodLogResponse(BaseModel):
    log_id: int
    mood_score: int
    logged_date: str
    message: str


@router.post("/log", response_model=MoodLogResponse, status_code=201)
def log_mood(
    payload: MoodLogRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not 1 <= payload.mood_score <= 10:
        raise HTTPException(status_code=400, detail="Mood score must be between 1 and 10")

    today = date.today()

    # One log per day
    existing = db.query(MoodLog).filter(
        MoodLog.user_id == current_user.id,
        MoodLog.logged_date == today
    ).first()

    if existing:
        # Update instead of reject
        existing.mood_score = payload.mood_score
        existing.notes = payload.notes
        existing.primary_emotion = payload.primary_emotion
        db.commit()
        db.refresh(existing)
        return MoodLogResponse(
            log_id=existing.id,
            mood_score=existing.mood_score,
            logged_date=str(today),
            message="Mood updated for today."
        )

    log = MoodLog(
        user_id=current_user.id,
        mood_score=payload.mood_score,
        notes=payload.notes,
        primary_emotion=payload.primary_emotion,
        logged_date=today,
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    messages = {
        range(1, 4): "That sounds really hard. I'm glad you checked in.",
        range(4, 6): "It's okay to have tough days. One day at a time.",
        range(6, 8): "Sounds like a decent day. Keep it going.",
        range(8, 11): "Good to hear you're doing well. Note it down so you can look back at this.",
    }
    msg = "Mood logged."
    for r, m in messages.items():
        if payload.mood_score in r:
            msg = m
            break

    return MoodLogResponse(log_id=log.id, mood_score=log.mood_score, logged_date=str(today), message=msg)


@router.get("/trends")
def get_trends(
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if days not in [7, 30]:
        days = 7

    start_date = date.today() - timedelta(days=days - 1)
    logs = db.query(MoodLog).filter(
        MoodLog.user_id == current_user.id,
        MoodLog.logged_date >= start_date
    ).order_by(MoodLog.logged_date.asc()).all()

    # Build a full date range, filling missing days with None
    date_range = [start_date + timedelta(days=i) for i in range(days)]
    log_map = {log.logged_date: log for log in logs}

    chart_data = []
    for d in date_range:
        log = log_map.get(d)
        chart_data.append({
            "date": str(d),
            "day": d.strftime("%a"),
            "mood_score": log.mood_score if log else None,
            "emotion": log.primary_emotion if log else None,
        })

    scores = [l.mood_score for l in logs]
    avg = round(sum(scores) / len(scores), 1) if scores else None

    return {
        "period_days": days,
        "average_score": avg,
        "total_entries": len(logs),
        "chart_data": chart_data,
        "streak": _calculate_streak(current_user.id, db),
    }


@router.get("/summary")
def get_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    start = date.today() - timedelta(days=6)
    logs = db.query(MoodLog).filter(
        MoodLog.user_id == current_user.id,
        MoodLog.logged_date >= start
    ).order_by(MoodLog.logged_date.asc()).all()

    if not logs:
        return {"message": "No mood data for this week yet. Log your mood daily to see your summary.", "logs": []}

    scores = [l.mood_score for l in logs]
    avg = round(sum(scores) / len(scores), 1)
    best = max(logs, key=lambda l: l.mood_score)
    worst = min(logs, key=lambda l: l.mood_score)

    emotions = [l.primary_emotion for l in logs if l.primary_emotion]
    dominant = max(set(emotions), key=emotions.count) if emotions else None

    if avg >= 7:
        summary = f"This week was mostly good. You averaged {avg}/10. Keep doing what you're doing."
    elif avg >= 5:
        summary = f"A mixed week. You averaged {avg}/10. Some days were harder than others, and that's normal."
    else:
        summary = f"This was a tough week. You averaged {avg}/10. It's okay to struggle. Consider talking to someone you trust."

    return {
        "week_average": avg,
        "best_day": {"date": str(best.logged_date), "score": best.mood_score},
        "worst_day": {"date": str(worst.logged_date), "score": worst.mood_score},
        "dominant_emotion": dominant,
        "entries_this_week": len(logs),
        "summary": summary,
        "low_mood_alert": avg < 4,
    }


def _calculate_streak(user_id: int, db: Session) -> int:
    today = date.today()
    streak = 0
    for i in range(30):
        d = today - timedelta(days=i)
        log = db.query(MoodLog).filter(MoodLog.user_id == user_id, MoodLog.logged_date == d).first()
        if log:
            streak += 1
        else:
            break
    return streak
