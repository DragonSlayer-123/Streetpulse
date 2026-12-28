"""PostgreSQL + PostGIS schema and connection handling."""
import os

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/streetpulse"
)

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE TABLE IF NOT EXISTS issues (
    id SERIAL PRIMARY KEY,
    category TEXT NOT NULL,
    geom GEOGRAPHY(Point, 4326) NOT NULL,
    status TEXT NOT NULL DEFAULT 'open'
        CHECK (status IN ('open', 'in_progress', 'fixed')),
    ward INTEGER,
    created_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    issue_id INTEGER NOT NULL REFERENCES issues(id),
    description TEXT NOT NULL,
    severity INTEGER NOT NULL CHECK (severity BETWEEN 1 AND 5),
    photo TEXT,
    created_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE IF NOT EXISTS status_history (
    id SERIAL PRIMARY KEY,
    issue_id INTEGER NOT NULL REFERENCES issues(id),
    status TEXT NOT NULL,
    changed_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_issues_geom ON issues USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_reports_issue ON reports(issue_id);
"""


def db():
    """Use as `with db() as c`: commits on success, rolls back on error, then closes."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    with db() as c:
        c.execute(SCHEMA)
