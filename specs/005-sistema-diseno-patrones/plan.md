# Implementation Plan: Sistema de diseño y patrones de pantalla

**Branch**: `005-sistema-diseno-patrones` | **Date**: 30/11/2026 | **Spec**: [spec.md](spec.md)

**Input**: Especificación de la feature en `specs/005-sistema-diseno-patrones/spec.md`, con la [auditoría UI/UX](../../docs/audits/ui-ux-audit-2026-11-30.md), la [dirección visual](../../docs/diseno/direccion-visual-2026-11-30.md) y la [propuesta de implementación](../../docs/diseno/propuesta-implementacion-2026-11-30.md) del 30/11/2026.

**Skills usadas en el plan**: `frontend-design` (dirección y patrones: bolilla como único elemento memorable, sin el "kit de tarjetas", candidata tipográfica elegida para el tema y no por defecto), `web-design-guidelines` (reglas convertidas en reglas de patrón y pruebas: `text-wrap: balance`, `theme-color`, `touch-action`, `overflow-wrap` acotado, nombre accesible con el texto visible, URL que refleja filtros y página; conflicto "Title Case" → gana la Constitución VII) y `react-best-practices` (componentes de servidor, sin archivos índice, ternarios con cantidades, presupuesto R-24; research R-10).

## Summary

La auditoría mostró que falla **la composición** de las pantallas, no el sistema de tokens. El plan entrega, en cinco etapas verificables por separado ([research R-01](research.md)): (1) las correcciones que afectan datos y lectura (HU-01, con el formulario de premios roto como prioridad); (2) un **documento de patrones** ([contracts/patrones.md](../../ui/patrones.md), que se aprueba y pasa a `ui/patrones.md`) y los **componentes compartidos** nuevos y consolidados en Django y en React (HU-02); (3) la aplicación de los patrones a las 33 pantallas (HU-03 a HU-08); (4) los dos cambios de comportamiento aprobados: listado público paginado y datos de estado en la entrada de Administración (HU-10, HU-11), con agregados **compatibles** a la API v1; y (5) la renovación visual de tokens y la prueba de tipografía (HU-09).

Enfoque técnico: todo cambio va en `ui/` (común) o en las dos interfaces a la vez, con el mismo marcado, rol y nombre accesible; los componentes nuevos son componentes de servidor (sin JavaScript nuevo en el navegador); las reglas que tienen lógica (resumen de modalidades, conteos de revisión, filtros aplicados, plurales) se calculan una sola vez en Python y la API las entrega con su texto; nada se guarda.

## Technical Context

**Language/Version**: Python 3.12 (Django 5.2 LTS) · TypeScript con Next.js 16 / React 19 (Node 24 LTS)

**Primary Dependencies**: las cerradas de `CLAUDE.md` (Django, django-ninja, whitenoise, gunicorn, psycopg, sentry-sdk) · Tailwind 4, shadcn/ui, `cva`, lucide (ya instalados). **Ninguna dependencia nueva.** Único recurso posible: una fuente OFL autoalojada, solo si el responsable la elige en la prueba visual (R-17).

**Storage**: PostgreSQL 16 (producción) / SQLite (pruebas y E2E). **Sin migraciones ni datos nuevos** (NFR-006).

**Testing**: `pytest` (unidad, integración, API, contratos), `ruff`, Vitest (`ui/tokens.test.ts`, `frontend/`), Playwright + axe con `wcag21a` agregado (`e2e/`), Storybook, Lighthouse CI (`npm run lhci`).

**Target Platform**: navegadores actuales (Chromium, Firefox, Safari iOS) desde 360 px; servidor Linux detrás de Caddy (Django + Next.js en convivencia, [003] HU-14).

**Project Type**: aplicación web con dos interfaces en convivencia (plantillas de Django y Next.js) sobre un mismo dominio y una API v1.

**Performance Goals**: ninguna pantalla por encima del presupuesto de JavaScript del navegador de [003] R-24 (SC-009, NFR-005; decisión del 30/11/2026, CHK026); los componentes nuevos siguen siendo de servidor; la fuente, si se elige, se mide aparte (NFR-005). "Administrar sorteos" con 50 sorteos ≤ 4.000 px a 1280 y ≤ 12.000 px a 360 (SC-003).

**Constraints**: paridad Django ↔ Next.js (NFR-001); todo sin scripts (NFR-003); AA en ambos temas (NFR-002, SC-008); sin desplazamiento horizontal a 360 px ni con zoom 200 % (NFR-004); textos del catálogo aprobados antes de implementar (FR-023); patrones aprobados antes de HU-03 a HU-08 (FR-009); ninguna entrega en la misma ventana que una conmutación de [003] (R-28).

**Scale/Scope**: 33 pantallas × 2 interfaces; ~19 componentes nuevos o consolidados (con `Cargando`, `IndicadorNavegacion` y `AvisoCambios`); ~90 claves del catálogo nuevas o modificadas; 4 operaciones de la API con agregados compatibles; cientos de sorteos en administración (50 por página) y públicos (20 por página).

Sin "NEEDS CLARIFICATION": las dos dudas surgidas al planificar se respondieron el 30/11/2026 (spec, Clarifications `/speckit-plan`): el botón "Extraer sorteo" lleva a "Extracción histórica" (excepción de RN-12) y la navegación horizontal empieza en 1024 px.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Verificación | Estado |
|-----------|--------------|:------:|
| I. SDD | Todo cambio sale de la spec 005 aprobada (HU-01 a HU-11, RN-01 a RN-12). Las dos contradicciones encontradas al planificar (RN-12 ↔ AC-5.1; navegación 768–1023 px) se consultaron y se registraron en la spec. Las elecciones de presentación que cambian lo que hoy se ve se listan para su aprobación explícita en [patrones.md](../../ui/patrones.md) § 6 (diez ya decididas el 30/11/2026; "Ver detalle →" se confirma al aprobar el documento, T037); los textos nuevos, con ‡ en [mensajes.md](contracts/mensajes.md) (los de HU-01, aprobados); la API, en [api.md](contracts/api.md), aprobada el 30/11/2026, salvo el agregado § 2.5 (`listo_para_avanzar`, hallado al generar las tareas), con su puerta antes de implementarlo (T114). Spec aprobada el 30/11/2026 tras `/speckit-analyze` | ✅ |
| II. Trazabilidad | Cada decisión de research cita FR/AC/RN; las pruebas y docstrings citarán `[005]` + ID; el quickstart enlaza cada escenario con su criterio | ✅ |
| III. Acceso público | HU-10 es pública, sin sesión (`GET /sorteos/` nivel P); ninguna pantalla cambia de perfil | ✅ |
| IV. Seguridad y privacidad | HU-11 solo para administradores (vista con `administrador_requerido`, API nivel A); los conteos no exponen datos personales; autorización en el servidor sin cambios; `?volver=` y enlaces de filtros solo a rutas propias | ✅ |
| V. Sin apuestas ni pagos | No aplica: no se agrega ninguna función de compra o pago | ✅ |
| VI. Criterios verificables | Cada AC tiene su escenario manual en [quickstart.md](quickstart.md) § 4, observable en la interfaz; las pruebas automáticas son complementarias | ✅ |
| VII. es-AR | Plurales correctos (R-03), forma neutra en administración (P-09), formatos es-AR; "Title Case" de `web-design-guidelines` rechazado | ✅ |
| VIII. Exactitud | No cambia ninguna regla ni cálculo; el formulario de premios corregido reduce el riesgo de cargar un importe en el campo equivocado; "MB" en lugar de "MiB" es una simplificación aprobada que nunca rechaza un archivo que la pantalla admite (D-03) | ✅ |
| IX. Integridad | Sin escrituras nuevas; resumen y conteos calculados con la misma evaluación que el listado y la publicación ([004] RN-22) | ✅ |
| X. Experiencia visual | Es el objeto de la feature; patrón aprobado antes de tocar pantallas; capturas a 360 y 1280 px por etapa | ✅ |
| XI. Simplicidad | Sin dependencias nuevas; una sola implementación de cada regla (Python) con la API como transporte; componentes de servidor; la complejidad adicional se justifica abajo | ✅ |

**Re-evaluación después del diseño (Fase 1)**: sin violaciones. Los agregados a la API son compatibles; los contratos dejan pendientes de aprobación solo textos (‡), los campos de la API y las elecciones de § 6 de patrones, todos con su puerta antes de implementar. ✅

## Project Structure

### Documentation (this feature)

```text
specs/005-sistema-diseno-patrones/
├── spec.md
├── plan.md              # este archivo
├── research.md          # R-01 a R-23
├── data-model.md        # valores calculados (sin tablas nuevas)
├── quickstart.md        # escenarios por historia, en las dos interfaces
├── contracts/
│   ├── patrones.md      # borrador de ui/patrones.md (se aprueba y se mueve, R-02)
│   ├── componentes.md   # enmienda de [003] contracts/componentes.md
│   ├── tokens.md        # enmienda de [003] contracts/tokens.md (HU-09)
│   ├── mensajes.md      # textos nuevos y modificados (✓ / ‡)
│   └── api.md           # agregados compatibles a la API v1
├── checklists/           # requirements.md, diseno-ui.md
└── tasks.md             # /speckit-tasks (no lo crea este comando)
```

### Source Code (repository root)

```text
ui/
├── patrones.md                 # NUEVO (desde contracts/patrones.md, tras aprobar)
├── tokens.css                  # HU-09: valores de RN-11; HU-02: --container-confirmacion, --container-datos
├── tokens.test.ts              # pares nuevos + theme-color
├── variantes.json              # boton: píldora, sm desde md; insignia: radius-badge, sin borde; vacio sin sombra
├── base.css                    # pie anclado, text-wrap: balance, touch-action, @font-face (si se elige)
├── dominio.css                 # .campo fuera del <td>, overflow-wrap acotado, DataTable por tipo,
│                               #   ::details-content, ::file-selector-button, .estado → alias, bolilla--grande
└── fuentes/                    # solo si se elige la fuente propia (R-17)

dominio/
├── mensajes.py                 # claves nuevas y _uno; mensaje_cantidad()
└── resumen_modalidades.py      # NUEVO: resumir() + texto_resumen() (R-04)

quini6/
├── tablas.py                   # filtros_aplicados(), desde/hasta en Pagina, paginación numerada
├── tema.py                     # colores de theme-color
├── vistas_admin.py             # opciones() con DatoEstado (HU-11)
├── api_inicio.py               # OpcionAdministracionDTO.estado
└── templatetags/               # {% msg_cantidad %}
resultados/
├── consultas.py                # listado público paginado; conteo_revision() compartido con ids_filtrados
├── views_publicas.py           # ?pagina= en Resultados
├── views_admin.py              # resumen por fila, filtros aplicados, estados → StatusBadge
├── servicios.py                # texto de advertencias al catálogo (forma neutra)
├── api.py                      # PaginaSorteos paginada (+desde, hasta…)
└── api_admin.py                # resumen_modalidades, aplicados_lista
extracciones/                   # filtro sin envío automático, aplicados_lista, títulos
cuentas/consultas.py            # cantidad_administradores()
templates/
├── base.html                   # theme-color, navegación desde lg, logotipo, pie anclado
├── ui/                         # NUEVOS: _encabezado_pagina, _barra_resultados, _filtro_aplicado,
│                               #   _lista_datos, _confirmacion, _seccion; consolidados: _filtros (antes
│                               #   _filtros_sorteos), _insignia_estado, _paginacion, _estado_vacio, _tabla…
└── resultados/ extracciones/ cargas/ cuentas/ jugadas/ estadisticas/ administracion/   # las 33 pantallas

frontend/src/
├── components/                 # page-header, barra-resultados, filtro-aplicado, lista-datos, confirmacion,
│                               #   seccion-detalle (nuevos) + filtros, status-badge, pagination, empty-state,
│                               #   data-table, ui/button, selector-archivos, frequency-chart, tarjeta-opcion…
│                               #   (+ .stories.tsx y .test.tsx de cada uno)
├── lib/mensajes.ts             # msgCantidad()
├── lib/tema.ts                 # theme-color
├── app/layout.tsx              # theme-color, preload de la fuente (si se elige)
├── app/_componentes/nav-bar.tsx
└── app/**/page.tsx             # las 33 pantallas
contratos/                      # openapi.json, mensajes.json regenerados
e2e/
├── apoyo/accesibilidad.ts      # + wcag21a
├── apoyo/patrones.ts           # NUEVO: principales visibles, ancho completo, 44 px, palabras sin partir
├── apoyo/paridad.ts            # NUEVO: mismo h1, encabezados y botones por estado de pantalla
└── recorridos/005-hu01…hu11-*.spec.ts
tests/
├── unit/test_mensajes_plurales.py, test_resumen_modalidades.py, test_tema.py, test_estructura_005.py
├── integration/test_005_hu01…hu11_*.py, test_005_rendimiento_inicio.py
└── api/                        # agregados de contracts/api.md § 3
```

**Structure Decision**: se mantiene la estructura vigente de [003] y [004] (Django por módulo, `dominio/` puro, `ui/` común, `frontend/` y `e2e/`). Lo único nuevo es `ui/patrones.md`, `dominio/resumen_modalidades.py`, seis componentes compartidos por interfaz (más `Cargando`, `IndicadorNavegacion` y `AvisoCambios`, solo en Next.js o como mejora con scripts), `frontend/src/lib/navegacion-cliente.ts` y dos módulos de apoyo E2E.

## Fases de implementación

Cada etapa termina con `pytest`, `ruff`, `npm run test -w ui`, `lint`/`typecheck`/`test` de `frontend/`, los guiones E2E contra Django y contra Next.js (compilación de producción detrás de Caddy), la auditoría `web-design-guidelines` de los archivos cambiados, `npm run lhci` comparado con la medición previa y las capturas a 360 y 1280 px ([quickstart.md](quickstart.md) § 5).

### Etapa 0 — Aprobaciones (sin código)

1. ~~Aprobar los textos de [mensajes.md](contracts/mensajes.md) § 2 y § 3 (HU-01) y el contrato de la API~~: **hecho el 30/11/2026**.
2. Captura de la línea base: `npm run capturas -w e2e` y `npm run lhci` en `main` (para comparar al cerrar cada etapa).

### Etapa 1 — Correcciones (HU-01, P1)

En este orden (auditoría § 11): formulario de premios (`.campo` fuera del `<td>`, en las dos interfaces) con su prueba de columnas → `overflow-wrap` acotado + navegación horizontal desde `lg` + prueba de palabras sin partir → ruta de "Eliminar sorteo" (`eliminar.ruta`) → `mensaje_cantidad` / `msgCantidad` y gemelas `_uno` → verificación de UX-PAR-01 y UX-PAR-03 con la compilación de producción y corrección si se reproducen (R-19) → insignia "corrección en preparación" en `_bloque.tsx` → `sm` desde `md` → logotipo (`aria-hidden` en el isotipo, `nav.logotipo`) + `wcag21a` en E2E → alineación por tipo de columna (separar `.cifras` de `.a-la-derecha`) → espaciado de "Registrar jugada" (`--espacio-3` inexistente → escala) → ejemplos de importe.

### Etapa 2 — Fundamentos (HU-02, P1)

1. Documento de patrones ([contracts/patrones.md](../../ui/patrones.md)) presentado al responsable con las capturas de una pantalla de ejemplo por patrón; **aprobación registrada** (fecha y decisiones de § 6) → `git mv` a `ui/patrones.md` (R-02).
2. Componentes nuevos y consolidados de [componentes.md](contracts/componentes.md) §§ 1–2 en las dos interfaces, con historia de Storybook por estado y prueba de Vitest; `data-variante` en `Button`.
3. Reglas base en `ui/`: pie anclado, primer hijo de tarjeta sin margen, `text-wrap: balance`, `touch-action: manipulation`, `theme-color` (R-16), `autocomplete="off"` en la búsqueda, `--container-confirmacion` y `--container-datos`.
4. Iconos nuevos (`upload`, `users`) con `npm run iconos`.
5. Storybook regenerado con los componentes de [004] y los estados faltantes (UX-SIS-02).
6. `e2e/apoyo/patrones.ts` y `e2e/apoyo/paridad.ts`.
7. Marcador de carga `Cargando` mostrado por `IndicadorNavegacion` solo durante la navegación del cliente, con el escucha compartido con `AvisoCambios`; **sin `loading.tsx`** ni `Suspense` alrededor del contenido (AC-2.8, FR-029, R-23, decisión del 30/11/2026 en `/speckit-analyze`).

Los componentes consolidados que cambian lo que hoy se ve en pantallas de HU-03 a HU-08 (colores de `StatusBadge`, paginación numerada, `DataTable` sin "Ver detalle →") se aplican **después** de aprobar el documento de patrones (paso 1); la sombra del estado vacío se quita recién en la Etapa 5 (RN-11).

### Etapa 3 — Aplicación de los patrones (HU-03 a HU-08, P2)

**Puerta**: patrones aprobados y textos ‡ de la historia aprobados. Una historia por entrega, en este orden (de mayor riesgo para los datos a menor):

| HU | Pantallas | Notas |
|----|-----------|-------|
| HU-03 Confirmación | Eliminar extracción, Quitar permiso, Eliminar sorteo, Publicar bloque, Eliminar jugada | `Confirmacion` en página y en `ConfirmDialog` (R-11) |
| HU-04 Formulario | Números, Premios, Cargar sorteo, Cargar a mano, Modificar sorteo, Registrar/Editar jugada, Otorgar permiso, motivos del panel | Rejilla de 6; `summary` como botón; selector de archivos (R-22); grilla con `border-input`; `AvisoCambios` en los formularios de AC-4.7 (R-23, texto ‡ `form.salir_sin_guardar` aprobado antes) |
| HU-05 Listado con filtros | Administrar sorteos, Extracción histórica, Cargas, Permisos | Campos de [api.md](contracts/api.md) § 2.1–2.2 (aprobados); `resumir()`; `filtros_aplicados()`; `Filtros` + `BarraResultados`; sin envío automático; paginación única; `preparar_e2e` con > 50 sorteos y prueba de alto (SC-003) |
| HU-06 Detalle | Panel del sorteo, Detalle de sorteo, Detalle de jugada, Detalle de extracción, Sorteo de una extracción, Historial, Detalle de carga, Publicación en lote | `PageHeader`, `ListaDatos`, `SeccionDetalle`; principal solo en el bloque listo; `.estado` retirado al terminar (prueba estructural) |
| HU-07 Consultas públicas | Resultados, Buscar sorteos, Estadísticas | Búsqueda única; "Aplicar" en Estadísticas; tabla compacta; gráfico en dos orientaciones (R-15) |
| HU-08 Navegación y vocabulario | Todas las de Administración | `PageHeader` con niveles → ruta y "Volver" derivados (R-20); títulos; forma neutra; ruta compacta a 360 px (R-21) |

### Etapa 4 — Cambios funcionales (HU-10, HU-11, P3)

**Puerta**: ninguna pendiente ([api.md](contracts/api.md) § 2.3 y § 2.4 aprobados el 30/11/2026). El agregado § 2.5 (`listo_para_avanzar`) es de la Etapa 3 (HU-06) y tiene su propia puerta (T114).

1. HU-10: `paginar(…, tamano=20)` en el listado público; `GET /sorteos/` paginado con `desde`/`hasta`; ancla `#todos-los-sorteos` con `tabindex="-1"` y enlaces de página `<a>` comunes también en Next.js (R-07, R-08); `preparar_e2e` con 105 sorteos totalmente publicados, más exactamente 3 listos y 2 con errores aparte; guion E2E con y sin scripts.
2. HU-11: `conteo_revision()` extraída de `ids_filtrados` (una sola evaluación, R-09); `cantidad_administradores()`; `DatoEstado` en `opciones()` y en `GET /admin/inicio/`; `TarjetaOpcion` con estado; prueba de igualdad con el total del listado filtrado (AC-11.2).
3. `exportar_contratos` + `npm run api:tipos -w frontend`.

### Etapa 5 — Renovación visual (HU-09, P3)

1. Valores de [tokens.md](contracts/tokens.md) en `ui/tokens.css` (tres bloques) y pares en `ui/tokens.test.ts`; `theme-color` actualizado; píldoras, insignias sin borde, bordes en lugar de sombras, encabezado global sobre el fondo, tablas sin banda, títulos en 600, bolilla grande.
2. Prueba visual de tipografía (R-17): capturas sistema vs. candidata; decisión del responsable registrada; si es la propia, `ui/fuentes/`, `@font-face`, reserva con métricas ajustadas, `preload`, medición con `lhci`.
3. Capturas comparadas con las de la Etapa 0 en claro, oscuro y "Según el dispositivo".
4. Enmiendas de documentos: nota de enmienda en [003] `spec.md` (RN-11, RN-12) y `contracts/tokens.md`, con un enlace a la spec 005 (sin reescribir esos documentos). Las de [003] RN-07 y `contracts/componentes.md` se escriben al cerrar la Etapa 2, y las de [004] AC-6.6 y AC-7.1 al cerrar HU-05: cada nota acompaña a la etapa desde la que rige la enmienda (spec, "Relación con las especificaciones anteriores").

### Cierre de la feature

1. Verificación final contra la spec: SC-001 a SC-009 medidos y registrados en `specs/005-sistema-diseno-patrones/verificacion-final.md`; SC-010 y SC-011 quedan para después del cierre (spec, Supuestos).
2. Revisión manual con NVDA de los componentes nuevos (responsable, como en [003]).
3. Actualizar `specs/README.md` con el estado de la feature.
4. **Mantenimiento de `CLAUDE.md`**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec (p. ej. "[005] …"). No incluir entradas por incluir: solo información transversal y relevante que puedan aprovechar futuras features. Candidatas, a confirmar al cerrar: `ui/patrones.md` aprobado como referencia de composición; plurales con `‹clave›_uno` y `mensaje_cantidad`/`msgCantidad`; reglas con lógica calculadas una vez en Python y entregadas con su texto por la API; `PageHeader` con niveles como única fuente de ruta y "Volver"; `data-variante` en `Button` para contar principales; navegación horizontal desde 1024 px; `overflow-wrap: anywhere` solo en `.contenido-usuario`; la decisión tipográfica; la aclaración de "sin cambiar la redacción" frente a la forma neutra (P-09); y quitar la línea "[003] Tipografía … Pendiente de decidir".

## Complexity Tracking

> Sin violaciones de la Constitución. Se registran las complejidades adicionales que exige el principio XI.

| Complejidad | Por qué hace falta | Alternativa más simple descartada porque |
|-------------|--------------------|------------------------------------------|
| Campos nuevos en la API (`resumen_modalidades`, `aplicados_lista`, `estado`, `desde`/`hasta`) | Una sola implementación de cada regla y de sus plurales; Next.js solo dibuja | Recalcular en TypeScript duplicaría reglas de negocio y textos (R-04, R-05) |
| Dos orientaciones del gráfico de frecuencias | Legible a 360 px sin JavaScript | Un solo SVG escalado queda en ~7 px; un script de medición no funciona sin scripts (R-15) |
| `::details-content` para filtros abiertos en escritorio | Plegado solo en el teléfono sin JavaScript ni formularios duplicados | Un script que quite `open` suma JavaScript; dos formularios duplican controles en el árbol de accesibilidad (R-06) |
| Fuente autoalojada (condicional) | Solo si el responsable la elige en la prueba visual (AC-9.9) | La del sistema es la opción de costo cero y sigue siendo la reserva |
| `AvisoCambios`, componente de cliente | AC-4.7: en Next.js los enlaces internos no disparan `beforeunload` | Solo `beforeunload` dejaría las dos interfaces con comportamientos distintos (NFR-001); un diálogo propio suma más JavaScript que la confirmación nativa (R-23) |
| `IndicadorNavegacion`, componente de cliente con escucha compartido | AC-2.8 sin romper NFR-003 ni el 404 de AC-1.5 | `loading.tsx` es más simple, pero sin scripts deja el contenido oculto detrás del marcador y hace responder 200 a una página inexistente (R-23) |
| Alias temporal `.estado` | Migrar las insignias por historia sin romper las pantallas que todavía no se tocaron | Cambiar todas a la vez mezclaría historias; se retira al cerrar la Etapa 3 con prueba estructural |
