# AGENTS.md — TrámITAM

Guía de contexto, instalación, ejecución y convenciones para agentes de código y desarrolladores que trabajen en este repositorio.

## 1. Descripción del proyecto
**TrámITAM** es una aplicación web con chatbot integrado para estudiantes del ITAM (proyecto académico de *Ingeniería de Software · 2026*, no orientado a producción real).

Funcionalidades principales:
- **Resolución de dudas 24/7** *(implementado)*: el chatbot responde preguntas sobre trámites escolares (constancias, kárdex, bajas, servicio social, titulación, intercambio, pagos, credencial) a partir de una base de conocimiento con búsqueda TF-IDF y, opcionalmente, redacción con Claude Haiku. Cada respuesta sugiere el trámite de `procedures` donde el alumno puede agendar cita.
- **Gestión y seguimiento de solicitudes** *(pendiente de integrar)*: registro de solicitudes de trámites con folio y consulta de su estado.
- **Agendamiento de citas sin empalmes** *(implementado en esqueleto inicial)*: permite seleccionar un trámite administrativo, revisar disponibilidad por día y agendar cita verificando que **no choque con el horario de clases del alumno** ni con citas ya reservadas.

## 2. Stack tecnológico actual
- **Backend**:
  - **Python** `>= 3.11` (ver [pyproject.toml](pyproject.toml)).
  - **FastAPI** `0.115.*` + **Uvicorn** `0.32.*` + **Pydantic v2** `2.*` (ver [requirements.txt](requirements.txt)).
  - **SQLite** mediante el módulo estándar `sqlite3` (sin ORM externo). La ruta se configura con `TRAMITAM_DB` en [.env.example](.env.example) (por defecto `tramitam.db`). Al arrancar FastAPI se crean automáticamente las tablas (`procedures`, `class_schedules`, `appointments`) y se insertan datos semilla de ejemplo si la base es nueva.
- **Frontend**:
  - **React 18** (`^18.3.1`) + **TypeScript** (`^5.6.3`, `strict: true`) + **Vite** (`^5.4.11`).
  - **CSS Modules** (`*.module.css`) con tokens globales en [frontend/src/styles/tokens.css](frontend/src/styles/tokens.css) (fondo crema `#FAF7F0` y acentos en verde ITAM `#006847`).
  - Proxy de desarrollo configurado en [frontend/vite.config.ts](frontend/vite.config.ts) para redirigir `/api` a `http://127.0.0.1:8000`.
  - Guía visual obligatoria en [.agents/skills/frontend/SKILL.md](.agents/skills/frontend/SKILL.md).
- **Calidad y pruebas**:
  - **Pytest** `8.*`, **pytest-cov** `6.*` y **httpx** `0.27.*` (`TestClient` de FastAPI).
  - **Ruff** `0.8.*` para linting/formato (`line-length = 110`, reglas `E`, `F`, `I`, `UP`, `B` con `B008` ignorada).
- **IA / Chatbot (con respaldo local)**:
  - Búsqueda TF-IDF sobre la base de conocimiento [app/data/faq.json](app/data/faq.json) ([app/knowledge.py](app/knowledge.py)) + integración opcional con Claude Haiku en [app/assistant.py](app/assistant.py) (`ANTHROPIC_API_KEY`, `TRAMITAM_MODEL` en [.env.example](.env.example)). La app **funciona completamente** aunque `ANTHROPIC_API_KEY` esté vacío: si no hay clave o falla la IA, responde con el texto de la base.

## 3. Estructura del repositorio
- `app/`: backend FastAPI.
  - [app/main.py](app/main.py): aplicación FastAPI (`app.main:app`), CORS y endpoints REST (`/api/health`, `/api/chat`, `/api/chat/topics`, `/api/procedures`, `/api/schedule`, `/api/appointments/availability`, `/api/appointments`).
  - [app/knowledge.py](app/knowledge.py) y [app/data/faq.json](app/data/faq.json): base de conocimiento de trámites y búsqueda TF-IDF.
  - [app/assistant.py](app/assistant.py): asistente que combina la búsqueda con Claude Haiku (opcional) y degradación elegante.
  - [app/db.py](app/db.py): conexión SQLite, esquema de tablas y datos semilla (`procedures`, `class_schedules`).
  - [app/schemas.py](app/schemas.py): esquemas Pydantic v2 de entrada/salida.
  - [app/services/appointments.py](app/services/appointments.py): cálculo de bloques horarios (09:00–17:00, cada 30 min) y validación anti-empalmes.
  - [app/services/chatbot.py](app/services/chatbot.py): conecta el asistente con el catálogo de citas (`PROCEDIMIENTO_POR_TRAMITE`). Si agregas un trámite a `faq.json`, agrégalo también a ese diccionario.
- `frontend/`: aplicación React + TypeScript + Vite.
  - [frontend/src/App.tsx](frontend/src/App.tsx): cambia entre las vistas **Agendar cita** (agendamiento, lista de citas y editor de horario) y **Chatbot 24/7**. Ambas se quedan montadas para no perder la conversación.
  - [frontend/src/api/client.ts](frontend/src/api/client.ts): cliente HTTP tipado hacia `/api/*`.
  - [frontend/src/types/appointments.ts](frontend/src/types/appointments.ts): interfaces TypeScript alineadas con los esquemas del backend.
  - [frontend/src/types/chatbot.ts](frontend/src/types/chatbot.ts): tipos del chatbot alineados con `ChatIn`/`ChatOut` de [app/schemas.py](app/schemas.py).
  - `frontend/src/components/`: componentes (`Header`, `Chatbot`, `AppointmentBooking`, `SchedulePanel`, `AppointmentsList`) con su respectivo `*.module.css`.
  - [frontend/src/styles/tokens.css](frontend/src/styles/tokens.css) y [frontend/src/styles/global.css](frontend/src/styles/global.css).
- `tests/`: pruebas automatizadas con `pytest` ([tests/test_appointments.py](tests/test_appointments.py), [tests/test_asistente.py](tests/test_asistente.py), [tests/test_chatbot.py](tests/test_chatbot.py)).
- `.agents/skills/frontend/SKILL.md`: skill de diseño UI/UX para mantener consistencia en toda la app.
- [CONTRIBUTING.md](CONTRIBUTING.md): flujo GitHub Flow y orden de PRs del equipo.

## 4. Requisitos e instalación (qué hay que descargar)
### Prerrequisitos del sistema
1. **Python >= 3.11** (con `venv` y `pip`).
2. **Node.js >= 20 LTS** y **npm** (para compilar y ejecutar el frontend React/Vite).
3. **Git**.

### Instalación de dependencias
Desde la raíz del repositorio:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

cd frontend
npm install
```

**macOS / Linux (bash):**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-dev.txt

cd frontend
npm install
```

*(Opcional)* Si vas a usar variables de entorno personalizadas, copia `.env.example` a `.env` (no hagas commit de `.env` ni de `*.db`).

## 5. Cómo ejecutar la aplicación
En desarrollo se levantan **dos procesos en paralelo** (backend y frontend):

1. **Terminal 1 — Backend FastAPI** (desde la raíz del proyecto):
   - Windows PowerShell:
     ```powershell
     .\.venv\Scripts\uvicorn.exe app.main:app --reload
     ```
   - macOS / Linux (con `.venv` activo):
     ```bash
     uvicorn app.main:app --reload
     ```
   - API disponible en `http://127.0.0.1:8000` (documentación Swagger en `http://127.0.0.1:8000/docs`).

2. **Terminal 2 — Frontend React (Vite)** (dentro de `frontend/`):
   ```bash
   cd frontend
   npm run dev
   ```
   - Aplicación web disponible en `http://localhost:5173` (las llamadas `/api/*` se envían automáticamente al backend mediante el proxy de Vite).

## 6. Comandos de verificación (obligatorio antes de abrir PR)
Desde la raíz del repositorio:

**Windows PowerShell:**
```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\pytest.exe -v
cd frontend; npm run build
```

**macOS / Linux (con `.venv` activo):**
```bash
ruff check .
pytest -v
cd frontend && npm run build
```

## 7. Reglas de negocio y diseño importantes
1. **Validación estricta de horarios al agendar citas**:
   - Nunca agendar una cita si se empalma con alguna materia del horario del alumno (mismo día de la semana y rangos de hora traslapados) o si el horario administrativo ya está ocupado.
   - Límites exactos (ej. clase termina `10:00` y cita empieza `10:00`) son válidos y NO cuentan como empalme (`start_a < end_b and end_a > start_b` en [app/services/appointments.py](app/services/appointments.py)).
2. **Consistencia visual en el frontend**:
   - Antes de crear o modificar cualquier vista en `frontend/`, leer y seguir [.agents/skills/frontend/SKILL.md](.agents/skills/frontend/SKILL.md) (fondo `#FAF7F0`, acento `#006847`, CSS Modules y TypeScript estricto).
3. **Base de conocimiento + respaldo sin LLM**:
   - Mantener los trámites escolares en datos estructurados fáciles de editar y probar.
   - Si no hay `ANTHROPIC_API_KEY` o falla la llamada al LLM, responder con el resultado de la base de conocimiento sin romper el flujo.
4. **Sin dependencias innecesarias ni datos reales sensibles**:
   - No integrar servicios externos pesados si SQLite + archivos locales resuelven el caso.
   - Usar únicamente datos ficticios o públicos de ejemplo para alumnos, horarios y personal administrativo.
5. **Contrato claro entre FastAPI y React**:
   - Mantener alineados los esquemas Pydantic en [app/schemas.py](app/schemas.py) con los tipos TypeScript en [frontend/src/types/appointments.ts](frontend/src/types/appointments.ts).

## 8. Flujo de trabajo Git
Seguir lo establecido en [CONTRIBUTING.md](CONTRIBUTING.md):
- Ramas `feature/...`, `docs/...`, `test/...`, `ci/...` a partir de `main`.
- Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `ci:`).
- Integrar con *merge commit* (no *squash*) para preservar el historial de cada integrante.
- Revisar que `ruff check .`, `pytest` y `npm run build` pasen antes de pedir revisión.
