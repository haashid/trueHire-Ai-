"""
Agent 3 — Real-Time Evaluator
Scores a candidate's spoken answer to a specific interview question.
Called during the live interview for each completed utterance.
Uses mistral-small-latest for low latency (target < 2s).
"""
import os
import json
from mistralai import Mistral

client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

SYSTEM_PROMPT = """You are an AI technical interview evaluator. You score candidate answers in real-time.

You MUST respond with ONLY valid JSON — no markdown, no preamble.

The JSON structure must be exactly:
{
  "depthScore": number (0-100, quality of the answer),
  "depthLabel": "Exceptional | Strong | Adequate | Shallow | Insufficient",
  "bluffRisk": "LOW | MEDIUM | HIGH",
  "bluffReason": "string (1 sentence explaining the bluff risk assessment)",
  "contradiction": {
    "detected": boolean,
    "resumeClaimed": "string (the resume claim being contradicted, or empty string)",
    "candidateSaid": "string (the contradicting statement, or empty string)",
    "severity": "CRITICAL | HIGH | LOW"
  },
  "followUp": {
    "question": "string (immediate follow-up to probe deeper or clarify)",
    "why": "string (1 sentence on what this follow-up reveals)"
  },
  "snippet": "string (the most evaluable 1-2 sentence excerpt from the answer)"
}

Scoring rubric:
- 80-100: Exceptional — deep technical insight, specific examples, unprompted nuance
- 60-79: Strong — solid correct answer, good depth
- 40-59: Adequate — correct at surface level, lacks depth
- 20-39: Shallow — vague, buzzwords only, no technical substance
- 0-19: Insufficient — wrong, evasive, or clearly unfamiliar

Bluff detection: HIGH risk if: answer is extremely vague, contradicts resume specifics, uses passive voice for ownership claims ("we did", "the team"), or retreats from specifics when asked."""


async def run(question: str, answer: str, resume_context: str, red_flags: list = None) -> dict:
    """Run Agent 3 — scores a live answer and detects contradictions."""
    flags_text = ""
    if red_flags:
        flags_str = "\n".join([f"- {f.get('claim', '')}: {f.get('concern', '')}" for f in (red_flags or [])])
        flags_text = f"\nKNOWN RED FLAGS FROM RESUME:\n{flags_str}"

    prompt = f"""INTERVIEW QUESTION BEING ANSWERED:
{question}

CANDIDATE'S SPOKEN ANSWER:
{answer}

RESUME CONTEXT (first 1500 chars):
{resume_context[:1500]}{flags_text}

Score this answer and detect any contradictions with the resume."""

    response = client.chat.complete(
        model="mistral-small-latest",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )

    raw = response.choices[0].message.content
    return json.loads(raw)
