# StreetPulse
Report street problems on a map, merge duplicates and rank them by urgency.

## Features
- Nearby reports of the same type merge into one issue (PostGIS, 50 m)
- Heartbeat markers that pulse faster for urgent issues
- Explained priority scores and a ward report
- Status history, photo uploads, English and Nepali interface

## Run (Windows PowerShell)
Needs Python 3.10+ and PostgreSQL with PostGIS. Create a database named `streetpulse`.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    $env:PGPASSWORD="your-postgres-password"
    $env:DATABASE_URL="postgresql://postgres@localhost:5432/streetpulse"
    $env:ADMIN_TOKEN="choose-a-token"
    .\.venv\Scripts\python.exe -m uvicorn main:app --reload

Open http://127.0.0.1:8000

## Credits
PostgreSQL, PostGIS, FastAPI, Uvicorn, Leaflet, OpenStreetMap.
The code, including the interface, was generated with Claude (Anthropic).