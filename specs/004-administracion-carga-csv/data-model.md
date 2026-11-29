# Modelo de datos (Data Model): Extraer y cargar sorteos desde Administración

**Plan**: [plan.md](plan.md) | **Research**: [research.md](research.md) | **Spec**: [spec.md](spec.md) § Entidades clave

Esta feature **no crea información de resultados paralela** (FR-012): la carga crea o modifica las entidades de [001] (`Concurso`, `ModalidadConcurso`, `VersionNumeros`, `VersionPremios`, `PremioCategoria`, `RegistroCambio`) con las mismas reglas de estado. Agrega la carga y sus archivos, el origen de cada versión y el historial de permisos. Importes siempre `Decimal` / `DecimalField(16,2)`; ningún `JSONField` se filtra por su contenido.

## 1. Entidades persistidas nuevas

### 1.1 `cargas.Carga` — Carga de archivos (HU-01, FR-015)

| Campo | Tipo | Regla |
|-------|------|-------|
| `creada_por` | FK `cuentas.Usuario`, `PROTECT` | El administrador que subió los archivos |
| `estado` | `EN_REVISION` · `EN_CURSO` · `TERMINADA` | Transiciones de § 3 |
| `creada_en` | fecha y hora | Al subir |
| `vence_en` | fecha y hora | `creada_en + 60 min`; solo rige En revisión (FR-015) |
| `sesion` | texto (64) | SHA-256 de la clave de sesión de quien subió; vacío desde que se confirma (R-06) |
| `confirmada_por` | FK `cuentas.Usuario`, nulo | Quien confirmó (la misma cuenta, R-06) |
| `confirmada_en` | fecha y hora, nulo | Al confirmar; orden de la cola del trabajador |
| `finalizada_en` | fecha y hora, nulo | Al terminar el último archivo |

Restricciones: `confirmada_en` nulo ⇔ `EN_REVISION`; `finalizada_en` no nulo ⇔ `TERMINADA`. Índice por (`estado`, `confirmada_en`). Una carga **confirmada nunca se elimina**; una En revisión vencida se elimina con sus archivos (R-06).

### 1.2 `cargas.ArchivoCargado` — Archivo cargado (HU-01, HU-05, AC-5.4)

| Campo | Tipo | Regla |
|-------|------|-------|
| `carga` | FK `Carga`, `CASCADE` | Solo se borra con una revisión vencida; `OrigenVersion` lo protege |
| `orden` | entero 1–20 | Orden de selección; orden de procesamiento (RN-17). Único por carga |
| `nombre` | texto (255) | Nombre original sin componentes de ruta (R-14) |
| `tamano` | entero (bytes) | |
| `contenido` | binario | Byte a byte como se subió, también si no se pudo cargar (FR-015) |
| `version_contrato` | texto (3), vacío | `1.0`, `2.0`, `3.0` o vacío si no se pudo leer |
| `filas` | entero, nulo | Filas de datos (sin el encabezado) |
| `sorteos` | entero, nulo | Números de sorteo distintos |
| `revision` | JSON | `RevisionArchivo` de § 4, calculada al subir (sin escribir en resultados) |
| `resultado` | `PENDIENTE` · `CARGADO` · `CARGADO_CON_ADVERTENCIAS` · `NO_SE_PUDO_CARGAR` | `PENDIENTE` hasta procesarse |
| `motivo` | texto (40), vacío | Código del motivo de RN-15 (`NO_CSV`, `TAMANO`, `CODIFICACION`, `FIN_DE_LINEA`, `VACIO`, `ENCABEZADO`, `VERSION`, `SIN_FILAS_VALIDAS`) o `SIN_PERMISO` (R-08, P-03) |
| `detalle` | JSON, nulo | `ResultadoArchivo` de § 4 al terminar: resultado por sorteo, errores y advertencias reales |
| `procesado_en` | fecha y hora, nulo | |

Restricciones: único (`carga`, `orden`); `procesado_en` no nulo ⇔ `resultado` ≠ `PENDIENTE`; `motivo` no vacío ⇔ `NO_SE_PUDO_CARGAR`.

### 1.3 `resultados.OrigenVersion` — Origen de una versión (RN-10, FR-018, FR-025)

| Campo | Tipo | Regla |
|-------|------|-------|
| `version_numeros` | uno a uno `VersionNumeros`, nulo, `PROTECT` | Exactamente uno de los dos (restricción) |
| `version_premios` | uno a uno `VersionPremios`, nulo, `PROTECT` | |
| `archivo` | FK `cargas.ArchivoCargado`, `PROTECT` | Archivo del que provienen los valores vigentes de la versión |
| `cargado_por` | FK `cuentas.Usuario`, `PROTECT` | |
| `cargado_en` | fecha y hora | |
| `sorteo` | JSON | `{estado, motivos[], combina_fuentes, sin_corroborar}` del archivo |
| `datos` | JSON | Por clave de dato (R-10): `{valor_archivo, procedencia[], discrepancia, observaciones[], sin_corroborar, calculo, conservado}` |

- Se crea al cargar un bloque; si un archivo posterior reemplaza la versión en trabajo (RN-11 b), se **actualiza** con el archivo y los metadatos nuevos (los anteriores quedan en `RegistroCambio`).
- Una edición manual no lo modifica; el panel muestra los metadatos de un dato solo si su valor actual es `valor_archivo` (R-10, P-02).
- `conservado = true`: el valor se tomó de la versión publicada vigente porque el archivo lo traía `No disponible` (RN-11). Solo lo ven los administradores.
- **No lo lee ninguna consulta pública** (prueba estructural, research R-20).

### 1.4 `cuentas.CambioPermiso` — Cambio de permiso (RN-19, FR-024)

| Campo | Tipo | Regla |
|-------|------|-------|
| `fecha_hora` | fecha y hora | |
| `autor` | FK `cuentas.Usuario`, nulo, `PROTECT` | Nulo = "consola" (comandos de [001]) |
| `cuenta` | FK `cuentas.Usuario`, `PROTECT` | Cuenta afectada |
| `accion` | `OTORGAR` · `QUITAR` | |

Solo de agregado: el `QuerySet` y el modelo rechazan `update`, `delete` y guardar una fila existente (mismo patrón que `RegistroCambio`). Orden: del más reciente al más antiguo (AC-4.7).

## 2. Cambios en entidades existentes

| Entidad | Cambio | Ref. |
|---------|--------|------|
| `resultados.Accion` | Nuevo valor `CARGAR_DESDE_ARCHIVO` = "Cargar desde archivo" (cabe en `max_length=24`) | AC-5.1 |
| `resultados.RegistroCambio` | Campo nuevo `origen` (JSON, nulo): `{carga, archivo, version_contrato}`. Lo completan la carga y la publicación de una versión con origen | R-09, AC-5.1, AC-5.2 |
| `resultados.VersionNumeros` / `VersionPremios` | Sin campos nuevos. Una carga crea la versión con `creada_por` = quien confirmó, `fuente_*` según RN-09 y, si es corrección, `es_correccion=True` y `motivo_correccion` = "Carga desde el archivo <nombre>" | RN-09, RN-11 |
| `resultados.PremioCategoria` | Sin cambios. `NULL` = "no disponible"; `pozo_vacante_acumulado` queda `NULL` salvo que se conserve de la publicada | RN-07, RN-11 |
| `cuentas.Usuario` | Sin cambios (`es_administrador` sigue siendo el único rol) | RN-20 |

Migraciones: `cargas/0001_initial` (depende de `cuentas`); `resultados/0003_origen_version` (depende de `cargas/0001`: `OrigenVersion`, `RegistroCambio.origen`, opción de `Accion`); `cuentas/0002_cambio_permiso`. Ninguna usa funciones exclusivas de un motor.

## 3. Transiciones

### Carga

```text
(subir) ──► EN_REVISION ──confirmar──► EN_CURSO ──(último archivo procesado)──► TERMINADA
                │
                └── vence a los 60 min o la sesión cambia ──► (se elimina con sus archivos)
```

- Confirmar una carga ya En curso o Terminada no cambia nada y muestra su página (AC-1.10, RN-16).
- El trabajador procesa los archivos `PENDIENTE` por `orden`; un archivo se procesa en una sola transacción (research R-08).

### Bloque de [001] al cargar (RN-11, RN-12)

| Situación actual del bloque | Valores del archivo = versión más reciente | Acción | Estado resultante |
|-----------------------------|:------------------------------------------:|--------|-------------------|
| Cualquiera | Sí | Ninguna ("Sin cambios") | Sin cambios |
| Sin versiones | No | Crear versión | Borrador u Observado |
| Versión en trabajo (Borrador u Observado), con o sin publicada | No | Reemplazar los valores de la versión en trabajo ("Reemplaza un borrador en preparación") | Borrador u Observado (el de la carga) |
| Solo publicada (o publicada "En revisión") | No | Crear corrección con motivo "Carga desde el archivo <nombre>"; el público sigue viendo la publicada | Borrador u Observado; la marca "En revisión" se mantiene hasta publicar ([001] RN-16) |
| Datos del archivo todos `No disponible` | — | Ninguna (no genera versión) | Sin cambios |

Observado si (RN-12): un dato de premios `Sin determinar`, una discrepancia entre fuentes en el bloque, o un valor rechazado por [001] RN-22. "Sin corroborar" no cambia el estado (queda Borrador, con la marca y una advertencia).

### Permiso

`es_administrador`: `False ⇄ True` por `otorgar_permiso` / `quitar_permiso` (pantalla o consola), cada cambio con su `CambioPermiso`; `quitar_permiso` rechaza la transición si la cuenta es la última administradora (RN-18).

## 4. Tipos del dominio (`dominio/carga/`, sin Django)

Todos `dataclass(frozen=True)` o `Enum`; los errores son valores.

| Tipo | Contenido |
|------|-----------|
| `VersionContrato` | `V1_0`, `V2_0`, `V3_0` con su gramática (`gramaticas.py`) |
| `ArchivoIlegible` | `motivo` (RN-15, código y texto del catálogo) |
| `ArchivoLeido` | `version`, `filas: tuple[FilaNormalizada]`, `errores: tuple[ErrorFila]`, `total_filas` |
| `FilaNormalizada` | `fila` (número de línea), `sorteo_numero`, `sorteo_fecha: Dato`, `sorteo_estado`, `combina_fuentes`, `sin_corroborar`, `motivos`, `modalidad: Modalidad \| None`, `numeros: Dato`, `categoria: str \| None` (código de [001] o `ACIERTOS_N`), `aciertos`, `ganadores`, `estado_pozo`, `pozo_destinado`, `importe_individual` (cada uno `Dato`), `datos_sin_corroborar`, `procedencia: dict[dato, tuple[Tramo]]`, `discrepancias: dict[dato, str]`, `observaciones`, `numeros_pozo_extra: Dato` |
| `Tramo` | `fuente: str \| None`, `direccion`, `consultado_en: datetime \| None`, `calculo: str \| None` |
| `ErrorFila` | `fila`, `columna \| None`, `codigo`, `texto` (del catálogo, con el valor recortado) |
| `SorteoArchivo` | `numero`, `fecha: Dato`, `estado`, metadatos del sorteo, `modalidades: dict[Modalidad, ModalidadArchivo]`, `advertencias`, `errores` |
| `ModalidadArchivo` | `informada`, `numeros: Dato`, `discrepancia_numeros`, `categorias: dict[codigo, CategoriaArchivo]`, `aciertos_categoria_ganadora: Dato`, `sin_ganadores: bool \| None` |
| `CategoriaArchivo` | `ganadores`, `importe_categoria`, `importe_individual` (cada uno `Dato`), metadatos por dato |
| `EstadoSorteoActual` | `fecha`, `modalidades`, por bloque `EstadoBloqueActual(en_trabajo: valores \| None, estado_trabajo, publicada: valores \| None, en_revision)` |
| `PlanSorteo` | `resultado` (`CREAR` · `REEMPLAZAR` · `SIN_CAMBIOS` · `NO_CARGAR`), `motivo`, `modalidades_a_crear`, `bloques: tuple[PlanBloque]`, `advertencias` |
| `PlanBloque` | `modalidad`, `bloque`, `accion` (`SIN_CAMBIOS` · `CREAR` · `REEMPLAZAR_EN_TRABAJO` · `CREAR_CORRECCION` · `NO_CARGAR`), `estado` (`BORRADOR` · `OBSERVADO`), `motivo_observacion`, `valores`, `conservados: frozenset[clave]`, `fuente: (descripcion, fecha) \| None`, `metadatos` |
| `RevisionArchivo` | `version`, `filas`, `sorteos`, conteos `crear`, `reemplazar`, `sin_cambios`, `no_cargar`, `errores: [ErrorFila]`, `advertencias: [AvisoCarga]`, `sorteos_detalle: [(numero, resultado, motivo)]` |
| `ResultadoArchivo` | Igual que `RevisionArchivo`, con lo que realmente ocurrió al confirmar |
| `AvisoCarga` | `codigo`, `texto`, `sorteo \| None`, `fila \| None` |

Valores de un bloque (para comparar y escribir): números = `frozenset[int]`; premios = `aciertos_categoria_ganadora`, `sin_ganadores` y, por categoría de [001] RN-26, `ganadores`, `importe_categoria`, `importe_individual`, `pozo_vacante_acumulado` (`int`/`Decimal`/`None`).

## 5. DTO de la API

En [contracts/api.md](contracts/api.md) § 3. Nombres sin repetir entre módulos (`CargaResumen`, `CargaDetalle`, `ArchivoRevisionDTO`, `ArchivoResultadoDTO`, `ErrorFilaDTO`, `SorteoCargaDTO`, `PermisosDTO`, `AdministradorDTO`, `CambioPermisoDTO`, `OrigenBloqueDTO`, `DatoOrigenDTO`, `ComparacionDatoDTO`, `InicioAdministracionDTO`). Los de la ampliación, en [contracts/api.md](contracts/api.md) § 5.

---

# Ampliación (26/11/2026): HU-06 a HU-09

Research R-21 a R-25. La situación de revisión (RN-22) y la completitud (RN-19) **no se guardan**: se calculan en cada consulta. La eliminación (RN-25) **no deja ninguna fila**.

## 6. Entidades persistidas nuevas

### 6.1 `resultados.PublicacionLote` — Publicación de los sorteos filtrados (HU-08, RN-23)

| Campo | Tipo | Regla |
|-------|------|-------|
| `creada_por` | FK `cuentas.Usuario`, `PROTECT` | Quien preparó y confirma (autor de cada publicación) |
| `estado` | `PREPARADA` · `EN_CURSO` · `TERMINADA` | Transiciones en § 8 |
| `creada_en`, `vence_en` | fecha y hora | `vence_en = creada_en + 60 min` mientras está `PREPARADA` |
| `sesion` | texto (64) | SHA-256 de la clave de sesión que la preparó; vacío desde que se confirma (como `Carga.sesion`) |
| `filtros` | JSON | Filtros normalizados de `FiltrosSorteos` (para mostrarlos; `{}` = sin filtros, RN-23 g) |
| `cotejo_confirmado` | booleano | Obligatorio para confirmar ([001] RN-17 e) |
| `aviso_mostrado` | booleano, `False` por defecto | Se marca la primera vez que `creada_por` abre el listado o la página del lote en `TERMINADA` y ve el aviso `lote.terminado` (AC-8.10, hallazgo U1) |
| `advertencias_confirmadas` | booleano | "Confirmo las advertencias listadas" (RN-23 b) |
| `confirmada_en`, `finalizada_en` | fecha y hora, nulas | Mismas restricciones de coherencia que `Carga` (`CheckConstraint`) |

Índice `(estado, confirmada_en)` para la cola del trabajador. Solo lo leen las pantallas de administración.

### 6.2 `resultados.BloqueLote` — Bloque de un lote (RN-23 a a f)

| Campo | Tipo | Regla |
|-------|------|-------|
| `lote` | FK `PublicacionLote`, `CASCADE` | |
| `concurso` | FK `Concurso`, `CASCADE` | Se borra con el sorteo (RN-25; solo por `eliminar_concurso`, que también los borra de forma explícita) |
| `modalidad`, `bloque` | texto | Para agrupar y mostrar |
| `version_numeros` / `version_premios` | FK nulas, `CASCADE` | Exactamente una no nula (`CheckConstraint`) |
| `estado_visto`, `actualizada_en_vista` | texto, fecha y hora | Instantánea de la versión al preparar (RN-23 d) |
| `clase` | `PUBLICAR` · `CON_ADVERTENCIAS` · `FUERA` | Clasificación al preparar |
| `motivos` | JSON (lista de `{codigo, texto}`) | Bloqueantes o motivo de exclusión (para `FUERA`) |
| `advertencias` | JSON (lista de `{codigo, texto}`) | Las que se listan para confirmar (para `CON_ADVERTENCIAS`) |
| `es_correccion` | booleano | Para el conteo "correcciones de valores publicados" (AC-8.2) |
| `resultado` | `PENDIENTE` · `PUBLICADO` · `FUERA` | `FUERA` desde la preparación o al procesar |
| `motivo_resultado` | texto | "Cambió después de la confirmación", "Advertencias sin confirmar", "La cuenta perdió el permiso…", bloqueantes nuevos |
| `procesado_en` | fecha y hora, nula | |
| `orden` | entero | Posición en el orden de procesamiento fijado al preparar (implementación) |

Índice `(lote, resultado)`. Orden de procesamiento: por fecha del sorteo descendente y modalidad (el mismo orden del listado).

## 7. Cambios en entidades existentes

| Entidad | Cambio | Ref. |
|---------|--------|------|
| `resultados.RegistroCambio` | Sin campos nuevos. `origen` admite además `{"publicacion_lote": id}` en las publicaciones del lote. `RegistroCambioQuerySet` gana **un único** método de borrado, `eliminar_de_concurso(concurso)`, que solo usa `eliminar_concurso` (prueba estructural); `update`, `delete` y `save` sobre existentes siguen prohibidos | R-24, R-25, AC-8.11 |
| `resultados.VersionNumeros` / `VersionPremios` | Sin campos nuevos; índice `(estado)` solo si la medición de NFR-009 lo pide | R-22 |
| `jugadas.Jugada` | Sin cambios; la FK a `Concurso` sigue `PROTECT`. Nuevo servicio `jugadas.servicios.eliminar_jugadas_de_concurso(concurso) -> int`, sin la regla de [001] RN-08 (RN-26 a) | R-25 |
| `resultados.Concurso`, `ModalidadConcurso`, `OrigenVersion` | Sin cambios; se borran solo por `eliminar_concurso` | R-25 |
| `cargas.Carga`, `ArchivoCargado` | Sin cambios; **no** se borran al eliminar un sorteo (RN-24) | R-25 |

Migración: `resultados/0004_publicacion_lote` (`PublicacionLote`, `BloqueLote`). Sin funciones exclusivas de un motor.

## 8. Transiciones de la ampliación

### Publicación en lote

```text
(preparar, POST) ──► PREPARADA ──confirmar (cotejo)──► EN_CURSO ──(último bloque procesado)──► TERMINADA
                         │
                         └── vence a los 60 min o la sesión cambia ──► (se elimina con sus bloques)
```

- Confirmar un lote `EN_CURSO` o `TERMINADA` no cambia nada y muestra su página (RN-23 f).
- Al confirmar sin "Confirmo las advertencias listadas", los `CON_ADVERTENCIAS` pasan a `FUERA` ("Advertencias sin confirmar").
- Por bloque, en el trabajador: `PENDIENTE → PUBLICADO` si la versión no cambió y `servicios.publicar` la acepta; si no, `PENDIENTE → FUERA` con su motivo. Una transacción por bloque.

### Sorteo

`existente → (eliminar_concurso) → inexistente`: en una transacción se borran el sorteo, sus modalidades, versiones, categorías, orígenes, registros de cambios, bloques de lotes y jugadas. No queda registro (RN-25). El número queda libre para `crear_concurso` y para una carga.

## 9. Tipos del dominio de la ampliación (sin Django)

| Tipo | Módulo | Contenido |
|------|--------|-----------|
| `FiltrosSorteos` | `dominio/filtros_sorteos.py` | `anio: int \| None`, `numero_desde`, `numero_hasta: int \| None`, `fecha_desde`, `fecha_hasta: date \| None`, `estado: Completitud \| None`, `revision: SituacionRevision \| None`; `aplicados: int` (cantidad) y `vacio: bool` |
| `ErroresFiltros` | `dominio/filtros_sorteos.py` | `por_campo: dict[campo, clave_mensaje]` |
| `SituacionRevision` | `dominio/revision_sorteo.py` | `Enum`: `CON_ERRORES` · `PUBLICACION_INDIVIDUAL` · `CON_ADVERTENCIAS` · `LISTO` · `SIN_PENDIENTES`, en ese orden de prioridad (RN-22) |
| `EvaluacionBloque` | `dominio/revision_sorteo.py` | `situacion: SituacionRevision`, `bloqueantes: tuple[Observacion]`, `advertencias: tuple[Observacion]`, `sin_corroborar: bool` |
| `RevisionSorteo` | `dominio/revision_sorteo.py` | `situacion`, `bloques_afectados: int`, `evaluaciones` |
| `ResumenEliminacion` | `resultados/servicios.py` | `numero`, `jugadas: int`, `publicado: bool` (solo para el aviso; no se guarda) |
