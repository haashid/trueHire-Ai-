from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any, Optional
import os
import json
import uuid
from mistralai import Mistral
from docx import Document

router = APIRouter()

client = Mistral(api_key=os.environ.get("MISTRAL_API_KEY", ""))

class ReportRequest(BaseModel):
    verdict_data: Dict[str, Any]

def cleanup_file(filepath: str):
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass

@router.post("/generate_report")
async def generate_report(req: ReportRequest, background_tasks: BackgroundTasks):
    """
    Takes the final verdict data from the frontend and uses Mistral to generate a comprehensive
    HR report. Then formats it into a DOCX file and returns it.
    """
    try:
        # Prompt Mistral to generate a structured 3-part report based on verdict
        prompt = f"""
        You are an expert HR Analyst. Please write a comprehensive, professional interview evaluation report based on the following AI verdict data.
        
        VERDICT DATA:
        {json.dumps(req.verdict_data, indent=2)}
        
        Write a 3-paragraph plain text report (NO MARKDOWN) containing:
        1. Executive Summary: The final decision (HIRE/NO-HIRE) and confidence level, describing the overall candidate impression.
        2. Technical Breakdown: Summarizing the skill heatmap and any critical discrepancies uncovered.
        3. Agent Consensus: A synthesis of what the panel of AI agents debated and their final decision reasoning.
        """
        
        response = client.chat.complete(
            model="mistral-large-latest",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        report_text = response.choices[0].message.content
        
        # Construct the DOCX file
        doc = Document()
        doc.add_heading('TrueHire AI: Candidate Interview Report', 0)
        
        verdict = req.verdict_data.get("verdict", "UNKNOWN")
        confidence = req.verdict_data.get("confidence", 0)
        
        doc.add_heading(f'Final Verdict: {verdict} ({confidence}% Confidence)', level=1)
        
        # Add the Mistral-generated text
        for paragraph in report_text.split('\n\n'):
            if paragraph.strip():
                doc.add_paragraph(paragraph.strip())

        # Save temporarily
        filename = f"report_{uuid.uuid4().hex[:8]}.docx"
        filepath = os.path.join(os.getcwd(), filename)
        doc.save(filepath)
        
        # Clean up file after sending
        background_tasks.add_task(cleanup_file, filepath)
        
        return FileResponse(path=filepath, filename="TrueHire_Candidate_Report.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

    except Exception as e:
        print(f"Report generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
