@echo off
chcp 65001 >nul
echo Starting Kronos Web UI...
echo.

:: Set HuggingFace mirror for China
set HF_ENDPOINT=https://hf-mirror.com

:: Check if port 7070 is already in use
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :7070 ^| findstr LISTENING') do (
    echo Port 7070 is already in use (PID %%a).
    echo Please run stop.bat first, or close the existing process.
    pause
    exit /b
)

:: Start Web UI
cd /d "%~dp0webui"
echo Model download mirror: %HF_ENDPOINT%
echo Web UI address: http://localhost:7070
echo.
echo Press Ctrl+C to stop the service.
echo.
python app.py
pause
