# Estimado de personas usando TrámITAM por mes

> Cálculo reproducible: `python scripts/estimacion_usuarios.py`

## 1. Supuestos
| Variable | Valor | Justificación |
|---|---|---|
| Alumnos de licenciatura | 5,500 | Matrícula aproximada del campus Río Hondo (fuentes públicas). |
| Alumnos de posgrado | 1,500 | Supuesto conservador (campus Santa Teresa). |
| Personal administrativo | 40 | Servicios Escolares, Tesorería, Vinculación Internacional. |
| Adopción licenciatura | 60 % | Todos hacen al menos un trámite al año; no todos usarán la app. |
| Adopción posgrado | 35 % | Menos trámites y más atención directa por coordinación. |
| Sesiones por usuario activo | 2.5 / mes | Preguntar al chatbot, crear o revisar una solicitud, agendar una cita. |
| Mensajes al bot por sesión | 4 | Pregunta inicial + aclaraciones. |

## 2. Fórmula
Usuarios base = 5,500 × 0.60 + 1,500 × 0.35 = **3,825**

Para cada mes con factor de actividad *f* (según calendario escolar):

- Usuarios activos (MAU) = base × min(f, 1) + base × max(f − 1, 0) × 0.5 + personal, con tope del 95 % de la población.
- Sesiones = MAU × 2.5 × f
- Mensajes al bot = sesiones × 4

| Mes | Factor | Motivo |
|---|---|---|
| Ene | 1.6 | Inscripciones, altas/bajas, constancias para becas |
| Feb | 1.2 | Ajustes de horario |
| Mar–Abr | 0.9 / 0.7 | Mitad de semestre |
| May | 1.3 | Finales, titulación, servicio social |
| Jun–Jul | 0.5 / 0.4 | Verano |
| Ago | 1.7 | Inicio de semestre (pico) |
| Sep–Nov | 1.2 / 0.9 / 0.8 | Semestre en curso |
| Dic | 1.1 | Finales e intercambios |

## 3. Resultado

| Mes | Usuarios activos | Sesiones | Mensajes al bot |
|---|---:|---:|---:|
| Ene | 5,012 | 20,048 | 80,192 |
| Feb | 4,248 | 12,744 | 50,976 |
| Mar | 3,482 | 7,834 | 31,336 |
| Abr | 2,718 | 4,756 | 19,024 |
| May | 4,439 | 14,427 | 57,708 |
| Jun | 1,952 | 2,440 | 9,760 |
| Jul | 1,570 | 1,570 | 6,280 |
| Ago | 5,204 | 22,117 | 88,468 |
| Sep | 4,248 | 12,744 | 50,976 |
| Oct | 3,482 | 7,834 | 31,336 |
| Nov | 3,100 | 6,200 | 24,800 |
| Dic | 4,056 | 11,154 | 44,616 |

## 4. Conclusión
- **Promedio: ≈ 3,600 personas al mes** usando TrámITAM.
- **Pico: ≈ 5,200 personas en agosto** (inicio de semestre); mínimo ≈ 1,600 en julio.
- **≈ 495,000 mensajes al año** al chatbot (base del cálculo del costo de IA en [costos-operacion-ia.md](costos-operacion-ia.md)).
- **Concurrencia pico ≈ 7 sesiones simultáneas** (22,117 sesiones / 22 días hábiles × 70 % en 8 h / 12 sesiones de 5 min por hora) → justifica un monolito con 2 contenedores pequeños.

## 5. Cómo validarlo
Tras el lanzamiento se comparan las conversaciones reales de `/api/chat`, las solicitudes y citas registradas (`/api/metrics`) contra esta estimación, y se recalibran la adopción y los factores mensuales cada semestre.
