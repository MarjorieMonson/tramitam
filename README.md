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
