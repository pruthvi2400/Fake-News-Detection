@echo off
cd /d "%~dp0"
echo Starting News Lens at http://127.0.0.1:5000
".venv\Scripts\python.exe" -B app.py
if errorlevel 1 pause
