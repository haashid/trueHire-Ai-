"""
Agent 5 — Salary Intelligence Analyst
Estimates competitive salary bands based on a candidate's profile, job title, and the evaluated fit/skills.
This provides the data for the 'Live Salary Intelligence' dashboard.
"""
import os
import json
from mistralai import Mistral

client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

SYSTEM_PROMPT = """You are a highly analytical compensation data scientist specializing in technical recruitment.
Your job is to read a candidate profile (including their Job Title, Location, and skill evaluation) and return realistic, market-accurate salary bands.

You MUST respond with ONLY valid JSON — no markdown, no preamble, no explanation.

The JSON structure must be exactly:
{
  "currencySymbol": "string (e.g. '₹', '$', '£', '€' based on the location. Default to '₹' if location is India or unknown)",
  "currencySuffix": "string (e.g. 'L' for Lakhs in India, 'K' for thousands in US/UK)",
  "bands": {
    "entry": number (float, e.g. 12.0 for 12 Lakhs),
    "mid": number (float, e.g. 24.0),
    "senior": number (float, e.g. 45.0)
  },
  "recommended": {
    "band": number (float, the exact recommended offer amount within the range based on their fitScore and skills),
    "trend": "string (e.g. '+5.8%' or '-2.1%', indicating 90-day market trend for this role)",
    "drivingSkills": ["string", "string"] (2-3 skills from their profile that drive this specific valuation)
  },
  "offerConfidenceNote": "string (A 2-sentence highly analytical explanation of WHY this specific offer band is recommended based on their evaluated gaps/strengths. Example: 'Candidate claims map to the mid-market band, but significant gaps in applied Kafka scaling reduce leverage. Suggest an initial offer at ₹21.6L with performance-based stock vesting.')"
}

Be realistic. Adjust ranges drastically based on location. If the role is Software Engineer in India, ranges should be 8.0L to 45.0L. If US, 90K to 250K."""


async def run(candidate_profile: dict) -> dict:
    """Run Agent 5 — returns predicted salary intelligence JSON."""
    prompt = f"""CANDIDATE PROFILE & EVALUATION:
{json.dumps(candidate_profile, indent=2)}

Based on the role, location, fitScore, and skills identified above, return the EXACT JSON structure with realistic salary data."""

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )

    raw = response.choices[0].message.content
    return json.loads(raw)
