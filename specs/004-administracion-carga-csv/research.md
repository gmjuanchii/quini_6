# Investigación y decisiones técnicas (Research): Extraer y cargar sorteos desde Administración

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md) | **Fecha**: 25/11/2026

Cada decisión indica qué se eligió, por qué y qué se descartó. Las decisiones de [001], [002] y [003] siguen vigentes salvo donde se dice lo contrario. Los puntos que pedían la confirmación del responsable están al final (P-01 a P-04): **aprobados el 25/11/2026 con la recomendación del plan**.

---

## R-01 — Dónde vive cada parte

- **Decisión**: reglas de lectura e interpretación del CSV en un paquete nuevo del dominio, **`dominio/carga/`** (funciones puras, sin Django, errores como valores). Una app Django nueva, **`cargas`** (modelos de la carga y sus archivos, `servicios.py`, `consultas.py`, vistas, API, trabajador). Las escrituras sobre resultados pasan por **funciones nuevas de `resultados/servicios.py`**, que siguen siendo el único lugar que aplica las transiciones de versión de [001]. El permiso de administrador y su historial quedan en **`cuentas`**.
- **Por qué**: respeta "una app por módulo" y "vistas: cargan → dominio → renderizan" (CLAUDE.md). Mantener las transiciones de versión en `resultados/servicios.py` evita una segunda implementación de las reglas de [001] RN-16, RN-17 y RN-23 (FR-012: sin información paralela).
- **Descartado**: poner la carga dentro de `extracciones` (rompe [002] RN-41 y la prueba estructural de imports: la extracción nunca escribe en `resultados`); escribir directamente los modelos de `resultados` desde `cargas` (duplica reglas de estado).

## R-02 — Gramáticas de las versiones 1.0, 2.0 y 3.0 (reconstrucción)

La spec (Dependencias) exige reconstruir con certeza las versiones 1.0 y 2.0, que `csv.md` describe solo por diferencia con la 3.0. **No hay archivos 1.0 ni 2.0 guardados**: las 7 extracciones de `db.sqlite3` y las 21 de `e2e.sqlite3` son 3.0, y el historial de git tiene un único commit de [002] (43976b7). La reconstrucción sale de `csv.md` (notas de versión), la spec de [002] (D-08, D-15, D-16, D-19, D-22, RN-20, AC-3.14), [002] data-model.md y [002] tasks.md (T023, T032, T056, T094, T104).

| Aspecto | 1.0 | 2.0 | 3.0 | Certeza |
|---------|-----|-----|-----|---------|
| Columnas | 26: las 20 primeras de la 3.0, `se_acumula_segun_fuente` (21), `importe_trasladado` (22), `datos_sin_corroborar`, `procedencia`, `discrepancias`, `observaciones` | 27: las de la 1.0 + `numeros_pozo_extra` (27) | 25 ([002] csv.md) | Alta: csv.md dice "antes 21 y 22" y "columna 27" |
| `version_contrato` | `1.0` | `2.0` | `3.0` | Alta (T056) |
| `modalidad` | Nombres de [001]: `Tradicional – Primer Sorteo`, `Tradicional – La Segunda`, `Revancha`, `Siempre Sale`, `Premio Extra`, `No disponible` | D-15: `Tradicional`, `La Segunda`, `Revancha`, `Siempre Sale`, `Pozo Extra`, `No disponible` | Igual que 2.0 | Alta (AC-3.1 original, quickstart de [002] § 87) |
| `importe_individual` de una vacante | `No corresponde` | `0.00` con `importe_individual: Calculado: sin ganadores` | Igual que 2.0 | Alta ([002] data-model "NO_CORRESPONDE: importe individual de una categoría vacante"; T047 AC-3.14) |
| `pozo_destinado` con ganadores sin pozo publicado | `No disponible` | Calculado (importe individual × ganadores) | Igual que 2.0 | Alta (D-16 lo introduce con la 2.0) |
| Tramos `Calculado` en `procedencia` | No existen | Sí | Sí | Alta (csv.md: "desde la versión 2.0") |
| Dato con discrepancia que no es un importe | `Sin determinar` en su columna | Valor de la fuente prioritaria | Igual que 2.0 | Alta (csv.md: "desde la versión 2.0") |
| `se_acumula_segun_fuente` | `Sí` · `No` · `No disponible` (D-08: "sí, no o no disponible") | Igual | — | **Media**: no consta si podía ser `Sin determinar` |
| `importe_trasladado` | Siempre `No disponible` (T023, T032) | Igual | — | **Media**: lo dicen las tareas, no el contrato |

- **Decisión**: implementar las tres gramáticas como tablas declarativas en `dominio/carga/gramaticas.py` (columnas, valores posibles por columna, nombre de modalidad → `Modalidad`) y llevar cada fila, sea de la versión que sea, a una **fila normalizada única** antes de interpretarla. Las columnas 21 y 22 de la 1.0 y la 2.0 se **validan y se ignoran** (D-22: no se cargan). Para no rechazar archivos válidos por una reconstrucción incompleta, en esas dos columnas se acepta además `Sin determinar` (son columnas que no se cargan). Queda para confirmar en **P-01**.
- **Correspondencia de `No corresponde`** (spec, Relación con [002]): en `numero_1`…`numero_6` de Pozo Extra es lo esperado y no se carga (RN-03); en `importe_individual` de la 1.0 se carga como "no disponible" del modelo de [001] (`NULL`), **nunca como 0** (NFR-006). En cualquier otra columna de valor es un error de fila (RN-14).
- **Pruebas**: archivos de muestra 1.0 y 2.0 armados a mano según esta tabla en `tests/fixtures/cargas/`, y archivos 3.0 generados con `dominio.extraccion.archivo_csv.generar_csv` (así la prueba se rompe si [002] cambia el contrato sin subir la versión).

## R-03 — Lectura estricta del archivo (RN-14, RN-15)

- **Decisión**: `leer_archivo(nombre, contenido: bytes) -> ArchivoLeido | ArchivoIlegible`, que comprueba en este orden los motivos cerrados de RN-15: (1) extensión `.csv` (sin distinguir mayúsculas); (2) tamaño ≤ 5 MB; (3) UTF-8 estricto y sin BOM; (4) todo fin de línea es `\r\n` (ningún `\n` ni `\r` sueltos fuera de comillas); (5) al menos una fila después del encabezado; (6) el encabezado coincide **exactamente** con el de una versión (nombres y orden); (7) la `version_contrato` de las filas es `1.0`, `2.0` o `3.0` y coincide con la del encabezado (si **todas** las filas difieren es motivo de archivo; si solo algunas, error de esas filas); (8) al menos una fila interpretada. El análisis usa el módulo `csv` (`newline=""`, `strict=True`) sobre el texto decodificado, como la escritura de [002] R-09.
- **Errores de fila (RN-14)**: cantidad de columnas distinta, columna de valor vacía, valor fuera de los posibles, versión distinta, fila repetida (sorteo, modalidad, categoría: **las dos** filas se informan y esa categoría no se carga) y celda peligrosa sin apóstrofo (`=`, `+`, `-`, `@`, `\t`, `\r` al comienzo). El apóstrofo de protección se quita antes de interpretar. Ninguna celda se evalúa: los valores se comparan con listas cerradas o se convierten con `int`/`Decimal` sobre patrones estrictos (`^\d{2}$`, `^\d+$`, `^\d+\.\d{2}$`).
- **Número de fila**: el de la línea del archivo contando el encabezado como fila 1 (lo que ve el administrador si abre el archivo en una planilla). Los textos de error citan el valor recortado a 40 caracteres.
- **Descartado**: detectar la versión por la columna `version_contrato` de la primera fila (no distingue un encabezado alterado); tolerar `\n` o BOM (el contrato los excluye y la spec los lista como motivos de rechazo).

## R-04 — Interpretación por sorteo (RN-01 a RN-13)

- **Decisión**: `interpretar(filas) -> list[SorteoArchivo]` agrupa las filas normalizadas por `sorteo_numero` y aplica las reglas de la spec a cada modalidad y categoría, produciendo, por sorteo: fecha (`Dato`), estado del archivo, modalidades informadas, números por modalidad (`Dato` de un conjunto de seis), datos por categoría (`Dato` de [002] más sus metadatos), advertencias y errores por sorteo. La tabla completa de correspondencias está en [contracts/carga.md](contracts/carga.md) § 3. Se reutilizan `Dato`, `Valor`, `NO_DISPONIBLE`, `NO_CORRESPONDE`, `SIN_DETERMINAR` de `dominio/extraccion/tipos.py` (lectura; no se modifica [002]).
- **Datos del sorteo distintos entre filas** (fecha, estado, combina fuentes, sin corroborar o motivos): todas las filas del sorteo son errores y el sorteo no se carga (casos límite).
- **Seis números distintos entre filas de una modalidad**: el bloque de números de esa modalidad no se carga (error por sorteo).
- **Descartado**: interpretar fila por fila contra la base (mezcla dominio e infraestructura y no permite la revisión previa sin escrituras).

## R-05 — Decisión por bloque con una instantánea del estado (RN-11, RN-12, RN-16)

- **Decisión**: función pura `planificar(sorteo: SorteoArchivo, actual: EstadoSorteoActual | None) -> PlanSorteo`. `EstadoSorteoActual` es una instantánea, armada por `cargas/consultas.py`, con la fecha registrada, las modalidades aplicables y, por bloque, los valores y el estado de la versión en trabajo y de la publicada vigente (y la marca "En revisión"). El plan dice, por bloque: `SIN_CAMBIOS`, `CREAR_BORRADOR`, `REEMPLAZAR_EN_TRABAJO` (con la advertencia "Reemplaza un borrador en preparación"), `CREAR_CORRECCION` o `NO_CARGAR` (con su motivo), más el estado resultante (`BORRADOR` u `OBSERVADO` con su motivo), los valores a escribir, los datos **conservados de la versión anterior**, la fuente (R-12) y los metadatos (R-10). La **misma función** produce la revisión previa (sin escribir) y decide la carga al confirmar (con el estado de ese momento), así la revisión y el resultado no pueden divergir por código distinto.
- **Comparación "idéntico a la versión más reciente"** (RN-16): se comparan los **valores** que se escribirían (después de conservar los publicados) con los de la versión en trabajo si existe, o con la publicada si no. Los metadatos y el estado no cuentan: si los valores coinciden, el bloque queda "Sin cambios" y no se escribe nada (ni versión ni `RegistroCambio`).
- **Validaciones de [001]**: los valores de premios se pasan por `dominio.consistencia.revisar_premios` (sin la fuente). Un bloqueante distinto de `SIN_FUENTE` deja el dato "no disponible" y el bloque Observado con ese motivo (RN-05, RN-12). Los números se validan con `dominio.numeros.validar_extraccion`.
- **Descartado**: decidir con consultas sueltas dentro de la transacción (no reutilizable para la revisión previa).

## R-06 — Revisión previa dentro de la solicitud, sin tocar resultados (FR-007, NFR-004)

- **Decisión**: al enviar los archivos (POST), la vista guarda la carga en estado **En revisión** con cada archivo **tal como se subió** (R-14), calcula la revisión de cada archivo (lectura + interpretación + `planificar` contra una instantánea leída **en una sola consulta con `prefetch_related`** para todos los números del lote) y la guarda en el archivo (`ArchivoCargado.revision`, JSON). Redirige (303) a la página de la carga, que solo lee lo guardado. **Nada se escribe en `resultados`**.
- **Orden y sorteos repetidos entre archivos** (RN-17): el orden es el de selección en el formulario (`request.FILES.getlist` lo conserva). Cada archivo se revisa contra el estado actual de la base, **no** contra lo que cargaría un archivo anterior del lote; la revisión advierte "El sorteo N figura también en <archivo>" y el resumen final refleja lo que ocurrió de verdad.
- **Vencimiento y sesión** (FR-015, Supuestos): una carga En revisión guarda `vence_en = creada_en + 60 min` y el resumen de la clave de sesión (SHA-256 de `session_key`). Solo la ve y la confirma **la misma sesión** de quien la subió; con otra sesión (por ejemplo, después de volver a ingresar, que rota la clave) responde como inexistente (404) y el administrador vuelve a elegir los archivos. Las cargas vencidas se **eliminan** (con sus archivos) al listar o subir y en cada vuelta del trabajador (R-07); una carga confirmada nunca vence ni se elimina.
- **Rendimiento** (SC-008): un archivo anual tiene unas 940 filas (≈ 104 sorteos × 9 categorías); leerlo, interpretarlo y planificarlo son operaciones en memoria de milisegundos; la instantánea son 3 consultas. Se fija una prueba de rendimiento con un archivo de 1,1 MB generado con `generar_csv` (umbral: 30 s; objetivo medido < 5 s).
- **Descartado**: revisar en el trabajador (la revisión previa debe verse "antes de guardar" y su espera no aporta); guardar la revisión solo en la sesión (50 MB de archivos no caben en la sesión).

## R-07 — Confirmación procesada por un trabajador propio: `manage.py procesar_cargas`

- **Decisión**: confirmar pasa la carga a **En curso** (una transición idempotente: confirmar dos veces deja la misma carga) y redirige a su página, que muestra el **avance por archivo** con el mismo componente y el mismo sondeo que las extracciones ([003] HU-03: HTMX cada 3 s en Django, TanStack Query en Next.js; sin scripts, al recargar). Un proceso nuevo, **`manage.py procesar_cargas`** (una sola instancia, `--una-vez` para pruebas), toma las cargas En curso por orden de confirmación, procesa sus archivos en orden y reanuda lo que quedó a medias: un archivo interrumpido se vuelve a procesar entero (R-08). En cada vuelta elimina las revisiones vencidas.
- **Por qué un proceso aparte y no `procesar_extracciones`**: el trabajador de [002] tiene una sola instancia por el ritmo por sitio y una extracción puede durar horas; una carga en la misma cola esperaría detrás. Un proceso aparte usa el mismo patrón ("la base como cola", CLAUDE.md [002]) sin tocar el de [002].
- **Por qué no dentro de la solicitud**: un lote de 20 archivos puede superar el tiempo de espera de gunicorn y del enrutador; FR-017 pide justamente poder irse y volver. Con un solo camino (siempre el trabajador) no hay dos implementaciones que probar.
- **Costo**: un servicio más en el despliegue (mismo binario, otro comando), registrado en "Seguimiento de complejidad" del plan.
- **Descartado**: hilos dentro de gunicorn (se pierden al reiniciar y no se reanudan); procesar en la solicitud cuando el lote es chico y en el trabajador cuando es grande (dos caminos).

## R-08 — Atomicidad, concurrencia y pérdida del permiso

- **Archivo a archivo**: cada archivo se procesa en **una transacción**: o se aplica entero o nada (caso límite "pierde el permiso mientras carga": sin carga parcial). El fallo de un archivo se registra y se sigue con el siguiente (FR-009).
- **Sorteo a sorteo dentro del archivo**: el sorteo existente se bloquea con `select_for_update` sobre sus `ModalidadConcurso` (como hacen todas las operaciones de [001]); un sorteo nuevo se crea y, si otra operación lo creó en el medio (`IntegrityError` por número único), se vuelve a planificar como existente dentro de un `savepoint`. Así "dos administradores cargan el mismo sorteo a la vez" termina con una carga esperando a la otra y nunca con dos versiones en trabajo (las restricciones únicas parciales de [001] lo garantizan además en la base).
- **Permiso**: antes de cada archivo, dentro de su transacción, se relee la cuenta que confirmó con `select_for_update`; si ya no es administradora, ese archivo y los siguientes quedan "No se pudo cargar" con el motivo de **P-03** y la carga termina. Como la quita del permiso (R-15) también bloquea esa fila, una quita que llega a mitad de un archivo espera a que termine y el siguiente ya no se procesa. La página de la carga responde a esa cuenta con [001] AC-2.12 (403), porque cada vista verifica el permiso.
- **SQLite** (pruebas y E2E): `select_for_update` no tiene efecto, pero las escrituras se serializan a nivel de base; la prueba de concurrencia de dos cargas corre en el CI contra PostgreSQL 16, como en [003].

## R-09 — Escritura en resultados y registro de cambios (FR-012, FR-013, FR-026)

- **Decisión**: dos funciones nuevas en `resultados/servicios.py`:
  - `crear_concurso_desde_archivo(autor, numero, fecha, modalidades, origen)`: las mismas validaciones de `crear_concurso` (incluida [001] RN-13 para Premio Extra) y el `RegistroCambio` `CREAR_CONCURSO` con `origen`.
  - `cargar_bloque_desde_archivo(autor, mc, bloque, plan_bloque, origen)`: aplica la acción del plan (crear borrador, reemplazar los valores de la versión en trabajo, o crear una corrección con `es_correccion=True` y `motivo_correccion` "Carga desde el archivo <nombre>"), fija el estado (Borrador u Observado con su motivo), la fuente (R-12) y guarda el `OrigenVersion` (R-10). Registra un `RegistroCambio` con la acción nueva **`CARGAR_DESDE_ARCHIVO`** ("Cargar desde archivo"), `valor_anterior` (los valores de la versión más reciente) y `valor_nuevo`.
- **`RegistroCambio.origen`** (JSON nuevo, nulo para todo lo anterior): `{"carga": id, "archivo": nombre, "version_contrato": "3.0"}`. Se completa en la carga y también al **publicar** una versión que tiene origen, para que el historial muestre "desde qué archivo" junto a "qué versión sustituyó a cuál" (AC-5.2). Sigue siendo de solo agregado; nunca se filtra por su contenido (sin funciones exclusivas de un motor).
- **Descartado**: una clave foránea de `RegistroCambio` a la carga (dependencia circular entre migraciones de `resultados` y `cargas` para un dato que solo se muestra); escribir el archivo en `motivo` (mezcla el motivo de la corrección con el origen).

## R-10 — Origen de una versión y metadatos por dato (RN-10, FR-018, FR-025)

- **Decisión**: modelo `resultados.OrigenVersion`, uno por versión cargada desde un archivo (uno a uno con `VersionNumeros` o con `VersionPremios`), con el `ArchivoCargado` de procedencia, quién y cuándo cargó, los metadatos del sorteo (`sorteo_estado`, `sorteo_motivos`, `sorteo_combina_fuentes`, `sorteo_sin_corroborar`) y, **por dato**, el valor que traía el archivo, la procedencia (tramos), la discrepancia, las observaciones, la marca de sin corroborar, el cálculo (tramo `Calculado`) y la marca **"Conservado de la versión anterior"**. Vive en `resultados` porque es una propiedad de la versión y lo leen el panel y la publicación; **las consultas públicas no lo leen** (prueba estructural, R-20).
- **Versión en trabajo reemplazada por otro archivo** (RN-11 b): se reemplazan los valores **y** el origen (el historial guarda los anteriores).
- **Edición manual después de la carga**: el origen se conserva, pero el panel muestra los metadatos de un dato **solo si su valor actual sigue siendo el que traía el archivo**; un dato cambiado a mano se muestra sin la procedencia del archivo (sería falso atribuírsela, Const. IX). Ver **P-02**.
- **Claves de dato**: `numeros`; en premios, `aciertos_categoria_ganadora`, `sin_ganadores` y `{CATEGORIA}.{campo}` (`PRIMER.ganadores`, `UNICO.importe_individual`, …), con los nombres internos de [001].

## R-11 — Revisión, comparación y publicación (FR-019, FR-020, AC-2.3, AC-2.4)

- **Comparación lado a lado**: la página de revisión para publicar ([001] `…/{bloque}/publicar/`) y el panel del sorteo muestran, para todo bloque con origen que tiene una versión publicada vigente, una tabla "Publicado vigente | Nuevo" por dato, con los cambios señalados por **texto** ("Cambia") además del color ([003] RN-12).
- **"Se pierde un dato publicado: <dato>"**: `revisar_para_publicar` agrega esa **advertencia** cuando la versión a publicar tiene origen y deja `NULL` un dato que la publicada vigente tiene. Se confirma con el mismo control de advertencias de [001] RN-17 ("Confirmo las advertencias"), que ya exige la confirmación expresa. Las publicaciones sin origen (carga manual) no cambian.
- **Publicar** no cambia de reglas: las condiciones de [001] RN-17 (fuente registrada, cotejo, sin bloqueantes) siguen igual; una versión Observada no se publica hasta resolver la observación.

## R-12 — Fuente registrada del bloque (RN-09)

- **Decisión**: `fuente_descripcion` = los nombres de sitio distintos que aparecen en los tramos de `procedencia` de los datos del bloque, en el orden de prioridad de [002] (`ORDEN_FUENTES`), separados por ", " (por ejemplo, "numerosganadores.com.ar, quiniya.com.ar"); `fuente_fecha_consulta` = la fecha (en America/Argentina/Buenos_Aires) de la consulta más reciente de esos tramos. Los tramos `Calculado` no aportan fuente. Sin ningún tramo con fuente, el bloque queda sin fuente y [001] impide publicarlo hasta que un administrador la registre.
- **Por qué**: `fuente_fecha_consulta` es `DateField` en [001]; la hora exacta queda en la procedencia guardada en el origen.

## R-13 — Límites de tamaño (FR-016, AC-1.11)

- **Decisión**: límites como constantes en `dominio/carga/limites.py` (`MAX_BYTES_ARCHIVO = 5 MiB`, `MAX_ARCHIVOS = 20`, `MAX_BYTES_LOTE = 50 MiB`; 1 MB = 1.048.576 bytes, como lo muestra el sistema operativo).
  - **Antes de leer el cuerpo**: la vista no puede hacerlo, porque `CsrfViewMiddleware` lee `request.POST` (todo el cuerpo multipart) antes de llamarla y Django Ninja lee los `File(...)` antes de llamar a la operación. Lo hace el middleware **`quini6.limite_cuerpo.LimiteCuerpo`**, al final de `MIDDLEWARE`: su entrada corre antes de todos los `process_view` (también el de CSRF), con la sesión y la cuenta ya disponibles. Solo en `POST /administracion/cargas/` y `POST /api/v1/admin/cargas/`, si `CONTENT_LENGTH` supera `MAX_BYTES_LOTE + MARGEN_FORMULARIO` (50 MiB + 1 MiB para los campos y separadores del formulario), responde **sin tocar el cuerpo**: en la ruta HTML llama a la vista `cargas.views.lote_excedido` (`administrador_requerido`, `no_store`, **sin** `@reanudable`, así que sin sesión no firma el POST), que responde el formulario con "El lote supera el máximo de 20 archivos o 50 MB" (200); en la API, Problem Details 413 con la clave `carga.lote_excedido`. Nada se procesa ni se guarda. Un pedido sin `Content-Length` lo limita el enrutador.
  - Después de recibir los archivos, verifica cantidad, tamaño de cada uno y total, con los dos textos de AC-1.11; con un archivo de más, **ningún** archivo del lote se procesa (AC-1.11: "sin que el lote se procese").
  - `DATA_UPLOAD_MAX_NUMBER_FILES = 100` (el valor de Django, explícito): más de 100 archivos los rechaza Django antes de la vista (400); entre 21 y 100 se ve el texto de AC-1.11.
  - Enrutador: `request_body max_size 53MiB` solo en las rutas de carga; si se supera, Caddy responde 413 con una página estática (`infra/lote-excedido.html`) que muestra el mismo texto del catálogo y un enlace a "Cargar sorteo". Next.js: `serverActions.bodySizeLimit: "53mb"`. 53 MiB = lote de 50 MiB + 1 MiB de margen del formulario + 2 MiB de redondeo. **Unidades**: Caddy lee `MB` como decimal (52 MB = 52.000.000 bytes, menos que los 52.428.800 bytes del lote máximo) y `MiB` como binario; Next.js lee `mb` como binario. Un lote de exactamente 50 MiB pasa por los tres.
  - **Con scripts**, la validación previa de [003] FR-030 muestra los mismos textos antes de enviar, sin subir nada.
- **Descartado**: dejar el límite solo en Django (un lote enorme llegaría entero al servidor antes de rechazarse).

## R-14 — Conservación de los archivos (FR-015, AC-5.4, NFR-005)

- **Decisión**: el contenido se guarda **en la base**, en `ArchivoCargado.contenido` (`BinaryField`), byte a byte como llegó, **también** si no es UTF-8 o no se pudo cargar. Se descarga desde `GET /administracion/cargas/{id}/archivos/{orden}/` (nivel Admin, siempre atendida por Django como el CSV de [002]) con `Content-Type: text/csv; charset=utf-8`, `Content-Disposition: attachment` con el nombre original (`filename` ASCII saneado y `filename*` UTF-8), `X-Content-Type-Options: nosniff` y `Cache-Control: no-store`: nunca se muestra como página.
- **Por qué**: [002] ya guarda su CSV en la base (`Extraccion.archivo_csv`); no agrega almacenamiento de archivos, volúmenes ni dependencias, y PostgreSQL y SQLite lo soportan igual. Volumen esperado: un lote anual por vez, ~1 MB.
- **Nombre original**: se guarda recortado a 255 caracteres y sin componentes de ruta (`os.path.basename` sobre `/` y `\`). Solo se usa para mostrarlo (escapado) y para la descarga.
- **Descartado**: `FileField`/`MEDIA_ROOT` (otra infraestructura que respaldar y servir con permisos), guardar como texto (no conserva un archivo que no es UTF-8).

## R-15 — Permisos desde la pantalla (HU-04, RN-18 a RN-20)

- **Decisión**: `cuentas/servicios.py` suma `otorgar_permiso(autor, correo)` y `quitar_permiso(autor, cuenta)`, que devuelven el resultado o un error como valor (`NO_EXISTE`, `YA_ES_ADMIN`, `NO_ES_ADMIN`, `ULTIMO_ADMIN`). La quita, dentro de una transacción, **bloquea con `select_for_update` todas las cuentas administradoras en orden de id**, cuenta las que quedan y rechaza si la quita dejaría cero: dos quitas simultáneas se serializan y la segunda ve una sola cuenta (RN-18, SC-007). Cada cambio agrega un `CambioPermiso` de solo agregado (RN-19). Los comandos `otorgar_admin` y `quitar_admin` usan los mismos servicios con autor "consola" (`autor=None`) y la quita por consola respeta RN-18 (AC-4.8).
- **Efecto inmediato** (FR-023): `administrador_requerido` y la API leen `es_administrador` de la cuenta en cada solicitud (Django carga la cuenta desde la base en cada pedido); no hay caché del permiso. Next.js pide `GET /api/v1/sesion/` en cada página, así el menú deja de mostrar "Administración" en la siguiente consulta.
- **Quitarse el propio permiso** (AC-4.6): tras confirmar, 303 a la página de inicio con el aviso del catálogo.
- **Confirmación**: página GET + POST → 303 con aviso, como la eliminación de [002] (menú ⋮ con `<details>` y `ConfirmDialog` en Next.js como mejora).
- **Descartado**: guardar el historial en `RegistroCambio` (exige un sorteo; la spec, Supuestos, lo deja al plan); grupos o permisos de `django.contrib.auth` (otro mecanismo para un único rol, [001] RN-37).

## R-16 — Navegación en dos niveles y ruta de navegación (HU-03, FR-001 a FR-005)

- **Decisión**: ruta nueva `/administracion/` (pantalla de entrada con dos tarjetas de igual apariencia); el enlace "Administración" del encabezado pasa a apuntar ahí en las dos interfaces. "Administrar sorteos" **es** el listado actual `/administracion/concursos/` (Supuestos), con el título nuevo y los botones "Extraer sorteo" (→ `/administracion/extracciones/`) y "Cargar sorteo" (→ `/administracion/cargas/`) con la **misma variante** de `ui/variantes.json`; se retira el enlace pequeño. La carga manual de [001] (`/administracion/concursos/nuevo/`) se ofrece dentro de "Cargar sorteo".
- **Ruta de navegación** (AC-3.5): [003] solo tiene el camino de regreso de un nivel (`BackLink`). Se agrega un componente **`RutaNavegacion`** en las dos interfaces con el mismo marcado (`<nav aria-label="Ruta de navegación"><ol>…</ol></nav>`, el último nivel con `aria-current="page"`, separadores `›` ocultos al lector) en todas las pantallas bajo `/administracion/` ([contracts/componentes.md](contracts/componentes.md)). Los `BackLink` existentes ("← Sorteos") se conservan.
- **Sección activa**: `quini6/navegacion.py` ya asigna todo `/administracion/` a "Administración"; no cambia.

## R-17 — API v1 y Next.js (FR-027, FR-028, [003] R-16 a R-19)

- **Contrato primero**: las operaciones nuevas están en [contracts/api.md](contracts/api.md) y se aprueban antes de implementarlas; después, `exportar_contratos` y `npm run api:tipos -w frontend`.
- **Subida de archivos desde Next.js**: el formulario usa una **Server Action** con `<input type="file" multiple>`, que funciona sin scripts (el navegador envía `multipart/form-data` a la acción). La acción reenvía los archivos a `POST /api/v1/admin/cargas/` como `multipart/form-data`: `apiServidor()` gana un modo multipart que serializa el `FormData` con `new Response(formData)` para obtener el cuerpo completo, su `Content-Type` con el separador y el `Content-Length` (requisito de [003] para el reenvío con la cookie de sesión). Django Ninja recibe `archivos: list[UploadedFile] = File(...)`.
- **Nombres de archivo elegidos** (AC-1.1): con scripts, `SelectorArchivos` lista cada nombre debajo del campo; sin scripts, el navegador muestra su propio control y la revisión previa lista cada archivo con su nombre (AC-1.13).
- **Permisos**: ninguna página de Next.js decide permisos; la entrada `/administracion/` pide `GET /api/v1/admin/inicio/` (nivel A) y presenta su `403`/`401`, igual que las demás.
- **Descartado**: subir desde el navegador directo a la API con `fetch` (no funciona sin scripts).

## R-18 — Enrutador y conmutación ([003] R-20, R-27, R-28)

- **Decisión**: las pantallas nuevas se construyen en Django y en Next.js desde el inicio (FR-027) y se conmutan juntas como **pantalla 7** del orden de [003] R-27, con su franja, 14 días de estabilización y aprobación del responsable. Patrones que se agregan a `QUINI6_RUTAS_NEXT`: `/administracion/` (exacto), `/administracion/cargas/`, `/administracion/cargas/*`, `/administracion/permisos/`, `/administracion/permisos/*`. Regla 1 (siempre Django): se agrega `/administracion/cargas/*/archivos/*` (descarga). Los cambios en "Administrar sorteos" siguen a la pantalla 6 de [003].
- Los formularios de Django llevan `?_interfaz=django` (`{% accion_formulario %}`), también el de subida.

## R-19 — Textos (FR-029, NFR-008)

- **Decisión**: todos los textos nuevos entran al catálogo `dominio/mensajes.py` con las claves de [contracts/mensajes.md](contracts/mensajes.md) (`adm.*`, `carga.*`, `permisos.*`), con la redacción de la spec donde la spec la cita. Los textos que la spec no cita y el plan necesita van marcados ‡ y se aprueban con **P-03**. Los textos de error por fila llevan variables (`{fila}`, `{columna}`, `{valor}`); el valor citado se escapa al mostrarlo y se recorta (R-03).

## R-20 — Pruebas

- **Dominio** (`tests/unit/carga/`): gramáticas 1.0, 2.0 y 3.0; cada motivo de RN-15; cada error de RN-14; RN-01 a RN-13 caso por caso; `planificar` para RN-11 (a) a (d), conservados, RN-16 y RN-17; SC-003 (ningún desconocido como 0 ni vacante) con un archivo que contiene cada estado.
- **Integración** (`tests/integration/test_004_*.py`): recorridos de HU-01 a HU-05 en Django (revisión sin escrituras: se compara un volcado de `resultados` antes y después; AC-1.9/SC-004 sin versiones nuevas; AC-1.10 reenvío; pérdida del permiso entre archivos; vencimiento a los 60 minutos con el reloj fijado), `procesar_cargas --una-vez`, publicación y visibilidad pública (AC-2.6, SC-006), comandos con RN-18.
- **API** (`tests/api/`): cada operación, la matriz de acceso (P/U/A) y CSRF, el contrato OpenAPI.
- **Estructurales**: `extracciones` sigue sin importar `resultados` ni `jugadas` ([002] RN-41); las consultas públicas (`resultados/consultas.py` en su parte pública, `estadisticas`, `jugadas`) no leen `OrigenVersion`; `cargas` no escribe modelos de `resultados` sin pasar por `resultados.servicios`.
- **Rendimiento**: SC-008 con un archivo de 1,1 MB (R-06).
- **E2E**: un guion por historia (`e2e/recorridos/004-hu01-cargar.spec.ts` … `004-hu05-trazabilidad.spec.ts`) con `getByRole`/`getByLabel` y textos del catálogo, contra Django y detrás de Caddy contra Next.js, con y sin scripts, axe y 360 px (SC-009). Se ajustan los guiones de [003] que usan el enlace "Administración" (spec, Relación con [003]).
- **Concurrencia** (CI con PostgreSQL 16): dos quitas simultáneas (SC-007) y dos cargas del mismo sorteo.

---

## Puntos que requieren confirmación del responsable

**Resueltos el 25/11/2026**: el responsable aprobó P-01 a P-04 con la recomendación de la tabla (la columna "Si no se aprueba" queda como referencia).

| ID | Punto | Recomendación | Si no se aprueba |
|----|-------|---------------|------------------|
| **P-01** | Reconstrucción de las versiones 1.0 y 2.0 (R-02). Dos detalles tienen certeza media porque no hay archivos guardados de esas versiones: los valores posibles de `se_acumula_segun_fuente` (`Sí` · `No` · `No disponible`) y de `importe_trasladado` (siempre `No disponible`). | Aprobar la tabla de R-02 y aceptar además `Sin determinar` en esas dos columnas, que no se cargan (D-22). Si el responsable conserva algún archivo 1.0 o 2.0, agregarlo a `tests/fixtures/cargas/`. | Se ajusta la tabla de valores de esas columnas en `gramaticas.py`; el resto no cambia |
| **P-02** | Datos cambiados a mano después de la carga (R-10): el panel muestra la procedencia del archivo solo para los datos que conservan el valor del archivo. | Aprobar. | Opciones: mostrar siempre la procedencia (riesgo de atribuir al archivo un valor que no trajo) o quitar el origen de toda la versión al editarla |
| **P-03** | Textos ‡ que la spec no cita: revisión previa vencida, la cuenta perdió el permiso durante la carga, títulos y descripciones de las tarjetas, encabezados de las tablas, ayuda del selector de archivos y estados de la carga ([contracts/mensajes.md](contracts/mensajes.md)). | Aprobar la redacción propuesta. | Se cambia el texto en el catálogo; el comportamiento no cambia |
| **P-04** | Un proceso nuevo en el despliegue, `manage.py procesar_cargas` (R-07). | Aprobar. | Alternativa: procesar la carga dentro de la solicitud con un tope de archivos menor que 20 por lote (cambia D-02) |

---

# Ampliación (26/11/2026): HU-06 a HU-09 en "Administrar sorteos"

Decisiones para las páginas y filtros, la columna "Revisión", la publicación de los sorteos filtrados y la eliminación de sorteos (spec, sesiones del 26/11/2026; D-04 a D-07; RN-21 a RN-26). R-01 a R-20 siguen vigentes. Los puntos que necesitan la confirmación del responsable son **P-05 a P-07**, al final.

## R-21 — Filtros y páginas del listado (HU-06, RN-21, FR-030 a FR-032)

- **Decisión**: los filtros se validan y normalizan en una función pura nueva, **`dominio/filtros_sorteos.py`** (`leer_filtros(parametros) -> FiltrosSorteos | ErroresFiltros`, errores como valores con las claves del catálogo). Las fechas aceptan `AAAA-MM-DD` y `dd/mm/aaaa` con el mismo lector de fechas de [002]; los números son enteros positivos; desde > hasta es un error del campo "desde". Los parámetros viajan en la dirección (`?anio=&numero_desde=&numero_hasta=&fecha_desde=&fecha_hasta=&estado=&revision=&pagina=`), el formulario es `GET` y la paginación reutiliza `quini6/tablas.py` (`paginar`, `con_parametros`) con **`tamano=50`**: los enlaces conservan los filtros, cambiar un filtro quita `pagina` y una página fuera de rango muestra la última (AC-6.10, ya lo hace `paginar`). Con algún filtro inválido no se aplica ninguno y se muestran los errores junto a cada campo (FR-032).
- **"Año"** ofrece los años con sorteos (una consulta `dates("fecha_sorteo", "year")`), **"Estado"** los tres de [001] RN-19 y **"Revisión"** los cinco de RN-22.
- **Formulario plegable** (AC-6.11): `<details class="filtros">` con `<summary>` "Filtros" y la cantidad de filtros aplicados; el servidor lo dibuja `open` si hay filtros aplicados o con errores, en todos los anchos. Sin scripts funciona igual. No se usa `::details-content` porque no lo admiten todos los navegadores.
- **"Volver a sorteos"** (AC-6.7): la vista del sorteo recibe la dirección del listado en `?volver=` (solo se acepta una ruta relativa bajo `/administracion/concursos/`, para que no sirva de redirección abierta) y el `BackLink` la usa. El botón "Atrás" y la recarga funcionan por los parámetros GET.
- **Descartado**: filtros guardados en la sesión (no se comparten ni sobreviven a una dirección copiada); paginar en el navegador (no funciona sin scripts).

## R-22 — Rendimiento del listado con 1.000 sorteos (NFR-009)

Hoy el listado precarga todas las versiones y categorías de **todos** los sorteos (`con_versiones`) y calcula todo en Python. Con 1.000 sorteos son ≈ 40.000 filas, y la columna "Revisión" sumaría varias consultas por bloque.

- **Decisión, en dos pasos**:
  1. **Resumen por bloque con dos consultas planas** (`values()` sobre `VersionNumeros` y `VersionPremios`, más `ModalidadConcurso`): por sorteo, qué bloques tiene, su estado y su marca "En revisión". Con eso se calculan la **completitud** (RN-19) y si el sorteo tiene **bloques pendientes**, sin precargar categorías. Los filtros de año, número y fecha van a la base antes de ese paso.
  2. **Evaluación completa solo de los sorteos con bloques pendientes que hace falta mostrar o filtrar**: los de la página o, si se filtra por "Revisión", todos los que tienen pendientes (un sorteo sin pendientes es "Sin pendientes" sin evaluarlo). Esos sorteos se precargan en bloque (versiones, categorías, `OrigenVersion` y versiones publicadas) y se evalúan sin consultas adicionales por bloque (R-23).
- Después de publicar un año, casi todos los sorteos quedan sin pendientes, y el costo baja con el uso.
- **Índices**: `(estado)` en `VersionNumeros` y `VersionPremios` si la medición lo pide; `Concurso` ya ordena por `(-fecha_sorteo, -numero)`.
- **Medición**: una prueba de rendimiento con 1.000 sorteos verifica ≤ 2 s por página con y sin el filtro "Revisión", y ≤ 15 s para preparar un lote de 500 sorteos (NFR-009), en dos escenarios: 300 con pendientes y **el 100 % con pendientes**. Este segundo es el **peor caso** y el habitual del responsable: cargar cinco archivos anuales antes de publicar (hallazgo H1 de `/speckit-analyze`). Con el filtro "Revisión" obliga a evaluar completos todos los sorteos (≈ 8.000 bloques), por lo que la precarga en bloque de R-23 no admite consultas por bloque. Si la medición no cumple, se consulta al responsable antes de cambiar NFR-009 o el diseño. Corre con SQLite en `pytest` y se repite contra PostgreSQL 16 en el CI.
- **Descartado**: guardar la situación de revisión en una columna (CLAUDE.md: lo calculado se calcula en cada consulta, y se desincronizaría con cada edición); una vista materializada (exclusiva de un motor).

## R-23 — Una sola evaluación por bloque para el listado y la publicación (RN-22, AC-7.6, SC-013)

- **Decisión**: se separa `resultados.servicios.revisar_para_publicar` en dos partes:
  - un **contexto precargado** del bloque (`ContextoRevision`: números actuales de las otras modalidades, versión publicada vigente, si tiene origen y sus datos "Sin corroborar"), que arma `resultados/consultas.py` en bloque para muchos sorteos o de a uno para la publicación individual;
  - una función pura nueva, **`dominio/revision_sorteo.py`**: `evaluar_bloque(estado, bloqueantes, advertencias, sin_corroborar) -> EvaluacionBloque` y `situacion(evaluaciones) -> SituacionRevision`, con la prioridad de RN-22 (Con errores bloqueantes › Requiere publicación individual › Con advertencias › Listo para publicar › Sin pendientes) y la cantidad de bloques en esa situación.
- `revisar_para_publicar(version)` sigue con la misma firma y el mismo resultado para la publicación individual: arma el contexto de un bloque y llama a las mismas funciones de `dominio/consistencia.py`. Así el listado, la confirmación del lote y la publicación usan **el mismo código** (SC-013). Una prueba recorre sorteos de prueba con cada caso y verifica que coincidan.
- **Clasificación de las advertencias por código** (ya existen como `Observacion(codigo, texto)`): `PERDIDA_DATO` → "Requiere publicación individual"; las demás de [001] RN-22 → "Con advertencias". `OBSERVADO`, `NO_BORRADOR` y los bloqueantes de RN-22 (incluida la falta de fuente) → "Con errores bloqueantes".
- **"Sin corroborar"** (RN-12): la publicación individual no lo exige confirmar (AC-2.2), pero la columna lo cuenta como advertencia y el lote lo publica solo con "Confirmo las advertencias listadas" (RN-23 b). Por eso un sorteo "Con advertencias" solo por datos sin corroborar se publica desde el sorteo sin confirmar advertencias. No contradice AC-7.6, que solo exige coincidencia para los bloqueados y los listos.

## R-24 — Publicación de los sorteos filtrados (HU-08, RN-23, FR-034 a FR-037)

Sigue el mismo patrón de la carga (R-06, R-07): preparar → confirmar → procesar en el trabajador.

- **Preparar** (`POST /administracion/concursos/publicaciones/` con los filtros vigentes): el botón "Publicar sorteos filtrados" es un formulario POST con los filtros como campos ocultos. Crea un **`PublicacionLote` en estado `PREPARADA`** con una fila **`BloqueLote`** por cada bloque pendiente de los sorteos filtrados. Cada fila guarda la versión evaluada, una **instantánea** (`estado` y `actualizada_en` de la versión), su clase (`PUBLICAR`, `CON_ADVERTENCIAS` o `FUERA` con sus motivos) y las advertencias a mostrar. Redirige con 303 a la confirmación. **No escribe en resultados**: el "consulta de confirmación que no modifica nada" de NFR-010 se refiere a los datos de resultados, igual que la revisión previa de la carga.
- **Confirmar** (`GET /administracion/concursos/publicaciones/{id}/`): muestra los filtros, los conteos, lo que queda fuera y las advertencias. Si no hay filtros, el aviso destacado de RN-23 (g). Tiene las casillas `cotejo` (obligatoria) y `advertencias` (opcional; sin marcarla, los `CON_ADVERTENCIAS` pasan a `FUERA` con el motivo "Advertencias sin confirmar"). El `POST …/{id}/confirmar/` (idempotente: `clave_idempotencia` de [003] y estado del lote) lo pasa a `EN_CURSO`.
- **Vencimiento**: un lote `PREPARADA` vence a los **60 minutos** y lo elimina el trabajador en cada vuelta, como las revisiones de carga. Está ligado a la sesión que lo preparó (hash de la clave de sesión, como `Carga.sesion`).
- **Procesar** (trabajador, **P-05**): por cada `BloqueLote` pendiente, en **una transacción por bloque**:
  1. bloquea la modalidad (`_bloquear_mc`, como `publicar`);
  2. verifica que el autor siga siendo administrador (si no, marca el resto `FUERA` con "La cuenta perdió el permiso de administrador" y termina el lote);
  3. verifica que la versión siga existiendo, en el mismo `estado` y con la misma `actualizada_en` (si no, `FUERA` "Cambió después de la confirmación", RN-23 d);
  4. llama a **`servicios.publicar(autor, version, advertencias_confirmadas, cotejo_confirmado, origen_lote=lote)`**, que vuelve a aplicar [001] RN-17 completo. Si aparecen bloqueantes nuevos, o una advertencia `PERDIDA_DATO`, el bloque va a `FUERA` con su motivo y nunca se publica.
- **Registro**: cada publicación del lote genera el mismo `RegistroCambio` que la individual (`PUBLICAR` o `PUBLICAR_CORRECCION`). En `origen` lleva `{"publicacion_lote": id}`, que el historial muestra como "Publicación de sorteos filtrados" (AC-8.11). `origen` ya es solo para administración (CLAUDE.md, [004] P-02).
- **Avance y resumen** (AC-8.5, AC-8.10, FR-037): la página del lote se sondea cada 3 s como la carga (HTMX en Django; TanStack Query en Next.js). El listado consulta los lotes `EN_CURSO` y muestra un `Callout` con el avance y el enlace (para cualquier administrador, con el nombre de quién lo inició). Cuando termina, **quien inició el lote ve una sola vez** el aviso "Se publicaron N bloques…" con el enlace al resumen: la primera vez que abre "Administrar sorteos" o la página del lote después de `TERMINADA`, en cualquier sesión. Lo controla el campo `PublicacionLote.aviso_mostrado`, que se marca al mostrarlo (decisión del responsable, hallazgo U1 de `/speckit-analyze`). El trabajador no escribe en las sesiones. No hay pantalla de lista de lotes (clarify).
- **Escala**: un año ≈ 105 sorteos ≈ 800 bloques. Con ≈ 15 ms por bloque en PostgreSQL, es ≈ 12 s; 500 sorteos ≈ 60 s. Por eso se procesa fuera de la solicitud y por bloque: si se interrumpe, lo publicado queda publicado y el trabajador sigue desde el primer bloque pendiente.
- **Descartado**: publicar dentro de la solicitud (supera el tiempo de espera con 500 sorteos); guardar en la confirmación solo un resumen criptográfico de las versiones (no permite saber cuáles cambiaron, RN-23 d); una transacción única para todo el lote (una falla o un bloqueo detendría todo, y RN-23 e pide bloques independientes).

## R-25 — Eliminación completa de un sorteo (HU-09, RN-24, RN-25, FR-038 a FR-040)

- **Decisión**: un servicio nuevo, **`resultados.servicios.eliminar_concurso(autor, concurso, numero_confirmado) -> ErrorResultados | ResumenEliminacion`**, en **una transacción**:
  1. `select_for_update` sobre el `Concurso` y sus `ModalidadConcurso` (los mismos bloqueos que usan la carga y la publicación, así una carga o una publicación concurrente espera o encuentra el sorteo inexistente, AC-9.9);
  2. **en uso** (AC-9.7): rechaza con `eliminar.en_uso` si alguna carga `EN_CURSO` tiene un archivo pendiente cuya revisión incluye ese número, o si algún lote `EN_CURSO` tiene bloques pendientes del sorteo. Los ítems de lotes `PREPARADA` se borran con el sorteo, y al confirmar ese lote ya no figuran;
  3. **confirmación reforzada**: si el sorteo tiene algún bloque publicado o en revisión, o jugadas, exige `numero_confirmado == concurso.numero` (si no, `eliminar.numero_no_coincide`);
  4. borra, en este orden: las jugadas (`jugadas.servicios.eliminar_jugadas_de_concurso`, nueva y **sin** la regla de [001] RN-08, RN-26 a), los `BloqueLote`, los `OrigenVersion`, las versiones (las categorías caen en cascada), los `RegistroCambio` del sorteo (`RegistroCambio.objects.eliminar_de_concurso(concurso)`), las `ModalidadConcurso` y el `Concurso`.
- **Solo agregado salvo una vía**: `RegistroCambioQuerySet.delete()` sigue prohibido. Se agrega un único método explícito, `eliminar_de_concurso`, y una **prueba estructural** verifica que solo `resultados.servicios.eliminar_concurso` lo llama, igual que `eliminar_jugadas_de_concurso`. Las FK `PROTECT` hacia `Concurso` quedan como red de seguridad: ningún otro camino puede borrar un sorteo.
- **Sin registro** (RN-25, clarify): no se crea ninguna fila de auditoría ni copia de valores. El servicio devuelve `ResumenEliminacion(numero, jugadas, publicado)` solo para el aviso. Se conservan las cargas y sus archivos (RN-24): `ArchivoCargado` guarda la revisión y el resultado por sorteo como JSON (`revision`, `detalle`) con el número, sin FK al sorteo, y una carga confirmada nunca se elimina (R-14), aunque ya no le quede ningún `OrigenVersion`.
- **Cantidad de jugadas** (AC-9.2): `Jugada.objects.filter(concurso=c).count()`. La página nunca muestra datos de las cuentas (Const. IV).
- **Después**: las consultas públicas, las estadísticas y las comparaciones se calculan en cada consulta, así que en la siguiente ya no lo ven (AC-9.5). La dirección pública del sorteo responde 404 como un sorteo inexistente. El número queda libre ([001] RN-21 solo mira los existentes).
- **Descartado**: borrado lógico (una marca "eliminado"), que la decisión del responsable excluye (RN-25) y que obligaría a filtrar todas las consultas; `on_delete=CASCADE` en las FK de [001] (haría posible borrar un sorteo por cualquier camino).

## R-26 — API v1 (FR-041, [003] R-32 contrato primero)

- **Decisión**: operaciones **nuevas** y compatibles ([contracts/api.md](contracts/api.md) § 5). `GET /admin/sorteos/` **no cambia**: devuelve una lista, y pasar a una página sería un cambio incompatible que exigiría v2 ([003] api.md, Versionado). El listado paginado es una operación nueva, `GET /admin/sorteos/listado/`. Next.js deja de usar la anterior, que queda por compatibilidad. Las rutas con segmento fijo (`listado`, `publicaciones`) se declaran **antes** que `/admin/sorteos/{numero}/` en el router.
- **Errores**: filtros inválidos → `422` por campo con claves del catálogo; eliminar en uso → `409` `eliminar.en_uso`; número que no coincide → `422` campo `numero_confirmado`; sorteo inexistente → `404`; cotejo sin marcar → `422` campo `cotejo`; lote vencido o de otra sesión → `404` `lote.vencido`.
- Tras implementar: `exportar_contratos` y `npm run api:tipos -w frontend`.

## R-27 — Interfaz en Django y Next.js (FR-041, [003] componentes)

- **Componentes nuevos** (los dos lenguajes, mismo marcado): `FiltrosSorteos` (formulario GET dentro de `<details>`, con `DateField` de [003] para las fechas y campos numéricos), `InsigniaRevision` (icono + texto + cantidad; variante de `ui/variantes.json` por situación) y `ResumenLote` (conteos, lista de los que quedan fuera agrupada por sorteo, lista de advertencias). Se reutilizan `Pagination`, `ActionMenu` (⋮ "Ver sorteo" y "Eliminar sorteo"), `ProgressPanel`, `Callout`, `BotonEnviar` ("Preparando…", "Publicando…", "Eliminando…"), `EmptyState` (AC-6.9) y `RutaNavegacion`.
- **Next.js**: `app/administracion/concursos/page.tsx` lee `GET /admin/sorteos/listado/` con los `searchParams` y arma los enlaces de página igual que Django. Las páginas nuevas son `publicaciones/[id]/page.tsx` (confirmación, avance y resumen, más su `avisar/route.ts`) y `[numero]/eliminar/page.tsx`. Las mutaciones van por **Server Actions** (preparar, confirmar, eliminar), que funcionan sin scripts. Todo es componente de servidor, salvo el sondeo del avance (cliente, bajo demanda), dentro del presupuesto de [003] R-24.
- **Enrutador**: las rutas nuevas quedan bajo `/administracion/concursos/*`, que ya sigue a la **pantalla 6** de [003] R-27. No cambian el Caddyfile ni `QUINI6_RUTAS_NEXT`.

## R-28 — Textos (FR-029, FR-041)

Claves nuevas `listado.*`, `revision.*`, `lote.*` y `eliminar.*` en [contracts/mensajes.md](contracts/mensajes.md) § 6 a § 9 (se mueven a `mensajes.md` § 6 a § 9 al implementarlas), con la redacción de la spec donde la cita. Las que propone el plan van marcadas ‡ y se aprueban con **P-06**.

## R-29 — Constitución: Principios III y IX (D-04, D-05, RN-25)

- **Principio IX** ("las correcciones preservan la integridad de los datos y permiten identificar los cambios relevantes"): eliminar un sorteo publicado sin ningún registro deja de permitir identificar ese cambio. Es una **desviación** que el responsable decidió de forma expresa (clarify del 26/11/2026). La misma lógica que llevó a formalizar D-01 como enmienda (hallazgo C1, v1.2.0) aconseja formalizarla también: **P-07**.
- **Principio III** (historial personal de jugadas): la eliminación de jugadas por un administrador, sin aviso, enmienda [001] RN-08 (RN-26 a). El principio garantiza que el usuario consulte y gestione **sus** jugadas y que nadie más las vea. La eliminación no expone datos de nadie (solo la cantidad), pero quita datos personales; conviene dejarlo explícito en la misma enmienda (P-07).
- **Principio IV** ("cada usuario registrado únicamente puede consultar y gestionar sus propias jugadas"): eliminar las jugadas de otros usuarios al eliminar un sorteo es gestionar jugadas ajenas (hallazgo C2 de `/speckit-analyze`). También lo cubre la enmienda, acotada a la cantidad: el administrador no ve ni toca jugadas individuales.
- **Resultado** (26/11/2026): el responsable aprobó P-07. La **Constitución v1.3.0** agrega excepciones acotadas en los Principios III, IV y IX.

## R-30 — Pruebas de la ampliación

- **Dominio**: `leer_filtros` (cada campo válido, inválido y en conflicto; fechas en los dos formatos); `evaluar_bloque` y `situacion` (cada prioridad de RN-22 y las cantidades).
- **Integración** (`tests/integration/test_004_listado.py`, `…_lote.py`, `…_eliminar.py`):
  - páginas y filtros combinados, página fuera de rango y `volver`;
  - coincidencia entre columna y publicación (SC-013);
  - el lote: preparación sin escrituras en resultados (volcado antes y después), exclusiones con motivo, advertencias sin confirmar, cotejo obligatorio, cambios entre la confirmación y la publicación, pérdida del permiso, reenvío idempotente, interrupción y reanudación, Premio Extra, correcciones con "Corregido el" y vencimiento a los 60 minutos;
  - la eliminación: Borrador sin jugadas, publicado con jugadas, número que no coincide, en uso por una carga y por un lote, la carga conservada, la ausencia total de rastro (AC-9.6) y la visibilidad pública (SC-014).
- **Estructurales**: solo `eliminar_concurso` llama a `RegistroCambio.objects.eliminar_de_concurso` y a `eliminar_jugadas_de_concurso`; las consultas públicas no leen `PublicacionLote` ni `BloqueLote`.
- **API**: cada operación de R-26 con la matriz de acceso, CSRF, `no-store` e idempotencia.
- **Rendimiento**: NFR-009 (R-22).
- **Concurrencia** (CI con PostgreSQL 16): dos eliminaciones del mismo sorteo, y una eliminación contra una publicación en lote (AC-9.9).
- **E2E**: `004-hu06-filtros`, `004-hu07-revision`, `004-hu08-publicar-lote` y `004-hu09-eliminar`, contra Django y Next.js, con y sin scripts, axe y 360 px. Se ajusta `admin-sorteos.spec.ts` de [003], que espera la lista sin páginas.

## Puntos que requieren confirmación del responsable (ampliación)

| ID | Punto | Recomendación | Si no se aprueba |
|----|-------|---------------|------------------|
| **P-05** | Dónde se procesa la publicación en lote (R-24). | Que el trabajador existente **`procesar_cargas`** también procese los lotes confirmados, alternando: en cada vuelta, los archivos pendientes y hasta 200 bloques del lote más antiguo. No agrega un proceso al despliegue (Const. XI). | Un trabajador nuevo `procesar_publicaciones` (un servicio más en el despliegue), o publicar dentro de la solicitud con un tope de sorteos por lote (cambia RN-23 y el aviso de AC-8.10) |
| **P-06** | Textos ‡ de la ampliación ([contracts/mensajes.md](contracts/mensajes.md) § 6 a § 9): rótulos de los filtros, resumen de filtros, rango de la página, encabezados, textos del lote y de la eliminación que la spec no cita. | Aprobar la redacción propuesta. | Se cambia el texto en el catálogo; el comportamiento no cambia |
| **P-07** | Formalizar la eliminación sin registro (RN-25) y la de jugadas (RN-26 a) frente a los Principios IX, III y IV (R-29). | **Aprobada y aplicada el 26/11/2026**: Constitución v1.3.0 con excepciones acotadas en los Principios III, IV y IX. | — |
