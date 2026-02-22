from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import httpx

router = APIRouter()

@router.post("/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    """
    Takes an audio WebM blob from the frontend and sends it to Groq's Whisper API.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is missing in .env. Please get a free key from console.groq.com and add it.")

    try:
        audio_bytes = await audio.read()
        
        async with httpx.AsyncClient() as client:
            headers = {
                "Authorization": f"Bearer {api_key}"
            }
            files = {
                "file": (audio.filename or "audio.webm", audio_bytes, audio.content_type or "audio/webm")
            }
            data = {
                "model": "whisper-large-v3",
                "response_format": "json",
                "language": "en",
                "temperature": "0.0",
                "prompt": "Technical interview conversation between a Panelist and a Candidate. The text may contain technical coding terms, framework names, and system architecture concepts. Do not generate subtitles, translations, contextless filler words, or 'Thank you'."
            }
            
            response = await client.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers=headers,
                files=files,
                data=data,
                timeout=20.0
            )
            
            if response.status_code != 200:
                print(f"Groq API Error: {response.text}")
                raise HTTPException(status_code=response.status_code, detail="Error from Groq Whisper API")
                
            result = response.json()
            return {"text": result.get("text", "")}

    except Exception as e:
        print(f"Transcription error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
