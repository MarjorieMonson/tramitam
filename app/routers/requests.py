"""Endpoints REST de solicitudes de trámite y métricas."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.db import DEFAULT_STUDENT_ID, get_connection
from app.schemas_requests import (
    MetricsOut,
    RequestCreateIn,
    RequestOut,
    RequestStatus,
    StatusChangeIn,
)
from app.services import requests as service
from app.services.appointments import ResourceNotFoundError

router = APIRouter(prefix="/api", tags=["solicitudes"])


@router.post("/requests", response_model=RequestOut, status_code=status.HTTP_201_CREATED)
def create_request(payload: RequestCreateIn) -> RequestOut:
    """Registra una solicitud nueva y devuelve su folio."""
    try:
        with get_connection() as conn:
            return service.create_request(conn, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/requests", response_model=list[RequestOut])
def list_requests(
    student_id: str | None = Query(default=DEFAULT_STUDENT_ID, min_length=2, max_length=40),
    status_filter: RequestStatus | None = Query(default=None, alias="status"),
) -> list[RequestOut]:
    """Lista las solicitudes del alumno (o todas si `student_id` va vacío) con filtro por estado."""
    with get_connection() as conn:
        return service.list_requests(conn, student_id, status_filter)


@router.get("/requests/{folio}", response_model=RequestOut)
def read_request(folio: str) -> RequestOut:
    """Consulta una solicitud por folio, con su historial de estados."""
    try:
        with get_connection() as conn:
            return service.get_request(conn, folio)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/requests/{folio}/status", response_model=RequestOut)
def update_request_status(folio: str, payload: StatusChangeIn) -> RequestOut:
    """Cambia el estado de una solicitud respetando la máquina de estados."""
    try:
        with get_connection() as conn:
            return service.change_status(conn, folio, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except service.InvalidTransitionError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get("/metrics", response_model=MetricsOut)
def read_metrics() -> MetricsOut:
    """Indicadores de uso: solicitudes por estado y trámite, tasa de resolución y citas."""
    with get_connection() as conn:
        return service.get_metrics(conn)
