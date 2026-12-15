"""PRUEBA 1 (unitaria): el asistente identifica el trámite correcto a partir de lenguaje natural."""
import pytest

from app.assistant import Asistente


@pytest.mark.parametrize("pregunta,esperado", [
    ("¿Cómo doy de baja una materia?", "baja"),
    ("Necesito una constancia para mi visa", "constancia"),
    ("Perdí mi credencial, ¿qué hago?", "credencial"),
    ("¿Cuántas horas de servicio social debo hacer?", "servicio_social"),
    ("Quiero revalidar materias de mi intercambio", "intercambio"),
    ("¿Dónde pido mi kárdex con calificaciones?", "kardex"),
])
def test_identifica_tramite(pregunta, esperado, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = Asistente().responder(pregunta)
    assert r["tramite_id"] == esperado
    assert r["modo"] == "base"


def test_pregunta_fuera_de_dominio_sugiere_cita(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = Asistente().responder("¿Quién ganó el partido de ayer?")
    assert r["tramite_id"] is None
    assert r["sugerir_cita"] is True


def test_si_falla_la_ia_responde_con_la_base(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "clave-falsa")
    a = Asistente()
    monkeypatch.setattr(a, "_llm", lambda *_: (_ for _ in ()).throw(TimeoutError()))
    r = a.responder("constancia de estudios")
    assert r["tramite_id"] == "constancia" and "constancia" in r["respuesta"].lower()
