"""StreetPulse: report, merge and prioritise street problems."""
from datetime import datetime, timezone

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from db import db, init_db
from services import distance_m, save_photo

MERGE_RADIUS_M = 50
CATEGORIES = {"pothole", "streetlight", "drain", "garbage", "other"}

init_db()
app = FastAPI(title="StreetPulse")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/reports", status_code=201)
def create_report(
    category: str = Form(...),
    lat: float = Form(..., ge=-90, le=90),
    lng: float = Form(..., ge=-180, le=180),
    description: str = Form(..., min_length=3, max_length=500),
    severity: int = Form(..., ge=1, le=5),
    ward: int | None = Form(None, ge=1, le=99),
    photo: UploadFile | None = File(None),
):
    if category not in CATEGORIES:
        raise HTTPException(422, "Unknown category")
    filename = save_photo(photo) if photo and photo.filename else None
    now = datetime.now(timezone.utc).isoformat()
    with db() as c:
        c.execute("BEGIN IMMEDIATE")  # stops two requests creating duplicates
        rows = c.execute(
            "SELECT * FROM issues WHERE category = ? AND status != 'fixed'", (category,)
        ).fetchall()
        near = [(distance_m(lat, lng, r["lat"], r["lng"]), r["id"]) for r in rows]
        near = [n for n in near if n[0] <= MERGE_RADIUS_M]
        if near:
            issue_id, merged = min(near)[1], True
        else:
            issue_id = c.execute(
                "INSERT INTO issues (category, lat, lng, ward, created_at) VALUES (?,?,?,?,?)",
                (category, lat, lng, ward, now),
            ).lastrowid
            c.execute(
                "INSERT INTO status_history (issue_id, status, changed_at) VALUES (?,'open',?)",
                (issue_id, now),
            )
            merged = False
        c.execute(
            "INSERT INTO reports (issue_id, description, severity, photo, created_at) "
            "VALUES (?,?,?,?,?)",
            (issue_id, description, severity, filename, now),
        )
        c.execute("COMMIT")
    return {"issue_id": issue_id, "merged": merged}