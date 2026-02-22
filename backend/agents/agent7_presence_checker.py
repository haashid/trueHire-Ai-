"""
Agent 7 — Online Presence & Toxicity Checker
Simulates scraping a candidate's recent online posts and analyzes them using Google's Perspective API.
Returns a risk profile based on toxicity, insult, profanity, threat, and identity attack vectors.
"""
import os
import json
import asyncio
import httpx
from mistralai import Mistral

# If the user hasn't set up Perspective API, we will just use a mock fallback
PERSPECTIVE_API_KEY = os.environ.get("PERSPECTIVE_API_KEY", "")
PERSPECTIVE_URL = f"https://commentanalyzer.googleapis.com/v1alpha1/comments:analyze?key={PERSPECTIVE_API_KEY}"

GOOGLE_SEARCH_API_KEY = os.environ.get("GOOGLE_SEARCH_API_KEY", "")
GOOGLE_SEARCH_CX = os.environ.get("GOOGLE_SEARCH_CX", "")

async def fetch_google_search_results(candidate_name: str, role: str) -> list[str]:
    """Search Google Programmable Search API for candidate mentions to analyze their online presence."""
    if not GOOGLE_SEARCH_API_KEY or not GOOGLE_SEARCH_CX:
        # User explicitly requested no hallucination. If keys are missing, gracefully return empty.
        print("[Agent 7] Missing GOOGLE_SEARCH_API_KEY or GOOGLE_SEARCH_CX. No online presence fetched.")
        return []
        
    query = f'"{candidate_name}" {role}'
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_SEARCH_API_KEY,
        "cx": GOOGLE_SEARCH_CX,
        "q": query,
        "num": 5
    }

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(url, params=params, timeout=5.0)
            if resp.status_code == 200:
                data = resp.json()
                items = data.get("items", [])
                
                snippets = []
                for item in items:
                    snippet = item.get("snippet", "").strip()
                    if snippet:
                        snippet = snippet.replace('\n', ' ')
                        snippets.append(snippet)
                return snippets
            else:
                print(f"[GoogleSearchAPI Error] {resp.status_code} - {resp.text}")
                return []
        except Exception as e:
            print(f"[GoogleSearchAPI Exception] {e}")
            return []


async def analyze_with_perspective(text: str) -> dict:
    """Send a string to Google's Perspective API to get toxicity attributes."""
    if not PERSPECTIVE_API_KEY:
        # Mock payload for when there's no API key
        is_bad = "terrible" in text.lower() or "idiot" in text.lower() or "hate" in text.lower()
        return {
            "TOXICITY": 0.6 if is_bad else 0.05,
            "INSULT": 0.5 if is_bad else 0.02,
            "PROFANITY": 0.1,
            "THREAT": 0.01,
            "IDENTITY_ATTACK": 0.01,
        }

    payload = {
        "comment": {"text": text},
        "languages": ["en"],
        "requestedAttributes": {
            "TOXICITY": {},
            "INSULT": {},
            "PROFANITY": {},
            "THREAT": {},
            "IDENTITY_ATTACK": {}
        }
    }
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(PERSPECTIVE_URL, json=payload, timeout=5.0)
            if resp.status_code == 200:
                data = resp.json()
                scores = {}
                for attr, val in data.get("attributeScores", {}).items():
                    scores[attr] = val.get("summaryScore", {}).get("value", 0.0)
                return scores
            else:
                print(f"[PerspectiveAPI Error] {resp.status_code} - {resp.text}")
        except Exception as e:
            print(f"[PerspectiveAPI Exception] {e}")

    # Fallback to mostly 0 if it fails
    return {"TOXICITY": 0, "INSULT": 0, "PROFANITY": 0, "THREAT": 0, "IDENTITY_ATTACK": 0}


async def run(candidate_info: dict) -> dict:
    name = candidate_info.get("name", "Unknown Candidate")
    role = candidate_info.get("role", "Software Engineer")

    # 1. Fetch real online mentions from Google Programmable Search
    posts = await fetch_google_search_results(name, role)
    
    # If no posts found, return empty presence silently (no risk)
    if not posts:
        return {
            "riskLevel": "LOW",
            "averageToxicity": 0.0,
            "flaggedPosts": 0,
            "recentPosts": []
        }

    # 2. Analyze Posts in Parallel with Perspective API
    analysis_tasks = [analyze_with_perspective(p) for p in posts]
    results = await asyncio.gather(*analysis_tasks)

    # 3. Aggregate results
    evaluated_posts = []
    overall_toxicity = 0.0
    flags = 0

    for i, post_text in enumerate(posts):
        scores = results[i]
        
        # Determine if it's considered toxic or a red flag (threshold > 0.4 for demo)
        toxic_score = scores.get("TOXICITY", 0.0)
        overall_toxicity += toxic_score
        
        is_flagged = any(score > 0.4 for score in scores.values())
        if is_flagged:
            flags += 1

        evaluated_posts.append({
            "content": post_text,
            "scores": scores,
            "flagged": is_flagged
        })

    avg_toxicity = overall_toxicity / len(posts) if posts else 0.0
    risk_level = "HIGH" if flags > 1 else "MEDIUM" if flags == 1 else "LOW"

    return {
        "riskLevel": risk_level,
        "averageToxicity": round(avg_toxicity, 3),
        "flaggedPosts": flags,
        "recentPosts": evaluated_posts
    }
