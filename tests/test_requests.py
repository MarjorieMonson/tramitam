"""Pruebas de solicitudes: folios, máquina de estados, historial y métricas."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.requests import FINAL_STATUSES, TRANSITIONS, can_transition


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("TRAMITAM_DB", str(tmp_path / "test_requests.db"))
    with TestClient(app) as test_client:
        yield test_client


def _create(client: TestClient, **overrides) -> dict:
    payload = {
        "student_name": "Ana Pérez",
        "procedure_id": "servicios-escolares",
        "subject": "Constancia de estudios",
        "description": "Para trámite de beca.",
    } | overrides
    response = client.post("/api/requests", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _move(client: TestClient, folio: str, new_status: str, comment: str = ""):
    return client.patch(f"/api/requests/{folio}/status", json={"status": new_status, "comment": comment})


def test_create_request_returns_folio_and_initial_state(client: TestClient) -> None:
    created = _create(client)
    assert created["folio"].startswith("SOL-") and created["folio"].endswith("0001")
    assert created["status"] == "recibida"
    assert created["allowed_transitions"] == ["en_revision", "cancelada"]
    assert created["is_final"] is False
    assert len(created["history"]) == 1


def test_create_request_validates_procedure_and_fields(client: TestClient) -> None:
    unknown = client.post(
        "/api/requests",
        json={"student_name": "Ana", "procedure_id": "no-existe", "subject": "Algo válido"},
    )
    assert unknown.status_code == 404
    short = client.post(
        "/api/requests",
        json={"student_name": "Ana", "procedure_id": "inscripcion", "subject": "ab"},
    )
    assert short.status_code == 422


def test_full_happy_path_records_history(client: TestClient) -> None:
    folio = _create(client)["folio"]
    for step in ("en_revision", "en_proceso", "resuelta", "cerrada"):
        response = _move(client, folio, step, f"paso {step}")
        assert response.status_code == 200, response.text
    final = client.get(f"/api/requests/{folio.lower()}").json()
    assert final["status"] == "cerrada"
    assert final["is_final"] is True
    assert [e["to_status"] for e in final["history"]] == [
        "recibida", "en_revision", "en_proceso", "resuelta", "cerrada",
    ]


def test_invalid_transition_is_rejected_with_409(client: TestClient) -> None:
    folio = _create(client)["folio"]
    response = _move(client, folio, "resuelta")
    assert response.status_code == 409
    assert client.get(f"/api/requests/{folio}").json()["status"] == "recibida"


def test_final_states_cannot_change(client: TestClient) -> None:
    folio = _create(client)["folio"]
    assert _move(client, folio, "cancelada", "Ya no la necesito").status_code == 200
    assert _move(client, folio, "en_revision").status_code == 409


def test_unknown_folio_returns_404(client: TestClient) -> None:
    assert client.get("/api/requests/SOL-2026-9999").status_code == 404
    assert _move(client, "SOL-2026-9999", "en_revision").status_code == 404


def test_list_filters_by_student_and_status(client: TestClient) -> None:
    first = _create(client)["folio"]
    _create(client, student_id="otro-alumno", student_name="Luis Gómez")
    _move(client, first, "en_revision")
    assert len(client.get("/api/requests").json()) == 1
    assert len(client.get("/api/requests", params={"student_id": "otro-alumno"}).json()) == 1
    assert client.get("/api/requests", params={"status": "recibida"}).json() == []
    assert len(client.get("/api/requests", params={"status": "en_revision"}).json()) == 1
    assert client.get("/api/requests", params={"status": "inventado"}).status_code == 422


def test_metrics_counts(client: TestClient) -> None:
    a = _create(client)["folio"]
    _create(client, procedure_id="inscripcion", subject="Ajuste de materias")
    for step in ("en_revision", "en_proceso", "resuelta"):
        _move(client, a, step)
    metrics = client.get("/api/metrics").json()
    assert metrics["total_requests"] == 2
    assert metrics["open_requests"] == 2
    assert metrics["resolved_requests"] == 1
    assert metrics["resolution_rate"] == 0.5
    by_status = {item["key"]: item["count"] for item in metrics["by_status"]}
    assert by_status["resuelta"] == 1 and by_status["recibida"] == 1


def test_state_machine_is_consistent() -> None:
    assert all(target in TRANSITIONS for targets in TRANSITIONS.values() for target in targets)
    assert FINAL_STATUSES == {"cerrada", "rechazada", "cancelada"}
    assert can_transition("recibida", "en_revision")
    assert not can_transition("cerrada", "recibida")
