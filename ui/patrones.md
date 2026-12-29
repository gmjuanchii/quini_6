# Patrones de pantalla de QUINI_6

**Estado**: **Aprobado (30/11/2026)** por el responsable del proyecto (spec 005, FR-009, AC-2.1; Constitución X; T037), con las once decisiones de § 6 confirmadas, incluida la 5 ("Ver detalle →" deja de existir). Movido desde `specs/005-sistema-diseno-patrones/contracts/patrones.md` ([005] R-02, T040): es la referencia que `CLAUDE.md` § Diseño pide leer antes de tocar una pantalla.
**Precedencia**: Constitución > `CLAUDE.md` > specs aprobadas > **este documento** > skills. Si una skill contradice una regla de aquí, gana la regla y se informa el conflicto (por ejemplo, el "Title Case" de `web-design-guidelines` frente a la Constitución VII: en español, mayúscula inicial solamente).
**Insumos**: spec 005 (RN-01 a RN-12), [auditoría](../docs/audits/ui-ux-audit-2026-11-30.md) § 6 y § 9, [dirección visual](../docs/diseno/direccion-visual-2026-11-30.md) (aprobada en P-15), [componentes](../specs/005-sistema-diseno-patrones/contracts/componentes.md), [tokens](../specs/005-sistema-diseno-patrones/contracts/tokens.md).

Cómo leer los esquemas: `[ Texto ]` botón secundario, `(( Texto ))` botón principal, `[x Texto]` filtro aplicado que se quita, `‹…›` dato variable, `▸` plegado. Los anchos son los de prueba: **360 px** (teléfono) y **1280 px** (escritorio).

---

## 1. Dirección

**Una aplicación de consulta tranquila, con un solo protagonista: el número que salió.** El público consulta rápido desde el teléfono; la administración procesa cientos de sorteos en escritorio. Es una aplicación de datos, no una portada de venta.

1. **Neutros primero.** Fondo, superficie, texto y líneas finas. El color aparece solo para la **acción** (azul), el **estado** (pares suaves de RN-05) y lo **destacado** (naranja, solo el número consultado o una cifra clave).
2. **La bolilla es lo memorable.** Más grande en los últimos resultados y en la comparación de una jugada; nunca decoración en otra parte. Las píldoras de los botones riman con ella sin competir.
3. **Borde, no sombra.** Las superficies se separan con 1 px; solo flota lo que flota (menú ⋮, aviso breve, diálogo).
4. **Un paso siguiente.** Como mucho un botón principal por pantalla (RN-01). Si no hay un paso siguiente claro, no hay botón principal.
5. **El mismo problema, la misma solución.** Encabezado, filtros, tablas, estados, confirmaciones y formularios se resuelven igual en todas las pantallas y en las dos interfaces.
6. **Sin scripts primero.** Todo patrón funciona con enlaces, formularios GET/POST y `<details>`; los scripts solo mejoran (NFR-003).

### Medidas comunes

| Medida | Valor | Regla |
|--------|-------|-------|
| Ancho de contenido | 72 rem (`container-lectura`) | Administración y listados |
| Barra de navegación | Todo el ancho (`.contenedor-encabezado`), margen lateral 16 px; 24 px desde 768 px; 32 px desde 1280 px | Solo la fila del encabezado (§ 4.2); el contenido y el pie siguen en 72 rem |
| Columna de lectura pública | 48 rem | Resultados, detalle de sorteo, Estadísticas (texto y búsqueda), Simulación |
| Formulario de una columna | 28 rem (`container-formulario`) | Ingresar, Crear cuenta, Registrar jugada, Modificar sorteo, Cargar a mano, Otorgar permiso |
| Confirmación | 32 rem (`container-confirmacion`) | Las cinco confirmaciones (página y diálogo) |
| Tabla compacta | 32 rem (`container-datos`) | Frecuencias |
| Entre secciones | 24 px (`gap-6`) | Siempre con `gap`, nunca márgenes sueltos |
| Dentro de una tarjeta | 16 px (`p-4`, `gap-4`) | El primer hijo sin margen superior (AC-2.5) |
| Rótulo → control | 8 px (`gap-2`) | |
| Alto de control | 44 px | `sm` (36 px) solo desde 768 px (AC-1.8) |
| Títulos | página 32 px, sección 24 px, tarjeta 18 px; peso 600; −0,02 em; `text-wrap: balance` | Tres niveles; un título de tarjeta nunca compite con el de la página (AC-9.7, AC-2.6) |
| Texto corrido | Líneas de 70 caracteres como máximo (`max-width: 70ch`), interlineado 1,5; títulos 1,2 | Explicaciones, ayudas, avisos y estados vacíos, también dentro de la columna de 48 o 72 rem |
| Rótulos de datos y de tabla | 14 px, peso 500, `muted-foreground`, mayúscula inicial | Nunca todo en mayúsculas |
| Cifras | `tabular-nums` | Bolillas, importes, cantidades, números de sorteo, fechas |
| Pie | Al final de la ventana en páginas cortas (`body` en columna, `main` crece) | AC-2.4 |

## 2. Reglas comunes (RN-01 a RN-12)

Cada regla: qué resuelve, ejemplo y cómo se ve a 360 y a 1280 px.

### RN-01 — Acción principal

- **Resuelve**: tres azules plenos compitiendo (UX-ACC-01) y el paso siguiente sin jerarquía (UX-ACC-02).
- **Regla**: como mucho un botón principal por pantalla; puede no haber ninguno. En el panel del sorteo, como mucho uno por bloque y solo si el bloque está listo para avanzar. El botón del encabezado global ("Crear cuenta") queda fuera.
- **Ejemplo**: "Administrar sorteos" no tiene principal ("Extraer sorteo", "Cargar sorteo", "Aplicar filtros" y "Publicar los 12 sorteos filtrados" son secundarios, P-04). "Registrar jugada" tiene uno: "Registrar jugada".
- **1280**: el principal a la derecha del grupo de acciones. **360**: el principal de la pantalla y el de cada formulario a todo el ancho; el secundario debajo, también a todo el ancho.

### RN-02 — "Cancelar"

- **Resuelve**: tres apariencias de la misma salida (UX-FOR-05).
- **Regla**: siempre botón secundario, a la izquierda de la acción, en formularios y confirmaciones. En el DOM va antes que la acción. A 360 px el orden visual (acción arriba) difiere del orden del foco ("Cancelar" primero): está aceptado porque son dos botones contiguos y la salida segura va primero (spec, Clarifications `/speckit-checklist`).
- **1280**: `[ Cancelar ] (( Guardar borrador ))` alineados a la derecha. **360**: `(( Guardar borrador ))` arriba y `[ Cancelar ]` debajo, ambos a todo el ancho (orden visual invertido con `flex-col-reverse`).

### RN-03 — Filtros de un listado

- **Resuelve**: cuatro maneras de filtrar (UX-FIL-01), envío automático (UX-FIL-04), rangos partidos (UX-FIL-03).
- **Regla**: entre el encabezado de la página y el listado; agrupados por concepto en `fieldset` con leyenda; cada rango "desde/hasta" junto en la misma fila desde 768 px; se aplican solo con "Aplicar filtros" (secundario, al pie del formulario), nunca al cambiar un control. En el teléfono, plegados bajo "Filtros (n)" con la cantidad aplicada; desplegados si hay un error de validación. En escritorio, desplegados con `::details-content`; en un navegador sin soporte quedan plegados también allí (mejora progresiva aceptada, spec RN-03). Estadísticas y la búsqueda pública toman la ubicación y el botón explícito con su composición propia (§ 5.1, § 5.2).

```
1280                                                          360
Sorteo                Fecha del sorteo      Situación          ▸ Filtros (2)
[Año ▾][Desde][Hasta] [Desde 📅][Hasta 📅]  [Estado ▾][Rev ▾]   (al abrir: los tres grupos
                                              [ Aplicar filtros ]   en una columna y
                                                                  [ Aplicar filtros ] a todo el ancho)
```

### RN-04 — Barra de resultados

- **Resuelve**: filtros aplicados poco visibles y sin forma de quitarlos de a uno (UX-FIL-03), acción masiva lejos de lo que la define (UX-FIL-05).
- **Regla**: arriba del listado, en este orden: el total (`role="status"`: "Sorteos 1 a 12 de 12"), cada filtro aplicado como elemento propio con su control para quitarlo (píldora con borde `border-input`, como un `secundario` pequeño y distinta de las insignias de 6 px; texto primero y ✕ al final: "Año: 2026 ✕"; nombre accesible "Año: 2026, quitar filtro", que empieza con el texto visible), "Quitar filtros" (fantasma, con `filter-x`) y, a la derecha, la acción masiva con su alcance en el texto ("Publicar los 12 sorteos filtrados", secundario). Quitar un filtro lleva al mismo listado sin ese filtro, en la primera página. Un filtro con valor por defecto (en "Administrar sorteos", "Estado: No publicados", [004] D-24) se muestra como aplicado; quitarlo, o usar "Quitar filtros", lleva a su opción "Todos". Sin filtros, la barra muestra solo el total y la acción masiva conserva el aviso de [004] AC-8.1.

```
1280
Sorteos 1 a 12 de 12   [x Año: 2026] [x Revisión: Listo para publicar]  Quitar filtros     [ Publicar los 12 sorteos filtrados ]
360
Sorteos 1 a 12 de 12
[x Año: 2026] [x Revisión: Listo para publicar]      ← pasan de línea, sin desplazamiento
Quitar filtros
[ Publicar los 12 sorteos filtrados ]                ← a todo el ancho
```

### RN-05 — Insignias y color de estado

- **Resuelve**: dos estilos de insignia (UX-TAB-03) y una página "sana" que se ve en alerta (UX-TAB-01).
- **Regla**: un único `StatusBadge`: etiqueta de esquinas de 6 px, sin borde, fondo suave, **icono + texto**, sin partirse (elemento atómico `inline-flex` con `max-width: 100%`, sin `nowrap`; si no cabe, pasa entera a la línea siguiente). Ámbar solo para lo que pide atención; verde solo para lo correcto o terminado ("publicado", "con premio", "Listo para publicar", "Completo"); rojo solo para error; azul (`info`) para información sin acción pendiente o un proceso en marcha; gris para "Sin cargar", "Sin pendientes" y estados sin novedad. El texto en ámbar (`warning-text`) nunca va sobre `muted` (4,37:1). Correspondencia completa en § 4.5.
- **Ejemplo**: en "Administrar sorteos", un sorteo con "Listo para publicar" (verde, `circle-check`) e "Incompleto" (gris, `circle-dashed`); un bloque "Observado" en el panel (ámbar, `triangle-alert`).
- **1280**: la insignia junto al dato o al título, en la misma línea. **360**: en la tarjeta de fila, rótulo a la izquierda e insignia a la derecha en la misma línea; si no entra, la insignia pasa entera a la línea siguiente y, solo como último recurso, su texto a dos líneas dentro de ella.

### RN-06 — Alineación de columnas

- **Resuelve**: cifras a 150 px de su encabezado (UX-TAB-02).
- **Regla**: importes, cantidades y porcentajes a la derecha, **con su encabezado también a la derecha**; números de sorteo, fechas y textos a la izquierda. Todas las cifras con `tabular-nums`. Tipo de columna en `DataTable`: `texto`, `numero`, `fecha`, `cifra` (§ 4.4).
- **Ejemplo**: en los premios de un sorteo, "Categoría" a la izquierda; "Ganadores", "Importe individual" y "Pozo vacante" a la derecha, cada encabezado sobre el borde derecho de sus cifras.
- **1280**: columnas con la alineación de su tipo. **360**: en la tarjeta de fila, rótulo a la izquierda y valor a la derecha; las cifras conservan los dígitos de ancho fijo.

### RN-07 — Tarjetas y secciones

- **Resuelve**: tarjetas dentro de tarjetas con doble relleno (UX-ACC-02), el "kit de tarjetas" (auditoría § 9.1).
- **Regla**: una tarjeta representa **una entidad** (un sorteo en Últimos resultados, una jugada, un formulario, una opción de Administración, una confirmación). Las partes de un detalle son **secciones**: `h2` + separador de 1 px, sin caja. Nunca una tarjeta dentro de otra. El borde de 1 px de una tarjeta es decorativo (1,24:1 en claro, 1,33:1 en oscuro, aceptado: el título y el contenido la identifican).
- **Ejemplo**: en el panel del sorteo, "Primer Sorteo" y "La Segunda" son secciones con título y separador; sus bloques son filas, no tarjetas.
- **1280**: las secciones ocupan el ancho del contenido, separadas por 24 px. **360**: igual, en una columna; ninguna sección agrega relleno lateral propio.

### RN-08 — Encabezado de página (`PageHeader`)

- **Resuelve**: encabezados distintos en cada pantalla (auditoría § 5.1), títulos que no identifican la página (UX-NAV-03), "Volver" ausente (UX-NAV-04).
- **Regla**: en este orden: ruta de navegación (en Administración) → "← ‹nivel anterior›" → título (`h1` = último nivel de la ruta) con la insignia de estado al lado → datos de la entidad (lista de datos) → acciones de la página. Ruta y "Volver" salen de la **misma lista de niveles**: no pueden discrepar ([005] R-20).

```
1280
Administración › Administrar sorteos › Sorteo N.º 3319
← Administrar sorteos
Sorteo N.º 3319  [◷ Listo para publicar]                   [ Modificar sorteo ] [ Ver historial ] [ Ver página pública ]
Fecha 28/11/2026 · Completitud Completo · Jugadas 12          ← lista de datos en línea
─────────────────────────────────────────────────────────────────────────────────────────────── borde 1 px
360
Administración › Administrar… › Sorteo N.º 3319   ← una línea, 14 px, se desplaza sola si no entra
← Administrar sorteos
Sorteo N.º 3319
[◷ Listo para publicar]
Fecha       28/11/2026
Completitud Completo
[ Modificar sorteo ]          ← acciones a todo el ancho, debajo
[ Ver historial ]
[ Ver página pública ]
```

### RN-09 — Confirmación

- **Resuelve**: cinco composiciones para confirmar algo irreversible (UX-ACC-04).
- **Regla**: misma composición como página y como diálogo (§ 3.5).

### RN-10 — Paginación

- **Resuelve**: dos variantes (UX-FIL-08) y el listado público sin páginas (UX-FIL-07).
- **Regla**: una sola: números de página con la actual señalada (`aria-current="page"`), "Anterior", "Siguiente" y "Página N de M"; conserva filtros y orden. Ventana: primera, última, actual ± 1 y "…". A 360 px, solo la primera, la actual y la última, además de "Anterior" y "Siguiente", que cubren las vecinas. Los "…" no son enlaces y se ocultan a los lectores de pantalla (`aria-hidden`); las flechas son iconos decorativos. Opcionalmente, un ancla que lleva a la sección del listado (HU-10).

```
1280   ← Anterior   1  …  4  [5]  6  …  12   Siguiente →        Página 5 de 12
360    ← Anterior   1 … [5] … 12   Siguiente →
       Página 5 de 12
```

### RN-11 — Renovación visual

- **Resuelve**: un aspecto genérico y tarjetas con sombra en todas partes (UX-SIS-06, dirección visual).
- **Regla**: valores en [tokens.md](../specs/005-sistema-diseno-patrones/contracts/tokens.md) (claro cálido, oscuro grafito, botón principal azul con texto blanco en ambos temas, píldoras, insignias de 6 px sin borde, bordes en lugar de sombras, encabezado global sobre el fondo con borde inferior, tablas sin banda de color, títulos en 600, bolillas más grandes solo en Últimos resultados y comparación de jugada).
- **Ejemplo**: "Últimos resultados" en tema oscuro: fondo grafito, tarjeta con borde de 1 px sin sombra, bolillas de 3 rem y "Ver premios y detalle" como píldora secundaria.
- **1280** y **360**: los mismos valores; en el teléfono solo cambian la disposición y el ancho de los botones (RN-01).

### RN-12 — Vocabulario por destino

- **Resuelve**: un destino con hasta cuatro nombres (UX-TXT-03).
- **Regla**: cada destino tiene un único nombre en el botón o enlace que lleva a él, la ruta, el título y "Volver". Única excepción aprobada: el botón **"Extraer sorteo"** lleva a **"Extracción histórica"** (spec, Clarifications `/speckit-plan`). Tabla completa en § 4.6.

### Reglas de apoyo

- **Estados interactivos** (todas las variantes, ambos temas): `principal` → `primary-hover` con el cursor; `secundario`, `fantasma` y el filtro aplicado → fondo `muted`; enlaces → subrayado; foco → anillo `ring` de 2 px separado 2 px (ya en `ui/variantes.json`; 7,59:1 y 8,18:1 también sobre `muted`); deshabilitado → `disabled`/`aria-disabled` con opacidad 60 % (ya en `ui/variantes.json`). El estado con cursor o con foco siempre se distingue más que el reposo.
- **Signos**: las flechas de "Volver", "Anterior" y "Siguiente" son iconos decorativos (`aria-hidden`); el nombre accesible es solo el texto. El "·" que separa partes de un resumen ("7 de 9 bloques publicados · 2 sin cargar") va en un elemento con `aria-hidden`, y el lector de pantalla lee las partes seguidas.
- **Espacios sin corte** entre una cifra y su unidad o abreviatura: "N.º 3319", "5 MB", "Página 2 de 6" (en el texto del catálogo).
- **Sin traducción automática**: `translate="no"` en el logotipo "QUINI_6" y en los nombres de las modalidades.

---

## 3. Patrones

### 3.1 Listado con filtros

**Resuelve**: UX-FIL-01, FIL-03, FIL-04, FIL-05, FIL-08, TAB-01, TAB-06, ACC-01, A11Y-03.
**Pantallas**: Administrar sorteos, Extracción histórica (lista de extracciones), Cargar sorteo (cargas anteriores), Administrar permisos (historial). Las dos últimas no tienen filtros: usan el patrón desde la barra de resultados.

**Variante sin filtros** (Mis jugadas, cargas anteriores, historial de permisos): `PageHeader` → `BarraResultados` solo con el total (sin filtros aplicados, sin "Quitar filtros" y, si no hay acción masiva, sin acción) → `DataTable` → `Pagination` o estado vacío `sin_datos`. Mismas filas que el patrón completo.

**Composición**: `PageHeader` (título + acciones de página) → contenido propio previo si existe (por ejemplo, el formulario "Iniciar extracción") → **Filtros** (RN-03) → **Barra de resultados** (RN-04) → `DataTable` → `Pagination` (RN-10) o estado vacío.

**Filas**: el **primer dato** es el enlace al detalle (número de sorteo, fecha de la extracción, fecha de la carga); el ⋮ solo agrupa acciones que no son "ver" (Descargar CSV, Eliminar) y desaparece si no queda ninguna. Sin "Ver detalle →" oculto al cursor (UX-TAB-06). Filas de 44–52 px en escritorio; a 360 px, tarjeta compacta con rótulo y valor en la misma línea para los datos cortos.

**Selección de filas** ([004] HU-10, D-25; solo "Administrar sorteos"): una casilla nativa de 18 px (zona de 24 × 24 px) **antes** del primer dato, en la misma celda, con nombre accesible oculto "Seleccionar el sorteo N.º ‹n›"; sin columna nueva ni casilla "todos" (lo que alcanza a todos es la acción "… los ‹n› sorteos filtrados"). Las casillas pertenecen, con el atributo `form`, al formulario de la acción masiva de la `BarraResultados` ("Eliminar los seleccionados", secundario): funciona sin scripts y solo vale para la página visible. Sin ninguna marcada, la acción vuelve al listado con un aviso; la confirmación (dos pasos, NFR-010) muestra lo que se hará con cada elegido.

```
1280
Administración › Administrar sorteos
← Administración
Administrar sorteos                                       [ Extraer sorteo ] [ Cargar sorteo ]
──────────────────────────────────────────────────────────────────────────────────────────────
Sorteo                 Fecha del sorteo          Situación
[Año ▾] [Desde] [Hasta]  [Desde 📅] [Hasta 📅]   [Estado ▾] [Revisión ▾]        [ Aplicar filtros ]
Sorteos 1 a 12 de 12   [x Año: 2026] [x Revisión: Listo…]  Quitar filtros   [ Publicar los 12 sorteos filtrados ]
Sorteo     Fecha        Estado         Revisión               Modalidad                                   ⋮
───────────────────────────────────────────────────────────────────────────────────────────────────────────
N.º 3320   02/12/2026   [○ Incompleto] [✓ Listo para publicar] 7 de 9 bloques publicados · 2 sin cargar  ⋮
←  1 [2] 3  →                                                                         Página 2 de 3
```

```
360
Administración › Administrar sorteos
← Administración
Administrar sorteos
[ Extraer sorteo ]
[ Cargar sorteo ]
▸ Filtros (2)
Sorteos 1 a 12 de 12
[x Año: 2026] [x Revisión: Listo…]
Quitar filtros
[ Publicar los 12 sorteos filtrados ]
┌──────────────────────────────────┐
│ N.º 3320                       ⋮ │
│ Fecha          02/12/2026        │
│ Estado         [○ Incompleto]    │
│ Revisión       [✓ Listo…]        │
│ Modalidad                        │
│ 7 de 9 bloques publicados ·      │
│ 2 sin cargar                     │
└──────────────────────────────────┘
```

**Extracción histórica**: el filtro "Estado" usa el mismo componente `Filtros` (un grupo "Situación"), sin envío automático, con "Aplicar filtros" (UX-FIL-04, AC-5.7).

### 3.2 Detalle

**Resuelve**: UX-ACC-02, TAB-03, TAB-04, TXT-05, SIS-05, NAV-03.
**Pantallas**: Detalle de sorteo (público), Detalle de jugada, Panel del sorteo (§ 5.3), Detalle de extracción, Sorteo de una extracción, Historial del sorteo, Detalle de una carga, Publicación en lote.

**Composición**: `PageHeader` (título = nombre de la entidad, insignia de estado al lado, acciones de página) → resumen en `ListaDatos` → secciones (`h2` + separador, RN-07) → acciones de cada sección al pie de la sección, con el paso siguiente como principal solo si corresponde.

- **Un dato, un lugar**: la cantidad de aciertos aparece una sola vez por modalidad (AC-6.7).
- **El aviso acompaña a la insignia**: misma severidad (una extracción "Con error" lleva aviso de error, AC-6.8).
- **Tablas de datos** de una entidad (premios de una modalidad): una tabla con categorías como filas y datos como columnas; a 360 px, una tarjeta por categoría (AC-6.5).

```
1280                                                       360
Administración › Extracción histórica › Extracción del …   … › Extracción del 08/11/2026 02:00
← Extracción histórica                                     ← Extracción histórica
Extracción del 08/11/2026 02:00  [✕ Con error]             Extracción del 08/11/2026 02:00
[! Hay sorteos del período que no se pudieron recuperar…]  [✕ Con error]
Período      01/11/2026 al 07/11/2026                      [! Hay sorteos …]
Sorteos      3 recuperados · 1 no recuperado               Período   01/11 al 07/11/2026
Fuentes ──────────────────────────────────────             Sorteos   …
(tabla de fuentes con el aspecto común)                    Fuentes ──────────
Sorteos que requieren revisión ───────────────             (tarjetas de fila)
```

### 3.3 Formulario

**Resuelve**: UX-FOR-01 a FOR-05, ACC-03, A11Y-05, TXT-04.
**Pantallas**: Números y Premios de una modalidad, Cargar sorteo (archivos), Cargar a mano, Modificar sorteo, Registrar/Editar jugada, Otorgar permiso, motivos de Observado/En revisión/Corregir, Ingresar, Crear cuenta.

**Composición**: `PageHeader` → explicación breve (si hace falta) → resumen de errores arriba (`role="alert"`, [003] FR-033) → campos → acciones al pie (RN-01, RN-02).

- **Una columna** de 28 rem en tarjeta, salvo las **tablas de captura** (premios), que usan el ancho completo con columnas reales: cada campo bajo su encabezado visible a 1280 px; a 360 px, una tarjeta por categoría con el rótulo visible de cada campo (AC-1.1).
- **Grupos** en `fieldset` con leyenda. Números de una modalidad: rejilla de 6 columnas iguales con rótulos de una línea (leyenda "Números sorteados" y cada campo "1"…"6"), 2 filas de 3 a 360 px (AC-4.1).
- **Ayuda** debajo del rótulo; **error** con icono `circle-x` y texto junto al campo (`aria-describedby`, `aria-invalid`).
- **Ejemplos de importe** siempre con separador de miles: "por ejemplo, 1.500,50" (AC-4.6).
- **Controles con apariencia de control**: un disparador de `<details>` ("Marcar como Observado") se ve como botón secundario de 44 px (AC-4.2); el selector de archivos es un área con borde punteado y un botón secundario "Elegir archivos" del navegador estilizado (AC-4.3).
- **Grilla de números 00–45**: borde de campo (`border-input`, ≥ 3:1) en las casillas no elegidas (AC-4.5). Es la única forma de elegir los números de una jugada (22/12/2026, [001] AC-4.4).
- **Elegir varias opciones de una lista corta** (modalidades en Registrar/Editar jugada y en Modificar sorteo): casillas nativas (`.casilla`) en un `fieldset`, no un menú desplegable: las opciones quedan a la vista y funcionan igual en el teléfono y sin scripts.
- **Teclado del teléfono**: números de sorteo y números sorteados con `type="text" inputmode="numeric"`; importes con `inputmode="decimal"` (admiten la coma de es-AR), como hoy.
- **Tema oscuro**: `color-scheme` por tema (ya en `ui/tokens.css`); el `<select>` lleva fondo y color explícitos (`bg-surface text-foreground`) para Windows.
- **Cambios sin guardar** (AC-4.7): en Números, Premios, Cargar a mano, Modificar sorteo y Registrar/Editar jugada, con scripts, el navegador pide confirmar antes de cerrar o recargar con cambios; en la interfaz nueva también antes de seguir un enlace interno, con la confirmación nativa y el texto del catálogo. Enviar el formulario o pulsar "Cancelar" no avisa. Sin scripts, no hay aviso.

```
1280                                                    360
Números de Primer Sorteo                                Números de Primer Sorteo
Números sorteados                                       Números sorteados
 1     2     3     4     5     6                         1      2      3
[  ]  [  ]  [  ]  [  ]  [  ]  [  ]                      [   ]  [   ]  [   ]
                                                         4      5      6
                  [ Cancelar ] (( Guardar borrador ))   [   ]  [   ]  [   ]
                                                        (( Guardar borrador ))
                                                        [ Cancelar ]
```

### 3.4 Estado vacío

**Resuelve**: UX-SIS-05, FIL-06.
**Regla**: siempre `EmptyState`: icono acorde al contenido (decorativo), título con el **nivel de encabezado de su contexto** (`h2` si la página no tiene secciones; `h3` dentro de una sección con `h2`), explicación y, solo si el perfil la tiene, una acción. Dos variantes:

| Variante | Cuándo | Texto | Acción |
|----------|--------|-------|--------|
| `sin_datos` | No hay nada todavía | Qué falta y qué lo hace aparecer | La que lo resuelve, si el perfil puede ("Registrar mi primera jugada") |
| `sin_resultados` | Un filtro o una búsqueda no encontró nada | Nombra lo buscado o filtrado ("No hay un sorteo N.º 9999") | "Quitar filtros" en un listado; "Ver todos los sorteos" en la búsqueda; nunca vocabulario de filtro para una búsqueda |

Iconos: `ticket` (jugadas), `list-ordered` (resultados), `chart-column` (estadísticas), `circle-dashed` (sin sorteos, sin modalidades, historial vacío), `upload` (cargas: sin cargas anteriores), `users` (permisos: sin historial), `filter-x` (sin coincidencias). Los dos nuevos (`upload`, `users`) se agregan a la lista cerrada ([componentes.md](../specs/005-sistema-diseno-patrones/contracts/componentes.md) § 3).

### 3.5 Confirmación

**Resuelve**: UX-ACC-04, FOR-05, NAV-03.
**Pantallas**: Eliminar extracción y Quitar permiso (página y, con scripts, diálogo), Eliminar sorteo, Publicar bloque, Eliminar jugada (solo página).

**Composición** (página y diálogo iguales): ruta (en Administración) y "Volver" arriba (solo página) → tarjeta centrada de 32 rem: título en forma de pregunta con el nombre de la entidad (`h1` en la página; título del diálogo en el diálogo) → `ListaDatos` de la entidad → aviso de consecuencias (`danger` si es irreversible; `info` si no) → campo de confirmación si corresponde ([004] RN-24) → pie: `[ Cancelar ]` con el foco inicial a la izquierda y la acción a la derecha (destructiva con `trash-2` si elimina o quita; principal si publica).

```
1280                                              360
Administración › Administrar sorteos › Eliminar…  … › Eliminar sorteo N.º 3319
← Sorteo N.º 3319                                 ← Sorteo N.º 3319
      ┌───────────────────────────────────┐       ┌──────────────────────────┐
      │ ¿Eliminar el sorteo N.º 3319?     │       │ ¿Eliminar el sorteo      │
      │ Fecha        28/11/2026           │       │ N.º 3319?                │
      │ Revisión     [✓ Listo…]           │       │ Fecha     28/11/2026     │
      │ Jugadas      Se elimina 1 jugada… │       │ …                        │
      │ [✕ Esta acción no se puede …]     │       │ [✕ Esta acción …]        │
      │ Escribir el número: [      ]      │       │ Escribir el número:      │
      │        [ Cancelar ] (( 🗑 Eliminar sorteo )) │ [                ]       │
      └───────────────────────────────────┘       │ ((🗑 Eliminar sorteo))   │
                                                  │ [ Cancelar ]             │
                                                  └──────────────────────────┘
```

### 3.6 Carga

**Resuelve**: pantallas de la interfaz nueva sin respuesta visible mientras llegan los datos ([001] NFR-004, [003] FR-034).
**Regla**: un único marcador, `Cargando`, en el área de contenido (bajo el encabezado global): icono `loader-circle` y "Cargando…" (`gral.cargando`) en `role="status"`; el icono gira solo con `motion-safe`. Sin esqueletos. Se ve igual a 360 y a 1280 px (alineado a la izquierda del contenido). **Solo aparece al pasar de una pantalla a otra con scripts** (FR-029, R-23): la carga inicial, la recarga y la navegación sin scripts reciben la página completa, sin marcador ni transmisión por partes. Django no lo necesita: la página llega completa.

---

## 4. Tablas de referencia

### 4.1 Botones

| Variante | Uso | Forma |
|----------|-----|-------|
| `principal` | El paso siguiente (como mucho uno, RN-01) | Píldora azul con texto blanco (ambos temas) |
| `secundario` | Acciones de página, "Cancelar", "Aplicar filtros", acciones masivas, disparadores de `<details>` | Píldora con borde `border-input`, fondo transparente |
| `destructivo` | Eliminar, quitar (con `trash-2`) | Píldora roja |
| `fantasma` | "Quitar filtros", acciones terciarias | Sin borde |
| `enlace` | Enlaces con aspecto de texto dentro de un párrafo | Subrayado al cursor |

Tamaños: `md` (44 px) siempre; `sm` (36 px) solo desde 768 px.

### 4.2 Navegación global

Encabezado sobre el fondo de la página con borde inferior; **su fila ocupa todo el ancho de la ventana** (`.contenedor-encabezado`, aprobado por el responsable el 17/12/2026), mientras el contenido sigue en 72 rem: en pantallas anchas el logotipo queda contra el borde izquierdo y "Menú" contra el derecho; logotipo a la izquierda (nombre accesible = texto visible "QUINI_6"; el isotipo "Q6" con `aria-hidden`, AC-1.9); secciones con `white-space: nowrap`; **horizontal desde 1024 px**, plegadas en el botón "Menú" por debajo (spec, Clarifications `/speckit-plan`). **"Menú" se ve en todos los anchos** (pedido del responsable, 09/12/2026): al final del encabezado, abre un panel con el selector de tema (que deja el pie) y la ayuda (preguntas frecuentes en `<details>`); por debajo de 1024 px despliega además las secciones y la cuenta, arriba del panel; desde 1024 px el panel flota bajo el encabezado, alineado a la derecha, con sombra. Escape o un clic afuera lo cierran; sin scripts el botón no está y el panel queda visible al final del encabezado (`ui/_menu_ajustes.html` / `menu-ajustes.tsx`); la sección actual con un único indicador (píldora de fondo `muted` con borde `border-input`, ≥ 3:1, y `aria-current="page"`). **Con scripts, el encabezado queda fijo arriba al desplazar** (`position: sticky`, pedido del responsable el 17/12/2026): `scroll-padding-top` igual a su alto (`--encabezado-fijo`, 4 rem + borde) evita que tape el elemento con foco o el título de un ancla, y los demás elementos `sticky` (la boleta, la hoja de frecuencias) se fijan debajo de él. Por debajo de 1024 px, con "Menú" abierto, lo que no entra en la ventana se recorre dentro del encabezado. Sin scripts **no es fijo**: las secciones y el panel están siempre a la vista y taparían media pantalla.

- **Secciones, en este orden**: "Resultados", "Estadísticas", **"Simulación"** ([006], `nav.simulacion`, `/simulacion/`, visible para todos los perfiles), "Mis jugadas" (con sesión) y "Administración" (administradores); después, la cuenta (o "Ingresar" y "Crear cuenta") y "Menú".
- **Cuenta entre 1024 y 1279 px** ([006], aprobado el 13/12/2026, se aplica en T023; excepción registrada en el contrato de 006, § 4, a "ningún componente existente cambia de aspecto"): el botón de `AccountMenu` muestra **solo el icono**; el correo pasa a texto solo para lectores (`lg:max-xl:sr-only`), así que el nombre accesible (`nav.cuenta` con el correo completo) y el `title` no cambian y los guiones E2E siguen sirviendo. Por debajo de 1024 px (panel de "Menú") y desde 1280 px se ve como antes. Motivo: con "Simulación", la sesión de un administrador no entra en una línea a 1024 px (faltan 77 px con un correo corto y 120 px con uno de 16 caracteres; capturas en [006 contracts/patrones.md](../specs/006-simulacion-historico/contracts/patrones.md) § 3). El correo sigue a la vista en el panel de la cuenta.

### 4.3 Contenido largo

`overflow-wrap: anywhere` **solo** en contenido escrito por personas (`.contenido-usuario`: correos, nombres de archivo, motivos); el resto, `break-word`. Navegación y encabezados de tabla no se parten (`white-space: nowrap`); insignias y botones tampoco, pero como elementos atómicos (`inline-flex`, `max-width: 100%`, sin `nowrap`): una insignia o un botón que no entra solo en la línea pasa a dos líneas dentro de él, solo como último recurso. Títulos con `text-wrap: balance`.

### 4.4 Tipos de columna (`DataTable`, RN-06)

| Tipo | Ejemplos | Alineación (dato y encabezado) | Cifras |
|------|----------|--------------------------------|--------|
| `texto` | Correo, modalidad, motivo | Izquierda | — |
| `numero` | N.º de sorteo | Izquierda | tabulares |
| `fecha` | Fecha del sorteo, fecha y hora | Izquierda | tabulares |
| `cifra` | Importes, ganadores, apariciones, porcentajes, cantidades | **Derecha** | tabulares |
| `estado` | Insignias | Izquierda | — |
| `acciones` | ⋮ | Derecha, ancho mínimo | — |

Encabezado: texto `muted-foreground` 14 px peso 500, sin banda de fondo, borde inferior de 1 px; filas separadas por 1 px; cursor sobre la fila (`muted`) solo si la fila entera es un enlace; las filas cuyo enlace es solo el primer dato (AC-5.6, todos los listados de Administración) no cambian de fondo.

### 4.5 Estado → insignia (RN-05)

| Dominio | Estado | Variante | Icono |
|---------|--------|----------|-------|
| Bloque (admin) | Sin cargar | `neutral` | `circle-dashed` |
| | Borrador | `warning` | `triangle-alert` |
| | Observado | `warning` | `triangle-alert` |
| | Publicado | `success` | `circle-check` |
| | En revisión | `warning` | `triangle-alert` |
| | corrección en preparación (insignia adicional) | `info` | `info` |
| Revisión del sorteo ([004] RN-22) | Con errores bloqueantes | `danger` | `circle-x` |
| | Publicación individual / Con advertencias | `warning` | `triangle-alert` |
| | Listo para publicar | `success` | `circle-check` |
| | Sin pendientes | `neutral` | `circle-dashed` |
| Completitud del sorteo | Completo | `success` | `circle-check` |
| | Incompleto / Pendiente | `neutral` | `circle-dashed` |
| Resultado de una jugada | Con premio | `success` | `circle-check` |
| | Sin premio | `neutral` | `circle-dashed` |
| | Premio pendiente de determinación | `neutral` | `loader-circle` |
| | Corregido | `info` | `info` |
| Extracción ([003] RN-01, sin cambios) | En curso | `info` | `loader-circle` |
| | Finalizada | `success` | `circle-check` |
| | Con advertencias | `warning` | `triangle-alert` |
| | Sin sorteos | `neutral` | `circle-dashed` |
| | Con error | `danger` | `circle-x` |

La misma información tiene la misma forma en todas las pantallas: la completitud es una insignia en Resultados y en Administrar sorteos (AC-6.6). Ver § 6, puntos 1 y 2.

### 4.6 Vocabulario por destino (RN-12)

| Destino | Botón o enlace que lleva | Ruta, título y "Volver" |
|---------|--------------------------|-------------------------|
| `/administracion/` | "Administración" (navegación) | "Administración" |
| `/administracion/concursos/` | "Administrar sorteos" | "Administrar sorteos" |
| `/administracion/concursos/<n>/` | N.º del sorteo | "Sorteo N.º ‹n›" |
| `…/<n>/modificar/` | "Modificar sorteo" | "Modificar sorteo" |
| `…/<n>/historial/` | "Ver historial" | "Historial de cambios del sorteo N.º ‹n›" |
| `…/<n>/eliminar/` | "Eliminar sorteo" | "Eliminar sorteo N.º ‹n›" |
| `…/<modalidad>/numeros/` · `premios/` | "Editar" | "Números de ‹modalidad›" · "Premios de ‹modalidad›" |
| `…/<bloque>/publicar/` | "Revisar y publicar" · "Publicar corrección" | "Publicar ‹bloque› de ‹modalidad›" |
| `/administracion/concursos/nuevo/` | "Cargar a mano" | "Cargar a mano" |
| `/administracion/cargas/` | "Cargar sorteo" | "Cargar sorteo" |
| `/administracion/cargas/<id>/` | Fecha de la carga | "Carga del ‹fecha y hora›" |
| `/administracion/extracciones/` | **"Extraer sorteo"** (excepción) | "Extracción histórica" |
| `…/extracciones/<id>/` | Fecha de la extracción | "Extracción del ‹fecha y hora›" |
| `…/extracciones/<id>/sorteos/<n>/` | N.º del sorteo | "Sorteo N.º ‹n›" |
| `…/extracciones/<id>/eliminar/` | "Eliminar" | "Eliminar extracción" |
| `/administracion/permisos/` | "Administrar permisos" | "Administrar permisos" |
| `…/permisos/<id>/quitar/` | "Quitar permiso" | "Quitar permiso" |
| `/administracion/concursos/publicaciones/<id>/` | "Publicar los ‹n› sorteos filtrados" | "Publicar sorteos filtrados" |
| `/mis-jugadas/<id>/` | Fecha o sorteo de la jugada | "Jugada del sorteo N.º ‹n›" |
| `/mis-jugadas/<id>/eliminar/` | "Eliminar" | "Eliminar jugada" |

"Volver" dice "← ‹nombre del nivel anterior›" (por ejemplo, en "Modificar sorteo": "← Sorteo N.º 3319").

---

## 5. Composiciones propias

### 5.1 Resultados (portada pública)

Orden (AC-7.6): título → **último sorteo publicado** con las bolillas grandes de cada modalidad (único lugar, junto con la comparación de jugada, con bolillas de 3 rem) → bloque **"Buscar un sorteo"** (dos campos juntos, un botón por campo con nombre propio: "Buscar por número", "Buscar por fecha"; siempre arriba del resultado también en `/resultados/buscar/`) → **"Todos los sorteos"** (`h2` con `id="todos-los-sorteos"`, `tabindex="-1"` y un `scroll-margin-top` de 16 px), total, `DataTable` y paginación de 20 con ancla (HU-10). Sin un principal: "Ver premios y detalle" es secundario.

```
1280 (columna de 48 rem)                    360
Resultados                                  Resultados
Sorteo N.º 3320 — sorteo del 02/12/2026     Sorteo N.º 3320 —
Primer Sorteo  (03)(08)(17)(25)(34)(42)     sorteo del 02/12/2026
La Segunda     (…)                          Primer Sorteo
[ Ver premios y detalle ]                   (03)(08)(17)
Buscar un sorteo ──────────────             (25)(34)(42)
Número [    ] [ Buscar por número ]         …
Fecha  [   📅] [ Buscar por fecha ]          Buscar un sorteo
Todos los sorteos ─────────────             Número [        ]
Sorteos 1 a 20 de 105                       [ Buscar por número ]
(tabla)                                     …
← 1 [2] 3 … 6 →   Página 2 de 6
```

### 5.2 Estadísticas

Consulta con parámetros, no un listado. Rediseño del 08/12/2026 (prototipo/interface-design, `ui/estadisticas.css`): el gráfico y el número consultado mandan; los controles acompañan. Paleta "papel, birome y resaltador" de Resultados (`ui/papel.css`) y cifras en Archivo.

- **Encabezado**: título y, a su lado, el aviso informativo en una línea (AC-10.1).
- **Franja "Período"** sobre el papel, sin tarjeta: modalidad, desde, hasta, atajos y **"Aplicar"** (secundario) en la misma línea base desde 768 px (AC-7.3).
- **La hoja** (superficie, `#frecuencias`): "Frecuencia de apariciones - ‹modalidad›" (`h2`) y "(N sorteos del … al …)"; el aviso de sorteos sin información; la **ficha "Consultar un número"** (campo con aspecto de casillero y "Consultar", el único principal) con, si hay consulta, la bolilla resaltada y el porcentaje grandes (decorativos, `aria-hidden`; la frase completa es el texto accesible); y el gráfico. Sin datos, el estado vacío ocupa el lugar del gráfico, sin una segunda tarjeta.
- **Gráfico**: cada barra en su casillero (pista de fondo hasta el máximo) y los 46 números rotulados; cada barra es un enlace que consulta su número. Consultar (botón, Enter o barra) vuelve a la hoja (`#frecuencias`), no al inicio; verticales desde 768 px, horizontales por debajo con la frecuencia alineada a la derecha (rótulos de 14 en un viewBox de 360, AC-7.5).
- **La firma, "la columna resaltada"**: el resaltador (amarillo; mango en oscuro) marca el número consultado en la bolilla de la ficha, en su columna o fila entera del gráfico (rótulo incluido) y en su fila de la tabla (AC-7.4). Es el único uso del resaltador en la pantalla; reemplaza al naranja.
- **Resumen informativo** (08/12/2026, corregido el 09/12/2026), entre el período y la hoja de números: "Resumen Informativo - ‹modalidad› (Del … al …)"; importes destinado y repartido, sorteos, ganadores, cantidad de pozos vacantes (con la tira de casilleros), premio individual más alto con su procedencia y promedio, y los 6 números que más salieron (bolillas-enlace con globo de apariciones y porcentaje). Debajo, **"Evolución del monto destinado"**: gráfico de líneas sorteo a sorteo (con muchos sorteos, puntos solo en los picos y el último), "Mostrar" con enlaces (la modalidad consultada o todas, `?evolucion=todas`) y la lista con de cuánto a cuánto fue cada modalidad y si subió o bajó. Sin premios publicados, una nota en su lugar.
- **POZO EXTRA** (08/12/2026) es una modalidad más: sus números son el conjunto de TRADICIONAL, LA SEGUNDA y REVANCHA de cada sorteo (RN-31); sin las tres publicadas, el sorteo cuenta como sin información.
- **La planilla** (tabla de frecuencias, 32 rem como máximo): debajo de la hoja; desde 72 rem, en una columna de 22 rem a la derecha, y la hoja queda fija (`sticky`) mientras se recorre la tabla si la ventana tiene al menos 48 rem de alto (44 rem + el encabezado fijo).

```
1280                                               360
Estadísticas de frecuencia  (i) No predice…        Estadísticas de frecuencia
Período                                            (i) No predice…
[Modalidad ▾] [Desde][📅] [Hasta][📅] [Aplicar]     Período: campos en columna
[Año en curso] [Año anterior] [Todo el historial]  [ Aplicar ] a todo el ancho
┌ hoja ─────────────────────────┐ ┌ planilla ──┐   ┌ hoja ─────────────────┐
│ TRADICIONAL  129 sorteos…     │ │ N.º  F   % │   │ TRADICIONAL / 129…    │
│ Consultar un número           │ │ 00   3  2,33│   │ [07] [Consultar]      │
│ [07] [Consultar]  (07) 17,83 %│ │ …          │   │ (07) 17,83 %          │
│ ▮▮▮▮▮▮█▮▮▮▮… (columna 07      │ │ 07 ███████ │   │ 00 ▬▬▬        3       │
│  resaltada de punta a punta)  │ │ …          │   │ 07 ████████  23 ← fila│
└───────────────────────────────┘ └────────────┘   └───────────────────────┘
```

### 5.3 Panel del sorteo

Detalle (§ 3.2) con una lista de tareas por modalidad: cada modalidad es una **sección** (`h2` + separador), cada bloque una fila con su nombre, su insignia (y la de "corrección en preparación" si corresponde) y sus acciones: el paso siguiente ("Revisar y publicar", "Publicar corrección") como **único principal del bloque solo si el bloque está listo** (la evaluación por bloque de [004] RN-22, `servicios.evaluar_versiones`, permite publicarlo, aunque tenga advertencias); "Editar" y los disparadores de motivo como secundarios. Sin tarjetas anidadas (AC-6.2, AC-6.3).

```
1280
Primer Sorteo ─────────────────────────────────────────────────────────
Números   [✓ Publicado]                                    [ Corregir ▾ ] [ Marcar en revisión ▾ ]
Premios   [⚠ Borrador]                            [ Editar ] (( Revisar y publicar ))
La Segunda ────────────────────────────────────────────────────────────
Números   [○ Sin cargar]                                   [ Editar ]
```

### 5.4 Entrada de Administración

Rejilla de dos tarjetas iguales (RN-07: una opción es una entidad), cada una con título-enlace, descripción y **dato de estado** (HU-11): texto `muted-foreground`; las cantidades mayores que cero de "Administrar sorteos" son enlaces al listado filtrado ("3 listos para publicar · 2 con errores bloqueantes"); sin pendientes, "Sin pendientes" sin enlace ni color; "Administrar permisos": "2 cuentas administradoras" sin enlace. Si no se puede calcular el dato, la opción se muestra sin él y el error queda registrado (FR-027). A 360 px, una columna.

### 5.5 Ingresar y Crear cuenta

Formulario centrado de una columna (auditoría § 4.10), con los enlaces alternativos de 44 px (AC-1.8).

**Ingresar** (rediseño del 09/12/2026, a pedido del responsable; `.interface-design/system.md`): **boleta con talón** sobre la paleta papel (`ui/cuenta.css`, `.pagina-cuenta`). El talón lleva el `h1`, una bajada (`cuenta.ingresar_bajada`) y una grilla decorativa de 46 casilleros con 6 resaltados (`aria-hidden`, sin números: RN-47); la hoja, separada por la perforación, tiene el formulario de 28 rem, "Mostrar" dentro del campo de contraseña y la alternativa "Crear cuenta" al pie, tras un filete. Desde 50 rem de ancho disponible, talón (20 rem) a la izquierda; más angosto, arriba.

**Crear cuenta** (rediseño del 09/12/2026, a pedido del responsable): la misma boleta (`.ingreso--registro`). Debajo de "Contraseña" va "Repetir contraseña", con "Las contraseñas coinciden" (región `aria-live`, solo con scripts), y debajo de las dos, la **lista de requisitos** (`ui/_requisitos_contrasena.html` / `requisitos-contrasena.tsx`, en el `aria-describedby` de la primera): un casillero por requisito que se marca en verde con su tilde al cumplirse y, si la contraseña tiene error, en rojo con una cruz; el estado se lee también como texto. En el talón, 6 huecos de la grilla se marcan con el resaltador a medida que se cumplen los 5 requisitos y la coincidencia (solo CSS, decorativos). Sin scripts, el servidor marca la lista con la contraseña rechazada.

### 5.6 Simulación

[006] HU-01 a HU-05, NFR-006; aprobada por el responsable el 13/12/2026 ([contrato](../specs/006-simulacion-historico/contracts/patrones.md) § 1 y § 2, T002). Consulta con parámetros, no un listado con filtros: la combinación es obligatoria y **"Simular" es el único principal** de la pantalla (RN-01). Columna pública de hasta 64 rem, con el mismo marcado, rol y nombre accesible en las dos interfaces. Rediseño del 15/12/2026 (interface-design): paleta "papel, birome y resaltador" de Resultados y Estadísticas, con la boleta marcada como firma; medidas en `.interface-design/system.md` § Simulación y estilos en `ui/simulacion.css`.

Orden:

1. **`PageHeader`**: `h1` "Simulación" y la bajada (`sim.bajada`). Sin ruta (pantalla pública de primer nivel).
2. **Leyenda** (`sim.leyenda`) como `Callout` informativo, siempre visible, también sin consulta.
3. **Formulario** (`method="get"`, `action="/simulacion/"`, `novalidate`) en una hoja (la boleta):
   - Resumen de errores arriba (`role="alert"`, `sim.errores_resumen` + un enlace por campo con error), como en § 3.3, solo si hay errores.
   - **`fieldset` "Combinación"** (leyenda `sim.combinacion`, ayuda `sim.ayuda_combinacion`) con la **rejilla de 6** de § 3.3 como 6 casilleros en una fila (también a 360 px): "Número 1" … "Número 6" (`n1`…`n6`, rótulos solo para lectores); el casillero escrito se pinta con el resaltador (solo CSS, `placeholder=" "`); `type="text"`, `inputmode="numeric"`, `maxlength="2"`, `autocomplete="off"`.
   - **`fieldset` "Período (opcional)"** (leyenda `sim.periodo`, ayuda `sim.ayuda_periodo`): "Fecha desde" y "Fecha hasta" con `<input type="date">` (sin `showPicker()`, D-27), en la misma fila desde 34 rem de hoja; desde 50 rem, al lado de la combinación. Siempre desplegado, sin `<details>`.
   - **Acción** al pie: "Simular" (`data-variante="principal"`, estado `sim.simulando`). Sin "Cancelar": no hay nada que cancelar en una consulta. Con una consulta en la dirección (válida o con errores), antes de "Simular" va **"Simular otra combinación"** (`sim.otra_combinacion`, enlace secundario a `/simulacion/` vacía, que también borra el período; a 360 px debajo de "Simular", RN-01), a pedido del responsable el 16/12/2026.
   - **Con scripts** (16/12/2026, a pedido del responsable; `static/js/simulacion.js` / `casilleros.tsx`): con la página vacía (`data-foco-inicial`), el foco inicial va a "Número 1" solo con un puntero fino (en el teléfono no se abre el teclado, § 8: `autoFocus` nunca en el teléfono); al completar un número (dos cifras, o una de 5 a 9) el foco pasa al casillero siguiente, y la tecla de borrar en un casillero vacío vuelve al anterior.
4. **Resultado**, solo con una consulta válida:
   - **"Resumen"** (`h2`) con `ListaDatos`: Combinación (seis casilleros resaltados de dos dígitos, ordenados; texto accesible "03, 07, 11, 15, 28, 42"), Período ("del 01/01/2020 al 31/12/2021"), Sorteos considerados y Premios (total y, debajo, uno por modalidad: "REVANCHA: 2"). Con pendientes, una línea de texto `sim.pendientes` al pie (RN-13), sin insignia ni color de alerta: es información, no un error.
   - **"Premios"** (`h2` con `id="premios"`, `tabindex="-1"` y `scroll-margin-top` de 16 px, como `#todos-los-sorteos` de § 5.1): `BarraResultados` ("Premios 1 a 20 de 47", sin filtros) → `DataTable` → `Pagination` de 20 con enlaces a `#premios`.
   - **Sin premios**: `EmptyState` `sin_resultados`, título `h3` (`sim.sin_premios` o `sim.sin_informacion`), icono `circle-dashed`, **sin acción**, en el lugar de la barra, la tabla y la paginación.

**Tabla de premios** (tipos de columna de § 4.4):

| Columna | Tipo | Contenido |
|---------|------|-----------|
| Sorteo | `numero` (primer dato, enlace) | "N.º 3200" → `/resultados/3200/?volver=‹esta consulta y su página›` (ver abajo) |
| Fecha | `fecha` | dd/mm/aaaa |
| Modalidad | `texto` (`translate="no"`) | Nombre vigente de la modalidad |
| Aciertos | `cifra` | "6 aciertos" / "1 acierto", precedido de una tira decorativa (`aria-hidden`) de 6 casilleros con k resaltados |
| Categoría | `texto` | Categoría de la comparación; si está en revisión, debajo la insignia "Información en revisión" (estado "En revisión" de § 4.5) |
| Importe individual | `cifra` | "$ 1.234,56" o, en texto común sin alinear como cifra, "Información de premios pendiente de publicación" |

A 360 px, cada renglón es una tarjeta compacta (§ 3.1): "N.º 3200 · 12/10/2025" como título enlazado y los demás datos con rótulo y valor en la misma línea.

**Del premio al sorteo y de vuelta** (16/12/2026, a pedido del responsable): el enlace del sorteo lleva `?volver=` con la consulta y su página (`simulaciones/views.py` `volver_detalle` / `volverDetalle`). El detalle del sorteo lo valida con `quini6.navegacion.volver_a_simulacion` / `volverASimulacion` (ruta propia bajo `/simulacion/` y consulta válida); si no lo es, se ve como siempre. Si lo es:

- "Volver" lleva a la simulación en `#premios` con el nombre del destino, **"← Simulación"** (`nav.volver_simulacion`), en lugar de "← Resultados".
- Django: "Mis 6 números" (la boleta de § 5.1) con la combinación escrita y sus números pintados con el resaltador en cada modalidad, desde el servidor (`data-simulada`: se ve también sin scripts); con scripts se puede seguir cambiando, como en la portada. Next.js (sin la hoja rediseñada): una sección "Mis 6 números" con las bolillas de la combinación y, en cada modalidad, las acertadas con `bolilla--acertada` y "(acertado)" para lectores, como la comparación de una jugada.
- `noindex` (el contenido depende de la dirección).

**Errores en la rejilla de 6** (variante de § 3.3, que hoy informa un solo error para el bloque de números):

- Cada campo con error lleva `aria-invalid="true"` y `aria-describedby` hacia su mensaje.
- Los mensajes van **debajo de la rejilla**, no dentro de cada celda (en 2 filas de 3, una celda de ~100 px partiría el mensaje en tres líneas): una línea por campo, con el icono `circle-x`, que empieza por el nombre del campo: "Número 5: El 07 ya está en la combinación".
- El resumen de errores de arriba enlaza a cada campo.

```
1280 (columna de 48 rem)                         360
Simulación                                       Simulación
Qué premios habría obtenido una combinación…     Qué premios habría…
(i) Simulación sobre sorteos pasados. No …       (i) Simulación sobre sorteos…
┌───────────────────────────────────────────┐    ┌──────────────────────────┐
│ Combinación                               │    │ Combinación              │
│ Seis números distintos entre 00 y 45…     │    │ Número 1 Número 2 Número 3│
│ Número 1 Número 2 … Número 6              │    │ [ 03 ]   [ 07 ]   [ 11 ] │
│ [ 03 ]   [ 07 ]   … [ 42 ]                │    │ Número 4 Número 5 Número 6│
│ Período (opcional)                        │    │ [ 15 ]   [ 28 ]   [ 42 ] │
│ Fecha desde [  📅]  Fecha hasta [  📅]     │    │ Período (opcional)       │
│                           (( Simular ))   │    │ Fecha desde [        📅] │
└───────────────────────────────────────────┘    │ Fecha hasta [        📅] │
Resumen                                          │ ((      Simular       )) │
Combinación   (03)(07)(11)(15)(28)(42)           └──────────────────────────┘
Período       del 03/01/2014 al 10/12/2026       Resumen
Sorteos considerados   1.312                     Combinación (03)(07)(11)…
Premios       47                                 …
              TRADICIONAL: 30 · REVANCHA: 1 …    Premios
3 resultados no se pudieron determinar…          Premios 1 a 20 de 47
Premios                                          ┌──────────────────────────┐
Premios 1 a 20 de 47                             │ N.º 3200 · 12/10/2025    │
Sorteo   Fecha       Modalidad  Aciertos …       │ Modalidad    REVANCHA    │
N.º 3200 12/10/2025  REVANCHA   6 aciertos …     │ Aciertos     6 aciertos  │
…                                                │ …                        │
← 1 [2] 3 →   Página 2 de 3                      ← 1 [2] 3 →
```

---

## 6. Decisiones que se confirman al aprobar este documento

Estas elecciones aplican reglas ya aprobadas, pero cambian lo que hoy se ve; se listan para que la aprobación las cubra de forma explícita. Las marcadas **Decidida** ya las resolvió el responsable el 30/11/2026 (spec, Clarifications `/speckit-plan`).

1. **Colores de los estados de bloque y de jugada** (§ 4.5) — **Decidida**: "Sin cargar" pasa de ámbar a gris (P-05); "Observado" y "En revisión" pasan de rojo a ámbar; "Premio pendiente de determinación" pasa de ámbar a gris.
2. **Extracciones** — **Decidida**: se conservan los colores de [003] RN-01 ("Finalizada" verde, "En curso" azul) como excepción explícita de RN-05; [003] no se enmienda.
3. **Dato de estado de Administración** — **Decidida**: sin color de estado en ningún caso (§ 5.4), para no poner insignias en tarjetas de navegación.
4. **Iconos nuevos** — **Decidida**: `upload` y `users` para los estados vacíos de cargas y permisos (hoy usan `list-ordered`, UX-SIS-05), y `x` ampliado a "quitar filtro".
5. **"Ver detalle →"** deja de existir como texto oculto al cursor: el primer dato de la fila es el enlace (UX-TAB-06). **Confirmada** con la aprobación de este documento (30/11/2026, T037).
6. **Nombres accesibles que empiezan con el texto visible** (FR-007) — **Decidida**: "Año: 2026, quitar filtro" y "3 listos para publicar: ver esos sorteos".
7. **Foco al cambiar de página en "Todos los sorteos"** (AC-10.1) — **Decidida**: la vista y el punto de partida del teclado quedan en el título (ancla + `tabindex="-1"`), sin JavaScript; se confirma con NVDA.
8. **Verde, azul y ámbar sobre `muted`** (RN-05) — **Decidida** (30/11/2026, `/speckit-checklist`): verde para lo correcto o terminado (incluye "Listo para publicar" y "Completo"); azul para información o un proceso en marcha; `warning-text` nunca sobre `muted`.
9. **Sección actual de la navegación** (AC-9.5) — **Decidida** (30/11/2026, `/speckit-checklist`): píldora `muted` con borde `border-input` (≥ 3:1).
10. **Orden del pie a 360 px** (RN-02) — **Decidida** (30/11/2026, `/speckit-checklist`): "Cancelar" primero en el DOM; la diferencia con el orden visual está aceptada.
11. **Filtro aplicado, paginación del teléfono, aviso de cambios sin guardar y marcador de carga** — **Decididas** (30/11/2026, `/speckit-checklist`): píldora con ✕ al final (RN-04); primera, actual y última a 360 px (RN-10); § 3.3 y § 3.6.

---

## 7. Inventario: pantalla → patrón

| # | Pantalla | Patrón | Historias |
|--:|----------|--------|-----------|
| 1–2 | Inicio / Resultados | Composición propia § 5.1 | HU-07, HU-10 |
| 3 | Buscar sorteos | § 5.1 (bloque de búsqueda) + Estado vacío | HU-07 |
| 4 | Detalle de sorteo | Detalle | HU-06 |
| 5 | Estadísticas | Composición propia § 5.2 | HU-07 |
| 6–7 | Ingresar, Crear cuenta | § 5.5 | HU-01 |
| 8–9 | 404, 403 | Estado vacío (`sin_datos`, con enlace al inicio) | HU-01 |
| 10 | Mis jugadas | Listado (sin filtros) | HU-06 |
| 11, 13 | Registrar / Editar jugada | Formulario | HU-04 |
| 12 | Detalle de jugada | Detalle | HU-06 |
| 14 | Eliminar jugada | Confirmación | HU-03 |
| 15 | Administración | Composición propia § 5.4 | HU-11 |
| 16 | Administrar sorteos | Listado con filtros | HU-05 |
| 17 | Panel del sorteo | § 5.3 | HU-06 |
| 18–19 | Números, Premios | Formulario | HU-01, HU-04 |
| 20 | Publicar bloque | Confirmación | HU-03 |
| 21, 24 | Modificar sorteo, Cargar a mano | Formulario | HU-04 |
| 22 | Historial del sorteo | Detalle + Estado vacío | HU-06 |
| 23 | Eliminar sorteo | Confirmación | HU-03 |
| 25 | Cargar sorteo | Formulario + Listado (cargas anteriores) | HU-04, HU-05 |
| 26 | Detalle de una carga | Detalle | HU-06 |
| 27 | Publicación en lote | Detalle (confirmación, avance, resumen) | HU-06 |
| 28 | Extracción histórica | Formulario (iniciar) + Listado con filtros | HU-05 |
| 29–30 | Detalle de extracción, Sorteo de una extracción | Detalle | HU-06 |
| 31 | Eliminar extracción | Confirmación | HU-03 |
| 32 | Administrar permisos | Formulario (otorgar) + Listado | HU-04, HU-05 |
| 33 | Quitar permiso | Confirmación | HU-03 |
| 34 | Simulación | Composición propia § 5.6 | [006] HU-01 a HU-05 |

---

## 8. Conflictos con las skills

Según la precedencia de `CLAUDE.md` (Constitución > `CLAUDE.md` > specs aprobadas > este documento > skills), estas reglas ganan sobre una pauta de skill y el conflicto queda registrado:

| Pauta de la skill | Regla de QUINI_6 | Motivo |
|-------------------|------------------|--------|
| `web-design-guidelines`: "Title Case" en títulos y botones | Mayúscula inicial solamente | Constitución VII (es-AR) |
| `web-design-guidelines`: `autoFocus` con moderación, nunca en el teléfono | Foco inicial en "Cancelar" en las cinco confirmaciones, también en el teléfono | [003] AC-2.3: la salida segura recibe el foco antes de una acción irreversible; es un botón, no abre el teclado |
| `frontend-design`: los textos unidos con "·" son un recurso de plantilla | "·" en el resumen de modalidades, en los datos de estado y en la lista de datos en línea | AC-5.5 y AC-11.1 aprobados; el "·" separa partes de un mismo dato y se oculta a los lectores de pantalla (§ 2, "Signos") |
| `frontend-design`: la flecha agregada al texto de un enlace es un recurso de plantilla | "← ‹nivel anterior›", "← Anterior", "Siguiente →" | Indican dirección de navegación ([003] `BackLink`); son iconos decorativos, fuera del nombre accesible |
