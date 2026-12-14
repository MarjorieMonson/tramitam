"""Asistente conversacional.

Modo 1 (sin API key): responde con la base de conocimiento (costo $0).
Modo 2 (ANTHROPIC_API_KEY definida): usa Claude Haiku para redactar una respuesta
natural, restringida al contexto recuperado (RAG) para evitar inventar información.
"""
from __future__ import annotations

import json
import os
import urllib.request

from .knowledge import BaseConocimiento

MODELO = os.getenv("TRAMITAM_MODEL", "claude-haiku-5-5")
API_URL = "https://api.anthropic.com/v1/messages"

PROMPT_SISTEMA = (
    "Eres TrámITAM, asistente de trámites escolares del ITAM. Responde en español, "
    "en máximo 4 oraciones, usando SOLO la información del contexto. Si el contexto no "
    "alcanza, di que no tienes la información y sugiere agendar cita con Servicios Escolares."
)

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
        return "ia" if self.api_key else "base"

    def responder(self, pregunta: str) -> dict:
        r = self.base.buscar(pregunta)
        if r is None:
            return {"respuesta": SIN_RESPUESTA, "tramite_id": None, "sugerir_solicitud": False,
                    "sugerir_cita": True, "modo": self.modo, "score": 0.0}
        texto = r.respuesta
        if self.api_key:
            try:
                texto = self._llm(pregunta, f"{r.tramite}: {r.respuesta}")
            except Exception:  # degradación elegante: si falla la IA, se usa la base
                texto = r.respuesta
        return {"respuesta": texto, "tramite_id": r.tramite_id, "tramite": r.tramite,
                "sugerir_solicitud": r.requiere_solicitud, "sugerir_cita": not r.requiere_solicitud,
                "modo": self.modo, "score": r.score}

    def _llm(self, pregunta: str, contexto: str) -> str:
        cuerpo = {
            "model": MODELO,
            "max_tokens": 300,
            # Haiku 5.5 razona por defecto y esos tokens se cobran como salida;
            # para respuestas cortas con contexto dado no hace falta (ver docs/03_costos.md).
            "thinking": {"type": "disabled"},
            "system": PROMPT_SISTEMA,
            "messages": [{"role": "user", "content": f"Contexto:\n{contexto}\n\nPregunta: {pregunta}"}],
        }
        req = urllib.request.Request(
            API_URL, data=json.dumps(cuerpo).encode(), method="POST",
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        return "".join(b.get("text", "") for b in data.get("content", [])).strip()
