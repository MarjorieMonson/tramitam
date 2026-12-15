"""Esquema SQLite de las solicitudes de trámite (tablas `requests` y `request_events`)."""

from __future__ import annotations

import sqlite3

REQUESTS_DDL = """
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    folio TEXT NOT NULL UNIQUE,
    student_id TEXT NOT NULL,
    student_name TEXT NOT NULL,
    procedure_id TEXT NOT NULL REFERENCES procedures(id),
    subject TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'recibida',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS request_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL REFERENCES requests(id) ON DELETE CASCADE,
    from_status TEXT,
    to_status TEXT NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_requests_student ON requests(student_id);
CREATE INDEX IF NOT EXISTS idx_request_events_request ON request_events(request_id);
"""


def ensure_requests_schema(conn: sqlite3.Connection) -> None:
    """Crea las tablas de solicitudes si todavía no existen."""
    conn.executescript(REQUESTS_DDL)
