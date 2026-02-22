import os
import smtplib
from email.message import EmailMessage
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

class EmailRequest(BaseModel):
    to: str
    subject: str
    body: str

@router.post("/send_email")
async def send_email(req: EmailRequest):
    """
    Endpoint to actually send an email to the candidate using Gmail SMTP.
    Requires SMTP_SENDER_PASSWORD to be an App Password for Gmail in .env
    """
    sender_email = os.environ.get("SMTP_SENDER_EMAIL", "haashidgo@gmail.com")
    sender_password = os.environ.get("SMTP_SENDER_PASSWORD")

    if not sender_password:
        print("[Email Warning] Real email is blocked: No SMTP_SENDER_PASSWORD in .env")
        print("\n" + "="*50)
        print(f"MOCK FALLBACK EMAIL SENT TO: {req.to}")
        print(f"SUBJECT: {req.subject}")
        print("-" * 50)
        print(req.body)
        print("=" * 50 + "\n")
        return {"status": "success", "message": "Email sent (mocked due to missing password)"}

    try:
        msg = EmailMessage()
        msg.set_content(req.body)
        msg['Subject'] = req.subject
        msg['From'] = f"TrueHire AI <{sender_email}>"
        msg['To'] = req.to

        print(f"[Email] Sending actual mail from {sender_email} to {req.to}...")
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        
        print("[Email] Sent successfully!")
        
        return {"status": "success", "message": "Email sent successfully"}
    except Exception as e:
        print(f"Error sending email: {e}")
        raise HTTPException(status_code=500, detail=str(e))
