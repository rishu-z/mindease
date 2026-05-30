from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import create_tables
from routers import auth_router, chat_router, mood_router

app = FastAPI(
    title="MindEase API",
    description="AI-Powered Mental Health Companion — Backend API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(chat_router.router)
app.include_router(mood_router.router)


@app.on_event("startup")
def on_startup():
    create_tables()
    print("MindEase API started. Database tables ready.")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "MindEase API",
        "version": "1.0.0",
        "emotion_engine": "rule-based (distilroberta-base integration ready)",
    }


@app.get("/")
def root():
    return {"message": "MindEase API. Visit /docs for the full API reference."}
