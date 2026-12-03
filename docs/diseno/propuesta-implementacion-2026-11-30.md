# Propuesta de implementación de las mejoras de UI/UX

**Fecha**: 30/11/2026 · **Estado**: decisiones P-01 a P-11 **tomadas por el responsable el 30/11/2026** (§ 8); pendiente de especificar en la feature 005 (no se modificó código, tokens, specs ni catálogo)
**Insumos**: [auditoría UI/UX](../audits/ui-ux-audit-2026-11-30.md) (fuente principal), [dirección visual](direccion-visual-2026-11-30.md), Constitución v1.3.1, `CLAUDE.md`, [003] `spec.md` (RN-05 a RN-12), `plan.md`, `contracts/componentes.md` y `contracts/tokens.md`, [004] `spec.md` (AC-3.2, AC-3.5, AC-6.1, AC-6.6, AC-7.1, AC-8.1)
**Skills**: `frontend-design` (criterio para patrones y dirección), `web-design-guidelines` (reglas y auditoría de cierre), `react-best-practices` (reglas de implementación en `frontend/`)

---

## 1. Resumen

La auditoría muestra que **lo que falla es la composición de las pantallas, no el sistema de tokens**. Por eso la propuesta separa tres tipos de trabajo, con distinto riesgo y distinta autorización:

| Tipo | Qué es | Autorización que necesita |
|------|--------|---------------------------|
| **Correcciones** | Defectos frente a lo ya aprobado (premios roto, palabras partidas, ruta vacía, plurales, paridad) | Spec nueva mínima (o trazarlas a criterios vigentes, ver P-01); los textos, aprobación del catálogo |
| **Composición** | Patrones de pantalla, componentes compartidos y su aplicación | Spec nueva + `ui/patrones.md` aprobado (Constitución X) + enmiendas puntuales de [003] y [004] |
| **Restilado** | Valores de tokens de la dirección visual (neutros, píldoras, sin sombras, tipografía) | Contradecía el punto 5 del pedido ("conservar los tokens") y las reglas RN-11 y RN-12 de [003]; **el responsable decidió incluirlo en 005** (P-02), con la enmienda de RN-11, RN-12 y `contracts/tokens.md` |
| **Funcional** | Paginación del listado público y datos de estado en la entrada de Administración | **Incluidos en 005 por decisión del responsable** (P-08), como historias funcionales con sus propios criterios de aceptación |

Todo se formaliza en **una feature nueva, "005 — Sistema de diseño y patrones de pantalla"** (la que `CLAUDE.md` ya reserva), con una historia de usuario por etapa para poder entregar y verificar cada una por separado.

---

## 2. Hallazgos nuevos de esta revisión (no estaban en la auditoría)

Al cruzar la auditoría y la dirección visual con las specs aprobadas aparecen cuatro conflictos que condicionan el plan:

1. **La dirección visual cambia valores fijados en una spec aprobada.** [003] RN-12 fija literalmente "fondo claro `#F3F4F6`; texto `#1F2937`", y RN-11 pide "tarjetas con fondo blanco, esquinas redondeadas y **sombra sutil**". Las decisiones D-02 (neutros cálidos) y D-08 (sin sombras) de la dirección visual exigen **enmendar RN-11 y RN-12**, no solo `tokens.css`. Además, el pedido actual pide "conservar los tokens".
2. **El conflicto RN-11 ↔ [004] AC-3.2 tiene una salida sin enmiendas.** AC-3.2 pide que "Extraer sorteo" y "Cargar sorteo" tengan "el mismo tamaño, forma y color", no que sean principales. Si los dos son `secundario`, se cumplen ambas reglas a la vez (P-04).
3. **Los chips de filtros cambian un texto aprobado.** [004] AC-6.6 define el resumen como "Filtros: año 2024 · revisión: con errores bloqueantes". Reemplazarlo por chips exige enmendar AC-6.6, no solo "registrarlo" (P-06).
4. **Ocultar la ruta de navegación en el teléfono (UX-NAV-05) incumpliría [004] AC-3.5**, que pide ver la ruta y volver a cualquier nivel en "cualquier pantalla de Administración" (P-11).

Además, el voseo de UX-TXT-02 contradice [003] FR-035 (forma neutra), pero `CLAUDE.md` (que tiene precedencia sobre las specs) pide catalogar los rótulos migrados "sin cambiar la redacción": es una decisión del responsable (P-09).

---

## 3. Etapas

Cada etapa termina con `pytest`, `ruff`, `lint`, `typecheck`, `test` de `frontend/`, los guiones E2E contra Django y contra Next.js, la auditoría `web-design-guidelines` de los archivos cambiados y capturas a 360 y 1280 px (`CLAUDE.md` § Diseño).

### Etapa 0 — Decisiones y especificación (sin código)

1. Decisiones de § 8 (tomadas el 30/11/2026; quedan P-12 a P-14).
2. `speckit-git-feature` → `/speckit-specify` de **005** con esta propuesta, la auditoría y la dirección visual como insumos; `/speckit-clarify`.
3. `/speckit-plan`: incluye `ui/patrones.md` como **artefacto a aprobar antes de tocar pantallas** (Constitución X), los textos nuevos del catálogo (marcados ‡ en `contracts/mensajes.md`) y las enmiendas a [003] (`componentes.md`, RN-07, RN-11 si corresponde) y [004] (AC-6.6, AC-7.1).
4. `/speckit-tasks` y `/speckit-analyze`.

### Etapa 1 — Correcciones inmediatas (HU-01 de 005, P1)

Orden de § 11 de la auditoría. Todas en las **dos implementaciones** (o en `ui/`, común).

| # | Hallazgo | Corrección | Dónde |
|--:|----------|-----------|-------|
| 1 | **UX-FOR-01** (crítico) | El `<td>` deja de recibir `.campo` (la clase va en un envoltorio interno); los rótulos visibles en el encabezado se conservan | `ui/dominio.css`, `templates/resultados/admin/premios.html`, `formulario-django.tsx` |
| 2 | **UX-NAV-01** | `overflow-wrap: anywhere` solo en contenido de usuario (correos, archivos); `break-words` en el resto; navegación con `whitespace-nowrap` y menú "Menú" hasta `lg` (o correo abreviado antes) | `ui/dominio.css`, `base.html`, `nav-bar.tsx` |
| 3 | **UX-NAV-02** | Ruta de "Eliminar sorteo" armada con el número como texto | `templates/resultados/admin/eliminar.html` |
| 4 | **UX-TXT-01** | Claves con singular y plural ("1 acierto", "1 jugada", "1 sorteo") | `dominio/mensajes.py`, `lib/mensajes.ts`, `contratos/mensajes.json` |
| 5 | **UX-PAR-01** | Verificar con `next build && next start` y el guion E2E de la 404 con `E2E_RUTAS_NEXT`; corregir si se reproduce | `frontend/` |
| 6 | **UX-PAR-02** | Insignia "corrección en preparación" en el bloque de Next.js | `_bloque.tsx` |
| 7 | **UX-PAR-03** | Verificar con la compilación de producción y el proyecto `sin-scripts`; corregir si se reproduce | `date-field.tsx`, `selector-numeros.tsx` |
| 8 | **UX-A11Y-01** | `sm` solo desde `md` (`min-h-control md:min-h-9`), como ya dice el contrato | `ui/variantes.json` |
| 9 | **UX-A11Y-04** | Isotipo "Q6" con `aria-hidden`; agregar `wcag21a` a `e2e/apoyo/accesibilidad.ts` | `base.html`, `marca.tsx`, E2E |
| 10 | **UX-TAB-02** | Separar `tabular-nums` (cifras) de la alineación a la derecha (solo importes, cantidades y porcentajes, con su encabezado también a la derecha) | `ui/dominio.css`, tablas afectadas |
| 11 | **UX-FOR-06** | `var(--espacio-3)` (inexistente) → utilidad de la escala | `templates/jugadas/formulario.html` |

Pruebas nuevas que habrían detectado estos defectos (§ 6): columnas del formulario de premios, palabras sin partir a 768–880 px, axe con `wcag21a`.

### Etapa 2 — Fundamentos: patrones y componentes compartidos (HU-02, P1)

1. **`ui/patrones.md`** con los cinco patrones de la auditoría (§ 6.2) y las reglas transversales (§ 4 de este documento). Se aprueba **antes** de la Etapa 3.
2. **Componentes** (§ 5), cada uno en Django y en React con el mismo marcado, rol y nombre accesible, con historia de Storybook y todos sus estados.
3. **Reglas base** en `ui/base.css` / `ui/dominio.css`: sin `margin-top` en el primer hijo de una tarjeta (SIS-04), pie anclado (`body` en columna con `main` que crece), `text-wrap: balance` en títulos, `touch-action: manipulation`, `<meta name="theme-color">` por tema, `autocomplete="off"` en la búsqueda (A11Y-06).
4. **Storybook regenerado** con los componentes de [004] y los estados faltantes (SIS-02).

### Etapa 3 — Aplicación de los patrones a las pantallas (HU-03 a HU-08, P2)

Una historia por patrón; se pueden entregar por separado y en este orden (de mayor riesgo para los datos a menor):

| HU | Patrón | Pantallas | Hallazgos |
|----|--------|-----------|-----------|
| HU-03 | **Confirmación** | Eliminar extracción, Quitar permiso, Eliminar sorteo, Publicar bloque, Eliminar jugada | ACC-04, FOR-05, NAV-03 (h1 de "Eliminar extracción") |
| HU-04 | **Formulario** | Números, Premios, Cargar sorteo (CSV), Cargar a mano, Modificar sorteo, Registrar/Editar jugada, Administrar permisos | FOR-02, FOR-03, FOR-04, ACC-03, A11Y-05 |
| HU-05 | **Listado con filtros** | Administrar sorteos, Extracción histórica, Cargas, Permisos | FIL-01, FIL-03, FIL-04, FIL-05, FIL-08, TAB-01, TAB-06, ACC-01, A11Y-03 |
| HU-06 | **Detalle** | Panel del sorteo, Detalle de extracción, Sorteo de una extracción, Detalle de jugada, Detalle de sorteo, Historial | ACC-02, TAB-03, TAB-04, TXT-05, SIS-05 |
| HU-07 | **Consultas públicas** (composición propia, § 6.3 de la auditoría) | Resultados, Buscar sorteos, Estadísticas | FIL-02, FIL-06, TAB-05, A11Y-02 |
| HU-08 | **Navegación y vocabulario** | Todas las de Administración | NAV-03, NAV-04, TXT-03, TXT-02 y TXT-04 (según P-09 y P-13), SIS-03 |

### Etapa 4 — Refinamiento visual (HU-09, P3, **aprobado**: P-02 y P-15)

Los cambios de valores de la dirección visual, **aprobados tal como están** (D-01 a D-06, D-08 y D-09): neutros cálidos en claro y grafito en oscuro, botón principal azul `#2563EB` con texto blanco en el tema oscuro, botones en píldora, insignias de 6 px sin borde, sombras solo en lo que flota y encabezado global sobre el fondo con borde inferior. Va **al final** porque toca todas las pantallas a la vez y conviene atribuirle sus efectos por separado. Incluye:

- Enmienda de [003] RN-11 y RN-12 y de `contracts/tokens.md`, con el contraste de cada par nuevo en `ui/tokens.test.ts`.
- **Prueba visual de tipografía** (D-07): bolillas, tabla de premios y navegación con la fuente del sistema y con una grotesca OFL autoalojada (`@font-face` en `ui/base.css`, nunca `next/font`); medir el peso con `npm run lhci`.
- No coincidir con una ventana de conmutación de la Etapa 3 de [003] (R-28).

### Etapa 5 — Cambios funcionales (HU-10 y HU-11, P3, incluidos por P-08)

Son los únicos cambios de comportamiento de la 005; la spec debe definir sus criterios de aceptación y el `/speckit-clarify` resolver sus ambigüedades antes del plan.

- **HU-10 — Paginación del listado público "Todos los sorteos"** (UX-FIL-07; [001] no la define). A definir: elementos por página, orden, qué pasa con "Últimos resultados" y con la búsqueda, y dirección de una página fuera de rango (como [004] AC-6.10). Usa el `Pagination` único (P-07). Pública, sin registro (Constitución III); con la API v1 con contrato primero si Next.js necesita datos nuevos.
- **HU-11 — Datos de estado en la entrada de Administración** (UX-ACC-05). A definir: qué dato muestra cada tarjeta (por ejemplo, "3 sorteos listos para publicar"). Debe calcularse con la **misma evaluación por bloque** que el listado y la publicación (`dominio/revision_sorteo.py`, `CLAUDE.md` [004]) y nunca guardarse, para que la entrada y el listado no discrepen.

---

## 4. Reglas transversales a formalizar en `ui/patrones.md`

| Regla | Contenido | Resuelve |
|-------|-----------|----------|
| **Encabezado de página** | Ruta (Administración) → BackLink al nivel anterior, con su nombre → `h1` = último nivel de la ruta + insignia de estado al lado → acciones de página a la derecha (en el teléfono, debajo y a todo el ancho) | ACC-02, NAV-03, NAV-04, TXT-03 |
| **Acción principal** | Como mucho una por pantalla; puede no haber ninguna. En el teléfono, a todo el ancho; el secundario debajo. El botón del encabezado global queda fuera de la regla | ACC-01, ACC-03 |
| **"Cancelar"** | Siempre `secundario`, a la izquierda de la acción, en formularios y confirmaciones | FOR-05 |
| **Filtros** | Entre el encabezado y el listado; agrupados por concepto; rangos en `fieldset` con leyenda; "Aplicar" explícito y `secundario`; nunca envío automático; plegados en el teléfono con "Filtros (n)" | FIL-01, FIL-03, FIL-04 |
| **Barra de resultados** | Total en `role="status"` + filtros activos + acción masiva con su alcance en el texto ("Publicar los 12 sorteos filtrados") | FIL-05 |
| **Insignias** | Un solo `StatusBadge`; ámbar solo para lo que pide atención, `neutral` para "Sin cargar" y "Sin pendientes"; `whitespace-nowrap` y textos cortos | TAB-01, TAB-03 |
| **Tablas** | Todas como `DataTable`; cifras con `tabular-nums`; a la derecha solo importes, cantidades y porcentajes (con su encabezado); la fila abre el detalle y el ⋮ solo agrupa acciones que no son "ver" | TAB-02, TAB-04, TAB-06 |
| **Tarjetas y secciones** | Tarjeta solo para entidades (un sorteo, una jugada, un formulario); las partes de un detalle, `h2` + separador, sin tarjetas anidadas | ACC-02, SIS-04 |
| **Estados vacíos** | Siempre `EmptyState`, con el nivel de encabezado de su contexto e icono acorde; "sin coincidencias" con el texto propio de la búsqueda o del filtro | SIS-05, FIL-06 |
| **Espaciado** | 24 px entre secciones, 16 px dentro de una tarjeta, 8 px entre rótulo y control; `gap` en lugar de márgenes sueltos; sin estilos en línea | SIS-03, SIS-04 |
| **Contenido largo** | `overflow-wrap: anywhere` solo en contenido de usuario; títulos con `text-wrap: balance` | NAV-01, A11Y-06 |

---

## 5. Componentes compartidos

Todos en `templates/ui/` y `frontend/src/components/`, como componentes de servidor (sin JavaScript nuevo en el navegador, R-24), con historia de Storybook y alta en `contracts/componentes.md`.

| Componente | Acción | Detalle |
|------------|--------|---------|
| `PageHeader` | **Nuevo** | Ruta + BackLink + `h1` + insignia + acciones (regla de § 4). Reemplaza el encabezado armado a mano en cada plantilla |
| `BarraResultados` | **Nuevo** | Total + filtros activos + acción masiva |
| `ChipFiltro` | **Nuevo** (P-06) | Enlace GET que quita un filtro; nombre accesible "Quitar filtro: año 2026"; sin scripts funciona igual |
| `ListaDatos` | **Nuevo** | `dl` estilizado para resúmenes (extracción, jugada, eliminación) |
| `Filtros` | **Consolidar** | Generaliza `FiltrosSorteos` (grupos, `fieldset` de rango, "Aplicar" secundario) para Sorteos y Extracción histórica |
| `StatusBadge` | **Consolidar** | Absorbe `.estado` de `ui/dominio.css` (queda como alias y luego se retira) |
| `ConfirmDialog` / página de confirmación | **Consolidar** | Una composición: tarjeta de 32 rem, `h1` en forma de pregunta, `ListaDatos`, aviso de consecuencias, campo de confirmación si corresponde, "Cancelar" (foco inicial) + acción |
| `Pagination` | **Consolidar** (P-07) | Una sola variante numerada, con "Página N de M" |
| `EmptyState` | **Ampliar** | Parámetro de nivel de encabezado |
| `DataTable` | **Ampliar** | Alineación por tipo de columna (TAB-02) |
| `Button` | **Ajustar** | `sm` solo en escritorio (A11Y-01); disparador de `<details>` con apariencia de botón secundario (FOR-03) |
| `SelectorArchivos` | **Ajustar** | `::file-selector-button` con la variante `secundario` y área con borde punteado (FOR-04) |
| `FrequencyChart` | **Ajustar** | Legible a 360 px: barras horizontales o `viewBox` propio, rótulos ≥ 12 px (A11Y-02) |

No hacen falta iconos nuevos: los chips reutilizan `x` (hoy "Cerrar aviso"), lo que exige ampliar su uso en la lista cerrada de `componentes.md` § 2. "Ver sorteo" deja de usar `eye`, reservado para "Mostrar contraseña" (TAB-06).

---

## 6. Pruebas

| Tipo | Qué se agrega o se ejecuta | Etapa |
|------|----------------------------|-------|
| **Geometría (E2E)** | Formulario de premios: cada campo dentro del rango horizontal de su encabezado. Navegación: cada enlace en una sola línea a 768, 820 y 880 px. Botón principal a todo el ancho a 360 px. Sin desplazamiento horizontal (ya existe) | 1, 3 |
| **Accesibilidad** | axe con `wcag21a` sumado a las etiquetas actuales, sin incidencias críticas ni graves, a 360 y 1280 px; `color-contrast` en tema oscuro; proyecto `sin-scripts`; `zoom-teclado.spec.ts`. Revisión manual con NVDA (T145, T233, del responsable) | Todas |
| **Paridad** | Cada guion E2E contra Django y detrás de Caddy contra Next.js (`E2E_RUTAS_NEXT` = rutas de la etapa). Comprobación de paridad: mismo `h1`, mismos encabezados y botones visibles y alto comparable por estado de pantalla (el método de la auditoría, incorporado a `e2e/`) | Todas |
| **Visual** | Juego de capturas de 360/768/1280 px × claro/oscuro × Django/Next.js antes y después de cada etapa, para revisión humana (no comparación automática de píxeles, que falla entre sistemas operativos) | Todas |
| **Componentes** | Vitest y Storybook con todos los estados de cada componente nuevo o consolidado | 2 |
| **Catálogo** | `exportar_contratos` y la prueba de `pytest` que verifica `contratos/mensajes.json` | 1, 3 |
| **Tokens** | `ui/tokens.test.ts` con cada par nuevo e igualdad del bloque `prefers-color-scheme` | 4 |
| **Rendimiento** | `npm run lhci` (R-24): ninguna etapa agrega JavaScript de cliente; la fuente (si se elige) se mide aparte | 2, 4 |
| **Producción de Next.js** | `next build && next start` para PAR-01 y PAR-03 (la auditoría solo vio `next dev`) | 1 |
| **Interfaz** | Auditoría `web-design-guidelines` de los archivos cambiados antes de cerrar cada tarea (obligatoria por `CLAUDE.md`) | Todas |

---

## 7. Restricciones que se respetan

- **Sin funcionalidades nuevas fuera de la Etapa 5**: las etapas 1 a 4 no agregan, quitan ni mueven funciones; los chips son enlaces GET a direcciones que ya existen; el resumen de modalidades muestra datos que ya están en la página. Lo funcional (FIL-07, ACC-05) queda solo en HU-10 y HU-11, con sus criterios aprobados.
- **Paridad**: cada cambio, en las dos implementaciones o en `ui/`; mismo marcado, rol y nombre accesible.
- **Sin scripts (NFR-007)**: todos los patrones funcionan sin JavaScript (`<details>`, formularios GET, páginas de confirmación).
- **Presupuesto de JS (R-24)**: componentes de servidor; nada nuevo en la estructura común.
- **Sin dependencias nuevas.**
- **Contraste AA y ambos temas**: las etapas 1 a 3 no cambian ningún valor de color; la Etapa 4 usa los pares ya medidos en la dirección visual (§ 6 y § 7), verificados en `ui/tokens.test.ts`.
- **Precedencia**: Constitución > `CLAUDE.md` > specs > `ui/patrones.md` > skills. Conflicto de skill ya identificado: `web-design-guidelines` pide "Title Case"; gana la Constitución VII (mayúscula inicial solamente).
- **Resumen de modalidades en Next.js**: si la respuesta del listado de la API ya trae el estado de cada bloque, el resumen se calcula con una función pura en cada lado sobre los mismos datos; si no, se agrega el campo a la API con contrato primero. Se decide en el plan.

---

## 8. Decisiones del responsable (30/11/2026)

### Conflictos resueltos

| # | Decisión | Resolución | Efecto en la spec 005 |
|---|----------|------------|-----------------------|
| **P-01** | Vía de las correcciones inmediatas | **Primera historia de 005** (HU-01), entregable sola | — |
| **P-02** | Restilado de la dirección visual frente a "conservar los tokens" y RN-11/RN-12 de [003] | **Incluirlo completo en 005** (Etapa 4) | Enmienda [003] RN-11 (sombra sutil → borde; sombra solo en lo que flota), RN-12 (fondo y texto) y `contracts/tokens.md` |
| **P-03** | Orden frente a la Etapa 3 de [003] | **005 primero**, en Django y en Next.js | La conmutación de [003] se retoma después; ningún cambio de 005 en la misma ventana que una conmutación (R-28) |
| **P-04** | Botón principal en "Administrar sorteos" (RN-11 ↔ [004] AC-3.2) | **"Extraer sorteo" y "Cargar sorteo" secundarios**, iguales entre sí; "Aplicar filtros" también secundario | Sin enmiendas: cumple RN-11 y AC-3.2 |
| **P-06** | Filtros activos ([004] AC-6.6) | **Chips que se quitan de a uno**, en la barra de resultados | Enmienda [004] AC-6.6; amplía el uso del icono `x` en `componentes.md` § 2 |
| **P-09** | Voseo de los rótulos migrados ([003] FR-035 ↔ `CLAUDE.md`) | **Neutralizarlos**, con aprobación de cada texto | Textos ‡ en el contrato de mensajes; aclarar la línea "sin cambiar la redacción" de `CLAUDE.md` [003] |
| **P-11** | Ruta de navegación en el teléfono ([004] AC-3.5) | **Mantener ruta + "Volver"**, con menos espacio vertical | Sin enmiendas |

### Alcance y diseño

| # | Decisión | Resolución |
|---|----------|------------|
| **P-05** | Columna "Modalidad" (UX-TAB-01) | **Texto resumen** por sorteo ("7 de 9 bloques publicados · 2 sin cargar"); el detalle por bloque, en el panel del sorteo. Línea nueva en [004] AC-7.1 |
| **P-07** | Paginación (UX-FIL-08) | **Una sola, numerada**, conservando "Página N de M". Enmienda `componentes.md` (`Pagination`) y [003] RN-07 si hace falta |
| **P-08** | Cambios funcionales (UX-FIL-07, UX-ACC-05) | **Incluir ambos en 005** como HU-10 y HU-11 (Etapa 5) |
| **P-10** | Tipografía (UX-SIS-06, D-07) | **Prueba visual** en la Etapa 4 (sistema frente a una grotesca libre autoalojada); hasta entonces, la del sistema |
| **P-15** | Dirección visual D-01 a D-06, D-08, D-09 | **Aprobadas tal como están** en `direccion-visual-2026-11-30.md` § 12 (D-04: se mantiene el azul; D-10 = P-04; D-11: feature 005) |

### Pendientes para `/speckit-clarify`

| # | Decisión | Recomendación |
|---|----------|---------------|
| **P-12** | Borde de la grilla de números (UX-A11Y-05) | `border-input` en las casillas no elegidas |
| **P-13** | Unidades del selector de archivos (UX-TXT-04) | "MB" como simplificación registrada (5 MiB > 5 MB: nunca rechaza un archivo que la interfaz admite) |
| **P-14** | Textos nuevos del catálogo (plurales, títulos, vocabulario por destino, voseo) | Lista cerrada con el texto anterior y el nuevo, marcada ‡ en el contrato de mensajes y aprobada en la spec |
| — | Criterios de HU-10 y HU-11 | Ver Etapa 5 |

---

## 9. Próximo paso

Crear la rama con `speckit-git-feature` y ejecutar `/speckit-specify` de 005 con este documento, la auditoría y la dirección visual como insumos. Después, `/speckit-clarify` para P-12 a P-14 y los criterios de HU-10 y HU-11.
