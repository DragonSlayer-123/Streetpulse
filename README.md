# StreetPulse
Report street problems on a map, merge duplicates and rank them by urgency.

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    ADMIN_TOKEN=change-me uvicorn main:app --reload
    # PowerShell: $env:ADMIN_TOKEN="change-me"; uvicorn main:app --reload

## Credits
FastAPI, Uvicorn, Leaflet, OpenStreetMap.
The initial code was generated with Claude (Anthropic).