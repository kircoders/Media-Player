@echo off 
echo Starting Tkinter frontend...

REM Go to frontend folder
cd /d "%~dp0\..\frontend"

REM Start python application
python frontend.py

pause
