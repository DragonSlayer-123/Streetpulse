# StreetPulse
Report street problems on a map, merge duplicates and rank them by urgency.

## Run
Needs Python 3.10+ and Docker. Start the database first:

    docker compose up -d

Windows (PowerShell):

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    $env:ADMIN_TOKEN="change-me"
    .\.venv\Scripts\python.exe -m uvicorn main:app --reload

Linux or macOS:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    ADMIN_TOKEN=change-me .venv/bin/python -m uvicorn main:app --reload

## Test
Windows (PowerShell):

    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    docker compose exec db createdb -U postgres streetpulse_test
    .\.venv\Scripts\python.exe -m pytest

On Linux or macOS, use `.venv/bin/python` instead.

## Design decisions
- Reports of the same category within 50 m are merged into one issue.
- PostGIS `ST_DWithin` with a GiST index finds nearby issues.
- An advisory lock stops simultaneous reports creating duplicates.
- Priority = reports x 10 + highest severity x 5 + days open (up to 30).

## Known limits
One shared admin token, no user accounts and no rate limiting.

## Credits
PostgreSQL, PostGIS, FastAPI, Uvicorn, Leaflet, OpenStreetMap.
The initial code was generated with Claude (Anthropic).
