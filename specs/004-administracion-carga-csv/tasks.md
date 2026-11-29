---

description: "Lista de tareas de la feature 004: Extraer y cargar sorteos desde Administración"
---

# Tareas (Tasks): Extraer y cargar sorteos desde Administración

**Entrada**: documentos de diseño de `specs/004-administracion-carga-csv/`

**Prerrequisitos**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/) (`carga.md`, `rutas.md`, `api.md`, `mensajes.md`, `componentes.md`, `comandos.md`), [quickstart.md](quickstart.md)

**Pruebas**: se incluyen. Las exigen la Constitución (XI), `CLAUDE.md` (`ruff` y `pytest` en verde; en `frontend/`, `lint`, `typecheck` y `test`) y el plan (R-20: dominio caso por caso, integración, API con matriz de acceso, estructurales, rendimiento SC-008, un guion E2E por historia contra Django y contra Next.js). Dentro de cada historia, **las pruebas se escriben primero y deben fallar** antes de implementar.

**Organización**:

- **Fase 1 y Fase 2** = Fase 0 del plan y la parte común de las Fases 1 y 2 (catálogo, muestras, tipos, modelos, `RutaNavegacion`).
- **Fases 3 a 7** = una fase por historia, en orden de prioridad de la spec: P1 (US1, US2, US3) y P2 (US4, US5).
- **Fase 8** = Fase 6 del plan (verificación y cierre).
- **Fases 9 a 15** = **ampliación del 26/11/2026** (HU-06 a HU-09, fases 7 a 10 del plan), al final de este archivo: T128 a T205.

**Desviación respecto del plan**: el plan agrupa la API y Next.js en su Fase 5. FR-027 exige las pantallas nuevas en **las dos interfaces desde el inicio**, y la plantilla de tareas pide historias completas y verificables por separado; por eso cada historia incluye aquí sus operaciones de API (contrato ya aprobado, [contracts/api.md](contracts/api.md)), sus componentes React y sus páginas de Next.js. Las piezas comunes de Next.js (modo multipart de `apiServidor()`, `bodySizeLimit`) quedan en la primera historia que las usa (US1).

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (archivos distintos, sin dependencias pendientes).
- **[USn]**: historia de usuario de [spec.md](spec.md): US1 = HU-01 … US5 = HU-05.

## Convenciones para todas las tareas

- Código, nombres y textos en español de Argentina. **Todo texto visible sale de `dominio/mensajes.py`** por su clave de [contracts/mensajes.md](contracts/mensajes.md): `{% msg "clave" %}` en plantillas, `mensaje("clave", **valores)` en Python, `msg("clave", valores)` en Next.js. Ningún texto visible literal.
- Docstrings y pruebas citan los IDs con prefijo: `[004] RN-11`, `[004] AC-1.8`, `[004] R-08`, `[001] RN-17`, `[003] FR-031`.
- `dominio/carga/` no importa Django; errores como valores, nunca excepciones; importes `Decimal` exactos (en la API, cadena decimal; en TypeScript, `string`). Ningún desconocido se guarda como `0` ni como vacante (NFR-006).
- Toda ruta y operación nueva: nivel Admin verificado en el servidor en cada GET, POST y operación (`administrador_requerido`, `@nivel("A")`), `Cache-Control: no-store`, CSRF en mutaciones, POST exitoso → 303 con aviso de sesión. Next.js nunca decide permisos.
- Componentes: mismo marcado, rol y nombre accesible en Django (`templates/ui/`) y React (`frontend/src/components/`), variantes solo de `ui/variantes.json` (`{% clases %}` / `cva`), tokens semánticos, iconos de [003] componentes.md § 2 siempre con texto, sin Radix ni bibliotecas nuevas. Toda pantalla funciona sin scripts (NFR-003).
- Formularios de Django con `{% accion_formulario %}` (`?_interfaz=django`), `clave_idempotencia` y `@reanudable` donde [contracts/rutas.md](contracts/rutas.md) lo indica.
- Tras cambiar la API: `python manage.py exportar_contratos` y `npm run api:tipos -w frontend`.
- Al terminar cada tarea: `ruff check .` limpio y `pytest` en verde; si toca `frontend/`, también `npm run lint -w frontend`, `npm run typecheck -w frontend` y `npm run test -w frontend`.

---

## Fase 1: Preparación (infraestructura compartida)

**Propósito**: app nueva, catálogo de textos y archivos de muestra que usan todas las historias.

- [X] T001 Crear la app `cargas` (`cargas/__init__.py`, `cargas/apps.py`, `cargas/models.py` vacío, `cargas/migrations/__init__.py`, `cargas/management/__init__.py`, `cargas/management/commands/__init__.py`) y registrarla en `INSTALLED_APPS` de `quini6/settings.py`; en el mismo archivo fijar `DATA_UPLOAD_MAX_NUMBER_FILES = 100` de forma explícita con el comentario `# [004] R-13`
- [X] T002 [P] Agregar a `dominio/mensajes.py` **todas** las claves de [contracts/mensajes.md](contracts/mensajes.md) §§ 2 a 5 con su redacción exacta (`adm.*`, `nav.ruta`, `carga.*`, `form.trabajando_revisar`, `form.trabajando_cargar`, `form.trabajando_otorgar`, `form.trabajando_quitar`, `admin.accion_cargar_archivo`, `permisos.*`, incluidas `carga.col_*`, `carga.errores_fila`, `carga.advertencias`, `carga.origen*`, `carga.calculo_no_previsto` y `permisos.col_*`), y cambiar `admin.titulo_listado` a "Administrar sorteos" (§ 1); después `python manage.py exportar_contratos` para regenerar `contratos/mensajes.json`
- [X] T003 [P] Agregar `CATALOGO_004` en `tests/contrato_mensajes.py` e incluirlo en `catalogo_esperado()` encima de [003] (el contrato sigue el "formato verificable": una clave por fila, se lee con `leer_tabla`), y la prueba `tests/unit/test_mensajes_004.py`, que verifica que cada clave de [contracts/mensajes.md](contracts/mensajes.md) existe en `dominio/mensajes.py` con el mismo texto y que `admin.titulo_listado` es "Administrar sorteos"; ajustar las pruebas existentes que esperaban "Administración de sorteos"
- [X] T004 [P] Crear los paquetes vacíos `dominio/carga/__init__.py` (docstring con `[004] R-01`: funciones puras sin Django) y `tests/unit/carga/__init__.py`
- [X] T005 [P] Crear `tests/cargas_muestras.py`: funciones que arman los archivos de [quickstart.md](quickstart.md) § 1 — los 3.0 con `dominio.extraccion.archivo_csv.generar_csv` (así la prueba se rompe si [002] cambia el contrato sin subir la versión, R-02) y los 1.0 y 2.0 a mano según la tabla de [research.md](research.md) R-02 y [contracts/carga.md](contracts/carga.md) § 1 — más uno por cada motivo de RN-15 (no `.csv`, latin-1, con BOM, fin de línea `\n`, vacío, solo encabezado, encabezado alterado, versión `4.0`, sin filas válidas); `grande.csv` (> 5 MiB) y `anual-3.0.csv` (≈ 1,1 MB, ~104 sorteos) se generan en memoria; `python -m tests.cargas_muestras <carpeta>` escribe todos en disco
- [X] T006 Ejecutar `python -m tests.cargas_muestras tests/fixtures/cargas/` y versionar en `tests/fixtures/cargas/` solo los archivos chicos (`valido-3.0.csv` con 3420–3422, `parcial-3.0.csv` con el 3423 y la fila 12 con `47` en `numero_3`, `estados-3.0.csv` con 3424 y 3425, `encabezado-roto.csv`, `valido-1.0.csv`, `valido-2.0.csv`); agregar `grande.csv` y `anual-3.0.csv` a `.gitignore` de esa carpeta (depende de T005)

---

## Fase 2: Base (prerrequisitos que bloquean todas las historias)

**Propósito**: tipos del dominio, modelos y migraciones, pruebas estructurales y el componente `RutaNavegacion`, que usan todas las pantallas de Administración (FR-005).

**⚠️ CRÍTICO**: ninguna historia empieza antes de terminar esta fase.

### Pruebas de la base

- [X] T007 [P] Pruebas estructurales en `tests/unit/carga/test_estructura_004.py` ([004] R-20, NFR-007): `dominio/carga/` no importa `django` ni apps del proyecto; `extracciones` sigue sin importar `resultados`, `jugadas` ni `cargas` ([002] RN-41); `cargas/` no llama a `.create`, `.save`, `.update`, `.delete` ni `bulk_*` sobre modelos de `resultados` (análisis con `ast`): solo usa `resultados.servicios`; las consultas públicas (`resultados/views_publicas.py`, `resultados/api.py`, `estadisticas/`, `jugadas/` y las funciones públicas de `resultados/consultas.py`) no nombran `OrigenVersion`
- [X] T008 [P] Pruebas de modelos en `tests/integration/test_004_modelos.py` ([004] data-model § 1 y § 2): `Carga` exige "`confirmada_en` nulo ⇔ `EN_REVISION`" y "`finalizada_en` no nulo ⇔ `TERMINADA`"; `ArchivoCargado` exige único (`carga`, `orden`), "`procesado_en` no nulo ⇔ `resultado` ≠ `PENDIENTE`" y "`motivo` no vacío ⇔ `NO_SE_PUDO_CARGAR`"; `OrigenVersion` exige "exactamente uno de los dos" (`version_numeros`, `version_premios`) y `PROTECT` sobre `archivo`; `RegistroCambio.origen` es nulo en los registros existentes; `Accion.CARGAR_DESDE_ARCHIVO` = "Cargar desde archivo" cabe en `max_length=24`
- [X] T009 [P] Prueba de `RutaNavegacion` de Django en `tests/unit/test_ruta_navegacion.py` ([004] FR-005, [contracts/componentes.md](contracts/componentes.md) § 1): `<nav aria-label="Ruta de navegación">` con `<ol>`, un `<li>` por nivel, los anteriores como enlaces, el último como texto con `aria-current="page"`, separador `›` con `aria-hidden="true"` y valores escapados
- [X] T010 [P] Prueba Vitest de `RutaNavegacion` en `frontend/src/components/ruta-navegacion.test.tsx`, con las mismas comprobaciones de marcado que T009

### Implementación de la base

- [X] T011 Crear `dominio/carga/tipos.py` con todos los tipos de [data-model.md](data-model.md) § 4 como `dataclass(frozen=True)` o `Enum` (`VersionContrato`, `ArchivoIlegible`, `ArchivoLeido`, `FilaNormalizada`, `Tramo`, `ErrorFila`, `SorteoArchivo`, `ModalidadArchivo`, `CategoriaArchivo`, `EstadoSorteoActual`, `EstadoBloqueActual`, `PlanSorteo`, `PlanBloque`, `RevisionArchivo`, `ResultadoArchivo`, `AvisoCarga`, enumerados de resultado por sorteo `CREAR · REEMPLAZAR · SIN_CAMBIOS · NO_CARGAR`, de acción por bloque `SIN_CAMBIOS · CREAR · REEMPLAZAR_EN_TRABAJO · CREAR_CORRECCION · NO_CARGAR` y de estado `BORRADOR · OBSERVADO`), reutilizando `Dato`, `Valor`, `NO_DISPONIBLE`, `NO_CORRESPONDE` y `SIN_DETERMINAR` de `dominio/extraccion/tipos.py` sin modificarlo; con funciones de serialización a JSON y de vuelta para `RevisionArchivo` y `ResultadoArchivo` (se guardan en `ArchivoCargado.revision` y `.detalle`)
- [X] T012 [P] Crear `dominio/carga/limites.py` con `MAX_BYTES_ARCHIVO = 5 * 1024 * 1024`, `MAX_ARCHIVOS = 20`, `MAX_BYTES_LOTE = 50 * 1024 * 1024` y `MARGEN_FORMULARIO = 1024 * 1024` ([004] R-13, D-02; 1 MB = 1.048.576 bytes) y la función pura `verificar_lote(tamanos: list[tuple[str, int]])` que devuelve `None` o el error (`carga.lote_excedido` o `carga.archivo_excedido` con el nombre)
- [X] T013 Crear los modelos de `cargas/models.py` según [data-model.md](data-model.md) § 1.1 y § 1.2: `Carga` (`creada_por` FK `PROTECT`, `estado` `EN_REVISION · EN_CURSO · TERMINADA`, `creada_en`, `vence_en`, `sesion` texto (64), `confirmada_por` FK nulo, `confirmada_en` nulo, `finalizada_en` nulo; restricciones de T008; índice (`estado`, `confirmada_en`)) y `ArchivoCargado` (`carga` FK `CASCADE`, `orden` entero 1–20, `nombre` texto (255), `tamano`, `contenido` `BinaryField`, `version_contrato` texto (3) vacío permitido, `filas` y `sorteos` enteros nulos, `revision` JSON, `resultado` `PENDIENTE · CARGADO · CARGADO_CON_ADVERTENCIAS · NO_SE_PUDO_CARGAR`, `motivo` texto (40) con los códigos `NO_CSV`, `TAMANO`, `CODIFICACION`, `FIN_DE_LINEA`, `VACIO`, `ENCABEZADO`, `VERSION`, `SIN_FILAS_VALIDAS`, `SIN_PERMISO`, `detalle` JSON nulo, `procesado_en` nulo; restricciones de T008); generar `cargas/migrations/0001_initial.py` (depende de `cuentas`), sin funciones exclusivas de un motor (depende de T001)
- [X] T014 Modificar `resultados/models.py` según [data-model.md](data-model.md) § 1.3 y § 2: nuevo valor `Accion.CARGAR_DESDE_ARCHIVO = "Cargar desde archivo"`; campo `RegistroCambio.origen` (JSON, nulo) que se mantiene de solo agregado; modelo `OrigenVersion` (`version_numeros` uno a uno nulo `PROTECT`, `version_premios` uno a uno nulo `PROTECT`, restricción "exactamente uno de los dos", `archivo` FK `cargas.ArchivoCargado` `PROTECT`, `cargado_por` FK `PROTECT`, `cargado_en`, `sorteo` JSON `{estado, motivos[], combina_fuentes, sin_corroborar}`, `datos` JSON por clave de dato `{valor_archivo, procedencia[], discrepancia, observaciones[], sin_corroborar, calculo, conservado}`); generar `resultados/migrations/0003_origen_version.py` que depende de `cargas/0001_initial` (depende de T013)
- [X] T015 [P] Agregar a `tests/fabricas.py` las fábricas `crear_carga`, `crear_archivo_cargado` y `crear_origen_version` (con valores por defecto válidos y estado configurable) (depende de T013, T014)
- [X] T016 [P] Implementar `RutaNavegacion` de Django: `templates/ui/_ruta_navegacion.html` y la etiqueta `{% ruta_navegacion niveles %}` en `quini6/templatetags/ui.py`, donde `niveles` es una lista de `(clave_o_texto, href | None)`; se parte en varias líneas a 360 px sin desplazamiento horizontal (hace pasar T009)
- [X] T017 [P] Implementar `RutaNavegacion` de React en `frontend/src/components/ruta-navegacion.tsx` (componente de servidor, mismo marcado que T016) con su historia `frontend/src/components/ruta-navegacion.stories.tsx` (hace pasar T010)

**Punto de control**: base lista; las historias pueden empezar.

---

## Fase 3: Historia de usuario 1 — Cargar sorteos desde uno o varios archivos CSV (Prioridad: P1) 🎯 MVP

**Objetivo**: un administrador sube uno o varios CSV (1.0, 2.0 o 3.0), ve la revisión previa sin que se guarde nada en resultados, confirma, y cada archivo se carga por separado en Borrador u Observado sobre las entidades de [001], con el avance por archivo y el resumen final; en Django y en Next.js, con y sin scripts.

**Prueba independiente**: con `valido-3.0.csv`, `parcial-3.0.csv` y `encabezado-roto.csv`, un administrador abre `/administracion/cargas/`, elige los tres, revisa el resumen previo (el listado de sorteos y las pantallas públicas no cambian) y confirma; con `procesar_cargas` corriendo, los dos válidos quedan "Cargado" / "Cargado con advertencias", el roto "No se pudo cargar — El encabezado no corresponde a ninguna versión del contrato", y el listado de sorteos muestra 3420 a 3423 en Borrador ("Pendiente de validación" para el público). Quickstart §§ 3.1 a 3.14.

### Pruebas de la historia 1 ⚠️ (escribir primero; deben fallar)

- [X] T018 [P] [US1] Pruebas de gramáticas en `tests/unit/carga/test_gramaticas.py` ([004] FR-008, R-02, P-01): encabezado exacto de 1.0 (26 columnas), 2.0 (27) y 3.0 (25) según [contracts/carga.md](contracts/carga.md) § 1.1; nombres de modalidad por versión (§ 1.2) → `Modalidad` de [001]; `importe_individual` `No corresponde` solo válido en 1.0; `se_acumula_segun_fuente` (`Sí` · `No` · `No disponible` · `Sin determinar`) e `importe_trasladado` (`No disponible` · `Sin determinar`) validados e ignorados; cada fila de cualquier versión se lleva a `FilaNormalizada`
- [X] T019 [P] [US1] Pruebas de lectura en `tests/unit/carga/test_lectura.py` ([004] RN-14, RN-15, R-03, AC-1.8): los ocho motivos de RN-15 en el orden de R-03, cada uno con su código y su texto del catálogo (incluido "El encabezado no corresponde a ninguna versión del contrato"); versión de todas las filas distinta → motivo `VERSION`, de algunas → error de esas filas; cada código de error de fila de [contracts/carga.md](contracts/carga.md) § 2 (`COLUMNAS`, `VACIA`, `VALOR`, `VERSION`, `REPETIDA` con las dos filas informadas, `FORMULA` para `=`, `+`, `-`, `@`, tabulación y retorno de carro); el apóstrofo de protección se quita antes de interpretar; número de fila con el encabezado como fila 1; valor citado recortado a 40 caracteres; el texto exacto "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45"; ninguna celda se evalúa (patrones `^\d{2}$`, `^\d+$`, `^\d+\.\d{2}$`)
- [X] T020 [P] [US1] Pruebas de interpretación en `tests/unit/carga/test_interpretacion.py`, una por fila de [contracts/carga.md](contracts/carga.md) § 3.1 a § 3.4 ([004] RN-01 a RN-08, RN-10, RN-12, RN-13): fecha válida / `No disponible` / `Sin determinar` / distinta; `No recuperado`; datos del sorteo distintos entre filas (todas sus filas error); modalidad informada y "No informada por las fuentes"; números válidos, con discrepancia (Observado), `No disponible`, `Sin determinar`, distintos entre filas, Pozo Extra `No corresponde` y `numeros_pozo_extra` distinto (advertencia); categorías y `Categoría de N aciertos` (advertencia, no se carga); categoría ajena a la modalidad (error de fila); aciertos de Siempre Sale `0`–`6`, de Premio Extra `6`/`5`/`4`/`Sin ganadores`, fijos distintos (advertencia); ganadores e importes con cada estado (`NULL`, nunca `0`); `No corresponde` de la 1.0 → `NULL`; `estado_pozo` incoherente (advertencia) y `Pendiente` (`NULL`); valores `Calculado` como valores comunes con su `calculo` guardado **solo** para `pozo_destinado` con `CALCULO_POZO` e `importe_individual` con `CALCULO_VACANTE` (D-01), y cualquier otro `Calculado` en una columna que se carga → `NULL` con la advertencia `carga.calculo_no_previsto`, sin dejar el bloque Observado (RN-07); metadatos de procedencia, discrepancias, observaciones y sin corroborar conservados como texto; tramo de procedencia no reconocido → advertencia `carga.procedencia_no_reconocida`
- [X] T021 [P] [US1] Pruebas de planificación en `tests/unit/carga/test_planificacion.py` ([004] RN-01, RN-02, RN-09, RN-11, RN-12, RN-16, R-05, R-12): las cinco filas de la tabla de [data-model.md](data-model.md) § 3 (sin cambios, crear, reemplazar en trabajo con "Reemplaza un borrador en preparación", corrección sobre publicada o "En revisión" con motivo "Carga desde el archivo <nombre>", todo `No disponible` sin versión); conservación de datos publicados con `conservado` (incluido `pozo_vacante_acumulado`) y no para `Sin determinar`; comparación de valores después de conservar (metadatos y estado no cuentan); Observado por `Sin determinar`, discrepancia o rechazo de `dominio.consistencia.revisar_premios` (dato `NULL` y motivo `carga.motivo_observado`); sin corroborar queda Borrador con advertencia; fuente = sitios de la procedencia en el orden de `ORDEN_FUENTES` separados por ", " y fecha de consulta más reciente en America/Argentina/Buenos_Aires (los tramos `Calculado` no aportan fuente; sin tramos → sin fuente); sorteo existente con fecha distinta → `NO_CARGAR`; modalidad no aplicable → no se carga con `carga.modalidad_no_aplicable`; sorteo nuevo con Premio Extra sin las tres bases → Premio Extra no se crea y advertencia `admin.premio_extra_requiere` con el sorteo y la fila de la primera fila de Pozo Extra
- [X] T022 [P] [US1] Pruebas de revisión en `tests/unit/carga/test_revision.py` ([004] AC-1.2, RN-17, [contracts/carga.md](contracts/carga.md) § 3.6 y § 3.7): conteos `crear`, `reemplazar`, `sin_cambios`, `no_cargar` por archivo; resultado del archivo ("Cargado" incluso con todos "Sin cambios", "Cargado con advertencias" con errores o advertencias o sorteos sin cargar, "No se pudo cargar"); advertencia "El sorteo <n> figura también en <archivo>" en cada archivo involucrado del lote
- [X] T023 [P] [US1] Prueba de SC-003 en `tests/unit/carga/test_sin_desconocidos.py` ([004] NFR-006): con `estados-3.0.csv` y con una variante 1.0, ningún valor `No disponible`, `No corresponde`, `Sin determinar` ni `Sin ganadores` termina como `0` ni como vacante en los valores del plan
- [X] T024 [P] [US1] Prueba de integración del recorrido en `tests/integration/test_004_hu01_carga.py` ([004] AC-1.2 a AC-1.8, AC-1.12, AC-1.13, AC-2.7, FR-007, FR-011, FR-012): `GET /administracion/cargas/` muestra el formulario y el enlace "Cargar a mano" a `/administracion/concursos/nuevo/`; `POST` con tres archivos → 303 a `/administracion/cargas/{id}/`; la revisión previa muestra por archivo nombre, versión, filas, sorteos, los cuatro conteos, errores por fila y advertencias, y "Todavía no se guardó nada…"; un volcado de todas las tablas de `resultados` es idéntico antes y después de revisar; `POST …/confirmar/` → `EN_CURSO`; `call_command("procesar_cargas", "--una-vez")`; resumen final con el resultado de cada archivo; sorteos nuevos con número, fecha y modalidades en Borrador u Observado y "Pendiente de validación" para un visitante; ningún bloque publicado; todo con formularios sin scripts (POST comunes)
- [X] T025 [P] [US1] Pruebas de límites en `tests/integration/test_004_hu01_limites.py` ([004] AC-1.11, FR-016, R-13): `Content-Length` mayor que 50 MiB + 1 MiB → formulario con "El lote supera el máximo de 20 archivos o 50 MB" sin leer el cuerpo; 21 archivos → mismo texto; un archivo de más de 5 MiB → "El archivo <nombre> supera el tamaño máximo de 5 MB"; más de 100 archivos → 400 de Django; sin archivos → `carga.falta_archivo`; en todos los casos no se crea ninguna `Carga`; con el `Content-Length` excedido, un reemplazo de `cargas.views.inicio` y de la operación de subida de la API comprueba que ninguna de las dos se ejecuta (el middleware `quini6.limite_cuerpo` responde antes; la API, 413), también sin sesión (redirige a "Ingresar" sin firmar el POST); un lote de exactamente 50 MiB se acepta
- [X] T026 [P] [US1] Pruebas de idempotencia y lote en `tests/integration/test_004_hu01_idempotencia.py` ([004] AC-1.9, AC-1.10, RN-16, RN-17, FR-014, SC-004, SC-005): cargar dos veces `valido-3.0.csv` → la segunda, todos "Sin cambios" y cero `VersionNumeros`, `VersionPremios` y `RegistroCambio` nuevos; reenviar la confirmación o la subida con la misma `clave_idempotencia` → misma carga, sin repetirla; mismo sorteo en dos archivos del lote → gana el último; lote de 5 archivos con 1 dañado → 4 cargados y el dañado nombrado con su motivo
- [X] T027 [P] [US1] Pruebas de sesión, vencimiento y permiso en `tests/integration/test_004_hu01_sesion_permiso.py` ([004] R-06, R-08, FR-015, casos límite): carga En revisión con el reloj adelantado 60 minutos → se elimina con sus archivos al listar, al subir y en la vuelta del trabajador, y `GET`/confirmar responden 404 / 303 con `carga.revision_vencida`; otra sesión de la misma cuenta → 404; sesión vencida al subir → `@reanudable` vuelve a `/administracion/cargas/` sin archivos en el token; la cuenta pierde el permiso entre archivos → ese archivo y los siguientes "No se pudo cargar" con `carga.motivo_sin_permiso`, sin escrituras parciales, y la página de la carga responde 403
- [X] T028 [P] [US1] Pruebas del trabajador en `tests/integration/test_004_procesar_cargas.py` ([004] R-07, R-08, [contracts/comandos.md](contracts/comandos.md)): procesa las cargas `EN_CURSO` por `confirmada_en` y sus archivos por `orden`; un archivo con un fallo inyectado a mitad de camino no deja nada escrito (una transacción por archivo) y el siguiente se procesa; un archivo interrumpido se vuelve a procesar entero; salida `Carga {id}, archivo {orden}: {resultado}`; la carga pasa a `TERMINADA` con `finalizada_en`; las revisiones vencidas se eliminan en cada vuelta
- [X] T029 [P] [US1] Prueba de rendimiento SC-008 en `tests/integration/test_004_rendimiento.py` ([004] NFR-004, R-06): la subida y revisión de `anual-3.0.csv` (≈ 1,1 MB generado con `generar_csv`) termina en menos de 30 s y la instantánea del estado usa a lo sumo 3 consultas (`django_assert_max_num_queries`)
- [X] T030 [P] [US1] Prueba de concurrencia en `tests/integration/test_004_concurrencia_cargas.py`, marcada para correr solo con PostgreSQL 16 (CI) ([004] R-08, casos límite): dos cargas del mismo sorteo en hilos simultáneos terminan con una esperando a la otra y nunca con dos versiones en trabajo del mismo bloque; un sorteo nuevo creado por otra operación en el medio (`IntegrityError`) se vuelve a planificar como existente dentro del `savepoint`
- [X] T031 [P] [US1] Pruebas de API en `tests/api/test_cargas_api.py` ([004] [contracts/api.md](contracts/api.md) §§ 2–4, [003] api.md § 4): `GET /api/v1/admin/cargas/` (página + `limites`), `POST /api/v1/admin/cargas/` multipart con campo `archivos` repetido (201 `CargaDetalle` En revisión; 422 por campo `archivos` con `carga.archivo_excedido` / `carga.lote_excedido`; 21 archivos y un archivo > 5 MiB sin crear la carga), `GET /api/v1/admin/cargas/{id}/?archivo=&pagina=` (404 si no existe, venció o es de otra sesión), `POST …/confirmar/` (202, repetir → 200 el mismo `CargaDetalle`, 404 `carga.revision_vencida`); 401, 403 con cuenta común, CSRF, `no-store`, `Idempotency-Key`; agregar sus filas a `tests/api/test_matriz_acceso_api.py` y las de las rutas HTML de cargas a `tests/integration/test_matriz_acceso.py`
- [X] T032 [P] [US1] Pruebas Vitest en `frontend/src/components/selector-archivos.test.tsx` (lista "Archivos elegidos" con nombre y tamaño en región `aria-live="polite"`; validación previa con `carga.archivo_excedido` / `carga.lote_excedido` asociada por `aria-describedby`; foco al campo) y `frontend/src/components/resumen-archivo.test.tsx` (`<h3>` por archivo, `StatusBadge` por resultado, lista de definición con los conteos, tabla de errores con `<caption>`)

### Implementación de la historia 1 — dominio

- [X] T033 [US1] Implementar `dominio/carga/gramaticas.py`: tablas declarativas por versión (columnas en orden, valores posibles por columna, nombre de modalidad → `Modalidad` de [001], columnas ignoradas 21 y 22 de 1.0/2.0) y la función que lleva una fila de cualquier versión a `FilaNormalizada`, incluido el análisis de `procedencia` en `Tramo` según [contracts/carga.md](contracts/carga.md) § 1.3 (hace pasar T018)
- [X] T034 [US1] Implementar `leer_archivo(nombre, contenido: bytes) -> ArchivoLeido | ArchivoIlegible` en `dominio/carga/lectura.py` con el orden de comprobación de [research.md](research.md) R-03, el módulo `csv` (`newline=""`, `strict=True`) y los errores de fila de RN-14 con sus claves de catálogo (hace pasar T019; depende de T033)
- [X] T035 [US1] Implementar `interpretar(filas) -> list[SorteoArchivo]` en `dominio/carga/interpretacion.py` según [contracts/carga.md](contracts/carga.md) § 3.1 a § 3.4, con las claves de dato de [research.md](research.md) R-10 (`numeros`, `aciertos_categoria_ganadora`, `sin_ganadores`, `{CATEGORIA}.{campo}`) (hace pasar T020 y T023 en su parte de interpretación; depende de T034)
- [X] T036 [US1] Implementar `planificar(sorteo: SorteoArchivo, actual: EstadoSorteoActual | None) -> PlanSorteo` en `dominio/carga/planificacion.py` según [contracts/carga.md](contracts/carga.md) § 3.5 y [research.md](research.md) R-05 y R-12, usando `dominio.consistencia.revisar_premios` (sin la fuente) y `dominio.numeros.validar_extraccion`; una sola función para la revisión previa y la carga (hace pasar T021 y T023; depende de T035)
- [X] T037 [US1] Implementar `dominio/carga/revision.py`: `revisar_archivo(leido, planes)` y `revisar_lote(archivos)` que arman `RevisionArchivo` con los conteos, errores, advertencias y `sorteos_detalle`, la regla de resultado del archivo de § 3.6 y la advertencia `carga.sorteo_en_otro_archivo` de RN-17 (hace pasar T022; depende de T036)

### Implementación de la historia 1 — Django

- [X] T038 [US1] Agregar `crear_concurso_desde_archivo(autor, numero, fecha, modalidades, origen)` a `resultados/servicios.py` ([004] R-09): mismas validaciones que `crear_concurso` (incluida [001] RN-13 para Premio Extra) y `RegistroCambio` `CREAR_CONCURSO` con `origen = {"carga", "archivo", "version_contrato"}`
- [X] T039 [US1] Agregar `cargar_bloque_desde_archivo(autor, mc, bloque, plan_bloque, archivo)` a `resultados/servicios.py` ([004] R-09, R-10, RN-11, RN-12): con `_bloquear_mc`, aplica la acción del plan (crear borrador; reemplazar los valores de la versión en trabajo; o crear una corrección con `es_correccion=True` y `motivo_correccion` = `carga.motivo_correccion`), fija Borrador u Observado con su motivo, `fuente_descripcion` y `fuente_fecha_consulta` del plan, `creada_por` = quien confirmó; crea o actualiza el `OrigenVersion` (datos por clave, `conservado`, metadatos del sorteo); registra `RegistroCambio` con `Accion.CARGAR_DESDE_ARCHIVO`, `valor_anterior`, `valor_nuevo` y `origen`; `SIN_CAMBIOS` no escribe nada (depende de T014)
- [X] T040 [US1] Crear `cargas/consultas.py` ([004] R-05, R-06): `instantanea(numeros: set[int]) -> dict[int, EstadoSorteoActual]` en 3 consultas como máximo (`prefetch_related` de modalidades y versiones en trabajo y publicadas vigentes, con la marca "En revisión"), `detalle_carga(carga, archivo, pagina)` (errores paginados de a 25) y `listar_cargas(pagina)` (confirmadas, más reciente primero)
- [X] T041 [US1] Crear `subir(request, archivos)` en `cargas/servicios.py` ([004] R-06, R-13, R-14): elimina las revisiones vencidas, verifica los límites con `verificar_lote`, guarda la `Carga` En revisión (`vence_en = creada_en + 60 min`, `sesion` = SHA-256 de `session_key`) y cada `ArchivoCargado` con el contenido byte a byte, el nombre sin componentes de ruta (`/` y `\`) recortado a 255, y su `revision` calculada con `leer_archivo` → `interpretar` → `planificar` contra `instantanea` → `revisar_lote`; nada se escribe en `resultados`; devuelve la carga o el error como valor (depende de T037, T040)
- [X] T042 [US1] Agregar `confirmar(usuario, carga)` (transición idempotente `EN_REVISION → EN_CURSO`, `confirmada_por`, `confirmada_en`, `sesion` vacío; repetir no cambia nada; vencida → error `carga.revision_vencida`) y `descartar_vencidas(ahora)` a `cargas/servicios.py` ([004] data-model § 3)
- [X] T043 [US1] Agregar `procesar_archivo(archivo)` y `procesar_carga(carga)` a `cargas/servicios.py` ([004] R-07, R-08): un archivo por `transaction.atomic()`; dentro, relee la cuenta que confirmó con `select_for_update` y, si ya no es administradora, marca ese archivo y los siguientes `NO_SE_PUDO_CARGAR` / `SIN_PERMISO` y termina; si no, vuelve a leer y planificar contra el estado de ese momento y aplica cada sorteo con `crear_concurso_desde_archivo` / `cargar_bloque_desde_archivo` (un `savepoint` por sorteo nuevo que reintenta como existente ante `IntegrityError`); guarda `resultado`, `motivo`, `detalle` (`ResultadoArchivo`), `version_contrato`, `filas`, `sorteos` y `procesado_en`; al terminar el último, la carga pasa a `TERMINADA` (depende de T038, T039, T042)
- [X] T044 [US1] Crear `cargas/management/commands/procesar_cargas.py` según [contracts/comandos.md](contracts/comandos.md): una sola instancia, bucle que toma las cargas `EN_CURSO` por `confirmada_en`, procesa sus archivos `PENDIENTE` por `orden`, reanuda lo interrumpido, llama a `descartar_vencidas` en cada vuelta, escribe `Carga {id}, archivo {orden}: {resultado}` y acepta `--una-vez` (hace pasar T028; depende de T043)
- [X] T045 [US1] Crear `cargas/forms.py` con `SubirArchivosForm` (campo `archivos` múltiple, `clave_idempotencia`) y sus errores del catálogo (`carga.falta_archivo`, `carga.archivo_excedido`, `carga.lote_excedido`)
- [X] T046 [US1] Crear `quini6/limite_cuerpo.py` (middleware `LimiteCuerpo` de [research.md](research.md) R-13: solo `POST /administracion/cargas/` y `POST /api/v1/admin/cargas/`, compara `CONTENT_LENGTH` con `MAX_BYTES_LOTE + MARGEN_FORMULARIO` sin tocar el cuerpo ni `request.POST`; HTML → `cargas.views.lote_excedido`, API → Problem Details 413 `carga.lote_excedido`) y agregarlo **al final** de `MIDDLEWARE` en `quini6/settings.py` con el comentario `# [004] R-13`. Crear `cargas/views.py` y `cargas/urls.py`, e incluirlas en `quini6/urls.py`, con la vista `lote_excedido` (`administrador_requerido`, `no_store`, **sin** `@reanudable`: responde el formulario con `carga.lote_excedido`, 200) y las rutas de [contracts/rutas.md](contracts/rutas.md) § 1: `GET/POST /administracion/cargas/` (`@reanudable`, idempotencia de [003] FR-031, 303 a la carga o 200 con el error en el campo), `GET /administracion/cargas/{id}/` (En revisión / En curso con el fragmento sondeable / Terminada; `?archivo=&pagina=`; 404 si venció o es de otra sesión) y `POST /administracion/cargas/{id}/confirmar/` (`@reanudable`, idempotente, 303); todas con `administrador_requerido` y `no_store` (hace pasar T024 a T027; depende de T041 a T045)
- [X] T047 [P] [US1] Crear `templates/ui/_selector_archivos.html` (`<input type="file" name="archivos" multiple accept=".csv,text/csv">` con su `<label>` `carga.archivos`, ayuda `carga.archivos_ayuda` y errores con `aria-describedby`, sobre `_campo.html`) y `static/js/selector-archivos.js` (con scripts: lista "Archivos elegidos" con nombre y tamaño en región `aria-live="polite"` y validación previa de límites con los mismos textos, sin subir nada)
- [X] T048 [P] [US1] Crear `templates/ui/_resumen_archivo.html` según [contracts/componentes.md](contracts/componentes.md) § 1 (`ResumenArchivo`): tarjeta con `<h3>` nombre, `_insignia_estado.html` del resultado, versión, filas, sorteos y los cuatro conteos en `<dl>`; "Errores por fila" en tabla paginada de a 25 (`?archivo=&pagina=`) apilada en tarjetas a 360 px con `<caption>`; "Advertencias" en lista; en el resumen final, el resultado por sorteo
- [X] T049 [US1] Crear `templates/cargas/inicio.html` ("Cargar sorteo"): `RutaNavegacion` Administración › Administrar sorteos › Cargar sorteo, `<h1>` `carga.titulo`, formulario con `{% accion_formulario %}`, `_selector_archivos.html` y botón "Revisar archivos" / "Revisando…", y la sección "Cargar a mano" con `carga.manual_ayuda` y enlace a `/administracion/concursos/nuevo/` (depende de T047)
- [X] T050 [US1] Crear `templates/cargas/carga.html` y `templates/cargas/_avance.html`: `RutaNavegacion` con "Carga del dd/mm/aaaa HH:MM" (`fecha_ar`); En revisión: `Callout` `carga.sin_guardar`, un `_resumen_archivo.html` por archivo en orden y botón "Cargar archivos" / "Cargando…"; En curso: `ProgressPanel` "N de M archivos procesados" con `hx-get` cada 3 s y `role="status"` (como `templates/extracciones/_avance.html`) y el resultado de los ya procesados; Terminada: un `_resumen_archivo.html` por archivo con su resultado (depende de T048)

### Implementación de la historia 1 — API y Next.js

- [X] T051 [US1] Crear `cargas/api.py` con las cuatro operaciones de cargas de [contracts/api.md](contracts/api.md) § 2 y los esquemas `CargaResumen`, `CargaDetalle`, `ArchivoRevisionDTO`, `ArchivoResultadoDTO`, `ErrorFilaDTO`, `AvisoCargaDTO`, `SorteoCargaDTO` (§ 3; nombres que no se repiten en otros módulos), `@nivel("A")`, `archivos: list[UploadedFile] = File(...)`, Problem Details con claves del catálogo, 413 ante cuerpo excedido, avisos de sesión como la vista HTML; registrar el router en `quini6/api.py`; luego `python manage.py exportar_contratos` y `npm run api:tipos -w frontend` (actualizan `contratos/openapi.json` y `frontend/src/api/esquema.d.ts`) (hace pasar T031; depende de T041, T042)
- [X] T052 [US1] Agregar el modo multipart a `apiServidor()` en `frontend/src/api/servidor.ts` ([004] R-17): serializa el `FormData` con `new Response(formData)` para obtener el cuerpo completo, el `Content-Type` con su separador y el `Content-Length`, y reenvía la cookie de sesión como el resto de las llamadas
- [X] T053 [P] [US1] Fijar `serverActions.bodySizeLimit: "53mb"` (binario: 53 MiB) en `frontend/next.config.ts` con el comentario `[004] R-13`
- [X] T054 [P] [US1] Crear `frontend/src/components/selector-archivos.tsx` (componente de cliente mínimo, mismo marcado que T047, sobre `field.tsx`) y `frontend/src/components/selector-archivos.stories.tsx` (hace pasar su parte de T032)
- [X] T055 [P] [US1] Crear `frontend/src/components/resumen-archivo.tsx` (componente de servidor, mismo marcado que T048, sobre `status-badge.tsx`, `data-table.tsx` y `pagination.tsx`) y `frontend/src/components/resumen-archivo.stories.tsx` (hace pasar su parte de T032)
- [X] T056 [US1] Crear `frontend/src/app/administracion/cargas/acciones.ts` con las Server Actions `subir` (reenvía los archivos en multipart con `Idempotency-Key`, presenta los 422 junto al campo y redirige a `/administracion/cargas/{id}/`) y `confirmar` (idempotente), con el manejo de sesión vencida y token pendiente de [003] (`lib/reanudar.ts`), y `frontend/src/app/administracion/cargas/avisar/route.ts` (redirección relativa) (depende de T051, T052)
- [X] T057 [US1] Crear `frontend/src/app/administracion/cargas/page.tsx` ("Cargar sorteo", mismo contenido y orden que T049, con `RutaNavegacion`, `SelectorArchivos`, `BotonEnviar` "Revisar archivos" / "Revisando…" y "Cargar a mano"; los límites salen de `GET /api/v1/admin/cargas/`; funciona sin scripts con la Server Action) (depende de T054, T056)
- [X] T058 [US1] Crear `frontend/src/app/administracion/cargas/[id]/page.tsx` y `frontend/src/app/administracion/cargas/_componentes/refresco-carga.tsx` (sondeo de 3 s con TanStack Query reutilizando `administracion/extracciones/_componentes/proveedor-consultas.tsx`, solo En curso; sin scripts, al recargar): mismo contenido que T050 en sus tres estados, con `ProgressPanel`, `ResumenArchivo`, `Callout` y el formulario de confirmación (depende de T055, T056)
- [X] T059 [US1] En `infra/Caddyfile`, `request_body { max_size 53MiB }` (binario; `52MB` es decimal y rechazaría lotes válidos, R-13) solo en `/administracion/cargas/` y `/api/v1/admin/cargas/`, con 413 → `infra/lote-excedido.html`; crear `infra/lote-excedido.html` (página estática con el texto de `carga.lote_excedido` tal como está en el catálogo y un enlace a "Cargar sorteo" en `/administracion/cargas/`, con los estilos de `infra/no-disponible.html`)

### Guion de la historia 1

- [X] T060 [US1] Ampliar `quini6/management/commands/preparar_e2e.py` según [contracts/comandos.md](contracts/comandos.md) (dos administradores y una cuenta común, un sorteo publicado a mano) y escribir los archivos de muestra en `e2e/datos/cargas/` con `tests.cargas_muestras`; exponer las rutas y las cuentas en `e2e/apoyo/datos.ts`; crear `e2e/apoyo/trabajador.ts` con `procesarCargas()`, que ejecuta `manage.py procesar_cargas --una-vez` con `execFileSync` usando `metadata.python`, `metadata.raiz` y `metadata.entornoDjango` de `e2e/playwright.config.ts` (la misma base que el servidor; `webServer` solo levanta `runserver`); ajustar `tests/integration/test_preparar_e2e.py` (depende de T005)
- [X] T061 [US1] Crear `e2e/recorridos/004-hu01-cargar.spec.ts` (quickstart §§ 3.1 a 3.12): elegir tres archivos (con scripts, ver sus nombres), revisar, confirmar, llamar a `procesarCargas()` y ver el resumen; el botón muestra "Revisando…" / "Cargando…" al hacer clic (NFR-004); reenvío sin repetir; límites; "Cargar a mano"; con y sin scripts; `getByRole`/`getByLabel` y textos del catálogo; axe sin críticos ni graves; sin desplazamiento horizontal a 360 px; contra Django y contra Next.js (depende de T046 a T060)

**Punto de control**: la carga funciona de punta a punta en las dos interfaces; MVP entregable.

---

## Fase 4: Historia de usuario 2 — Revisar y publicar lo cargado (Prioridad: P1)

**Objetivo**: el panel de revisión y la página de publicación muestran el origen de cada bloque cargado desde un archivo (archivo, carga, fuente, procedencia, discrepancias, observaciones, marcas "Sin corroborar", "Calculado: …" y "Conservado de la versión anterior") y la comparación "Publicado vigente | Nuevo"; publicar exige confirmar "Se pierde un dato publicado: <dato>" cuando corresponde; lo publicado llega al público sin otros pasos.

**Prueba independiente**: con el 3426 publicado a mano y un archivo que trae otro importe, el administrador carga el archivo; el visitante sigue viendo el importe anterior; el administrador abre el bloque, ve el origen y "Cambia" en el importe, publica, y el visitante ve el importe nuevo con "Corregido el dd/mm/aaaa", contado en estadísticas y comparaciones. Quickstart §§ 4.1 a 4.6.

### Pruebas de la historia 2 ⚠️

- [X] T062 [P] [US2] Prueba de integración en `tests/integration/test_004_hu02_revisar_publicar.py` ([004] AC-2.1 a AC-2.7, FR-018 a FR-020, SC-006): antes de publicar, el visitante ve "Pendiente de validación" y ningún valor del archivo, y el sorteo no cuenta en estadísticas ([001] RN-41) ni en comparaciones ([001] RN-29); el panel y la página de publicación muestran el origen (archivo, fecha y hora de la carga, fuente registrada, procedencia por dato, discrepancias, observaciones, "Sin corroborar") y "Sin corroborar" no impide publicar; comparación lado a lado con "Cambia" en los datos que cambian; dato conservado con "Conservado de la versión anterior"; bloque Observado no publicable hasta resolver; tras publicar, el sorteo aparece en resultados, premios, estadísticas y comparación de jugadas en la siguiente consulta; un dato cambiado a mano después de la carga se muestra sin la procedencia del archivo (P-02); SC-003: tras resolver las observaciones y publicar el 3424 de `estados-3.0.csv`, ninguna categoría con `No disponible`, `Sin determinar` o `No corresponde` se muestra como `0` ni como vacante en el detalle público, en premios ni en las estadísticas
- [X] T063 [P] [US2] Prueba de la advertencia de pérdida en `tests/integration/test_004_perdida_dato.py` ([004] RN-11, AC-2.4, R-11): `revisar_para_publicar` agrega "Se pierde un dato publicado: <dato>" cuando la versión tiene `OrigenVersion` y deja `NULL` un dato que la publicada vigente tiene; publicar sin "Confirmo las advertencias" se rechaza y con la confirmación se publica; las versiones sin origen no cambian de comportamiento
- [X] T064 [P] [US2] Ampliar `tests/api/test_admin_sorteos_api.py` ([contracts/api.md](contracts/api.md) § 2 "Administración de sorteos"): `PanelSorteo` con `origen: OrigenBloqueDTO` y `comparacion: [ComparacionDatoDTO]` en un bloque cargado desde archivo, y `null` en uno cargado a mano; `RevisionPublicacion` con `origen`, `comparacion` y la advertencia de pérdida; `DatoOrigenDTO` se omite para un dato cambiado a mano
- [X] T065 [P] [US2] Pruebas Vitest en `frontend/src/components/panel-origen.test.tsx` (`<details>` con `<summary>` "Origen", abierto en publicación; marcas como texto junto al dato) y `frontend/src/components/comparacion-valores.test.tsx` (`<caption>`, columnas "Dato · Publicado vigente · Nuevo", insignia de texto "Cambia" en las filas que cambian)

### Implementación de la historia 2

- [X] T066 [US2] Agregar a `resultados/consultas.py`, en una sección de solo administración, `origen_de_bloque(version)` (metadatos por dato solo si el valor actual es `valor_archivo`, P-02; marcas "Sin corroborar", "Calculado: <cálculo>" y "Conservado de la versión anterior"; fuente registrada; estado del sorteo en el archivo) y `comparacion_de_bloque(version)` (por dato: publicado vigente y nuevo formateados con `pesos` / `dos_digitos` o "No disponible", y `cambia`) ([004] R-10, R-11)
- [X] T067 [US2] Modificar `revisar_para_publicar` en `resultados/servicios.py` para agregar la advertencia `carga.perdida_dato` por cada dato que la versión con origen deja `NULL` y la publicada vigente tiene, confirmable con el control de advertencias existente de [001] RN-17 (hace pasar T063)
- [X] T068 [P] [US2] Crear `templates/ui/_panel_origen.html` según [contracts/componentes.md](contracts/componentes.md) § 1 (`PanelOrigen`): `<details>` "Origen" con archivo, versión del contrato, cargado el / por, fuente registrada, estado del sorteo en el archivo y tabla por dato con rótulo, procedencia, discrepancias, observaciones y marcas como texto (el enlace de descarga se agrega en US5)
- [X] T069 [P] [US2] Crear `templates/ui/_comparacion_valores.html` según [contracts/componentes.md](contracts/componentes.md) § 1 (`ComparacionValores`): tabla con `<caption>`, "Dato · Publicado vigente · Nuevo", fondo destacado e insignia de advertencia "Cambia" en las filas que cambian; apilada a 360 px
- [X] T070 [US2] Incluir `_panel_origen.html` y `_comparacion_valores.html` en cada bloque con origen de `templates/resultados/admin/panel.html` (el panel de revisión de [001]) y `publicar.html` — no en los formularios de edición `numeros.html` ni `premios.html`, que el contrato no incluye — (abierto en publicación; la advertencia de pérdida en la lista de advertencias a confirmar), cargando los datos desde `resultados/views_admin.py` con las funciones de T066 (hace pasar T062; depende de T066 a T069)
- [X] T071 [US2] Agregar a `resultados/api_admin.py` los esquemas `OrigenBloqueDTO`, `DatoOrigenDTO`, `ComparacionDatoDTO` y los campos `origen` y `comparacion` en `PanelSorteo` y `RevisionPublicacion` ([contracts/api.md](contracts/api.md) § 2 y § 3; `descarga` queda nulo hasta US5); luego `exportar_contratos` y `npm run api:tipos -w frontend` (hace pasar T064; depende de T066, T067)
- [X] T072 [P] [US2] Crear `frontend/src/components/panel-origen.tsx` y `frontend/src/components/panel-origen.stories.tsx` (mismo marcado que T068; hace pasar su parte de T065)
- [X] T073 [P] [US2] Crear `frontend/src/components/comparacion-valores.tsx` y `frontend/src/components/comparacion-valores.stories.tsx` (mismo marcado que T069; hace pasar su parte de T065)
- [X] T074 [US2] Usar `PanelOrigen` y `ComparacionValores` en `frontend/src/app/administracion/concursos/[numero]/page.tsx` y `frontend/src/app/administracion/concursos/[numero]/[modalidad]/[bloque]/publicar/page.tsx` (no en `_bloque.tsx`, el formulario de edición), con la advertencia de pérdida en la lista de advertencias a confirmar (depende de T071 a T073)
- [X] T075 [US2] Crear `e2e/recorridos/004-hu02-publicar.spec.ts` (quickstart §§ 4.1 a 4.6): carga sobre un sorteo publicado (con `procesarCargas()` después de confirmar), el visitante no ve cambios, origen y "Cambia" en el bloque, "Conservado de la versión anterior", confirmación de "Se pierde un dato publicado", publicación y visibilidad pública con "Corregido el dd/mm/aaaa"; con y sin scripts, axe, 360 px, Django y Next.js (depende de T070, T074)

**Punto de control**: US1 y US2 funcionan; lo cargado se revisa y se publica en las dos interfaces.

---

## Fase 5: Historia de usuario 3 — Moverse por Administración en dos niveles (Prioridad: P1)

**Objetivo**: "Administración" abre una pantalla de entrada con "Administrar sorteos" y "Administrar permisos"; "Administrar sorteos" es el listado de [001] con "Extraer sorteo" y "Cargar sorteo" iguales; toda pantalla de Administración muestra la ruta de navegación.

**Prueba independiente**: un administrador hace clic en "Administración", ve las dos tarjetas, entra a "Administrar sorteos", ve los dos botones iguales y sin el enlace "Extracción histórica de sorteos", y cada uno lo lleva a su pantalla; la ruta de navegación permite volver a cada nivel; una cuenta común no ve el enlace y recibe "Sin permisos para acceder a esta sección" en cada dirección. Quickstart § 2.

### Pruebas de la historia 3 ⚠️

- [X] T076 [P] [US3] Prueba de integración en `tests/integration/test_004_hu03_navegacion.py` ([004] AC-3.1 a AC-3.6, FR-001 a FR-005): el enlace "Administración" del encabezado apunta a `/administracion/` y no figura para visitantes ni cuentas comunes; `/administracion/` muestra dos `TarjetaOpcion` con título y descripción; `/administracion/concursos/` tiene `<h1>` "Administrar sorteos", los botones "Extraer sorteo" (→ `/administracion/extracciones/`) y "Cargar sorteo" (→ `/administracion/cargas/`) con la **misma clase de variante**, y no contiene "Extracción histórica de sorteos"; cada pantalla bajo `/administracion/` tiene `RutaNavegacion` con los niveles de [contracts/rutas.md](contracts/rutas.md) § 3 y los enlaces "Volver a sorteos" siguen; sin sesión → "Ingresar", cuenta común → 403; agregar la fila de `/administracion/` a `tests/integration/test_matriz_acceso.py`
- [X] T077 [P] [US3] Prueba de API en `tests/api/test_inicio_admin_api.py`: `GET /api/v1/admin/inicio/` devuelve `InicioAdministracionDTO` con las dos opciones (`clave`, `titulo`, `descripcion`, `href`), 401, 403, `no-store`; agregar su fila a `tests/api/test_matriz_acceso_api.py`
- [X] T078 [P] [US3] Prueba Vitest en `frontend/src/components/tarjeta-opcion.test.tsx`: toda la tarjeta es un `<a>` con `<h2>` y `<p>`, nombre accesible = título, descripción con `aria-describedby`

### Implementación de la historia 3

- [X] T079 [US3] Crear `quini6/vistas_admin.py` con la vista `inicio` (`administrador_requerido`, `no_store`) y su ruta `/administracion/` en `quini6/urls.py`
- [X] T080 [P] [US3] Crear `templates/ui/_tarjeta_opcion.html` según [contracts/componentes.md](contracts/componentes.md) § 1 (`TarjetaOpcion`), en rejilla de dos columnas de igual tamaño y una columna a 360 px
- [X] T081 [US3] Crear `templates/administracion/inicio.html`: `RutaNavegacion` "Administración", `<h1>` `adm.titulo` y dos `_tarjeta_opcion.html` (`adm.opcion_sorteos` + `adm.opcion_sorteos_ayuda` → `/administracion/concursos/`; `adm.opcion_permisos` + `adm.opcion_permisos_ayuda` → `/administracion/permisos/`) (depende de T079, T080)
- [X] T082 [US3] En `templates/base.html`, el enlace `nav.administracion` apunta a `/administracion/`
- [X] T083 [US3] En `templates/resultados/admin/listado.html`: `RutaNavegacion` Administración › Administrar sorteos, `<h1>` `admin.titulo_listado`, botones `adm.extraer` (→ `/administracion/extracciones/`) y `admin.crear` (→ `/administracion/cargas/`) con la **misma** variante de `{% clases 'boton' %}`, uno junto al otro y apilados a todo el ancho a 360 px; retirar el enlace literal "Extracción histórica de sorteos"
- [X] T084 [US3] Agregar `RutaNavegacion` con los niveles de [contracts/rutas.md](contracts/rutas.md) § 3 a `templates/resultados/admin/concurso_form.html` (… › Cargar sorteo › Cargar a mano), `panel.html`, `numeros.html`, `premios.html`, `publicar.html`, `historial.html` y a `templates/extracciones/inicio.html`, `extraccion.html`, `sorteo.html` y `eliminar.html` (… › Extraer sorteo [› Extracción del …]), conservando los `BackLink` existentes
- [X] T085 [US3] Crear `quini6/api_inicio.py` con `GET /admin/inicio/` (`@nivel("A")`, `InicioAdministracionDTO`) y registrarlo en `quini6/api.py`; luego `exportar_contratos` y `npm run api:tipos -w frontend` (hace pasar T077)
- [X] T086 [P] [US3] Crear `frontend/src/components/tarjeta-opcion.tsx` y `frontend/src/components/tarjeta-opcion.stories.tsx` (mismo marcado que T080; hace pasar T078)
- [X] T087 [US3] Crear `frontend/src/app/administracion/page.tsx` (pide `GET /api/v1/admin/inicio/` y presenta su 401/403; mismo contenido que T081) (depende de T085, T086)
- [X] T088 [US3] En `frontend/src/app/_componentes/nav-bar.tsx`, el enlace `nav.administracion` apunta a `/administracion/` (la sección activa sigue siendo todo `/administracion/`)
- [X] T089 [US3] En `frontend/src/app/administracion/concursos/page.tsx`, título "Administrar sorteos" y los dos botones con la misma variante (`cva`), sin el enlace a la extracción; agregar `RutaNavegacion` a todas las páginas bajo `frontend/src/app/administracion/concursos/` y `frontend/src/app/administracion/extracciones/` con los niveles de T084
- [X] T090 [US3] Ajustar los guiones de [003] que usan el enlace "Administración" para llegar al listado (`e2e/recorridos/hu09-tablas.spec.ts`, `hu11-lenguaje.spec.ts`, `hu12-tema.spec.ts`, `sesion-compartida.spec.ts`, `zoom-teclado.spec.ts`) y los que esperaban el título "Administración de sorteos"
- [X] T091 [US3] Crear `e2e/recorridos/004-hu03-navegacion.spec.ts` (quickstart §§ 2.1 a 2.7): dos niveles, botones iguales (mismo tamaño medido con `boundingBox`), ruta de navegación recorrible con el teclado, acceso negado a cuenta común; con y sin scripts, axe, 360 px, Django y Next.js (depende de T081 a T089)

**Punto de control**: las tres historias P1 funcionan; la carga se encuentra desde el menú.

---

## Fase 6: Historia de usuario 4 — Administrar permisos desde la pantalla (Prioridad: P2)

**Objetivo**: "Administrar permisos" lista los administradores, permite otorgar el permiso por correo y quitarlo con página de confirmación, nunca deja la aplicación sin administradores (pantalla, consola o dos quitas simultáneas) y muestra el historial de solo agregado.

**Prueba independiente**: con `admin1`, `admin2` y `comun`, `admin1` otorga el permiso a `comun`, se lo quita a `admin2` (que con su sesión abierta pierde el acceso en su siguiente consulta) y no puede quitárselo al último que queda; cada cambio figura en el historial; `quitar_admin` por consola también rechaza al último. Quickstart § 5.

### Pruebas de la historia 4 ⚠️

- [X] T092 [P] [US4] Prueba de integración en `tests/integration/test_004_hu04_permisos.py` ([004] AC-4.1 a AC-4.7, FR-021 a FR-024): lista por correo con "Cuenta actual"; otorgar → aviso `permisos.otorgado` y la cuenta ve "Administración" en su siguiente consulta; correo inexistente / ya administrador → error junto al campo y nada cambia; quitar → página de confirmación GET con el correo, POST → 303 con `permisos.quitado`, y la cuenta afectada recibe 403 en su siguiente consulta con la sesión abierta; quitarse el propio permiso con otros administradores → 303 a `/` con `permisos.quitado_propio`; último administrador → 303 a `/administracion/permisos/` con `permisos.ultimo_admin` y el permiso se conserva; quitar a una cuenta que no es administradora → 404; historial del más reciente al más antiguo con fecha y hora, autor, cuenta y acción; agregar las filas de permisos a `tests/integration/test_matriz_acceso.py`
- [X] T093 [P] [US4] Prueba de comandos en `tests/integration/test_004_comandos_permisos.py` ([004] AC-4.8, RN-18, RN-19, [contracts/comandos.md](contracts/comandos.md)): `otorgar_admin` registra `CambioPermiso` con autor nulo ("consola"), ya administradora → código 0 sin registro, inexistente → código 1; `quitar_admin` → `permisos.quitado`, inexistente → código 1, último → `permisos.ultimo_admin` con código 1
- [X] T094 [P] [US4] Prueba de solo agregado en `tests/integration/test_004_cambio_permiso.py` ([004] RN-19): el `QuerySet` y el modelo `CambioPermiso` rechazan `update`, `delete` y guardar una fila existente (mismo patrón que `RegistroCambio`)
- [X] T095 [P] [US4] Prueba de concurrencia en `tests/integration/test_004_concurrencia_permisos.py`, marcada para correr solo con PostgreSQL 16 (CI) ([004] SC-007, RN-18): con dos administradores, dos quitas simultáneas entre sí en hilos → exactamente una se rechaza con `ULTIMO_ADMIN` y queda un administrador
- [X] T096 [P] [US4] Pruebas de API en `tests/api/test_permisos_api.py` ([contracts/api.md](contracts/api.md) § 2 "Permisos"): `GET /admin/permisos/` (`PermisosDTO`), `POST /admin/permisos/` (201; 422 `correo` con `permisos.no_existe` / `permisos.ya_es_admin`), `GET /admin/permisos/{id}/quitar/` (404 si no es administradora), `POST …/quitar/` (200 `{correo, era_cuenta_actual}`; 409 `permisos.ultimo_admin`); 401, 403, CSRF, `no-store`, `Idempotency-Key`; agregar sus filas a `tests/api/test_matriz_acceso_api.py`

### Implementación de la historia 4

- [X] T097 [US4] Agregar a `cuentas/models.py` el modelo `CambioPermiso` según [data-model.md](data-model.md) § 1.4 (`fecha_hora`, `autor` FK nulo `PROTECT` — nulo = "consola", `cuenta` FK `PROTECT`, `accion` `OTORGAR · QUITAR`, orden del más reciente al más antiguo) con su `QuerySet` de solo agregado, y generar `cuentas/migrations/0002_cambio_permiso.py` (hace pasar T094)
- [X] T098 [US4] Agregar `otorgar_permiso(autor, correo)` y `quitar_permiso(autor, cuenta)` a `cuentas/servicios.py` ([004] R-15): errores como valores (`NO_EXISTE`, `YA_ES_ADMIN`, `NO_ES_ADMIN`, `ULTIMO_ADMIN`); la quita, en una transacción, bloquea con `select_for_update` todas las cuentas administradoras en orden de id, cuenta las que quedan y rechaza si quedaría cero; cada cambio agrega un `CambioPermiso` (depende de T097)
- [X] T099 [US4] Reescribir `cuentas/management/commands/otorgar_admin.py` y `quitar_admin.py` sobre los servicios de T098 con `autor=None`, los textos del catálogo y los códigos de salida de [contracts/comandos.md](contracts/comandos.md) (hace pasar T093)
- [X] T100 [US4] Crear `cuentas/consultas.py` con `administradores()` (por correo) e `historial_permisos(pagina)` (paginado, del más reciente al más antiguo), y agregar `OtorgarPermisoForm` (campo correo con la etiqueta `permisos.correo` y `clave_idempotencia`) a `cuentas/forms.py`
- [X] T101 [US4] Crear `cuentas/views_permisos.py` con las rutas de [contracts/rutas.md](contracts/rutas.md) § 1 (`GET/POST /administracion/permisos/`, `GET/POST /administracion/permisos/{id}/quitar/`), `administrador_requerido`, `no_store`, `@reanudable`, idempotencia, 303 con aviso y los destinos de AC-4.6 y RN-18; registrar las rutas en `cuentas/urls.py` (hace pasar T092; depende de T098, T100)
- [X] T102 [P] [US4] Crear `templates/cuentas/permisos.html`: `RutaNavegacion` Administración › Administrar permisos, `<h1>` `permisos.titulo`, tabla "Cuentas con permiso de administrador" (correo, insignia "Cuenta actual", menú ⋮ `<details class="menu-acciones">` con "Quitar permiso"), formulario "Otorgar permiso" (`_campo.html` correo + botón "Otorgar permiso" / "Otorgando…") e "Historial de permisos" (tabla paginada con fecha y hora, realizado por — correo o `permisos.consola` —, cuenta y acción; `EmptyState` `permisos.sin_historial`)
- [X] T103 [P] [US4] Crear `templates/cuentas/permisos_quitar.html`: `RutaNavegacion` … › Quitar permiso, pregunta `permisos.confirmar_quitar` con el correo, ayuda `permisos.confirmar_quitar_ayuda`, botón de peligro "Quitar permiso" / "Quitando…" y "Cancelar" (→ `/administracion/permisos/`), como `templates/extracciones/eliminar.html`
- [X] T104 [US4] Agregar a `cuentas/api.py` las cuatro operaciones de permisos de [contracts/api.md](contracts/api.md) § 2 y los esquemas `PermisosDTO`, `AdministradorDTO`, `CambioPermisoDTO` (§ 3), `@nivel("A")`, avisos de sesión; luego `exportar_contratos` y `npm run api:tipos -w frontend` (hace pasar T096; depende de T098, T100)
- [X] T105 [US4] Crear `frontend/src/app/administracion/permisos/page.tsx`, `frontend/src/app/administracion/permisos/acciones.ts` (Server Actions `otorgar` y `quitar` con `Idempotency-Key`, 422 junto al campo, 409 como aviso, destino `/` al quitarse el propio permiso) y `frontend/src/app/administracion/permisos/avisar/route.ts` (redirección relativa), con el mismo contenido que T102 (`DataTable`, `ActionMenu`, `Field`, `BotonEnviar`, `Pagination`, `EmptyState`) (depende de T104)
- [X] T106 [US4] Crear `frontend/src/app/administracion/permisos/[id]/quitar/page.tsx` (mismo contenido que T103) y abrir la confirmación con `ConfirmDialog` desde el menú ⋮ como mejora con scripts, igual que la eliminación de extracciones (`administracion/extracciones/@modal/`) (depende de T105)
- [X] T107 [US4] Crear `e2e/recorridos/004-hu04-permisos.spec.ts` (quickstart §§ 5.1 a 5.7): otorgar, errores del campo, quitar con confirmación, pérdida de acceso con la sesión abierta, último administrador, quitarse el propio permiso, historial; con y sin scripts, axe, 360 px, Django y Next.js (depende de T101 a T106)

**Punto de control**: los permisos se administran desde la pantalla y por consola con RN-18.

---

## Fase 7: Historia de usuario 5 — Saber de dónde viene cada dato cargado (Prioridad: P2)

**Objetivo**: el historial del sorteo muestra "Cargar desde archivo" con el archivo y la versión del contrato, y qué versión sustituyó a cuál al publicar; "Cargar sorteo" lista las cargas anteriores con su resumen; cada archivo se descarga tal como se subió, solo para administradores y como CSV adjunto.

**Prueba independiente**: un administrador carga dos archivos sucesivos con valores distintos para el mismo sorteo, publica ambos y en el historial ve las dos versiones, cada una con su archivo y cuál reemplazó a cuál; en "Cargar sorteo" ve la lista de cargas, abre un resumen y descarga un archivo (también uno que no se pudo cargar) con su nombre original. Quickstart §§ 4.7 a 4.9.

### Pruebas de la historia 5 ⚠️

- [X] T108 [P] [US5] Prueba de integración en `tests/integration/test_004_hu05_trazabilidad.py` ([004] AC-5.1 a AC-5.4, FR-015, FR-025, FR-026, NFR-005): el historial muestra "Cargar desde archivo" con fecha y hora, administrador, archivo, versión del contrato y valor anterior y nuevo; al publicar una versión con origen, `RegistroCambio.origen` queda completo y el historial muestra qué versión sustituyó a cuál y desde qué archivo, y la anterior sigue consultable; "Calculado: <cálculo>" para el administrador y el mismo valor sin marca para el visitante tras publicar; "Cargas anteriores" con fecha y hora, administrador, archivos y resultado, paginada y con `EmptyState` sin cargas; `GET /administracion/cargas/{id}/archivos/{orden}/` devuelve el contenido byte a byte (también uno latin-1 que no se pudo cargar) con `Content-Type: text/csv; charset=utf-8`, `Content-Disposition: attachment` con `filename` ASCII saneado y `filename*` UTF-8, `X-Content-Type-Options: nosniff` y `Cache-Control: no-store`; 404 para una carga En revisión; 403 para cuenta común; agregar la fila de la descarga a `tests/integration/test_matriz_acceso.py`
- [X] T109 [P] [US5] Ampliar `tests/api/test_admin_sorteos_api.py`: `GET /admin/sorteos/{numero}/historial/` devuelve `origen: {carga, archivo, version_contrato}` y la acción `CARGAR_DESDE_ARCHIVO` con su texto; `OrigenBloqueDTO.descarga` apunta a la ruta HTML de descarga; `ArchivoResultadoDTO.descarga` en `CargaDetalle` terminada

### Implementación de la historia 5

- [X] T110 [US5] En `publicar` de `resultados/servicios.py`, completar `RegistroCambio.origen` con `{carga, archivo, version_contrato}` cuando la versión publicada tiene `OrigenVersion` ([004] R-09, AC-5.2)
- [X] T111 [US5] Mostrar en `templates/resultados/admin/historial.html` (con `resultados/templatetags/cambios.py`) la acción `admin.accion_cargar_archivo`, el archivo y la versión del contrato de `origen`, y en las publicaciones con origen, qué versión sustituyó a cuál y desde qué archivo (depende de T110)
- [X] T112 [US5] Agregar la vista `descargar` y la ruta `GET /administracion/cargas/{id}/archivos/{orden}/` a `cargas/views.py` y `cargas/urls.py` según [research.md](research.md) R-14 (solo cargas confirmadas, `administrador_requerido`, cabeceras de T108)
- [X] T113 [US5] Agregar a `templates/cargas/inicio.html` la sección "Cargas anteriores" (tabla paginada con fecha y hora, administrador, archivos con su resultado y enlace al resumen; `EmptyState` `carga.sin_cargas`) con `listar_cargas`, y el enlace "Descargar <nombre>" en `templates/ui/_resumen_archivo.html` (resumen final) y en `templates/ui/_panel_origen.html` (depende de T112)
- [X] T114 [US5] En `resultados/api_admin.py`, `origen` en `CambioRegistrado` y el texto de `CARGAR_DESDE_ARCHIVO`; completar `OrigenBloqueDTO.descarga` y `ArchivoResultadoDTO.descarga` en `cargas/api.py`; luego `exportar_contratos` y `npm run api:tipos -w frontend` (hace pasar T109)
- [X] T115 [US5] En Next.js: el historial con el origen en `frontend/src/app/administracion/concursos/[numero]/historial/page.tsx`; la sección "Cargas anteriores" (`DataTable`, `Pagination`, `EmptyState`) en `frontend/src/app/administracion/cargas/page.tsx`; el enlace de descarga en `frontend/src/components/resumen-archivo.tsx` y `frontend/src/components/panel-origen.tsx` (la descarga siempre la atiende Django) (depende de T114)
- [X] T116 [US5] En `infra/Caddyfile`, agregar `/administracion/cargas/*/archivos/*` a la regla 1 (`@django_siempre`) ([contracts/rutas.md](contracts/rutas.md) § 4)
- [X] T117 [US5] Crear `e2e/recorridos/004-hu05-trazabilidad.spec.ts` (quickstart §§ 4.7 a 4.9): dos cargas sucesivas (con `procesarCargas()` después de cada confirmación) y publicación, historial con archivo y sustitución, marca "Calculado" solo para el administrador, lista de cargas, resumen y descarga con su nombre original (`X-Interfaz: django` en la descarga detrás de Caddy); con y sin scripts, axe, 360 px, Django y Next.js (depende de T110 a T116)

**Punto de control**: las cinco historias funcionan de forma independiente en las dos interfaces.

---

## Fase 8: Verificación y cierre (aspectos transversales)

**Propósito**: convivencia de interfaces, presupuesto de JavaScript, verificación manual y mantenimiento de la memoria técnica.

- [X] T118 Agregar los patrones de la pantalla 7 de [contracts/rutas.md](contracts/rutas.md) § 4 (`/administracion/` exacto, `/administracion/cargas/`, `/administracion/cargas/*`, `/administracion/permisos/`, `/administracion/permisos/*`) a `E2E_RUTAS_NEXT` del entorno de pruebas en `e2e/apoyo/convivencia.ts` / `e2e/playwright.config.ts` y documentarlos en el comentario de `QUINI6_RUTAS_NEXT` de `compose.yaml`; verificar `X-Interfaz: next` en las pantallas nuevas y `django` en la descarga
- [ ] T119 Correr `npm run e2e` completo (guiones `004-hu01` a `004-hu05` y los de [003] ajustados) contra Django y detrás de Caddy contra Next.js, con y sin scripts; axe sin críticos ni graves y sin desplazamiento horizontal a 360 px (SC-009); corregir lo que falle
- [ ] T120 Medir con `npm run lhci -- --base <enrutador> --ingreso <Django directo>` las páginas `/administracion/`, `/administracion/cargas/`, `/administracion/cargas/{id}/` y `/administracion/permisos/`: ≤ 200 kB de JavaScript comprimido ([003] R-24); agregarlas a `lighthouserc.json` si corresponde
- [ ] T121 Verificar la paridad de motores: `pytest` contra PostgreSQL 16 (`docker compose up -d db`), incluidas T030 y T095, y contra SQLite
- [X] T122 `ruff check .`, `pytest`, `npm run lint -w frontend`, `npm run typecheck -w frontend` y `npm run test -w frontend` en verde
- [ ] T123 Recorrido manual de [quickstart.md](quickstart.md) §§ 2 a 6 en las dos interfaces, incluidos SC-001 (≤ 10 minutos con una persona que no usó la función) y SC-002 (20 sorteos al azar de un archivo anual real); registrar el resultado en `specs/004-administracion-carga-csv/checklists/validacion-quickstart.md`
- [X] T124 Agregar `python manage.py procesar_cargas` (trabajador de las cargas, en otra terminal, una sola instancia) a "Arranque y pruebas en local" de `CLAUDE.md` y a las instrucciones de despliegue como un servicio más junto a `procesar_extracciones` ([004] P-04)
- [X] T125 Actualizar `specs/README.md` con la fila de la feature 004 y su estado
- [ ] T126 Conmutación de la pantalla 7 en producción según [003] R-27/R-28 (franja, 14 días de estabilización, registro en el plan de [003]) — **solo cuando el responsable lo indique**
- [X] T127 **Mantenimiento**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec ("[004] …"). No incluir entradas por incluir: solo información transversal y relevante para futuras features, por ejemplo: la carga escribe en resultados solo por `resultados/servicios.py` y nunca publica; `dominio/carga/` lee las tres versiones del contrato y una versión nueva del CSV exige su gramática; `OrigenVersion` y `RegistroCambio.origen` solo para administración; el trabajador `procesar_cargas` aparte de `procesar_extracciones`; el permiso de administrador se cambia solo por `cuentas.servicios` con RN-18 e historial `CambioPermiso`; `RutaNavegacion` en toda pantalla de Administración; y reemplazar la línea de Auth que dice que el admin "se otorga con `manage.py otorgar_admin|quitar_admin`"

---

## Dependencias y orden de ejecución

### Dependencias entre fases

- **Fase 1 (Preparación)**: sin dependencias; empieza de inmediato.
- **Fase 2 (Base)**: depende de la Fase 1; **bloquea todas las historias**.
- **Fases 3 a 7 (historias)**: dependen de la Fase 2.
- **Fase 8 (Cierre)**: depende de las historias que se quieran entregar.

### Dependencias entre historias

- **US1 (P1)**: solo de la base. Es el MVP.
- **US2 (P1)**: necesita versiones con `OrigenVersion`, que crea US1 (T039). Sus pruebas pueden armarse con `crear_origen_version` (T015), así que T062 a T065 y T066 a T069 pueden empezar en paralelo a US1; T070 en adelante, después de T039.
- **US3 (P1)**: independiente; "Cargar sorteo" apunta a `/administracion/cargas/`, que existe desde US1 (T046). Puede hacerse en paralelo a US1 y US2.
- **US4 (P2)**: independiente de las demás; `/administracion/permisos/` es destino de una tarjeta de US3 pero se prueba solo.
- **US5 (P2)**: depende de US1 (cargas, archivos) y de US2 (`_panel_origen.html`, `panel-origen.tsx`, donde suma la descarga).

### Dentro de cada historia

- Pruebas primero (deben fallar), después dominio → servicios → vistas y plantillas → API → Next.js → guion E2E.
- Cada cambio de API va seguido de `exportar_contratos` y `npm run api:tipos -w frontend` antes de tocar las páginas de Next.js.
- Tareas que editan el mismo archivo no van en paralelo: `resultados/servicios.py` (T038, T039, T067, T110), `cargas/servicios.py` (T041 a T043), `cargas/views.py` (T046, T112), `resultados/api_admin.py` (T071, T114), `infra/Caddyfile` (T059, T116), `templates/cargas/inicio.html` (T049, T113).

### Oportunidades de paralelismo

- Fase 1: T002 a T005 en paralelo.
- Fase 2: pruebas T007 a T010 en paralelo; T012, T016 y T017 en paralelo con T011.
- US1: las 15 pruebas T018 a T032 en paralelo; plantillas T047 y T048; componentes T053 a T055.
- US2: T062 a T065; T068, T069, T072 y T073.
- US3: T076 a T078; T080 y T086.
- US4: T092 a T096; T102 y T103.
- US5: T108 y T109.
- Con varias personas: tras la base, una toma US1 + US5, otra US3 + US4 y otra prepara las pruebas y componentes de US2.

---

## Ejemplo de paralelismo: historia 1

```text
# Todas las pruebas de dominio a la vez:
T018 tests/unit/carga/test_gramaticas.py
T019 tests/unit/carga/test_lectura.py
T020 tests/unit/carga/test_interpretacion.py
T021 tests/unit/carga/test_planificacion.py
T022 tests/unit/carga/test_revision.py
T023 tests/unit/carga/test_sin_desconocidos.py

# Pruebas de integración y API a la vez:
T024 … T031 (tests/integration/test_004_*.py, tests/api/test_cargas_api.py)

# Componentes a la vez, una vez listo el dominio:
T047 templates/ui/_selector_archivos.html + static/js/selector-archivos.js
T048 templates/ui/_resumen_archivo.html
T054 frontend/src/components/selector-archivos.tsx
T055 frontend/src/components/resumen-archivo.tsx
```

## Ejemplo de paralelismo: historia 4

```text
T092 tests/integration/test_004_hu04_permisos.py
T093 tests/integration/test_004_comandos_permisos.py
T094 tests/integration/test_004_cambio_permiso.py
T095 tests/integration/test_004_concurrencia_permisos.py
T096 tests/api/test_permisos_api.py
# después de T101:
T102 templates/cuentas/permisos.html
T103 templates/cuentas/permisos_quitar.html
```

---

## Estrategia de implementación

### MVP primero (solo US1)

1. Fase 1 (preparación) y Fase 2 (base).
2. Fase 3 (US1): carga de archivos en Django, API y Next.js, con `procesar_cargas`.
3. **Parar y validar**: quickstart §§ 3.1 a 3.14 y `004-hu01-cargar.spec.ts` en las dos interfaces. Se llega por la URL `/administracion/cargas/`; el botón llega con US3.

### Entrega incremental

1. Base → US1 (MVP: los CSV de [002] tienen destino).
2. US2 → lo cargado se revisa y se publica (llega al público).
3. US3 → la carga se encuentra desde "Administración" (cierra las P1).
4. US4 → permisos sin consola.
5. US5 → trazabilidad completa y descarga de archivos.
6. Fase 8 → cierre, `CLAUDE.md` y conmutación cuando el responsable lo indique.

Cada historia se valida con su guion E2E y su sección del quickstart antes de pasar a la siguiente, sin romper las anteriores.

---

## Notas

- [P] = archivos distintos y sin dependencias pendientes; [USn] vincula la tarea con su historia para la trazabilidad.
- Las reglas de negocio de la carga se prueban en `tests/unit/carga/` sin base de datos; la integración solo verifica que vistas, servicios y trabajador las aplican.
- Ninguna tarea agrega dependencias: biblioteca estándar (`csv`, `hashlib`, `decimal`) y lo que ya está en los `package.json`.
- Confirmar con un commit después de cada tarea o grupo lógico; detenerse en cada punto de control para validar la historia.

---

# Ampliación (26/11/2026): HU-06 a HU-09 en "Administrar sorteos"

**Entrada**: [spec.md](spec.md) HU-06 a HU-09 (RN-21 a RN-26, D-04 a D-07, clarify del 26/11/2026), [plan.md](plan.md) fases 7 a 10, [research.md](research.md) R-21 a R-30, [data-model.md](data-model.md) § 6 a § 9, [contracts/api.md](contracts/api.md) § 5, [contracts/rutas.md](contracts/rutas.md) § 5, [contracts/componentes.md](contracts/componentes.md) § 4, [contracts/comandos.md](contracts/comandos.md) § Ampliación, [contracts/mensajes-ampliacion.md](contracts/mensajes-ampliacion.md) y [quickstart.md](quickstart.md) § 7 a § 12.

**Organización** (las fases 1 a 8 de arriba no cambian):

- **Fase 9 y Fase 10** = Fase 7 del plan (aprobaciones, catálogo, dominio, datos de prueba) y la parte común de la Fase 8 (evaluación por bloque compartida y modelos del lote).
- **Fases 11 a 14** = una fase por historia, en orden de prioridad: P1 (US6, US7, US8) y P2 (US9). Igual que en las fases 3 a 7, **cada historia incluye su API, sus componentes React y sus páginas de Next.js** (FR-041 exige las dos interfaces desde el inicio), en lugar de agruparlos en la Fase 10 del plan.
- **Fase 15** = cierre de la Fase 10 del plan (verificación, `README` y mantenimiento de `CLAUDE.md`).

**Historias**: US6 = HU-06 (páginas y filtros), US7 = HU-07 (columna "Revisión"), US8 = HU-08 (publicar sorteos filtrados), US9 = HU-09 (eliminar sorteo).

**Pruebas**: se incluyen por las mismas razones que en las fases anteriores (Const. XI, `CLAUDE.md`, research R-30). Dentro de cada historia, **las pruebas se escriben primero y deben fallar**.

**Convenciones**: las de "Convenciones para todas las tareas" del inicio, más estas:

- Los textos salen de `contracts/mensajes.md` § 6 a § 9 (adonde T129 mueve las tablas de `mensajes-ampliacion.md`).
- El listado y la publicación usan **la misma evaluación por bloque** (T140, T141): ninguna tarea recalcula la situación de revisión por su cuenta (SC-013).
- La revisión, la completitud y la situación nunca se guardan: se calculan en cada consulta.
- Solo `resultados.servicios.eliminar_concurso` borra un sorteo, su registro de cambios y sus jugadas (T193, prueba estructural T188).

---

## Fase 9: Preparación de la ampliación

**Propósito**: aprobaciones del responsable, catálogo de textos y datos de prueba que usan todas las historias de la ampliación.

**⚠️ CRÍTICO**: T128 se cumple antes que cualquier otra tarea de la ampliación (plan, "Ampliación": las fases 7 a 10 empiezan con P-05, P-06 y api.md § 5 aprobados).

- [X] T128 Registrar la aprobación del responsable de **P-05**, **P-06** y [contracts/api.md](contracts/api.md) § 5 en `specs/004-administracion-carga-csv/plan.md` ("Puntos a confirmar con el responsable") y cambiar el "Estado" de api.md § 5 a "aprobado el dd/mm/aaaa". En el mismo cambio, corregir en api.md § 5.1 la clave `lote.sin_bloques` del `422` de "Confirmar publicación" por `lote.ninguno`, que es la que define el catálogo ([contracts/mensajes-ampliacion.md](contracts/mensajes-ampliacion.md) § 8). Si el responsable cambia algún texto ‡, actualizarlo en `mensajes-ampliacion.md` antes de T129. Si rechaza P-05, detenerse: R-24 y T178 cambian.
- [X] T129 Agregar a `dominio/mensajes.py` **todas** las claves de [contracts/mensajes-ampliacion.md](contracts/mensajes-ampliacion.md) § 6 a § 9 con su redacción exacta: `listado.*`, `revision.*`, `lote.*`, `eliminar.*`, `form.trabajando_preparar` y `historial.publicacion_lote`. **En el mismo cambio**:
  - mover sus cuatro tablas a `specs/004-administracion-carga-csv/contracts/mensajes.md` como § 6 a § 9, con el mismo formato verificable (una clave por fila);
  - eliminar `contracts/mensajes-ampliacion.md`;
  - actualizar los enlaces a ese archivo en `plan.md`, `research.md` (R-28, P-06) y `contracts/componentes.md`;
  - ejecutar `python manage.py exportar_contratos` (regenera `contratos/mensajes.json`).
- [X] T130 [P] Ampliar `tests/unit/test_mensajes_004.py` (y `CATALOGO_004` de `tests/contrato_mensajes.py`, si el catálogo esperado se arma por secciones) para que verifique también § 6 a § 9 de `contracts/mensajes.md`. Debe comprobar que cada clave existe en `dominio/mensajes.py` con el mismo texto, incluidas `revision.con_errores` = "Con errores bloqueantes" y `lote.sin_filtros` con `{n}` (depende de T129).
- [X] T131 [P] Agregar a `tests/fabricas.py` la fábrica `crear_escenario_listado(cantidad, anios, con_pendientes)`. Crea sorteos deterministas con `bulk_create`, para que 1.000 sorteos se armen en pocos segundos, con un número y una fecha por sorteo en los años pedidos. Debe incluir al menos un caso de cada uno de estos:
  - Observado;
  - Borrador sin fuente registrada;
  - corrección con `OrigenVersion` que deja `NULL` un importe publicado (`PERDIDA_DATO`);
  - dos modalidades con los mismos seis números (advertencia de [001] RN-22);
  - dato "Sin corroborar";
  - listo para publicar;
  - todo publicado;
  - "En revisión" sin corrección;
  - publicado con 3 jugadas de una cuenta común;
  - Borrador sin jugadas.

  Agregar también las fábricas `crear_lote` y `crear_bloque_lote`, que se completan después de T142.
- [X] T132 Ampliar `quini6/management/commands/preparar_e2e.py` según [contracts/comandos.md](contracts/comandos.md) § Ampliación: 120 sorteos deterministas de dos años con `crear_escenario_listado` (T131), con los casos de [quickstart.md](quickstart.md) § 7. Exponer en `e2e/apoyo/datos.ts` los números de cada caso: Observado, sin fuente, pérdida de dato, mismos números, listos, publicado con jugadas y Borrador sin jugadas. Ajustar `tests/integration/test_preparar_e2e.py` (depende de T131).

---

## Fase 10: Base de la ampliación (prerrequisitos de US6 a US9)

**Propósito**: validar los filtros, tener una sola evaluación por bloque para el listado, el lote y la publicación individual (R-23), leer la situación de muchos sorteos a la vez (R-22) y crear los modelos del lote (data-model § 6). El filtro "Revisión" de US6, la columna de US7, el lote de US8 y la comprobación "en uso" de US9 dependen de esta fase.

**⚠️ CRÍTICO**: ninguna historia de la ampliación empieza antes de terminar esta fase.

### Pruebas de la base ⚠️ (escribir primero; deben fallar)

- [X] T133 [P] Pruebas de `leer_filtros` en `tests/unit/test_filtros_sorteos.py` ([004] RN-21, FR-031, FR-032, AC-6.8, R-21). Cada campo, válido, vacío e inválido:
  - `anio`: fuera de los años ofrecidos → `listado.anio_invalido`;
  - `numero_desde` y `numero_hasta`: entero positivo, o `listado.numero_invalido`;
  - `fecha_desde` y `fecha_hasta`: en `AAAA-MM-DD` y en `dd/mm/aaaa`; `31/02/2024` → `listado.fecha_invalida`;
  - `estado` (los tres de [001] RN-19) y `revision` (los cinco de RN-22): otro valor → `listado.opcion_invalida`.

  Además:
  - desde > hasta → `listado.numero_rango` / `listado.fecha_rango` en el campo "desde";
  - mismo número en los dos campos → válido;
  - con un solo campo inválido, el resultado es `ErroresFiltros` y no `FiltrosSorteos`;
  - `aplicados` cuenta los filtros con valor y `vacio` es verdadero sin ninguno;
  - los parámetros desconocidos se ignoran.
- [X] T134 [P] Pruebas de `evaluar_bloque` y `situacion` en `tests/unit/test_revision_sorteo.py` ([004] RN-22, R-23, data-model § 9).
  - Clasificación por código de `Observacion`:
    - `OBSERVADO`, `NO_BORRADOR` y los bloqueantes de [001] RN-22, incluida la falta de fuente → `CON_ERRORES`;
    - `PERDIDA_DATO` → `PUBLICACION_INDIVIDUAL`;
    - las demás advertencias de RN-22 o `sin_corroborar` → `CON_ADVERTENCIAS`;
    - nada → `LISTO`.
  - `situacion` aplica la prioridad CON_ERRORES › PUBLICACION_INDIVIDUAL › CON_ADVERTENCIAS › LISTO › SIN_PENDIENTES, y `bloques_afectados` cuenta solo los bloques en la situación ganadora (AC-7.2: "Con errores bloqueantes: 2 bloques" aunque haya otros listos).
  - Sin evaluaciones → `SIN_PENDIENTES`.
  - El módulo no importa Django.
- [X] T135 [P] Prueba de equivalencia en `tests/integration/test_004_contexto_revision.py` ([004] R-23, SC-013). Para cada caso de `crear_escenario_listado` (T131):
  - `revisar_para_publicar(version)` devuelve exactamente los mismos bloqueantes y advertencias, con el mismo orden y el mismo texto, que antes de la división. Fijar la salida actual como referencia **antes** de T140.
  - La evaluación de 50 sorteos con pendientes a la vez usa un número de consultas que no crece con la cantidad de sorteos (`django_assert_max_num_queries`).
- [X] T136 [P] Ampliar `tests/integration/test_004_modelos.py` con los modelos de [data-model.md](data-model.md) § 6:
  - `PublicacionLote` exige "`confirmada_en` nulo ⇔ `PREPARADA`" y "`finalizada_en` no nulo ⇔ `TERMINADA`";
  - `BloqueLote` exige "exactamente una no nula" de `version_numeros` y `version_premios`, y "`procesado_en` no nulo ⇔ `resultado` ≠ `PENDIENTE`";
  - `clase` ∈ `PUBLICAR · CON_ADVERTENCIAS · FUERA` y `resultado` ∈ `PENDIENTE · PUBLICADO · FUERA`.
- [X] T137 [P] Ampliar `tests/unit/carga/test_estructura_004.py` ([004] R-30):
  - `dominio/filtros_sorteos.py` y `dominio/revision_sorteo.py` no importan `django` ni apps del proyecto;
  - las consultas públicas (las mismas de T007) no nombran `PublicacionLote` ni `BloqueLote`.

### Implementación de la base

- [X] T138 Crear `dominio/filtros_sorteos.py` con `FiltrosSorteos` y `ErroresFiltros` (`dataclass(frozen=True)`, [data-model.md](data-model.md) § 9) y `leer_filtros(parametros, anios_disponibles) -> FiltrosSorteos | ErroresFiltros`.
  - Las fechas se leen con el lector de [002] (`dominio/extraccion/periodo.py`, `parsear_fecha`), que acepta `AAAA-MM-DD` y `dd/mm/aaaa`.
  - Errores como valores, con las claves del catálogo.
  - Agregar `a_parametros()`, que vuelve a armar `{campo: texto}` (fechas en `AAAA-MM-DD`) para los enlaces y los campos ocultos, y `resumen()`, que devuelve la lista de `(clave, valores)` del resumen de AC-6.6.

  Hace pasar T133.
- [X] T139 Crear `dominio/revision_sorteo.py`:
  - `SituacionRevision` (`Enum`, en el orden de prioridad de RN-22, cada valor con su clave `revision.*`);
  - `EvaluacionBloque` y `RevisionSorteo` (data-model § 9);
  - `evaluar_bloque(estado, bloqueantes, advertencias, sin_corroborar) -> EvaluacionBloque` y `situacion(evaluaciones) -> RevisionSorteo`, con la clasificación por código de R-23. Reutilizar `Observacion` de `dominio/consistencia.py` sin modificarlo.

  Hace pasar T134.
- [X] T140 Dividir `revisar_para_publicar` ([004] R-23).
  - En `resultados/consultas.py` (sección de solo administración), definir `ContextoRevision`: números actuales de las otras modalidades del sorteo, versión publicada vigente del bloque, si la versión tiene `OrigenVersion` y sus datos "Sin corroborar".
  - Agregar `contextos_revision(versiones) -> dict[version_id, ContextoRevision]`, que precarga en bloque para muchos sorteos (versiones, categorías, `OrigenVersion` y publicadas vigentes con `prefetch_related` o `values()`, sin consultas por bloque), y `contexto_revision(version)` para un solo bloque.
  - En `resultados/servicios.py`, reescribir `revisar_para_publicar(version, hoy=None)` con **la misma firma y el mismo resultado**: arma el contexto de un bloque y llama a las mismas funciones de `dominio/consistencia.py`. Agregar `evaluar_versiones(versiones, hoy=None) -> dict[version_id, EvaluacionBloque]`, que usa `contextos_revision` y `dominio.revision_sorteo.evaluar_bloque`.

  Hace pasar T135; depende de T139.
- [X] T141 Agregar a `resultados/consultas.py` ([004] R-22):
  - `resumen_por_bloque(concursos_qs)`: dos consultas planas con `values()` sobre `VersionNumeros` y `VersionPremios`, más `ModalidadConcurso`. Devuelve por sorteo sus bloques, su estado, la marca "En revisión" y las versiones pendientes (Borrador u Observado, incluidas las correcciones). Con eso se calculan la completitud de [001] RN-19 y `tiene_pendientes` sin precargar categorías.
  - `revision_de_sorteos(numeros, resumen) -> dict[numero, RevisionSorteo]`: evalúa con `evaluar_versiones` (T140) **solo** los sorteos con pendientes; los demás son `SIN_PENDIENTES` sin evaluarlos.

  Depende de T140.
- [X] T142 Agregar a `resultados/models.py` los modelos de [data-model.md](data-model.md) § 6.
  - `PublicacionLote`:
    - `creada_por` FK `PROTECT`;
    - `estado` `PREPARADA · EN_CURSO · TERMINADA`;
    - `creada_en`, `vence_en` (`creada_en + 60 min`) y `sesion` texto (64), con el SHA-256 de la clave de sesión y vacío desde que se confirma;
    - `filtros` JSON, `{}` = sin filtros;
    - `cotejo_confirmado` y `advertencias_confirmadas` booleanos;
    - `confirmada_en` y `finalizada_en` nulos, con las restricciones de T136;
    - `aviso_mostrado` booleano, `False` por defecto (AC-8.10, hallazgo U1);
    - índice `(estado, confirmada_en)`.
  - `BloqueLote`:
    - `lote` FK `CASCADE` y `concurso` FK `CASCADE`;
    - `modalidad` y `bloque` texto;
    - `version_numeros` y `version_premios` FK nulas `CASCADE`, con "exactamente una no nula";
    - `estado_visto` y `actualizada_en_vista`;
    - `clase` y `resultado` con los valores de T136;
    - `motivos` y `advertencias` JSON (lista de `{codigo, texto}`);
    - `es_correccion` booleano, `motivo_resultado` texto y `procesado_en` nulo;
    - índice `(lote, resultado)`.

  Generar `resultados/migrations/0004_publicacion_lote.py`, sin funciones exclusivas de un motor. Completar las fábricas `crear_lote` y `crear_bloque_lote` de T131. Hace pasar T136.

**Punto de control**: filtros validados, una sola evaluación por bloque, lectura de la situación en bloque y modelos del lote. Las historias pueden empezar.

---

## Fase 11: Historia de usuario 6 — Encontrar sorteos con páginas y filtros (Prioridad: P1) 🎯 MVP de la ampliación

**Objetivo**: "Administrar sorteos" muestra 50 sorteos por página con el total y el rango, se filtra por año, número, fecha, estado y revisión con el formulario plegable, y conserva filtros y página en la dirección (también al volver desde un sorteo). Funciona en Django y en Next.js, con y sin scripts.

**Prueba independiente**: con 520 sorteos de cinco años, el administrador:

1. ve "Sorteos 1 a 50 de 520";
2. filtra por 2024, va a la página 2, abre un sorteo y vuelve con "Volver a sorteos" a la misma página filtrada;
3. filtra por los números 3200 a 3210 y por un período;
4. ve los errores de un rango invertido;
5. quita los filtros.

Sin scripts funciona igual. Quickstart § 8.

### Pruebas de la historia 6 ⚠️

- [X] T143 [P] [US6] Prueba de integración en `tests/integration/test_004_listado.py` ([004] AC-6.1 a AC-6.11, FR-030 a FR-032, RN-21).
  - **Página**:
    - 50 sorteos por página, ordenados por fecha descendente y, a igual fecha, por número;
    - "Sorteos 1 a 50 de 523" en un elemento `role="status"`;
    - la paginación conserva los filtros en cada enlace, y la página actual lleva `aria-current="page"`;
    - cambiar un filtro quita `pagina`;
    - `?pagina=999` → la última página.
  - **Filtros**:
    - cada filtro solo, y combinados con "y";
    - "Año" ofrece solo los años con sorteos;
    - extremos incluidos en número y fecha;
    - "Estado" con los tres valores de [001] RN-19;
    - "Revisión" con los cinco valores, usando `revision_de_sorteos` de T141;
    - el resumen "Filtros: año 2024 · revisión: con errores bloqueantes".
  - **Filtros inválidos**:
    - 200 con el motivo junto a cada campo (`aria-invalid`, `aria-describedby`) y el listado **sin filtrar**;
    - filtros sin coincidencias → `listado.sin_coincidencias` y el enlace "Quitar filtros" a `/administracion/concursos/`.
  - **Formulario plegable**: `<details class="filtros">` `open` con filtros aplicados o con errores, cerrado sin ellos; `<form method="get" role="search" aria-label="Filtrar sorteos">`.
  - **Volver**:
    - "Ver sorteo" del ⋮ lleva `?volver=` con la dirección del listado, y el `BackLink` del panel y de sus páginas internas usa ese valor;
    - `volver` absoluto, con `//`, fuera de `/administracion/concursos/` o con un esquema → se ignora y se vuelve a `/administracion/concursos/`.
  - Nada se modifica: un volcado de las tablas de `resultados` es idéntico antes y después de filtrar.
- [X] T144 [P] [US6] Pruebas de API en `tests/api/test_sorteos_listado_api.py` ([contracts/api.md](contracts/api.md) § 5.1 y § 5.3).
  - `GET /api/v1/admin/sorteos/listado/` devuelve `ListadoSorteosAdminDTO` (`filtros`, `opciones`, `pagina` de 50 con `desde`, `hasta` y `total`), con las fechas de los filtros en `AAAA-MM-DD`.
  - Filtros inválidos → `422` por campo, con claves `listado.*` y `opciones`.
  - Página fuera de rango → la última.
  - `GET /api/v1/admin/sorteos/` sigue devolviendo la lista sin páginas.
  - 401, 403 con cuenta común y `no-store`.
  - Agregar sus filas a `tests/api/test_matriz_acceso_api.py`.
- [X] T145 [P] [US6] Prueba del marcado de `FiltrosSorteos` de Django en `tests/unit/test_filtros_sorteos_plantilla.py` ([contracts/componentes.md](contracts/componentes.md) § 4.1):
  - `<summary>` "Filtros" con "({n} aplicados)";
  - las etiquetas de cada campo;
  - `inputmode="numeric"` en los números;
  - `<input type="date">` en las fechas, sin `showPicker()` (CLAUDE.md D-27);
  - "Aplicar filtros" como botón y "Quitar filtros" como enlace;
  - el resumen debajo;
  - valores escapados.
- [ ] T146 [P] [US6] Prueba Vitest en `frontend/src/components/filtros-sorteos.test.tsx`, con las mismas comprobaciones de marcado que T145 y los errores junto al campo.
  - **Estado (26/11/2026)**: Escrita (`filtros-sorteos.test.tsx`); **sin correr**: Vitest no arranca en este entorno (Node 26: falla también con las pruebas existentes).

### Implementación de la historia 6

- [X] T147 [US6] Agregar a `resultados/consultas.py` ([004] R-21, R-22):
  - `opciones_filtros()`: años con `dates("fecha_sorteo", "year")`, estados y revisiones con sus textos del catálogo;
  - `listado_admin(filtros, pagina)`:
    - aplica año, número y fecha en la base;
    - calcula la completitud con `resumen_por_bloque` (T141) y filtra por "Estado";
    - si se filtra por "Revisión", evalúa con `revision_de_sorteos` todos los sorteos con pendientes que cumplen los demás filtros;
    - pagina con `quini6.tablas.paginar(..., tamano=50)`;
    - devuelve, para la página, las filas por modalidad que hoy arma la vista y la `RevisionSorteo` de cada sorteo.
  - Reemplazar en la vista el uso de `con_versiones` sobre **todos** los sorteos.

  Depende de T141.
- [X] T148 [US6] Agregar a `quini6/navegacion.py` la función `ruta_volver(valor, por_defecto="/administracion/concursos/")` ([004] R-21, AC-6.7). Solo acepta una ruta relativa que empiece con `/administracion/concursos/`: sin esquema, sin `//`, sin `\` y sin caracteres de control. Si no, devuelve `por_defecto`. Agregar su prueba unitaria en `tests/unit/test_ruta_volver.py`.
- [X] T149 [P] [US6] Crear `templates/ui/_filtros_sorteos.html` según [contracts/componentes.md](contracts/componentes.md) § 4.1 (`FiltrosSorteos`):
  - `_campo.html` para año, números, estado y revisión, y `_campo_fecha.html` para las fechas;
  - errores con `aria-describedby` y `aria-invalid`, y foco en el primer campo con error;
  - "Aplicar filtros" (principal) y "Quitar filtros";
  - el resumen de filtros;
  - rejilla en pantallas anchas y una columna a 360 px, con los estilos en `ui/dominio.css` y tokens semánticos.

  Regenerar los estilos con `npm run css`. Hace pasar T145.
- [X] T150 [US6] Cambiar `listado` en `resultados/views_admin.py` y `templates/resultados/admin/listado.html` según [contracts/componentes.md](contracts/componentes.md) § 4.3 y [contracts/rutas.md](contracts/rutas.md) § 5 (hasta aquí, sin la columna "Revisión", el botón del lote ni "Eliminar sorteo", que agregan US7, US8 y US9).
  - **Vista**:
    - `leer_filtros(request.GET, anios)`;
    - con errores, el listado sin filtrar y los errores en el formulario;
    - `listado_admin`.
  - **Plantilla**:
    - `RutaNavegacion` y `<h1>`;
    - los botones de T083;
    - `_filtros_sorteos.html`;
    - `listado.rango` con `role="status"`;
    - tabla apilada en tarjetas a 360 px;
    - ⋮ `<details class="menu-acciones">` con "Ver sorteo" → `/administracion/concursos/{n}/?volver=<dirección del listado>`;
    - `_paginacion.html` con `con_parametros`;
    - `_estado_vacio.html` con `listado.sin_coincidencias` y "Quitar filtros".

  Hace pasar T143 en su parte de Django; depende de T138, T147, T149.
- [ ] T151 [US6] Usar `ruta_volver(request.GET.get("volver"))` (T148) en el `BackLink` "Volver a sorteos" de `panel`, `numeros`, `premios`, `publicar`, `historial` y `modificar` de `resultados/views_admin.py`, y en sus plantillas de `templates/resultados/admin/`. Propagar `volver` en los enlaces y las redirecciones entre esas páginas. Depende de T148.
  - **Estado (26/11/2026)**: Hecho en el panel (ruta de navegación y `BackLink` con `volver`); falta propagar `volver` a las páginas internas del sorteo (números, premios, publicar, historial, modificar) y a sus redirecciones.
- [X] T152 [US6] Agregar a `resultados/api_admin.py` la operación `GET /admin/sorteos/listado/`, **declarada antes** de `/admin/sorteos/{numero}/`, con `@nivel("A")`. Lleva los esquemas `ListadoSorteosAdminDTO`, `FiltrosSorteosDTO` (fechas `AAAA-MM-DD`, `aplicados`, `resumen_texto`) y `SorteoListadoDTO` (`SorteoAdmin` de [003] + `acciones: ["ver"]`), y `422` por campo con `opciones` ([contracts/api.md](contracts/api.md) § 5). `revision` se agrega en US7 y `lote_en_curso` en US8. Después, `python manage.py exportar_contratos` y `npm run api:tipos -w frontend`. Hace pasar T144; depende de T147.
- [X] T153 [P] [US6] Crear `frontend/src/components/filtros-sorteos.tsx` (componente de servidor, mismo marcado que T149, sobre `field.tsx` y `date-field.tsx`) y `frontend/src/components/filtros-sorteos.stories.tsx`. Hace pasar T146.
- [X] T154 [US6] Crear `frontend/src/lib/volver.ts` con la misma regla que T148 y su prueba Vitest `frontend/src/lib/volver.test.ts`.
- [X] T155 [US6] Reescribir `frontend/src/app/administracion/concursos/page.tsx` sobre `GET /api/v1/admin/sorteos/listado/` con los `searchParams`, con el mismo contenido y orden que T150:
  - `RutaNavegacion`, `FiltrosSorteos`, el rango con `role="status"`, `DataTable`, el ⋮ con "Ver sorteo" y `volver`, `Pagination` con los filtros conservados, y `EmptyState`;
  - los `422` junto al campo.

  Usar `volver.ts` en el `BackLink` de las páginas bajo `frontend/src/app/administracion/concursos/[numero]/`. Depende de T152 a T154.
- [ ] T156 [US6] Ajustar `e2e/recorridos/admin-sorteos.spec.ts` de [003] (espera la lista sin páginas) y los guiones que cuentan filas del listado de administración (`hu09-tablas.spec.ts`, `hu11-lenguaje.spec.ts`) a la página de 50 y al formulario de filtros.
  - **Estado (26/11/2026)**: Pendiente: hay que correr los guiones de [003] contra el listado nuevo para ajustarlos.
- [ ] T157 [US6] Crear `e2e/recorridos/004-hu06-filtros.spec.ts` (quickstart § 8.1 a § 8.10):
  - el rango y las páginas;
  - el filtro por año que se conserva en la página 2, al abrir un sorteo y volver, con "Atrás" y al recargar;
  - números, fechas escritas y con el calendario, el resumen, los errores junto al campo, sin coincidencias y "Quitar filtros", y `?pagina=999`;
  - a 360 px, "Filtros (n aplicados)" plegado y el rango anunciado.
  - **Estado (26/11/2026)**: Pendiente: guion E2E sin escribir ni correr (necesita los servidores, Caddy y Playwright).

  Con y sin scripts, `getByRole`/`getByLabel` y textos del catálogo, axe y 360 px, contra Django y contra Next.js. Depende de T150 a T156.

**Punto de control**: el listado se pagina y se filtra en las dos interfaces. Esto ya resuelve "la lista se hace muy larga".

---

## Fase 12: Historia de usuario 7 — Ver qué sorteos necesitan revisión (Prioridad: P1)

**Objetivo**: la columna "Revisión" muestra, por sorteo, una de las cinco situaciones de RN-22 con icono, texto y cantidad de bloques. El panel del sorteo muestra la misma situación. La columna coincide siempre con lo que pasa al publicar.

**Prueba independiente**: con los sorteos de `crear_escenario_listado`, la columna muestra:

- "Con errores bloqueantes" para el Observado y para el que no tiene fuente;
- "Requiere publicación individual" para el que perdería un dato publicado;
- "Con advertencias" para el de los números repetidos;
- "Listo para publicar" para el listo;
- "Sin pendientes" para el publicado.

Filtrar por "Con errores bloqueantes" deja solo los dos primeros. Al intentar publicar, el bloqueado no se publica y el listo se publica sin confirmar advertencias. Quickstart § 9.

### Pruebas de la historia 7 ⚠️

- [X] T158 [P] [US7] Prueba de integración en `tests/integration/test_004_revision_listado.py` ([004] AC-7.1 a AC-7.7, FR-033, SC-013).
  - Los seis casos de la prueba independiente, con el texto y "{situacion}: {n} bloques", o `revision.un_bloque` para un solo bloque.
  - Un sorteo con bloques bloqueados y listos → "Con errores bloqueantes".
  - "En revisión" sin corrección → "Sin pendientes".
  - El panel del sorteo muestra la misma situación, y en cada bloque afectado el mismo texto que impide o condiciona su publicación (AC-7.5).
  - Resolver la observación o publicar → la columna cambia en la consulta siguiente (AC-7.7).
  - **Coincidencia (SC-013)**: por cada bloque de cada caso, `servicios.publicar`:
    - rechaza los contados como `CON_ERRORES`;
    - acepta los `LISTO` con `advertencias_confirmadas=False` y `cotejo_confirmado=True`;
    - exige confirmar en los `CON_ADVERTENCIAS` (salvo los que solo tienen "Sin corroborar", R-23);
    - pide confirmar la pérdida de dato en los `PUBLICACION_INDIVIDUAL`.
- [X] T159 [P] [US7] Prueba de rendimiento en `tests/integration/test_004_rendimiento_listado.py` ([004] NFR-009, R-22). En dos escenarios: `crear_escenario_listado(1000, con_pendientes=300)` y **`crear_escenario_listado(1000, con_pendientes=1000)`** (peor caso y caso habitual: cinco archivos anuales cargados sin publicar, hallazgo H1). En los dos, cada página del listado (HTML y API), sin filtros, con "Año" y con "Revisión", termina en ≤ 2 s. La cantidad de consultas no crece con la cantidad de sorteos (`django_assert_max_num_queries`). Marcarla para repetirse contra PostgreSQL 16 en el CI. Si el peor caso no cumple, **no cambiar la meta ni el diseño sin consultar al responsable** (R-22).
- [ ] T160 [P] [US7] Prueba del marcado de `InsigniaRevision` de Django en `tests/unit/test_insignia_revision.py` y prueba Vitest en `frontend/src/components/insignia-revision.test.tsx` ([contracts/componentes.md](contracts/componentes.md) § 4.1):
  - el texto completo es el nombre accesible y el icono lleva `aria-hidden`;
  - cada situación usa su variante `revision-*`;
  - nunca se distingue solo por color.
  - **Estado (26/11/2026)**: Parte de Django hecha y en verde (`tests/unit/test_componentes_listado.py`); la de Vitest, escrita y **sin correr** (Vitest no arranca en este entorno).
- [X] T161 [P] [US7] Ampliar `tests/api/test_sorteos_listado_api.py` y `tests/api/test_admin_sorteos_api.py`:
  - `SorteoListadoDTO.revision` (`situacion`, `texto`, `bloques`, `clase`, `icono`);
  - `PanelSorteo.revision`, agregado compatible ([contracts/api.md](contracts/api.md) § 5.1 y § 5.2).

### Implementación de la historia 7

- [X] T162 [P] [US7] Agregar a `ui/variantes.json` las variantes de insignia `revision-error`, `revision-individual`, `revision-advertencia`, `revision-listo` y `revision-sin-pendientes`, con tokens semánticos existentes de `ui/tokens.css` (nada nuevo fuera de Figma) y un icono de la lista de [003] componentes.md § 2 para cada situación. Regenerar con `npm run css`.
- [X] T163 [P] [US7] Crear `templates/ui/_insignia_revision.html` sobre `_insignia_estado.html`, con el icono, el texto de la situación y ": {n} bloques" cuando corresponde, y la etiqueta o el filtro que lo arma desde `RevisionSorteo`, en `quini6/templatetags/ui.py`. Hace pasar su parte de T160; depende de T162.
- [X] T164 [US7] Agregar la columna "Revisión" (`listado.col_revision`) a `templates/resultados/admin/listado.html` con `_insignia_revision.html`, usando la `RevisionSorteo` que ya devuelve `listado_admin`. Agregar la situación del sorteo al encabezado de `templates/resultados/admin/panel.html`, desde `resultados/views_admin.py`, con `revision_de_sorteos` de un solo sorteo. Hace pasar T158; depende de T150, T163.
- [X] T165 [US7] Ejecutar T159. Si no cumple 2 s, agregar el índice `(estado)` en `VersionNumeros` y `VersionPremios` con `resultados/migrations/0005_indice_estado_version.py` (R-22) y volver a medir. Si cumple, no agregar nada y dejarlo anotado en la tarea.
  - **Estado (26/11/2026)**: Medido: con 1.000 sorteos y todo pendiente, cada página queda por debajo de 2 s en SQLite; **no hizo falta el índice**.
- [X] T166 [US7] Agregar a `resultados/api_admin.py` el esquema `RevisionSorteoDTO` (`situacion`, `texto`, `bloques`, `clase` y `icono`), en `SorteoListadoDTO.revision` y `PanelSorteo.revision`. Después, `exportar_contratos` y `npm run api:tipos -w frontend`. Hace pasar T161.
- [X] T167 [P] [US7] Crear `frontend/src/components/insignia-revision.tsx` (mismo marcado que T163, sobre `status-badge.tsx`, con variantes `cva` desde `ui/variantes.json`) y `frontend/src/components/insignia-revision.stories.tsx` con las cinco situaciones. Hace pasar su parte de T160; depende de T162.
- [X] T168 [US7] Agregar la columna "Revisión" a `frontend/src/app/administracion/concursos/page.tsx` y la situación del sorteo a `frontend/src/app/administracion/concursos/[numero]/page.tsx`, con `InsigniaRevision`. Depende de T155, T166, T167.
- [ ] T169 [US7] Crear `e2e/recorridos/004-hu07-revision.spec.ts` (quickstart § 9.1 a § 9.4):
  - los cinco valores con su texto en los sorteos de `e2e/apoyo/datos.ts`;
  - el filtro por "Con errores bloqueantes";
  - el mismo texto en el panel;
  - publicar un bloque listo sin confirmar advertencias;
  - la columna actualizada después de resolver una observación.
  - **Estado (26/11/2026)**: Pendiente: guion E2E.

  Con y sin scripts, axe, 360 px, contra Django y contra Next.js. Depende de T164 a T168.

**Punto de control**: US6 y US7 funcionan. El administrador ve de un vistazo qué revisar.

---

## Fase 13: Historia de usuario 8 — Publicar los sorteos filtrados (Prioridad: P1)

**Objetivo**: "Publicar sorteos filtrados" prepara un lote con todos los bloques pendientes de los sorteos que cumplen los filtros, aunque no estén en la página visible. La página de confirmación no publica nada y muestra:

- los conteos;
- lo que queda fuera con su motivo;
- las advertencias.

Confirmar exige el cotejo con la fuente, y la casilla de advertencias es opcional. Después, el trabajador `procesar_cargas` publica bloque por bloque con [001] RN-17 completo. Mientras tanto se ven el avance y el aviso del lote en curso; al terminar, el resumen.

**Prueba independiente**: con 105 sorteos de 2024 en Borrador (3 Observados, 2 con advertencias), el administrador:

1. filtra por 2024 y elige "Publicar sorteos filtrados";
2. ve los 3 que quedan fuera con su motivo y las advertencias de los otros 2;
3. marca el cotejo y las advertencias, y publica.

Al terminar `procesar_cargas`, el visitante ve los 102 sorteos en resultados y estadísticas, y los 3 Observados siguen "Pendiente de validación". Quickstart § 10.

### Pruebas de la historia 8 ⚠️

- [X] T170 [P] [US8] Prueba de integración de la preparación y la confirmación en `tests/integration/test_004_lote.py` ([004] AC-8.1 a AC-8.4, AC-8.8, AC-8.9, AC-8.12, FR-034, FR-035, RN-23, NFR-010).
  - **Preparar**:
    - el botón es un formulario `POST` con los filtros vigentes como campos ocultos, también sin filtros;
    - `POST /administracion/concursos/publicaciones/` → 303 a `…/publicaciones/{id}/`;
    - un volcado de las tablas de `resultados` (sin contar `PublicacionLote` ni `BloqueLote`) es idéntico antes y después de preparar.
  - **Alcance**: el lote incluye los bloques pendientes de **todos** los sorteos filtrados, no solo los de la primera página.
  - **Quedan fuera**, agrupados por sorteo y con su motivo:
    - `lote.fuera_observado`;
    - `lote.fuera_bloqueante` (por ejemplo, sin fuente);
    - `lote.fuera_perdida`.
  - **Advertencias**: los bloques con advertencias de RN-22 o "Sin corroborar" quedan listados con todas sus advertencias.
  - **Conteos**: sorteos, bloques, correcciones (`es_correccion`), con advertencias y fuera, y la tabla "Modalidad · Números · Premios" con la cantidad de bloques que se publican por modalidad, en el orden de [001] (AC-8.2, hallazgo U2).
  - **Sin filtros** → `Callout` `lote.sin_filtros` con la cantidad de sorteos.
  - **Nada para publicar** → `lote.ninguno`, sin botón (AC-8.8).
  - **Confirmar**:
    - sin cotejo → 200 con el mismo texto que la publicación individual junto a la casilla, y nada cambia;
    - sin "Confirmo las advertencias listadas", los `CON_ADVERTENCIAS` pasan a `FUERA` "Advertencias sin confirmar" y la página lo anticipa con `lote.sin_confirmar_ayuda`;
    - con las dos casillas → `EN_CURSO` y 303;
    - reenviar con la misma `clave_idempotencia` o confirmar un lote `EN_CURSO` o `TERMINADA` → 303 a la misma página, sin cambios.
  - **Vencimiento y sesión**:
    - con el reloj adelantado 60 minutos, el lote `PREPARADA` se elimina;
    - `GET` → 404 y confirmar → 303 al listado con `lote.vencido`;
    - otra sesión de la misma cuenta → 404.
  - **Filtros inválidos** al preparar → 303 al listado con esos filtros y sus errores.
  - **Sin scripts**: todo funciona con formularios comunes.
- [X] T171 [P] [US8] Prueba de integración del procesamiento en `tests/integration/test_004_lote_trabajador.py` ([004] AC-8.5 a AC-8.7, AC-8.10, AC-8.11, FR-036, FR-037, RN-23 d y e, R-24, P-05).
  - `call_command("procesar_cargas", "--una-vez")` publica los bloques `PENDIENTE` del lote `EN_CURSO` más antiguo, **uno por transacción**, en el orden de data-model § 6.2.
  - Quedan `FUERA` con su motivo:
    - una versión editada, observada, publicada o reemplazada después de preparar → `lote.fuera_cambio`;
    - un bloqueante nuevo al publicar;
    - una advertencia `PERDIDA_DATO` aparecida al publicar.
  - Si la cuenta pierde el permiso a mitad del lote, el resto queda `FUERA` con `carga.motivo_sin_permiso` y lo ya publicado queda publicado.
  - Un fallo inyectado a mitad del lote no deja el bloque a medias, y la vuelta siguiente sigue desde el primer `PENDIENTE`.
  - A lo sumo 200 bloques por vuelta, alternando con los archivos pendientes de una carga.
  - Al terminar, `TERMINADA` con `finalizada_en` y la línea `Publicación {id}: {publicados} publicados, {fuera} fuera`.
  - Cada bloque publicado genera el mismo `RegistroCambio` que la publicación individual, con `origen["publicacion_lote"] = id` (y las claves de archivo de T110 si la versión tiene origen). El historial muestra "Publicación de sorteos filtrados".
  - En la siguiente consulta, el visitante ve los sorteos publicados en resultados, premios, estadísticas y comparación de jugadas, las correcciones con "Corregido el dd/mm/aaaa" y Premio Extra solo con sus tres extracciones publicadas ([001] RN-20).
  - El listado muestra el `Callout` `lote.en_curso` con el correo, el avance y "Ver el avance" a cualquier administrador mientras el lote está `EN_CURSO`.
  - La página del lote `TERMINADA` muestra "Publicados" y "Quedaron fuera" con sus motivos y "Volver a sorteos" con los filtros. Quien inició el lote ve **una sola vez** el aviso `lote.terminado` con el enlace al resumen: la primera vez que abre el listado o la página del lote después de `TERMINADA`, también desde otra sesión. Después, `aviso_mostrado` queda en verdadero y el aviso no se repite. Otro administrador nunca lo ve.
  - `procesar_cargas` elimina los lotes `PREPARADA` vencidos en cada vuelta.
- [X] T172 [P] [US8] Prueba de rendimiento en `tests/integration/test_004_rendimiento_lote.py` ([004] NFR-009): preparar un lote de 500 sorteos de `crear_escenario_listado` y mostrar su confirmación termina en ≤ 15 s. Marcarla para repetirse con PostgreSQL 16 en el CI.
- [ ] T173 [P] [US8] Prueba de concurrencia en `tests/integration/test_004_concurrencia_lote.py`, solo con PostgreSQL 16 en el CI ([004] RN-23 d, AC-8.7): mientras el trabajador procesa un lote, otro hilo edita un bloque pendiente del lote. El bloque termina publicado con la versión vista o `FUERA` "Cambió después de la confirmación", nunca publicado con valores que no se vieron.
  - **Estado (26/11/2026)**: Pendiente: prueba de concurrencia solo para PostgreSQL 16 (CI).
- [X] T174 [P] [US8] Pruebas de API en `tests/api/test_lote_api.py` ([contracts/api.md](contracts/api.md) § 5.1 a § 5.3):
  - `POST /api/v1/admin/sorteos/publicaciones/` → `201` `PublicacionLoteDTO` `PREPARADA`, o `422` por campo;
  - `GET …/publicaciones/{id}/?pagina=`, con `fuera` paginado de a 50 sorteos;
  - `POST …/{id}/confirmar/` → `202`; repetir → `200` con el mismo DTO; `422` campo `cotejo`; `422` `lote.ninguno`;
  - `404` `lote.vencido` para un lote vencido o de otra sesión;
  - `ListadoSorteosAdminDTO.lote_en_curso`;
  - 401, 403, CSRF, `no-store` e `Idempotency-Key`.

  Agregar sus filas a `tests/api/test_matriz_acceso_api.py`, y las de las rutas HTML de publicaciones a `tests/integration/test_matriz_acceso.py`.
- [ ] T175 [P] [US8] Prueba del marcado de `ResumenLote` de Django en `tests/unit/test_resumen_lote.py` y prueba Vitest en `frontend/src/components/resumen-lote.test.tsx` ([contracts/componentes.md](contracts/componentes.md) § 4.1): `<dl>` de conteos, tabla "Modalidad · Números · Premios" con `<caption>`, `<h3>` "Sorteo N.º {n}" por sorteo, `<ul>` de bloques con sus motivos, sección "Advertencias" y, en `TERMINADA`, "Publicados" y "Quedaron fuera".
  - **Estado (26/11/2026)**: Parte de Django cubierta por `test_004_lote.py`; la de Vitest (`resumen-lote.test.tsx`), escrita y **sin correr**.

### Implementación de la historia 8

- [X] T176 [US8] En `resultados/servicios.py`, agregar a `publicar(...)` el parámetro `origen_lote=None`. Si viene, agrega `{"publicacion_lote": lote.id}` al `RegistroCambio.origen`, combinado con las claves de archivo de T110. Las reglas de publicación no cambian. En `resultados/templatetags/cambios.py` y `templates/resultados/admin/historial.html`, mostrar `historial.publicacion_lote` en las publicaciones con esa clave (AC-8.11). Agregar el mismo texto a `CambioRegistrado` en `resultados/api_admin.py`.
- [X] T177 [US8] Agregar a `resultados/servicios.py` ([004] R-24, data-model § 6 y § 8) las siguientes funciones:
  - `preparar_lote(autor, clave_sesion, filtros)`:
    - toma todos los sorteos que cumplen los filtros, con la misma consulta que `listado_admin` pero sin paginar;
    - evalúa sus versiones pendientes con `evaluar_versiones` (T140);
    - crea el `PublicacionLote` `PREPARADA` (`vence_en`, `sesion` = SHA-256 de la clave de sesión, `filtros` = `a_parametros()`);
    - crea un `BloqueLote` por versión pendiente con:
      - `estado_visto` y `actualizada_en_vista`;
      - `clase` (`FUERA` para `CON_ERRORES` y `PUBLICACION_INDIVIDUAL`, `CON_ADVERTENCIAS` y `PUBLICAR`);
      - `motivos` con los textos `lote.fuera_*`, `advertencias` y `es_correccion`;
      - `resultado` `FUERA` para los excluidos;
    - **no escribe** en las tablas de [001];
    - devuelve el lote o el error como valor.
  - `descartar_lotes_vencidos(ahora)`.

  Depende de T142, T147.
- [X] T178 [US8] Agregar a `resultados/servicios.py` las siguientes funciones:
  - `confirmar_lote(usuario, lote, cotejo, advertencias)`:
    - transición idempotente `PREPARADA → EN_CURSO`: `cotejo_confirmado`, `advertencias_confirmadas`, `confirmada_en` y `sesion` vacío;
    - sin `advertencias`, los `CON_ADVERTENCIAS` pasan a `FUERA` con `lote.fuera_sin_confirmar`;
    - errores como valores: falta el cotejo (el mismo código y texto que la publicación individual de [001] RN-17 e), `lote.ninguno` y `lote.vencido`;
    - `EN_CURSO` o `TERMINADA` → sin cambios.
  - `procesar_bloques_lote(lote, maximo=200)`: por cada `BloqueLote` `PENDIENTE`, en una `transaction.atomic()`:
    1. `_bloquear_mc`;
    2. vuelve a leer la cuenta con `select_for_update` y, si ya no es administradora, deja el resto `FUERA` con `carga.motivo_sin_permiso` y termina;
    3. compara `estado` y `actualizada_en` con la instantánea; si cambió, `FUERA` con `lote.fuera_cambio`;
    4. llama a `publicar(autor, version, advertencias_confirmadas, cotejo_confirmado, origen_lote=lote)`; un error o una advertencia `PERDIDA_DATO` → `FUERA` con su texto.

    Guarda `resultado`, `motivo_resultado` y `procesado_en`. Al terminar el último bloque, el lote pasa a `TERMINADA` con `finalizada_en`.

  Depende de T176, T177.
- [X] T179 [US8] Ampliar `cargas/management/commands/procesar_cargas.py` según [contracts/comandos.md](contracts/comandos.md) § Ampliación (**P-05**). En cada vuelta, además de las cargas:
  - `descartar_lotes_vencidos`;
  - `procesar_bloques_lote` del lote `EN_CURSO` más antiguo por `confirmada_en`, hasta 200 bloques;
  - la línea `Publicación {id}: {publicados} publicados, {fuera} fuera` al terminar cada lote.

  Sigue siendo una sola instancia y `--una-vez` procesa todo lo pendiente. Hace pasar T171; depende de T178.
- [X] T180 [US8] Agregar a `resultados/consultas.py`:
  - `lote_en_curso()`: el lote `EN_CURSO` más antiguo con su autor y su avance;
  - `detalle_lote(lote, pagina)`: conteos (incluido `por_modalidad`: bloques `PUBLICAR` y `CON_ADVERTENCIAS` agrupados por `modalidad` y `bloque`, con una sola consulta), lo que queda fuera agrupado por sorteo y paginado de a 50 sorteos, las advertencias agrupadas por sorteo y bloque, el avance y el resultado;
  - `lote_de_sesion(id, clave_sesion)`: 404 si está vencido o es de otra sesión mientras está `PREPARADA`.
- [X] T181 [P] [US8] Crear `templates/ui/_resumen_lote.html` según [contracts/componentes.md](contracts/componentes.md) § 4.1 (`ResumenLote`):
  - `<dl>` con los conteos `lote.conteo_*`;
  - la tabla `lote.por_modalidad` (`<caption>`, columnas `lote.col_modalidad`, `lote.col_numeros` y `lote.col_premios`), apilada en tarjetas a 360 px;
  - `Callout` de advertencia `lote.sin_filtros` cuando no hay filtros;
  - "Quedan fuera" (`<h3>` por sorteo y `<ul>` de bloques con sus motivos, paginada);
  - "Advertencias";
  - en `TERMINADA`, "Publicados" y "Quedaron fuera".

  Hace pasar su parte de T175.
- [X] T182 [US8] Agregar a `resultados/views_admin.py` y `resultados/urls_admin.py` las rutas de [contracts/rutas.md](contracts/rutas.md) § 5, con `administrador_requerido`, `no_store`, `@reanudable` y `@con_idempotencia` en las mutaciones, y 303 con aviso:
  - `POST /administracion/concursos/publicaciones/`;
  - `GET /administracion/concursos/publicaciones/{id}/` con tres estados;
  - `POST /administracion/concursos/publicaciones/{id}/confirmar/`.
  - **Estado (26/11/2026)**: El aviso de lote terminado se muestra como `Callout` en el listado (enlace al resumen), no como aviso de sesión: los avisos de [003] son solo texto. Los servicios del lote están en `resultados/lotes.py` (no en `servicios.py`), y `cargas` los usa por `resultados.servicios`.

  Crear `templates/resultados/admin/publicacion_lote.html` (`RutaNavegacion` Administración › Administrar sorteos › Publicar sorteos filtrados):
  - **`PREPARADA`**:
    - `Callout` `lote.nada_publicado` y el resumen de filtros;
    - `_resumen_lote.html`;
    - las casillas `lote.confirmo_cotejo` y `lote.confirmo_advertencias` (esta solo si hay advertencias), con `lote.sin_confirmar_ayuda`;
    - el botón `lote.publicar_n` / "Publicando…";
    - "Cancelar" al listado con los filtros.
  - **`EN_CURSO`**: `templates/resultados/admin/_avance_lote.html`, con `ProgressPanel` `lote.avance`, `hx-get` cada 3 s y `role="status"`, como `templates/cargas/_avance.html`.
  - **`TERMINADA`**: el resumen y "Volver a sorteos" con los filtros.

  En `templates/resultados/admin/listado.html`, agregar:
  - el `Callout` `lote.en_curso` con "Ver el avance";
  - el formulario `POST` "Publicar sorteos filtrados" / "Preparando…", con los filtros como campos ocultos (`{% accion_formulario %}` y `clave_idempotencia`).

  En la vista del listado y en la de la página del lote, si existe un lote `TERMINADA` de `request.user` con `aviso_mostrado` falso, agregar el aviso de sesión `lote.terminado` con el enlace al resumen y marcar `aviso_mostrado` (con `update` condicional, para que dos solicitudes simultáneas no lo muestren dos veces).

  Hace pasar T170 y la parte del aviso de T171; depende de T177 a T181.
- [X] T183 [US8] Agregar a `resultados/api_admin.py` las operaciones de [contracts/api.md](contracts/api.md) § 5.1, **declaradas antes** de `/admin/sorteos/{numero}/`:
  - `POST /admin/sorteos/publicaciones/` ⟳;
  - `GET /admin/sorteos/publicaciones/{id}/`;
  - `POST /admin/sorteos/publicaciones/{id}/confirmar/` ⟳.

  Llevan los esquemas `PublicacionLoteDTO`, `SorteoFueraDTO`, `AdvertenciaLoteDTO` y `LoteEnCursoDTO`, y `lote_en_curso` en `ListadoSorteosAdminDTO`. Usan `@nivel("A")` y avisos de sesión como la vista HTML, incluido el aviso `lote.terminado` de una sola vez (misma función que T182) en `GET /admin/sorteos/listado/` y en `GET …/publicaciones/{id}/`. `conteos.por_modalidad` según api.md § 5.2. Después, `exportar_contratos` y `npm run api:tipos -w frontend`. Hace pasar T174; depende de T177, T178, T180.
- [X] T184 [P] [US8] Crear `frontend/src/components/resumen-lote.tsx` (componente de servidor, mismo marcado que T181, sobre `callout.tsx`) y `frontend/src/components/resumen-lote.stories.tsx`. Hace pasar su parte de T175.
- [X] T185 [US8] En Next.js:
  - agregar a `frontend/src/app/administracion/concursos/acciones.ts` las Server Actions `prepararLote` y `confirmarLote`, con `Idempotency-Key`, `422` junto al campo, `404` `lote.vencido` como aviso y el manejo de sesión vencida de [003] (`lib/reanudar.ts`);
  - crear `frontend/src/app/administracion/concursos/publicaciones/[id]/page.tsx` con el mismo contenido que T182 en sus tres estados;
  - crear `frontend/src/app/administracion/concursos/publicaciones/[id]/_componentes/refresco-lote.tsx`: sondeo de 3 s con TanStack Query reutilizando `proveedor-consultas.tsx`, solo `EN_CURSO` y cargado bajo demanda;
  - crear `frontend/src/app/administracion/concursos/publicaciones/[id]/avisar/route.ts` con redirección relativa;
  - agregar a `frontend/src/app/administracion/concursos/page.tsx` el `Callout` del lote en curso y el formulario "Publicar sorteos filtrados". El aviso de lote terminado llega como los demás avisos de sesión de [003] (lo agrega la API en T183).
  - **Estado (26/11/2026)**: Las Server Actions están en `acciones-ampliacion.ts`.

  Depende de T183, T184.
- [ ] T186 [US8] Crear `e2e/recorridos/004-hu08-publicar-lote.spec.ts` (quickstart § 10.1 a § 10.12):
  - filtrar y preparar; el visitante todavía no ve cambios;
  - el cotejo obligatorio y las advertencias sin confirmar;
  - confirmar y llamar a `procesarCargas()`; el aviso del lote en curso y el resumen;
  - reenviar sin publicar dos veces;
  - el visitante ve lo publicado y los Observados siguen "Pendiente de validación";
  - "Cambió después de la confirmación";
  - sin filtros, el aviso destacado;
  - nada para publicar, sin botón;
  - el historial con "Publicación de sorteos filtrados".
  - **Estado (26/11/2026)**: Pendiente: guion E2E.

  Con y sin scripts, axe, 360 px, contra Django y contra Next.js. Depende de T182 a T185.

**Punto de control**: las tres historias P1 de la ampliación funcionan. Un año entero se publica en 6 acciones o menos (SC-011).

---

## Fase 14: Historia de usuario 9 — Eliminar un sorteo (Prioridad: P2)

**Objetivo**: el ⋮ de cada sorteo ofrece "Eliminar sorteo". La página de confirmación informa:

- lo que se elimina;
- la cantidad de jugadas;
- si el sorteo está publicado.

Pide escribir el número cuando corresponde. Al confirmar, se borra todo lo del sorteo en una transacción, sin registro y conservando las cargas. Se rechaza si el sorteo está en uso.

**Prueba independiente**: el administrador elimina un sorteo en Borrador sin jugadas con una confirmación simple. Para eliminar un sorteo publicado con 3 jugadas, debe escribir el número; con otro número no se elimina. Después:

- el visitante no ve el sorteo;
- la cuenta común no ve sus 3 jugadas;
- no queda rastro en el listado, los filtros ni el historial;
- la carga de la que vino conserva su resumen y su archivo.

Quickstart § 11.

**Antes de empezar**: T187 (P-07) ya está resuelta: la Constitución v1.3.0 cubre esta historia.

- [X] T187 [US9] **P-07 resuelta el 26/11/2026**: el responsable aprobó la enmienda, aplicada con `/speckit-constitution` como **Constitución v1.3.0** (`.specify/memory/constitution.md`). Agrega excepciones acotadas en los Principios III, IV y IX para eliminar un sorteo completo con la confirmación reforzada de RN-24 (hallazgos C1 y C2 de `/speckit-analyze`). `plan.md` ya cita la v1.3.0, y su verificación de la Constitución de la ampliación queda aprobada sin desviaciones.

### Pruebas de la historia 9 ⚠️

- [X] T188 [P] [US9] Ampliar las pruebas estructurales de `tests/unit/carga/test_estructura_004.py` ([004] R-25, R-30), con análisis por `ast`:
  - `RegistroCambio.objects.eliminar_de_concurso` y `jugadas.servicios.eliminar_jugadas_de_concurso` se llaman **solo** desde `resultados.servicios.eliminar_concurso`;
  - ningún otro módulo llama a `.delete()` sobre `Concurso`, `ModalidadConcurso`, `VersionNumeros`, `VersionPremios`, `OrigenVersion` ni `BloqueLote`. Las excepciones existentes, como `jugadas.servicios.eliminar_jugada` y la eliminación de extracciones de [002], van en una lista explícita;
  - `eliminar_concurso` no crea filas en ningún modelo.
- [X] T189 [P] [US9] Prueba de integración en `tests/integration/test_004_eliminar.py` ([004] AC-9.1 a AC-9.9, FR-038 a FR-040, RN-24 a RN-26, SC-014).
  - **Menú**: el ⋮ del listado tiene "Eliminar sorteo" → `GET /administracion/concursos/{n}/eliminar/?volver=…`.
  - **Confirmación**:
    - número, fecha, estado e `InsigniaRevision`;
    - lo que se elimina, y `eliminar.jugadas` con la cantidad o `eliminar.sin_jugadas`;
    - ningún correo ni dato de las cuentas;
    - `eliminar.irreversible`.
  - **Borrador sin jugadas**: sin campo de número; `POST` → 303 a `volver` con `eliminar.hecho`.
  - **Publicado, en revisión o con jugadas**:
    - `eliminar.publicado` (si corresponde) y el campo `eliminar.escribir_numero`;
    - otro número → 200 con `eliminar.numero_no_coincide` y nada eliminado.
  - **Sin rastro (AC-9.6)**: un volcado de todas las tablas de `resultados` y `jugadas` muestra que no queda ninguna fila del sorteo: versiones, categorías, `OrigenVersion`, `RegistroCambio`, `ModalidadConcurso`, `BloqueLote` y jugadas. No se creó ninguna fila nueva en ninguna tabla.
  - **Cargas (RN-24)**: `Carga` y `ArchivoCargado` del sorteo quedan byte a byte iguales, y su resumen sigue mostrando "Sorteo {n}: creado".
  - **Público (AC-9.5)**:
    - en la consulta siguiente, el sorteo no figura en resultados, premios, estadísticas, gráfico ni "Mis jugadas";
    - su dirección pública responde 404 como un sorteo inexistente;
    - editar una jugada de ese sorteo → 404 idéntico.
  - **En uso (AC-9.7)**: una carga `EN_CURSO` con un archivo pendiente que incluye el número, o un lote `EN_CURSO` con bloques pendientes del sorteo → 303 a la confirmación con `eliminar.en_uso` y nada eliminado. Un lote `PREPARADA` pierde sus bloques del sorteo.
  - **Inexistente (AC-9.9)** → 404 con `eliminar.no_existe`.
  - **Mismo número (AC-9.8)**: crear a mano o cargar el mismo número después → sorteo nuevo sin historial.
  - **Después de eliminar (caso límite "otra pestaña")**: cada ruta GET y POST de `/administracion/concursos/{n}/…` (panel, modificar, historial, números, premios, publicar y las acciones de bloque) responde 404 con `eliminar.no_existe` y el enlace "Volver a sorteos" (T195).
  - `RegistroCambio.objects.delete()` y `update()` siguen rechazados.
  - Agregar las filas de `/administracion/concursos/{n}/eliminar/` a `tests/integration/test_matriz_acceso.py`.
- [ ] T190 [P] [US9] Prueba de concurrencia en `tests/integration/test_004_concurrencia_eliminar.py`, solo con PostgreSQL 16 en el CI ([004] AC-9.9, R-30):
  - dos eliminaciones simultáneas del mismo sorteo → una termina bien y la otra recibe `eliminar.no_existe`;
  - una eliminación contra una publicación individual o un bloque de lote del mismo sorteo → una sola tiene efecto y no quedan datos a medio eliminar.
  - **Estado (26/11/2026)**: Pendiente: prueba de concurrencia solo para PostgreSQL 16 (CI).
- [X] T191 [P] [US9] Pruebas de API en `tests/api/test_eliminar_api.py` ([contracts/api.md](contracts/api.md) § 5):
  - `GET /api/v1/admin/sorteos/{numero}/eliminar/` devuelve `EliminacionSorteoDTO` (`publicado`, `versiones`, `jugadas`, `requiere_numero`, `en_uso`), o `404`;
  - `POST` ⟳ → `200` `{numero, jugadas}`; `422` campo `numero_confirmado`; `409` `eliminar.en_uso`; `404` `eliminar.no_existe`;
  - `SorteoListadoDTO.acciones` incluye `"eliminar"`;
  - 401, 403, CSRF, `no-store` e `Idempotency-Key`.

  Agregar sus filas a `tests/api/test_matriz_acceso_api.py`.

### Implementación de la historia 9

- [X] T192 [US9] Agregar a `RegistroCambioQuerySet` de `resultados/models.py` el método `eliminar_de_concurso(concurso)` ([004] R-25, data-model § 7), con una docstring que cite RN-25 y la prueba estructural. Usa `models.QuerySet.delete` sobre `self.filter(concurso=concurso)`; `delete()` y `update()` siguen prohibidos. Agregar a `jugadas/servicios.py` la función `eliminar_jugadas_de_concurso(concurso) -> int`, sin la regla de [001] RN-08 (RN-26 a), con su docstring.
- [X] T193 [US9] Agregar `eliminar_concurso(autor, concurso, numero_confirmado) -> ErrorResultados | ResumenEliminacion` a `resultados/servicios.py` ([004] R-25), en una `transaction.atomic()`:
  1. `select_for_update` sobre el `Concurso` y sus `ModalidadConcurso`; si ya no existe, `eliminar.no_existe`;
  2. si está en uso, `eliminar.en_uso`: se consulta con la función nueva `cargas.consultas.numeros_en_cargas_en_curso()` (números de los archivos `PENDIENTE` de cargas `EN_CURSO`, desde su `revision`) y con los `BloqueLote` `PENDIENTE` de lotes `EN_CURSO`;
  3. si el sorteo tiene un bloque publicado o en revisión, o jugadas, exige `numero_confirmado == concurso.numero`; si no, `eliminar.numero_no_coincide`;
  4. borra, en este orden: jugadas, `BloqueLote`, `OrigenVersion`, versiones (las categorías en cascada), `RegistroCambio.objects.eliminar_de_concurso`, `ModalidadConcurso` y `Concurso`.

  Devuelve `ResumenEliminacion(numero, jugadas, publicado)`, que no se guarda. Agregar a `resultados/consultas.py` la función `datos_eliminacion(concurso)` (versiones, jugadas con `count()`, publicado, `requiere_numero`, `en_uso` y revisión). Hace pasar T188 a T190; depende de T142, T192.
- [X] T194 [US9] Agregar a `resultados/views_admin.py` y `resultados/urls_admin.py` las rutas `GET` y `POST /administracion/concursos/{numero}/eliminar/` de [contracts/rutas.md](contracts/rutas.md) § 5. Llevan `administrador_requerido`, `no_store`, `@reanudable` y `@con_idempotencia`, y `volver` con `ruta_volver`. Después de eliminar → 303 a `volver` con `eliminar.hecho`; si la página ya no existe, `paginar` muestra la última.

  Crear `templates/resultados/admin/eliminar.html` (`RutaNavegacion` Administración › Administrar sorteos › Eliminar sorteo N.º {n}), como `templates/extracciones/eliminar.html`:
  - `<h1>` `eliminar.titulo`;
  - fecha, estado e `_insignia_revision.html`;
  - la lista `eliminar.se_elimina`;
  - `Callout` de peligro `eliminar.irreversible` y `eliminar.publicado`;
  - el campo del número si corresponde;
  - el botón de peligro "Eliminar sorteo" / "Eliminando…" y "Cancelar" → `volver`.

  Agregar "Eliminar sorteo" al ⋮ de `templates/resultados/admin/listado.html`, con `volver`. Hace pasar T189; depende de T193.
- [X] T195 [US9] Sorteo inexistente en Administración (caso límite "Eliminar el sorteo que se está mirando en otra pestaña", AC-9.9; hallazgo G1 de `/speckit-analyze`).
  - **Django**: en `resultados/views_admin.py`, todas las vistas GET y POST de `/administracion/concursos/{n}/…` responden 404 con la plantilla nueva `templates/resultados/admin/no_existe.html`, en lugar del 404 genérico. Las vistas son: `panel`, `modificar`, `historial`, `numeros`, `premios`, `publicar`, `observar`, `resolver`, `revision`, `quitar_revision`, `corregir` y la eliminación de T194. La plantilla lleva `RutaNavegacion`, el texto `eliminar.no_existe` ("El sorteo ya no existe.") y el `BackLink` "Volver a sorteos" con `volver` validado por `ruta_volver`.
  - **Mismo texto para todos**: como no queda registro (RN-25), no se puede distinguir un sorteo eliminado de uno que nunca existió, así que se usa el mismo texto para los dos.
  - **API**: no cambia; sigue respondiendo `404`.
  - **Next.js**: `frontend/src/app/administracion/concursos/[numero]/not-found.tsx` con el mismo contenido, mostrado cuando la API responde 404.

  Hace pasar la parte "después de eliminar" de T189; depende de T193, T194.
- [X] T196 [US9] Agregar a `resultados/api_admin.py` las operaciones `GET` y `POST` ⟳ `/admin/sorteos/{numero}/eliminar/`, con `EliminacionSorteoDTO`, `@nivel("A")` y los errores de T191, y `"eliminar"` en `SorteoListadoDTO.acciones`. Después, `exportar_contratos` y `npm run api:tipos -w frontend`. Hace pasar T191; depende de T193.
- [X] T197 [US9] En Next.js:
  - agregar la Server Action `eliminarSorteo` a `frontend/src/app/administracion/concursos/acciones.ts`, con `Idempotency-Key`, `422` junto al campo, `409` como aviso en la misma página y destino `volver` validado con `lib/volver.ts`;
  - crear `frontend/src/app/administracion/concursos/[numero]/eliminar/page.tsx`, con el mismo contenido que T194;
  - agregar "Eliminar sorteo" al ⋮ de `frontend/src/app/administracion/concursos/page.tsx`.

  Depende de T196.
- [ ] T198 [US9] Crear `e2e/recorridos/004-hu09-eliminar.spec.ts` (quickstart § 11.1 a § 11.8):
  - eliminar un Borrador sin jugadas;
  - eliminar un publicado con 3 jugadas, con el número equivocado y después con el correcto;
  - comprobar como visitante y como `comun@ejemplo.com` que el sorteo y las jugadas desaparecieron;
  - no queda rastro en el listado ni en los filtros, y la carga se conserva;
  - "en uso" durante una publicación en lote;
  - volver a cargar el mismo número.
  - **Estado (26/11/2026)**: Pendiente: guion E2E.

  Con y sin scripts, axe, 360 px, contra Django y contra Next.js. Depende de T194 a T197.

**Punto de control**: las cuatro historias de la ampliación funcionan de forma independiente en las dos interfaces.

---

## Fase 15: Verificación y cierre de la ampliación

**Propósito**: verificación completa, presupuesto de JavaScript, paridad de motores, recorrido manual y memoria técnica.

- [ ] T199 Correr `npm run e2e` completo:
  - los guiones `004-hu06` a `004-hu09`, más `004-hu01` a `004-hu05` y los de [003], para comprobar que no se rompieron;
  - contra Django y detrás de Caddy contra Next.js, con `E2E_RUTAS_NEXT` incluida la pantalla 6, con y sin scripts;
  - axe sin críticos ni graves y sin desplazamiento horizontal a 360 px (SC-009).
  - **Estado (26/11/2026)**: Pendiente (necesita los servidores y Caddy).

  Verificar `X-Interfaz: next` en las rutas nuevas bajo `/administracion/concursos/*`, sin cambios en `infra/Caddyfile` ni en `QUINI6_RUTAS_NEXT` (R-27). Corregir lo que falle.
- [ ] T200 Medir con `npm run lhci -- --base <enrutador> --ingreso <Django directo>` las páginas `/administracion/concursos/` (con filtros), `/administracion/concursos/publicaciones/{id}/` y `/administracion/concursos/{n}/eliminar/`: deben quedar en ≤ 200 kB de JavaScript comprimido ([003] R-24). Agregarlas a `lighthouserc.json` si corresponde.
  - **Estado (26/11/2026)**: Pendiente (necesita los servidores, Caddy y Lighthouse).
- [ ] T201 Verificar la paridad de motores: `pytest` contra PostgreSQL 16 (`docker compose up -d db`), incluidas T159, T172, T173 y T190, y contra SQLite.
  - **Estado (26/11/2026)**: Pendiente (PostgreSQL 16): las pruebas de rendimiento T159 y T172 pasan con SQLite.
- [ ] T202 `ruff check .`, `pytest`, `npm run lint -w frontend`, `npm run typecheck -w frontend` y `npm run test -w frontend` en verde.
  - **Estado (26/11/2026)**: `ruff`, `pytest`, `lint` y `typecheck` en verde; `npm run test` (Vitest) no arranca en este entorno, ni siquiera con las pruebas existentes.
- [ ] T203 Hacer el recorrido manual de [quickstart.md](quickstart.md) § 7 a § 12 en las dos interfaces, incluidos SC-010 (encontrar un sorteo entre 500 en ≤ 30 s) y SC-011 (publicar un año en ≤ 6 acciones) con cinco archivos anuales reales y `procesar_cargas` corriendo. Agregar el resultado a `specs/004-administracion-carga-csv/checklists/validacion-quickstart.md`.
  - **Estado (26/11/2026)**: Pendiente: recorrido manual.
- [X] T204 Actualizar `specs/README.md` con el estado de la ampliación de la feature 004.
- [X] T205 **Mantenimiento**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de la ampliación, una línea por decisión, con referencia a la spec ("[004] …"). No incluir entradas por incluir: solo información transversal y relevante para futuras features. Candidatas (plan, Fase 10, paso 7):
  - la situación de revisión se calcula con la misma evaluación por bloque que la publicación (`dominio/revision_sorteo.py`, `evaluar_versiones`) y nunca se guarda;
  - las acciones masivas siguen el patrón preparar (instantánea) → confirmar → trabajador, y publican solo lo que se vio en la confirmación;
  - eliminar un sorteo solo por `resultados.servicios.eliminar_concurso`, la única vía de borrado del registro de cambios y de las jugadas, sin registro (RN-25 y las excepciones de la Constitución v1.3.0);
  - los listados de administración llevan filtros y página en la dirección (`quini6/tablas.py`, 50 por página) y `?volver=` validado con `ruta_volver` / `lib/volver.ts`;
  - `procesar_cargas` también procesa las publicaciones en lote (P-05). Ajustar su comentario en "Arranque y pruebas en local".

---

## Dependencias y orden de ejecución (ampliación)

### Dependencias entre fases

- **Fase 9 (Preparación)**: depende de que las fases 1 a 8 estén integradas y de la aprobación de T128. Ninguna otra tarea de la ampliación empieza antes de T128.
- **Fase 10 (Base)**: depende de la Fase 9 (T129 para los textos y T131 para las fábricas). **Bloquea US6 a US9.**
- **Fases 11 a 14 (historias)**: dependen de la Fase 10.
- **Fase 15 (Cierre)**: depende de las historias que se quieran entregar.

### Dependencias entre historias

- **US6 (P1)**: solo depende de la base. Es el MVP de la ampliación.
- **US7 (P1)**: la columna se agrega sobre el listado de US6 (T164 depende de T150; T168 de T155). Sus pruebas (T158 a T161) y componentes (T162, T163, T167) pueden empezar en paralelo a US6.
- **US8 (P1)**: `preparar_lote` usa la consulta de US6 (T147). La confirmación muestra lo que la base ya evalúa, sin necesitar la columna de US7. Las pruebas y `ResumenLote` (T170 a T175, T181, T184) pueden empezar en paralelo a US6.
- **US9 (P2)**: depende de los modelos del lote (T142, para "en uso") y del ⋮ de US6 (T150, T155). Es independiente de US7 y US8, salvo la insignia de la confirmación (T163, T167), que se puede omitir hasta que exista.

### Dentro de cada historia

- Primero las pruebas, que deben fallar. Después dominio → consultas y servicios → vistas y plantillas → API → Next.js → guion E2E.
- Cada cambio de API va seguido de `exportar_contratos` y `npm run api:tipos -w frontend`, antes de tocar Next.js.
- Las tareas que editan el mismo archivo no van en paralelo:
  - `resultados/servicios.py`: T140, T176, T177, T178, T193;
  - `resultados/consultas.py`: T140, T141, T147, T180, T193;
  - `resultados/views_admin.py`: T150, T151, T164, T182, T194, T195;
  - `templates/resultados/admin/listado.html`: T150, T164, T182, T194;
  - `resultados/api_admin.py`: T152, T166, T176, T183, T196;
  - `frontend/src/app/administracion/concursos/page.tsx`: T155, T168, T185, T197;
  - `frontend/src/app/administracion/concursos/acciones.ts`: T185, T197;
  - `tests/unit/carga/test_estructura_004.py`: T137, T188;
  - `tests/api/test_sorteos_listado_api.py`: T144, T161.

### Oportunidades de paralelismo

- Fase 9: T130 y T131 en paralelo (después de T129).
- Fase 10: las pruebas T133 a T137 en paralelo; T138 y T139 en paralelo; T142 en paralelo con T140 y T141.
- US6: T143 a T146; T149, T153 y T154.
- US7: T158 a T162; T163 y T167.
- US8: T170 a T175; T181 y T184.
- US9: T188 a T191.
- Con varias personas, después de la base: una toma US6 + US7 (listado), otra US8 (lote y trabajador) y otra US9 (eliminación).

## Ejemplo de paralelismo: historia 8

```text
# Pruebas a la vez:
T170 tests/integration/test_004_lote.py
T171 tests/integration/test_004_lote_trabajador.py
T172 tests/integration/test_004_rendimiento_lote.py
T173 tests/integration/test_004_concurrencia_lote.py
T174 tests/api/test_lote_api.py
T175 tests/unit/test_resumen_lote.py + frontend/src/components/resumen-lote.test.tsx

# Componentes a la vez, mientras se escriben los servicios:
T181 templates/ui/_resumen_lote.html
T184 frontend/src/components/resumen-lote.tsx
```

## Estrategia de implementación (ampliación)

### MVP primero (solo US6)

1. Fase 9 (aprobaciones, catálogo y datos) y Fase 10 (base).
2. Fase 11 (US6): páginas y filtros en Django, API y Next.js.
3. **Parar y validar**: quickstart § 8 y `004-hu06-filtros.spec.ts` en las dos interfaces. Con esto ya se resuelve "la lista se hace muy larga".

### Entrega incremental

1. Base → US6: el listado se pagina y se filtra.
2. US7: la columna "Revisión" muestra qué revisar.
3. US8: se publica un año entero en una operación, con el mayor ahorro de trabajo.
4. US9: se eliminan sorteos (P-07 ya resuelta).
5. Fase 15: cierre y `CLAUDE.md`.

Cada historia se valida con su guion E2E y su sección del quickstart antes de pasar a la siguiente, sin romper las anteriores ni los guiones de 004 (HU-01 a HU-05) y de [003].

## Notas (ampliación)

- Ninguna tarea agrega dependencias. El paginado, los componentes, el sondeo y la idempotencia ya existen.
- Las reglas de filtros y de situación de revisión se prueban en `tests/unit/` sin base de datos. La integración solo verifica que vistas, servicios y trabajador las aplican.
- T187 (P-07) quedó resuelta con la Constitución v1.3.0: ninguna historia queda bloqueada por la Constitución.
