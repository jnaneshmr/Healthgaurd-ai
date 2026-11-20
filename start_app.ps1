# HealthGuard AI PowerShell Launcher
Set-Location "C:\Users\DELL\healthguard-ai"
$PythonExe = "C:\Users\DELL\AppData\Local\Programs\Python\Python312\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Host "[ERROR] Python 3.12 was not found at $PythonExe" -ForegroundColor Red
    exit 1
}

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "🏥 Launching HealthGuard AI Services..." -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan

& $PythonExe run.py
