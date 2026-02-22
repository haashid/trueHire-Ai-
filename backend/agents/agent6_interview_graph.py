import os
import json
from typing import TypedDict, Optional, Literal, Dict, Any
from langgraph.graph import StateGraph, START, END
from mistralai import Mistral

class InterviewState(TypedDict):
    # Inputs
    text: str
    last_speaker: str
    active_question_id: Optional[str]
    question_bank: list
    recent_transcript: str

    # Interim/Outputs
    speaker: Optional[Literal["Panelist", "Candidate", "Hallucination"]]
    intent: Optional[Literal["asking_question", "answering_question", "chatting"]]
    detected_question_id: Optional[str]
    evaluation: Optional[dict]

def _get_mistral_client():
    return Mistral(api_key=os.getenv("MISTRAL_API_KEY"))

# NODE 1: Classify Utterance
async def classify_utterance(state: InterviewState):
    client = _get_mistral_client()
    sys_prompt = f"""You are analyzing a live technical interview.
Recent conversation context:
{state['recent_transcript'] if state['recent_transcript'] else 'No context yet. Start of interview.'}

Previous speaker: {state['last_speaker']}

Now analyze this new utterance: "{state['text']}"

Classify it.
If it is generic noise/hallucination like "Thank you", "Subscribe", or just repeats system prompts, set speaker to "Hallucination".
If it is the interviewer asking or steering, set speaker to "Panelist".
If it is the candidate answering or clarifying, set speaker to "Candidate".

Also classify the intent.

Return ONLY valid JSON matching:
{{
   "speaker": "Panelist" | "Candidate" | "Hallucination",
   "intent": "asking_question" | "answering_question" | "chatting"
}}
"""
    response = await client.chat.complete_async(
        model="mistral-small-latest",
        messages=[{"role": "system", "content": sys_prompt}],
        response_format={"type": "json_object"}
    )
    result = json.loads(response.choices[0].message.content)
    
    return {
        "speaker": result.get("speaker", state["last_speaker"]),
        "intent": result.get("intent", "chatting")
    }

# NODE 2: Detect Question
async def detect_question(state: InterviewState):
    if not state.get("question_bank"):
        return {"detected_question_id": None}
        
    client = _get_mistral_client()
    bank_str = json.dumps(state['question_bank'], indent=2)
    sys_prompt = f"""You are mapping a Panelist's spoken question to a predefined question bank.
Panelist said: "{state['text']}"

Question Bank:
{bank_str}

If the panelist is asking one of these questions, return its 'id'. Otherwise, return null.

Return ONLY valid JSON:
{{
   "detected_question_id": "string or null"
}}"""
    response = await client.chat.complete_async(
        model="mistral-small-latest",
        messages=[{"role": "system", "content": sys_prompt}],
        response_format={"type": "json_object"}
    )
    result = json.loads(response.choices[0].message.content)
    return {"detected_question_id": result.get("detected_question_id")}

# NODE 3: Evaluate Answer
async def evaluate_answer(state: InterviewState):
    if not state.get("active_question_id"):
        return {"evaluation": None}
        
    # Find the active question object in the bank
    active_q = next((q for q in state['question_bank'] if q.get("id") == state["active_question_id"]), None)
    if not active_q:
        return {"evaluation": None}
        
    try:
        from agents import agent3_live_scorer
        eval_result = await agent3_live_scorer.run(
            question=active_q.get('full') or active_q.get('preview') or '',
            answer=state['text'],
            resume_context=state['recent_transcript'],
            red_flags=[]
        )
        return {"evaluation": eval_result}
    except Exception as e:
        print(f"Eval error: {e}")
        return {"evaluation": None}

def route_next_step(state: InterviewState):
    if state["speaker"] == "Hallucination":
        return END
    
    if state["speaker"] == "Panelist":
        return "detect_question"
        
    if state["speaker"] == "Candidate" and state.get("active_question_id"):
        return "evaluate_answer"
        
    return END

# Build Graph
builder = StateGraph(InterviewState)

builder.add_node("classify_utterance", classify_utterance)
builder.add_node("detect_question", detect_question)
builder.add_node("evaluate_answer", evaluate_answer)

builder.add_edge(START, "classify_utterance")
builder.add_conditional_edges("classify_utterance", route_next_step)
builder.add_edge("detect_question", END)
builder.add_edge("evaluate_answer", END)

interview_graph = builder.compile()

async def run(text: str, last_speaker: str, active_question_id: Optional[str], question_bank: list, recent_transcript: str):
    initial_state = {
        "text": text,
        "last_speaker": last_speaker,
        "active_question_id": active_question_id,
        "question_bank": question_bank,
        "recent_transcript": recent_transcript,
        "speaker": None,
        "intent": None,
        "detected_question_id": None,
        "evaluation": None
    }
    
    result = await interview_graph.ainvoke(initial_state)
    return result
