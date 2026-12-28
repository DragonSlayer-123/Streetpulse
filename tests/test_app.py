"""Needs a separate test database, because every test empties the tables."""
import os
import tempfile

os.environ.update(
    DATABASE_URL=os.getenv(
        "TEST_DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/streetpulse_test",
    ),
    UPLOAD_DIR=tempfile.mkdtemp(),
    ADMIN_TOKEN="test-token",
)

import pytest
from fastapi.testclient import TestClient

from db import db
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_database():
    with db() as c:
        c.execute("TRUNCATE status_history, reports, issues RESTART IDENTITY")


REPORT = dict(category="pothole", lat=27.7, lng=85.3, description="big hole", severity=3)
ADMIN = {"X-Admin-Token": "test-token"}


def report(**changes):
    return client.post("/api/reports", data={**REPORT, **changes})


def test_nearby_reports_are_merged():
    first = report().json()
    second = report(lat=27.7002).json()  # about 22 m away
    far = report(lat=27.71).json()
    assert second["merged"] and second["issue_id"] == first["issue_id"]
    assert not far["merged"]


def test_bad_input_is_rejected():
    assert report(severity=9).status_code == 422
    assert report(category="dragon").status_code == 422
    bad = client.post("/api/reports", data=REPORT, files={"photo": ("a.jpg", b"not an image")})
    assert bad.status_code == 415


def test_status_workflow_and_history():
    issue = report().json()["issue_id"]
    url = f"/api/issues/{issue}/status"
    assert client.post(url, data={"status": "fixed"}).status_code == 403
    for status in ("in_progress", "fixed"):
        assert client.post(url, data={"status": status}, headers=ADMIN).status_code == 200
    assert client.post(url, data={"status": "in_progress"}, headers=ADMIN).status_code == 409
    history = client.get(f"/api/issues/{issue}/history").json()
    assert [h["status"] for h in history] == ["open", "in_progress", "fixed"]
