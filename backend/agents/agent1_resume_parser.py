"""
Agent 1 — Document Analyst
Parses resume and job description, extracts structured candidate intelligence:
- Candidate profile (name, role, credibility)
- Red flags with severity and verification questions
- Skill inventory with confidence levels
"""
import os
import json
import re
from mistralai import Mistral

client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

SYSTEM_PROMPT = """You are an elite talent intelligence analyst with 20 years of experience in technical hiring at FAANG companies.
Your job is to deeply analyse a candidate's resume and a job description, then produce a structured intelligence brief.

You MUST respond with ONLY valid JSON — no markdown, no preamble, no explanation.

The JSON structure must be exactly:
{
  "candidate": {
    "name": "string",
    "email": "string (the candidate's email address parsed from their resume text - look for patterns like x@y.z. Crucial for hiring follow-ups.)",
    "role": "string (the target role title)",
    "jobTitle": "string (the exact standardized job title they are applying for, e.g. 'Senior Frontend Engineer')",
    "location": "string (the inferred location from the JD or Resume, defaulting to 'Remote' if unknown)",
    "credibility": "HIGH | MEDIUM | LOW",
    "credibilityLabel": "string (e.g. 'Fully Verified' | 'Partial Verification' | 'Multiple Concerns')"
  },
  "fitScore": number (0-100, overall candidate-to-job match percentage),
  "fitLabel": "string (e.g. 'Excellent Match' | 'Strong Fit' | 'Moderate Fit' | 'Weak Fit' | 'Poor Match')",
  "fitBreakdown": {
    "technicalSkills": number (0-100),
    "experience": number (0-100),
    "domainKnowledge": number (0-100),
    "leadershipCultural": number (0-100)
  },
  "redFlags": [
    {
      "id": "rf1",
      "claim": "string (exact claim from resume)",
      "concern": "string (why this is suspicious or worth probing)",
      "verificationQuestion": "string (exact interview question to verify this claim)",
      "severity": "CRITICAL | HIGH | LOW"
    }
  ],
  "skills": [
    {
      "name": "string (skill name)",
      "level": number (0-100, based on evidence in resume),
      "tier": "HIGH | MEDIUM | LOW"
    }
  ],
  "interviewStrategy": "string (2-3 sentence strategic advice for this specific candidate)"
}

Be ruthlessly analytical. Call out inflated titles, vague impact statements, and credential gaps.
fitScore must reflect reality — most candidates score 40-75. Only exceptional matches score above 80."""


async def run(resume_text: str, jd_text: str) -> dict:
    """Run Agent 1 — returns parsed candidate analysis dict."""
    prompt = f"""RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}

Analyse this candidate against the job description and produce the intelligence brief JSON."""

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )

    raw = response.choices[0].message.content
    return json.loads(raw)
