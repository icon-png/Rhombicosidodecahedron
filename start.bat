@echo off
cd /d "%~dp0"

:: Активация виртуального окружения и запуск бэкенда в отдельном окне
call backend\.venv\Scripts\activate.bat
start "Backend" python backend\run.py

:: Переход во фронтенд и запуск dev-сервера в текущем окне
cd frontend
npm run dev
