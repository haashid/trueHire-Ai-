from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from agents import agent6_interview_graph

router = APIRouter()

class ProcessTurnRequest(BaseModel):
    text: str
    last_speaker: str
    active_question_id: Optional[str] = None
    question_bank: List[Dict[str, Any]] = []
    recent_transcript: str = ""

@router.post("/process_turn")
async def process_turn(req: ProcessTurnRequest):
    try:
        result = await agent6_interview_graph.run(
            text=req.text,
            last_speaker=req.last_speaker,
            active_question_id=req.active_question_id,
            question_bank=req.question_bank,
            recent_transcript=req.recent_transcript
        )
        # Extract the state values
        return {
            "speaker": result.get("speaker"),
            "intent": result.get("intent"),
            "detected_question_id": result.get("detected_question_id"),
            "evaluation": result.get("evaluation")
        }
    except Exception as e:
        print(f"Error processing turn: {e}")
        raise HTTPException(status_code=500, detail=str(e))
