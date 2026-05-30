import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from database import get_db, User, ChatMessage
from middleware.auth import get_current_user
from config.emotion_engine import (
    detect_crisis, classify_emotion, get_response,
    get_coping_strategies, CRISIS_RESPONSE, CRISIS_RESOURCES
)

router = APIRouter(prefix="/api/chat", tags=["chat"])


class MessageRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class CopingStrategy(BaseModel):
    id: str
    title: str
    description: str
    duration_mins: int


class MessageResponse(BaseModel):
    reply: str
    emotion: Optional[str] = None
    emotion_cluster: Optional[str] = None
    confidence: Optional[float] = None
    coping_strategies: Optional[List[CopingStrategy]] = None
    is_crisis: bool
    session_id: str
    timestamp: str


@router.post("/message", response_model=MessageResponse)
def send_message(
    payload: MessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    if len(payload.message) > 2000:
        raise HTTPException(status_code=400, detail="Message too long (max 2000 chars)")

    session_id = payload.session_id or str(uuid.uuid4())
    now = datetime.utcnow()

    # Save user message
    user_msg = ChatMessage(
        user_id=current_user.id,
        session_id=session_id,
        role="user",
        content=payload.message,
        timestamp=now,
    )
    db.add(user_msg)

    # STEP 1: Crisis detection - always first
    if detect_crisis(payload.message):
        crisis_msg = ChatMessage(
            user_id=current_user.id,
            session_id=session_id,
            role="assistant",
            content=CRISIS_RESPONSE,
            is_crisis=True,
            timestamp=now,
        )
        db.add(crisis_msg)
        db.commit()

        return MessageResponse(
            reply=CRISIS_RESPONSE,
            is_crisis=True,
            session_id=session_id,
            timestamp=now.isoformat(),
        )

    # STEP 2: Emotion classification
    emotion_data = classify_emotion(payload.message)

    # STEP 3: Generate response
    reply = get_response(emotion_data["emotion_cluster"], current_user.username)
    strategies = get_coping_strategies(emotion_data["emotion_cluster"])

    # Save assistant message
    assistant_msg = ChatMessage(
        user_id=current_user.id,
        session_id=session_id,
        role="assistant",
        content=reply,
        detected_emotion=emotion_data["primary_emotion"],
        emotion_cluster=emotion_data["emotion_cluster"],
        emotion_confidence=emotion_data["confidence"],
        is_crisis=False,
        timestamp=now,
    )
    db.add(assistant_msg)
    db.commit()

    return MessageResponse(
        reply=reply,
        emotion=emotion_data["primary_emotion"],
        emotion_cluster=emotion_data["emotion_cluster"],
        confidence=emotion_data["confidence"],
        coping_strategies=[CopingStrategy(**s) for s in strategies],
        is_crisis=False,
        session_id=session_id,
        timestamp=now.isoformat(),
    )


@router.get("/history")
def get_history(
    session_id: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id)
    if session_id:
        query = query.filter(ChatMessage.session_id == session_id)
    messages = query.order_by(ChatMessage.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": m.id,
            "session_id": m.session_id,
            "role": m.role,
            "content": m.content,
            "emotion": m.detected_emotion,
            "emotion_cluster": m.emotion_cluster,
            "is_crisis": m.is_crisis,
            "timestamp": m.timestamp.isoformat(),
        }
        for m in reversed(messages)
    ]


@router.delete("/history")
def delete_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id).delete()
    db.commit()
    return {"message": "Chat history deleted"}
