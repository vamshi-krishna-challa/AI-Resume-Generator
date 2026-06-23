@echo off
title Resume Generator - AI Project Demo
color 0A
cls
echo.
echo ================================================
echo   RESUME GENERATOR - AI CAPSTONE PROJECT
echo ================================================
echo.
echo Starting services...
echo.

REM Start Ollama
echo [1/3] Starting Ollama AI Engine...
start "Ollama Server" cmd /k "ollama serve"
timeout /t 3

REM Start API
echo [2/3] Starting FastAPI Server...
start "API Server" cmd /k "cd /d %CD% && venv\Scripts\activate.bat && python main.py"
timeout /t 5

REM Open Browser
echo [3/3] Opening Interactive Interface...
timeout /t 2
start http://localhost:8000/docs

cls
echo.
echo ================================================
echo   RESUME GENERATOR IS READY!
echo ================================================
echo.
echo API is running at: http://localhost:8000/docs
echo.
echo INSTRUCTIONS:
echo 1. Browser will open automatically
echo 2. Click "POST /token" button
echo 3. Click "Execute" 
echo 4. Copy the token
echo 5. Click "POST /generate" button
echo 6. Paste token and click "Execute"
echo 7. Wait 60 seconds for results
echo.
echo ================================================
pause