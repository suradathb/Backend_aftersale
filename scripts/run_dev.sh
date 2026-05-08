#!/usr/bin/env bash
cd "$(dirname "$0")/.."
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
python -m app.main init-db
python -m app.main seed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
