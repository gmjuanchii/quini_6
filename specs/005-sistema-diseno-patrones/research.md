# Research: Sistema de diseño y patrones de pantalla

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md) | **Fecha**: 30/11/2026

Cada decisión se cita desde el código y las tareas como `[005] R-NN`. Insumos: [auditoría](../../docs/audits/ui-ux-audit-2026-11-30.md) (`UX-…`), [dirección visual](../../docs/diseno/direccion-visual-2026-11-30.md) (`DV D-…`), [propuesta](../../docs/diseno/propuesta-implementacion-2026-11-30.md) (`P-…`), el código en `main` (`dd5409f`) y las skills `frontend-design`, `web-design-guidelines` (snapshot `434b7f9`) y `react-best-practices`.

No quedan "NEEDS CLARIFICATION": las dos dudas que aparecieron al planificar (nombre de la Extracción histórica y navegación entre 768 y 1023 px) las respondió el responsable el 30/11/2026 y se registraron en la spec (Clarifications, sesión `/speckit-plan`).

---

## R-01 — Orden de entrega y puertas de aprobación

**Decisión**: cinco etapas, cada una entregable y verificable sola, con dos puertas de aprobación antes de tocar pantallas:

| Etapa | Historias | Puerta de entrada |
|-------|-----------|-------------------|
| 1 — Correcciones | HU-01 | Textos de HU-01 ([contracts/mensajes.md](contracts/mensajes.md) § 2 y § 3): **aprobados el 30/11/2026** |
| 2 — Fundamentos | HU-02 | — (produce el documento de patrones y los componentes) |
| 3 — Aplicación | HU-03 → HU-04 → HU-05 → HU-06 → HU-07 → HU-08 | **Patrones aprobados** (FR-009, Const. X) y textos ‡ de cada historia aprobados (FR-023) |
| 4 — Cambios funcionales | HU-10, HU-11 | Ampliación de la API ([contracts/api.md](contracts/api.md)): **aprobada el 30/11/2026** |
| 5 — Renovación visual | HU-09 | Prueba visual de tipografía decidida por el responsable (AC-9.9) |

**Motivo**: el orden de la propuesta (P-01, § 3) va del mayor riesgo para los datos al menor; HU-09 va al final para atribuirle sus efectos por separado (spec, "Por qué esta prioridad"). HU-10 y HU-11 reutilizan la paginación y la barra de resultados de la Etapa 3, por eso van después; son independientes de HU-09 y pueden adelantarse si el responsable lo pide. Ninguna etapa se publica en la misma ventana que una conmutación de [003] (R-28 de [003], Supuestos).

**Alternativas**: restilado primero (descartada: mezclaría efectos visuales con los de composición); una sola entrega (descartada: P-01 pide HU-01 entregable sola).

## R-02 — Dónde vive el documento de patrones

**Decisión**: el borrador completo está en [contracts/patrones.md](../../ui/patrones.md). Al aprobarlo, la primera tarea de la Etapa 3 lo **mueve** (`git mv`) a `ui/patrones.md` con el estado "Aprobado ‹fecha›" y deja en `contracts/` solo un enlace. Desde ahí es la referencia viva que `CLAUDE.md` § Diseño pide leer.

**Motivo**: la aprobación forma parte del plan (spec FR-009, propuesta Etapa 0) y un documento aprobado no debe duplicarse. `ui/` es común a las dos interfaces, como los tokens.

**Alternativas**: escribirlo directo en `ui/` durante el plan (descartada: el plan no modifica el repositorio fuera de la carpeta de la feature); dos copias (descartada: divergen).

## R-03 — Singular y plural en el catálogo (FR-004, UX-TXT-01)

**Decisión**: generalizar la convención que ya existe (`rot.est_considerados` / `rot.est_considerados_uno`): toda clave con una cantidad que puede valer 1 tiene una gemela `‹clave›_uno`. Se agregan `mensaje_cantidad(clave, n, **valores)` en `dominio/mensajes.py` y `msgCantidad(clave, n, valores)` en `frontend/src/lib/mensajes.ts`: usan `‹clave›_uno` si `n == 1` y `‹clave›` en cualquier otro caso (0 va en plural en español). El filtro de plantilla `{% msg_cantidad "clave" n %}` llama a la función de Python. Una prueba (`tests/unit/test_mensajes_plurales.py`) recorre las claves con `{n}`, `{m}`, `{total}` o `{cantidad}` y exige su gemela `_uno`, salvo una lista cerrada con el motivo (por ejemplo, `rot.adm_categoria_ganadora`: una categoría nunca premia 1 acierto). Los textos con tres cantidades (`lote.terminado`) se reescriben como "rótulo: cantidad" para no combinar plurales.

**Motivo**: sin dependencias (`Intl.PluralRules` resolvería solo el lado de Next.js), la misma regla en las dos interfaces y verificable contra el catálogo exportado (`contratos/mensajes.json`).

**Alternativas**: `ngettext` de Django (descartada: el proyecto no usa i18n ni `.po`, `CLAUDE.md`); textos con "(s)" (descartada: ilegible y no cumple AC-1.4).

## R-04 — Resumen de modalidades de "Administrar sorteos" (AC-5.5, FR-015)

**Decisión**: una función pura `dominio/resumen_modalidades.py::resumir(bloques)` recibe la lista de `(EstadoBloque, correccion_en_preparacion)` de un sorteo y devuelve `ResumenModalidades` ([data-model.md](data-model.md) § 1). Publicados = `EstadoBloque.publicado` (Publicado o En revisión), como en el resto del dominio. Tono `neutral` si no hay bloques en borrador, observados ni con corrección en preparación (solo quedan sin cargar o nada pendiente); `warning` en otro caso (RN-05: ámbar solo para lo que pide atención). El texto se arma con las claves `resumen.*` en el orden fijo de AC-5.5.

- Django: `consultas.listado_admin` ya tiene los bloques de cada sorteo (`ResumenSorteo`, R-22 de [004]); la vista agrega el resumen a cada fila.
- API: **campo compatible** `resumen_modalidades: {texto, tono}` en `SorteoListadoDTO` ([contracts/api.md](contracts/api.md) § 2.1). Next.js lo dibuja tal cual.

**Motivo**: una sola implementación de la regla (Const. XI) y el mismo patrón que `revision` y `completitud`, que la API ya entrega con su texto. El listado de la API ya trae el estado de cada bloque (`filas[].bloques[].estado`), pero calcularlo también en TypeScript duplicaría una regla de negocio y sus plurales.

**Alternativas**: función gemela en `lib/` con casos compartidos (descartada: dos implementaciones de una regla); minimatriz 5 × 2 de la auditoría (descartada por P-05).

## R-05 — Filtros aplicados que se quitan de a uno (RN-04, AC-5.3, P-06)

**Decisión**: cada filtro aplicado es un **enlace GET** a la misma dirección del listado sin ese parámetro y sin `pagina` (se vuelve a la primera página). Lo arma Django en una función pura de `quini6/tablas.py` (`filtros_aplicados(parametros, rotulos, quitar)`) a partir de los parámetros ya validados; la API lo entrega como campo compatible `aplicados_lista: [FiltroAplicadoDTO]` en `FiltrosSorteosDTO` y en la respuesta de `GET /extracciones/`. Texto visible "‹Rótulo›: ‹valor›" ("Año: 2026"); nombre accesible "‹Rótulo›: ‹valor›, quitar filtro" (empieza con el texto visible, FR-007). Con dos filtros de rango del mismo grupo (número desde/hasta) cada uno es un elemento propio. `resumen_texto` se conserva en la API por compatibilidad, pero ninguna pantalla lo muestra.

**Motivo**: funciona sin scripts (NFR-003), la dirección refleja el estado (`web-design-guidelines`, Navigation & State) y las dos interfaces muestran lo mismo porque lo calcula un solo lado.

**Alternativas**: casillas que se desmarcan y reenvían (descartada: requiere un formulario y un botón por chip); calcular los enlaces en `lib/tablas.ts` (descartada por el mismo motivo que R-04).

## R-06 — Filtros plegados solo en el teléfono (RN-03, AC-5.9)

**Decisión**: el formulario de filtros sigue dentro de `<details>` con `<summary>` "Filtros (n)". Desde 768 px, con `@supports selector(::details-content)`, el `summary` se oculta y `::details-content` se muestra siempre (`content-visibility: visible; display: contents`), de modo que en escritorio los filtros se ven abiertos sin depender del atributo `open`. En navegadores sin soporte, el escritorio conserva el plegado actual (mejora progresiva). El servidor dibuja `open` cuando hay un error de validación (caso límite "filtro inválido").

**Motivo**: sin JavaScript (R-24 de [003]) y sin duplicar el formulario; el comportamiento de hoy es el piso.

**Alternativas**: dos formularios, uno por ancho (descartada: dos controles con el mismo nombre en el árbol de accesibilidad); un script que quite `open` (descartada: suma JavaScript y no funciona sin scripts).

## R-07 — Paginación única (RN-10, P-07)

**Decisión**: `Pagination` (`templates/ui/_paginacion.html` y `components/pagination.tsx`) tiene una sola variante: números de página con ventana (primera, última, actual ± 1, "…" para los saltos), "Anterior", "Siguiente" y "Página N de M"; la actual con `aria-current="page"`. Se retira el parámetro `numeros`. Conserva filtros y orden con `parametros_de` (Django) y `lib/tablas.ts` (Next.js), como hoy. Parámetro opcional `ancla` que agrega `#‹id›` a cada enlace (HU-10). Por debajo de 768 px se muestran solo la primera, la actual y la última página (RN-10, CHK044; "Anterior" y "Siguiente" cubren las vecinas), para no desbordar a 360 px; cada enlace mide 44 × 44 px.

**Foco al cambiar de página con ancla (AC-10.1)**: el título de la sección lleva `id="todos-los-sorteos"` y `tabindex="-1"`. Al seguir el enlace, el navegador desplaza la vista al título y fija ahí el punto de partida del foco ("scroll to the fragment" del estándar HTML): la siguiente Tab parte del título y el lector de pantalla lee desde él, con y sin scripts, sin JavaScript nuevo. Los enlaces son `<a>` comunes (navegación completa) en las dos interfaces: en Next.js, `Pagination` usa `<a>` y no `next/link`, cuya navegación del cliente no fija el punto de partida del foco en el fragmento (hallazgo I2 de `/speckit-analyze`). Se verifica con NVDA (la revisión manual de [003], Supuestos). No se usa `autofocus`, que `web-design-guidelines` desaconseja en el teléfono y que React no reproduce en el HTML del servidor.

**Alternativas**: dos variantes (descartada por P-07); mover el foco con un script (descartada: JavaScript solo para esto y distinto sin scripts).

## R-08 — Listado público paginado (HU-10, FR-026)

**Decisión**: `consultas` del listado público usa `quini6.tablas.paginar(..., tamano=20)` (página inválida → 1; mayor que la última → la última, como [004] AC-6.10, y es lo que ya hace `paginar`). La vista de Resultados lee `?pagina=`; "Últimos resultados" y la búsqueda no cambian. La API `GET /sorteos/?pagina=` pasa a paginar de verdad (hoy devuelve una sola página y acepta `pagina` "por compatibilidad", [003] api.md § 2) y suma `desde`, `hasta`, `tiene_anterior` y `tiene_siguiente` (compatibles) para el total "Sorteos 1 a 20 de 105". Con un solo sorteo o ninguno no se dibuja la paginación (caso límite). Respuesta pública, `Cache-Control: no-cache` como hoy, sin sesión (Const. III).

**Motivo**: reutiliza la paginación existente y probada; el cambio de semántica de `GET /sorteos/` es el aprobado por P-08 y se registra en el contrato.

**Alternativas**: "Ver todos" con los últimos N (descartada: D-01 fijó 20 por página).

## R-09 — Datos de estado de la entrada de Administración (HU-11, FR-027)

**Decisión**: `resultados.consultas.conteo_revision(hoy)` calcula, en cada consulta, cuántos sorteos están en `LISTO` y en `CON_ERRORES` con **la misma evaluación** que el filtro "Revisión" del listado: `resumen_por_bloque` de todos los sorteos → los que tienen pendientes → `servicios.revision_de_sorteos` (`dominio/revision_sorteo.py`). Se extrae de `ids_filtrados` la parte común para que el filtro y el conteo llamen a la misma función. `cuentas.consultas.cantidad_administradores()` cuenta las cuentas con el permiso. `quini6/vistas_admin.opciones()` agrega a cada opción su `DatoEstado` ([data-model.md](data-model.md) § 2); la API lo expone como campo compatible `estado` en cada opción de `InicioAdministracionDTO`. Los enlaces van a `/administracion/concursos/?revision=listo` y `?revision=con_errores` (los valores que ya acepta el filtro). Presentación: texto en `muted-foreground` con las cantidades como enlaces en `primary`, sin color de estado (AC-11.4 pide tono neutro para "Sin pendientes"; el patrón lo extiende a todos los casos para no sumar insignias a una tarjeta de navegación).

**Motivo**: AC-11.2 exige que la cantidad coincida con el total del listado filtrado; usar la misma función lo garantiza por construcción ([004] RN-22, `CLAUDE.md` [004]). NFR-006: nada se guarda. El costo es el del filtro "Revisión" ya aprobado en [004] (evalúa solo versiones pendientes, R-22).

**Alternativas**: guardar contadores (descartada por NFR-006); contar con una consulta propia (descartada: podría discrepar del listado).

## R-10 — Componentes compartidos (HU-02, FR-010)

**Decisión**: cada componente nuevo o consolidado existe como fragmento de Django en `templates/ui/` y como **componente de servidor** de React en `frontend/src/components/`, con el mismo marcado, rol y nombre accesible, clases de `ui/variantes.json` y una historia de Storybook por estado ([contracts/componentes.md](contracts/componentes.md)). Ninguno agrega `"use client"`. Los nuevos: `PageHeader`, `BarraResultados`, `FiltroAplicado`, `ListaDatos`, `Confirmacion` (contenido común de la página y del diálogo), `SeccionDetalle`. Los consolidados: `Filtros` (generaliza `FiltrosSorteos`), `StatusBadge` (absorbe `.estado` e `InsigniaRevision`), `Pagination`, `EmptyState` (nivel de encabezado), `DataTable` (tipo de columna), `Button` (píldora, `sm` desde `md`, `data-variante`), `SelectorArchivos`, `FrequencyChart`, `TarjetaOpcion` (dato de estado). `.estado` queda como alias de `StatusBadge` durante la Etapa 3 y se retira al terminarla (prueba que falla si queda algún uso).

**Reglas de `react-best-practices` que aplican**: componentes de servidor por defecto (`server-serialization`: nada de datos a componentes de cliente); importaciones directas, sin archivos índice (`bundle-barrel-imports`); `rendering-conditional-render` (ternario en lugar de `&&` con números: `0 && …` dibujaría "0" en el resumen y en los datos de estado); `server-parallel-fetching` en la entrada de Administración (la página pide una sola operación); `rendering-hoist-jsx` para los iconos estáticos. No aplican las de datos en el cliente ni las de re-render: los componentes nuevos no tienen estado.

**Motivo**: presupuesto de JavaScript (R-24 de [003], NFR-005, SC-009) y paridad (NFR-001).

## R-11 — Confirmación única (HU-03, RN-09, FR-012)

**Decisión**: un fragmento `ui/_confirmacion.html` y un componente `confirmacion.tsx` con el contenido común: título en forma de pregunta (`h1` en la página, título del diálogo en el diálogo), `ListaDatos`, `Callout` de consecuencias (`danger` si es irreversible), campo de confirmación opcional, pie con "Cancelar" (`secundario`, foco inicial) a la izquierda y la acción a la derecha. La página lo envuelve en una tarjeta centrada de 32 rem (`--container-confirmacion`) bajo el `PageHeader` (ruta y "Volver"); el diálogo (`ConfirmDialog`, solo eliminar extracción y quitar permiso, AC-3.5) lo envuelve en `<dialog>` / `AlertDialog`. A 360 px el pie se invierte en columna (`flex-col-reverse`): la acción arriba a todo el ancho y "Cancelar" debajo (AC-3.4), sin cambiar el orden del DOM (Cancelar primero, como hoy).

**Motivo**: misma composición por construcción; el foco inicial en "Cancelar" ya es regla de [003] (AC-2.3).

## R-12 — Botón principal: regla y verificación (RN-01, SC-004)

**Decisión**: `Button` emite `data-variante="‹variante›"` en las dos interfaces. La prueba E2E `e2e/apoyo/patrones.ts::principalesVisibles(page)` cuenta los botones y enlaces visibles con `data-variante="principal"` fuera del encabezado global y falla si hay más de uno por pantalla (o por sección de bloque en el panel). A 360 px, `principalATodoElAncho` comprueba que el principal mida el ancho del contenedor. Los guiones siguen encontrando los controles por rol y nombre; el atributo solo se usa para contar.

**Motivo**: SC-004 es medible solo si la variante es observable; un atributo de datos no cambia el rol ni el nombre accesible.

## R-13 — Navegación y palabras partidas (UX-NAV-01, AC-1.2, FR-002)

**Decisión**: (1) `overflow-wrap: anywhere` deja de aplicarse a `body` y pasa a la clase `.contenido-usuario` (correos, nombres de archivo, direcciones, motivos escritos por una persona); el resto usa `overflow-wrap: break-word`, que solo corta una palabra que no entra sola en la línea. (2) Enlaces de la navegación y encabezados de tabla con `white-space: nowrap`; insignias y botones como elementos atómicos (`display: inline-flex; max-width: 100%`, sin `nowrap`): ocupan una línea, si no caben pasan enteros a la siguiente y, solo si tampoco entran solos (por ejemplo, con zoom al 200 %), su texto pasa a dos líneas dentro de ellos, sin desplazamiento horizontal (caso límite de la spec; `nowrap` lo impediría, hallazgo I5 de `/speckit-analyze`). (3) **Navegación horizontal desde 1024 px** (`lg`); por debajo, el botón "Menú" existente (decisión del responsable, spec Clarifications `/speckit-plan`). [003] AC-5.4 sigue cumpliéndose. (4) La prueba E2E `palabras-sin-partir` mide, a 768, 820, 880, 1024 y 1280 px, que cada enlace de la navegación y cada encabezado de tabla ocupe una sola línea (alto ≤ alto de línea + relleno).

**Alternativas**: navegación horizontal compacta desde 768 px (descartada por el responsable: no entra con sesión de administrador).

## R-14 — Tablas (RN-06, AC-1.10, AC-7.4, AC-9.6, UX-A11Y-03)

**Decisión**:

- **Tipo de columna** en `DataTable`: `texto` (izquierda), `numero` (número de sorteo, izquierda, cifras tabulares), `fecha` (izquierda, cifras tabulares), `cifra` (importes, cantidades y porcentajes: derecha, cifras tabulares, **encabezado también a la derecha**). `.cifras` vuelve a significar solo `tabular-nums`; la alineación la da `.a-la-derecha`, que se aplica a `th` y `td` de la columna.
- **Encabezado** sin banda: texto `muted-foreground` de 14 px, peso 500, borde inferior de 1 px (RN-11, se aplica en HU-09; en HU-01 solo cambia la alineación).
- **Frecuencias**: la tabla toma un ancho máximo de 32 rem (`--container-datos`) y la fila del número consultado se resalta entera (`aria-current="true"` + fondo `accent` suave + texto), no solo la primera celda (AC-7.4).
- **Teléfono**: en la tarjeta de fila, los datos cortos (fechas, números, cifras, insignias) muestran rótulo y valor en la misma línea (`display: flex; justify-content: space-between`); los largos siguen en dos líneas (AC-5.9).
- **Premios de una extracción y formulario de premios**: una tabla con categorías como filas y datos como columnas; a 360 px, una tarjeta por categoría con sus datos rotulados (AC-6.5). En el formulario, el `<td>` deja de recibir `.campo` (la clase va en un envoltorio interno: causa de UX-FOR-01).

## R-15 — Gráfico de frecuencias legible a 360 px (AC-7.5, UX-A11Y-02)

**Decisión**: `FrequencyChart` genera en el servidor **dos orientaciones** del mismo SVG con la misma función: barras verticales (desde 768 px, la actual) y barras horizontales (por debajo), con un `viewBox` cuyo ancho de referencia es 360 px para que 12 unidades sean 12 px al dibujarse. CSS muestra una u otra (`hidden md:block` / `md:hidden`); la oculta sale del árbol de accesibilidad por `display: none`, así que se anuncia un solo `role="img"`. La tabla de frecuencias sigue presente ([003] AC-7.5).

**Motivo**: el servidor no conoce el ancho; dos SVG sin JavaScript son la solución más simple. El costo es marcado del servidor (46 barras más), no JavaScript.

**Alternativas**: barras horizontales en todos los anchos (descartada: cambia el escritorio sin pedido); medir con un script (descartada: JavaScript y sin scripts no funciona).

## R-16 — Tokens renovados y `theme-color` (HU-09, RN-11, AC-2.7)

**Decisión**: los valores de RN-11 se escriben en `ui/tokens.css` (tres bloques: claro, oscuro elegido y oscuro del dispositivo, idénticos entre sí como hoy) y en [contracts/tokens.md](contracts/tokens.md), con el contraste medido de cada par (calculado el 30/11/2026, verificado por `ui/tokens.test.ts`). Tokens nuevos en `@theme`: `--radius-badge: 0.375rem`, `--container-confirmacion: 32rem`, `--container-datos: 32rem`. Botones con `rounded-full`; `--q-shadow-1` pasa a ser el anillo de borde de la dirección visual; las tarjetas usan `border` y no `shadow-1`; `shadow-2` solo en menú ⋮, Toast y diálogo.

**`theme-color` (AC-2.7)**: con tema elegido, un `<meta name="theme-color">` con el fondo de ese tema; con "Según el dispositivo", dos `<meta>` con `media="(prefers-color-scheme: light|dark)"`, que el navegador cambia solo (caso límite "tema cambiado con la página abierta"). Los dos valores viven en `quini6/tema.py` y `lib/tema.ts`; `ui/tokens.test.ts` y una prueba de `pytest` verifican que coincidan con `--q-background` de cada tema. Se aplica en HU-02 con los fondos actuales y se actualiza en HU-09.

En Next.js, `layout.tsx` lee la cookie `quini6_tema` en el servidor (como hoy para `data-theme`) y escribe el `<meta>` sin script, así que no hay parpadeo entre lo que dibuja el servidor y lo que hidrata el navegador (checklist CHK046).

**Motivo**: un solo lugar por valor (`CLAUDE.md` [003]); el meta necesita un color literal y la prueba evita que diverja.

## R-17 — Tipografía: prueba visual y autoalojamiento (AC-9.9, FR-025, P-10)

**Decisión**:

1. **Criterios de la alternativa** (filtran candidatas antes de la prueba): licencia OFL; `woff2` variable con subconjunto latino ≤ 60 kB por estilo; cifras tabulares (`tnum`) y `0` distinguible de `O`; glifos de `ñ ¿ ¡ º ª` ("N.º"); buena lectura a 14 px. `frontend-design` descarta Inter, Roboto y Arial como elección deliberada.
2. **Candidata principal**: *Atkinson Hyperlegible Next* (Braille Institute, OFL), diseñada para distinguir caracteres parecidos (`0/O`, `1/l/I`), que es justo el riesgo de una aplicación de números de dos cifras leída desde el teléfono por personas de todas las edades. **Reserva**: *IBM Plex Sans* (OFL, cifras tabulares comprobadas) si la principal no cumple el punto 1 al descargarla.
3. **Prueba visual** (tarea de HU-09): capturas de las bolillas (Resultados), la tabla de premios (detalle de sorteo) y la navegación, a 360 y 1280 px, en ambos temas, con la fuente del sistema y con la candidata; el responsable elige (AC-9.9).
4. **Si se elige la propia**: archivos en `ui/fuentes/`, copiados por `npm run vendor` a `static/fuentes/`; un único `@font-face` en `ui/base.css` con `font-display: swap` y una fuente de reserva con métricas ajustadas (`size-adjust`, `ascent-override`) para que la carga no mueva el diseño (caso límite); `<link rel="preload" as="font" crossorigin>` en `base.html` y `layout.tsx` hacia `/static/fuentes/…` (servido por Django y WhiteNoise; Caddy ya envía `/static/` a Django). **Nunca `next/font`**, que cambia el nombre de la familia y rompería la igualdad entre interfaces (DV § 11). Se mide aparte con `npm run lhci` (NFR-005).
5. **Si se elige la del sistema**: se registra la decisión en `CLAUDE.md` y no se agrega nada.

**Motivo**: la decisión es del responsable (P-10); el plan fija los criterios, la candidata y el método para que la prueba sea comparable. Una fuente es un recurso estático, no una dependencia de software (`CLAUDE.md`, "dependencias cerradas"), pero se justifica en el plan (Complexity Tracking).

## R-18 — Pruebas que habrían detectado los defectos (propuesta § 6)

**Decisión**:

| Prueba | Dónde | Detecta |
|--------|-------|---------|
| Columnas del formulario de premios: cada campo dentro del rango horizontal de su encabezado a 1280 px | `e2e/recorridos/005-hu01-correcciones.spec.ts` | UX-FOR-01, AC-1.1 |
| Palabras sin partir en navegación y encabezados de tabla a 768/820/880/1024/1280 | `e2e/apoyo/patrones.ts` | UX-NAV-01, SC-002 |
| `wcag21a` agregado a `e2e/apoyo/accesibilidad.ts`; `color-contrast` en oscuro | todos los guiones | UX-A11Y-04, SC-005 |
| Botones principales ≤ 1 y a todo el ancho a 360 px | `e2e/apoyo/patrones.ts` | SC-004, RN-01 |
| Objetivos ≥ 44 px a 360 px (todos los controles visibles) | `e2e/apoyo/patrones.ts` | SC-006 |
| Paridad: mismo `h1`, encabezados y botones visibles por estado de pantalla | `e2e/apoyo/paridad.ts` + `E2E_RUTAS_NEXT` | SC-007, NFR-001 |
| Alto de "Administrar sorteos" con 50 sorteos ≤ 4.000 / 12.000 px | `005-hu05-listados.spec.ts` (datos de `preparar_e2e` con > 50 sorteos) | SC-003 |
| Plurales del catálogo | `tests/unit/test_mensajes_plurales.py` | FR-004 |
| Textos prohibidos: voseo y usted ampliados (`publiques`, `guardes`, `Dejá`, `Puede elegir`, `Vuelva`, `Confirmá`) | `tests/unit/test_textos_prohibidos.py` | FR-022 |
| Tokens y `theme-color` | `ui/tokens.test.ts`, `tests/unit/test_tema.py` | SC-008, AC-2.7 |
| Resumen de modalidades y datos de estado (casos de AC-5.5, AC-11.x) | `tests/unit/test_resumen_modalidades.py`, `tests/integration/test_005_hu11_inicio_admin.py` | FR-015, FR-027 |
| Contrato de la API | `tests/api/` + `exportar_contratos` + `npm run api:tipos -w frontend` | compatibilidad v1 |
| Alias `.estado` retirado | prueba estructural en `tests/unit/test_estructura_005.py` | FR-018 |
| Presupuesto de JavaScript | `npm run lhci` antes y después de cada etapa | SC-009 |

Además, capturas de 360/768/1280 px × claro/oscuro × Django/Next.js antes y después de cada etapa para revisión humana (no comparación de píxeles), con el guion de la auditoría incorporado a `e2e/` como `npm run capturas -w e2e` (solo lectura).

## R-19 — Paridad pendiente de verificar (UX-PAR-01, UX-PAR-03)

**Decisión**: antes de corregir, reproducir con la compilación de producción (`npm run build -w frontend && npm run start -w frontend`) detrás de Caddy, con los guiones de la 404 y del proyecto `sin-scripts` y `E2E_RUTAS_NEXT` con las rutas afectadas. Si la 404 de un sorteo inexistente sigue en blanco, se corrige para que la página del sorteo resuelva el 404 de la API con `notFound()` antes de empezar a dibujar y muestre `not-found.tsx` (la hipótesis a confirmar es que el documento de reserva `#__next_error__` aparece cuando el 404 llega después de iniciado el streaming). Si el campo de fecha muestra dos calendarios sin scripts, el botón "Abrir calendario" de Next.js lleva la misma marca `solo-con-scripts` que en Django.

**Motivo**: la auditoría solo vio `next dev` (§ 2.8); corregir sin reproducir podría cambiar algo que funciona.

## R-20 — Vocabulario por destino y "Volver" (RN-12, AC-8.1, AC-8.2)

**Decisión**: un nombre por destino, el mismo en ruta, título y "Volver" ("← ‹nombre del nivel anterior›"), con la tabla completa en [contracts/patrones.md](../../ui/patrones.md) § 4.6 y los textos en [contracts/mensajes.md](contracts/mensajes.md) § 7. Excepción aprobada: el botón "Extraer sorteo" lleva a "Extracción histórica". El `BackLink` se arma desde la misma lista de niveles que `RutaNavegacion` (penúltimo nivel), de modo que no pueden divergir: `PageHeader` recibe `niveles` y dibuja ambos.

**Motivo**: hoy el texto y el destino de "Volver" se escriben a mano en cada plantilla (UX-NAV-04); derivarlo de la ruta lo hace imposible de olvidar.

## R-21 — Altura de la ruta en el teléfono (AC-8.3, P-11)

**Decisión**: a 360 px la ruta se dibuja en una sola línea con `overflow-x: auto` propio (sin desplazar la página) y texto de 14 px, y "Volver" comparte la línea siguiente con un margen menor; el título usa `text-wrap: balance`. AC-8.3 se mide comparando el alto del bloque ruta + volver + título contra la captura de antes de la feature en la misma pantalla.

**Alternativas**: ocultar la ruta en el teléfono (descartada por P-11 y [004] AC-3.5).

## R-22 — Selector de archivos y disparadores de `<details>` (AC-4.2, AC-4.3)

**Decisión**: `::file-selector-button` toma las clases de la variante `secundario` (desde `ui/dominio.css`, porque no se puede aplicar una clase a un pseudo-elemento) y el `<label>` que envuelve el control dibuja un área con borde punteado `border-input`; el control nativo se conserva (sin scripts). Los `summary` de "Marcar como Observado", "Marcar en revisión" y "Corregir" reciben las clases de `boton.secundario` y ocultan el triángulo del navegador (`list-style: none`, `::-webkit-details-marker`), con 44 px de alto; el motivo usa `Field` (error con icono).

**Motivo**: el aspecto del texto del botón nativo ("Choose Files") depende del idioma del navegador (auditoría § 2.8); el rótulo propio y la ayuda en español quedan en la página.

## R-23 — Aviso de cambios sin guardar y marcador de carga (AC-4.7, AC-2.8; `/speckit-checklist`)

**Decisión**:

- **Aviso** (`AvisoCambios`, FR-028): con scripts, en Números, Premios, Cargar a mano, Modificar sorteo y Registrar/Editar jugada. Marca el formulario como modificado con el primer evento `input` y lo desmarca al enviarlo o al pulsar "Cancelar". Mientras esté marcado: `beforeunload` en las dos interfaces (el navegador muestra su propio texto); en Next.js, además, captura los clics en enlaces internos (`<a>` del mismo origen) y pide `window.confirm(msg("form.salir_sin_guardar"))`, porque la navegación del cliente no dispara `beforeunload`. En Django toda salida recarga la página y `beforeunload` alcanza. Es un componente de cliente pequeño, dentro del presupuesto de [003] R-24 (SC-009).
- **Carga** (`Cargando`, FR-029; revisada el 30/11/2026 en `/speckit-analyze`, hallazgo I1): `Cargando` es un componente de servidor (icono `loader-circle` que gira con `motion-safe` y `gral.cargando` en `role="status"`; sin esqueletos, decisión del responsable) que muestra **solo** `IndicadorNavegacion`, un componente de cliente ubicado en el área de contenido del `layout.tsx` raíz, mientras está pendiente una navegación del cliente. **No se usa `loading.tsx` ni un `Suspense` alrededor del contenido**: la carga inicial, la recarga y la navegación sin scripts reciben la página completa (NFR-003), y un `notFound()` sigue respondiendo 404 (AC-1.5, R-19). Mecanismo: un **único escucha de clics** del documento, en fase de captura, compartido con `AvisoCambios` (`frontend/src/lib/navegacion-cliente.ts`, regla `client-event-listeners`): ante un clic primario sin teclas modificadoras en un `<a>` del mismo origen, sin `target` ni `download`, cuya dirección difiere de la actual en algo más que el fragmento, primero decide `AvisoCambios` (si la persona cancela, no pasa nada más) y después se muestra el marcador; se oculta cuando cambia la dirección (`usePathname` y `useSearchParams`, este dentro de su propio `Suspense` con reserva vacía, que solo envuelve al indicador). Los enlaces `<a>` comunes (paginación, R-07) hacen una navegación completa y el navegador muestra su propio progreso. Django no lo necesita: toda navegación es completa.

**Motivo**: el responsable incluyó los dos agregados en esta feature (spec, Clarifications `/speckit-checklist`). La confirmación nativa evita un diálogo propio con más JavaScript.

**Alternativas**: esqueletos por patrón (descartados por el responsable); aviso solo al cerrar o recargar (descartado: en Next.js los enlaces internos no avisarían, NFR-001); `loading.tsx` en las rutas (descartado el 30/11/2026: sin scripts el contenido transmitido por partes queda oculto detrás del marcador, porque lo revela un script en línea, y un `notFound()` posterior al inicio de la transmisión responde 200); un escucha propio por componente (descartado: dos escuchas no pueden acordar si la salida se canceló).

