"""StreetPulse: report, merge and prioritise street problems."""
from fastapi import FastAPI

from db import init_db

init_db()
app = FastAPI(title="StreetPulse")


@app.get("/health")
def health():
    return {"status": "ok"}