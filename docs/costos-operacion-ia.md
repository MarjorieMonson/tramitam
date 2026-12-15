# Costo de operación: IA e infraestructura

Complementa el desglose del costo de desarrollo ([Costos_TramITAM.xlsx](Costos_TramITAM.xlsx)) con lo que costaría **operar** la aplicación cada mes, incluida la IA del chatbot.

> Cálculo reproducible: `python scripts/costos.py` (toma el volumen de `scripts/estimacion_usuarios.py`, ver [estimacion-usuarios.md](estimacion-usuarios.md)).
> Precios de lista en USD a diciembre de 2026, aproximados; tipo de cambio supuesto **18 MXN/USD**.

## 1. Costo de IA (chatbot con Claude Haiku 5.5)

El chatbot funciona sin IA (responde con la base de conocimiento, costo $0). Si se configura `ANTHROPIC_API_KEY`, Claude Haiku 5.5 redacta la respuesta usando **solo** el trámite recuperado (RAG), así que cada mensaje es corto y barato.

| Concepto | Valor |
|---|---|
| Precio de entrada | $0.10 USD / millón de tokens |
| Precio de salida | $0.50 USD / millón de tokens |
| Tokens de entrada por mensaje | 450 (instrucciones ~90 + texto del trámite ~120 + pregunta ~40 + margen) |
| Tokens de salida por mensaje | 160 (respuesta de máximo 4 oraciones) |
| Margen por reintentos | +15 % |
| **Costo por mensaje** | (450 × 0.10 + 160 × 0.50) / 10⁶ × 1.15 = **$0.000144 USD** |

Con ≈ 495,000 mensajes al año, la IA cuesta **≈ $71 USD al año** (≈ $1,280 MXN).

**Comparación:** con Claude Sonnet 5.5 ($2 / $10 por millón de tokens) cada mensaje costaría $0.002875, es decir **≈ $1,425 USD al año**, unas 20 veces más, sin una mejora real para respuestas cortas con el contexto ya dado. Por eso se eligió Haiku.

**Cómo se controla el costo de IA** (en `app/assistant.py`):
- `max_tokens = 300` y respuestas de máximo 4 oraciones.
- Razonamiento interno desactivado (`thinking: disabled`): Haiku 5.5 lo activa por defecto y esos tokens se cobran como salida.
- Contexto acotado a un solo trámite (RAG): nunca se manda la base completa.
- Si la IA falla o no hay clave, se responde con la base (costo $0) sin romper el flujo.

## 2. Infraestructura mensual (AWS, arquitectura de microservicios propuesta)

| Servicio | USD/mes |
|---|---:|
| 4 microservicios en ECS Fargate (citas, solicitudes, bot, notificaciones; 0.25 vCPU, 0.5 GB) | 36.00 |
| RDS PostgreSQL db.t4g.micro + 20 GB (una base por servicio en la misma instancia) | 16.00 |
| Bus de eventos (EventBridge + SQS) | 1.00 |
| Balanceador de carga / API (ALB) | 18.00 |
| Notificaciones por correo (SES) | 1.00 |
| Logs y monitoreo (CloudWatch) | 8.00 |
| Respaldos, S3 y transferencia | 5.00 |
| Dominio y certificado TLS (prorrateado) | 1.50 |
| Frontend React estático (S3 + CloudFront) | 2.00 |
| **Total de infraestructura** | **88.50** |

GitHub y GitHub Actions: $0 (plan gratuito / educativo).

## 3. Costo de operación por mes

| Mes | Mensajes al bot | IA (USD) | Infraestructura (USD) | Total (USD) |
|---|---:|---:|---:|---:|
| Ene | 80,192 | 11.53 | 88.50 | 100.03 |
| Feb | 50,976 | 7.33 | 88.50 | 95.83 |
| Mar | 31,336 | 4.50 | 88.50 | 93.00 |
| Abr | 19,024 | 2.73 | 88.50 | 91.23 |
| May | 57,708 | 8.30 | 88.50 | 96.80 |
| Jun | 9,760 | 1.40 | 88.50 | 89.90 |
| Jul | 6,280 | 0.90 | 88.50 | 89.40 |
| Ago | 88,468 | 12.72 | 88.50 | 101.22 |
| Sep | 50,976 | 7.33 | 88.50 | 95.83 |
| Oct | 31,336 | 4.50 | 88.50 | 93.00 |
| Nov | 24,800 | 3.56 | 88.50 | 92.06 |
| Dic | 44,616 | 6.41 | 88.50 | 94.91 |
| **Año** | **495,472** | **71.22** | **1,062.00** | **1,133.22** |

La IA es solo el **6 %** del costo de operación; casi todo es infraestructura fija.

## 4. Indicadores
- **Operación anual:** $1,133.22 USD ≈ **$20,398 MXN**.
- **Costo por usuario activo:** ≈ **$0.97 MXN al mes**, sumando operación y 10 h/mes de mantenimiento ($21,600 MXN al año) entre ≈ 3,600 usuarios.
- **Ahorro estimado:** si el chatbot resuelve el 60 % de ≈ 5,000 consultas mensuales que hoy llegan a ventanilla o por correo, y cada una toma 6 minutos del personal, se liberan ≈ 300 horas al mes (≈ $36,000 MXN al mes a $120 MXN/h).

## 5. Escenario de crecimiento
Si el uso se duplica, solo crece el costo de IA (≈ $142 USD al año): la infraestructura soporta el pico (≈ 7 sesiones simultáneas) con amplio margen. Con microservicios, el servicio con más carga (el bot) puede escalar solo, sin escalar los demás.
