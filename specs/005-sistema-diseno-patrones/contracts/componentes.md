# Contrato de componentes — enmienda de [003] para la spec 005

**Plan**: [../plan.md](../plan.md) | **Base**: [003] [componentes.md](../../003-modernizacion-ui-ux/contracts/componentes.md) (reglas, versión sin scripts y lo que no se nombra aquí, sin cambios) | **Patrones**: [patrones.md](../../../ui/patrones.md) | **Research**: R-06, R-07, R-10 a R-15, R-22

Reglas que se mantienen de [003]: cada componente existe en Django (`templates/ui/`) y en React (`frontend/src/components/`) con **el mismo marcado, rol y nombre accesible**; las clases salen de `ui/variantes.json`; los guiones E2E los encuentran por rol y nombre. Reglas nuevas de 005:

- Todo componente nuevo o consolidado es **componente de servidor** (sin `"use client"`) y no agrega JavaScript al navegador (R-24 de [003], NFR-005). Excepciones de cliente: `ConfirmDialog`, que ya era de cliente y recibe `Confirmacion` ya dibujada como `children`, sin importarla (CHK027), `AvisoCambios` (AC-4.7) e `IndicadorNavegacion` (AC-2.8), que necesitan escuchar eventos del navegador y comparten un único escucha de clics (`lib/navegacion-cliente.ts`, R-23). Los tres dentro del presupuesto de [003] R-24 (SC-009).
- Cada uno tiene historia de Storybook **por estado** (incluidos los de [004] que faltaban, UX-SIS-02; "deshabilitado" donde el componente lo admite) y, si cambia con el ancho, también con la vista de 360 px; se regenera `frontend/storybook-static/` al cerrar la Etapa 2.
- `msgCantidad()` solo elige entre `‹clave›` y `‹clave›_uno` para una cantidad que ya llegó de la API; ninguna regla de negocio (resumen, conteos, estados) se calcula en Next.js (R-03, R-04).
- La galería de componentes (AC-2.2) es Storybook con el tema claro y el oscuro (decorador de tema existente).

## 1. Componentes nuevos

| Componente | Django | React | Props | Estados | Accesibilidad | Requisitos |
|------------|--------|-------|-------|---------|---------------|------------|
| `PageHeader` | `ui/_encabezado_pagina.html` | `components/page-header.tsx` | `niveles` (lista `{texto, href}`; el último es el título), `insignia?`, `datos?` (`ListaDatos` en línea), `acciones?` (botones) | con y sin ruta, con y sin insignia, con 0–3 acciones, título largo a 360 px | Ruta en `<nav aria-label="Ruta de navegación">` con `aria-current="page"` en el último nivel; "Volver" = penúltimo nivel ("← ‹texto›"); `h1` con `text-wrap: balance` | RN-08, AC-6.1, AC-8.1, FR-021 |
| `BarraResultados` | `ui/_barra_resultados.html` | `components/barra-resultados.tsx` | `rango` (`desde`, `hasta`, `total`), `aplicados` (`FiltroAplicado[]`), `quitar_todos?` (href), `accion?` (botón de acción masiva) | sin filtros, con 1 y con 7 filtros (pasan de línea a 360 px), con y sin acción | Total en `role="status"`; lista de filtros como `<ul>` con nombre "Filtros aplicados" | RN-04, AC-5.3, AC-5.4 |
| `FiltroAplicado` | `ui/_filtro_aplicado.html` | `components/filtro-aplicado.tsx` | `texto`, `quitar` (href) | reposo, cursor, foco | Píldora con borde `border-input` (aspecto de `secundario` pequeño, 44 px de alto por debajo de 768 px); `<a>` con el texto visible "‹texto›" seguido del icono `x` con `aria-hidden`; nombre accesible "‹texto›, quitar filtro" (empieza con el texto visible, FR-007) | RN-04 |
| `ListaDatos` | `ui/_lista_datos.html` | `components/lista-datos.tsx` | `datos` (`{rotulo, valor}`), `en_linea?` | apilada, en línea, valor largo (contenido de usuario) | `<dl>`; rótulo 14 px `muted-foreground`; a 360 px rótulo y valor en la misma línea si el valor es corto | RN-08, AC-6.1, AC-6.4 |
| `Confirmacion` | `ui/_confirmacion.html` | `components/confirmacion.tsx` | `titulo`, `datos`, `consecuencias` (`{variante, texto}`), `campo_confirmacion?`, `accion` (`{texto, variante, icono}`), `cancelar` (href) | reposo, error en el campo, trabajando | El título es `h1` en la página y título del diálogo en `ConfirmDialog`; "Cancelar" con foco inicial (`autofocus` solo aquí, como en [003]); a 360 px acción arriba y "Cancelar" debajo, a todo el ancho, con "Cancelar" primero en el DOM | RN-09, HU-03 |
| `SeccionDetalle` | `ui/_seccion.html` | `components/seccion-detalle.tsx` | `titulo`, `nivel` (2 o 3), `acciones?` | con y sin acciones | `<section aria-labelledby>`; separador de 1 px; sin caja (RN-07) | RN-07, AC-6.3 |
| `Cargando` | — (Django envía la página completa) | `components/cargando.tsx`, que solo dibuja `IndicadorNavegacion` (nunca un `loading.tsx`, R-23) | — | reposo, con menos movimiento | `role="status"`; icono `loader-circle` decorativo que gira solo con `motion-safe`; texto `gral.cargando` ("Cargando…"); sin esqueletos | AC-2.8, FR-029, patrones § 3.6 |
| `AvisoCambios` (cliente) | Script de mejora en los formularios de la lista | `components/aviso-cambios.tsx` | `mensaje` (clave del catálogo) | sin cambios, con cambios, enviando | Con cambios: `beforeunload` en las dos interfaces; en Next.js, además, confirmación nativa antes de seguir un enlace interno (decide antes que `IndicadorNavegacion`, en el escucha compartido). Enviar o "Cancelar" no avisan. Sin scripts no existe | AC-4.7, FR-028 |
| `IndicadorNavegacion` (cliente) | — (toda navegación de Django es completa) | `components/indicador-navegacion.tsx`, en el área de contenido de `app/layout.tsx` | — | inactivo (no dibuja nada), navegando | Durante una navegación del cliente pendiente dibuja `Cargando`; se oculta al cambiar la dirección. No envuelve el contenido en `Suspense`: la carga inicial llega completa. Sin scripts no existe | AC-2.8, FR-029, R-23 |

El nombre accesible de `FiltroAplicado` sale de la clave `filtro.quitar_nombre` ([mensajes.md](mensajes.md) § 4). La propuesta y la auditoría usaban "Quitar filtro: Año: 2026"; el responsable aprobó invertir el orden (30/11/2026) para que el nombre empiece con el texto visible (FR-007, WCAG 2.5.3), igual que el caso del logotipo (AC-1.9).

## 2. Componentes consolidados o ajustados

| Componente | Cambio | Requisitos |
|------------|--------|------------|
| `Button` | Píldora (`rounded-full`); `sm` = `min-h-control md:min-h-9` (44 px por debajo de 768 px); atributo `data-variante` en las dos interfaces (prueba de RN-01, R-12); variante `secundario` también aplicable a `<summary>` (sin triángulo, 44 px) | AC-1.8, AC-4.2, AC-9.3, RN-01 |
| `StatusBadge` | Único estilo: radio 6 px, sin borde, elemento atómico (`inline-flex`, `max-width: 100%`, sin `nowrap`: dos líneas dentro de la insignia solo si no entra sola), icono + texto; absorbe `.estado` (alias durante la Etapa 3, retirado al cerrarla) e `InsigniaRevision` (pasa a ser `StatusBadge` con las variantes `revision-*`); correspondencia de § 4.5 de [patrones.md](../../../ui/patrones.md) | RN-05, AC-6.6, AC-9.3 |
| `Filtros` (antes `FiltrosSorteos`) | Generalizado: `grupos` (`{leyenda, campos}`), rangos en la misma fila desde 768 px, "Aplicar filtros" secundario al pie (a todo el ancho a 360 px), `<details>` con "Filtros (n)" plegado solo en el teléfono (R-06), `open` si hay error; usado por Administrar sorteos y Extracción histórica. Se retira el envío automático de `filtro-estado.tsx` y de `_pantalla.html` | RN-03, AC-5.2, AC-5.7, AC-5.9 |
| `Pagination` | Una sola variante numerada (R-07); se retira el parámetro `numeros`; parámetro `ancla?`; a 360 px solo la primera, la actual y la última; "…" con `aria-hidden` y sin enlace; flechas como iconos decorativos; enlaces de 44 × 44 px | RN-10, AC-5.8, AC-10.1 |
| `ConfirmDialog` | Envuelve `Confirmacion` (mismo contenido que la página), que la página dibuja en el servidor y le pasa como `children`: `Confirmacion` no se importa desde el componente de cliente; solo eliminar extracción y quitar permiso. Escape cierra, el foco vuelve al botón que lo abrió y el desplazamiento queda contenido en el diálogo (`overscroll-behavior: contain`) | AC-3.5, FR-012 |
| `EmptyState` | Prop `nivel` (2 o 3); sin sombra; borde discontinuo solo en `sin_resultados`; iconos de § 3.4 de [patrones.md](../../../ui/patrones.md) | AC-6.9, UX-SIS-05 |
| `DataTable` | `tipo` por columna (`texto`, `numero`, `fecha`, `cifra`, `estado`, `acciones`; § 4.4 de patrones): `cifra` alinea a la derecha dato **y** encabezado; `.cifras` vuelve a significar solo `tabular-nums`; encabezado sin banda (HU-09); a 360 px rótulo y valor en la misma línea para datos cortos; se retira "Ver detalle →" (el primer dato es el enlace) | RN-06, AC-1.10, AC-5.6, AC-5.9, AC-9.6 |
| `ActionMenu` (⋮) | Solo acciones que no son "ver"; sin ⋮ si no queda ninguna; "Ver sorteo" con `eye` se retira | AC-5.6 |
| `SelectorArchivos` | `<label>` con área de borde punteado `border-input`; `::file-selector-button` con el aspecto de `secundario` (CSS en `ui/dominio.css`); textos "5 MB por archivo" y "50 MB por lote" | AC-4.3, AC-8.5 |
| `FrequencyChart` | Dos orientaciones generadas en el servidor (vertical desde 768 px, horizontal por debajo, rótulos ≥ 12 px); un solo `role="img"` visible | AC-7.5, R-15 |
| `TarjetaOpcion` | Prop `estado` (`DatoEstado`, [data-model.md](../data-model.md) § 2): texto `muted-foreground`, cantidades > 0 como enlaces con nombre accesible propio | AC-11.1 a AC-11.5 |
| `RutaNavegacion` + `BackLink` | Los dibuja `PageHeader` desde la misma lista de niveles; ruta en una línea a 360 px (R-21); enlaces de la ruta de al menos 24 px de alto (excepción de FR-006); la flecha de "Volver" es un icono con `aria-hidden`. Siguen existiendo como componentes para las pantallas que no usan `PageHeader` completo (ninguna al cerrar la Etapa 3) | AC-1.3, AC-8.1, AC-8.3 |
| `NavBar` | Horizontal desde 1024 px, "Menú" por debajo; `white-space: nowrap`; indicador único de sección actual (píldora de fondo `muted` con borde `border-input`, ≥ 3:1); encabezado sobre el fondo con borde inferior, no fijo (HU-09); isotipo con `aria-hidden`; `translate="no"` en el logotipo | AC-1.2, AC-1.9, AC-9.5 |
| `Field` | Error con `circle-x` también en los formularios de motivo del panel | AC-4.2 |
| Bolilla (`.bolilla`) | Modificador `.bolilla--grande` (3 rem) solo en Últimos resultados y comparación de jugada | AC-9.8 |

## 3. Iconos (enmienda de [003] § 2)

| Uso | Icono | Cambio |
|-----|-------|--------|
| Quitar un filtro aplicado | `x` | **Uso ampliado** (hoy solo "Cerrar aviso" y menú móvil) |
| Estado vacío de cargas | `upload` | **Nuevo** |
| Estado vacío de permisos | `users` | **Nuevo** |
| Sin cargar, Sin pendientes, Sin premio, sin modalidades, historial vacío | `circle-dashed` | **Uso ampliado** |
| Ver sorteo en el ⋮ | `eye` | **Se retira** de ese uso (queda solo para "Mostrar contraseña") |

Los iconos nuevos se agregan con `npm run iconos` (Lucide, ya incluido).

## 4. Reglas de composición (enmienda de [003] § 3)

- Se reemplaza "Un solo botón principal por pantalla; en móvil, los botones principales ocupan el ancho" por **RN-01 de 005** (como mucho uno; uno por bloque en el panel; el del encabezado global fuera de la regla).
- Se agrega: tarjetas solo para entidades (RN-07); sombra solo en menú ⋮, Toast y diálogo (RN-11).
- "Textos largos: `truncate` + texto completo accesible" se mantiene para el correo del menú de cuenta; el resto del contenido de usuario pasa de línea (`.contenido-usuario`, R-13).

## 5. Versión sin scripts (enmienda de [003] § 4)

| Componente | Sin scripts |
|------------|-------------|
| `Filtros` | `<details>` nativo; "Aplicar filtros" envía el formulario GET |
| `FiltroAplicado`, `Pagination` | Enlaces comunes |
| `Confirmacion` | Página aparte (las cinco) |
| `PageHeader`, `BarraResultados`, `ListaDatos`, `SeccionDetalle`, `TarjetaOpcion` | Sin interacción propia |
| `AvisoCambios` | No existe: el formulario funciona igual, sin aviso |
| `Cargando`, `IndicadorNavegacion` | No existen: la página llega completa, sin transmisión por partes (FR-029) |
