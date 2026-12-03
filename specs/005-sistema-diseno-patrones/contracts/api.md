# Contrato de la API v1 — agregados de la spec 005

**Estado**: **aprobado por el responsable el 30/11/2026** (contrato primero, [003] R-32).
**Plan**: [../plan.md](../plan.md) | **Research**: R-04, R-05, R-08, R-09 | **Base**: [003] [api.md](../../003-modernizacion-ui-ux/contracts/api.md) y [004] [api.md](../../004-administracion-carga-csv/contracts/api.md) (reglas comunes, errores, idempotencia, niveles y pruebas por operación, sin cambios)

## 1. Reglas

- **Todos los cambios son compatibles dentro de v1**: solo se agregan campos; ninguno se quita ni cambia de tipo. `resumen_texto` de `FiltrosSorteosDTO` se conserva aunque ninguna pantalla lo muestre.
- La única **operación que cambia su comportamiento** es `GET /sorteos/` (§ 2.3): pasa a paginar de verdad (P-08, HU-10). Su forma (`Pagina<SorteoResumen>`) no cambia.
- Ninguna operación nueva. Ningún dato nuevo guardado (NFR-006): todo se calcula en cada pedido.
- Los textos que se agregan salen del catálogo (`dominio/mensajes.py`, [mensajes.md](mensajes.md)), con singular y plural (R-03).
- Los nombres de esquema nuevos no repiten los de otros módulos (`CLAUDE.md` [003]).
- Tras implementar: `python manage.py exportar_contratos` y `npm run api:tipos -w frontend`.

## 2. Cambios por operación

### 2.1 `GET /admin/sorteos/listado/` — resumen de modalidades (HU-05, AC-5.5, FR-015)

`SorteoListadoDTO` suma:

| Campo | Tipo | Contenido |
|-------|------|-----------|
| `resumen_modalidades` | `ResumenModalidadesDTO` | `{texto: str, tono: "neutral" \| "warning"}` calculado por `dominio.resumen_modalidades` ([data-model.md](../data-model.md) § 1). Ejemplo: `{"texto": "7 de 9 bloques publicados · 2 sin cargar", "tono": "neutral"}` |

`filas` se sigue entregando (compatibilidad); la pantalla deja de dibujar las insignias por bloque.

### 2.2 Filtros aplicados (HU-05, RN-04, AC-5.3, AC-5.7)

`FiltrosSorteosDTO` (en `GET /admin/sorteos/listado/` y en `PublicacionLoteDTO.filtros`) y la respuesta de `GET /extracciones/` (`Pagina<ExtraccionResumen>`, campo nuevo de primer nivel) suman:

| Campo | Tipo | Contenido |
|-------|------|-----------|
| `aplicados_lista` | `[FiltroAplicadoDTO]` | Uno por filtro **válido** aplicado, en el orden del formulario |

`FiltroAplicadoDTO`: `campo` (`anio`, `numero_desde`, `numero_hasta`, `fecha_desde`, `fecha_hasta`, `estado`, `revision`; en extracciones, `estado`), `texto` ("Año: 2026", "Fecha desde: 01/03/2026", "Revisión: Listo para publicar"), `quitar` (cadena de consulta sin ese filtro ni `pagina`, conservando los demás y el orden; por ejemplo `"?revision=listo"`; `""` si era el único). La pantalla arma el enlace con la ruta propia del listado (`/administracion/concursos/` o `/administracion/extracciones/`, que son las mismas en las dos interfaces).

Con un filtro inválido (`422`), `aplicados_lista` lleva solo los válidos, como hoy `resumen_texto` (caso límite de la spec).

`Pagina<ExtraccionResumen>` suma además `desde` y `hasta` (para "Extracciones 1 a 20 de 45" en la barra de resultados).

### 2.3 `GET /sorteos/?pagina=` — listado público paginado (HU-10, FR-026)

| Antes ([003] api.md § 2, nota de pantallas 2 a 6) | Ahora |
|---------------------------------------------------|-------|
| Todos los sorteos en una sola página (`paginas = 1`); `pagina` se acepta por compatibilidad | **20 por página**, más recientes primero (mismo orden); `pagina` inválida → 1; mayor que la última → la última ([004] AC-6.10) |

`PaginaSorteos` suma `desde`, `hasta`, `tiene_anterior`, `tiene_siguiente` (compatibles). Sigue siendo nivel **P** (sin sesión, Const. III) con `Cache-Control: no-cache`. `GET /sorteos/ultimo/` y `GET /sorteos/buscar/` no cambian (AC-10.4).

### 2.4 `GET /admin/inicio/` — datos de estado (HU-11, FR-027)

`OpcionAdministracionDTO` suma:

| Campo | Tipo | Contenido |
|-------|------|-----------|
| `estado` | `DatoEstadoDTO` | Calculado en cada pedido con la misma evaluación que el filtro "Revisión" ([data-model.md](../data-model.md) § 2, R-09) |

`DatoEstadoDTO`: `sin_pendientes: bool`, `texto_sin_pendientes: str | null` ("Sin pendientes" si `sin_pendientes`), `partes: [ParteDatoDTO]`.
`ParteDatoDTO`: `cantidad: int`, `texto: str` ("3 listos para publicar", "1 con errores bloqueantes", "2 cuentas administradoras"), `href: str | null` (solo cantidades > 0 de "Administrar sorteos": `/administracion/concursos/?revision=listo` · `?revision=con_errores`), `nombre_accesible: str | null` ([mensajes.md](mensajes.md) § 8).

Ejemplo:

```json
{
  "opciones": [
    {
      "clave": "sorteos",
      "titulo": "Administrar sorteos",
      "descripcion": "Cargar, revisar y publicar sorteos, y extraerlos de las fuentes.",
      "href": "/administracion/concursos/",
      "estado": {
        "sin_pendientes": false,
        "texto_sin_pendientes": null,
        "partes": [
          {"cantidad": 3, "texto": "3 listos para publicar", "href": "/administracion/concursos/?revision=listo", "nombre_accesible": "3 listos para publicar: ver esos sorteos"},
          {"cantidad": 0, "texto": "0 con errores bloqueantes", "href": null, "nombre_accesible": null}
        ]
      }
    },
    {
      "clave": "permisos",
      "titulo": "Administrar permisos",
      "descripcion": "Otorgar y quitar el permiso de administrador a las cuentas.",
      "href": "/administracion/permisos/",
      "estado": {"sin_pendientes": false, "texto_sin_pendientes": null, "partes": [{"cantidad": 2, "texto": "2 cuentas administradoras", "href": null, "nombre_accesible": null}]}
    }
  ]
}
```

### 2.5 `GET /admin/sorteos/{numero}/` — `listo_para_avanzar` (HU-06, AC-6.2) — **aprobado por el responsable el 01/12/2026** (T114)

`BloqueAdmin` (en `PanelSorteo`, que devuelven el `GET` del panel y todas las operaciones del bloque que responden el panel: `PUT …/numeros/`, `PUT …/premios/`, `POST …/observar/`, `…/resolver/`, `…/publicar/`, `…/revision/`, `…/quitar-revision/`, `…/corregir/` y `PUT /admin/sorteos/{numero}/`) suma:

| Campo | Tipo | Contenido |
|-------|------|-----------|
| `listo_para_avanzar` | `bool` | `true` si el bloque tiene una versión en trabajo que se puede publicar ahora: la **misma** evaluación por bloque que la publicación individual, el lote y el filtro "Revisión" (`servicios.evaluar_versiones` sobre el contexto precargado de `consultas.contextos_revision`, [004] RN-22). `true` también con advertencias (se publican confirmándolas); `false` con errores bloqueantes, sin versión en trabajo (sin cargar o publicado sin corrección) o en Observado. Se calcula en cada pedido; nada se guarda (NFR-006) |

La pantalla dibuja "Revisar y publicar" o "Publicar corrección" como **principal** solo si `listo_para_avanzar` es `true` (RN-01: como mucho uno por bloque); si no, como secundario. Next.js no lo calcula (R-04). Ejemplo (fragmento):

```json
{"bloque": "numeros", "nombre": "Números", "estado": {"codigo": "BORRADOR", "texto": "Borrador", "clase": "…"}, "acciones": ["editar", "publicar", "observar"], "listo_para_avanzar": true}
```

### 2.6 `GET /admin/cargas/` y `GET /admin/permisos/` — `desde` y `hasta` (HU-05, RN-04, T099) — **aprobado por el responsable el 02/12/2026**

`PaginaCargas` y `PaginaCambiosPermiso` (el `historial` de `PermisosDTO`) suman `desde: int` y `hasta: int`, la posición del primer y del último elemento de la página (0 y 0 sin elementos), calculadas por `quini6.tablas.paginar`, como `Pagina<ExtraccionResumen>` en § 2.2. Con ellos la barra de resultados de la variante sin filtros del Listado dice "Cargas 1 a 20 de 45" y "Cambios 1 a 20 de 30" (`carga.rango`, `permisos.rango`, [mensajes.md](mensajes.md) § 12) sin que Next.js calcule nada.

## 3. Pruebas exigidas

Las de [003] api.md § 4 para cada operación tocada y, además:

- `resumen_modalidades` con los casos de [data-model.md](../data-model.md) § 1 (incluido "Sin modalidades aplicables").
- `aplicados_lista`: cada filtro con su `quitar`; con un filtro inválido solo los válidos; en extracciones, el filtro de estado.
- `GET /sorteos/`: 105 sorteos → 6 páginas de 20 (la última con 5); `pagina=0`, `pagina=abc` → 1; `pagina=99` → 6; sin sesión → `200`; 0 y 1 sorteo → una página.
- `GET /admin/inicio/`: los conteos coinciden con `total` de `GET /admin/sorteos/listado/?revision=listo` y `?revision=con_errores` (AC-11.2); sin pendientes; cuenta común → `403`; sin sesión → `401`.
- `listo_para_avanzar` (§ 2.5): bloque listo → `true`; con advertencias → `true`; con errores bloqueantes → `false`; sin trabajo (sin cargar y publicado sin corrección) → `false`; y coincide con la evaluación de la vista HTML del panel para el mismo sorteo.
- `desde`/`hasta` (§ 2.6): con elementos, 1 y la cantidad de la página; sin elementos, 0 y 0.
- Filas nuevas en `tests/api/test_matriz_acceso_api.py` solo si cambia el nivel de alguna operación (no cambia ninguno).
- `contratos/openapi.json` regenerado y verificado por `pytest`.
