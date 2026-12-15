"""Lógica de negocio para disponibilidad y validación anti-empalmes de citas."""

from __future__ import annotations

import sqlite3
from datetime import UTC, date, datetime

from app.schemas import (
    AppointmentCreateIn,
    AppointmentOut,
    AvailabilityResponseOut,
    AvailabilitySlotOut,
    ClassBlockIn,
    ClassBlockOut,
    ProcedureOut,
)

BUSINESS_START_HOUR = 9
BUSINESS_END_HOUR = 17
SLOT_DURATION_MINUTES = 30


class AppointmentConflictError(Exception):
    """Error cuando una cita choca con clases del alumno u otra cita existente."""


class AppointmentValidationError(Exception):
    """Error de validación de fecha, horario o trámite."""


class ResourceNotFoundError(Exception):
    """Error cuando el recurso solicitado no existe."""


def to_minutes(hhmm: str) -> int:
    """Convierte 'HH:MM' a minutos desde medianoche."""
    hours, minutes = map(int, hhmm.split(":"))
    return hours * 60 + minutes


def to_hhmm(total_minutes: int) -> str:
    """Convierte minutos desde medianoche a 'HH:MM'."""
    hours, minutes = divmod(total_minutes, 60)
    return f"{hours:02d}:{minutes:02d}"


def intervals_overlap(start_a: str, end_a: str, start_b: str, end_b: str) -> bool:
    """Retorna True si dos intervalos [inicio, fin) se traslapan.

    Límites exactos (ej. 09:00-10:00 y 10:00-11:00) NO se consideran empalme.
    """
    a0, a1 = to_minutes(start_a), to_minutes(end_a)
    b0, b1 = to_minutes(start_b), to_minutes(end_b)
    return a0 < b1 and a1 > b0


def generate_daily_slots(duration_minutes: int = SLOT_DURATION_MINUTES) -> list[tuple[str, str]]:
    """Genera bloques horarios de atención de lunes a viernes (09:00 a 17:00)."""
    slots: list[tuple[str, str]] = []
    start = BUSINESS_START_HOUR * 60
    end_limit = BUSINESS_END_HOUR * 60
    while start + duration_minutes <= end_limit:
        slots.append((to_hhmm(start), to_hhmm(start + duration_minutes)))
        start += duration_minutes
    return slots


def list_procedures(conn: sqlite3.Connection) -> list[ProcedureOut]:
    """Lista todos los trámites disponibles para agendar cita."""
    rows = conn.execute(
        """
        SELECT id, name, department, description, duration_minutes, location
        FROM procedures
        ORDER BY name ASC
        """
    ).fetchall()
    return [ProcedureOut(**dict(row)) for row in rows]


def list_student_classes(conn: sqlite3.Connection, student_id: str) -> list[ClassBlockOut]:
    """Obtiene el horario semanal del alumno ordenado por día y hora."""
    rows = conn.execute(
        """
        SELECT id, student_id, course_name, day_of_week, start_time, end_time
        FROM class_schedules
        WHERE student_id = ?
        ORDER BY day_of_week ASC, start_time ASC
        """,
        (student_id,),
    ).fetchall()
    return [ClassBlockOut(**dict(row)) for row in rows]


def replace_student_classes(
    conn: sqlite3.Connection,
    student_id: str,
    classes: list[ClassBlockIn],
) -> list[ClassBlockOut]:
    """Reemplaza el horario semanal completo del alumno."""
    conn.execute("DELETE FROM class_schedules WHERE student_id = ?", (student_id,))
    conn.executemany(
        """
        INSERT INTO class_schedules (student_id, course_name, day_of_week, start_time, end_time)
        VALUES (?, ?, ?, ?, ?)
        """,
        [(student_id, item.course_name.strip(), item.day_of_week, item.start_time, item.end_time)
         for item in classes],
    )
    return list_student_classes(conn, student_id)


def _get_procedure_row(conn: sqlite3.Connection, procedure_id: str) -> sqlite3.Row:
    row = conn.execute(
        "SELECT id, name, department, description, duration_minutes, location FROM procedures WHERE id = ?",
        (procedure_id,),
    ).fetchone()
    if row is None:
        raise ResourceNotFoundError(f"No existe el trámite '{procedure_id}'.")
    return row


def get_availability(
    conn: sqlite3.Connection,
    procedure_id: str,
    target_date: date,
    student_id: str,
) -> AvailabilityResponseOut:
    """Evalúa cada horario del día contra las clases del alumno y citas ya registradas."""
    procedure = _get_procedure_row(conn, procedure_id)
    weekday = target_date.weekday()
    if weekday >= 5:
        return AvailabilityResponseOut(
            date=target_date,
            procedure_id=procedure_id,
            is_business_day=False,
            message="Las ventanillas administrativas del ITAM atienden de lunes a viernes.",
            slots=[],
        )

    classes = conn.execute(
        """
        SELECT course_name, start_time, end_time
        FROM class_schedules
        WHERE student_id = ? AND day_of_week = ?
        ORDER BY start_time ASC
        """,
        (student_id, weekday),
    ).fetchall()

    appointments = conn.execute(
        """
        SELECT student_id, procedure_id, start_time, end_time
        FROM appointments
        WHERE appointment_date = ? AND status = 'confirmada'
        """,
        (target_date.isoformat(),),
    ).fetchall()

    evaluated_slots: list[AvailabilitySlotOut] = []
    for slot_start, slot_end in generate_daily_slots(procedure["duration_minutes"]):
        class_match = next(
            (
                cls
                for cls in classes
                if intervals_overlap(slot_start, slot_end, cls["start_time"], cls["end_time"])
            ),
            None,
        )
        if class_match is not None:
            evaluated_slots.append(
                AvailabilitySlotOut(
                    start_time=slot_start,
                    end_time=slot_end,
                    status="class_conflict",
                    reason=(
                        f"Empalme con {class_match['course_name']} "
                        f"({class_match['start_time']}–{class_match['end_time']})"
                    ),
                    conflict_course=class_match["course_name"],
                )
            )
            continue

        proc_occupied = any(
            appt["procedure_id"] == procedure_id
            and intervals_overlap(slot_start, slot_end, appt["start_time"], appt["end_time"])
            for appt in appointments
        )
        if proc_occupied:
            evaluated_slots.append(
                AvailabilitySlotOut(
                    start_time=slot_start,
                    end_time=slot_end,
                    status="occupied",
                    reason="Horario ya reservado en esta ventanilla.",
                )
            )
            continue

        student_occupied = any(
            appt["student_id"] == student_id
            and intervals_overlap(slot_start, slot_end, appt["start_time"], appt["end_time"])
            for appt in appointments
        )
        if student_occupied:
            evaluated_slots.append(
                AvailabilitySlotOut(
                    start_time=slot_start,
                    end_time=slot_end,
                    status="occupied",
                    reason="Ya tienes otra cita confirmada en este horario.",
                )
            )
            continue

        evaluated_slots.append(
            AvailabilitySlotOut(
                start_time=slot_start,
                end_time=slot_end,
                status="available",
            )
        )

    return AvailabilityResponseOut(
        date=target_date,
        procedure_id=procedure_id,
        is_business_day=True,
        slots=evaluated_slots,
    )


def create_appointment(conn: sqlite3.Connection, payload: AppointmentCreateIn) -> AppointmentOut:
    """Registra una cita validando horario hábil, cero empalmes con clases y disponibilidad."""
    procedure = _get_procedure_row(conn, payload.procedure_id)
    if payload.appointment_date.weekday() >= 5:
        raise AppointmentValidationError(
            "Solo se pueden agendar citas en días hábiles (lunes a viernes)."
        )

    valid_slots = dict(generate_daily_slots(procedure["duration_minutes"]))
    if payload.start_time not in valid_slots:
        raise AppointmentValidationError(
            "El horario seleccionado no corresponde a un bloque válido de atención (09:00 a 17:00)."
        )
    end_time = valid_slots[payload.start_time]

    availability = get_availability(
        conn,
        procedure_id=payload.procedure_id,
        target_date=payload.appointment_date,
        student_id=payload.student_id,
    )
    target_slot = next(
        (slot for slot in availability.slots if slot.start_time == payload.start_time),
        None,
    )
    if target_slot is None:
        raise AppointmentValidationError("No se encontró el bloque horario solicitado.")
    if target_slot.status != "available":
        raise AppointmentConflictError(target_slot.reason or "El horario seleccionado no está disponible.")

    created_at = datetime.now(UTC).isoformat(timespec="seconds")
    cursor = conn.execute(
        """
        INSERT INTO appointments (
            folio, student_id, student_name, procedure_id,
            appointment_date, start_time, end_time, notes, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'confirmada', ?)
        """,
        (
            f"TEMP-{datetime.now(UTC).timestamp()}",
            payload.student_id,
            payload.student_name,
            payload.procedure_id,
            payload.appointment_date.isoformat(),
            payload.start_time,
            end_time,
            payload.notes,
            created_at,
        ),
    )
    appointment_id = cursor.lastrowid
    folio = f"TRM-{payload.appointment_date.year}-{appointment_id:04d}"
    conn.execute("UPDATE appointments SET folio = ? WHERE id = ?", (folio, appointment_id))

    row = _fetch_appointment_row(conn, appointment_id)
    assert row is not None
    return _row_to_appointment(row)


def list_appointments(conn: sqlite3.Connection, student_id: str) -> list[AppointmentOut]:
    """Lista las citas confirmadas de un alumno."""
    rows = conn.execute(
        """
        SELECT
            a.id, a.folio, a.student_id, a.student_name, a.procedure_id,
            p.name AS procedure_name, p.department, p.location,
            a.appointment_date, a.start_time, a.end_time, a.notes, a.status, a.created_at
        FROM appointments a
        JOIN procedures p ON p.id = a.procedure_id
        WHERE a.student_id = ?
        ORDER BY a.appointment_date ASC, a.start_time ASC
        """,
        (student_id,),
    ).fetchall()
    return [_row_to_appointment(row) for row in rows]


def cancel_appointment(conn: sqlite3.Connection, appointment_id: int, student_id: str) -> None:
    """Elimina/cancela una cita del alumno."""
    cursor = conn.execute(
        "DELETE FROM appointments WHERE id = ? AND student_id = ?",
        (appointment_id, student_id),
    )
    if cursor.rowcount == 0:
        raise ResourceNotFoundError("No se encontró la cita solicitada.")


def _fetch_appointment_row(conn: sqlite3.Connection, appointment_id: int) -> sqlite3.Row | None:
    return conn.execute(
        """
        SELECT
            a.id, a.folio, a.student_id, a.student_name, a.procedure_id,
            p.name AS procedure_name, p.department, p.location,
            a.appointment_date, a.start_time, a.end_time, a.notes, a.status, a.created_at
        FROM appointments a
        JOIN procedures p ON p.id = a.procedure_id
        WHERE a.id = ?
        """,
        (appointment_id,),
    ).fetchone()


def _row_to_appointment(row: sqlite3.Row) -> AppointmentOut:
    data = dict(row)
    data["appointment_date"] = date.fromisoformat(data["appointment_date"])
    return AppointmentOut(**data)
