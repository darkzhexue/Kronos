@echo off
chcp 65001 >nul
echo Stopping Kronos processes...

:: Kill all python.exe processes running app.py (Flask web UI)
for /f "tokens=2 delims=," %%a in ('wmic process where "Name='python.exe' and CommandLine like '%%app.py%%'" get ProcessId /format:csv 2^>nul ^| findstr /r "[0-9]"') do (
    echo Killing python.exe PID %%a
    taskkill /F /PID %%a >nul 2>&1
)

:: Double check port 7070 is freed
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :7070 ^| findstr LISTENING') do (
    echo Killing remaining process on port 7070, PID %%a
    taskkill /F /PID %%a >nul 2>&1
)

echo Done.
pause
