"""Cálculo del estimado de personas usando TrámITAM por mes.

Ejecutar: python scripts/estimacion_usuarios.py
Todos los supuestos están arriba para poder ajustarlos.
"""
from __future__ import annotations

# ---------------- Supuestos ----------------
ALUMNOS_LICENCIATURA = 5_500      # campus Río Hondo (aprox., fuentes públicas)
ALUMNOS_POSGRADO = 1_500          # supuesto conservador (campus Santa Teresa)
PERSONAL_ADMIN = 40               # personal de Servicios Escolares, Tesorería, Vinculación
ADOPCION_LIC = 0.60               # % de licenciatura que conoce y usa la app en el año
ADOPCION_POS = 0.35               # posgrado hace menos trámites en línea
SESIONES_POR_USUARIO = 2.5        # sesiones al mes de un usuario activo (mes normal)
MENSAJES_POR_SESION = 4           # preguntas al bot por sesión

# Factor de actividad por mes según el calendario escolar (1.0 = mes normal)
ACTIVIDAD = {
    "Ene": 1.6,  # inscripciones, altas/bajas, constancias para becas
    "Feb": 1.2, "Mar": 0.9, "Abr": 0.7,
    "May": 1.3,  # finales, titulación, servicio social
    "Jun": 0.5, "Jul": 0.4,  # verano
    "Ago": 1.7,  # inicio de semestre: el mes pico
    "Sep": 1.2, "Oct": 0.9, "Nov": 0.8,
    "Dic": 1.1,  # finales y trámites de intercambio
}


def base_usuarios() -> float:
    return ALUMNOS_LICENCIATURA * ADOPCION_LIC + ALUMNOS_POSGRADO * ADOPCION_POS


def por_mes() -> list[dict]:
    base = base_usuarios()
    filas = []
    for mes, f in ACTIVIDAD.items():
        # en meses de alta actividad más alumnos entran (tope 95% de la población)
        mau = min(base * min(f, 1.0) + base * max(f - 1, 0) * 0.5,
                  (ALUMNOS_LICENCIATURA + ALUMNOS_POSGRADO) * 0.95)
        mau = round(mau) + PERSONAL_ADMIN
        sesiones = round(mau * SESIONES_POR_USUARIO * f)
        filas.append({"mes": mes, "usuarios_activos": mau, "sesiones": sesiones,
                      "mensajes_bot": sesiones * MENSAJES_POR_SESION})
    return filas


def resumen() -> dict:
    f = por_mes()
    return {
        "usuarios_base": round(base_usuarios()),
        "promedio_mau": round(sum(x["usuarios_activos"] for x in f) / 12),
        "pico_mau": max(x["usuarios_activos"] for x in f),
        "mes_pico": max(f, key=lambda x: x["usuarios_activos"])["mes"],
        "mensajes_anuales": sum(x["mensajes_bot"] for x in f),
        "mensajes_mes_pico": max(x["mensajes_bot"] for x in f),
        # concurrencia: 70% del tráfico diario en 8 h hábiles, 22 días; sesión de ~5 min
        "concurrentes_pico": round(max(x["sesiones"] for x in f) / 22 * 0.7 / 8 / 12),
    }


if __name__ == "__main__":
    print(f"{'Mes':<5}{'Usuarios activos':>18}{'Sesiones':>12}{'Mensajes bot':>15}")
    for x in por_mes():
        print(f"{x['mes']:<5}{x['usuarios_activos']:>18,}{x['sesiones']:>12,}{x['mensajes_bot']:>15,}")
    print()
    for k, v in resumen().items():
        print(f"{k}: {v:,}" if isinstance(v, int) else f"{k}: {v}")
