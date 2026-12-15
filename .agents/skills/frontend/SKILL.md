---
name: frontend
description: >-
  Use this skill whenever designing, creating, or updating UI components, pages,
  or styles in frontend/ for TrámITAM so every view keeps a consistent visual
  identity with light cream backgrounds, ITAM green (#006847) accents, clean
  CSS Modules, and responsive TypeScript React patterns.
---

# TrámITAM Frontend Design System

Guía de estilo y arquitectura para todas las vistas de React en `frontend/` (Citas, Chatbot, Seguimiento de Solicitudes y Horario).

## 1. Stack de Frontend
- **Framework**: React + TypeScript (`strict: true`) con Vite.
- **Estilos**: **CSS Modules** (`*.module.css`) junto con variables CSS globales definidas en `src/styles/tokens.css`. No mezclar frameworks de CSS externos si no es necesario.
- **Comunicación API**: peticiones tipadas hacia `/api/...` (proxy configurado en `vite.config.ts` hacia FastAPI).

## 2. Paleta de colores (Tokens obligatorios)
Nunca usar blanco puro (`#FFFFFF`) como fondo general de página. Mantener el fondo crema cálido con acentos en **Verde ITAM (`#006847`)**:

| Token CSS | Valor | Uso |
|---|---|---|
| `--bg-cream` | `#FAF7F0` | Fondo principal de toda la aplicación |
| `--bg-cream-muted` | `#F3EDE0` | Fondos secundarios, cabeceras suaves, estados hover neutros |
| `--surface-card` | `#FFFFFF` | Tarjetas, modales y paneles elevados sobre el crema |
| `--border-subtle` | `#E4DDD0` | Bordes de tarjetas, divisores e inputs |
| `--border-strong` | `#CFC5B4` | Bordes activos o en hover de controles neutros |
| `--itam-green` | `#006847` | Color primario de marca, botones principales, estado activo/seleccionado |
| `--itam-green-hover` | `#004F36` | Hover de botones primarios |
| `--itam-green-soft` | `#E6F2ED` | Fondo suave de badges, selección de bloques disponibles y alertas positivas |
| `--itam-green-border` | `#9ECBB9` | Borde de elementos seleccionados o disponibles destacados |
| `--text-primary` | `#1C252C` | Títulos y texto principal |
| `--text-secondary` | `#52606D` | Subtítulos, etiquetas y metadatos |
| `--text-muted` | `#7B8794` | Placeholders y texto de apoyo |
| `--conflict-bg` | `#FDF2F2` | Fondo de bloques bloqueados por empalme de clase |
| `--conflict-border` | `#F5C2C0` | Borde de empalme con clase |
| `--conflict-text` | `#9B2C2C` | Texto/icono de conflicto con horario escolar |
| `--occupied-bg` | `#EFECE6` | Fondo de horarios ya reservados por otro alumno |
| `--occupied-text` | `#78716C` | Texto de horario no disponible |

## 3. Tipografía, espaciado y radios
- **Fuente**: `'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif` (números tabulares `font-variant-numeric: tabular-nums` en horas y folios).
- **Radios**:
  - Tarjetas principales: `16px` (`--radius-lg`)
  - Botones, inputs y bloques horarios: `10px` (`--radius-md`)
  - Badges / pills: `9999px` (`--radius-pill`)
- **Sombras**: sutiles y cálidas (`0 2px 10px rgba(28, 37, 44, 0.05)`), evitando sombras pesadas o neón.

## 4. Principios de diseño y responsividad
1. **Limpio e intuitivo**: mostrar solo las acciones relevantes por paso; evitar tablas densas o formularios interminables.
2. **Responsivo (*mobile-first*)**:
   - En móvil (`< 900px`): diseño de una sola columna con navegación compacta y bloques horarios en grid de 2 columnas.
   - En escritorio (`>= 900px`): layout equilibrado (p. ej. columna principal de flujo y columna lateral de contexto/resumen) con ancho máximo `1140px`.
3. **Estados explícitos**: toda pantalla debe manejar visualmente estado de carga, vacío, error de validación/red y confirmación clara (con folio visible).
4. **Accesibilidad**: foco visible (`outline: 2px solid var(--itam-green)`), contraste adecuado y controles nativos (`button`, `label`, `select`, `input`) con atributos `aria-` cuando aplique.

## 5. Checklist antes de terminar cambios de frontend
- ¿El fondo general usa `--bg-cream` (`#FAF7F0`) y los acentos principales `--itam-green` (`#006847`)?
- ¿Cada componente usa su propio `*.module.css` consumiendo variables de `tokens.css`?
- ¿Funciona correctamente en móvil (~375px) y escritorio (~1280px)?
- ¿Pasa `npm run build` (incluyendo `tsc` sin errores de TypeScript)?
