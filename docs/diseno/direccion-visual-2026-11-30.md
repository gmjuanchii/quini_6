# Dirección visual de QUINI_6 — análisis de referencias y propuesta

**Fecha**: 30/11/2026 · **Estado**: propuesta, **pendiente de aprobación** (no se modificó código, tokens ni specs)
**Insumos**: referencias 1 (Polar) y 2 (GitBook), [auditoría UI/UX del 30/11/2026](../audits/ui-ux-audit-2026-11-30.md), `ui/tokens.css`, `ui/variantes.json`, `ui/base.css`, `ui/dominio.css`, Constitución (VII, X, XI), `CLAUDE.md` § Diseño, [003] `contracts/tokens.md` y `research.md` (R-02, P-02, RN-08)
**Skills aplicadas**: `frontend-design` (dirección y riesgos de lo genérico) y `web-design-guidelines` (reglas de interfaz, como criterio de la propuesta)

---

## 1. Resumen

Las dos referencias comparten una misma actitud: **neutros primero, un solo color de acción, bordes finos en lugar de sombras, botones en forma de píldora, títulos con peso medio y espaciado amplio**. Lo que las diferencia es la temperatura de los neutros: GitBook es claro y cálido (grises "piedra"), y Polar es grafito neutro, sin tinte, en el tema oscuro.

La propuesta toma esa actitud y **conserva la identidad de QUINI_6**: el azul de acción, el naranja solo para destacar y la **bolilla** como único elemento con personalidad propia. No cambia la estructura de tokens ni sus nombres, sino algunos **valores** (neutros, sombras, radios de botones, primario del tema oscuro). Esos cambios se suman a la composición de pantallas que pide la auditoría (§ 9), que sigue siendo lo más importante: el sistema de tokens está bien, y lo que falla es cómo se arman las pantallas.

Todos los pares de color propuestos se midieron y cumplen AA (§ 6 y § 7). Las decisiones abiertas están en § 12.

---

## 2. Cómo se analizaron las referencias (y sus límites)

- **Las vistas previas de Mobbin no se pudieron ver**: la página devuelve solo el marco de Mobbin (título, navegación). La captura se carga con scripts y requiere una sesión. No se vio la pantalla exacta que se eligió en Mobbin.
- **Se analizaron los sitios reales** el 30/11/2026: la hoja de estilos publicada de `polar.sh` (variables de tema, escala de grises `polar-*`, radios, tipografías, clases de botones) y el HTML de `gitbook.com` (tokens de Framer, colores y tamaños más frecuentes). Los valores de § 3 son **medidos**, no estimados, salvo donde se aclara.
- **Supuesto sobre qué referencia corresponde a cada tema**: GitBook → **tema claro** (su sitio es solo claro) y Polar → **tema oscuro** (su sitio sigue el tema del dispositivo y su tema oscuro es el más característico). Hay que confirmarlo (decisión D-01).
- Si la pantalla de Mobbin muestra algo distinto del sitio público (por ejemplo, el panel de Polar en lugar de su portada), conviene compartir las capturas para ajustar § 3.

---

## 3. Análisis de las referencias

### 3.1 Características por aspecto

| Aspecto | Referencia 1 — Polar (oscuro) | Referencia 2 — GitBook (claro) | ¿Común o según el tema? |
|---|---|---|---|
| **Paleta base** | Grises **sin tinte**: fondo `#181818`, paneles `#090909`/`#111111`, bordes `#212121`, controles `#292929`. En claro: fondo `#f9fafb`, tarjetas `#ffffff`, bordes `#e5e7eb` | Neutros **cálidos** ("piedra"): fondo `#fafaf9`, superficie `#ffffff`, apagado `#efeeed`, bordes `#dad7d2`, texto `#1c1917`, secundario `#57534d`, apagado `#79716b` | Común: neutros dominantes, color escaso. Cambia: la temperatura del gris |
| **Color de acción** | Azul `#155dfc` (primario y acento, el mismo en ambos temas) | Naranja rojizo `#fe551b` (variantes `#f25b3a`, `#dc4a2a`, fondo suave `#fff4f0`) | Común: **un** color de acción. Cambia: el tono |
| **Estados** | Verde esmeralda, ámbar y rojo de la escala de Tailwind, con fondos suaves | Verde `#1d7253` sobre `#e1f8ec`; rosado y celeste suaves para ilustraciones | Común: estados en pares "fondo suave + texto oscuro" |
| **Tipografía** | Grotesca comercial (PP Neue Montreal; respaldo Inter / InterDisplay); monoespaciada Geist Mono. Escala de Tailwind (12–72 px); **interletraje −0,025 em** en títulos; botones con **peso 550** | Grotesca comercial (Aeonik); General Sans en títulos; Geist Mono. Texto de **15 px**; títulos con **−0,02 a −0,03 em** | Común: una grotesca sobria, títulos con peso medio y interletraje apretado, sin mayúsculas sostenidas |
| **Jerarquía** | Contraste por tamaño y peso, no por color; texto secundario muy apagado | Igual; jerarquía marcada por espacio en blanco | Común |
| **Encabezado y navegación** | Barra baja, logo a la izquierda, enlaces de texto, acciones a la derecha; se funde con el fondo | Igual, sobre el fondo de la página; botón principal en píldora a la derecha | Común: encabezado plano, sin franja de color, con separador fino |
| **Botones** | **Píldora** (`rounded-full`), alto 40 px, `px-5`, texto 14 px; secundario transparente con fondo al pasar el puntero | **Píldora** (radio 999 px), alto 40–48 px | **Común y distintivo**: píldoras |
| **Filtros y formularios** | (Dashboard) Campos con borde de 1 px, radio ≈ 10 px, foco con anillo de 2 px y separación de 2 px | Formularios de marketing; mismo lenguaje de borde fino | Común: borde fino y anillo de foco nítido |
| **Tablas y listados** | Filas separadas por líneas finas, sin bandas, encabezados en texto apagado | Listados como bloques con borde y mucho aire | Común: sin cebrado ni fondo gris en el encabezado |
| **Espaciado** | Escala de 4 px; secciones muy espaciadas | Ídem, todavía más aire | Común |
| **Bordes, sombras, radios** | Radio base 0,6 rem (≈ 10 px), tarjetas 12 px; en oscuro **sin sombras**, solo bordes | Tarjetas de **16 px**, píldoras 999 px; sombras casi nulas | Común: **borde en lugar de sombra** |
| **Estados interactivos** | `hover` = un escalón de gris más (`gray-200` / `polar-700`); `transition-colors`; deshabilitado al 50 % | Similar | Común |
| **Adaptación** | Navegación en menú en el teléfono; misma paleta | Ídem | Común |

### 3.2 Lo que no se adopta, y por qué

| Rasgo de la referencia | Motivo |
|---|---|
| Texto de cuerpo de Polar en oscuro (`#757575` sobre `#181818`) | **3,85:1**: no cumple AA (NFR-002). Se usa un gris más claro (§ 7) |
| Naranja de GitBook como color de acción | Con texto blanco da **3,22:1** (no cumple AA para texto normal). Además, reemplazaría el azul de QUINI_6 sin una razón de producto |
| Tipografías comerciales (PP Neue Montreal, Aeonik, General Sans) | Licencias pagas y dependencia nueva; la tipografía es una decisión pendiente (`CLAUDE.md` [003], auditoría SIS-06) |
| Monoespaciada para datos y rótulos | `frontend-design` la marca como un rasgo genérico; las cifras ya se alinean con `tabular-nums` |
| Texto de 15 px | Quienes consultan desde el teléfono necesitan 16 px (además, evita el zoom automático de iOS en los campos) |
| Ilustraciones, degradados y movimiento de las portadas | Son páginas de venta; QUINI_6 es una aplicación de datos (Constitución X: "se evitan interfaces sobrecargadas") |
| "Title Case" en títulos y botones (`web-design-guidelines`) | **Conflicto con la Constitución VII**: en español se escribe con mayúscula inicial solamente. Gana la regla del proyecto |

### 3.3 Advertencia de `frontend-design`

Las dos referencias coinciden con dos estéticas que la skill describe como **opciones predeterminadas**: "fondo casi blanco cálido + acento naranja" (GitBook) y "casi negro + un solo acento brillante" (Polar). Como el pedido las elige de forma explícita, se siguen, pero **la identidad no puede salir de ellas**. Por eso la propuesta mantiene el azul y concentra el carácter en la bolilla.

---

## 4. Comparación con la interfaz actual y la auditoría

| Aspecto | QUINI_6 hoy | Referencias | Relación con la auditoría |
|---|---|---|---|
| Neutros claro | Gris frío de Tailwind (`#f3f4f6`, `#1f2937`) | Cálido (GitBook) | — (cambio de valor, no de estructura) |
| Neutros oscuro | Pizarra azulada (`#0f172a`, `#1e293b`) | Grafito neutro (Polar) | Auditoría § 7.1: el oscuro es coherente; el cambio es de carácter, no una corrección |
| Color de acción | Azul `#1e40af`; en oscuro, celeste `#60a5fa` con texto oscuro | Un solo color en ambos temas | Se conserva el azul (§ 9.1 de la auditoría) |
| Botones | Radio 8 px; varios principales por pantalla | Píldoras; un principal visible | ACC-01, ACC-03 |
| Tarjetas | Blancas con sombra, todo dentro de tarjetas | Borde fino, sin sombra; secciones sin caja | § 9.1 ("evitar el kit de tarjetas"), SIS-04 |
| Encabezado de la tabla | Banda gris (`muted`) con texto en negrita | Sin banda; texto apagado | TAB-02 (alineación de cifras) |
| Insignias | Píldoras con borde; dos estilos (`.estado` / `insignia`) | Fondos suaves sin borde | TAB-03 |
| Navegación activa | Fondo + subrayado | Indicador único y discreto | NAV-01 (palabras partidas a 768–880 px) |
| Tipografía | Del sistema (Segoe UI / Roboto), títulos en 700–800 | Grotesca, títulos en peso medio, interletraje apretado | SIS-06 (pendiente) |
| Filtros | Cuatro variantes | Barra compacta, filtros activos visibles | FIL-01 a FIL-06, § 9.6 |
| Encabezado de página | Distinto en cada pantalla | Título + acciones alineadas | § 5.2 (`PageHeader`) |

**Lo que se conserva sin cambios** (auditoría § 4.10): contraste AA medido y probado, foco visible de 2 + 2 px, "Saltar al contenido", tablas apilables a 360 px, sin desplazamiento horizontal, menú ⋮ con `<details>`, comparación de jugada con aciertos marcados por algo más que el color, y la paridad de marcado entre Django y Next.js.

---

## 5. Dirección visual general

**Una aplicación de consulta tranquila, con un solo protagonista: el número que salió.**

1. **Neutros primero.** La interfaz es casi monocroma: fondo, superficie, texto y bordes finos. El color aparece solo para (a) la acción, en azul, (b) el estado, en pares suaves, y (c) lo destacado, en naranja, solo para el número consultado o una cifra clave.
2. **Borde en lugar de sombra.** Las superficies se separan con líneas de 1 px, como en ambas referencias. Sin sombras decorativas; se reserva una sombra solo para lo que flota (menú ⋮, Toast, diálogo).
3. **La bolilla es lo memorable** (auditoría § 9.1). Es el único elemento propio del dominio: más grande en la portada de resultados y en la comparación de jugada, y nunca usada como decoración. Las píldoras de los botones riman con la bolilla sin competir con ella.
4. **Títulos con peso medio y sin estridencia.** Jerarquía por tamaño y espacio, no por negritas de 800 ni por color.
5. **Densidad según el público.** En lo público hay aire y columnas de lectura (≈ 48 rem); en administración, tablas densas de 44–52 px por fila (auditoría § 9.3).
6. **Lo mismo en las dos implementaciones.** Todo pasa por `ui/tokens.css` y `ui/variantes.json`; ningún valor nuevo vive en una plantilla o en un componente.

```
Encabezado de página (patrón PageHeader de la auditoría, con el lenguaje de las referencias)

 Administración › Administrar sorteos                        ← ruta (escritorio), texto 14 apagado
 ← Volver a Administración
 Administrar sorteos                         [ Cargar sorteo ] (( Extraer sorteo ))
 h1 32/600, −0,02 em                           secundario       principal (píldora)
 ──────────────────────────────────────────────────────────────────────────── borde 1 px
 [Año ▾] [Desde–hasta] [Estado ▾] [Revisión ▾]   (Aplicar)  Quitar filtros
 12 sorteos · (año 2026 ✕) (Estado: Incompleto ✕)              (( Publicar los 12 … ))
 Sorteo   Fecha        Estado        Revisión     Modalidades                ⋮
 ─────────────────────────────────────────────────────────────────────────────
 3320     02/12/2026   ▢ Pendiente   Sin pend.    0 de 9 cargados            ⋮
```

(El esquema solo ilustra el lenguaje visual. Cuál es la acción principal en "Administrar sorteos" depende del conflicto RN-11 ↔ [004] AC-3.2, todavía sin resolver: ver D-10. El resumen "0 de 9 cargados" es la recomendación 4 de la auditoría y requiere aprobar una línea en la spec.)

---

## 6. Propuesta de tema claro (inspirado en GitBook)

Neutros "piedra" levemente cálidos, más luminosos que hoy; **el azul sigue siendo la acción**. El fondo `#fafaf9` es casi blanco, no crema, para no caer en el fondo crema que `frontend-design` señala como genérico.

| Token | Actual | Propuesto | Contraste medido (mín.) |
|---|---|---|---|
| `--q-background` | `#f3f4f6` | `#fafaf9` | — |
| `--q-surface` | `#ffffff` | `#ffffff` (sin cambio) | — |
| `--q-muted` (hover, fondos) | `#e5e7eb` | `#f0efed` | — |
| `--q-foreground` | `#1f2937` | `#1c1917` | 15,22:1 sobre `muted` |
| `--q-muted-foreground` | `#4b5563` | `#57534e` | 6,64:1 sobre `muted` |
| `--q-border` (decorativo) | `#d1d5db` | `#e4e2de` | — (no es un control) |
| `--q-border-input` | `#6b7280` | `#78716c` | 4,59:1 (≥ 3:1) |
| `--q-primary` / `-solid` / `-hover` | `#1e40af` / `#1e40af` / `#1e3a8a` | **sin cambio** | 7,59:1 sobre `muted`; blanco 8,72:1 |
| `--q-accent-*`, `--q-success-*`, `--q-danger-*`, `--q-warning-*` | Tailwind | **sin cambio** | todos ≥ 4,81:1 sobre `#fafaf9` |
| `--q-neutral-soft` / `-on-soft` | `#e5e7eb` / `#374151` | `#ecebe8` / `#44403c` | 8,62:1 |
| `--q-shadow-1` | `0 1px 2px rgb(0 0 0 / .06)` | `0 0 0 1px var(--q-border)` (borde, sin sombra) | — |
| `--q-shadow-2` (lo que flota) | `0 4px 12px rgb(0 0 0 / .08)` | `0 0 0 1px var(--q-border), 0 8px 24px rgb(28 25 23 / .08)` | — |

Las insignias de estado (`*-soft` / `*-on-soft`) no cambian; solo pierden el borde (§ 9).

---

## 7. Propuesta de tema oscuro (inspirado en Polar)

Grafito **neutro, sin el tinte azul** de la pizarra actual, y el **mismo botón principal azul con texto blanco** que en el tema claro (como hace Polar), en lugar del celeste con texto oscuro de hoy. El texto secundario es más claro que en Polar, para cumplir AA.

| Token | Actual | Propuesto | Contraste medido (mín.) |
|---|---|---|---|
| `--q-background` | `#0f172a` | `#161616` | — |
| `--q-surface` | `#1e293b` | `#1d1d1d` | — |
| `--q-muted` | `#334155` | `#282828` | — |
| `--q-foreground` | `#f3f4f6` | `#ededed` | 12,59:1 sobre `muted` |
| `--q-muted-foreground` | `#94a3b8` | `#a3a3a3` | 5,84:1 sobre `muted` |
| `--q-border` | `#334155` | `#2e2e2e` | — (decorativo) |
| `--q-border-input` | `#94a3b8` | `#8a8a8a` | 4,88:1 (≥ 3:1) |
| `--q-primary` (texto y enlaces) | `#93c5fd` | `#93c5fd` (sin cambio) | 8,18:1 sobre `muted` |
| `--q-primary-solid` / `-foreground` | `#60a5fa` / `#0f172a` | **`#2563eb` / `#ffffff`** | 5,17:1; el botón contra el fondo, 3,5:1 |
| `--q-primary-hover` | `#93c5fd` | `#1d4ed8` | blanco 6,70:1 |
| `--q-ring` | `#93c5fd` | `#93c5fd` (sin cambio) | 9,35:1 |
| `--q-accent-text`, `--q-success-text`, `--q-danger-text`, `--q-warning-text` | — | **sin cambio** | todos ≥ 8,88:1 sobre `surface` |
| `--q-neutral-soft` / `-on-soft` | `#374151` / `#e5e7eb` | `#2e2e2e` / `#e5e5e5` | 10,78:1 |
| `--q-info-soft` y los demás `*-soft` | — | sin cambio (ya son de tono propio, no pizarra) | ≥ 7,58:1 |
| `--q-shadow-1` / `-2` | Anillo `#334155` | Anillo `#2e2e2e` (+ sombra solo en lo que flota) | — |

El valor del bloque `@media (prefers-color-scheme: dark)` debe ser idéntico, como hoy (`ui/tokens.test.ts` lo verifica).

---

## 8. Tokens no cromáticos

| Aspecto | Actual | Propuesto | Motivo |
|---|---|---|---|
| Radio de botones | `--radius-control` 8 px | **píldora** (`rounded-full`) | Rasgo común a ambas referencias; rima con la bolilla (D-05) |
| Radio de campos | 8 px | 8 px (sin cambio) | Un campo de texto en píldora pierde espacio útil y se confunde con un botón |
| Radio de tarjetas | 12 px | 12 px (sin cambio) | Está entre Polar (12) y GitBook (16); no justifica un cambio |
| Insignias | Píldora con borde | **Etiqueta de radio 6 px, sin borde**, fondo suave | Con botones en píldora, la insignia debe dejar de parecer un botón (hoy "Sin cargar" se lee como tal; TAB-03) (D-06) |
| Alto de controles | 44 px (`sm` = 36 px) | 44 px; `sm` solo en escritorio | A11Y-01 |
| Títulos | 700–800 | `h1` 32 px y `h2` 24 px en **600**, interletraje **−0,02 em**; `h3` de tarjeta 18 px en 600 | Peso medio de las referencias; resuelve que los `h2` de tarjeta compitan con el `h1` (auditoría § 9.2) |
| Texto | 16 px / 1,5 | sin cambio | Legibilidad en el teléfono |
| Rótulos de tabla y de datos | Negrita | 14 px, peso 500, `muted-foreground`, mayúscula inicial (nunca todo en mayúsculas) | Referencias y `frontend-design` |
| Familia tipográfica | Del sistema | **pendiente** (D-07); la propuesta funciona con cualquiera de las opciones | No se decide acá |
| Movimiento | 150–200 ms, solo `transition-colors` | sin cambio | Ya cumple `web-design-guidelines` y AC-13 |

---

## 9. Componentes y patrones que deberían unificarse

Esta lista coincide con la auditoría (§ 5.2, § 6.2 y § 9.7). Lo nuevo es **cómo se ven** los componentes con esta dirección. Los patrones se escriben en `ui/patrones.md` en la feature "Sistema de diseño y patrones de pantalla" y se aprueban antes de tocar pantallas (Constitución X).

| Componente o patrón | Qué se unifica | Cómo se ve con esta dirección |
|---|---|---|
| **Botón** (`boton` en `variantes.json`) | Una sola acción principal por pantalla; "Cancelar" siempre `secundario` (FOR-05) | Píldora. Principal: azul sólido. Secundario: borde `border-input`, fondo transparente, `hover` = `muted`. Fantasma: sin borde. A todo el ancho en el teléfono |
| **Encabezado de página** (`PageHeader`, nuevo) | Ruta + volver + `h1` + estado + acciones | Sin caja ni fondo; el título y las acciones en la misma línea en escritorio; borde inferior fino |
| **Barra de filtros** (`Filtros`, a partir de `FiltrosSorteos`) | Una sola composición (FIL-01) | Fila compacta de campos sobre el fondo, no una tarjeta alta; "Aplicar" secundario; plegada en el teléfono con "Filtros (n)" |
| **Barra de resultados + chips** (nuevos) | Total, filtros activos y acción masiva | Chips en píldora `neutral-soft` con su "quitar" (✕ con nombre accesible); la acción masiva, a la derecha |
| **Tabla** (`DataTable`) | Todas las tablas, incluidas las de extracción (TAB-04) | Sin banda gris en el encabezado: texto apagado de 14 px y borde inferior; filas con línea de 1 px, sin cebrado; cifras y encabezado alineados a la derecha (TAB-02); `hover` de fila = `muted` solo si la fila es un enlace |
| **Insignia** (`StatusBadge`, absorbe `.estado`) | Un solo estilo (TAB-03) | Etiqueta de 6 px, sin borde, fondo suave; ámbar solo para lo que pide atención y gris para "Sin cargar" (§ 9.4 de la auditoría) |
| **Tarjeta** | Solo para entidades (un sorteo, una jugada, un formulario) | Superficie + borde de 1 px, sin sombra; las secciones de un detalle, con `h2` y separador, no tarjetas anidadas |
| **Lista de datos** (`ListaDatos`, `dl`) | Resúmenes de extracción, jugada y eliminación | Rótulo apagado a la izquierda y valor a la derecha (en la misma línea en el teléfono si es corto) |
| **Confirmación** (`ConfirmDialog` / página) | Cinco composiciones → una (ACC-04) | Tarjeta de 32 rem con borde; "Cancelar" secundario a la izquierda y acción destructiva en píldora roja a la derecha |
| **Estado vacío** (`EmptyState`) | Dos tratamientos → uno (SIS-05) | Sin sombra; borde discontinuo solo para "sin coincidencias" (como hoy) |
| **Navegación global** | Indicador de página actual | Un solo indicador: fondo `muted` en píldora, sin subrayado; encabezado sobre el fondo de la página con borde inferior fino |
| **Bolilla** (`.bolilla`) | — (ya es consistente) | Sin cambios de forma; tamaño mayor (3 rem) solo en la portada de resultados y en la comparación de jugada |
| **Campo, aviso, Toast, menú ⋮, paginación** | Paginación: una sola variante (FIL-08) | Toman los tokens nuevos sin otro cambio; la sombra queda solo en el menú ⋮, el Toast y el diálogo |

---

## 10. Diferencias entre el diseño actual y el propuesto

| Elemento | Hoy | Propuesta |
|---|---|---|
| Carácter general | Gris frío de Tailwind, tarjetas con sombra en todo | Neutros cálidos (claro) / grafito (oscuro), bordes finos, menos cajas |
| Tema oscuro | Pizarra azulada; botón celeste con texto oscuro | Grafito neutro; botón azul con texto blanco, igual que en claro |
| Botones | Rectángulos de 8 px; hasta tres principales | Píldoras; uno principal por pantalla |
| Insignias | Píldoras con borde, dos estilos | Etiquetas sin borde, un estilo |
| Tablas | Encabezado con banda gris y negrita | Encabezado apagado, líneas finas, cifras alineadas |
| Títulos | Negrita 700–800 | Semibold 600 con interletraje apretado |
| Encabezado global | Blanco (`surface`) sobre fondo gris | Fondo de la página con borde inferior |
| Filtros, encabezado de página, confirmaciones | Distintos en cada pantalla | Un patrón por problema (auditoría § 6.2) |
| Identidad | Azul + naranja + bolilla + logotipo provisional | **Igual** (sin cambios de marca) |
| Funcionalidad | — | **Sin cambios**: no se agrega, quita ni mueve ninguna función |

---

## 11. Consistencia entre Django y Next.js

1. **Un solo lugar para cada valor.** Los cambios de §§ 6–8 se hacen en `ui/tokens.css` (colores, sombras, radios) y `ui/variantes.json` (píldora, insignia sin borde). Django (`{% clases %}`) y Next.js (`cva`) los leen igual, así que ambas implementaciones cambian juntas, sin tocar plantillas ni componentes por el color.
2. **Fuente de diseño.** No hay un archivo de Figma vigente (P-02), así que `ui/tokens.css` es la fuente de verdad. Si se crea el Figma, los valores aprobados se cargan primero allí (R-02).
3. **Contraste como prueba.** Cada valor nuevo se agrega a `contracts/tokens.md` y a `ui/tokens.test.ts` (que ya verifica los pares y la igualdad del bloque `prefers-color-scheme`).
4. **Tipografía, si se elige una propia (D-07):** autoalojada en `ui/` con un `@font-face` común en `ui/base.css`, **no** con `next/font`, que genera otro nombre de familia y rompería la igualdad. Precarga en los dos `layout`. Es CSS y no suma JavaScript (R-24), pero sí bytes en la primera carga: medir con `npm run lhci`.
5. **Mismo marcado.** Los componentes nuevos (`PageHeader`, `BarraResultados`, `ChipFiltro`, `ListaDatos`) nacen en Django y en React con el mismo rol y nombre accesible, para que un guion E2E sirva en ambas (`CLAUDE.md` [003]).
6. **Verificación visual.** Capturas a 360 y 1280 px en claro y oscuro de ambas implementaciones (como en la auditoría), axe sin incidencias críticas ni graves, y Storybook regenerado con los estados nuevos (SIS-02).
7. **Orden con la Etapa 3.** Un cambio de tokens afecta a las dos implementaciones a la vez y no interfiere con la conmutación por pantalla. Aun así, conviene no mezclarlo en la misma ventana de una conmutación en producción (R-28), para poder atribuir cualquier problema.

---

## 12. Decisiones que necesitan aprobación

| # | Decisión | Opciones | Recomendación |
|---|---|---|---|
| **D-01** | ¿Qué referencia corresponde a cada tema? | (a) GitBook → claro, Polar → oscuro · (b) ambas valen para los dos temas | **(a)**, supuesto de este documento |
| **D-02** | Temperatura de los neutros | (a) claro cálido + oscuro neutro (cada tema según su referencia) · (b) neutros sin tinte en ambos · (c) mantener los fríos actuales | **(a)**: es lo que piden las referencias; la continuidad entre temas la dan el azul y la bolilla |
| **D-03** | Botón principal en el tema oscuro | (a) azul `#2563eb` con texto blanco, igual que en claro · (b) mantener el celeste con texto oscuro | **(a)** |
| **D-04** | Color de acción | (a) mantener el azul de QUINI_6 · (b) adoptar el naranja de GitBook | **(a)**: identidad, AA y RN-08. El naranja sigue solo para destacar |
| **D-05** | Forma de los botones | (a) píldora · (b) mantener 8 px | **(a)**, si se aprueba junto con D-06 |
| **D-06** | Forma de las insignias | (a) etiqueta de 6 px sin borde · (b) píldora actual | **(a)**: evita que estado y acción se confundan |
| **D-07** | Tipografía (ya pendiente en `CLAUDE.md` [003] y SIS-06) | (a) la del sistema, a costo cero · (b) una grotesca abierta (licencia OFL) autoalojada, con cifras tabulares (por ejemplo, Geist o IBM Plex Sans) | **Decidir con una prueba visual** (bolillas, tabla de premios y navegación en ambas opciones), como propone la auditoría. Esta propuesta no la decide |
| **D-08** | Sombras | (a) solo bordes, con sombra únicamente en lo que flota · (b) mantener las sombras actuales | **(a)** |
| **D-09** | Encabezado global | (a) sobre el fondo de la página, con borde inferior · (b) franja blanca actual | **(a)** |
| **D-10** | Acción principal por pantalla | Conflicto RN-11 ↔ [004] AC-3.2 (auditoría, recomendación 10) | **No se resuelve acá**: la propuesta funciona con cualquiera de las dos salidas |
| **D-11** | Dónde se formaliza | (a) en la feature "Sistema de diseño y patrones de pantalla" (spec → plan → tareas), con `ui/patrones.md` y la actualización de `contracts/tokens.md` · (b) como una enmienda de [003] | **(a)**: es la feature que `CLAUDE.md` ya reserva para esto |

---

## 13. Próximos pasos (después de la aprobación; ninguno se ejecutó)

1. Confirmar las decisiones D-01 a D-11 (y, si hace falta, compartir las capturas de Mobbin para ajustar § 3).
2. Abrir la feature "Sistema de diseño y patrones de pantalla" con `/speckit-specify`, y tomar como insumo esta propuesta y la auditoría.
3. En el plan: la prueba visual de tipografía (D-07), los tokens con su contraste en `contracts/tokens.md` y `ui/tokens.test.ts`, `ui/patrones.md` con los cinco patrones y los componentes nuevos de § 9.
4. Corregir antes, sin esperar a esta feature, los defectos de la auditoría que no dependen del estilo (FOR-01, NAV-01, NAV-02, TXT-01).

---

## Anexo — Datos medidos de las referencias (30/11/2026)

**Polar** (`polar.sh`, hoja de estilos publicada):
- Tema claro: `--background: gray-50 (#f9fafb)`, `--card: #ffffff`, `--foreground: gray-900 (#101828)`, `--muted-foreground: gray-500 (#6a7282)`, `--border: gray-200 (#e5e7eb)`, `--primary: blue-600 (#155dfc)`, `--radius: .6rem`.
- Tema oscuro (`:root.dark`): `--background: polar-800 (#181818)`, `--card: polar-800`, `--popover: polar-900 (#111111)`, barra lateral `polar-950 (#090909)`, `--border: polar-700 (#212121)`, `--muted: polar-700`, `--foreground: polar-500 (#757575)`, `--card-foreground: polar-50 (#d9d9d9)`, `--primary: blue-600`.
- Tipografía: `--font-sans: "PP Neue Montreal", "Inter"`, `--font-display: "PP Neue Montreal", "InterDisplay"`, `--font-mono: "GeistMono"`; `--tracking-tight: -.025em`.
- Botón: `rounded-full h-10 px-5 text-sm font-display font-[550]`, `hover:bg-gray-200 dark:hover:bg-polar-700`, `focus-visible:ring-2 ring-offset-2`, `disabled:opacity-50`.
- Tema: según el dispositivo, con elección guardada.

**GitBook** (`gitbook.com`, HTML de Framer):
- Tokens de color: `#fafaf9`, `#ffffff`, `#efeeed`, `#dad7d2`, `#b8b2aa`, `#79716b`, `#57534d`, `#1c1917`; acento `#fe551b` / `#f25b3a` / `#dc4a2a`, fondo suave `#fff4f0` / `#fce7df`; verde `#1d7253` sobre `#e1f8ec`. (El azul `#0099ff`, el más repetido, es el color de enlace predeterminado de Framer y no forma parte del diseño.)
- Tipografía: Aeonik (378 usos), General Sans (títulos), Geist Mono; texto de 15 px; interletraje −0,02 em (47 usos) a −0,03 em.
- Radios: 999 px (píldoras) y 16 px (tarjetas). Altos de botón: 40 y 48 px.
- Tema: solo claro.

**Contraste de las referencias** (motivo de lo no adoptado): `#757575` / `#181818` = 3,85:1; blanco / `#fe551b` = 3,22:1; `#79716b` / `#fafaf9` = 4,58:1 (aprobado por muy poco).
