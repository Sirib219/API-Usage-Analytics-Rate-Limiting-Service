# API Usage Analytics & Rate Limiting Service

A backend service to track API usage per client and enforce rate limits.

## Features
- Client-based API usage tracking
- Rate limiting via middleware
- Persistent usage logging
- Protected endpoints

## Tech Stack
- Python
- FastAPI
- SQLite
- SQLAlchemy

## How to Run
pip install -r requirements.txt
uvicorn main:app --reload
