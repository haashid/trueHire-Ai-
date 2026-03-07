"""
TrueHire Backend — FastAPI entry point
Handles CORS, routes registration, and health check.
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from routes.analyze import router as analyze_router
from routes.score import router as score_router
from routes.verdict import router as verdict_router
from routes.transcribe import router as transcribe_router
from routes.process_turn import router as process_turn_router
from routes.email import router as email_router
from routes.report import router as report_router

app = FastAPI(
    title="TrueHire AI Backend",
    description="Multi-agent AI interview intelligence system powered by Mistral",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router)
app.include_router(score_router)
app.include_router(verdict_router)
app.include_router(transcribe_router)
app.include_router(process_turn_router)
app.include_router(email_router)
app.include_router(report_router)


@app.get("/health")
async def health():
    return {"status": "ok", "model": "mistral-large-latest", "agents": 4}

# Triggering reload to pick up updated .env vars

