# StreetPulse
Report street problems on a map, merge duplicates and rank them by urgency.

## Run
Needs Python 3.10+.

Windows (PowerShell):

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    $env:ADMIN_TOKEN="change-me"
    .\.venv\Scripts\python.exe -m uvicorn main:app --reload

Linux or macOS:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    ADMIN_TOKEN=change-me .venv/bin/python -m uvicorn main:app --reload
    
## Credits
FastAPI, Uvicorn, Leaflet, OpenStreetMap.
The initial code was generated with Claude (Anthropic).