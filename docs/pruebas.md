# Definición de pruebas

Herramienta: **pytest** + `fastapi.testclient` (backend) y `npm run build` con TypeScript estricto (frontend).
Ejecutar: `pytest -v`. Se corren automáticamente en cada Pull Request (ver [devops.md](devops.md)).

Cada prueba usa una base SQLite temporal (`tmp_path`) y quita `ANTHROPIC_API_KEY`, así que no depende de datos reales ni de internet.

## Prueba 1 · Unitaria: el asistente identifica el trámite
| Campo | Detalle |
|---|---|
| Archivo | `tests/test_asistente.py` (complementada por `tests/test_chatbot.py`) |
| Tipo | Unitaria (caja blanca) |
| Caso de uso | CU-01 Consultar al asistente |
| Objetivo | Verificar que el asistente encuentra el trámite correcto a partir de preguntas en lenguaje natural, con o sin acentos, y que sigue respondiendo si falla la IA. |
| Datos de entrada | "¿Cómo doy de baja una materia?", "Necesito una constancia para mi visa", "Perdí mi credencial", "¿Cuántas horas de servicio social debo hacer?", "Quiero revalidar materias de mi intercambio", "¿Dónde pido mi kárdex con calificaciones?" y una pregunta fuera de tema ("¿Quién ganó el partido de ayer?"). |
| Resultado esperado | Cada pregunta devuelve su `tramite_id` (`baja`, `constancia`, `credencial`, …) en modo `base`. La pregunta fuera de tema devuelve `tramite_id = None` y `sugerir_cita = True`. Si la llamada a Claude lanza un error, la respuesta sale de la base de conocimiento (flujo alterno A1 de CU-01). En `test_chatbot.py` se verifica además que `POST /api/chat` sugiere un trámite que sí existe en el catálogo de citas y que un mensaje vacío responde `422` (flujo alterno A3). |
| Criterio de aceptación | El 100 % de los casos pasa. |

## Prueba 2 · Reglas de negocio: citas sin empalmes con el horario de clases
| Campo | Detalle |
|---|---|
| Archivo | `tests/test_appointments.py` |
| Tipo | Integración de reglas de negocio sobre la API (`/api/appointments`, `/api/schedule`) |
| Caso de uso | CU-04 Agendar cita |
| Objetivo | Garantizar que nunca se agende una cita que choque con una clase del alumno o con otra cita en la misma ventanilla. |
| Casos | (a) Lunes 09:00 choca con Cálculo II (09:00–10:30) → **409** con el nombre de la materia. (b) Lunes 10:30, justo al terminar la clase → **201** con folio `TRM-2026-…` (los límites exactos no cuentan como empalme). (c) Otro alumno pide la misma ventanilla a las 10:30 → **409**. (d) Al cancelar, el horario se libera y el otro alumno sí puede agendar → **201**. (e) Al cambiar el horario de clases, la disponibilidad se recalcula. (f) Sábado → sin horarios, y la reserva se rechaza con **400**. |
| Resultado esperado | Los códigos HTTP y el estado de cada bloque (`available`, `class_conflict`, `occupied`) coinciden con lo esperado. |
| Criterio de aceptación | Cero empalmes posibles en todos los casos. |

## Prueba 3 · Integración: ciclo de vida de una solicitud
| Campo | Detalle |
|---|---|
| Archivo | `tests/test_requests.py` |
| Tipo | Integración (caja negra sobre HTTP) + verificación de la máquina de estados |
| Casos de uso | CU-02 Crear solicitud, CU-03 Dar seguimiento, CU-05 Actualizar estado, CU-06 Ver métricas |
| Objetivo | Validar el flujo completo de una solicitud y que solo se permitan las transiciones de la máquina de estados. |
| Pasos | 1. `POST /api/requests` → folio `SOL-…-0001`, estado `recibida`, transiciones permitidas `en_revision` y `cancelada`, historial con 1 evento. 2. Avanzar `en_revision → en_proceso → resuelta → cerrada` → **200** en cada paso y el historial registra los 5 estados en orden. 3. Filtrar `GET /api/requests` por alumno y por estado. 4. `GET /api/metrics` cuenta 2 solicitudes, 2 abiertas, 1 resuelta y tasa de resolución 0.5. |
| Casos negativos | Saltar de `recibida` a `resuelta` → **409** y la solicitud no cambia. Cambiar una solicitud `cancelada` (estado final) → **409**. Trámite inexistente → **404**. Asunto de 2 caracteres → **422**. Folio inexistente → **404**. Filtro con estado inventado → **422**. |
| Criterio de aceptación | Todos los códigos HTTP y estados coinciden, y la tabla `TRANSITIONS` es consistente (todo destino es un estado válido y los finales son `cerrada`, `rechazada` y `cancelada`). |

## Resultado actual
```
$ pytest -q --cov=app
28 passed
```
Cobertura del backend: **96 %** (mínimo exigido en CI: 80 %).

| Suite | Pruebas |
|---|---:|
| `test_asistente.py` | 8 |
| `test_chatbot.py` | 6 |
| `test_appointments.py` | 5 |
| `test_requests.py` | 9 |

## Pruebas adicionales propuestas (siguiente iteración)
- **Frontend:** pruebas de componentes con Vitest + Testing Library (enviar un mensaje al chat, crear una solicitud, agendar desde el botón del bot).
- **Carga:** Locust con 50 usuarios simultáneos (7 veces el pico estimado en [estimacion-usuarios.md](estimacion-usuarios.md)), p95 < 2 s.
- **Usabilidad:** 5 alumnos agendan una cita desde el chatbot sin ayuda en menos de 2 minutos.
- **Calidad de respuestas de IA:** 30 preguntas evaluadas por Servicios Escolares (≥ 90 % correctas).
