# Modelo de datos: Sistema de diseño y patrones de pantalla

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md) § "Entidades clave" | **Research**: R-04, R-05, R-08, R-09

**Esta feature no agrega tablas, columnas ni migraciones (NFR-006).** Todo lo que sigue son **valores calculados en cada consulta** a partir de datos que ya existen, más dos entidades de documentación (patrón y componente) que no viven en la base. Los valores calculados del dominio son dataclasses inmutables en `dominio/`, sin Django, con errores como valores ([001], `CLAUDE.md`).

---

## 1. `ResumenModalidades` (calculado, HU-05, AC-5.5, FR-015)

`dominio/resumen_modalidades.py`

| Campo | Tipo | Regla |
|-------|------|-------|
| `total` | `int` | Bloques del sorteo (`filas[].bloques[]`): números y premios de cada modalidad aplicable; Premio Extra aporta solo premios |
| `publicados` | `int` | Bloques con `EstadoBloque.publicado` (Publicado o En revisión) |
| `sin_cargar` | `int` | `EstadoBloque.SIN_CARGAR` |
| `en_borrador` | `int` | `EstadoBloque.BORRADOR` |
| `observados` | `int` | `EstadoBloque.OBSERVADO` |
| `con_correccion` | `int` | Bloques publicados con `correccion_en_preparacion` |
| `tono` | `"neutral" \| "warning"` | `neutral` si `en_borrador == observados == con_correccion == 0`; si no, `warning` (RN-05) |

**Entrada**: `resumir(bloques: Iterable[tuple[EstadoBloque, bool]]) -> ResumenModalidades`.

**Texto** (`texto_resumen(resumen) -> str`, con el catálogo, [contracts/mensajes.md](contracts/mensajes.md) § 4):

- `total == 0` → "Sin modalidades aplicables" (tono `neutral`).
- Si no: "{publicados} de {total} bloques publicados" y, por cada cantidad distinta de cero **en este orden** — `sin_cargar`, `en_borrador`, `observados`, `con_correccion` —, " · " + su texto con singular o plural (`mensaje_cantidad`, R-03).

**Casos de prueba mínimos** (`tests/unit/test_resumen_modalidades.py`): 9 bloques, 7 publicados y 2 sin cargar → "7 de 9 bloques publicados · 2 sin cargar", `neutral`; 5 publicados, 3 sin cargar, 1 observado → "5 de 9 bloques publicados · 3 sin cargar · 1 observado", `warning`; todo sin cargar → "0 de 9 bloques publicados · 9 sin cargar", `neutral`; todo publicado → "9 de 9 bloques publicados", `neutral`; uno publicado en revisión con corrección → cuenta como publicado y suma "1 con corrección en preparación", `warning`; sin bloques → "Sin modalidades aplicables".

**Dónde se usa**: columna "Modalidad" de "Administrar sorteos" (Django: `views_admin.listado`; API: `SorteoListadoDTO.resumen_modalidades`).

## 2. `DatoEstado` de una opción de Administración (calculado, HU-11, FR-027)

`quini6/vistas_admin.py` (arma) · `resultados/consultas.py::conteo_revision` y `cuentas/consultas.py::cantidad_administradores` (cuentan)

| Campo | Tipo | Regla |
|-------|------|-------|
| `partes` | `list[ParteDato]` | Una por cantidad, en orden: "Administrar sorteos" → listos, con errores; "Administrar permisos" → cuentas administradoras |
| `sin_pendientes` | `bool` | "Administrar sorteos" con listos = 0 y con errores = 0 → se muestra solo "Sin pendientes" (AC-11.4) |

`ParteDato`: `cantidad: int`, `texto: str` ("3 listos para publicar", con `mensaje_cantidad`), `href: str | None` (solo si `cantidad > 0` y la parte es de sorteos: `/administracion/concursos/?revision=listo` o `?revision=con_errores`), `nombre_accesible: str | None` ("Ver los 3 sorteos listos para publicar", AC-11.5).

**Reglas**:

- Los conteos de sorteos usan la **misma** función que el filtro "Revisión" del listado (R-09): `conteo_revision(hoy)` devuelve `{SituacionRevision: int}` sobre todos los sorteos; el total del listado filtrado coincide por construcción (AC-11.2, [004] RN-22).
- Se calcula en cada consulta de la entrada (AC-11.3); nada se guarda (NFR-006).
- Solo se calcula para una cuenta administradora (la vista y la operación de la API son nivel A).

## 3. `FiltroAplicado` (calculado, HU-05, RN-04, R-05)

`quini6/tablas.py::filtros_aplicados(parametros, rotulos, valores_texto) -> list[FiltroAplicado]`

| Campo | Tipo | Regla |
|-------|------|-------|
| `campo` | `str` | Nombre del parámetro (`anio`, `numero_desde`, `revision`, `estado`…) |
| `texto` | `str` | "‹Rótulo›: ‹valor visible›" ("Año: 2026", "Revisión: Listo para publicar", "Fecha desde: 01/03/2026") con los formatos es-AR |
| `quitar` | `str` | Cadena de consulta del listado **sin** ese parámetro y sin `pagina` (conserva los demás filtros y el orden); `""` si era el único → la dirección del listado sin parámetros |

Solo se arma con filtros **válidos** (los inválidos muestran su error junto al campo, [004] AC-6.8, y los aplicados anteriores siguen visibles).

## 4. Página del listado público (calculado, HU-10, FR-026, R-08)

Se reutiliza `quini6.tablas.Pagina` con `tamano=20`: `elementos`, `pagina`, `paginas`, `total`, `tiene_anterior`, `tiene_siguiente`, más `desde` y `hasta` (posición del primer y último elemento de la página, para "Sorteos 1 a 20 de 105"). Página inválida → 1; mayor que la última → la última. Orden: el de hoy (más reciente primero). Sin cambios en "Últimos resultados" ni en la búsqueda.

## 5. Entidades de documentación (no persistidas)

| Entidad | Dónde vive | Contenido |
|---------|-----------|-----------|
| **Patrón de pantalla** | `ui/patrones.md` (borrador: [contracts/patrones.md](../../ui/patrones.md)) | Nombre, qué resuelve, composición (orden de piezas), reglas que aplica (RN-01 a RN-12), esquema a 360 y a 1280 px, pantallas que lo usan |
| **Componente compartido** | `templates/ui/` + `frontend/src/components/` + Storybook; catálogo en [contracts/componentes.md](contracts/componentes.md) | Nombre, archivos de las dos interfaces, variantes, estados obligatorios, rol y nombre accesible, versión sin scripts |

## 6. Estados y transiciones

Ninguno nuevo. Los estados que se muestran (de bloque, sorteo, extracción, jugada, revisión) son los de [001], [002] y [004]; esta feature solo cambia **cómo** se dibujan (un único `StatusBadge`, RN-05) y la tabla de correspondencia estado → variante → icono queda en [contracts/patrones.md](../../ui/patrones.md) § 4.5.
