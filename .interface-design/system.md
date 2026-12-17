# Sistema visual — páginas públicas de consulta (prototipo/interface-design)

Alcance: Resultados (`/resultados/`, 04/12/2026), Estadísticas (`/estadisticas/`, 08/12/2026), Ingresar
(`/ingresar/`, 09/12/2026), Crear cuenta (`/registrarse/`, 09/12/2026) y Simulación (`/simulacion/`,
15/12/2026). El resto
del sitio sigue con los tokens base de `ui/tokens.css`. Precedencia del proyecto: constitución >
CLAUDE.md > specs > `ui/patrones.md` (§ 5.1 y § 5.2 describen estas pantallas) > este archivo.

## Dirección

- **Mundo**: el extracto impreso, la boleta con su grilla 00–45, la bolilla, el casillero, el
  resaltador sobre lo propio.
- **Sensación**: papel de consulta, tranquilo y legible; nada de casino ni "números calientes"
  (RN-47: sin recomendaciones).
- **Firma**: el **resaltador** marca solo lo del usuario (el número consultado, sus números que
  salieron) y siempre igual: fondo `--resaltador` y texto `--sobre-resaltador`. En Estadísticas pinta la
  bolilla de la ficha, la columna (o fila) entera del gráfico y la fila de la tabla.

## Paleta (`ui/papel.css`)

Mismos nombres de token que `ui/tokens.css`, así los componentes comunes la toman solos. Se activa
con `<html class="pagina-resultados">` (Django) o con un contenedor `.pagina-estadisticas` que la raíz
toma con `:has()` (sirve en Django y en Next.js sin scripts).

| Token | Claro (papel y birome) | Oscuro (petróleo y mango) |
|---|---|---|
| `--q-background` | `#eef0f5` papel | `#06282e` |
| `--q-surface` (hoja) | `#ffffff` | `#0d3a41` |
| `--q-muted` | `#f4f5f9` | `#093036` |
| `--q-foreground` | `#191c2b` | `#eafaf8` |
| `--q-muted-foreground` | `#565c72` | `#a3cbca` |
| `--q-border` | `#dcdfe9` | `#1f535a` |
| `--birome` (tinta de las cifras y barras) | `#1e40af` | `#ffffff` |
| `--resaltador` | `#ffd93b` | `#ffb65c` (mango; también primario) |
| `--sobre-resaltador` | `#191c2b` | `#2f1a00` |
| `--casillero` (pista vacía) | `#e6e9f1` | `#16474e` |
| `--tinta-resaltada` (barra sobre el resaltador) | `#1e40af` | `#2f1a00` |

Contraste medido (mínimo 6,33:1): birome/resaltador 6,33 · rótulo muted/hoja 6,63 (claro), 7,04
(oscuro) · tinta/mango 9,54. En oscuro la birome es blanca: nunca va sobre el mango.

## Profundidad, espacio, radios

- **Profundidad**: solo cambio de superficie (hoja blanca o petróleo sobre el papel), sin sombras ni
  bordes de tarjeta. Separaciones internas con filetes de 1 px `--q-border`.
- **Radios**: hoja y planilla 0,875 rem · bolillas y campos 0,5 rem · casilleros del gráfico `rx=2`.
- **Espaciado** (base de 4 px): relleno de hoja 1,5 rem (0,75 rem si la hoja mide menos de 30 rem,
  con container query) · entre bloques de página 1,5 rem · filas de tabla de 2,25 rem.
- **Densidad**: los controles van en franja sobre el papel (sin tarjeta); los datos, en la hoja.

## Tipografía

- **Archivo** variable (`/static/fuentes/archivo-latin.woff2`, `swap`, precargada) para el contenido
  de estas pantallas; Atkinson sigue en la estructura común.
- Escala por peso y ancho, no solo por tamaño:
  - Título de zona/página: 2,125 rem · 750 · `font-stretch: 88%` · `-0.015em` (1,875 rem en teléfono).
  - Rótulo de grupo/modalidad: 0,9375–1,0625 rem · 750 · `font-stretch: 112%` · `+0.01em`.
  - Cifras: `tabular-nums`, 700, `font-stretch: 90%` (80 % en los rótulos del SVG).
  - Notas: 0,875 rem, `--q-muted-foreground`.

## Componentes con medidas

- **Bolilla** (Resultados `.tira > *`): 2,75 rem de alto (3 rem en hoja angosta) · 1,5625 rem / 700 ·
  fondo `--q-muted`, cifra `--birome`; la que salió: `--resaltador` / `--sobre-resaltador`.
- **Bolilla consultada** (Estadísticas `.est-bolilla`): 4 × 3,25 rem · 2 rem / 700, junto al
  porcentaje en 2,125 rem / 750 / 88 %. Ambas `aria-hidden`; la frase del catálogo es el texto accesible.
- **Campo de número** (`.est-numero`): 4,5 rem de ancho, alto de control, 1,375 rem / 700, centrado,
  tinta `--birome`, borde 1,5 px `--q-border-input`.
- **Gráfico de frecuencias** (SVG del servidor, mismo cálculo en `estadisticas/views.py :: _grafico` y
  `frequency-chart.tsx`):
  - Vertical (≥ 768 px): ranura de 10, barra de 8 dentro de su casillero de 150 de alto; los 46 rótulos
    en 8,5. Consultado: rectángulo `.marca` de la ranura completa, de `y=-4` hasta debajo del rótulo.
  - Horizontal (< 768 px): viewBox 360 · filas de 18 · rótulo centrado en x=17 · pista de x=34 a 320 ·
    frecuencia alineada a la derecha en x=352 · textos de 14. Consultado: `.marca` de la fila entera
    (0–360, alto 17).
- **Barras-enlace**: cada barra (columna o fila con su rótulo) es un `<a>` a `?…&numero=NN#frecuencias`
  con `<title>` "Consultar el NN: …"; hover y foco con el resaltador. "Consultar", Enter en el campo
  (`static/js/estadisticas.js` / `onKeyDown`) y las barras vuelven a `#frecuencias`
  (`formaction`, `scroll-margin-top: 1rem`), no al inicio. "Aplicar" sí vuelve arriba.
- **Planilla** (tabla de frecuencias): sin borde, filas de 2,25 rem con filete, número en `--birome`
  700/90 %, porcentaje en muted, fila consultada entera en resaltador, `overflow-x: auto` (texto al
  200 %), máximo 32 rem.

- **Resumen informativo** (08/12/2026, corregido el 09/12/2026; `templates/estadisticas/_premios.html` /
  `premios-periodo.tsx`): título "Resumen Informativo - ‹modalidad›" y el período "(Del … al …)" debajo.
  Destacados: premio individual más alto (con su procedencia) y **promedio** (repartido ÷ ganadores).
  Debajo, a todo el ancho, **los 6 números que más salieron** como bolillas-enlace (empate: número
  menor primero; sin los que no salieron); al pasar o enfocar, un globo con apariciones y porcentaje
  (`.est-globo`, solo CSS; el texto está siempre en el árbol accesible). Elegir una lleva a la consulta
  de ese número en la hoja de frecuencias.
  los importes mandan (1,75 rem / 750 / 88 %; el repartido en `--birome`), conteos un escalón abajo
  (1,375 rem / 700) y destacados (1,25 rem / 700 + procedencia en muted). Filetes de 1 px entre grupos;
  en hoja ancha (≥ 56 rem, `@container` del `.est-panel-premios`) es una franja de tres columnas con
  filetes verticales.
- **Tira de casilleros**: un casillero de 0,75 rem por sorteo (radio 2 px, separación 3 px), lleno de
  `--birome` si el pozo mayor tuvo ganadores y vacío (borde interior 1,5 px `--q-border-input`) si
  quedó vacante. Decorativa; al lado, "Cantidad de pozos vacantes" con solo el número.
- **Gráfico de evolución** (`estadisticas/graficos.py` y `evolucion-chart.tsx`): líneas en SVG del
  servidor, eje desde cero con pasos 1/2/2,5/5 × 10ⁿ en millones, rótulos sobre las guías (sin margen
  izquierdo), la guía del cero sin rótulo. Ancho 720 × 260 (texto 12) desde 768 px; angosto 360 × 240
  (texto 14). Una sola serie: trazo 2,25 y área al 8 %; todas: trazo 1,5 y la consultada 3, dibujada
  última. Círculos en cada punto con ≤ 40 puntos; si no, en los **picos** (punto mayor que el anterior
  y no menor que el siguiente) y en el último, con su pie propio. Al pasar por una línea o por su fila, las
  demás bajan al 25 % (`:has`, sin scripts).
- **"Mostrar"** (alternar con enlaces): botones de 2,5 rem, borde interior 1 px; el actual relleno de
  `--q-foreground` con texto `--q-surface`.
- **Lista de series**: trazo de muestra, nombre (750 / 112 %), "De … a …" en muted y la tendencia con
  ▲/▼ decorativos (`content: "▲ " / ""`). La fila de la modalidad consultada lleva el resaltador
  cuando se muestran todas (la firma).

## Ingresar: la boleta con talón (09/12/2026, `ui/cuenta.css`)

- **Activación**: contenedor `.pagina-cuenta` (la raíz toma la paleta con `:has()`, como Estadísticas);
  Archivo precargada. Clases `.ingreso*` (`.boleta` ya es la grilla de jugadas de `ui/resultados.css`).
- **Talón**: `--talon` `#1e40af` (claro, la birome) / `#124a52` (oscuro); texto `--sobre-talon`
  (blanco 8,72:1 · `#eafaf8` 9,18:1) y bajada `--sobre-talon-suave` (`#d6defa` 6,52:1 · `#a3cbca`
  5,62:1). Título 2,75 rem (2,125 en angosto) · 750 · 88 % · `-0.015em`.
- **Grilla del talón**: 46 casilleros cuadrados (radio 2 px) de `--casillero-talon` (blanco al 16 % /
  10 %), 6 con `--resaltador`. 10 columnas y separación de 5 px al lado del formulario; 23 columnas y
  3 px en angosto. Decorativa (`aria-hidden`), sin números (RN-47).
- **Corte**: perforación de puntos de 4,5 px cada 12 px y dos muescas de 0,75 rem de radio, del color
  del papel, en el borde de la hoja (horizontal en angosto, vertical desde 50 rem). Sin sombras.
- **Medidas**: boleta de 52 rem (talón 20 + hoja 32, formulario de 28 rem) desde 50 rem de contenedor;
  si no, una columna de hasta 32 rem. Relleno 2,25/2 rem (1,75/1,25 en angosto); radio 0,875 rem.
- **"Mostrar" dentro del campo**: misma celda de la rejilla que el campo (sin posicionamiento),
  alto del control menos el borde, filete izquierdo `--q-border`, texto muted 0,875 rem; el campo
  reserva 7,5 rem a la derecha solo con scripts. Clase de enganche `.campo-contrasena__fila`.
- **Alternativa**: dentro de la hoja, alineada a la izquierda, tras un filete de 1 px.

## Crear cuenta: completar la boleta (09/12/2026, `ui/cuenta.css`)

- **Composición**: la misma boleta de Ingresar (`.ingreso.ingreso--registro`); la hoja suma "Repetir
  contraseña" debajo de "Contraseña" y, debajo de las dos, la lista de requisitos (rojo de lo que
  falta: `form:has([data-campo="password"].campo--error)`, porque la lista ya no está dentro del campo).
- **Firma**: 6 casilleros de la grilla del talón (mismos lugares que los marcados de Ingresar) son
  **huecos** (`[data-hueco]`: borde interior 1,5 px `--hueco-talon`, sin relleno). El hueco k se llena
  con `--resaltador` (y `scale(1.08)`) cuando se cumplen k de los 6: 5 requisitos + la coincidencia.
  Solo CSS: `:has(.requisito:nth-child(k of [data-cumple]))` y `:has([data-coincide])`, sin scripts
  propios ni acoplar el talón al formulario.
- **Lista de requisitos** (`.requisitos`): bloque tonal `--q-muted`, radio 0,5 rem, relleno
  0,75/0,875 rem, sin borde; título 0,8125 rem / 600 muted; ítems 0,875 rem en una columna, dos desde
  20 rem de contenedor (el símbolo, a todo el ancho). Casillero de 1 rem, radio 3 px, borde interior
  1,5 px `--q-border-input`; cumplido: relleno `--q-success-icon` con tilde `--sobre-exito` y texto
  `--q-success-text` / 500. Con el campo en error (`.campo--error`), lo que falta: borde y cruz
  `--q-danger-icon`, texto `--q-danger-text`. El verde y el rojo son estado, no acento.
- **Coincidencia** (`.coincidencia`): el mismo casillero con tilde, vacío (sin alto) hasta coincidir.
- **Movimiento**: 160 ms `cubic-bezier(0.23, 1, 0.32, 1)` en color, sombra y `transform`; nada con
  `prefers-reduced-motion`.

## Simulación: la boleta marcada (15/12/2026, `ui/simulacion.css`)

- **Activación**: contenedor `.pagina-simulacion` (la raíz toma la paleta con `:has()`); Archivo
  precargada; ancho máximo 64 rem. Clases `.sim-*`; el marcado sigue los componentes comunes
  (`encabezado-pagina`, `seccion-detalle`, `lista-datos`, `apilable`) y solo los viste.
- **Firma**: los 6 campos son **casilleros** de 3,5 × 3,25 rem (3 rem de alto en teléfono), en una
  fila también a 360 px, cifra 1,5 rem / 700 / 90 % en `--birome`, borde 1,5 px `--q-border-input`.
  Al escribir, el casillero se pinta con `--resaltador` / `--sobre-resaltador`
  (`:not(:placeholder-shown)`, con `placeholder=" "`; 160 ms, nada con `prefers-reduced-motion`).
  Con error manda el rojo (borde 2 px, sin resaltador). Rótulos "Número k" solo para lectores.
- **Boleta**: hoja con relleno 1,5 rem (1,25/1 en teléfono); combinación y período lado a lado
  desde 50 rem de hoja (`@container`), con filete vertical; fechas en dos columnas desde 34 rem;
  "Simular" al pie tras un filete, a la derecha (a todo el ancho en teléfono).
- **Resumen**: hoja; la combinación en bolillas-casillero resaltadas (2,75 rem; 2,5 rem en la fila
  ancha) y, debajo, período · sorteos · premios; desde 56 rem de hoja, todo en una fila con filete
  tras la combinación. La cifra que manda es **Premios** (2,25 rem / 750 / 88 % `--birome`); sorteos
  1,375 rem / 700; las modalidades como fichas `--q-muted` de 0,8125 rem / 600.
- **Premios**: hoja con la planilla (margen −0,75 rem para alinear el texto con el rótulo); en
  teléfono la sección deja de ser hoja y cada premio es una tarjeta-hoja sin borde. Aciertos: tira
  decorativa de 6 casilleros de 0,625 rem (k con `--resaltador`, el resto vacío con borde interior
  1,5 px) junto al texto "k aciertos".

## Tintas de modalidad (única excepción a "un solo color con significado")

Solo en las líneas del gráfico de evolución y su lista (`ui/papel.css`), y siempre con el nombre al
lado; REVANCHA (cortado 7-4) y POZO EXTRA (punteado 2-4) no dependen solo del color.

| Token | Claro | Oscuro |
|---|---|---|
| `--tinta-primer-sorteo` | `#1e40af` (birome) | `#ffffff` |
| `--tinta-la-segunda` | `#047857` | `#6ee7b7` |
| `--tinta-revancha` | `#b91c1c` | `#fca5a5` |
| `--tinta-siempre-sale` | `#7e22ce` | `#d8b4fe` |
| `--tinta-premio-extra` | `#4b5563` (lápiz) | `#7dd3fc` |

## Composición

- Estadísticas: título + aviso compacto → franja "Período" → premios del período y evolución (dos
  hojas a todo el ancho) → mesa: hoja (resumen, ficha, gráfico) y
  planilla. Desde 72 rem: `minmax(0,1fr) 22rem` y la hoja `sticky` (`top`: encabezado fijo + 1rem) solo si la
  ventana mide al menos 48 rem de alto.
- Resultados: dos zonas (hoja del último sorteo | anteriores, `min(19rem, 36%)`); por debajo de 72 rem,
  una sola zona por vez con un selector sin scripts.

## Reglas

- Un solo uso de color con significado por pantalla: el resaltador. El azul de la birome es tinta, no
  acento.
- Las utilidades de Tailwind (variantes de `ui/variantes.json`) le ganan a `@layer components`. Para
  anular una variante dentro de estas pantallas, se usa una regla fuera de capa y comentada (p. ej.
  el estado vacío dentro de la hoja).
- Mismo marcado en Django y en Next.js; comprobar que el alto de página coincida en las capturas.
- Verificar siempre: 360 y 1280 px, claro y oscuro, con datos, sin datos y con error; texto al 200 %
  sin desplazamiento horizontal; axe sin incidencias; contraste de los pares del SVG (axe no los mide).
