"""
POST /verdict
Called at the end of the interview.
Runs Agent 4 — 3 persona agents debate in parallel, then synthesize final HIRE/NO-HIRE.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from agents import agent4_verdict_engine

router = APIRouter()


class VerdictRequest(BaseModel):
    evaluations: Dict[str, Any] = {}
    transcript: List[Dict[str, Any]] = []
    analysisData: Dict[str, Any] = {}


class VerdictRouter:
    pass


@router.post("/verdict")
async def verdict(body: VerdictRequest):
    """
    Generate the final HIRE/NO-HIRE verdict with multi-agent debate.
    Runs 3 Mistral personas in parallel, then synthesizes a consensus.
    """
    try:
        result = await agent4_verdict_engine.run(
            evaluations=body.evaluations,
            transcript=body.transcript,
            analysis_data=body.analysisData,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verdict generation failed: {str(e)}")
