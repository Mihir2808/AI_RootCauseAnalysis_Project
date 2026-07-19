@echo off
cd /d %~dp0..
call .venv\Scripts\activate.bat
echo Starting Intelligent RCA API on http://127.0.0.1:8080
echo If endpoints fail, run scripts\restart_api.ps1 first.
uvicorn app.main:app --host 127.0.0.1 --port 8080
