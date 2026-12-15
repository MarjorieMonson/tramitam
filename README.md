# TrámITAM 🎓🤖

Portal web con chatbot integrado para estudiantes del ITAM · *Proyecto Final · Ingeniería de Software · 2026*.

## Objetivo y contexto

**TrámITAM** busca centralizar y agilizar la orientación sobre trámites escolares dentro del ITAM para que los alumnos puedan resolver sus dudas de forma rápida y en cualquier horario, sin depender únicamente de la atención presencial en ventanilla.

La plataforma contempla tres capacidades principales:
- **Resolución de dudas 24/7 mediante chatbot**: responde preguntas frecuentes sobre trámites escolares (inscripción de materias, pago de colegiatura, horarios de inscripción, constancias, bajas, becas, entre otros) a partir de una base de conocimiento institucional y, opcionalmente, apoyo de IA.
- **Gestión y seguimiento de solicitudes**: permite registrar solicitudes de documentos o trámites con folio y consultar su estado.
- **Agendamiento de citas sin empalmes**: cuando un trámite requiere atención directa con personal administrativo del ITAM, el estudiante puede elegir un horario disponible verificando automáticamente que **no interfiera con su horario de clases** ni con citas ya reservadas.

> Este proyecto es una implementación académica y no está orientado a salir a producción real.

## Casos de uso

> Los endpoints citados corresponden al API del proyecto (ver sección [Arquitectura](#arquitectura)).

### 1. Alcance

TrámITAM es un portal web con chatbot que ayuda a los alumnos del ITAM con sus trámites escolares:
resuelve dudas 24/7, registra solicitudes con folio, permite darles seguimiento y agenda citas en
ventanilla **sin empalmes** con el horario de clases. El personal administrativo atiende las solicitudes
y consulta métricas; un administrador mantiene la base de conocimiento del asistente.

Son **7 casos de uso**:

| ID | Caso de uso | Actor principal |
|---|---|---|
| CU-01 | Consultar al asistente | Alumno |
| CU-02 | Crear solicitud | Alumno |
| CU-03 | Dar seguimiento a una solicitud | Alumno |
| CU-04 | Agendar cita | Alumno |
| CU-05 | Actualizar estado de una solicitud | Personal administrativo |
| CU-06 | Ver métricas | Personal administrativo |
| CU-07 | Actualizar la base de conocimiento | Administrador del conocimiento |

### 2. Actores

| Actor | Tipo | Descripción |
|---|---|---|
| **Alumno** | Primario | Estudiante del ITAM que consulta dudas, registra solicitudes, les da seguimiento y agenda citas. |
| **Personal administrativo** | Primario | Empleado de una ventanilla (Servicios Escolares, Tesorería, Coordinación Académica, Dirección Escolar) que atiende solicitudes y revisa indicadores. |
| **Administrador del conocimiento** | Primario | Responsable de mantener actualizadas las respuestas de trámites que usa el chatbot. Puede ser la misma persona que el personal administrativo. |
| **Claude Haiku (API de Anthropic)** | Secundario (sistema externo) | Redacta la respuesta del chatbot a partir de lo que encontró en la base. Es **opcional**: si no hay clave o falla, el sistema responde solo con la base. |

### 3. Diagrama de casos de uso

![Diagrama de casos de uso de TrámITAM](docs/diagrama-casos-de-uso.jpg)

**Relaciones.** CU-02 (crear solicitud) y CU-04 (agendar cita) *extienden* a CU-01: cuando el asistente
reconoce el trámite, ofrece continuar con cualquiera de las dos sin salir del chat. Claude Haiku es un
actor secundario que solo apoya la redacción de CU-01. Los cambios de estado que hace el personal en
CU-05 son los que el alumno consulta en CU-03.

### 4. Especificación de casos de uso

#### CU-01 · Consultar al asistente

| Campo | Descripción |
|---|---|
| **Actor principal** | Alumno. **Secundario:** Claude Haiku. |
| **Objetivo** | Obtener a cualquier hora una respuesta clara sobre un trámite escolar. |
| **Precondiciones** | El portal está disponible. No requiere haber iniciado ninguna solicitud. |
| **Disparador** | El alumno escribe una pregunta o elige una pregunta frecuente en el chat. |
| **Postcondición** | El alumno recibe una respuesta y, si se reconoció el trámite, opciones para continuar. |

**Flujo principal**
1. El alumno abre la pestaña *Asistente 24/7* y escribe su pregunta (`POST /api/chat`).
2. El sistema busca en la base de conocimiento el trámite más parecido (búsqueda TF-IDF).
3. El sistema arma la respuesta con la información encontrada.
4. Si hay clave de Claude Haiku, el sistema le pide redactar la respuesta con esa información.
5. El chat muestra la respuesta, indica su origen (base de conocimiento o IA) y, si se reconoció el trámite, los botones **Crear solicitud** y **Agendar cita**.

**Flujos alternos**
- **A1 · Sin clave de IA o la IA falla (paso 4):** el sistema responde con el texto de la base y el flujo continúa normal; el alumno no nota error.
- **A2 · Pregunta sin coincidencia (paso 2):** el sistema responde que no encontró el trámite, sugiere preguntas frecuentes y ofrece contactar a una ventanilla.
- **A3 · Mensaje vacío o muy largo (paso 1):** el sistema lo rechaza con un mensaje de validación y no consulta nada.
- **A4 · Servidor no disponible:** el chat muestra un mensaje de error en rojo y permite reintentar.
- **A5 · El alumno elige una acción (paso 5):** continúa en CU-02 o CU-04 con el trámite ya precargado.

**Reglas de negocio:** la respuesta se basa solo en la base de conocimiento; la IA nunca agrega trámites que no existan en ella.

---

#### CU-02 · Crear solicitud

| Campo | Descripción |
|---|---|
| **Actor principal** | Alumno. |
| **Objetivo** | Registrar formalmente un trámite y obtener un folio. |
| **Precondiciones** | Existe el trámite en el catálogo (`GET /api/procedures`). |
| **Disparador** | El alumno abre *Solicitudes* o pulsa **Crear solicitud** desde el chat. |
| **Postcondición** | Existe una solicitud en estado **Recibida** con folio `SOL-AAAA-NNNN` y su primer registro en el historial. |

**Flujo principal**
1. El alumno abre el formulario (con el trámite precargado si viene del chat).
2. Captura nombre, trámite, asunto y, opcionalmente, detalles.
3. El sistema valida los datos en el navegador y en el servidor.
4. El sistema guarda la solicitud (`POST /api/requests`) en estado *Recibida* y le asigna folio.
5. La pantalla confirma con el folio visible y la agrega a la lista de seguimiento.

**Flujos alternos**
- **A1 · Datos inválidos (paso 3):** nombre menor a 2 caracteres o asunto menor a 4 → se marca el campo con su mensaje y no se envía (en el API responde `422`).
- **A2 · Trámite inexistente (paso 4):** el API responde `404` y se muestra el error.
- **A3 · Error de red (paso 4):** se conserva lo escrito y se muestra el error para reintentar.

**Reglas de negocio:** toda solicitud nace en *Recibida*; el folio es único y consecutivo.

---

#### CU-03 · Dar seguimiento a una solicitud

| Campo | Descripción |
|---|---|
| **Actor principal** | Alumno. |
| **Objetivo** | Conocer en qué etapa va su solicitud y qué falta. |
| **Precondiciones** | El alumno tiene al menos una solicitud o conoce un folio. |
| **Disparador** | El alumno abre *Solicitudes* o busca un folio. |
| **Postcondición** | El alumno ve estado actual, avance e historial. Si lo desea, puede cancelar. |

**Flujo principal**
1. El sistema lista las solicitudes del alumno, de la más reciente a la más antigua (`GET /api/requests`).
2. El alumno elige una o busca por folio (`GET /api/requests/{folio}`).
3. El sistema muestra estado, barra de avance, historial con fechas y comentarios del personal.

**Flujos alternos**
- **A1 · Folio inexistente (paso 2):** mensaje «No se encontró la solicitud…» (`404`).
- **A2 · No hay solicitudes (paso 1):** estado vacío con invitación a crear la primera.
- **A3 · Estado «Requiere información»:** se destaca un aviso de que el personal espera datos del alumno.
- **A4 · El alumno cancela (después del paso 3):** si el estado lo permite, pulsa **Cancelar solicitud** y pasa a *Cancelada* (`PATCH /api/requests/{folio}/status`). En un estado final no se ofrece.

---

#### CU-04 · Agendar cita

| Campo | Descripción |
|---|---|
| **Actor principal** | Alumno. |
| **Objetivo** | Reservar atención en ventanilla sin chocar con sus clases. |
| **Precondiciones** | El alumno tiene su horario semanal cargado (editable en la misma pantalla). |
| **Disparador** | El alumno abre *Agendar cita* o pulsa **Agendar cita** desde el chat. |
| **Postcondición** | Existe una cita *confirmada* con folio `TRM-AAAA-NNNN`, y ese bloque deja de estar disponible. |

**Flujo principal**
1. El alumno elige el trámite y la fecha.
2. El sistema calcula los bloques de 30 min entre 09:00 y 17:00 y marca cada uno como disponible, empalmado con una clase u ocupado (`GET /api/appointments/availability`).
3. El alumno selecciona un bloque disponible y captura su nombre.
4. El sistema vuelve a validar y registra la cita (`POST /api/appointments`).
5. La pantalla confirma con el folio y la agrega a *Mis citas*.

**Flujos alternos**
- **A1 · Fin de semana (paso 2):** se informa que las ventanillas atienden de lunes a viernes.
- **A2 · Bloque que empalma con una clase (paso 4):** se rechaza con `409` indicando la materia.
- **A3 · Bloque ya reservado, por otra persona o por el mismo alumno (paso 4):** se rechaza con `409`.
- **A4 · Hora fuera de atención o con formato inválido (paso 4):** se rechaza con `400`/`422`.
- **A5 · El alumno cancela una cita:** el bloque se libera (`DELETE /api/appointments/{id}`).

**Reglas de negocio:** un límite exacto (la clase termina a las 10:00 y la cita empieza a las 10:00) **no** es empalme.

---

#### CU-05 · Actualizar estado de una solicitud

| Campo | Descripción |
|---|---|
| **Actor principal** | Personal administrativo. |
| **Objetivo** | Avanzar una solicitud conforme se atiende y dejar constancia. |
| **Precondiciones** | La solicitud existe y no está en un estado final. |
| **Disparador** | El personal revisa una solicitud y decide su siguiente paso. |
| **Postcondición** | La solicitud queda en el nuevo estado y el historial registra quién, cuándo y con qué comentario. |

**Flujo principal**
1. El personal abre la solicitud por folio.
2. El sistema muestra solo los estados a los que se puede pasar desde el actual.
3. El personal elige uno y escribe un comentario opcional.
4. El sistema valida la transición, actualiza el estado y agrega el evento al historial (`PATCH /api/requests/{folio}/status`).
5. El alumno ve el cambio en CU-03.

**Flujos alternos**
- **A1 · Transición no permitida (paso 4):** el API responde `409` con la lista de estados permitidos; la solicitud no cambia.
- **A2 · Solicitud en estado final (paso 2):** no se ofrece ningún cambio.
- **A3 · Folio inexistente (paso 1):** `404`.
- **A4 · Rechazo:** al pasar a *Rechazada*, el comentario explica el motivo para que el alumno lo vea.

#### Máquina de estados de las solicitudes

![Máquina de estados de las solicitudes](docs/maquina-de-estados.png)

<details><summary>Código Mermaid del diagrama</summary>

```mermaid
stateDiagram-v2
    direction LR
    [*] --> recibida: CU-02 crear
    recibida --> en_revision: personal toma el caso
    recibida --> cancelada: alumno cancela

    en_revision --> requiere_informacion: faltan datos o documentos
    en_revision --> en_proceso: documentación completa
    en_revision --> rechazada: no procede
    en_revision --> cancelada: alumno cancela

    requiere_informacion --> en_revision: alumno entrega lo pedido
    requiere_informacion --> cancelada: alumno cancela

    en_proceso --> requiere_informacion: se detecta faltante
    en_proceso --> resuelta: trámite concluido

    resuelta --> cerrada: alumno recibe o confirma

    cerrada --> [*]
    rechazada --> [*]
    cancelada --> [*]
```

</details>

| Estado | Significado | Siguientes estados permitidos | ¿Final? |
|---|---|---|---|
| `recibida` | Registrada, aún sin revisar | `en_revision`, `cancelada` | No |
| `en_revision` | El personal valida los datos | `requiere_informacion`, `en_proceso`, `rechazada`, `cancelada` | No |
| `requiere_informacion` | Se espera algo del alumno | `en_revision`, `cancelada` | No |
| `en_proceso` | Se está elaborando el trámite | `requiere_informacion`, `resuelta` | No |
| `resuelta` | Trámite concluido, pendiente de entrega | `cerrada` | No |
| `cerrada` | Entregado, ciclo completo | — | **Sí** |
| `rechazada` | No procede (con motivo) | — | **Sí** |
| `cancelada` | El alumno desistió | — | **Sí** |

Esta tabla es exactamente la que implementa `TRANSITIONS` en `app/services/requests.py`.

---

#### CU-06 · Ver métricas

| Campo | Descripción |
|---|---|
| **Actor principal** | Personal administrativo. |
| **Objetivo** | Medir la carga de trabajo y la efectividad del servicio. |
| **Precondiciones** | Ninguna; si no hay datos se muestran ceros. |
| **Disparador** | El personal abre la pestaña *Métricas*. |
| **Postcondición** | Se muestran indicadores calculados al momento. |

**Flujo principal**
1. El personal abre *Métricas* (`GET /api/metrics`).
2. El sistema cuenta las solicitudes por estado y por trámite, las abiertas, las resueltas o cerradas, la tasa de resolución y las citas confirmadas.
3. La pantalla muestra tarjetas de indicadores y gráficas de barras.

**Flujos alternos**
- **A1 · Sin solicitudes (paso 2):** todo en cero y tasa de resolución 0 % (sin dividir entre cero).
- **A2 · Error del servidor (paso 1):** mensaje de error en lugar de las gráficas.

**Definiciones:** *abierta* = no está en estado final; *resuelta* = `resuelta` o `cerrada`; *tasa de resolución* = resueltas ÷ total.

---

#### CU-07 · Actualizar la base de conocimiento

| Campo | Descripción |
|---|---|
| **Actor principal** | Administrador del conocimiento. |
| **Objetivo** | Que el chatbot responda con información vigente de cada trámite. |
| **Precondiciones** | Existe la base de conocimiento como datos estructurados editables. |
| **Disparador** | Cambia un requisito, costo, horario o ubicación de un trámite. |
| **Postcondición** | El asistente usa la información nueva a partir del siguiente arranque. |

**Flujo principal**
1. El administrador edita la entrada del trámite en los datos de la base (título, palabras clave, respuesta, requisitos).
2. Ejecuta las pruebas (`pytest`) para comprobar que el chatbot sigue identificando bien los trámites.
3. Integra el cambio mediante un Pull Request revisado por otro integrante.
4. Al desplegar, el sistema recarga la base y reconstruye el índice de búsqueda.

**Flujos alternos**
- **A1 · Entrada con formato inválido (paso 2):** las pruebas fallan y el CI bloquea el merge.
- **A2 · Dos trámites con palabras clave muy parecidas:** la prueba de identificación de trámite detecta la confusión y se ajustan las palabras clave.
- **A3 · Se agrega un trámite nuevo:** además de la base de conocimiento, se da de alta en el catálogo para poder crear solicitudes y citas sobre él.

### 5. Trazabilidad

| Caso de uso | Pantalla | Endpoints | Código |
|---|---|---|---|
| CU-01 | Asistente 24/7 | `POST /api/chat` | `ChatPanel.tsx` |
| CU-02 | Solicitudes (formulario) | `POST /api/requests` | `RequestForm.tsx`, `services/requests.py` |
| CU-03 | Solicitudes (seguimiento) | `GET /api/requests`, `GET /api/requests/{folio}` | `RequestTracker.tsx` |
| CU-04 | Agendar cita | `GET /api/appointments/availability`, `POST`/`DELETE /api/appointments` | `AppointmentBooking.tsx`, `services/appointments.py` |
| CU-05 | Solicitudes (acciones del personal) | `PATCH /api/requests/{folio}/status` | `RequestTracker.tsx`, `services/requests.py` |
| CU-06 | Métricas | `GET /api/metrics` | `MetricsPanel.tsx` |
| CU-07 | — (se edita la base y se despliega) | — | base de conocimiento |

## Arquitectura

### Implementación actual (Arquitectura en capas)

La implementación actual utiliza una **arquitectura en capas** sencilla (`frontend/` en React + TypeScript, capa API REST en FastAPI + Pydantic, capa de servicios con validación anti-empalmes y persistencia local en SQLite). Se eligió este enfoque porque, al ser un proyecto académico que no saldrá a producción, maneja un flujo directo de consulta y registro de datos con muy poca concurrencia, priorizando la claridad del código, la facilidad de pruebas y la ejecución local sin infraestructura adicional.

### Propuesta para entorno real (Microservicios orientada a eventos)

En una implementación real para producción con mayor volumen de alumnos y concurrencia simultánea, el sistema evolucionaría hacia una **arquitectura de microservicios combinada con una arquitectura orientada a eventos**, desacoplando cada módulo principal de la aplicación: **agendar citas**, **realizar solicitudes de documentos** y **consultar al bot del ITAM**.

El siguiente diagrama representa la arquitectura propuesta para el entorno real:

![Arquitectura propuesta de microservicios y eventos](docs/arquitectura-real.png)

En esta propuesta, las interacciones ingresan a través de un **bus de eventos** según el canal utilizado:
- **Desde la página web**: los eventos se enrutan al **Servicio de citas** (con su propia base de datos de citas) o al **Servicio de solicitudes** (con su base de datos de solicitudes).
- **Desde el bot del ITAM**: el sistema clasifica el tipo de solicitud y publica un evento con dos flujos posibles:
  1. **Solicitar información de procedimientos**: consulta directamente la **Base de conocimientos** institucional para responder al alumno.
  2. **Agendar cita**: envía la petición al **Servicio de citas** (`DB de citas`) para verificar disponibilidad. Si existe espacio compatible, emite un evento de **cita agendada exitosamente**; en caso contrario, emite un evento de **fallo al agendar cita**. Ambos resultados pasan al **Servicio de notificaciones** (`DB de notificaciones`), encargado de comunicar la respuesta final al usuario.

## Costos de la aplicación

El costo estimado total de la aplicación es de **$93,256.25**, considerando un equipo integrado por **Desarrollador**, **Senior Dev**, **PM** y **Diseñador** con una duración estimada de **77 días**.

El desglose completo de costos se encuentra en [docs/Costos_TramITAM.xlsx](docs/Costos_TramITAM.xlsx).

![Desglose de costos de la aplicación TrámITAM](docs/costos-tramitam.jpg)

### Costo de operación (incluye IA)

Además del desarrollo, operar la aplicación en la nube costaría ≈ **$1,133 USD al año** (≈ $20,400 MXN):

| Concepto | USD/año |
|---|---:|
| IA del chatbot (Claude Haiku 5.5, ≈ 495,000 mensajes a $0.000144 c/u) | 71.22 |
| Infraestructura AWS para los microservicios propuestos ($88.50/mes) | 1,062.00 |
| **Total de operación** | **1,133.22** |

La IA es solo el 6 % del costo de operación: se usa Haiku (20 veces más barato que Sonnet), se manda solo el trámite encontrado como contexto (RAG), las respuestas se limitan a 4 oraciones y, si no hay clave o la IA falla, el bot responde con la base sin costo. Detalle mes por mes en [docs/costos-operacion-ia.md](docs/costos-operacion-ia.md) (`python scripts/costos.py`).

## Estimado de personas usándola por mes

| Variable | Valor |
|---|---|
| Población | 5,500 alumnos de licenciatura + 1,500 de posgrado + 40 del personal administrativo |
| Adopción | 60 % en licenciatura y 35 % en posgrado → **3,825 usuarios base** |
| Uso | 2.5 sesiones por usuario al mes, 4 mensajes al chatbot por sesión |
| Temporada | factor por mes según el calendario escolar (inscripciones, finales, verano) |

| Mes | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago | Sep | Oct | Nov | Dic |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Personas** | 5,012 | 4,248 | 3,482 | 2,718 | 4,439 | 1,952 | 1,570 | 5,204 | 4,248 | 3,482 | 3,100 | 4,056 |

- **Promedio: ≈ 3,600 personas al mes.** Pico de ≈ 5,200 en agosto (inicio de semestre) y mínimo de ≈ 1,600 en julio.
- ≈ 495,000 mensajes al año al chatbot (base del costo de IA).
- Pico de ≈ 7 sesiones simultáneas.

Supuestos, fórmula y cálculo completo en [docs/estimacion-usuarios.md](docs/estimacion-usuarios.md) (`python scripts/estimacion_usuarios.py`).

## Definición de pruebas

Se definieron 3 pruebas con **pytest**; se ejecutan con `pytest -v` y en cada Pull Request. Hoy pasan **28 pruebas** con **96 %** de cobertura del backend.

| # | Prueba | Tipo | Archivo | Qué garantiza |
|---|---|---|---|---|
| 1 | El asistente identifica el trámite | Unitaria | `tests/test_asistente.py` | Preguntas en lenguaje natural devuelven el trámite correcto; una pregunta fuera de tema sugiere cita; si la IA falla, responde con la base (CU-01). |
| 2 | Citas sin empalmes | Reglas de negocio | `tests/test_appointments.py` | Una cita que choca con una clase o con otra reserva se rechaza con `409`; los límites exactos sí se permiten; cancelar libera el horario; el fin de semana no hay citas (CU-04). |
| 3 | Ciclo de vida de una solicitud | Integración (API) | `tests/test_requests.py` | Folio y estado inicial correctos, recorrido completo hasta `cerrada` con historial, transiciones inválidas y estados finales rechazados con `409`, y métricas correctas (CU-02, CU-03, CU-05, CU-06). |

Además, `tests/test_chatbot.py` verifica que `POST /api/chat` siempre sugiera un trámite que existe en el catálogo de citas. Datos de entrada, casos negativos y criterios de aceptación en [docs/pruebas.md](docs/pruebas.md).

## Prácticas de DevOps

| Práctica | Cómo se aplica |
|---|---|
| Control de versiones | GitHub Flow: `main` protegida, una rama por tarea, Pull Request con revisión de otro integrante, Conventional Commits y merge commit (sin squash). |
| Integración continua | GitHub Actions ([ci.yml](.github/workflows/ci.yml)) en cada PR: `ruff check .`, `pytest` con cobertura mínima de 80 % y `npm run build` del frontend. Si algo falla, no se fusiona. |
| Entrega continua | Al fusionar en `main` se despliega a staging; un tag `vX.Y.Z` con aprobación manual despliega a producción, sin tiempo de caída (rolling) y con rollback al tag anterior. |
| Contenedores e IaC | Cada servicio en una imagen Docker; infraestructura de AWS definida con Terraform; configuración por variables de entorno (`TRAMITAM_DB`, `ANTHROPIC_API_KEY`, `TRAMITAM_MODEL`). |
| Seguridad | Claves en GitHub Secrets y AWS Secrets Manager, nunca en el repo; Dependabot semanal para Python, npm y Actions; al LLM no se envían datos del alumno. |
| Monitoreo | `/api/health` para el balanceador, logs y alarmas en CloudWatch, `/api/metrics` para indicadores de negocio y alerta de presupuesto. |
| Trabajo con agentes | [AGENTS.md](AGENTS.md) y la skill de diseño dan el mismo contexto a todos; el código hecho con agentes pasa por el mismo PR y CI. |

Detalle de cada práctica en [docs/devops.md](docs/devops.md).

## Cómo ejecutar el proyecto en local

Consulta [AGENTS.md](AGENTS.md) para el detalle completo de dependencias y verificación, y [CONTRIBUTING.md](CONTRIBUTING.md) para el flujo de trabajo Git.

1. **Backend (FastAPI + SQLite)** desde la raíz del repositorio:
   ```bash
   python -m venv .venv
   # En Windows PowerShell: .\.venv\Scripts\uvicorn.exe app.main:app --reload
   # En macOS / Linux:    source .venv/bin/activate && uvicorn app.main:app --reload
   ```
2. **Frontend (React + Vite)** en otra terminal:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   La aplicación queda disponible en `http://localhost:5173`.
