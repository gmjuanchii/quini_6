# Implementation Plan: Simulación de una combinación contra el histórico

**Branch**: `006-simulacion-historico` | **Date**: 13/12/2026 | **Spec**: [spec.md](spec.md)

**Input**: Especificación de la feature en `specs/006-simulacion-historico/spec.md` (con las decisiones del responsable del 13/12/2026 y la sesión `/speckit-clarify`), a partir de la [preespecificación](../../docs/preespecificacion-006-simulacion.md).

## Summary

Una sección pública "Simulación" donde cualquier persona ingresa seis números (y, si quiere, un período) y ve en qué sorteos publicados esa combinación habría obtenido premio, con la modalidad, la categoría y el importe individual publicado, más un resumen sin sumas de importes. Además, [001] RN-33 deja de cortar las reglas de premios por fecha (RN-11).

Enfoque técnico ([research.md](research.md)): **una sola evaluación**. La simulación llama a la misma `dominio.comparacion.comparar_jugada` que usa la comparación de jugadas (R-01), sobre una lectura nueva que trae solo lo publicado del período en cuatro consultas (R-03). Una función pura nueva (`dominio/simulacion.py`) valida la consulta (R-05) y filtra, ordena y cuenta (R-06: premios, categorías vacantes y pendientes). La app `simulaciones`, sin modelos, ofrece la vista de Django, la operación `GET /api/v1/simulacion/` (nivel P) y la página de Next.js con el mismo marcado (R-07 a R-10). El corte por fecha se quita solo de la comparación; la extracción de [002] no cambia (R-02). Nada se guarda.

## Technical Context

**Language/Version**: Python 3.12 (Django 5.2 LTS) · TypeScript con Next.js 16 / React 19

**Primary Dependencies**: las cerradas de `CLAUDE.md` (Django, django-ninja, whitenoise, gunicorn, psycopg, sentry-sdk; en Node, las de `ui/`, `frontend/` y `e2e/`). **Ninguna dependencia nueva.**

**Storage**: PostgreSQL 16 (producción y entorno paritario) / SQLite (pruebas y E2E). **Sin migraciones ni datos nuevos**: la simulación lee las versiones publicadas de [001] y no guarda nada (RN-09).

**Testing**: `pytest` (unidad, integración, API, contratos, estructura, rendimiento), `ruff`, Vitest en `frontend/`, Playwright + axe en `e2e/recorridos/`, Lighthouse CI (`npm run lhci`).

**Target Platform**: navegadores actuales desde 360 px; servidor Linux detrás de Caddy con Django y Next.js en convivencia ([003] HU-14).

**Project Type**: aplicación web con dos interfaces en convivencia (plantillas de Django y Next.js) sobre un mismo dominio y la API v1.

**Performance Goals**: con ~1.300 sorteos publicados, el 95 % de las simulaciones en menos de 2 s (NFR-004, SC-003); prueba automática con umbral de 1,5 s (R-04). Página pública dentro del presupuesto de JavaScript de [003] R-24: sin JavaScript nuevo en el navegador (R-10).

**Constraints**: paridad de marcado, rol y nombre accesible entre Django y Next.js (NFR-002); todo sin scripts (NFR-001); AA en ambos temas y sin desplazamiento horizontal a 360 px (NFR-003); textos del catálogo aprobados antes de implementar; patrón de pantalla aprobado antes de la interfaz (NFR-006); contrato de la API aprobado antes de implementarla (CLAUDE.md).

**Scale/Scope**: 1 pantalla × 2 interfaces; 1 operación de la API; 1 módulo de dominio nuevo y 1 cambio en la comparación; 1 lectura nueva; ~30 claves del catálogo; ~1.300 sorteos × 5 modalidades por consulta.

Sin "NEEDS CLARIFICATION": la spec no deja decisiones abiertas y las técnicas se resolvieron en [research.md](research.md).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Verificación | Estado |
|-----------|--------------|:------:|
| I. SDD | Todo sale de la spec 006 (HU-01 a HU-05, RN-01 a RN-13, FR-001 a FR-015), que se implementa solo después de aprobada (T000; aprobada el 13/12/2026). Lo que cambia lo que se ve y no está decidido en la spec queda con puerta de aprobación: composición de la pantalla ([patrones.md](contracts/patrones.md)), textos ‡ ([mensajes.md](contracts/mensajes.md)) y contrato de la API ([api.md](contracts/api.md)). Decisiones técnicas sin efecto visible (R-08 `noindex`, sin validación previa en el cliente R-10) registradas en research | ✅ |
| II. Trazabilidad | Cada decisión cita FR/AC/RN; pruebas y docstrings citarán `[006]` + ID; cada escenario del quickstart enlaza su criterio | ✅ |
| III. Acceso público | `/simulacion/` y `GET /api/v1/simulacion/` nivel P, sin sesión; misma respuesta para todos los perfiles (AC-1.1, AC-1.8); la fila nueva de la matriz de acceso lo prueba | ✅ |
| IV. Seguridad y privacidad | Solo lectura de información pública; ninguna escritura ni asociación con la cuenta (RN-09, SC-008); la combinación no es un dato personal (spec, Supuestos); la dirección no se usa para redirigir | ✅ |
| V. Sin apuestas ni pagos | Consulta informativa sobre sorteos pasados; no registra jugadas ni muestra totales "ganados" (RN-04) | ✅ |
| VI. Criterios verificables | Cada AC tiene su escenario manual en [quickstart.md](quickstart.md) § 3; SC-002 se coteja contra el detalle público de cada sorteo | ✅ |
| VII. es-AR | Formatos es-AR y textos del catálogo en forma neutra; plurales con `_uno` (R-11) | ✅ |
| VIII. Exactitud | **RN-11 aplica las reglas actuales de premios a todo el histórico por decisión expresa del responsable (13/12/2026), que declara que corresponden, no de forma automática**: es lo que el principio exige ("NO se aplican automáticamente … cuando no correspondan"). Cada sorteo se evalúa solo en sus modalidades aplicables ([001] RN-13); las categorías fuera del catálogo no se cargan ([004] RN-04) y siguen marcadas en la extracción ([002] RN-25). Nunca se estima un importe ([001] RN-27); una categoría vacante no se muestra como "$ 0,00" (RN-12); lo que no se puede determinar se informa (RN-13). Sin enmienda ([research R-13](research.md)) | ✅ |
| IX. Integridad | Sin escrituras; solo valores publicados vigentes, incluidos los "En revisión" con su aviso (RN-05); importes en `Decimal` | ✅ |
| X. Experiencia visual | Composición propuesta sobre patrones aprobados (rejilla de 6, `DataTable`, `Pagination`, `EmptyState`) con aprobación previa; capturas a 360 y 1280 px | ✅ |
| XI. Simplicidad | Reutiliza la comparación, la paginación y los componentes existentes; sin caché, sin dependencias, sin modelos; sin un tercer lugar con las reglas de validación (R-10). Excepción aprobada (13/12/2026) a la convención de `CLAUDE.md` "validación previa con los mismos textos del servidor": no aplica a consultas `GET` sin efectos (R-10) | ✅ |

**Re-evaluación después del diseño (Fase 1)**: sin violaciones. Quedan tres puertas de aprobación antes de implementar (Etapa 0). ✅

## Project Structure

### Documentation (this feature)

```text
specs/006-simulacion-historico/
├── spec.md
├── plan.md              # este archivo
├── research.md          # Fase 0: R-01 a R-14
├── data-model.md        # Fase 1: tipos del dominio (sin tablas nuevas)
├── quickstart.md        # Fase 1: verificación automática y escenarios manuales
├── contracts/
│   ├── api.md           # GET /api/v1/simulacion/ (a aprobar)
│   ├── mensajes.md      # claves sim.* (‡ a aprobar)
│   └── patrones.md      # composición § 5.6 de ui/patrones.md (a aprobar)
├── checklists/
│   └── requirements.md
└── tasks.md             # /speckit-tasks (no lo crea este comando)
```

### Source Code (repository root)

```text
dominio/
├── simulacion.py              # NUEVO: leer_consulta, simular, ConsultaSimulacion, Simulacion, PremioSimulado
├── comparacion.py             # sin corte por fecha (RN-11); ResultadoModalidad.codigo_categoria
├── tipos.py                   # comentario de FECHA_VIGENCIA_REGLAS: solo [002] RN-25
└── mensajes.py                # claves sim.* y nav.simulacion

resultados/consultas.py        # NUEVO: datos_publicados(desde, hasta) -> list[SorteoPublico]

simulaciones/                  # NUEVA app, sin modelos
├── apps.py
├── urls.py                    # /simulacion/
├── views.py                   # vista pública GET
└── api.py                     # GET /api/v1/simulacion/ (nivel P)

quini6/
├── settings.py                # INSTALLED_APPS += "simulaciones"
├── urls.py                    # include("simulaciones.urls")
├── api.py                     # add_router(router_simulaciones)
└── navegacion.py              # sección "simulacion"

templates/
├── base.html                  # entrada "Simulación" en la navegación principal
└── simulaciones/index.html    # composición § 5.6

frontend/src/
├── app/simulacion/page.tsx    # componente de servidor, mismo marcado
├── app/simulacion/_componentes/   # rejilla de la combinación, resumen y tabla de premios
├── app/_componentes/nav-bar.tsx, navegacion-movil.tsx   # entrada "Simulación"
└── lib/esquemas/              # tipos regenerados (npm run api:tipos)

contratos/                     # regenerados con manage.py exportar_contratos

quini6/management/commands/preparar_e2e.py   # escenario de 006

tests/
├── unit/test_simulacion.py            # leer_consulta, simular, coherencia con comparar_jugada (SC-002)
├── unit/test_comparacion.py           # AC-5.11 de [001] → AC-2.15
├── unit/test_estructura_006.py        # dominio sin Django; sin campos de suma; sin escrituras
├── integration/test_006_simulacion.py # datos_publicados, vista, noindex, cantidad de consultas
├── integration/test_006_rendimiento.py # 1.300 sorteos < 1,5 s (R-04)
├── api/test_simulacion_api.py         # contrato de api.md § 4
└── api/test_matriz_acceso_api.py      # fila nueva, nivel P

e2e/recorridos/006-hu01-simular.spec.ts … 006-hu05-paginas.spec.ts

infra/                         # sin cambios de archivo; /simulacion* se agrega a QUINI6_RUTAS_NEXT al conmutar
```

**Structure Decision**: la de las features anteriores. Regla en `dominio/` (pura), lectura en `resultados/consultas.py` (único lugar que lee versiones y que garantiza "solo lo publicado"), una app Django por módulo (`simulaciones`, R-07) y la misma pantalla en `templates/` y `frontend/`.

## Fases de implementación

Cada etapa termina con `ruff`, `pytest`, `lint`/`typecheck`/`test` de `frontend/`, los guiones E2E de la etapa contra Django y contra Next.js detrás de Caddy, la auditoría `web-design-guidelines` de los archivos de interfaz cambiados y capturas a 360 y 1280 px ([quickstart.md](quickstart.md) § 2). En `/speckit-implement`, las tareas de `dominio/`, `resultados/`, `simulaciones/`, `quini6/` y `tests/` van a `backend-engineer`; las de `templates/`, `ui/`, `frontend/` y `e2e/` a `frontend-engineer`; `dominio/mensajes.py` y `contratos/` nunca en paralelo.

### Etapa 0 — Aprobaciones (sin código)

1. Composición de la pantalla y entrada de la navegación: [contracts/patrones.md](contracts/patrones.md), con la captura de la navegación a 1024 px con sesión de administrador (§ 3). Al aprobarse, se copia a `ui/patrones.md` § 5.6 y al inventario (§ 7).
2. Textos ‡ de [contracts/mensajes.md](contracts/mensajes.md).
3. Contrato de [contracts/api.md](contracts/api.md).

### Etapa 1 — Dominio y RN-11 (HU-02, P1)

1. `dominio/comparacion.py`: quitar las dos ramas de RN-33; agregar `codigo_categoria`; reescribir las pruebas de [001] AC-5.11 como AC-2.15. Comentario de `FECHA_VIGENCIA_REGLAS`.
2. `dominio/simulacion.py`: `leer_consulta` (R-05) y `simular` (R-06) con sus pruebas, incluida la de coherencia con `comparar_jugada` (SC-002).
3. Claves `sim.*` aprobadas en `dominio/mensajes.py`.

### Etapa 2 — Lectura, vista de Django y API (HU-01, HU-03, HU-04, HU-05; P1–P2)

1. `resultados.consultas.datos_publicados` con su prueba de "solo lo publicado" y de cantidad de consultas; prueba de rendimiento (R-04).
2. App `simulaciones`: vista, URL, plantilla según el patrón aprobado, sección activa y entrada en `base.html`; `noindex` con consulta (R-08).
3. Operación de la API, matriz de acceso, `exportar_contratos`, `npm run api:tipos -w frontend`.
4. `preparar_e2e` con el escenario de 006; guiones `006-hu01` a `006-hu05` contra Django.

### Etapa 3 — Next.js (NFR-002)

1. `frontend/src/app/simulacion/page.tsx` y sus componentes de servidor con el mismo marcado; entrada en la navegación (`nav-bar.tsx`, `navegacion-movil.tsx`).
2. Pruebas de Vitest; los mismos guiones E2E contra Next.js detrás de Caddy (`E2E_RUTAS_NEXT` con `/simulacion*`); `npm run lhci`.

### Cierre de la feature

1. Verificación final: escenarios A a F del quickstart en las dos interfaces y medición de § 4 contra PostgreSQL con el histórico completo; resultados en `specs/006-simulacion-historico/verificacion-final.md`.
2. Notas de enmienda en [001] `spec.md` (RN-33, AC-5.11 y las dos filas de casos límite) con un enlace a la spec 006, sin reescribirlas (R-14).
3. Actualizar `specs/README.md` con el estado de la feature.
4. `qa-reviewer` sobre la feature completa (`git diff main...HEAD`).
5. **Mantenimiento de `CLAUDE.md`**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec (p. ej. "[006] …"). No incluir entradas por incluir: solo información transversal y relevante que puedan aprovechar futuras features. Candidatas, a confirmar al cerrar: toda evaluación de una combinación contra un sorteo (jugada o simulación) pasa por `dominio.comparacion.comparar_jugada`, sin reglas paralelas; [001] RN-33 ya no corta por fecha y `FECHA_VIGENCIA_REGLAS` solo rige la extracción de [002]; `resultados.consultas.datos_publicados` como lectura masiva de lo publicado; una categoría vacante nunca se muestra como premio de "$ 0,00".

## Complexity Tracking

Sin violaciones de la Constitución que justificar. Ningún agregado de complejidad: sin dependencias, sin caché (R-04), sin modelos (R-07).

**Rendimiento (R-04, 13/12/2026)**: T050 (1.300 sorteos completos, SQLite) no cumplía: 1,28–1,57 s por simulación, el 97 % en `datos_publicados` (instancias del ORM + `prefetch_related`; `simular` ≈ 0,045 s). Se aplicó solo la medida (1): `datos_publicados` lee las versiones publicadas con `values_list` (siguen siendo 4 consultas) y arma los mismos `DatosConcurso`, verificado con la implementación anterior sobre el escenario de T014 y el histórico sintético. Después: 0,17–0,26 s en 3 corridas; las medidas (2) y (3) no hacen falta. Falta la medición contra PostgreSQL (T052).
