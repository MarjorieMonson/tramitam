# TrámITAM 🎓🤖
**Asistente de trámites escolares para el ITAM**: chatbot y portal web que responde dudas 24/7, registra
solicitudes con folio, permite darles seguimiento y agenda citas sin empalmes.

Proyecto Final · Ingeniería de Software · 2026

> Proyecto en construcción. Ver [CONTRIBUTING.md](CONTRIBUTING.md) para el flujo de trabajo y el reparto de PRs.

## Ejecutar (cuando estén integrados los módulos)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```
