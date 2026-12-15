"""Pruebas del chatbot 24/7 integrado a la API (/api/chat)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import chatbot


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("TRAMITAM_DB", str(tmp_path / "test_chat.db"))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(chatbot, "_asistente", None)  # asistente nuevo, sin IA
    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.parametrize(
    ("pregunta", "tramite", "procedimiento"),
    [
        ("¿Cómo doy de baja una materia?", "baja", "inscripcion"),
        ("Necesito una constancia de estudios para mi beca", "constancia", "servicios-escolares"),
        ("¿Cuándo vence el pago de la colegiatura?", "pagos", "colegiatura"),
    ],
)
def test_chat_identifica_tramite_y_sugiere_donde_agendar(
    client: TestClient, pregunta: str, tramite: str, procedimiento: str
) -> None:
    response = client.post("/api/chat", json={"mensaje": pregunta})
    assert response.status_code == 200
    data = response.json()
    assert data["tramite_id"] == tramite
    assert data["procedure_id"] == procedimiento
    assert data["modo"] == "base"
    assert data["respuesta"]


def test_el_procedimiento_sugerido_existe_en_el_catalogo_de_citas(client: TestClient) -> None:
    ids_catalogo = {p["id"] for p in client.get("/api/procedures").json()}
    destinos = set(chatbot.PROCEDIMIENTO_POR_TRAMITE.values()) | {chatbot.PROCEDIMIENTO_POR_DEFECTO}
    assert destinos <= ids_catalogo
    temas = {t["id"] for t in client.get("/api/chat/topics").json()}
    assert temas <= set(chatbot.PROCEDIMIENTO_POR_TRAMITE)


def test_pregunta_fuera_de_dominio_sugiere_cita(client: TestClient) -> None:
    data = client.post("/api/chat", json={"mensaje": "¿Quién ganó el partido de ayer?"}).json()
    assert data["tramite_id"] is None
    assert data["sugerir_cita"] is True
    assert data["procedure_id"] == chatbot.PROCEDIMIENTO_POR_DEFECTO


def test_mensaje_vacio_se_rechaza(client: TestClient) -> None:
    assert client.post("/api/chat", json={"mensaje": "   "}).status_code == 422
