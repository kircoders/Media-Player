@echo off
echo Starting FastAPI backend...

REM Go to project root (adjust if needed)
cd /d "%~dp0\..\api"

REM Run FastAPI with Uvicorn
uvicorn api:app --host 127.0.0.1 --port 8000 --reload

pause
