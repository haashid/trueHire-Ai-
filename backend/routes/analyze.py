"""
POST /analyze
Accepts resume + JD file uploads, runs Agent 1 + Agent 2 in parallel,
returns full analysis JSON for the frontend pre-interview screen.
"""
import asyncio
from fastapi import APIRouter, UploadFile, File, HTTPException
from utils.file_parser import parse_file
from agents import agent1_resume_parser, agent2_question_generator, agent5_salary_intelligence, agent7_presence_checker

router = APIRouter()


@router.post("/analyze")
async def analyze(
    resume_file: UploadFile = File(...),
    jd_file: UploadFile = File(...),
):
    """
    Analyze resume + JD. Returns candidate intelligence brief + question bank.
    """
    try:
        # Read file bytes
        resume_bytes = await resume_file.read()
        jd_bytes = await jd_file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File read error: {e}")

    # Extract text from files
    try:
        resume_text = parse_file(resume_file.filename or "resume.txt", resume_bytes)
        jd_text = parse_file(jd_file.filename or "jd.txt", jd_bytes)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    if len(resume_text.strip()) < 50:
        raise HTTPException(status_code=422, detail="Resume appears empty or unreadable. Try a different file format.")
    if len(jd_text.strip()) < 30:
        raise HTTPException(status_code=422, detail="Job description appears empty or unreadable.")

    try:
        # Run Agent 1 (resume analysis) first — Agent 2 & 5 need its output
        agent1_result = await agent1_resume_parser.run(resume_text, jd_text)

        # Run Agent 2 (question bank), Agent 5 (salary intelligence), and Agent 7 (presence checker) in parallel
        # both depend on the output of Agent 1.
        agent2_task = agent2_question_generator.run(agent1_result, resume_text)
        agent5_task = agent5_salary_intelligence.run(agent1_result)
        agent7_task = agent7_presence_checker.run(agent1_result.get("candidate", {}))
        
        agent2_result, agent5_result, agent7_result = await asyncio.gather(
            agent2_task, agent5_task, agent7_task
        )

        # Merge results into unified analysis object
        analysis = {
            **agent1_result,
            **agent2_result,
            "salaryIntelligence": agent5_result,
            "onlinePresence": agent7_result,
            "_resumeText": resume_text[:5000],   # Store for live scoring context
        }

        return analysis

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")
