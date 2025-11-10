@echo off
REM Script to start the FastAPI service

echo Starting Essay Data API service...
python -m uvicorn fastapi_service_post:app --host 0.0.0.0 --port 8000