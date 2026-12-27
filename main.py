"""StreetPulse: report, merge and prioritise street problems."""
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from db import db, init_db
from services import UPLOADS, distance_m, priority, save_photo

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")
MERGE_RADIUS_M = 50
CATEGORIES = {"pothole", "streetlight", "drain", "garbage", "other"}

init_db()
app = FastAPI(title="StreetPulse")
app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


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


@app.get("/api/issues")
def list_issues():
    with db() as c:
        rows = c.execute(
            """SELECT i.*, COUNT(r.id) AS report_count, MAX(r.severity) AS severity,
                      (SELECT description FROM reports WHERE issue_id = i.id
                       ORDER BY id LIMIT 1) AS description,
                      (SELECT photo FROM reports WHERE issue_id = i.id
                       AND photo IS NOT NULL ORDER BY id DESC LIMIT 1) AS photo
               FROM issues i JOIN reports r ON r.issue_id = i.id GROUP BY i.id"""
        ).fetchall()
    issues = [
        dict(r, priority=priority(r["report_count"], r["severity"], r["created_at"]))
        for r in rows
    ]
    return sorted(issues, key=lambda i: (i["status"] == "fixed", -i["priority"]))


@app.post("/api/issues/{issue_id}/status")
def set_status(
    issue_id: int,
    status: Literal["in_progress", "fixed"] = Form(...),
    x_admin_token: str = Header(""),
):
    if not ADMIN_TOKEN or not secrets.compare_digest(
        x_admin_token.encode(), ADMIN_TOKEN.encode()
    ):
        raise HTTPException(403, "Invalid admin token")
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT status FROM issues WHERE id = ?", (issue_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Issue not found")
        if row["status"] in (status, "fixed"):
            raise HTTPException(409, "That status change is not allowed")
        c.execute("UPDATE issues SET status = ? WHERE id = ?", (status, issue_id))
        c.execute(
            "INSERT INTO status_history (issue_id, status, changed_at) VALUES (?,?,?)",
            (issue_id, status, datetime.now(timezone.utc).isoformat()),
        )
        c.execute("COMMIT")
    return {"status": status}


@app.get("/api/issues/{issue_id}/history")
def history(issue_id: int):
    with db() as c:
        rows = c.execute(
            "SELECT status, changed_at FROM status_history WHERE issue_id = ? ORDER BY id",
            (issue_id,),
        ).fetchall()
    if not rows:
        raise HTTPException(404, "Issue not found")
    return [dict(r) for r in rows]