# Contrato de rutas

**Plan**: [../plan.md](../plan.md) | **Research**: R-06, R-07, R-14, R-16, R-18 | **Base**: [001] [rutas.md](../../001-quini6-mvp/contracts/rutas.md), [003] [rutas.md](../../003-modernizacion-ui-ux/contracts/rutas.md)

Todas las rutas de esta spec son de nivel **Admin**: exigen sesión y `es_administrador` en cada GET y POST (Const. IV, FR-028), responden `Cache-Control: no-store` (NFR-005) y, ante un acceso no permitido, lo mismo que [001] AC-2.11 (sin sesión → "Ingresar") y AC-2.12 (sin permiso → 403 "Sin permisos para acceder a esta sección"). Los POST exitosos responden **303** con aviso (avisos de sesión de [003] R-31). Las mismas direcciones existen en Django y en Next.js (FR-027).

## 1. Rutas HTML nuevas

| Ruta | Método | Qué hace | Ref. |
|------|--------|----------|------|
| `/administracion/` | GET | Pantalla de entrada: "Administrar sorteos" y "Administrar permisos" con su descripción | FR-001, AC-3.1 |
| `/administracion/cargas/` | GET | "Cargar sorteo": formulario de subida, enlace a la carga manual de [001] y lista de cargas anteriores (paginada, más reciente primero) | FR-004, FR-015, AC-1.12, AC-5.4 |
| `/administracion/cargas/` | POST | Recibe `archivos` (multipart, varios) y `clave_idempotencia`; valida límites (R-13); crea la carga En revisión → 303 a `/administracion/cargas/{id}/`. Con errores de límites, 200 con el formulario y el error en el campo | FR-006, FR-016, AC-1.11 |
| `/administracion/cargas/{id}/` | GET | En revisión: revisión previa por archivo y botón "Cargar archivos". En curso: avance por archivo (fragmento sondeable, [003] HU-03). Terminada: resumen final por archivo. `?archivo={orden}&pagina={n}` pagina los errores de un archivo. Una revisión vencida o de otra sesión → 404 | FR-007, FR-017, AC-1.2, AC-1.3 |
| `/administracion/cargas/{id}/confirmar/` | POST | Confirma (idempotente) → 303 a `/administracion/cargas/{id}/`. Revisión vencida → 303 a `/administracion/cargas/` con el aviso `carga.revision_vencida` ‡ | FR-009, FR-014, AC-1.10 |
| `/administracion/cargas/{id}/archivos/{orden}/` | GET | Descarga del archivo tal como se subió (`attachment`, `text/csv`, `nosniff`); solo de cargas confirmadas | FR-015, AC-5.4, NFR-005 |
| `/administracion/permisos/` | GET | Administradores (con "Cuenta actual"), formulario "Otorgar permiso" e historial de permisos (paginado) | FR-021, FR-024, AC-4.1, AC-4.7 |
| `/administracion/permisos/` | POST | Otorga el permiso a `correo` → 303 con aviso; errores junto al campo (200) | AC-4.2, AC-4.3 |
| `/administracion/permisos/{id}/quitar/` | GET | Página de confirmación con el correo afectado; 404 si la cuenta no es administradora | AC-4.4 |
| `/administracion/permisos/{id}/quitar/` | POST | Quita el permiso → 303 a `/administracion/permisos/` (o a `/` con `permisos.quitado_propio` si es la propia cuenta); último administrador → 303 a `/administracion/permisos/` con el error `permisos.ultimo_admin` | AC-4.4 a AC-4.6, RN-18 |

Las vistas de subida y de confirmación son `@reanudable` ([003] R-12): sin sesión, el formulario pendiente vuelve a `/administracion/cargas/` y el administrador elige los archivos de nuevo (los archivos nunca viajan en el token). Las de permisos también.

## 2. Rutas existentes que cambian

| Ruta | Cambio | Ref. |
|------|--------|------|
| Enlace "Administración" del encabezado | Apunta a `/administracion/` (antes `/administracion/concursos/`) | FR-001 |
| `/administracion/concursos/` | Título "Administrar sorteos"; botones "Extraer sorteo" y "Cargar sorteo" (misma variante, → `/administracion/extracciones/` y `/administracion/cargas/`); se retira el enlace "Extracción histórica de sorteos"; ruta de navegación | FR-002, AC-3.2 |
| `/administracion/concursos/nuevo/` | Sin cambios de comportamiento; se llega desde "Cargar sorteo" ("Cargar a mano") y su ruta de navegación es Administración › Administrar sorteos › Cargar sorteo › Cargar a mano | AC-1.12 |
| `/administracion/concursos/{numero}/` y `…/{bloque}/publicar/` | Suman el origen del archivo, la comparación con lo publicado y la advertencia "Se pierde un dato publicado" (research R-11) | FR-018 a FR-020 |
| `/administracion/concursos/{numero}/historial/` | Muestra la acción "Cargar desde archivo" con el archivo y la versión del contrato | AC-5.1, AC-5.2 |
| `/administracion/extracciones/` | Sin cambios; ruta de navegación Administración › Administrar sorteos › Extraer sorteo | FR-003, AC-3.3 |
| Todas las pantallas bajo `/administracion/` | Ruta de navegación (`RutaNavegacion`) | FR-005, AC-3.5 |

## 3. Ruta de navegación por pantalla

| Pantalla | Niveles (el último es la página actual) |
|----------|-----------------------------------------|
| Entrada | Administración |
| Listado de sorteos | Administración › Administrar sorteos |
| Extracción histórica y sus páginas internas | Administración › Administrar sorteos › Extraer sorteo [› Extracción del …] |
| Cargar sorteo | Administración › Administrar sorteos › Cargar sorteo |
| Una carga | Administración › Administrar sorteos › Cargar sorteo › Carga del dd/mm/aaaa HH:MM |
| Carga manual, panel, bloque, historial | Administración › Administrar sorteos › … (según la página) |
| Administrar permisos | Administración › Administrar permisos |
| Quitar permiso | Administración › Administrar permisos › Quitar permiso |

## 4. Enrutador (Caddy)

| Cambio | Detalle |
|--------|---------|
| Regla 1 (siempre Django) | Agrega `/administracion/cargas/*/archivos/*/` (la barra final es necesaria: en Caddy, un `*` en medio de la ruta no abarca `/`; corregido el 03/12/2026) |
| Pantalla 7 de R-27 (a conmutar) | `QUINI6_RUTAS_NEXT` suma `/administracion/` (exacto), `/administracion/cargas/`, `/administracion/cargas/*`, `/administracion/permisos/`, `/administracion/permisos/*` |
| Límite del cuerpo | `request_body max_size 53MiB` (binario; no `52MB`, que Caddy lee como decimal y queda por debajo del lote máximo) en `/administracion/cargas/` y `/api/v1/admin/cargas/`; 413 → `infra/lote-excedido.html` (texto `carga.lote_excedido`, enlace a "Cargar sorteo"). Detrás, en Django, el middleware `quini6.limite_cuerpo` rechaza más de 51 MiB sin leer el cuerpo (research R-13) |

Reversa y estabilización: [003] rutas.md § 3 y R-28, sin cambios.

---

## 5. Ampliación (26/11/2026): HU-06 a HU-09

Mismas reglas generales del inicio (nivel Admin, `no-store`, 303 con aviso). Todas las rutas quedan bajo `/administracion/concursos/*` (**pantalla 6** de [003] R-27): no cambian el Caddyfile ni `QUINI6_RUTAS_NEXT` (research R-27).

| Ruta | Método | Qué hace | Ref. |
|------|--------|----------|------|
| `/administracion/concursos/` | GET | **Cambia**: `?anio=&numero_desde=&numero_hasta=&fecha_desde=&fecha_hasta=&estado=&revision=&pagina=`. Filtros (`FiltrosSorteos`), "Sorteos {desde} a {hasta} de {total}", tabla de 50 con la columna "Revisión" y el menú ⋮ por fila, paginación, botón "Publicar sorteos filtrados" y aviso del lote en curso. Filtros inválidos → 200 con los errores junto a cada campo y el listado sin filtrar | FR-030 a FR-034, AC-6.1 a AC-6.11, AC-7.1 |
| `/administracion/concursos/publicaciones/` | POST | Prepara el lote con los filtros enviados (campos ocultos) y `clave_idempotencia` → 303 a `…/publicaciones/{id}/`. Filtros inválidos → 303 al listado con esos filtros (muestra los errores) | FR-035, RN-23 |
| `/administracion/concursos/publicaciones/{id}/` | GET | `PREPARADA`: confirmación (filtros, conteos, aviso sin filtros, quedan fuera, advertencias, casillas, "Publicar {n} bloques"). `EN_CURSO`: avance (fragmento sondeable cada 3 s). `TERMINADA`: resumen y "Volver a sorteos" con los filtros. Vencido o de otra sesión → 404 | AC-8.2 a AC-8.5, AC-8.8, AC-8.10 |
| `/administracion/concursos/publicaciones/{id}/confirmar/` | POST | `cotejo`, `advertencias`, `clave_idempotencia` → 303 a `…/publicaciones/{id}/`. Sin `cotejo` → 200 con el error junto a la casilla. Repetido → 303 a la misma página sin publicar dos veces. Vencido → 303 al listado con el aviso `lote.vencido` | AC-8.4, AC-8.9 |
| `/administracion/concursos/eliminaciones/` | POST | [D-25] `alcance` (`seleccion` con las casillas `numeros` del formulario `eliminar-seleccion`, o `filtrados`), los filtros (campos ocultos) y `clave_idempotencia` → 303 a `…/eliminaciones/{id}/`. Sin ninguna casilla → 303 al listado con sus filtros y el aviso `elim_lote.ninguno_seleccionado`. Filtros inválidos → 303 al listado con esos filtros | FR-042, FR-043 |
| `/administracion/concursos/eliminaciones/{id}/` | GET | [D-25] `PREPARADA`: confirmación (conteos, aviso irreversible, sorteos paginados con "Se elimina" o "Queda fuera: ‹motivo›", "Cancelar" y "Eliminar {n} sorteos"). `EN_CURSO`: avance (fragmento sondeable cada 3 s). `TERMINADA`: resumen con los que quedaron fuera. Vencida o de otra sesión → 404 | AC-10.3, AC-10.5, AC-10.6, AC-10.8 |
| `/administracion/concursos/eliminaciones/{id}/confirmar/` | POST | [D-25] `clave_idempotencia` → 303 a `…/eliminaciones/{id}/`. Ninguno eliminable → 200 con el error. Repetido → 303 a la misma página. Vencida → 303 al listado con `lote.vencido` | AC-10.4, AC-10.7 |
| `/administracion/concursos/{numero}/eliminar/` | GET | Página de confirmación: número, fecha, estado, revisión, lo que se elimina, cantidad de jugadas, "no se puede deshacer" y, si corresponde, el campo "Escriba el número del sorteo". Conserva `?volver=` | AC-9.2, AC-9.3 |
| `/administracion/concursos/{numero}/eliminar/` | POST | `numero_confirmado`, `volver`, `clave_idempotencia` → 303 a `volver` (o al listado) con el aviso `eliminar.hecho`. Número que no coincide → 200 con el error junto al campo. En uso → 303 a la página de confirmación con `eliminar.en_uso`. Inexistente → 404 `eliminar.no_existe` | AC-9.4, AC-9.7, AC-9.9 |
| `/administracion/concursos/{numero}/` y sus páginas internas | GET | **Cambia**: acepta `?volver=` (solo rutas relativas bajo `/administracion/concursos/`) para el `BackLink` "Volver a sorteos" (AC-6.7); el panel muestra la situación de revisión del sorteo | AC-6.7, AC-7.5 |

Las vistas de preparar, confirmar y eliminar son `@reanudable` ([003] R-12) y `@con_idempotencia` (FR-031). En la ruta de navegación, la confirmación del lote es "Administración › Administrar sorteos › Publicar sorteos filtrados" y la eliminación es "Administración › Administrar sorteos › Eliminar sorteo N.º {n}".
