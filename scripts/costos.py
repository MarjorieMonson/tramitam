"""Costo de operación de TrámITAM: IA (Claude Haiku) + infraestructura en la nube.

El costo de desarrollo del equipo está en docs/Costos_TramITAM.xlsx.

Ejecutar: python scripts/costos.py
Precios de lista en USD (diciembre 2026); verificar antes de presupuestar.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from estimacion_usuarios import por_mes, resumen  # noqa: E402

TIPO_CAMBIO = 18.0  # MXN por USD (supuesto)

# ---------------- IA: Claude Haiku 5.5 ----------------
PRECIO_INPUT_MTOK = 0.10    # USD por millón de tokens de entrada (prompts <100k)
PRECIO_OUTPUT_MTOK = 0.50   # USD por millón de tokens de salida
TOKENS_IN_MSG = 450         # system prompt (~90) + contexto RAG (~120) + pregunta (~40) + margen
TOKENS_OUT_MSG = 160        # respuesta de máx. 4 oraciones
MARGEN_REINTENTOS = 1.15    # 15% extra por reintentos/errores

# ---------------- Infraestructura mensual (AWS, us-east-1, aprox.) ----------------
INFRA_MENSUAL = {
    "4 microservicios en ECS Fargate (citas, solicitudes, bot, notificaciones; 0.25 vCPU, 0.5 GB)": 36.0,
    "RDS PostgreSQL db.t4g.micro + 20 GB (una base por servicio en la misma instancia)": 16.0,
    "Bus de eventos (EventBridge + SQS)": 1.0,
    "Balanceador de carga / API (ALB)": 18.0,
    "Notificaciones por correo (SES)": 1.0,
    "Logs y monitoreo (CloudWatch)": 8.0,
    "Respaldos, S3 y transferencia": 5.0,
    "Dominio y certificado TLS (prorrateado)": 1.5,
    "Frontend React estático (S3 + CloudFront)": 2.0,
}
# GitHub Actions y GitHub gratis para repositorio académico/organización educativa.

# ---------------- Desarrollo (inversión única) ----------------
INTEGRANTES = 3
SEMANAS = 8
HORAS_SEMANA = 12
COSTO_HORA_MXN = 180  # tarifa junior de referencia (supuesto)
MANTENIMIENTO_HORAS_MES = 10  # actualizar base de conocimiento, bugs


def costo_ia_por_mensaje() -> float:
    return (TOKENS_IN_MSG * PRECIO_INPUT_MTOK + TOKENS_OUT_MSG * PRECIO_OUTPUT_MTOK) / 1e6 * MARGEN_REINTENTOS


def tabla_mensual() -> list[dict]:
    infra = sum(INFRA_MENSUAL.values())
    filas = []
    for m in por_mes():
        ia = m["mensajes_bot"] * costo_ia_por_mensaje()
        filas.append({"mes": m["mes"], "mensajes": m["mensajes_bot"], "ia_usd": ia,
                      "infra_usd": infra, "total_usd": ia + infra})
    return filas


def resumen_costos() -> dict:
    t = tabla_mensual()
    anual_ia = sum(x["ia_usd"] for x in t)
    anual_infra = sum(x["infra_usd"] for x in t)
    desarrollo_mxn = INTEGRANTES * SEMANAS * HORAS_SEMANA * COSTO_HORA_MXN
    mant_anual_mxn = MANTENIMIENTO_HORAS_MES * COSTO_HORA_MXN * 12
    operacion_anual_mxn = (anual_ia + anual_infra) * TIPO_CAMBIO
    usuarios = resumen()
    return {
        "costo_ia_por_mensaje_usd": costo_ia_por_mensaje(),
        "ia_anual_usd": anual_ia,
        "infra_anual_usd": anual_infra,
        "operacion_anual_mxn": operacion_anual_mxn,
        "mantenimiento_anual_mxn": mant_anual_mxn,
        "desarrollo_unico_mxn": desarrollo_mxn,
        "total_anio_1_mxn": desarrollo_mxn + operacion_anual_mxn + mant_anual_mxn,
        "costo_por_usuario_mes_mxn": (operacion_anual_mxn + mant_anual_mxn) / 12 / usuarios["promedio_mau"],
    }


if __name__ == "__main__":
    print(f"Costo IA por mensaje: ${costo_ia_por_mensaje():.6f} USD\n")
    print(f"{'Mes':<5}{'Mensajes':>10}{'IA USD':>10}{'Infra USD':>11}{'Total USD':>11}")
    for x in tabla_mensual():
        print(f"{x['mes']:<5}{x['mensajes']:>10,}{x['ia_usd']:>10.2f}{x['infra_usd']:>11.2f}{x['total_usd']:>11.2f}")
    print()
    for k, v in resumen_costos().items():
        print(f"{k}: {v:,.6f}" if v < 1 else f"{k}: {v:,.2f}")
