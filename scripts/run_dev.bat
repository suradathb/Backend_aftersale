@echo off
chcp 65001 > nul
cd /d %~dp0\..

if not exist .venv (
  python -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

if not exist .env copy .env.example .env
python -m app.main init-db
python -m app.main seed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
