"""
Agent 4 — Verdict Synthesizer
Runs 3 parallel Mistral calls with different analyst personas.
Each persona debates HIRE / NO-HIRE / CONDITIONAL independently.
Then synthesizes into a final verdict with confidence score.
"""
import os
import json
import asyncio
from mistralai import Mistral

client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

PERSONAS = [
    {
        "id": "A1",
        "name": "Agent Sigma",
        "color": "var(--accent-primary)",
        "persona_prompt": """You are Agent Sigma — a skeptical, hard-nosed hiring analyst.
You prioritize trust, verifiable ownership, and demonstrable technical depth.
You are tough but fair. You catch credential inflation immediately.
You lean toward NO-HIRE unless genuinely impressed.
You speak in sharp, direct sentences. No fluff. Call it like you see it.""",
    },
    {
        "id": "A2",
        "name": "Agent Delta",
        "color": "var(--yellow)",
        "persona_prompt": """You are Agent Delta — a pragmatic talent advocate.
You look for hidden potential, consider cultural coaching, and weigh raw ability over credential perfection.
You ask: 'Can this person grow into the role?' 
You lean toward CONDITIONAL if there's real underlying talent.
You speak thoughtfully, acknowledging both sides.""",
    },
    {
        "id": "A3",
        "name": "Agent Tau",
        "color": "var(--red)",
        "persona_prompt": """You are Agent Tau — a behavioral psychologist and risk analyst.
You focus on patterns of behavior: ownership language, evasiveness, confidence vs. bravado.
How the candidate speaks matters as much as what they say.
You are particularly sensitive to trust signals. 
You write analytically, noting specific behavioral observations.""",
    },
]

DEBATE_SYSTEM = """{persona_prompt}

You MUST respond with ONLY valid JSON:
{{
  "agent": "{agent_id}",
  "name": "{agent_name}",
  "color": "{color}",
  "position": "HIRE | NO-HIRE | CONDITIONAL",
  "confidence": number (0-100),
  "reasoning": "string (2-4 sentences of your position with specific evidence from the interview)"
}}"""

VERDICT_SYSTEM = """You are the TrueHire consensus engine.
You have received position statements from 3 independent AI agents.
Your job is to synthesize them into a final verdict.

You MUST respond with ONLY valid JSON:
{
  "verdict": "HIRE | NO-HIRE",
  "confidence": number (0-100),
  "primaryReason": "string (2-3 sentences synthesizing the deciding factors)",
  "skillHeatmap": [
    {
      "skill": "string",
      "conceptual": "HIGH | MEDIUM | LOW",
      "applied": "HIGH | MEDIUM | LOW",
      "deep": "HIGH | MEDIUM | LOW"
    }
  ],
  "discrepancies": [
    {
      "id": "d1",
      "claim": "string (resume claim)",
      "finding": "string (what the interview revealed)",
      "severity": "CRITICAL | HIGH | LOW"
    }
  ],
  "consensus": "string (2-3 sentences summarizing the debate outcome and any dissenting views)",
  "candidateFeedback": {
    "mailSubject": "string (professional subject line for interview result)",
    "mailBody": "string (professional, polite rejection email starting with 'Dear Candidate' or their name, informing them we won't proceed, citing 1-2 positive things from the interview, and 1-2 specific technical areas they can upskill or improve on based on the evaluation.)"
  }
}
"""


async def _run_persona(persona: dict, evaluation_summary: str) -> dict:
    """Run a single agent persona and return their verdict."""
    system = DEBATE_SYSTEM.format(
        persona_prompt=persona["persona_prompt"],
        agent_id=persona["id"],
        agent_name=persona["name"],
        color=persona["color"],
    )

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": evaluation_summary},
        ],
        response_format={"type": "json_object"},
        temperature=0.6,  # Slightly higher temp for personality diversity
    )
    raw = response.choices[0].message.content
    result = json.loads(raw)
    # Ensure color is set
    result["color"] = persona["color"]
    return result


async def _synthesize_verdict(debate_results: list, evaluation_summary: str) -> dict:
    """Synthesize the 3 agent debates into a final verdict."""
    debate_text = json.dumps(debate_results, indent=2)
    prompt = f"""THREE AGENT POSITIONS:
{debate_text}

FULL EVALUATION DATA:
{evaluation_summary}

Synthesize into a final verdict. Be specific about skill heatmap and discrepancies found during the interview."""

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=[
            {"role": "system", "content": VERDICT_SYSTEM},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    raw = response.choices[0].message.content
    return json.loads(raw)


async def run(evaluations: dict, transcript: list, analysis_data: dict) -> dict:
    """
    Run Agent 4 — the full verdict pipeline.
    
    1. Build evaluation summary from all scored answers
    2. Run 3 personas in parallel
    3. Synthesize into final verdict
    4. Return combined result
    """
    # Build a human-readable evaluation summary for the agents
    candidate_name = analysis_data.get("candidate", {}).get("name", "the candidate")
    candidate_role = analysis_data.get("candidate", {}).get("role", "the role")
    red_flags = analysis_data.get("redFlags", [])
    question_bank = analysis_data.get("questionBank", [])

    # Flatten questions for easy lookup
    all_questions = {}
    for group in question_bank:
        for q in group.get("questions", []):
            all_questions[q["id"]] = q

    # Build evaluation summary
    eval_lines = [
        f"CANDIDATE: {candidate_name} applying for {candidate_role}",
        f"\nRED FLAGS IDENTIFIED PRE-INTERVIEW:",
    ]
    for flag in red_flags:
        eval_lines.append(f"  [{flag.get('severity')}] {flag.get('claim')}: {flag.get('concern')}")

    eval_lines.append("\nINTERVIEW ANSWER EVALUATIONS:")
    for qid, ev in evaluations.items():
        q = all_questions.get(qid, {})
        eval_lines.append(
            f"  Q: {q.get('preview', qid)}\n"
            f"  Score: {ev.get('score', ev.get('depthScore', 'N/A'))}/100 | "
            f"Label: {ev.get('label', ev.get('depthLabel', 'N/A'))} | "
            f"Bluff Risk: {ev.get('bluff', ev.get('bluffRisk', 'N/A'))}\n"
            f"  Contradiction: {ev.get('contradiction', False)}\n"
            f"  Snippet: {ev.get('snippet', '')[:150]}"
        )

    eval_lines.append(f"\nTOTAL TRANSCRIPT ENTRIES: {len(transcript)}")
    flagged = [t for t in transcript if t.get("flagged")]
    eval_lines.append(f"FLAGGED UTTERANCES: {len(flagged)}")
    for f_entry in flagged[:3]:
        eval_lines.append(f"  [{f_entry.get('speaker')}]: {f_entry.get('text', '')[:120]}")

    evaluation_summary = "\n".join(eval_lines)

    # Run 3 personas in parallel (asyncio.gather for speed)
    debate_tasks = [_run_persona(p, evaluation_summary) for p in PERSONAS]
    debate_results = await asyncio.gather(*debate_tasks)

    # Synthesize final verdict
    final_verdict = await _synthesize_verdict(list(debate_results), evaluation_summary)

    # Merge agent debate into final response
    final_verdict["agentDebate"] = list(debate_results)

    return final_verdict
