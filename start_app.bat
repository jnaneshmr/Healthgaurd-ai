@echo off
setlocal
cd /d "C:\Users\DELL\healthguard-ai"

set "PY=C:\Users\DELL\AppData\Local\Programs\Python\Python312\python.exe"

if not exist "%PY%" (
    echo [ERROR] Python not found at %PY%
    pause
    exit /b 1
)

echo ===================================================
echo 🏥 Starting HealthGuard AI Services...
echo ===================================================

"%PY%" run.py

pause
