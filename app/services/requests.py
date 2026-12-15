"""Lógica de negocio de solicitudes: folios, máquina de estados, historial y métricas."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

from app.schemas_requests import (
    CountItemOut,
    MetricsOut,
    RequestCreateIn,
    RequestEventOut,
    RequestOut,
    StatusChangeIn,
)
from app.services.appointments import ResourceNotFoundError

INITIAL_STATUS = "recibida"

# Máquina de estados: estado actual -> estados a los que se puede pasar.
TRANSITIONS: dict[str, tuple[str, ...]] = {
    "recibida": ("en_revision", "cancelada"),
    "en_revision": ("requiere_informacion", "en_proceso", "rechazada", "cancelada"),
    "requiere_informacion": ("en_revision", "cancelada"),
    "en_proceso": ("requiere_informacion", "resuelta"),
    "resuelta": ("cerrada",),
    "cerrada": (),
    "rechazada": (),
    "cancelada": (),
}
FINAL_STATUSES = frozenset(state for state, targets in TRANSITIONS.items() if not targets)

STATUS_LABELS: dict[str, str] = {
    "recibida": "Recibida",
    "en_revision": "En revisión",
    "requiere_informacion": "Requiere información",
    "en_proceso": "En proceso",
    "resuelta": "Resuelta",
    "cerrada": "Cerrada",
    "rechazada": "Rechazada",
    "cancelada": "Cancelada",
}


class InvalidTransitionError(Exception):
    """Se intentó un cambio de estado que la máquina de estados no permite."""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def can_transition(current: str, target: str) -> bool:
    """Indica si `current -> target` es una transición válida."""
    return target in TRANSITIONS.get(current, ())


def _history(conn: sqlite3.Connection, request_id: int) -> list[RequestEventOut]:
    rows = conn.execute(
        """
        SELECT from_status, to_status, comment, created_at
        FROM request_events WHERE request_id = ? ORDER BY id ASC
        """,
        (request_id,),
    ).fetchall()
    return [RequestEventOut(**dict(row)) for row in rows]


def _to_out(conn: sqlite3.Connection, row: sqlite3.Row) -> RequestOut:
    data = dict(row)
    status = data["status"]
    return RequestOut(
        **data,
        allowed_transitions=list(TRANSITIONS[status]),
        is_final=status in FINAL_STATUSES,
        history=_history(conn, data["id"]),
    )


_SELECT = """
    SELECT r.id, r.folio, r.student_id, r.student_name, r.procedure_id,
           p.name AS procedure_name, p.department, r.subject, r.description,
           r.status, r.created_at, r.updated_at
    FROM requests r
    JOIN procedures p ON p.id = r.procedure_id
"""


def create_request(conn: sqlite3.Connection, payload: RequestCreateIn) -> RequestOut:
    """Registra una solicitud en estado `recibida` y le asigna un folio `SOL-AAAA-NNNN`."""
    exists = conn.execute("SELECT 1 FROM procedures WHERE id = ?", (payload.procedure_id,)).fetchone()
    if exists is None:
        raise ResourceNotFoundError(f"No existe el trámite '{payload.procedure_id}'.")

    now = _now()
    cursor = conn.execute(
        """
        INSERT INTO requests (folio, student_id, student_name, procedure_id, subject,
                              description, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            f"TEMP-{now}",
            payload.student_id,
            payload.student_name,
            payload.procedure_id,
            payload.subject,
            payload.description,
            INITIAL_STATUS,
            now,
            now,
        ),
    )
    request_id = cursor.lastrowid
    folio = f"SOL-{datetime.now(UTC).year}-{request_id:04d}"
    conn.execute("UPDATE requests SET folio = ? WHERE id = ?", (folio, request_id))
    conn.execute(
        "INSERT INTO request_events (request_id, from_status, to_status, comment, created_at) "
        "VALUES (?, NULL, ?, 'Solicitud registrada.', ?)",
        (request_id, INITIAL_STATUS, now),
    )
    return get_request(conn, folio)


def get_request(conn: sqlite3.Connection, folio: str) -> RequestOut:
    """Devuelve una solicitud por folio (sin distinguir mayúsculas)."""
    row = conn.execute(_SELECT + " WHERE r.folio = ?", (folio.strip().upper(),)).fetchone()
    if row is None:
        raise ResourceNotFoundError(f"No se encontró la solicitud con folio '{folio}'.")
    return _to_out(conn, row)


def list_requests(
    conn: sqlite3.Connection,
    student_id: str | None = None,
    status: str | None = None,
) -> list[RequestOut]:
    """Lista solicitudes, de la más reciente a la más antigua, con filtros opcionales."""
    clauses: list[str] = []
    params: list[str] = []
    if student_id:
        clauses.append("r.student_id = ?")
        params.append(student_id)
    if status:
        clauses.append("r.status = ?")
        params.append(status)
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(f"{_SELECT}{where} ORDER BY r.id DESC", params).fetchall()
    return [_to_out(conn, row) for row in rows]


def change_status(conn: sqlite3.Connection, folio: str, change: StatusChangeIn) -> RequestOut:
    """Cambia el estado de una solicitud validando la máquina de estados y guarda el historial."""
    current = get_request(conn, folio)
    if not can_transition(current.status, change.status):
        allowed = ", ".join(TRANSITIONS[current.status]) or "ninguno (estado final)"
        raise InvalidTransitionError(
            f"No se puede pasar de '{current.status}' a '{change.status}'. Estados permitidos: {allowed}."
        )

    now = _now()
    conn.execute(
        "UPDATE requests SET status = ?, updated_at = ? WHERE id = ?",
        (change.status, now, current.id),
    )
    conn.execute(
        "INSERT INTO request_events (request_id, from_status, to_status, comment, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (current.id, current.status, change.status, change.comment, now),
    )
    return get_request(conn, current.folio)


def get_metrics(conn: sqlite3.Connection) -> MetricsOut:
    """Calcula los indicadores del panel de métricas."""
    total = conn.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
    by_status_rows = dict(conn.execute("SELECT status, COUNT(*) FROM requests GROUP BY status").fetchall())
    by_status = [
        CountItemOut(key=key, label=label, count=by_status_rows.get(key, 0))
        for key, label in STATUS_LABELS.items()
    ]
    by_procedure = [
        CountItemOut(key=row["id"], label=row["name"], count=row["total"])
        for row in conn.execute(
            """
            SELECT p.id, p.name, COUNT(r.id) AS total
            FROM procedures p LEFT JOIN requests r ON r.procedure_id = p.id
            GROUP BY p.id ORDER BY total DESC, p.name ASC
            """
        ).fetchall()
    ]
    resolved = by_status_rows.get("resuelta", 0) + by_status_rows.get("cerrada", 0)
    open_count = total - sum(by_status_rows.get(s, 0) for s in FINAL_STATUSES)
    appointments = conn.execute("SELECT COUNT(*) FROM appointments WHERE status = 'confirmada'").fetchone()[0]
    return MetricsOut(
        total_requests=total,
        open_requests=open_count,
        resolved_requests=resolved,
        resolution_rate=round(resolved / total, 4) if total else 0.0,
        total_appointments=appointments,
        by_status=by_status,
        by_procedure=by_procedure,
    )
