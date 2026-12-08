@echo off
cd /d "%~dp0"

echo Starting PostgreSQL...
powershell -ExecutionPolicy Bypass -File "%~dp0backend\scripts\dev_db.ps1"
if errorlevel 1 (
    echo Failed to start PostgreSQL.
    pause
    exit /b 1
)

call backend\.venv\Scripts\activate.bat
start "Backend" cmd /k "python backend\run.py"

cd frontend
npm run dev
