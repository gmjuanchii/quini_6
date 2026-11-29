# Contrato de componentes y pantallas

**Plan**: [../plan.md](../plan.md) | **Research**: R-11, R-16, R-17 | **Base**: [003] [componentes.md](../../003-modernizacion-ui-ux/contracts/componentes.md)

Cada componente existe en Django (`templates/ui/`) y en React (`frontend/src/components/`) con el **mismo marcado, rol y nombre accesible**, variantes solo de `ui/variantes.json` y tokens semánticos, y solo con iconos de la lista de [003] componentes.md § 2, siempre con texto. Ningún componente nuevo usa Radix ni bibliotecas nuevas.

## 1. Componentes nuevos

| Componente | Marcado y comportamiento | Teclado y lector | Ref. |
|------------|--------------------------|------------------|------|
| **`RutaNavegacion`** | `<nav aria-label="Ruta de navegación"><ol>` con un `<li>` por nivel; los anteriores son enlaces, el último es texto con `aria-current="page"`; separador `›` con `aria-hidden="true"`. Se parte en varias líneas a 360 px, sin desplazamiento horizontal | Enlaces en orden de tabulación; el lector anuncia "Ruta de navegación, lista, N elementos" y la página actual | FR-005, AC-3.5 |
| **`TarjetaOpcion`** | `<a class="tarjeta-opcion">` con `<h2>` (título) y `<p>` (descripción); toda la tarjeta es el enlace; dos tarjetas en rejilla de igual tamaño (una columna a 360 px) | Un solo destino de tabulación por tarjeta; nombre accesible = título; descripción con `aria-describedby` | FR-001, AC-3.1 |
| **`SelectorArchivos`** | `<input type="file" name="archivos" multiple accept=".csv,text/csv">` con su `<label>` y ayuda (`Field` de [003]). Con scripts: lista "Archivos elegidos" con el nombre y el tamaño de cada uno, en una región `aria-live="polite"`, y la validación previa de límites con los textos de `carga.archivo_excedido` / `carga.lote_excedido`. Sin scripts: el control nativo | El control nativo; los errores se asocian con `aria-describedby` y el foco vuelve al campo | FR-006, AC-1.1, AC-1.11, AC-1.13 |
| **`ResumenArchivo`** | Una tarjeta por archivo: nombre, `StatusBadge` del resultado (Cargado → éxito, Cargado con advertencias → advertencia, No se pudo cargar → error; En revisión → neutro), versión del contrato, filas, sorteos y los cuatro conteos en una lista de definición; debajo, "Errores por fila" en `DataTable` paginada (25 por página, `?archivo=&pagina=`, apilada en tarjetas a 360 px) y "Advertencias" en lista; en el resumen final, el resultado por sorteo y el enlace "Descargar <nombre>" | Encabezados `<h3>` por archivo para navegar por títulos; tablas con `<caption>` | AC-1.2, AC-1.3, AC-5.4, NFR-002 |
| **`PanelOrigen`** | `<details>` "Origen" (abierto en la página de publicación) con archivo y descarga, versión del contrato, cargado el / por, fuente registrada, estado del sorteo en el archivo y una tabla por dato: rótulo, procedencia, discrepancias, observaciones y marcas ("Sin corroborar", "Calculado: …", "Conservado de la versión anterior") como texto junto al dato | `<summary>` operable con teclado; marcas como texto, nunca solo color | FR-018, AC-2.2, AC-5.3 |
| **`ComparacionValores`** | Tabla "Dato · Publicado vigente · Nuevo"; las filas que cambian llevan el texto "Cambia" (insignia de advertencia) además del fondo destacado | `<caption>`; la insignia es texto | FR-019, AC-2.3 |

## 2. Componentes de [003] que se reutilizan

`StatusBadge` (estados de la carga y de cada archivo), `ProgressPanel` (avance por archivo, sondeo de 3 s), `ActionMenu` (⋮ "Quitar permiso" en la lista de administradores), página de confirmación + `ConfirmDialog` (quitar permiso), `DataTable`, `Pagination`, `EmptyState` (sin cargas, sin historial de permisos), `Callout` ("Todavía no se guardó nada", "Se pierde un dato publicado"), `Field`, `BotonEnviar` (estados "Revisando…", "Cargando…", "Otorgando…", "Quitando…"), `BackLink`, avisos (Toast con scripts).

## 3. Pantallas

| Pantalla | Contenido, en orden | Ref. |
|----------|---------------------|------|
| **Administración** | `RutaNavegacion` · `<h1>` "Administración" · dos `TarjetaOpcion` | AC-3.1 |
| **Administrar sorteos** | `RutaNavegacion` · `<h1>` "Administrar sorteos" · botones "Extraer sorteo" y "Cargar sorteo" (misma variante, mismo tamaño, uno junto al otro; apilados y a todo el ancho a 360 px) · listado de [001] | AC-3.2 |
| **Cargar sorteo** | `RutaNavegacion` · `<h1>` · formulario (`SelectorArchivos`, `BotonEnviar` "Revisar archivos") · "Cargar a mano" (enlace a la carga manual con su descripción) · "Cargas anteriores" (`DataTable`: fecha y hora, administrador, archivos con su resultado; enlace al resumen) o `EmptyState` | AC-1.1, AC-1.12, AC-5.4 |
| **Carga — revisión previa** | `RutaNavegacion` · `<h1>` "Carga del …" · `Callout` "Todavía no se guardó nada…" · un `ResumenArchivo` por archivo, en el orden de procesamiento · `BotonEnviar` "Cargar archivos" | AC-1.2 |
| **Carga — en curso** | `ProgressPanel` "N de M archivos procesados" y el resultado de cada archivo ya procesado | FR-017 |
| **Carga — resumen final** | Un `ResumenArchivo` por archivo con su resultado, sus sorteos y la descarga | AC-1.3, AC-1.4 |
| **Panel del sorteo y Publicar** ([001]) | Se suman `PanelOrigen` y `ComparacionValores` en cada bloque con origen; en Publicar, la advertencia "Se pierde un dato publicado: <dato>" en la lista de advertencias a confirmar | AC-2.2 a AC-2.5 |
| **Administrar permisos** | `RutaNavegacion` · `<h1>` · "Cuentas con permiso de administrador" (`DataTable`: correo, "Cuenta actual", ⋮ "Quitar permiso") · formulario "Otorgar permiso" (`Field` correo + `BotonEnviar`) · "Historial de permisos" (`DataTable` paginada) | AC-4.1, AC-4.7 |
| **Quitar permiso** | `RutaNavegacion` · pregunta con el correo · ayuda · "Quitar permiso" (peligro) y "Cancelar" (vuelve a Administrar permisos) | AC-4.4 |

Las listas y resúmenes se ven en tarjetas a 360 px sin desplazamiento horizontal (NFR-002); contraste AA en ambos temas; sin scripts todo funciona y la página se recarga entre la revisión y el resumen (NFR-003).

---

## 4. Ampliación (26/11/2026): HU-06 a HU-09

### 4.1 Componentes nuevos

| Componente | Marcado y comportamiento | Teclado y lector | Ref. |
|------------|--------------------------|------------------|------|
| **`FiltrosSorteos`** | `<details class="filtros">` (abierto si hay filtros aplicados o errores) con `<summary>` "Filtros" + "({n} aplicados)"; dentro, `<form method="get" role="search" aria-label="Filtrar sorteos">` con `Field` de [003]: "Año" (`<select>`, "Todos" + años con sorteos), "Número desde" / "Número hasta" (`inputmode="numeric"`), "Fecha desde" / "Fecha hasta" (`DateField`, sin `showPicker()` al hacer clic, CLAUDE.md D-27), "Estado" y "Revisión" (`<select>`); botones "Aplicar filtros" (principal) y "Quitar filtros" (enlace al listado sin parámetros). Debajo del formulario, el resumen de filtros aplicados. En pantallas anchas, los campos en rejilla; a 360 px, en una columna | `<summary>` operable con teclado; errores junto al campo con `aria-describedby` y `aria-invalid`; el foco va al primer campo con error | FR-031, FR-032, AC-6.2 a AC-6.9, AC-6.11 |
| **`InsigniaRevision`** | `StatusBadge` de [003] con el icono y el texto de la situación (RN-22) y, si corresponde, ": {n} bloques"; variantes `revision-error`, `revision-individual`, `revision-advertencia`, `revision-listo`, `revision-sin-pendientes` en `ui/variantes.json` (tokens semánticos existentes; nunca solo color) | El texto completo es el nombre accesible; el icono es `aria-hidden` | FR-033, AC-7.1 a AC-7.4 |
| **`ResumenLote`** | Lista de definición con los conteos (sorteos, bloques, correcciones, con advertencias, quedan fuera); tabla "Modalidad · Números · Premios" con `<caption>` y la cantidad de bloques que se publican por modalidad (AC-8.2), apilada en tarjetas a 360 px; `Callout` de advertencia "No hay filtros aplicados…" (RN-23 g); sección "Quedan fuera" agrupada por sorteo (`<h3>` "Sorteo N.º {n}" + lista de bloques con sus motivos, paginada de a 50 sorteos); sección "Advertencias" igual; en `TERMINADA`, "Publicados" y "Quedaron fuera" con sus motivos | Encabezados para navegar por títulos; listas reales (`<ul>`) | AC-8.2, AC-8.3, AC-8.5, AC-8.8 |

### 4.2 Componentes de [003] y de 004 que se reutilizan

`Pagination` (enlaces con los filtros conservados, página actual con `aria-current="page"`, "Anterior"/"Siguiente"), `ActionMenu` (⋮ por fila: "Ver sorteo", "Eliminar sorteo", con `<details class="menu-acciones">`), `ProgressPanel` (avance del lote, en la página del lote y en el aviso del listado), `Callout` (lote en curso; "Esta acción no se puede deshacer"; sorteo publicado), `EmptyState` (sin coincidencias, con la acción "Quitar filtros"), `Field` (casillas de confirmación y número del sorteo), `BotonEnviar` ("Preparando…", "Publicando…", "Eliminando…"; variante peligro para eliminar), `RutaNavegacion`, `BackLink` (con `volver`).

### 4.3 Pantallas

| Pantalla | Contenido, en orden | Ref. |
|----------|---------------------|------|
| **Administrar sorteos** (cambia) | `RutaNavegacion` · `<h1>` · botones "Extraer sorteo" y "Cargar sorteo" · `Callout` del lote en curso (si hay) · `FiltrosSorteos` · "Sorteos {desde} a {hasta} de {total}" (`role="status"`, para que el lector lo anuncie) · botón "Publicar sorteos filtrados" (formulario POST con los filtros) · tabla (Sorteo · Fecha del sorteo · Estado · **Revisión** · Modalidad · ⋮), apilada en tarjetas a 360 px · `Pagination` · o `EmptyState` "Ningún sorteo coincide con los filtros." | AC-6.1 a AC-6.11, AC-7.1, AC-8.1 |
| **Publicar sorteos filtrados** (confirmación) | `RutaNavegacion` · `<h1>` "Publicar sorteos filtrados" · `Callout` "Todavía no se publicó nada." · resumen de filtros · `ResumenLote` · casilla "Confirmo que cotejé la información con la fuente" · casilla "Confirmo las advertencias listadas" (solo si hay advertencias), con la ayuda "Sin confirmar las advertencias se publican {n} bloques" · `BotonEnviar` "Publicar {n} bloques" · "Cancelar" (vuelve al listado con los filtros). Sin bloques para publicar: el texto de AC-8.8 y sin botón | AC-8.2 a AC-8.4, AC-8.8 |
| **Publicación en curso / terminada** | `ProgressPanel` "{procesados} de {total} bloques" · al terminar, `ResumenLote` con lo publicado y lo que quedó fuera · "Volver a sorteos" con los filtros | AC-8.5, AC-8.10 |
| **Eliminar sorteo** | `RutaNavegacion` · `<h1>` "¿Eliminar el sorteo N.º {n}?" · fecha, estado e `InsigniaRevision` · lista "Se elimina": versiones e historial, "{n} jugadas de usuarios" · `Callout` peligro "Esta acción no se puede deshacer." y, si está publicado, el texto de AC-9.3 · si corresponde, `Field` "Escriba el número del sorteo para confirmar" · `BotonEnviar` (peligro) "Eliminar sorteo" · "Cancelar" (vuelve a `volver`) | AC-9.2, AC-9.3 |
