@echo off
cd /d "%~dp0..\backend"
if not exist .env copy .env.example .env
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause
