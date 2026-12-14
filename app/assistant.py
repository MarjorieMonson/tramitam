"""Asistente conversacional.

Responde con la base de conocimiento: busca el trámite más parecido (TF-IDF) y devuelve su respuesta.
"""
from __future__ import annotations

import os

from .knowledge import BaseConocimiento

SIN_RESPUESTA = (
    "No encontré ese trámite en mi base. Puedes agendar una cita con Servicios Escolares "
    "desde la pestaña 'Citas' y un asesor te ayudará."
)


class Asistente:
    def __init__(self, base: BaseConocimiento | None = None):
        self.base = base or BaseConocimiento()
        self.api_key = os.getenv("ANTHROPIC_API_KEY")

    @property
    def modo(self) -> str:
        return "base"

    def responder(self, pregunta: str) -> dict:
        r = self.base.buscar(pregunta)
        if r is None:
            return {"respuesta": SIN_RESPUESTA, "tramite_id": None, "sugerir_solicitud": False,
                    "sugerir_cita": True, "modo": self.modo, "score": 0.0}
        return {"respuesta": r.respuesta, "tramite_id": r.tramite_id, "tramite": r.tramite,
                "sugerir_solicitud": r.requiere_solicitud, "sugerir_cita": not r.requiere_solicitud,
                "modo": self.modo, "score": r.score}
