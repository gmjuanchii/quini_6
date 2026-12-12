# Contrato de la API v1 — agregados de la spec 004

**Plan**: [../plan.md](../plan.md) | **Research**: R-17 | **Base**: [003] [api.md](../../003-modernizacion-ui-ux/contracts/api.md) (reglas comunes, errores, idempotencia y pruebas por operación sin cambios)

**Estado**: **aprobado por el responsable el 25/11/2026** ([003] R-32, contrato primero). Todos los cambios son **compatibles** dentro de v1 (agregan operaciones o campos).

## 1. Reglas

- Todas las operaciones son nivel **A** (`@nivel("A")`), `Cache-Control: no-store`, CSRF en las mutaciones, Problem Details con claves del catálogo. Las mutaciones exitosas agregan a la sesión el mismo aviso que la vista HTML ([003] FR-043).
- Fechas y horas con `-03:00`; importes como cadena decimal; `Dato` de [002] con estado explícito (`{estado: "valor" | "no_disponible" | …, valor?}`) donde corresponde.
- ⟳ = acepta `Idempotency-Key`.

## 2. Operaciones

### Entrada

| Operación | Ruta | Respuesta |
|-----------|------|-----------|
| Inicio de Administración | `GET /admin/inicio/` | `InicioAdministracionDTO` (`opciones: [{clave, titulo, descripcion, href}]`) |

### Cargas (HU-01, HU-05)

| Operación | Ruta | Respuesta |
|-----------|------|-----------|
| Listar cargas | `GET /admin/cargas/?pagina=` | `Pagina<CargaResumen>` + `limites: {archivos: 20, bytes_archivo, bytes_lote}` |
| Subir archivos ⟳ | `POST /admin/cargas/` (`multipart/form-data`, campo `archivos` repetido) | `201` `CargaDetalle` (En revisión); `422` campo `archivos` con `carga.archivo_excedido` o `carga.lote_excedido`; `413` si el cuerpo supera el límite antes de leerlo |
| Ver una carga | `GET /admin/cargas/{id}/?archivo=&pagina=` | `CargaDetalle`; `404` si no existe, venció o es de otra sesión |
| Confirmar ⟳ | `POST /admin/cargas/{id}/confirmar/` | `202` `CargaDetalle` (En curso); repetir → `200` el mismo `CargaDetalle`; `404` `carga.revision_vencida` |

La descarga de un archivo **no** está en la API: se usa la ruta HTML `/administracion/cargas/{id}/archivos/{orden}/`, que siempre atiende Django (como el CSV de [002]).

### Permisos (HU-04)

| Operación | Ruta | Respuesta |
|-----------|------|-----------|
| Ver permisos | `GET /admin/permisos/?pagina=` | `PermisosDTO` (`administradores: [AdministradorDTO]`, `historial: Pagina<CambioPermisoDTO>`) |
| Otorgar ⟳ | `POST /admin/permisos/` `{correo}` | `201` `AdministradorDTO`; `422` campo `correo`: `permisos.no_existe` o `permisos.ya_es_admin` |
| Datos para quitar | `GET /admin/permisos/{id}/quitar/` | `AdministradorDTO`; `404` si no es administradora |
| Quitar ⟳ | `POST /admin/permisos/{id}/quitar/` | `200` `{correo, era_cuenta_actual}`; `409` `permisos.ultimo_admin`; `404` |

### Administración de sorteos (agregados compatibles a la pantalla 6 de [003])

| Operación existente | Agregado |
|---------------------|----------|
| `GET /admin/sorteos/{numero}/` (`PanelSorteo`) | En cada bloque, `origen: OrigenBloqueDTO \| null` y `comparacion: [ComparacionDatoDTO] \| null` |
| `GET …/{bloque}/publicar/` (`RevisionPublicacion`) | `origen` y `comparacion`; las advertencias incluyen "Se pierde un dato publicado: <dato>" cuando corresponde |
| `GET /admin/sorteos/{numero}/historial/` (`[CambioRegistrado]`) | `origen: {carga, archivo, version_contrato} \| null`; la acción `CARGAR_DESDE_ARCHIVO` con su texto |
| `GET /admin/sorteos/` | Sin cambios (los botones son navegación de la pantalla) |

## 3. Esquemas

| Esquema | Campos |
|---------|--------|
| `CargaResumen` | `id`, `estado` + `estado_texto`, `creada_en`, `creada_por` (correo), `archivos: [{orden, nombre, resultado, resultado_texto, motivo_texto}]` |
| `CargaDetalle` | `CargaResumen` + `vence_en` (En revisión), `avance: {procesados, total}` (En curso), `archivos: [ArchivoRevisionDTO \| ArchivoResultadoDTO]` |
| `ArchivoRevisionDTO` | `orden`, `nombre`, `tamano`, `version_contrato`, `filas`, `sorteos`, `crear`, `reemplazar`, `sin_cambios`, `no_cargar`, `legible` + `motivo_texto` (RN-15), `errores: Pagina<ErrorFilaDTO>`, `advertencias: [AvisoCargaDTO]`, `sorteos_detalle: [SorteoCargaDTO]` |
| `ArchivoResultadoDTO` | `ArchivoRevisionDTO` + `resultado`, `resultado_texto`, `descarga` (ruta HTML), `procesado_en` |
| `ErrorFilaDTO` | `fila`, `columna \| null`, `codigo`, `texto` |
| `AvisoCargaDTO` | `codigo`, `texto`, `sorteo \| null`, `fila \| null` |
| `SorteoCargaDTO` | `numero`, `resultado` (`CREAR` · `REEMPLAZAR` · `SIN_CAMBIOS` · `NO_CARGAR`), `resultado_texto`, `motivo_texto \| null` |
| `AdministradorDTO` | `id`, `correo`, `es_cuenta_actual` |
| `CambioPermisoDTO` | `fecha_hora`, `autor` (correo o `permisos.consola`), `cuenta` (correo), `accion` + `accion_texto` |
| `OrigenBloqueDTO` | `archivo` (nombre), `carga`, `descarga`, `cargado_en`, `cargado_por`, `version_contrato`, `fuente_texto`, `sorteo: {estado_texto, motivos, combina_fuentes, sin_corroborar}`, `datos: [DatoOrigenDTO]` |
| `DatoOrigenDTO` | `clave`, `rotulo`, `procedencia: [texto]`, `discrepancia \| null`, `observaciones`, `marcas: [texto]` ("Sin corroborar", "Calculado: …", "Conservado de la versión anterior"); se omite si el valor cambió a mano (R-10) |
| `ComparacionDatoDTO` | `clave`, `rotulo`, `publicado` (texto formateado o "No disponible"), `nuevo`, `cambia: bool` |
| `InicioAdministracionDTO` | `opciones: [{clave, titulo, descripcion, href}]` |

## 4. Pruebas exigidas

Las de [003] api.md § 4 para cada operación (éxito, 401, 403 con cuenta común, 404, 422 por campo, CSRF, `no-store`, idempotencia ⟳) y, además: subida con 21 archivos y con un archivo de más de 5 MB sin crear la carga; confirmar dos veces sin repetir la carga; ver una revisión desde otra sesión (`404`); quitar al último administrador (`409`) y dos quitas simultáneas (CI con PostgreSQL); el `PanelSorteo` de una versión con origen y de otra sin él. Filas nuevas en `tests/api/test_matriz_acceso_api.py`.

---

## 5. Ampliación (26/11/2026): HU-06 a HU-09

**Estado**: **aprobado por el responsable el 26/11/2026** (contrato primero, [003] R-32). Todos los cambios son **compatibles**: operaciones nuevas; `GET /admin/sorteos/` no cambia (research R-26). Reglas de § 1. Las rutas con segmento fijo se declaran antes que `/admin/sorteos/{numero}/`.

### 5.1 Operaciones

| Operación | Ruta | Respuesta | Ref. |
|-----------|------|-----------|------|
| Listado paginado y filtrado | `GET /admin/sorteos/listado/?anio=&numero_desde=&numero_hasta=&fecha_desde=&fecha_hasta=&estado=&revision=&pagina=` | `ListadoSorteosAdminDTO`; `422` por campo con `listado.*` si algún filtro es inválido (incluye `opciones` para volver a dibujar el formulario) | FR-030 a FR-033 |
| Preparar publicación ⟳ | `POST /admin/sorteos/publicaciones/` `{filtros: {…mismos campos…}}` | `201` `PublicacionLoteDTO` (`PREPARADA`); `422` por campo si un filtro es inválido | FR-034, FR-035 |
| Ver publicación | `GET /admin/sorteos/publicaciones/{id}/?pagina=` | `PublicacionLoteDTO`; `404` `lote.vencido` si venció o es de otra sesión (`PREPARADA`) | AC-8.2, AC-8.5, AC-8.10 |
| Confirmar publicación ⟳ | `POST /admin/sorteos/publicaciones/{id}/confirmar/` `{cotejo: bool, advertencias: bool}` | `202` `PublicacionLoteDTO` (`EN_CURSO`); repetir → `200` el mismo; `422` campo `cotejo`; `422` `lote.ninguno` si no queda nada que publicar; `404` `lote.vencido` | AC-8.3, AC-8.4, AC-8.9 |
| Datos para eliminar | `GET /admin/sorteos/{numero}/eliminar/` | `EliminacionSorteoDTO`; `404` | AC-9.2, AC-9.3 |
| Eliminar sorteo ⟳ | `POST /admin/sorteos/{numero}/eliminar/` `{numero_confirmado: int \| null}` | `200` `{numero, jugadas}`; `422` campo `numero_confirmado` (`eliminar.numero_no_coincide`); `409` `eliminar.en_uso`; `404` `eliminar.no_existe` | AC-9.3, AC-9.4, AC-9.7, AC-9.9 |

`GET /admin/sorteos/{numero}/` (`PanelSorteo`) suma `revision: RevisionSorteoDTO` (agregado compatible), y el historial muestra `origen.publicacion_lote` como "Publicación de sorteos filtrados" (AC-8.11).

### 5.2 Esquemas

| Esquema | Campos |
|---------|--------|
| `ListadoSorteosAdminDTO` | `filtros: FiltrosSorteosDTO`, `opciones: {anios: [int], estados: [{valor, texto}], revisiones: [{valor, texto}]}`, `pagina: Pagina<SorteoListadoDTO>` (50 por página, con `desde`, `hasta` y `total`), `lote_en_curso: LoteEnCursoDTO \| null` |
| `FiltrosSorteosDTO` | `anio`, `numero_desde`, `numero_hasta`, `fecha_desde`, `fecha_hasta` (`AAAA-MM-DD`), `estado`, `revision` (todos nulos si no se aplican; `estado` nulo = "No publicados", el valor por defecto, y `"todos"` = sin filtro de estado, D-24), `aplicados: int`, `resumen_texto` ("Filtros: año 2024 · revisión: con errores bloqueantes") |
| `SorteoListadoDTO` | `SorteoAdmin` de [003] (número, fecha, completitud, filas por modalidad) + `revision: RevisionSorteoDTO`, `acciones: ["ver", "eliminar"]` |
| `RevisionSorteoDTO` | `situacion` (`CON_ERRORES` · `PUBLICACION_INDIVIDUAL` · `CON_ADVERTENCIAS` · `LISTO` · `SIN_PENDIENTES`), `texto`, `bloques: int`, `clase` (variante de `ui/variantes.json`), `icono` |
| `LoteEnCursoDTO` | `id`, `creada_por` (correo), `avance: {procesados, total}`, `href` |

El aviso de lote terminado (AC-8.10) es un aviso de sesión `lote.terminado` con el enlace al resumen. Lo agregan `GET /admin/sorteos/listado/` y `GET …/publicaciones/{id}/` una sola vez, a quien inició el lote, y se lee con `GET /api/v1/avisos/` como los demás ([003]).
| `PublicacionLoteDTO` | `id`, `estado` + `estado_texto`, `creada_en`, `creada_por`, `vence_en` (`PREPARADA`), `filtros: FiltrosSorteosDTO`, `sin_filtros: bool`, `conteos: {sorteos, bloques, correcciones, con_advertencias, fuera, por_modalidad: [{modalidad, modalidad_texto, numeros: int, premios: int}]}` (bloques que se publican, por modalidad, en el orden de [001]; AC-8.2), `fuera: Pagina<SorteoFueraDTO>` (agrupado por sorteo), `advertencias: [AdvertenciaLoteDTO]`, `avance: {procesados, total}` (`EN_CURSO`), `resultado: {publicados, sorteos_publicados, fuera} \| null` (`TERMINADA`), `volver` (dirección del listado con los filtros) |
| `SorteoFueraDTO` | `numero`, `bloques: [{modalidad_texto, bloque_texto, motivos: [texto]}]` |
| `AdvertenciaLoteDTO` | `numero`, `modalidad_texto`, `bloque_texto`, `textos: [texto]` |
| `EliminacionSorteoDTO` | `numero`, `fecha`, `completitud_texto`, `revision: RevisionSorteoDTO`, `publicado: bool`, `versiones: int`, `jugadas: int`, `requiere_numero: bool`, `en_uso: bool` |

### 5.3 Pruebas exigidas

Las de § 4 para cada operación nueva y, además: filtros inválidos (`422` por campo) y combinados; página fuera de rango (última página); preparar sin escrituras en resultados; confirmar sin `cotejo` (`422`) y dos veces (una sola publicación); un lote de otra sesión (`404`); eliminar con número que no coincide (`422`), en uso (`409`), dos veces a la vez (CI con PostgreSQL: una `200` y otra `404`); `GET /admin/sorteos/` sigue devolviendo la lista. Filas nuevas en `tests/api/test_matriz_acceso_api.py`.

## 6. Ampliación (12/12/2026): HU-10, eliminar varios sorteos (D-25)

**Estado**: **aprobado por el responsable el 12/12/2026**. Cambios **compatibles**: operaciones nuevas, con el mismo patrón que la publicación en lote (§ 5).

| Operación | Ruta | Respuesta | Ref. |
|-----------|------|-----------|------|
| Preparar eliminación ⟳ | `POST /admin/sorteos/eliminaciones/` `{filtros: {…campos del listado…}, numeros: [int] \| null}` | `201` `EliminacionLoteDTO` (`PREPARADA`); `numeros` = los sorteos marcados, `null` = todos los filtrados; `422` por campo si un filtro es inválido, o campo `numeros` (`elim_lote.ninguno_seleccionado`) si la lista llega vacía | FR-042, FR-043 |
| Ver eliminación | `GET /admin/sorteos/eliminaciones/{id}/?pagina=` | `EliminacionLoteDTO`; `404` `lote.vencido` si venció o es de otra sesión (`PREPARADA`) | AC-10.3, AC-10.5, AC-10.6 |
| Confirmar eliminación ⟳ | `POST /admin/sorteos/eliminaciones/{id}/confirmar/` `{}` | `202` `EliminacionLoteDTO` (`EN_CURSO`); repetir → `200` la misma; `422` `elim_lote.ninguno` si ninguno se puede eliminar; `404` `lote.vencido` | AC-10.4, AC-10.7, AC-10.8 |

| Esquema | Campos |
|---------|--------|
| `EliminacionLoteDTO` | `id`, `estado` + `estado_texto`, `creada_en`, `creada_por`, `vence_en` (`PREPARADA`), `filtros: FiltrosSorteosDTO`, `seleccion: bool`, `conteos: {eliminar, fuera}`, `sorteos: Pagina<SorteoEliminacionDTO>` (50 por página; terminada, solo los que quedaron fuera, RN-25), `avance: {procesados, total}`, `resultado: {eliminados, fuera} \| null` (`TERMINADA`), `volver` (el listado con los filtros) |
| `SorteoEliminacionDTO` | `numero`, `fecha`, `se_elimina: bool`, `motivo` (vacío si se elimina) |

Pruebas exigidas: las de § 4, selección vacía (`422` campo `numeros`), ninguno eliminable (`422`), confirmar dos veces (`200`), otra sesión (`404`) y el resumen sin los sorteos eliminados (`tests/api/test_eliminaciones_api.py`). Filas nuevas en `tests/api/test_matriz_acceso_api.py`.
