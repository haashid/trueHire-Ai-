@echo off
echo Setting up TrueHire backend...

:: Create virtual environment if it doesn't exist
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

:: Activate and install
echo Installing dependencies...
.venv\Scripts\pip.exe install fastapi "uvicorn[standard]" python-multipart PyMuPDF python-docx python-dotenv httpx aiofiles mistralai

echo.
echo Starting backend server on http://localhost:8000
echo Press Ctrl+C to stop.
echo.
.venv\Scripts\uvicorn.exe main:app --host 0.0.0.0 --port 8000 --reload
