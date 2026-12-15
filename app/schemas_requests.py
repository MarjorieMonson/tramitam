"""Esquemas Pydantic v2 de solicitudes de trámite y métricas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

RequestStatus = Literal[
    "recibida",
    "en_revision",
    "requiere_informacion",
    "en_proceso",
    "resuelta",
    "cerrada",
    "rechazada",
    "cancelada",
]


class RequestCreateIn(BaseModel):
    """Datos para registrar una solicitud de trámite."""

    student_id: str = Field(default="demo-itam", min_length=2, max_length=40)
    student_name: str = Field(..., min_length=2, max_length=80)
    procedure_id: str = Field(..., min_length=2, max_length=50)
    subject: str = Field(..., min_length=4, max_length=120)
    description: str = Field(default="", max_length=1000)

    @field_validator("student_name", "subject", "description")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class StatusChangeIn(BaseModel):
    """Cambio de estado de una solicitud (lo hace el personal o el propio alumno al cancelar)."""

    status: RequestStatus
    comment: str = Field(default="", max_length=300)

    @field_validator("comment")
    @classmethod
    def strip_comment(cls, value: str) -> str:
        return value.strip()


class RequestEventOut(BaseModel):
    """Entrada del historial de una solicitud."""

    from_status: str | None
    to_status: str
    comment: str
    created_at: str


class RequestOut(BaseModel):
    """Solicitud con folio, estado actual, transiciones permitidas e historial."""

    id: int
    folio: str
    student_id: str
    student_name: str
    procedure_id: str
    procedure_name: str
    department: str
    subject: str
    description: str
    status: RequestStatus
    allowed_transitions: list[RequestStatus]
    is_final: bool
    created_at: str
    updated_at: str
    history: list[RequestEventOut]


class CountItemOut(BaseModel):
    """Par etiqueta/cantidad para gráficas."""

    key: str
    label: str
    count: int


class MetricsOut(BaseModel):
    """Indicadores de uso para el panel de métricas."""

    total_requests: int
    open_requests: int
    resolved_requests: int
    resolution_rate: float
    total_appointments: int
    by_status: list[CountItemOut]
    by_procedure: list[CountItemOut]
