---

description: "Lista de tareas de la feature 006: Simulación de una combinación contra el histórico"
---

# Tareas (Tasks): Simulación de una combinación contra el histórico

**Entrada**: documentos de diseño de `specs/006-simulacion-historico/`

**Prerrequisitos**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md) (R-01 a R-14), [data-model.md](data-model.md), [contracts/](contracts/) (`api.md`, `mensajes.md`, `patrones.md`), [quickstart.md](quickstart.md).

**Pruebas**: se incluyen. Las exigen la Constitución (XI), `CLAUDE.md` (`ruff` y `pytest` en verde; en `frontend/`, `lint`, `typecheck` y `test`; un guion E2E por historia) y el plan (research R-12). Dentro de cada historia, **las pruebas se escriben primero y deben fallar** antes de implementar.

**Organización**:

- **Fase 1** = Etapa 0 del plan: puertas de aprobación.
- **Fase 2** = base que usan todas las historias: tipos y validación del dominio, lectura de lo publicado, app `simulaciones`, catálogo y datos de prueba.
- **Fases 3 a 7** = una fase por historia: P1 (US1, US2) y P2 (US3, US4, US5), en el orden de la spec.
- **Fase 8** = cierre de la feature.

**Puertas de aprobación** (no se implementa sin ellas):

| Puerta | Tarea | Bloquea |
|--------|-------|---------|
| Spec aprobada (Const. I) | T000 | Todas las tareas |
| Composición de la pantalla y entrada de la navegación ([contracts/patrones.md](contracts/patrones.md), NFR-006) | T002 | Toda tarea de `templates/`, `frontend/` y `e2e/` (US1 a US5) |
| Textos ‡ de [contracts/mensajes.md](contracts/mensajes.md) | T003 | T009 y todo texto visible |
| Contrato de la API ([contracts/api.md](contracts/api.md), contrato primero) | T004 | T021 y la parte Next.js de cada historia |

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes). `dominio/mensajes.py`, `contratos/` y `quini6/management/commands/preparar_e2e.py` **nunca** en paralelo.
- **[USn]**: historia de usuario de [spec.md](spec.md): US1 = HU-01 … US5 = HU-05.

## Convenciones para todas las tareas

- **Agentes** (`CLAUDE.md`): las tareas de `dominio/`, `resultados/`, `simulaciones/`, `quini6/` y `tests/` van a `backend-engineer`; las de `templates/`, `ui/`, `frontend/` y `e2e/`, a `frontend-engineer`. Solo la sesión principal marca `[X]`, después del informe `TERMINADO`.
- **Una sola evaluación** (R-01, RN-02): ninguna tarea reimplementa reglas de premios; todo pasa por `dominio.comparacion.comparar_jugada`. Next.js no calcula nada: dibuja lo que entrega la API.
- **Solo lo publicado** (RN-01): ninguna lectura nueva fuera de `resultados/consultas.py`; ningún valor de Borrador u Observado sale de ese módulo.
- **Nada se guarda** (RN-09): sin modelos, migraciones, escrituras ni avisos de sesión en `simulaciones`.
- **Dos interfaces a la vez** (NFR-002): mismo marcado, rol y nombre accesible en `templates/` y en `frontend/src/`. Un guion E2E por historia contra Django y, detrás de Caddy, contra Next.js (`E2E_BASE_URL=http://localhost:8080`, `E2E_RUTAS_NEXT=/simulacion*`, `E2E_CONVIVENCIA=1`, compilación de producción), con los proyectos `movil`, `sin-scripts` y `oscuro`.
- **Sin scripts** (NFR-001): formulario `GET`, enlaces comunes; sin JavaScript nuevo en el navegador (R-10). En `frontend/`, componentes de servidor; `react-best-practices` (sin archivos índice, ternario y no `&&` con cantidades).
- **Textos y formatos**: todo texto visible del catálogo (`{% msg %}`, `{% msg_cantidad %}`, `msg()`, `msgCantidad()`); formatos con `fecha_ar`, `pesos`, `dos_digitos` y `lib/formato.ts`; sin `style="…"`; solo tokens y variantes.
- **Trazabilidad**: docstrings, comentarios de prueba y commits citan `[006]` + ID (`[006] RN-12`, `[006] AC-2.14`, `[006] R-06`).
- **Al terminar cada tarea**: `ruff check .` limpio y `pytest` en verde; si toca `frontend/`, también `npm run lint -w frontend`, `npm run typecheck -w frontend` y `npm run test -w frontend`; si toca CSS de Django, `npm run css`.
- **Cierre de cada historia**: guion E2E en verde en las dos interfaces, axe sin incidencias críticas ni graves, auditoría `web-design-guidelines` de los archivos de interfaz cambiados, capturas a 360 y 1280 px revisadas, escenarios de la historia en [quickstart.md](quickstart.md) § 3 y revisión de `qa-reviewer` (con `CAMBIOS REQUERIDOS`, cada hallazgo vuelve al agente que lo hizo).

---

## Fase 1: Preparación (Etapa 0 del plan, sin código)

**Propósito**: la aprobación de la spec y las tres aprobaciones del responsable que exige el plan.

- [X] T000 **Puerta de la spec (Const. I)**: el responsable aprueba `spec.md` con los hallazgos de `/speckit-analyze` resueltos; registrar la fecha en el campo **Status** y la sesión `/speckit-analyze` en Clarifications. Ninguna otra tarea empieza antes. *(Aprobada el 13/12/2026.)*
- [X] T001 Tomar una captura de la navegación principal a 1024, 1280 y 360 px con sesión de administrador, con la sección "Simulación" agregada provisoriamente entre "Estadísticas" y "Mis jugadas" editando el HTML de la navegación en las herramientas del navegador, sin commit, y adjuntarla a [contracts/patrones.md](contracts/patrones.md) § 3; si las secciones no entran en una línea a 1024 px, agregar al documento la propuesta de ajuste
- [X] T002 **Puerta de patrón (NFR-006)**: presentar al responsable [contracts/patrones.md](contracts/patrones.md) (§ 1 composición, § 2 errores en la rejilla de 6, § 3 navegación con las capturas de T001); registrar la aprobación con su fecha en el encabezado del documento y copiar § 1 y § 2 a `ui/patrones.md` como § 5.6 "Simulación", con la fila "34 · Simulación · Composición propia § 5.6 · [006] HU-01 a HU-05" en el inventario (§ 7) y la sección nueva en § 4.2 (depende de T001)
- [X] T003 **Puerta de textos**: presentar al responsable los textos ‡ de [contracts/mensajes.md](contracts/mensajes.md); confirmar en `dominio/mensajes.py` el nombre real de cada clave marcada "=" (rótulos de fecha, "Información de premios pendiente de publicación", `comp.en_revision`, aciertos con su gemela `_uno`) y corregir el contrato si difiere; registrar la aprobación con su fecha y cambiar cada ‡ por ✓
- [X] T004 **Puerta de la API (contrato primero)**: presentar al responsable [contracts/api.md](contracts/api.md) (§ 1 operación, § 2 esquemas, § 3 errores); registrar la aprobación con su fecha en el encabezado

---

## Fase 2: Base (prerrequisitos de todas las historias)

**Propósito**: tipos, validación y lectura que usan todas las historias; la app vacía conectada.

**⚠️ CRÍTICO**: ninguna historia empieza antes de terminar esta fase.

### Pruebas de la base ⚠️ (escribir primero; deben fallar)

- [X] T005 [P] Escribir en `tests/unit/test_simulacion.py` las pruebas de `leer_consulta` ([006] R-05, data-model § 1): sin ninguno de `n1`…`n6` → `None` aunque haya `desde`, `hasta` o `pagina` (AC-1.10); seis números válidos → `ConsultaSimulacion` con `numeros` en el orden de los campos y `combinacion` como `frozenset`; "7" y "07" valen 7 (AC-5.6); campo vacío → `("sim.falta_numero", {"n": K})` en `nK` (AC-3.1); "ab", "4.5", "-1" y "46" → `("jugada.fuera_de_rango", {})` (AC-3.3); "07" en `n2` y "7" en `n5` → `("sim.repetido", {"nn": "07"})` en `n5`, no en `n2` (AC-3.2); prioridad "vacío → fuera de rango → repetido" con un solo error por campo; `desde`/`hasta` en `AAAA-MM-DD` y en `dd/mm/aaaa`; "2020-02-31" → `fecha.inexistente`; "hoy" → `gral.fecha_invalida`; `desde > hasta` → `("sim.periodo_invertido", {})` en `hasta` (AC-3.4); parámetros repetidos → el primero; `n7` y parámetros desconocidos se ignoran; `pagina` se devuelve sin validar
- [X] T006 [P] Escribir en `tests/integration/test_006_simulacion.py` las pruebas de `resultados.consultas.datos_publicados(desde, hasta)` ([006] R-03, data-model § 2): devuelve un `SorteoPublico(numero, fecha, datos)` por concurso del período con al menos una `VersionNumeros` `PUBLICADA` en una modalidad aplicable; un concurso con solo premios publicados no aparece; `desde` y `hasta` incluyen ambos extremos (AC-4.5); en `datos`, los bloques en Borrador u Observado aparecen sin números (`BloqueNumerosVista.numeros is None`) y los "En revisión" con sus valores publicados y estado `EN_REVISION` (AC-2.6, AC-2.7); una corrección en Borrador sobre un bloque publicado deja ver los valores publicados vigentes; la cantidad de consultas no crece con la cantidad de sorteos (`django_assert_max_num_queries(4)` con 3 y con 30 sorteos)
- [X] T007 [P] Escribir en `tests/unit/test_estructura_006.py` las pruebas estructurales ([006] RN-09, RN-04, R-07): `dominio/simulacion.py` no importa `django` ni módulos de apps; el paquete `simulaciones` no tiene `models.py` ni `migrations/` y no importa `jugadas.servicios`, `resultados.servicios` ni `cargas`; ningún tipo de `dominio/simulacion.py` tiene un campo cuyo nombre contenga `total_importe`, `suma` o `ganado`

### Implementación de la base

- [X] T008 Agregar a `dominio/comparacion.py` el campo `codigo_categoria: str | None = None` de `ResultadoModalidad` (data-model § 3), con valor `PRIMER`, `SEGUNDO`, `TERCER`, `UNICO` o `GANADORA` cuando `resultado_premio` es `CON_PREMIO` en `_comparar_extraccion` y `_comparar_premio_extra`; sin cambiar ningún otro campo ni texto; extender `tests/unit/test_comparacion.py` con una prueba del código por modalidad ([006] R-06)
- [X] T009 Agregar a `dominio/mensajes.py` las claves `nav.simulacion` y `sim.*` aprobadas en T003, con sus gemelas `_uno`, y a `tests/unit/test_mensajes_006.py` la prueba de que coinciden con [contracts/mensajes.md](contracts/mensajes.md) (mismo formato que `tests/unit/test_mensajes_005.py`) (depende de T003)
- [X] T010 Crear `dominio/simulacion.py` con los tipos de data-model §§ 1, 4 y 5 (`ConsultaSimulacion`, `ErroresConsulta`, `Simulacion`, `PremioSimulado`, todos `frozen`) y `leer_consulta(parametros: Mapping[str, str]) -> ConsultaSimulacion | ErroresConsulta | None` según research R-05, reutilizando `dominio.periodos.error_de_fecha` y `dominio.extraccion.periodo.parsear_fecha`; errores como valores, sin excepciones; docstring con `[006] R-05, RN-07, RN-08, AC-3.1 a AC-3.6` (hace pasar T005)
- [X] T011 Agregar `datos_publicados(desde: date | None, hasta: date | None) -> list[SorteoPublico]` y el tipo `SorteoPublico` a `resultados/consultas.py` (research R-03): concursos con alguna `VersionNumeros` `PUBLICADA` en el período, `prefetch_related` de modalidades con solo las versiones `PUBLICADA` de números y de premios (y las categorías de estas), cada `DatosConcurso` armado con el `datos_concurso()` existente; docstring que cite `[006] R-03, RN-01, FR-004` (hace pasar T006)
- [X] T012 Crear la app `simulaciones` sin modelos: `simulaciones/__init__.py`, `simulaciones/apps.py`, `simulaciones/urls.py` (`path("simulacion/", views.index, name="simulacion")`), `simulaciones/views.py` con una vista `index` que por ahora dibuja la página vacía y `simulaciones/api.py` con un `Router(tags=["Simulación"])` vacío; registrar `"simulaciones"` en `INSTALLED_APPS` de `quini6/settings.py`, `include("simulaciones.urls")` en `quini6/urls.py` y `api.add_router("", router_simulaciones)` en `quini6/api.py` (hace pasar T007)
- [X] T013 Agregar `("/simulacion/", "simulacion")` a `_SECCIONES` de `quini6/navegacion.py` y su prueba en la prueba existente de `seccion_de` ([006] R-08)
- [X] T014 Agregar el método `_sorteos_006` a `quini6/management/commands/preparar_e2e.py` (llamado desde `handle`) y sus constantes en `e2e/apoyo/datos.ts`: sorteos de 2015 y de 2025 con números y premios publicados que, para combinaciones fijas documentadas en `e2e/apoyo/datos.ts` (`COMBINACION_CON_PREMIOS`, `COMBINACION_SIN_PREMIOS`, una por regla de quickstart § 3.B), producen: 6 aciertos en Primer Sorteo de 2015 (AC-2.1), 5 en Revancha (AC-2.2), 3 + 3 en Primer Sorteo y La Segunda (AC-2.3), premio en dos modalidades del mismo sorteo (AC-2.4), premio con importe individual "no disponible" (AC-2.5), una modalidad en Borrador (AC-2.6), una en revisión (AC-2.7), Premio Extra con La Segunda sin publicar (AC-2.8), seis números repartidos en el conjunto (AC-2.9), 6 en Revancha con Premio Extra (AC-2.10), Siempre Sale con ganadora de 5 y de 6 (AC-2.11), Siempre Sale sin ganadora publicada (AC-2.12), 6 aciertos con la categoría vacante (`ganadores=0`, `importe_individual=0`, AC-2.14) y más de 20 premios para una misma combinación (AC-5.1); un usuario con una jugada de un sorteo de 2015 registrada antes de publicar sus números (AC-2.15)

**Punto de control**: base lista; `pytest` y `ruff` en verde.

---

## Fase 3: Historia de usuario 1 — Simular una combinación y ver en qué sorteos habría ganado (Prioridad: P1) 🎯 MVP

**Objetivo**: cualquier persona, sin sesión, simula una combinación y ve el resumen, el listado de premios (primera página) y la leyenda; sin premios o sin sorteos ve el mensaje correspondiente.

**Prueba independiente**: sin sesión, elegir "Simulación" en la navegación, simular `COMBINACION_CON_PREMIOS` y `COMBINACION_SIN_PREMIOS` y comprobar resumen, listado y mensaje (quickstart § 3.A).

### Pruebas de la historia 1 ⚠️ (escribir primero; deben fallar)

- [X] T015 [P] [US1] Agregar a `tests/unit/test_simulacion.py` las pruebas de `simular(combinacion, sorteos, desde, hasta)` para HU-01 ([006] R-06, data-model §§ 4 y 5): solo los `CON_PREMIO` forman `premios` (RN-03); orden por fecha descendente, número descendente y modalidad en `ORDEN_MODALIDADES` (AC-1.3); `premios_por_modalidad` solo con modalidades con premios, en ese orden; `sorteos_considerados` = cantidad de sorteos recibidos; sin período, `periodo_desde`/`periodo_hasta` = fechas del primer y del último sorteo; con período, las pedidas (AC-4.3); `combinacion_ordenada` de menor a mayor; sin sorteos → `sorteos_considerados == 0` y período `None` si no se pidió (AC-1.9); `importe` en `Decimal` y nunca sumado
- [X] T016 [P] [US1] Escribir en `tests/api/test_simulacion_api.py` las pruebas de [contracts/api.md](contracts/api.md) § 4 para HU-01: `GET /api/v1/simulacion/` sin parámetros → `200` con `consulta`, `resumen` y `premios` en `null` (AC-1.10); con una combinación válida → `200` con el esquema de § 2 (importes como cadena decimal, fechas `AAAA-MM-DD`, `modalidad_nombre` vigente); la misma respuesta sin sesión, con sesión de usuario y con sesión de administrador (AC-1.1, AC-1.8); `Jugada.objects.count()` sin cambios después de simular con sesión (SC-008); y agregar `/api/v1/simulacion/` con nivel P a `tests/api/test_matriz_acceso_api.py`
- [X] T017 [P] [US1] Agregar a `tests/integration/test_006_simulacion.py` las pruebas de la vista `/simulacion/`: sin sesión responde `200` sin redirigir a "Ingresar" (AC-1.1); sin consulta muestra el formulario y la leyenda, sin resumen, listado ni errores (AC-1.10); con `COMBINACION_SIN_PREMIOS` muestra `sim.sin_premios` con la cantidad de sorteos (AC-1.5); sin sorteos publicados muestra `sim.sin_informacion` (AC-1.9); la leyenda `sim.leyenda` aparece siempre (AC-1.6); ningún texto "total" ni suma de importes en el HTML (AC-1.4); el enlace "Simulación" de la navegación tiene `aria-current="page"`
- [X] T018 [P] [US1] Escribir `e2e/recorridos/006-hu01-simular.spec.ts` (quickstart § 3.A, AC-1.1 a AC-1.10) con `getByRole`/`getByLabel` y textos del catálogo: navegación → "Simulación", seis campos "Número 1" a "Número 6", "Simular", resumen y renglón con enlace al detalle del sorteo; combinación sin premios; usuario que simula y no ve jugadas nuevas en "Mis jugadas"; al volver a "Simulación" sin parámetros, el formulario aparece vacío (AC-1.7); axe y sin desplazamiento horizontal a 360 px. Hasta que se haga US2 (T031), los sorteos anteriores al 18/06/2024 no figuran en el listado: este guion usa solo sorteos de 2025 del escenario

### Implementación de la historia 1

- [X] T019 [US1] Implementar `simular(combinacion, sorteos, desde=None, hasta=None) -> Simulacion` en `dominio/simulacion.py` (research R-06, data-model §§ 4 y 5) llamando a `comparar_jugada` por sorteo; en esta historia, todo `CON_PREMIO` es un `PremioSimulado` (la regla de vacante y los pendientes los agrega US2); docstring con `[006] R-01, R-06, RN-03, RN-04, FR-007, FR-009` (hace pasar T015)
- [X] T020 [US1] Completar la vista `index` de `simulaciones/views.py`: `leer_consulta(request.GET)`; sin consulta → solo formulario; consulta válida → `datos_publicados(desde, hasta)` + `simular` + `paginar(premios, request.GET.get("pagina"), tamano=20)`; con errores → el formulario con los errores y los valores ingresados, sin resultado; contexto con todo lo que necesita la plantilla ya formateado por los filtros existentes (depende de T010, T011, T019)
- [X] T021 [US1] Implementar `GET /simulacion/` en `simulaciones/api.py` con `@nivel("P")` y los esquemas de [contracts/api.md](contracts/api.md) § 2 (`SimulacionResultado`, `ConsultaSimulada`, `ResumenSimulacion`, `PremiosModalidadSimulada`, `PaginaPremiosSimulados`, `PremioSimulado`), con la misma lectura que la vista (`leer_consulta`, `datos_publicados`, `simular`, `paginar`); errores → `ProblemaAPI` `422` con errores por campo (forma de [003] `contracts/api.md` § 3); luego `python manage.py exportar_contratos` y `npm run api:tipos -w frontend` (hace pasar T016; depende de T004)
- [X] T022 [US1] Crear `templates/simulaciones/index.html` según `ui/patrones.md` § 5.6 (aprobado en T002): `{% encabezado_pagina %}` con `sim.titulo` y `sim.bajada`; `Callout` con `sim.leyenda`; formulario `method="get"` `action="/simulacion/"` `novalidate` con `data-trabajando`, el `fieldset` "Combinación" con la rejilla de 6 (`grid grid-cols-3 gap-3 md:grid-cols-6`, campos `n1`…`n6` con rótulo "Número 1"…"Número 6", `type="text"` `inputmode="numeric"` `maxlength="2"` `autocomplete="off"`, valores ingresados) y el botón principal `sim.simular` con estado `sim.simulando`; "Resumen" (`h2`) con `ListaDatos` (combinación en bolillas de dos dígitos con texto accesible "03, 07, …", período `sim.periodo_del_al`, sorteos considerados y premios por modalidad con `{% msg_cantidad %}`); "Premios" (`h2` `id="premios"` `tabindex="-1"`) con `DataTable` de seis columnas (Sorteo enlazado a `/resultados/{n}/`, Fecha, Modalidad `translate="no"`, Aciertos, Categoría, Importe individual a la derecha o "Información de premios pendiente de publicación") y la primera página; `EmptyState` `sin_resultados` con `sim.sin_premios` / `sim.sin_informacion`, icono `circle-dashed`, sin acción (depende de T002, T020; hace pasar T017)
- [X] T023 [US1] Agregar la entrada "Simulación" (`nav.simulacion`, `/simulacion/`) entre "Estadísticas" y "Mis jugadas" en la navegación de `templates/base.html` (marcada con `seccion_activa == "simulacion"`) y en `frontend/src/app/_componentes/nav-bar.tsx` y `frontend/src/app/_componentes/navegacion-movil.tsx` (`activa: empiezaCon("/simulacion/")`), con el ajuste aprobado en T002 si lo hubo
- [X] T024 [US1] Crear la página de Next.js `frontend/src/app/simulacion/page.tsx` (componente de servidor) que lee `searchParams`, llama a `GET /api/v1/simulacion/` con `apiServidor()` y dibuja el mismo marcado que T022 con componentes de servidor nuevos en `frontend/src/app/simulacion/_componentes/` (`combinacion-campos.tsx`, `resumen-simulacion.tsx`, `tabla-premios.tsx`) y los existentes (`page-header`, `callout`, `data-table`, `empty-state`, `boton-enviar`); con `422`, dibuja el formulario con los valores de la dirección (los errores los completa US3); sin reglas en TypeScript (depende de T021, T022)
- [X] T025 [P] [US1] Escribir las pruebas de Vitest de `combinacion-campos.tsx`, `resumen-simulacion.tsx` y `tabla-premios.tsx` en `frontend/src/app/simulacion/_componentes/*.test.tsx`: rótulos "Número 1"…"Número 6", bolillas con texto accesible, columnas y enlace del primer dato, estado vacío sin acción, plurales con `msgCantidad`
- [X] T026 [US1] Cierre de la historia 1: T018 en verde contra Django y contra Next.js detrás de Caddy (`E2E_RUTAS_NEXT=/simulacion*`), auditoría `web-design-guidelines` de `templates/simulaciones/`, `templates/base.html` y `frontend/src/app/simulacion/`, capturas a 360 y 1280 px, quickstart § 3.A y `qa-reviewer` de la fase

**Punto de control**: US1 funciona sola en las dos interfaces (MVP).

---

## Fase 4: Historia de usuario 2 — Premios determinados con las reglas de una jugada, en todo el histórico (Prioridad: P1)

**Objetivo**: [001] RN-33 deja de cortar por fecha (RN-11); el listado excluye categorías vacantes (RN-12), el resumen informa los pendientes (RN-13) y los renglones en revisión llevan su aviso (RN-05); cada renglón coincide con la comparación de una jugada (SC-002).

**Prueba independiente**: con el escenario de `preparar_e2e`, simular cada combinación de quickstart § 3.B y cotejar con el detalle público de cada sorteo.

### Pruebas de la historia 2 ⚠️ (escribir primero; deben fallar)

- [X] T027 [P] [US2] Reescribir en `tests/unit/test_comparacion.py` las pruebas de [001] AC-5.11 / RN-33 como `[006] AC-2.15, RN-11`: un concurso del 17/06/2024 y uno de 2015 con 6 aciertos en Primer Sorteo dan "Con premio — Primer Premio" (no `PENDIENTE_DETERMINACION`); lo mismo en La Segunda, Revancha, Siempre Sale (ganadora de 6) y Premio Extra (seis en el conjunto, sin exclusión)
- [X] T028 [P] [US2] Agregar a `tests/unit/test_simulacion.py` las pruebas de las reglas de HU-02 en `simular`: categoría alcanzada con `ganadores == 0` o `importe_individual == 0` y premios publicados → sin renglón y sin contar en `premios_por_modalidad` (RN-12, AC-2.14); importe `None` con premios publicados y `ganadores` "no disponible" → renglón con `importe_pendiente` (AC-2.5); premios sin publicar → renglón con `importe_pendiente`; `PENDIENTE_DETERMINACION` suma a `pendientes_determinacion` (RN-13, AC-2.12); `AVISO_EN_REVISION` → `en_revision=True` (AC-2.7); excluida del Premio Extra → ignorada (AC-2.10); y la **prueba de coherencia SC-002**: para al menos 30 pares (combinación, sorteo) que cubren AC-2.1 a AC-2.14, cada `PremioSimulado` coincide en modalidad, aciertos, categoría, importe e `importe_pendiente` con el `ResultadoModalidad` de `comparar_jugada`, y no hay `CON_PREMIO` no vacante sin renglón
- [X] T029 [P] [US2] Agregar a `tests/api/test_simulacion_api.py` y a `tests/integration/test_006_simulacion.py` las pruebas de HU-02 con el escenario de T014: un renglón por modalidad con premio (AC-2.4); Borrador y Premio Extra incompleto no aportan (AC-2.6, AC-2.8); vacante ausente; `importe_pendiente` → "Información de premios pendiente de publicación"; `en_revision` → insignia "Información en revisión"; `pendientes_determinacion` y la línea `sim.pendientes` solo si es > 0
- [X] T030 [P] [US2] Escribir `e2e/recorridos/006-hu02-reglas.spec.ts` con una comprobación por fila de quickstart § 3.B (AC-2.1 a AC-2.14) y la de AC-2.15 (detalle de la jugada de 2015 sin "Premio pendiente de determinación")

### Implementación de la historia 2

- [X] T031 [US2] Quitar de `dominio/comparacion.py` las dos ramas `if concurso.fecha_sorteo < FECHA_VIGENCIA_REGLAS` y su importación; actualizar el docstring del módulo (RN-33 → `[006] RN-11`) y el comentario de `FECHA_VIGENCIA_REGLAS` en `dominio/tipos.py` para que cite solo `[002] RN-25` (la extracción no cambia, research R-02) (hace pasar T027)
- [X] T032 [US2] Completar `simular` en `dominio/simulacion.py` con la regla de inclusión de data-model § 5: vacante (premios publicados y la categoría `codigo_categoria` con `ganadores == 0` o `importe_individual == 0`) → descartar; `PENDIENTE_DETERMINACION` → `pendientes_determinacion += 1`; `en_revision` desde `avisos`; docstring con `[006] RN-05, RN-12, RN-13` (hace pasar T028)
- [X] T033 [US2] Agregar a `templates/simulaciones/index.html` y a `frontend/src/app/simulacion/_componentes/resumen-simulacion.tsx` / `tabla-premios.tsx` la línea `sim.pendientes` / `sim.pendientes_uno` al pie del resumen (solo si > 0, sin insignia) y la `Insignia` "Información en revisión" debajo de la categoría (estado "En revisión" de `ui/patrones.md` § 4.5); exponer `pendientes_determinacion` y `en_revision` en la respuesta de T021 si faltara; `exportar_contratos` y `npm run api:tipos -w frontend` si cambió el esquema (hace pasar T029)
- [X] T034 [US2] Cierre de la historia 2: T030 en verde en las dos interfaces, auditoría `web-design-guidelines`, capturas, quickstart § 3.B y `qa-reviewer` de la fase

**Punto de control**: US1 y US2 completas; la simulación es exacta en todo el histórico.

---

## Fase 5: Historia de usuario 3 — Saber qué corregir cuando la combinación no es válida (Prioridad: P2)

**Objetivo**: los errores de la combinación y del período se ven junto a cada campo, con un resumen arriba, iguales desde el formulario y desde la dirección, y nunca con un resultado.

**Prueba independiente**: quickstart § 3.C, desde el formulario y escribiendo la dirección.

### Pruebas de la historia 3 ⚠️ (escribir primero; deben fallar)

- [X] T035 [P] [US3] Agregar a `tests/api/test_simulacion_api.py` las pruebas de `422` de [contracts/api.md](contracts/api.md) § 4: cada error de AC-3.1 a AC-3.5 con su `campo` y su `codigo`; varios errores a la vez en la misma respuesta (ejemplo de § 3); `pagina=0`, `abc` y `99` nunca dan `422` (AC-5.4)
- [X] T036 [P] [US3] Agregar a `tests/integration/test_006_simulacion.py` las pruebas de la vista con errores: resumen de errores con `role="alert"` y un enlace por campo; cada campo con error tiene `aria-invalid="true"` y `aria-describedby` hacia su mensaje; los mensajes van debajo de la rejilla con el formato "Número 5: El 07 ya está en la combinación" (`ui/patrones.md` § 5.6 / patrones.md § 2); los valores ingresados se conservan; no hay resumen ni listado (AC-3.1 a AC-3.6); la misma salida con los errores escritos a mano en la dirección (AC-3.6)
- [X] T037 [P] [US3] Escribir `e2e/recorridos/006-hu03-errores.spec.ts` (quickstart § 3.C): campo vacío, repetido "07"/"7", fuera de rango, fechas invertidas, fecha inexistente por la dirección; con y sin scripts (los mensajes son los mismos, AC-3.7); axe

### Implementación de la historia 3

- [X] T038 [US3] Agregar a `templates/simulaciones/index.html` el resumen de errores (`role="alert"`, `sim.errores_resumen` y enlaces a cada campo), `aria-invalid` y `aria-describedby` en cada campo con error y la lista de mensajes debajo de la rejilla con el icono `circle-x` y el nombre del campo, y los errores de "Fecha desde"/"Fecha hasta" junto a su campo (§ 3.3 de patrones) (hace pasar T036)
- [X] T039 [US3] Hacer que `frontend/src/app/simulacion/page.tsx` y `combinacion-campos.tsx` dibujen, ante un `422`, los mismos errores con el mismo marcado que T038 a partir de `errores[]` (`campo`, `mensaje`), con sus pruebas de Vitest en `combinacion-campos.test.tsx` (depende de T038)
- [ ] T040 [US3] Cierre de la historia 3: T037 en verde en las dos interfaces, auditoría `web-design-guidelines`, capturas con errores a 360 y 1280 px, quickstart § 3.C (incluida la revisión con lector de pantalla de AC-3.7) y `qa-reviewer` de la fase

---

## Fase 6: Historia de usuario 4 — Acotar la simulación a un período (Prioridad: P2)

**Objetivo**: "Fecha desde" y "Fecha hasta" opcionales, juntas o por separado, con ambos extremos incluidos y el período en el resumen.

**Prueba independiente**: quickstart § 3.D con sorteos entre 2015 y 2025.

### Pruebas de la historia 4 ⚠️ (escribir primero; deben fallar)

- [X] T041 [P] [US4] Agregar a `tests/integration/test_006_simulacion.py` y a `tests/api/test_simulacion_api.py` las pruebas de período: 01/01/2020–31/12/2021 solo considera sorteos de ese período y el resumen dice "del 01/01/2020 al 31/12/2021" (AC-4.1); solo `desde` → hasta el último sorteo; solo `hasta` → desde el primero (AC-4.2); período sin sorteos → `sim.sin_informacion` con 0 sorteos (AC-4.4); sorteo en el día exacto de un extremo, considerado (AC-4.5); las fechas llegan como `AAAA-MM-DD` y como `dd/mm/aaaa`
- [X] T042 [P] [US4] Escribir `e2e/recorridos/006-hu04-periodo.spec.ts` (quickstart § 3.D) con `<input type="date">` mediante `e2e/apoyo/calendario.ts`, sin usar `showPicker()`

### Implementación de la historia 4

- [X] T043 [US4] Agregar el `fieldset` "Período (opcional)" (`sim.periodo`, `sim.ayuda_periodo`) con "Fecha desde" y "Fecha hasta" (`<input type="date">`, `name="desde"`/`"hasta"`, en la misma fila desde 768 px, siempre desplegado) a `templates/simulaciones/index.html` y a `frontend/src/app/simulacion/_componentes/combinacion-campos.tsx` (o un `periodo-campos.tsx` hermano), con los valores de la consulta; el resumen ya muestra el período (T022) (hace pasar T041)
- [X] T044 [US4] Cierre de la historia 4: T042 en verde en las dos interfaces, auditoría `web-design-guidelines`, capturas, quickstart § 3.D y `qa-reviewer` de la fase

---

## Fase 7: Historia de usuario 5 — Recorrer los premios por páginas y compartir la simulación (Prioridad: P2)

**Objetivo**: 20 premios por página con la paginación común, enlaces que conservan la consulta y vuelven a "Premios", dirección compartible y página normalizada.

**Prueba independiente**: quickstart § 3.E con la combinación de más de 20 premios.

### Pruebas de la historia 5 ⚠️ (escribir primero; deben fallar)

- [X] T045 [P] [US5] Agregar a `tests/integration/test_006_simulacion.py` las pruebas de páginas: con más de 20 premios, `BarraResultados` "Premios 1 a 20 de N" y `Pagination` (AC-5.1); cada enlace de página lleva `n1`…`n6`, `desde`, `hasta` y `#premios` (AC-5.1, AC-5.5); `pagina=99` → última y `pagina=0`/`abc` → primera, sin redirigir (AC-5.4); números desordenados → mismo resultado y combinación ordenada en el resumen, campos en el orden ingresado (AC-5.6); con consulta, `<meta name="robots" content="noindex">`; sin consulta, sin `noindex` ([006] R-08)
- [X] T046 [P] [US5] Escribir `e2e/recorridos/006-hu05-paginas.spec.ts` (quickstart § 3.E): página 2, recarga, "Atrás", la misma dirección en un contexto nuevo sin sesión (AC-5.2, SC-005), foco en "Premios" tras seguir un enlace de página con y sin scripts (AC-5.5), página fuera de rango

### Implementación de la historia 5

- [X] T047 [US5] Agregar a `templates/simulaciones/index.html` la `BarraResultados` (`sim.barra_premios` / `_uno`, sin filtros aplicados) y la paginación común (`templates/ui/_paginacion.html`) con enlaces que conservan la consulta (`quini6.tablas.parametros_de`) y el fragmento `#premios`; y el bloque `<meta name="robots" content="noindex">` cuando hay consulta (hace pasar T045)
- [X] T048 [US5] Agregar lo mismo a `frontend/src/app/simulacion/page.tsx` con `barra-resultados.tsx` y `pagination.tsx` existentes (enlaces `<a>` comunes con `#premios`) y `metadata` con `robots: { index: false }` cuando hay consulta, con su prueba de Vitest (depende de T047)
- [X] T049 [US5] Cierre de la historia 5: T046 en verde en las dos interfaces, auditoría `web-design-guidelines`, capturas, quickstart § 3.E y `qa-reviewer` de la fase

---

## Fase 8: Cierre de la feature

**Propósito**: rendimiento, verificación final, documentos y mantenimiento.

- [X] T050 Escribir `tests/integration/test_006_rendimiento.py` ([006] R-04, NFR-004): crea 1.300 concursos con las cinco modalidades, números y premios publicados (con `bulk_create`, sin pasar por los servicios) y mide `datos_publicados(None, None)` + `simular` para 5 combinaciones; falla si alguna supera 1,5 s; corre en la suite normal (SQLite) y, en la verificación final, también contra PostgreSQL en el entorno paritario (sin agregar marcadores nuevos a pytest); si no cumple, aplicar las medidas de research R-04 en su orden y registrar la justificación en `plan.md`
- [X] T051 [P] Medir con `npm run lhci -- --base <enrutador> --ingreso <Django directo>` la página `/simulacion/` con y sin consulta y confirmar que no supera el presupuesto de JavaScript de [003] R-24 para páginas públicas
- [X] T052 Verificación final: escenarios A a F de [quickstart.md](quickstart.md) en las dos interfaces, en claro y oscuro, a 360 y 1280 px, y la medición de § 4 contra PostgreSQL 16 con el histórico completo (20 combinaciones; al menos 19 por debajo de 2 s, SC-003); registrar resultados, tiempos y SC-001 a SC-008 en `specs/006-simulacion-historico/verificacion-final.md`
- [X] T053 [P] Agregar notas de enmienda, sin reescribir el texto, en `specs/001-quini6-mvp/spec.md`: en RN-33, en AC-5.11 y en las filas de casos límite "Información histórica insuficiente para determinar premio" y "Reglas actuales distintas de las históricas", con un enlace a la spec 006 (RN-11, AC-2.15) ([006] R-14)
- [X] T054 [P] Actualizar `specs/README.md` con la fila de la feature 006 y su estado
- [X] T055 Revisión de `qa-reviewer` sobre la feature completa (`git diff main...HEAD`); cada hallazgo vuelve al agente que lo hizo y se revisa de nuevo
- [X] T056 **Mantenimiento de `CLAUDE.md`**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec (p. ej. "[006] …"). No incluir entradas por incluir: solo información transversal y relevante que puedan aprovechar futuras features. Candidatas (plan, Cierre): toda evaluación de una combinación contra un sorteo pasa por `dominio.comparacion.comparar_jugada`; [001] RN-33 ya no corta por fecha y `FECHA_VIGENCIA_REGLAS` solo rige la extracción de [002]; `resultados.consultas.datos_publicados` como lectura masiva de lo publicado; una categoría vacante nunca se muestra como premio de "$ 0,00"; la app `simulaciones` entre las apps por módulo; las consultas `GET` sin efectos (Simulación) no llevan validación previa en el cliente, solo los formularios que escriben (excepción aprobada el 13/12/2026)

---

## Dependencias y orden de ejecución

### Dependencias entre fases

- **Fase 1 (Preparación)**: sin dependencias. T002 depende de T001. Las tres puertas pueden presentarse juntas.
- **Fase 2 (Base)**: T005 a T008 y T010, T011, T013 no esperan a la Fase 1 (no tienen texto visible ni interfaz); T009 espera T003; T014 puede empezar en cualquier momento. **Bloquea todas las historias.**
- **US1 (Fase 3)**: después de la Fase 2. Su interfaz (T022 a T025) espera T002; su API (T021) espera T004.
- **US2 (Fase 4)**: después de US1 (completa `simular` y la pantalla de US1). T027 y T031 (RN-11) no dependen de US1 y pueden hacerse en cuanto termine la Fase 2.
- **US3, US4 y US5 (Fases 5 a 7)**: después de US1; son independientes entre sí, pero las tres tocan `templates/simulaciones/index.html` y `frontend/src/app/simulacion/`, así que se hacen **una tras otra** (en el orden de la spec), no en paralelo.
- **Cierre (Fase 8)**: después de las historias que se entreguen. T050 puede escribirse en cuanto exista T019.

### Dentro de cada historia

- Pruebas primero (deben fallar) → dominio → vista y API → plantilla de Django → Next.js → E2E → cierre.
- `dominio/mensajes.py` y `contratos/` (T009, T021, T033): nunca en paralelo con otra tarea que los toque.

### Oportunidades de paralelismo

- Fase 2: T005, T006 y T007 (archivos de prueba distintos), y luego T010 y T011 (dominio y consultas).
- US1: T015, T016, T017 y T018 juntas; T025 en paralelo con T023.
- US2: T027, T028, T029 y T030 juntas; T031 en paralelo con T032 (archivos distintos).
- Cierre: T051, T053 y T054.

## Ejemplos de ejecución en paralelo

```text
# Fase 2, pruebas de la base (backend-engineer, tres tareas a la vez):
T005 tests/unit/test_simulacion.py           (leer_consulta)
T006 tests/integration/test_006_simulacion.py (datos_publicados)
T007 tests/unit/test_estructura_006.py

# Historia 1, pruebas (dos agentes):
backend-engineer : T015 tests/unit/test_simulacion.py · T016 tests/api/test_simulacion_api.py · T017 tests/integration/test_006_simulacion.py
frontend-engineer: T018 e2e/recorridos/006-hu01-simular.spec.ts

# Historia 2, implementación (archivos distintos):
backend-engineer : T031 dominio/comparacion.py + dominio/tipos.py
backend-engineer : T032 dominio/simulacion.py
```

## Estrategia de implementación

### MVP primero (US1)

1. Fase 1: las tres aprobaciones.
2. Fase 2: base.
3. Fase 3: US1 en las dos interfaces. **Parar y validar** con quickstart § 3.A: ya se puede simular una combinación sin cuenta.

### Entrega incremental

1. US1 → MVP (los sorteos anteriores al 18/06/2024 todavía aparecen como "Premio pendiente de determinación" y no se listan).
2. US2 → exactitud en todo el histórico (RN-11), vacantes y pendientes: **la simulación queda completa en su contenido**. Conviene entregar US1 y US2 juntas.
3. US3 → errores presentables; US4 → período; US5 → páginas y dirección compartible.
4. Cierre.

### Notas

- Una tarea por commit, con los IDs de la spec en el mensaje.
- Ninguna tarea agrega una dependencia, un modelo o una migración; si alguna lo necesitara, se detiene y se consulta (Const. I, XI).
