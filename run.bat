@echo off
cd /d "%~dp0"
if not exist venv (py -m venv venv)
call venv\Scripts\activate
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
python -m flask --app app init-db
python -m flask --app app create-admin
python -m flask --app app seed-demo
python app.py
pause
