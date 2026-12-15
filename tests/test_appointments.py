"""Pruebas de disponibilidad, validación anti-empalmes y citas en SQLite."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_tramitam.db"
    monkeypatch.setenv("TRAMITAM_DB", str(db_file))
    with TestClient(app) as test_client:
        yield test_client


def test_health_and_seeded_procedures(client: TestClient) -> None:
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    procedures = client.get("/api/procedures")
    assert procedures.status_code == 200
    items = procedures.json()
    assert len(items) >= 4
    assert any(item["id"] == "inscripcion" for item in items)


def test_availability_marks_class_conflicts_and_exact_boundaries(client: TestClient) -> None:
    # 2026-12-15 es martes (day_of_week=1): Ingeniería de Software 10:00-11:30
    response = client.get(
        "/api/appointments/availability",
        params={"procedure_id": "inscripcion", "date": "2026-12-15"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["is_business_day"] is True

    slots_by_start = {slot["start_time"]: slot for slot in data["slots"]}
    # Límites exactos antes y después de la clase deben estar libres
    assert slots_by_start["09:30"]["status"] == "available"
    assert slots_by_start["11:30"]["status"] == "available"
    # Bloques dentro de 10:00-11:30 deben marcar conflicto
    assert slots_by_start["10:00"]["status"] == "class_conflict"
    assert slots_by_start["10:30"]["status"] == "class_conflict"
    assert slots_by_start["11:00"]["status"] == "class_conflict"
    assert slots_by_start["10:00"]["conflict_course"] == "Ingeniería de Software"


def test_weekend_returns_non_business_day(client: TestClient) -> None:
    # 2026-12-19 es sábado
    response = client.get(
        "/api/appointments/availability",
        params={"procedure_id": "inscripcion", "date": "2026-12-19"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["is_business_day"] is False
    assert data["slots"] == []


def test_book_appointment_and_prevent_conflicts(client: TestClient) -> None:
    # Lunes 2026-12-14 a las 09:00 choca con Cálculo II (09:00-10:30)
    conflict_res = client.post(
        "/api/appointments",
        json={
            "student_id": "demo-itam",
            "student_name": "Sofía Mendoza",
            "procedure_id": "inscripcion",
            "appointment_date": "2026-12-14",
            "start_time": "09:00",
            "notes": "",
        },
    )
    assert conflict_res.status_code == 409
    assert "Cálculo II" in conflict_res.json()["detail"]

    # Lunes 2026-12-14 a las 10:30 está justo al terminar Cálculo II -> válido
    created_res = client.post(
        "/api/appointments",
        json={
            "student_id": "demo-itam",
            "student_name": "Sofía Mendoza",
            "procedure_id": "inscripcion",
            "appointment_date": "2026-12-14",
            "start_time": "10:30",
            "notes": "Ajuste de grupo",
        },
    )
    assert created_res.status_code == 201
    created = created_res.json()
    assert created["folio"].startswith("TRM-2026-")
    assert created["end_time"] == "11:00"

    # Otro alumno no puede reservar la misma ventanilla a la misma hora
    duplicate_res = client.post(
        "/api/appointments",
        json={
            "student_id": "otro-alumno",
            "student_name": "Carlos Ruiz",
            "procedure_id": "inscripcion",
            "appointment_date": "2026-12-14",
            "start_time": "10:30",
            "notes": "",
        },
    )
    assert duplicate_res.status_code == 409

    # Cancelar libera el horario
    delete_res = client.delete(
        f"/api/appointments/{created['id']}",
        params={"student_id": "demo-itam"},
    )
    assert delete_res.status_code == 204

    retry_res = client.post(
        "/api/appointments",
        json={
            "student_id": "otro-alumno",
            "student_name": "Carlos Ruiz",
            "procedure_id": "inscripcion",
            "appointment_date": "2026-12-14",
            "start_time": "10:30",
            "notes": "",
        },
    )
    assert retry_res.status_code == 201


def test_update_schedule_changes_availability_and_rejects_weekend_booking(client: TestClient) -> None:
    update_res = client.put(
        "/api/schedule",
        params={"student_id": "demo-itam"},
        json={
            "classes": [
                {
                    "course_name": "Algoritmos",
                    "day_of_week": 0,
                    "start_time": "15:00",
                    "end_time": "16:30",
                }
            ]
        },
    )
    assert update_res.status_code == 200

    avail_res = client.get(
        "/api/appointments/availability",
        params={"procedure_id": "colegiatura", "date": "2026-12-14"},
    )
    slots_by_start = {slot["start_time"]: slot for slot in avail_res.json()["slots"]}
    # 09:00 ahora está libre porque se reemplazó el horario
    assert slots_by_start["09:00"]["status"] == "available"
    # 15:00 ahora está bloqueado por Algoritmos
    assert slots_by_start["15:00"]["status"] == "class_conflict"
    assert slots_by_start["15:00"]["conflict_course"] == "Algoritmos"

    weekend_book = client.post(
        "/api/appointments",
        json={
            "student_id": "demo-itam",
            "student_name": "Sofía Mendoza",
            "procedure_id": "colegiatura",
            "appointment_date": "2026-12-19",
            "start_time": "10:00",
            "notes": "",
        },
    )
    assert weekend_book.status_code == 400
