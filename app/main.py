"""Punto de entrada FastAPI para TrámITAM."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date

from fastapi import FastAPI, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware

from app.db import DEFAULT_STUDENT_ID, get_connection, init_db
from app.routers.requests import router as requests_router
from app.schemas import (
    AppointmentCreateIn,
    AppointmentOut,
    AvailabilityResponseOut,
    ChatIn,
    ChatOut,
    ChatTopicOut,
    ClassBlockOut,
    ProcedureOut,
    ScheduleUpdateIn,
)
from app.services.appointments import (
    AppointmentConflictError,
    AppointmentValidationError,
    ResourceNotFoundError,
    cancel_appointment,
    create_appointment,
    get_availability,
    list_appointments,
    list_procedures,
    list_student_classes,
    replace_student_classes,
)
from app.services.chatbot import responder, temas_sugeridos


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Inicializa la base de datos SQLite al arrancar la aplicación."""
    init_db()
    yield


app = FastAPI(
    title="TrámITAM API",
    version="1.0.0",
    description="API de TrámITAM: chatbot de trámites escolares 24/7 y agendamiento de citas sin empalmes.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(requests_router)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Verifica que el servicio esté activo."""
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatOut)
def chat(payload: ChatIn) -> ChatOut:
    """Responde una duda de trámites con la base de conocimiento (y Claude Haiku si hay API key)."""
    return ChatOut(**responder(payload.mensaje))


@app.get("/api/chat/topics", response_model=list[ChatTopicOut])
def chat_topics() -> list[ChatTopicOut]:
    """Devuelve los trámites que conoce el chatbot, para sugerir preguntas rápidas."""
    return [ChatTopicOut(**tema) for tema in temas_sugeridos()]


@app.get("/api/procedures", response_model=list[ProcedureOut])
def get_procedures() -> list[ProcedureOut]:
    """Devuelve el catálogo de trámites que permiten agendar cita."""
    with get_connection() as conn:
        return list_procedures(conn)


@app.get("/api/schedule", response_model=list[ClassBlockOut])
def get_schedule(
    student_id: str = Query(default=DEFAULT_STUDENT_ID, min_length=2, max_length=40),
) -> list[ClassBlockOut]:
    """Devuelve el horario semanal de clases del alumno."""
    with get_connection() as conn:
        return list_student_classes(conn, student_id)


@app.put("/api/schedule", response_model=list[ClassBlockOut])
def update_schedule(
    payload: ScheduleUpdateIn,
    student_id: str = Query(default=DEFAULT_STUDENT_ID, min_length=2, max_length=40),
) -> list[ClassBlockOut]:
    """Actualiza el horario semanal de clases del alumno."""
    with get_connection() as conn:
        return replace_student_classes(conn, student_id, payload.classes)


@app.get("/api/appointments/availability", response_model=AvailabilityResponseOut)
def read_availability(
    procedure_id: str = Query(..., min_length=2),
    target_date: date = Query(..., alias="date"),
    student_id: str = Query(default=DEFAULT_STUDENT_ID, min_length=2, max_length=40),
) -> AvailabilityResponseOut:
    """Calcula horarios disponibles considerando clases del alumno y citas ya reservadas."""
    try:
        with get_connection() as conn:
            return get_availability(conn, procedure_id, target_date, student_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.get("/api/appointments", response_model=list[AppointmentOut])
def read_appointments(
    student_id: str = Query(default=DEFAULT_STUDENT_ID, min_length=2, max_length=40),
) -> list[AppointmentOut]:
    """Lista las citas confirmadas del alumno."""
    with get_connection() as conn:
        return list_appointments(conn, student_id)


@app.post("/api/appointments", response_model=AppointmentOut, status_code=status.HTTP_201_CREATED)
def book_appointment(payload: AppointmentCreateIn) -> AppointmentOut:
    """Agenda una nueva cita verificando cero empalmes con el horario de clases."""
    try:
        with get_connection() as conn:
            return create_appointment(conn, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except AppointmentValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except AppointmentConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@app.delete("/api/appointments/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(
    appointment_id: int,
    student_id: str = Query(default=DEFAULT_STUDENT_ID, min_length=2, max_length=40),
) -> Response:
    """Cancela una cita previamente agendada."""
    try:
        with get_connection() as conn:
            cancel_appointment(conn, appointment_id, student_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
