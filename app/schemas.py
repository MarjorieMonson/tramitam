"""Esquemas Pydantic v2 para el API de TrámITAM."""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _to_minutes(hhmm: str) -> int:
    hours, minutes = map(int, hhmm.split(":"))
    return hours * 60 + minutes


class ProcedureOut(BaseModel):
    """Trámite escolar del ITAM que admite cita presencial/administrativa."""

    id: str
    name: str
    department: str
    description: str
    duration_minutes: int
    location: str


class ClassBlockIn(BaseModel):
    """Bloque de clase en el horario semanal del alumno."""

    course_name: str = Field(..., min_length=2, max_length=80)
    day_of_week: int = Field(..., ge=0, le=4, description="0=Lunes ... 4=Viernes")
    start_time: str = Field(..., pattern=TIME_PATTERN.pattern)
    end_time: str = Field(..., pattern=TIME_PATTERN.pattern)

    @model_validator(mode="after")
    def validate_time_range(self) -> ClassBlockIn:
        if _to_minutes(self.start_time) >= _to_minutes(self.end_time):
            raise ValueError("La hora de inicio de la clase debe ser menor que la hora de fin.")
        return self


class ClassBlockOut(ClassBlockIn):
    """Bloque de clase almacenado."""

    id: int
    student_id: str


class ScheduleUpdateIn(BaseModel):
    """Reemplaza el horario semanal completo de un alumno."""

    classes: list[ClassBlockIn]


class AvailabilitySlotOut(BaseModel):
    """Bloque horario evaluado contra clases y citas existentes."""

    start_time: str
    end_time: str
    status: Literal["available", "class_conflict", "occupied"]
    reason: str | None = None
    conflict_course: str | None = None


class AvailabilityResponseOut(BaseModel):
    """Respuesta de disponibilidad para una fecha y trámite."""

    date: date
    procedure_id: str
    is_business_day: bool
    message: str | None = None
    slots: list[AvailabilitySlotOut]


class AppointmentCreateIn(BaseModel):
    """Solicitud para agendar una cita administrativa."""

    student_id: str = Field(default="demo-itam", min_length=2, max_length=40)
    student_name: str = Field(..., min_length=2, max_length=80)
    procedure_id: str = Field(..., min_length=2, max_length=50)
    appointment_date: date
    start_time: str = Field(..., pattern=TIME_PATTERN.pattern)
    notes: str = Field(default="", max_length=300)

    @field_validator("student_name", "notes")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class AppointmentOut(BaseModel):
    """Cita confirmada con folio."""

    id: int
    folio: str
    student_id: str
    student_name: str
    procedure_id: str
    procedure_name: str
    department: str
    location: str
    appointment_date: date
    start_time: str
    end_time: str
    notes: str
    status: str
    created_at: str


class ChatIn(BaseModel):
    """Pregunta del alumno al chatbot."""

    mensaje: str = Field(..., min_length=2, max_length=500)

    @field_validator("mensaje")
    @classmethod
    def strip_mensaje(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Escribe una pregunta de al menos 2 caracteres.")
        return value


class ChatOut(BaseModel):
    """Respuesta del chatbot con el trámite identificado y la acción sugerida."""

    respuesta: str
    tramite_id: str | None = None
    tramite: str | None = None
    sugerir_solicitud: bool
    sugerir_cita: bool
    procedure_id: str = Field(..., description="Trámite de `procedures` donde el alumno puede agendar cita")
    modo: Literal["base", "ia"]
    score: float


class ChatTopicOut(BaseModel):
    """Trámite que conoce el chatbot (para preguntas rápidas)."""

    id: str
    tramite: str
