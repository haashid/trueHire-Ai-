"""
POST /score
Called during live interview when candidate finishes an utterance.
Runs Agent 3 to evaluate the spoken answer in real-time.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from agents import agent3_live_scorer

router = APIRouter()


class ScoreRequest(BaseModel):
    question: str
    answer: str
    resume_context: Optional[str] = ""
    red_flags: Optional[List[dict]] = []


@router.post("/score")
async def score(body: ScoreRequest):
    """
    Score a candidate's spoken answer against the interview question.
    Returns depth score, bluff risk, contradiction detection, and follow-up question.
    """
    if len(body.answer.strip().split()) < 5:
        # Too short to meaningfully evaluate — return default
        return {
            "depthScore": 0,
            "depthLabel": "Too Short",
            "bluffRisk": "LOW",
            "bluffReason": "Answer too short to evaluate",
            "contradiction": {"detected": False, "resumeClaimed": "", "candidateSaid": "", "severity": "LOW"},
            "followUp": {"question": "", "why": ""},
            "snippet": body.answer,
        }

    try:
        result = await agent3_live_scorer.run(
            question=body.question,
            answer=body.answer,
            resume_context=body.resume_context or "",
            red_flags=body.red_flags or [],
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scoring failed: {str(e)}")
