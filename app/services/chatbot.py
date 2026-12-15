"""Chatbot 24/7: conecta el asistente (base de conocimiento + IA opcional) con el agendamiento de citas."""

from __future__ import annotations

from app.assistant import Asistente

# Trámite de la base de conocimiento -> trámite de la tabla `procedures` donde se puede agendar cita.
PROCEDIMIENTO_POR_TRAMITE: dict[str, str] = {
    "constancia": "servicios-escolares",
    "kardex": "servicios-escolares",
    "credencial": "servicios-escolares",
    "intercambio": "servicios-escolares",
    "baja": "inscripcion",
    "pagos": "colegiatura",
    "servicio_social": "titulacion",
    "titulacion": "titulacion",
}
# Si el bot no encuentra el trámite, se sugiere cita con Servicios Escolares.
PROCEDIMIENTO_POR_DEFECTO = "servicios-escolares"

_asistente: Asistente | None = None


def get_asistente() -> Asistente:
    """Crea el asistente una sola vez (carga la base de conocimiento en memoria)."""
    global _asistente
    if _asistente is None:
        _asistente = Asistente()
    return _asistente


def responder(mensaje: str) -> dict:
    """Responde una pregunta y agrega el trámite donde el alumno puede agendar cita."""
    respuesta = get_asistente().responder(mensaje.strip())
    tramite_id = respuesta.get("tramite_id")
    return {
        "respuesta": respuesta["respuesta"],
        "tramite_id": tramite_id,
        "tramite": respuesta.get("tramite"),
        "sugerir_solicitud": respuesta["sugerir_solicitud"],
        "sugerir_cita": respuesta["sugerir_cita"],
        "procedure_id": PROCEDIMIENTO_POR_TRAMITE.get(tramite_id or "", PROCEDIMIENTO_POR_DEFECTO),
        "modo": respuesta["modo"],
        "score": respuesta["score"],
    }


def temas_sugeridos() -> list[dict[str, str]]:
    """Trámites que conoce el bot, para mostrarlos como preguntas rápidas en la interfaz."""
    return get_asistente().base.tramites()
