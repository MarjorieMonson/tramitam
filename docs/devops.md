# Prácticas de DevOps

```mermaid
flowchart LR
    P[Planear<br/>GitHub Projects] --> C[Codificar<br/>rama por tarea]
    C --> PR[Pull Request<br/>revisión obligatoria]
    PR --> CI[CI · GitHub Actions<br/>ruff + pytest + npm run build]
    CI --> B[Build<br/>imagen Docker + frontend estático]
    B --> D1[Deploy a staging<br/>automático al fusionar en main]
    D1 --> D2[Deploy a producción<br/>tag vX.Y.Z + aprobación]
    D2 --> M[Monitoreo<br/>CloudWatch + /api/health]
    M --> P
```

Implementado en este repositorio: flujo con ramas y PRs, plantilla de PR, CI en GitHub Actions, Dependabot, configuración por variables de entorno y `AGENTS.md`. Lo demás (CD, infraestructura como código, monitoreo) es lo que se usaría al desplegar en AWS; con la arquitectura de microservicios propuesta en el README, cada servicio tendría su propio pipeline con estos mismos pasos.

## 5.1 Control de versiones y flujo de trabajo (GitHub Flow)
- Rama `main` protegida: todo entra por **Pull Request** con al menos **1 aprobación** de otro integrante y CI en verde.
- Ramas por tarea: `feature/...`, `docs/...`, `test/...`, `ci/...`.
- **Conventional Commits**: `feat:`, `fix:`, `docs:`, `test:`, `ci:`.
- Fusión con **merge commit** (sin squash) para conservar los commits de cada integrante.
- Plantilla de PR (`.github/pull_request_template.md`) con qué cambia, cómo probarlo y checklist.
- Versionado semántico con tags (`v1.0.0`).

## 5.2 Integración continua (CI)
Archivo [`.github/workflows/ci.yml`](../.github/workflows/ci.yml), se ejecuta en cada push a `main` y en cada PR. Tiene dos trabajos en paralelo:

| Trabajo | Pasos |
|---|---|
| `backend` | Python 3.12 → `pip install -r requirements-dev.txt` → **lint** con `ruff check .` → **pruebas** con `pytest` y **cobertura mínima de 80 %** |
| `frontend` | Node 20 → `npm ci` → `npm run build` (compila TypeScript en modo estricto y empaqueta con Vite) |

Un PR no se fusiona si algún paso falla.

## 5.3 Entrega y despliegue continuo (CD)
- Al fusionar en `main`: se construye la imagen Docker de cada servicio del backend, se publica en ECR y se despliega automáticamente a **staging**. El frontend (`npm run build`) se sube a S3 y se invalida la caché de CloudFront.
- Tag `vX.Y.Z`: despliegue a **producción** con aprobación manual (GitHub Environments).
- Despliegue **rolling** en ECS (2 contenedores): uno se actualiza mientras el otro atiende, sin tiempo de caída.
- **Rollback**: volver a desplegar el tag anterior (las imágenes son inmutables).

## 5.4 Infraestructura como código y contenedores
- Backend empaquetado en una imagen Docker; el mismo artefacto en CI, staging y producción.
- Infraestructura de AWS (ECS, RDS, ALB, bus de eventos, S3, CloudFront) definida con **Terraform** para recrear ambientes idénticos.
- Configuración por variables de entorno (12-factor): `TRAMITAM_DB`, `ANTHROPIC_API_KEY`, `TRAMITAM_MODEL` (ver `.env.example`). En producción `TRAMITAM_DB` apunta a PostgreSQL en vez de SQLite.

## 5.5 Seguridad y gestión de secretos
- `ANTHROPIC_API_KEY` en **GitHub Secrets** (CI) y **AWS Secrets Manager** (producción); nunca en el repositorio.
- `.gitignore` excluye `.env`, bases `*.db`, `node_modules/` y `dist/`.
- **Dependabot** revisa cada semana las dependencias de Python, npm y GitHub Actions.
- Al LLM solo se envía la pregunta y el texto público del trámite (sin datos del alumno).
- Validación de entrada con Pydantic en todos los endpoints y consultas SQL parametrizadas.

## 5.6 Monitoreo y observabilidad
- `/api/health` como health check del balanceador.
- Logs centralizados en **CloudWatch**, con alarmas si los errores 5xx superan el 1 % o la latencia p95 pasa de 3 s.
- Métricas de negocio: `/api/metrics` (solicitudes por estado y por trámite, tasa de resolución, citas confirmadas) y preguntas al chatbot sin trámite identificado (para ampliar `faq.json`, CU-07).
- Alerta de presupuesto (AWS Budgets) si el gasto mensual supera $120 USD.

## 5.7 Trabajo con agentes de código
- [`AGENTS.md`](../AGENTS.md) documenta stack, estructura, comandos de verificación y reglas de negocio, para que cualquier integrante (o su agente de IA) trabaje con el mismo contexto.
- La skill [`.agents/skills/frontend/SKILL.md`](../.agents/skills/frontend/SKILL.md) mantiene un diseño homogéneo en todas las vistas.
- Todo cambio hecho con agentes pasa por el mismo PR, revisión y CI que el código escrito a mano.

## 5.8 Cultura y mejora continua
- Sprints de 1 semana con tablero en GitHub Projects (Por hacer / En progreso / En revisión / Hecho).
- Revisión de código cruzada: cada PR lo revisa un integrante distinto al autor.
- Retrospectiva al final de cada sprint y post-mortem sin culpables ante incidentes.
