"""Conexión, esquema e inicialización de SQLite para TrámITAM."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.requests_db import ensure_requests_schema

DEFAULT_STUDENT_ID = "demo-itam"

SEED_PROCEDURES: list[tuple[str, str, str, str, int, str]] = [
    (
        "inscripcion",
        "Inscripción y ajuste de materias",
        "Dirección Escolar",
        "Aclaración de cupos, altas, bajas extemporáneas y empalmes de inscripción.",
        30,
        "Edificio A · Ventanilla 2 (Río Hondo)",
    ),
    (
        "colegiatura",
        "Pago de colegiatura y becas",
        "Tesorería y Ayuda Financiera",
        "Convenios de pago, estados de cuenta, recargos y renovación de beca.",
        30,
        "Edificio B · Planta Baja",
    ),
    (
        "servicios-escolares",
        "Constancias, kardex y certificados",
        "Servicios Escolares",
        "Emisión y recolección de constancias oficiales, certificados parciales o historiales.",
        30,
        "Edificio A · Ventanilla 1 (Río Hondo)",
    ),
    (
        "titulacion",
        "Revisión de egresado y titulación",
        "Coordinación Académica",
        "Validación de créditos, servicio social y programación de examen profesional.",
        30,
        "Sala de Coordinación · Piso 2",
    ),
]

SEED_CLASS_SCHEDULES: list[tuple[str, str, int, str, str]] = [
    (DEFAULT_STUDENT_ID, "Cálculo II", 0, "09:00", "10:30"),
    (DEFAULT_STUDENT_ID, "Estructuras de Datos", 0, "12:00", "13:30"),
    (DEFAULT_STUDENT_ID, "Ingeniería de Software", 1, "10:00", "11:30"),
    (DEFAULT_STUDENT_ID, "Bases de Datos", 1, "13:00", "14:30"),
    (DEFAULT_STUDENT_ID, "Cálculo II", 2, "09:00", "10:30"),
    (DEFAULT_STUDENT_ID, "Estructuras de Datos", 2, "12:00", "13:30"),
    (DEFAULT_STUDENT_ID, "Ingeniería de Software", 3, "10:00", "11:30"),
    (DEFAULT_STUDENT_ID, "Economía I", 4, "11:00", "13:00"),
]


def get_db_path() -> str:
    """Devuelve la ruta configurada para la base de datos SQLite."""
    return os.getenv("TRAMITAM_DB", "tramitam.db")


@contextmanager
def get_connection(db_path: str | None = None) -> Iterator[sqlite3.Connection]:
    """Abre una conexión SQLite con filas tipo diccionario y llaves foráneas activas."""
    resolved = db_path or get_db_path()
    if resolved != ":memory:":
        Path(resolved).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(resolved, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | None = None) -> None:
    """Crea las tablas necesarias e inserta datos semilla si la base es nueva."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS procedures (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                description TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL DEFAULT 30,
                location TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS class_schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                course_name TEXT NOT NULL,
                day_of_week INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 4),
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                folio TEXT NOT NULL UNIQUE,
                student_id TEXT NOT NULL,
                student_name TEXT NOT NULL,
                procedure_id TEXT NOT NULL REFERENCES procedures(id),
                appointment_date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'confirmada',
                created_at TEXT NOT NULL
            );
            """
        )
        ensure_requests_schema(conn)

        existing_procedures = conn.execute("SELECT COUNT(*) FROM procedures").fetchone()[0]
        if existing_procedures == 0:
            conn.executemany(
                """
                INSERT INTO procedures (id, name, department, description, duration_minutes, location)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                SEED_PROCEDURES,
            )

        existing_classes = conn.execute(
            "SELECT COUNT(*) FROM class_schedules WHERE student_id = ?",
            (DEFAULT_STUDENT_ID,),
        ).fetchone()[0]
        if existing_classes == 0 and existing_procedures == 0:
            conn.executemany(
                """
                INSERT INTO class_schedules (student_id, course_name, day_of_week, start_time, end_time)
                VALUES (?, ?, ?, ?, ?)
                """,
                SEED_CLASS_SCHEDULES,
            )
