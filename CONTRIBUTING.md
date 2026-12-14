# Cómo contribuir

## Flujo (GitHub Flow)
1. Crea una rama desde `main`: `git checkout -b feature/nombre`.
2. Haz commits pequeños con Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `ci:`).
3. `git push -u origin feature/nombre` y abre un Pull Request.
4. Otro integrante revisa y aprueba; el CI debe estar en verde.
5. Merge (squash no, para conservar los commits de cada quien).

## Reparto de trabajo (≥ 3 commits y ≥ 3 PRs por integrante)

Los PRs se fusionan **en este orden**, porque cada uno se apoya en los anteriores. Cada PR lo revisa y aprueba un integrante distinto al autor.

| Orden | PR | Rama | Responsable | Commits |
|---|---|---|---|---|
| 1 | 1 | `feature/base-conocimiento` | Integrante 1 | `feat: base de conocimiento` · `feat: búsqueda TF-IDF` · `test: configuración de pytest` |
| 2 | 2 | `feature/asistente-ia` | Integrante 1 | `feat: asistente desde la base` · `feat: integración Claude Haiku y respaldo` · `test: prueba 1` · `docs: arquitectura` |
| 3 | 4 | `feature/solicitudes` | Integrante 2 | `feat: esquema BD` · `feat: solicitudes y estados` · `feat: endpoints API` |
| 4 | 7 | `feature/citas` | Integrante 3 | `feat: horarios disponibles` · `feat: agendar sin empalmes` · `test: prueba 2` |
| 5 | 5 | `feature/frontend` | Integrante 2 | `feat: maquetado chat` · `feat: formularios` · `style: diseño responsivo` |
| 6 | 6 | `docs/casos-de-uso` | Integrante 2 | `docs: actores y diagrama` · `docs: CU-01..04` · `docs: CU-05..07` |
| 7 | 9 | `test/integracion` | Integrante 3 | `test: prueba 3 end-to-end` · `feat: estimación de usuarios` · `docs: pruebas y usuarios` |
| 8 | 8 | `ci/pipeline` | Integrante 3 | `ci: GitHub Actions` · `build: Dockerfile` · `docs: prácticas DevOps` |
| 9 | 3 | `docs/costos` | Integrante 1 | `feat: script de costos` · `docs: costos` · `docs: README final` |

Al fusionar, usa **"Create a merge commit"** (no squash) para conservar los commits de cada quien.

## Antes de abrir el PR
```bash
ruff check .
pytest
```
