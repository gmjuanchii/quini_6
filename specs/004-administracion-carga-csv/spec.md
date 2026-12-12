# Especificación funcional (Feature Specification): Extraer y cargar sorteos desde Administración

**Feature Branch**: `004-administracion-carga-csv`

**Created**: 25/11/2026

**Status**: Borrador (Draft). Preguntas 1 a 11 de la preespecificación y D-01 a D-03 respondidas por el responsable del proyecto (25/11/2026). `/speckit-clarify` (25/11/2026) resolvió 5 preguntas sobre RN-02, RN-03, RN-11, RN-12 y FR-015. El mismo día, el responsable aprobó las reglas restantes (RN-01 a RN-20): no quedan reglas en estado "Propuesta". **Ampliación (26/11/2026)**: HU-06 a HU-09 ("Administrar sorteos" con páginas, filtros, columna de revisión, publicación de los sorteos filtrados y eliminación), con RN-21 a RN-26; las cuatro decisiones de alcance las tomó el responsable el mismo día (Clarifications, sesión 26/11/2026). Pendientes de `/speckit-plan` y `/speckit-tasks` para esta ampliación.

**Input**: Descripción del responsable del proyecto: "Especificación 004 — Extraer y cargar sorteos desde Administración" (`preespecificacion-004-administracion-extraccion-y-carga.md`). Un administrador carga sorteos desde uno o varios archivos CSV generados por la extracción histórica de [002]. Esos valores pueblan las tablas de resultados de las que se alimentan las consultas públicas, los gráficos y la comparación de jugadas. Administración se reorganiza en dos niveles y el permiso de administrador se gestiona desde la pantalla.

**Input de la ampliación (26/11/2026)**: pedido del responsable con el rol Administrador: "Mejoras de experiencia al administrar sorteos". Un administrador carga por lo general un CSV por año (más de 100 sorteos; con 5 archivos, más de 500). Después de la carga, "Administrar sorteos" muestra todos los sorteos en una sola lista, sin páginas ni filtros (por año, número o período de fechas), sin opción para eliminar un sorteo y sin una columna que indique si el sorteo tiene errores bloqueantes. Para publicar hay que entrar a cada sorteo y publicar, por cada modalidad, los números y, en otra sección, los premios. Se pide poder publicar todos los sorteos filtrados, con los errores bloqueantes informados antes de publicar.

**Marco normativo**: [Constitución del proyecto QUINI_6 v1.3.0](../../.specify/memory/constitution.md), citada como "Const. N" (la v1.2.0 incorpora en el Principio VIII la excepción de D-01; la v1.3.0, en los Principios III, IV y IX, las excepciones de la eliminación de sorteos de HU-09). Se apoya en las especificaciones aprobadas [001](../001-quini6-mvp/spec.md), [002](../002-extraccion-historica-csv/spec.md) (con su contrato [csv.md](../002-extraccion-historica-csv/contracts/csv.md)) y [003](../003-modernizacion-ui-ux/spec.md).

**Convención de identificadores**: los IDs de este documento (HU-, AC-, FR-, NFR-, RN-, SC-, D-) son locales a la spec 004. Desde otra spec o desde el código se citan con el prefijo `[004]`, por ejemplo `[004] RN-07`. Las referencias a las specs anteriores llevan su prefijo, por ejemplo `[001] RN-16` o `[002] RN-44`. En la interfaz se usa "sorteo" ([003] D-04); "concurso" aparece solo al citar reglas de [001].

---

## Contexto y alcance

### Objetivo

Que un administrador pueda **cargar sorteos desde archivos CSV** y que sus valores **pueblen la misma información de resultados** que ven los visitantes y los usuarios: resultados por sorteo, premios, estadísticas con su gráfico y comparación de jugadas. Un sorteo cargado desde un archivo se trata exactamente igual que uno cargado a mano: queda en Borrador, el administrador lo revisa y decide si lo publica ([001] RN-16, RN-17), y desde ese momento aparece en las pantallas públicas sin otros pasos, porque las estadísticas y las comparaciones se calculan en cada consulta.

### Situación actual

- El enlace "Administración" del menú lleva directamente al listado de sorteos. Ahí "Cargar sorteo" (botón principal) y "Extracción histórica de sorteos" (enlace pequeño) son caminos separados y sin conexión.
- La extracción de [002] genera un CSV (contrato v3.0) que hoy nadie puede incorporar a la aplicación: el contrato lo anuncia como "contrato de la futura ingesta" ([002] RN-40).
- La carga de sorteos solo admite el ingreso manual de [001].
- El permiso de administrador solo se otorga o se quita por consola ([001] RN-37).
- (Ampliación) "Administrar sorteos" muestra todos los sorteos en una sola lista, sin páginas ni filtros. Con varios archivos anuales cargados supera los 500 sorteos.
- (Ampliación) Publicar un sorteo exige entrar a él y publicar cada bloque por separado (números y premios de cada modalidad, [001] RN-18): un sorteo con cuatro modalidades requiere al menos siete publicaciones, cada una con sus confirmaciones.
- (Ampliación) El listado no indica qué sorteos tienen errores bloqueantes; hay que abrirlos uno por uno para saberlo.
- (Ampliación) No existe forma de eliminar un sorteo, por ejemplo uno cargado con un número equivocado.

### Incluido

- Pantalla de entrada **Administración** con dos opciones: **Administrar sorteos** y **Administrar permisos**.
- **Administrar sorteos**: el listado de sorteos de [001] con los botones **Extraer sorteo** y **Cargar sorteo**, iguales en tamaño, forma y color.
- **Cargar sorteo**: subida de uno o varios archivos CSV (versiones 1.0, 2.0 y 3.0 del contrato), revisión previa sin guardar nada y carga en Borrador. La carga manual de [001] queda como alternativa dentro de esta opción.
- Reemplazo de los valores de sorteos ya cargados mediante una versión nueva, sin borrar la anterior.
- Carga parcial: se carga lo que se pueda, con los valores desconocidos como estados explícitos.
- Trazabilidad: la procedencia, las discrepancias y las observaciones del archivo se conservan con los datos cargados y se ven al revisar.
- **Administrar permisos**: otorgar y quitar el permiso de administrador desde la pantalla, con la regla de al menos un administrador.
- Las pantallas nuevas en las dos interfaces de [003] (la actual y la nueva) desde el inicio, con el mismo contenido, comportamiento y textos.
- (Ampliación) **Administrar sorteos** con páginas y filtros (año, número de sorteo, período de fechas, estado y situación de revisión) (HU-06).
- (Ampliación) Columna **Revisión** en el listado, que distingue los sorteos con errores bloqueantes, los que requieren publicación individual, los que tienen advertencias, los listos para publicar y los que no tienen pendientes (HU-07).
- (Ampliación) **Publicar los sorteos filtrados** con una sola página de confirmación, que informa antes de publicar los bloques que quedan fuera por errores bloqueantes (HU-08).
- (Ampliación) **Eliminar un sorteo** desde su menú de acciones, con una página de confirmación que informa su efecto; la eliminación es completa y no deja registro (HU-09).

### Fuera del alcance

- Cambiar la extracción de [002]: fuentes, ritmo, fichas, consolidación, contrato del CSV o pantalla de Extracción histórica, salvo la forma de llegar a ella.
- Modificar archivos de extracciones ya guardados o enviar archivos a las fuentes.
- Publicar automáticamente: ningún dato cargado se publica sin la decisión expresa de un administrador, aunque el archivo sea completamente válido.
- Cambiar las pantallas públicas, el cálculo de estadísticas, aciertos o premios, o las reglas de publicación y corrección de [001], salvo las enmiendas de la ampliación: publicación en lote (RN-23) y eliminación de sorteos con sus jugadas (RN-24, RN-26).
- (Ampliación) Eliminar varios sorteos en una sola operación, deshacer una eliminación, avisar a los usuarios que una jugada suya se eliminó, y agregar filtros o páginas a las pantallas públicas.
- Registro público o autoservicio de administradores; roles distintos del único rol de administrador ([001] RN-37).
- Cargar archivos que no sigan el contrato de [002] (otros formatos, planillas, archivos armados a mano con otras columnas).
- Comprar cartones, realizar apuestas o incorporar pagos (Const. V).
- Cualquier ampliación no aprobada (Const. I). Las ideas detectadas figuran en "Propuestas futuras".

### Actores y permisos

| Perfil | Descripción | Cambio en esta spec |
|--------|-------------|---------------------|
| **Visitante** | No inició sesión. Consulta resultados, premios y estadísticas. | Ninguno. Ve los sorteos cargados desde archivo solo cuando se publican. |
| **Usuario registrado** | Además registra y compara sus jugadas. | Sus comparaciones incluyen los sorteos cargados desde archivo una vez publicados. (Ampliación) Si un administrador elimina un sorteo, las jugadas del usuario para ese sorteo se eliminan con él (RN-24). |
| **Administrador** | Además carga, revisa y publica sorteos ([001]) y ejecuta extracciones ([002]). | Puede cargar sorteos desde archivos CSV y otorgar o quitar el permiso de administrador a otras cuentas y a la propia. (Ampliación) Filtra el listado, publica los sorteos filtrados en una sola operación y elimina sorteos. |

Toda pantalla y operación nueva exige el permiso de administrador, verificado en el servidor en cada consulta y en cada envío (Const. IV). Ante un acceso no permitido, las respuestas son las de [001] AC-2.11 y AC-2.12.

---

## Clarifications

### Session 2026-11-25 (preespecificación, respuestas del responsable del proyecto)

- Q: Si un sorteo ya está cargado, ¿qué pasa con sus valores? → A: Los valores del archivo **reemplazan** a los existentes, como versión nueva; la anterior queda en el historial.
- Q: ¿En qué estado quedan los datos cargados? → A: Siempre en **Borrador**. El administrador decide si los publica, aunque el archivo sea completamente válido. No hay publicación automática.
- Q: Con varios archivos, ¿todo o nada? → A: Cada archivo se procesa **por separado**: si uno falla, los demás se cargan, y al final se informa qué archivo falló y por qué.
- Q: ¿Se cargan sorteos parciales o con inconsistencias? → A: Sí, se carga lo que se pueda, porque las tres fuentes pueden tener errores.
- Q: ¿Qué versiones del contrato se aceptan? → A: Todas: 1.0, 2.0 y 3.0.
- Q: ¿Tamaño de los archivos? → A (parcial): lo habitual es un archivo por año, de unos 1.113 KB. El límite concreto queda para esta spec (ver FR-016).
- Q: ¿Un administrador puede quitar el permiso a otro? → A: Sí. Siempre debe quedar al menos un administrador.
- Q: ¿Se elimina la pantalla de Extracción histórica? → A: No. Se llega a ella con el botón "Extraer sorteo", igual a "Cargar sorteo".
- Q: ¿Qué opciones muestra cada nivel? → A: "Administración" muestra "Administrar sorteos" y "Administrar permisos"; "Administrar sorteos" muestra "Extraer sorteo" y "Cargar sorteo".
- Q: ¿En qué interfaz se construyen las pantallas nuevas? → A: En las dos interfaces de [003] desde el inicio.

### Session 2026-11-25 (`/speckit-specify`)

- Q: ¿Cómo se cargan los importes que la extracción marca como calculados (pozo destinado = importe individual × ganadores; importe individual `0.00` de una vacante)? (D-01) → A: **Como valores comunes**: el pozo destinado calculado se carga como importe destinado a la categoría y el `0.00` como importe individual. Es una **excepción aprobada** a [001] RN-27 y a Const. VIII ("no se presentan importes estimados como premios oficiales"), en línea con [002] D-16 y D-23: el público los ve igual que un valor publicado, y la marca "Calculado" se conserva solo para los administradores. Se actualizan RN-07 y AC-5.3.
- Q: ¿Tamaño máximo por archivo y por lote? (D-02) → A: **5 MB por archivo; hasta 20 archivos y 50 MB por lote.** Se actualizan FR-016 y AC-1.11.
- Q: ¿Qué pasa si un sorteo existente figura en el archivo con una fecha distinta de la registrada? (D-03) → A: **Ese sorteo no se carga** y se informa "La fecha del archivo no coincide con la registrada"; el administrador corrige la fecha a mano si hace falta. Se actualizan RN-01 y los casos límite.

### Session 2026-11-25 (`/speckit-clarify`)

- Q: Si un número de una modalidad figura como `Sin determinar`, ¿qué se hace con el bloque de números? (RN-03) → A: **No se carga** el bloque de números de esa modalidad (queda como estaba) y se advierte "Números sin determinar: no se cargan", igual que con `No disponible`. Las discrepancias de números de los archivos 2.0 y 3.0 (columna con el valor de la fuente prioritaria) siguen cargándose Observado (RN-12). Se actualiza RN-03.
- Q: Si un bloque tiene una versión en Borrador u Observado preparada a mano (o por otra carga) y sin publicar, ¿el archivo la reemplaza? (RN-11 b) → A: **Sí, siempre.** El historial registra los valores anteriores y la revisión previa advierte "Reemplaza un borrador en preparación". Se actualizan RN-11 y el caso límite correspondiente.
- Q: Si el archivo informa una modalidad que un sorteo existente no tiene como aplicable, ¿se agrega? (RN-02) → A: **No se agrega.** Los datos de esa modalidad no se cargan y se advierte "La modalidad <nombre> no es aplicable a este sorteo"; el administrador la marca a mano si corresponde (mismo criterio que D-03: la carga no cambia por sí sola lo que el público ve del sorteo). En un sorteo nuevo, las modalidades se toman del archivo. Se actualizan RN-02 y los casos límite.
- Q: ¿Se guarda el contenido de los archivos subidos? (FR-015, AC-5.4) → A: **Sí, el de los archivos cargados.** Mientras dura la revisión previa, los archivos se guardan de forma temporal y, si no se confirma, se descartan a los 60 minutos. Al confirmar, se conserva el contenido de cada archivo procesado (incluidos los que no se pudieron cargar), sin modificarlo, y se puede descargar desde la lista de cargas. Se actualizan FR-015, AC-5.4, la entidad "Archivo cargado" y los supuestos.
- Q: Un dato marcado "sin corroborar" (`datos_sin_corroborar`), ¿deja el bloque Observado o en Borrador? (RN-10, RN-12) → A: **Borrador.** La marca "Sin corroborar" se muestra en el panel de revisión y el resumen la cuenta como advertencia; Observado queda solo para `Sin determinar`, discrepancias y valores rechazados por [001] RN-22. Se actualizan RN-12 y AC-2.2.

### Session 2026-11-25 (aprobación de las reglas propuestas)

- Q: Si el archivo no trae (`No disponible`) un dato que la versión publicada sí tiene, ¿qué se carga? (RN-11) → A: **Se conserva el valor publicado** en la versión nueva, con la marca "Conservado de la versión anterior" visible solo para los administradores; el archivo reemplaza solo los datos que trae. Se actualizan RN-11, AC-2.4 y FR-020.
- Q: ¿La fuente registrada de un bloque cargado desde un archivo se completa sola? (RN-09) → A: **Sí**, con los sitios de la `procedencia` de sus datos y la fecha de consulta más reciente; sin procedencia, la registra el administrador. RN-09 pasa a Aprobada.
- Q: Si el mismo sorteo figura en dos archivos del mismo lote, ¿qué se carga? (RN-17) → A: **Gana el último**: los archivos se procesan en orden y el posterior reemplaza al anterior, con la advertencia en la revisión previa. RN-17 pasa a Aprobada.
- Q: ¿Se aprueban tal como están RN-01, RN-04 a RN-08, RN-13 a RN-15, RN-19 y el supuesto de que "Administrar sorteos" es el listado actual? → A: **Sí, todas.**
- Q: ¿Se aprueba el resto de RN-02, RN-03 y RN-12 (lo que no se decidió en las preguntas anteriores)? → A: **Sí, las tres.**

### Session 2026-11-25 (`/speckit-analyze`)

- Q: Un valor `Calculado` distinto de los dos cálculos de D-01, ¿se carga? (G2) → A: **No.** Queda "no disponible" y se advierte "{dato}: el valor fue calculado de una forma no prevista y no se carga". Se actualiza RN-07.
- Q: Sin scripts, ¿cómo se ven los archivos elegidos? (U2) → A: El selector del navegador indica los archivos elegidos y la revisión previa muestra el nombre de cada uno; con scripts, la pantalla los lista antes de enviar. Se actualiza AC-1.1.
- Q: ¿Cómo se formaliza la excepción D-01 al Principio VIII? (C1) → A: **Con una enmienda de la Constitución** (v1.2.0) que acota la excepción a los dos cálculos de D-01.

### Session 2026-11-26 (ampliación: mejoras de "Administrar sorteos", respuestas del responsable)

- Q: ¿Las mejoras son una feature nueva o amplían la 004? → A: **Amplían la 004**, en la misma rama, como HU-06 a HU-09.
- Q: ¿Qué sorteos se pueden eliminar? (D-04) → A: **Cualquiera**, incluso los publicados y los que tienen jugadas de usuarios, con una página de confirmación que informa el efecto. Ver RN-24 (sin registro de la eliminación: sesión `/speckit-clarify` del 26/11/2026, RN-25).
- Q: ¿Qué pasa con las jugadas de un sorteo que se elimina? (D-05) → A: **Se eliminan con el sorteo.** La página de confirmación informa al administrador cuántas jugadas se eliminan (nunca de quién son) y el usuario no recibe aviso. Enmienda [001] RN-08 ("permanece en el historial"). Ver RN-24 y RN-26.
- Q: Si algunos sorteos filtrados tienen errores bloqueantes, ¿qué pasa con la publicación en lote? (D-06) → A: **Se publica el resto.** Antes de confirmar, el administrador ve cuántos bloques se publican y la lista de los que quedan fuera, cada uno con su motivo; los bloqueados no cambian. Ver RN-23.
- Q: ¿Cómo se confirman en el lote las advertencias de [001] RN-22 y el cotejo con la fuente? (D-07) → A: **Con una sola página de confirmación**: el cotejo con la fuente se confirma una vez para todo el lote, y los bloques con advertencias solo se publican si el administrador marca además "Confirmo las advertencias listadas", con todas las advertencias a la vista. Los bloques que perderían un dato publicado (RN-11) quedan fuera y se publican uno por uno. Ver RN-23 y RN-26.

### Session 2026-11-26 (`/speckit-clarify`, ampliación)

- Q: Al eliminar un sorteo publicado, ¿qué guarda el registro de eliminaciones? → A: **Nada.** Se elimina completamente todo lo relacionado con ese sorteo, sin registro de la eliminación ni copia de sus valores, y no hay pantalla "Sorteos eliminados". Se actualizan RN-25, RN-26 (c), FR-040, AC-9.6, SC-014, D-04 y las entidades clave.
- Q: Si el sorteo eliminado vino de una carga de CSV, ¿qué pasa con esa carga? → A: **Se conservan la carga, su resumen y su archivo original** tal como están, porque documentan lo que se subió y valen para los demás sorteos del archivo; es la única referencia al sorteo eliminado que queda, solo en Administración. Se actualizan RN-24, RN-25 y AC-9.6.
- Q: Un bloque que perdería un dato publicado (RN-11), ¿cómo se muestra en la columna "Revisión"? → A: **Con un valor propio, "Requiere publicación individual"**, entre "Con errores bloqueantes" y "Con advertencias", filtrable como los demás, porque la publicación en lote lo deja fuera. Se actualizan RN-22, AC-7.1, AC-7.3 y la prueba independiente de HU-07.
- Q: ¿Dónde se consultan las publicaciones en lote hechas o en curso? → A: **Con un aviso en "Administrar sorteos"** mientras el lote está en curso (avance y enlace al resumen) y con el **resumen en su propia dirección** al terminar; lo publicado se rastrea en el historial de cada sorteo. **Sin pantalla de lista de lotes.** Se actualizan AC-8.10 y FR-037.
- Q: ¿"Publicar sorteos filtrados" se puede usar sin filtros, sobre todos los sorteos? → A: **Sí, con aviso**: la confirmación destaca "No hay filtros aplicados: se publican los bloques listos de todos los sorteos (<N>)." Se actualizan AC-8.1 y RN-23 (g).

### Session 2026-11-26 (`/speckit-analyze`, ampliación)

- Q: ¿Cómo se formalizan la eliminación sin registro y la de jugadas de otros usuarios frente a la Constitución? (C1, C2) → A: **Con la enmienda v1.3.0**, que agrega excepciones acotadas en los Principios III, IV y IX.
- Q: ¿Quién ve el aviso de publicación terminada de un lote? (U1) → A: **Quien lo inició, una sola vez**, la primera vez que abre "Administrar sorteos" o la página del lote después de terminado. Se actualiza AC-8.10.
- Q: ¿La confirmación del lote muestra la cantidad de bloques por modalidad? (U2) → A: **Sí**, con una tabla "Modalidad · Números · Premios" (como ya pedía AC-8.2).

### Session 2026-12-12 (corrección del responsable)

- Q: Con 415 sorteos cargados, "Administrar sorteos" muestra publicados y no publicados ("Sorteos 1 a 50 de 415", 9 páginas). ¿Qué muestra por defecto? (D-24) → A: **Por defecto, solo los sorteos "No publicados"**: los que tienen algún bloque sin publicar o con trabajo pendiente (borrador, observado o una corrección en preparación); se ocultan los completos sin pendientes. Es el valor por defecto del filtro "Estado" (sin `estado` en la dirección) y se ve como filtro aplicado ("Estado: No publicados ✕"). El filtro suma la opción "Todos" (`estado=todos`); quitar el filtro "Estado" o usar "Quitar filtros" muestra todos los sorteos. Toda situación de "Revisión" salvo "Sin pendientes" queda dentro de "No publicados", así los conteos de la entrada de Administración coinciden con el listado. Decidido por el responsable el 12/12/2026; se actualizan RN-21, FR-031, AC-6.1 y AC-6.5.
- Q: Eliminar sorteos de a uno es lento cuando hay muchos cargados por error (por ejemplo, una extracción completa). ¿Cómo se eliminan varios a la vez? (D-25) → A: **Seleccionándolos con una casilla junto a su número o tomando todos los sorteos filtrados**, con el mismo patrón que la publicación en lote (preparar → confirmar → trabajador). **Solo se eliminan en lote los sorteos que no piden escribir su número** (RN-24: sin bloques publicados ni en revisión y sin jugadas); los demás quedan fuera con su motivo y se eliminan uno por uno, como hoy, así no hace falta enmendar la Constitución (Principio IX, excepción v1.3.0). Las casillas valen para la página visible; "Eliminar los ‹n› sorteos filtrados" alcanza a todos los filtrados. Decidido por el responsable el 12/12/2026; se agregan HU-10, AC-10.1 a AC-10.8, FR-042 a FR-045 y RN-27, y deja de ser una propuesta futura.

---

## Escenarios de usuario y pruebas (User Scenarios & Testing) *(obligatorio)*

Prioridad: **P1** imprescindible · **P2** importante · **P3** deseable. Cada historia se puede entregar y probar por separado.

### Historia de usuario 1 (HU-01) — Cargar sorteos desde uno o varios archivos CSV (Prioridad: P1)

Como administrador, quiero subir uno o varios archivos CSV de la extracción histórica, ver qué contienen antes de guardar y cargarlos en la aplicación, para no tener que ingresar a mano cada sorteo.

**Por qué esta prioridad**: es el objetivo principal de la feature. Sin la carga, el CSV de [002] no tiene destino.

**Prueba independiente**: con dos archivos válidos y uno dañado, un administrador abre "Cargar sorteo", elige los tres, revisa el resumen previo y confirma. Los dos válidos quedan cargados en Borrador, el dañado figura como fallido con su motivo, y el listado de sorteos muestra los sorteos nuevos como "Pendiente de validación".

**Escenarios de aceptación**:

1. **AC-1.1** — **Dado** que el administrador está en "Cargar sorteo", **cuando** elige archivos, **entonces** puede elegir varios a la vez desde el mismo selector; con scripts, la pantalla muestra el nombre de cada archivo elegido antes de enviar, y sin scripts, el selector del navegador indica los archivos elegidos y la revisión previa muestra el nombre de cada uno (AC-1.13).
2. **AC-1.2** — **Dado** que el administrador envió los archivos para revisar, **cuando** se muestra la revisión previa, **entonces** ve por cada archivo: nombre, versión del contrato, cantidad de filas, cantidad de sorteos, cuántos sorteos se crearían, cuántos reemplazarían valores existentes, cuántos quedarían sin cambios y cuántos no se cargarían. También ve la lista de errores por fila (número de fila y motivo) y de advertencias. En ese momento **no se guardó nada** y las pantallas públicas y el listado de sorteos no cambiaron.
3. **AC-1.3** — **Dado** la revisión previa, **cuando** el administrador confirma con "Cargar archivos", **entonces** cada archivo se procesa por separado y, al terminar, ve un resumen final con el resultado de cada archivo: "Cargado", "Cargado con advertencias" o "No se pudo cargar", este último con su motivo (RN-15).
4. **AC-1.4** — **Dado** un lote con un archivo que no se puede leer (por ejemplo, con un encabezado que no corresponde a ninguna versión del contrato), **cuando** se carga el lote, **entonces** los demás archivos se cargan igual y el resumen final indica el nombre del archivo fallido y el motivo "El encabezado no corresponde a ninguna versión del contrato".
5. **AC-1.5** — **Dado** un archivo válido con un sorteo que no existe en la aplicación, **cuando** se carga, **entonces** el sorteo aparece en "Administrar sorteos" con su número y su fecha, con las modalidades informadas por el archivo (RN-02) y con sus números y premios en Borrador ("Pendiente de validación" para el público, [001] RN-20).
6. **AC-1.6** — **Dado** un archivo con un sorteo "Recuperado parcialmente" al que le faltan los premios de Siempre Sale (`No disponible`), **cuando** se carga, **entonces** se cargan los números y premios disponibles, y en Siempre Sale las categorías sin dato figuran "no disponible", nunca como 0 ni como vacante (RN-06, RN-07).
7. **AC-1.7** — **Dado** un archivo con un sorteo "No recuperado", **cuando** se carga, **entonces** ese sorteo no se crea ni se modifica, y el resumen lo informa como "No recuperado: no se carga" (RN-13).
8. **AC-1.8** — **Dado** un archivo con una fila que no se puede interpretar (por ejemplo, el número `47` en `numero_3`), **cuando** se revisa, **entonces** la revisión muestra "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45", y las demás filas del archivo se cargan.
9. **AC-1.9** — **Dado** que el administrador ya cargó un archivo, **cuando** vuelve a cargar el mismo archivo sin que nada haya cambiado, **entonces** el resumen indica "Sin cambios" en todos sus sorteos y el historial de esos sorteos no muestra versiones nuevas (RN-16).
10. **AC-1.10** — **Dado** que el administrador confirmó la carga, **cuando** reenvía el mismo formulario (por ejemplo, con el botón "Atrás" del navegador o un doble clic), **entonces** la carga no se repite y se le muestra el resumen de la carga ya hecha ([003] FR-031).
11. **AC-1.11** — **Dado** que el administrador eligió un archivo de más de 5 MB, o más de 20 archivos, o archivos que suman más de 50 MB, **cuando** los envía, **entonces** ve, sin que el lote se procese, "El archivo <nombre> supera el tamaño máximo de 5 MB" o "El lote supera el máximo de 20 archivos o 50 MB", según corresponda (FR-016).
12. **AC-1.12** — **Dado** "Cargar sorteo", **cuando** el administrador prefiere ingresar un sorteo a mano, **entonces** encuentra en la misma pantalla la opción de carga manual de [001], que funciona igual que hoy.
13. **AC-1.13** — **Dado** un navegador sin scripts, **cuando** el administrador elige varios archivos, los revisa y los carga, **entonces** el recorrido completo funciona, con la página recargándose entre la revisión y el resumen (NFR-003).

---

### Historia de usuario 2 (HU-02) — Revisar y publicar lo cargado (Prioridad: P1)

Como administrador, quiero revisar los datos cargados desde un archivo, compararlos con lo que ya estaba publicado y decidir si los publico, para que al público solo llegue información verificada.

**Por qué esta prioridad**: sin publicación, lo cargado nunca llega a las consultas públicas; y sin revisión, un archivo parcial podría reemplazar datos buenos por datos peores.

**Prueba independiente**: con un sorteo publicado a mano y un archivo que trae ese mismo sorteo con un importe distinto, un administrador carga el archivo y verifica que el público sigue viendo el valor anterior. Después abre el sorteo, ve la diferencia, publica la versión nueva y comprueba como visitante que el importe cambió y que figura "Corregido el dd/mm/aaaa".

**Escenarios de aceptación**:

1. **AC-2.1** — **Dado** un sorteo cargado desde un archivo, **cuando** un visitante lo consulta antes de que se publique, **entonces** ve "Pendiente de validación" y ningún valor del archivo ([001] RN-20). El sorteo tampoco cuenta en las estadísticas ([001] RN-41) ni en las comparaciones de jugadas ([001] RN-29).
2. **AC-2.2** — **Dado** un bloque cargado desde un archivo, **cuando** el administrador lo abre en el panel de revisión de [001], **entonces** ve, además de los valores, el nombre del archivo y la fecha y hora de la carga, la fuente registrada, la procedencia de cada dato, las discrepancias, las observaciones y los datos sin corroborar que traía el archivo, estos últimos con la marca "Sin corroborar" junto al dato; un dato sin corroborar no impide publicar el bloque (RN-10, RN-12).
3. **AC-2.3** — **Dado** un sorteo publicado cuyos valores reemplaza un archivo, **cuando** el administrador abre el bloque nuevo, **entonces** ve, uno junto al otro, el valor publicado vigente y el valor nuevo de cada dato, con los que cambian destacados.
4. **AC-2.4** — **Dado** un sorteo publicado y un archivo que no trae uno de sus datos (por ejemplo, un importe individual `No disponible`), **cuando** el administrador abre la versión nueva, **entonces** ve ese dato con el valor publicado y la marca "Conservado de la versión anterior", y puede publicarla sin perderlo. **Dado** una versión que, al publicarse, dejaría "no disponible" un dato publicado (por ejemplo, un dato `Sin determinar` que no se completó al resolver la observación), **cuando** el administrador intenta publicarla, **entonces** debe confirmar expresamente la advertencia "Se pierde un dato publicado: <dato>" (RN-11).
5. **AC-2.5** — **Dado** un bloque cargado con un dato "Sin determinar" o con una discrepancia entre fuentes, **cuando** el administrador lo abre, **entonces** el bloque está "Observado", con el motivo que nombra el dato en conflicto y los valores de cada fuente, y no se puede publicar hasta resolver la observación ([001] RN-16, RN-12).
6. **AC-2.6** — **Dado** un bloque en Borrador que cumple las condiciones de [001] RN-17, **cuando** el administrador lo publica, **entonces**, en la siguiente consulta, cualquier visitante sin sesión ve ese sorteo en los resultados y los premios, las estadísticas y su gráfico lo cuentan, y las jugadas de los usuarios de ese sorteo se comparan con él, igual que con un sorteo cargado a mano.
7. **AC-2.7** — **Dado** un archivo completamente válido, **cuando** se termina de cargar, **entonces** ningún bloque queda publicado: todos esperan la decisión de un administrador.

---

### Historia de usuario 3 (HU-03) — Moverse por Administración en dos niveles (Prioridad: P1)

Como administrador, quiero que "Administración" me muestre primero sus dos áreas y, dentro de "Administrar sorteos", las opciones de extraer y cargar al mismo nivel, para entender que la extracción y la carga son pasos de un mismo recorrido.

**Por qué esta prioridad**: es el camino para llegar a la carga; sin él la función existe pero no se encuentra.

**Prueba independiente**: un administrador hace clic en "Administración", ve las dos opciones, entra a "Administrar sorteos", ve los botones "Extraer sorteo" y "Cargar sorteo" iguales, y cada uno lo lleva a su pantalla. Un usuario sin permiso no ve el enlace y, si escribe la dirección, recibe la respuesta de [001] AC-2.12.

**Escenarios de aceptación**:

1. **AC-3.1** — **Dado** un administrador con sesión iniciada, **cuando** hace clic en "Administración" en el menú, **entonces** ve una pantalla con dos opciones de igual apariencia: "Administrar sorteos" y "Administrar permisos", cada una con una breve descripción de lo que contiene.
2. **AC-3.2** — **Dado** la pantalla "Administración", **cuando** el administrador elige "Administrar sorteos", **entonces** ve el listado de sorteos con sus estados ([001]) y, arriba, los botones "Extraer sorteo" y "Cargar sorteo", del mismo tamaño, forma y color. El enlace pequeño "Extracción histórica de sorteos" ya no figura.
3. **AC-3.3** — **Dado** "Administrar sorteos", **cuando** el administrador hace clic en "Extraer sorteo", **entonces** llega a la pantalla de Extracción histórica de [002], con el mismo formulario por período. Al terminar una extracción puede descargar su archivo con el nombre `quini6-extraccion-{id}-{desde}-a-{hasta}.csv`, como hoy.
4. **AC-3.4** — **Dado** "Administrar sorteos", **cuando** el administrador hace clic en "Cargar sorteo", **entonces** llega a la pantalla de carga de HU-01, que ofrece la subida de archivos y, como alternativa, la carga manual.
5. **AC-3.5** — **Dado** cualquier pantalla de Administración, **cuando** el administrador mira la ruta de navegación ([003] HU-05), **entonces** ve dónde está, por ejemplo "Administración › Administrar sorteos › Cargar sorteo", y puede volver a cualquiera de los niveles anteriores. Los enlaces existentes "Volver a sorteos" siguen llevando al listado de sorteos.
6. **AC-3.6** — **Dado** un visitante o un usuario sin permiso de administrador, **cuando** mira el menú, **entonces** no ve "Administración"; **cuando** escribe la dirección de cualquiera de las pantallas de esta spec, **entonces** recibe la misma respuesta que hoy en las páginas de administración ([001] AC-2.11 y AC-2.12).
7. **AC-3.7** — **Dado** las pantallas de esta historia, **cuando** se usan en un teléfono de 360 px, **entonces** las opciones y los botones se ven completos, sin desplazamiento horizontal, y se usan con el teclado y con un lector de pantalla (NFR-001, NFR-002).

---

### Historia de usuario 4 (HU-04) — Administrar permisos desde la pantalla (Prioridad: P2)

Como administrador, quiero otorgar o quitar el permiso de administrador a una cuenta desde la aplicación, para no depender de la consola.

**Por qué esta prioridad**: hoy existe una alternativa (los comandos de consola); es una mejora operativa, no un bloqueo para cargar sorteos.

**Prueba independiente**: con dos administradores y una cuenta común, un administrador otorga el permiso a la cuenta común, se lo quita a otro administrador y comprueba que no puede quitárselo al último que queda. Cada cambio figura en el historial de la pantalla.

**Escenarios de aceptación**:

1. **AC-4.1** — **Dado** que un administrador abre "Administrar permisos", **cuando** la pantalla se muestra, **entonces** ve la lista de cuentas con permiso de administrador, identificadas por su correo, con su propia cuenta señalada como "Cuenta actual", y un formulario para otorgar el permiso ingresando un correo.
2. **AC-4.2** — **Dado** una cuenta existente sin permiso, **cuando** el administrador ingresa su correo y confirma "Otorgar permiso", **entonces** ve el aviso "Se otorgó el permiso de administrador a <correo>.", la cuenta aparece en la lista, y esa persona ve "Administración" en el menú en su siguiente consulta.
3. **AC-4.3** — **Dado** un correo que no corresponde a ninguna cuenta, **cuando** el administrador intenta otorgar el permiso, **entonces** ve, junto al campo, "No existe una cuenta con ese correo." y no cambia nada. **Dado** un correo de una cuenta que ya es administradora, **entonces** ve "La cuenta ya tiene permiso de administrador." y no cambia nada.
4. **AC-4.4** — **Dado** otro administrador en la lista, **cuando** el administrador elige "Quitar permiso" en su menú de acciones, **entonces** ve una página de confirmación con el correo afectado; **cuando** confirma, **entonces** ve "Se quitó el permiso de administrador a <correo>.", y esa persona pierde el acceso a Administración en su siguiente consulta, aunque tenga la sesión abierta ([002] patrón de eliminación con confirmación).
5. **AC-4.5** — **Dado** que hay un único administrador, **cuando** intenta quitarse el permiso, **entonces** ve "Debe quedar al menos un administrador. Otorgue el permiso a otra cuenta antes de quitar este." y el permiso se conserva. Lo mismo ocurre si dos administradores intentan quitarse el permiso entre sí al mismo tiempo y eso dejaría la aplicación sin ninguno (RN-18).
6. **AC-4.6** — **Dado** que hay otros administradores, **cuando** un administrador se quita su propio permiso y confirma, **entonces** sale de Administración, llega a la página de inicio con el aviso "Se quitó el permiso de administrador a su cuenta." y ya no ve "Administración" en el menú.
7. **AC-4.7** — **Dado** cualquier otorgamiento o quita, **cuando** un administrador consulta "Administrar permisos", **entonces** ve el cambio en el historial de permisos, con fecha y hora, quién lo hizo, a qué cuenta y si otorgó o quitó el permiso, del más reciente al más antiguo (RN-19).
8. **AC-4.8** — **Dado** los comandos de consola que otorgan y quitan el permiso, **cuando** el responsable del proyecto los usa, **entonces** siguen funcionando, y la quita por consola también rechaza dejar la aplicación sin administradores (RN-18).

---

### Historia de usuario 5 (HU-05) — Saber de dónde viene cada dato cargado (Prioridad: P2)

Como administrador, quiero saber de qué archivo, de qué fuente y cuándo se obtuvo cada dato cargado, y qué versión reemplazó a cuál, para poder justificar cada publicación y cada corrección.

**Por qué esta prioridad**: la trazabilidad es un principio del proyecto (Const. IX), pero la carga y la publicación pueden probarse sin ella.

**Prueba independiente**: un administrador carga dos archivos sucesivos con valores distintos para el mismo sorteo, publica ambos, y en el historial del sorteo ve las dos versiones, cada una con el nombre de su archivo, y cuál reemplazó a cuál.

**Escenarios de aceptación**:

1. **AC-5.1** — **Dado** un bloque cargado desde un archivo, **cuando** el administrador consulta el historial de cambios del sorteo ([001] RegistroCambio), **entonces** ve la acción "Cargar desde archivo", la fecha y hora, el administrador que cargó, el nombre del archivo, la versión del contrato, y el valor anterior y el nuevo.
2. **AC-5.2** — **Dado** una versión publicada que una carga posterior reemplazó, **cuando** el administrador consulta el historial, **entonces** ve qué versión sustituyó a cuál, desde qué archivo y cuándo se publicó la nueva; la versión anterior sigue disponible para consulta.
3. **AC-5.3** — **Dado** un dato que el archivo marca como calculado por la aplicación de extracción (tramo "Calculado" en su procedencia), **cuando** el administrador lo revisa, **entonces** ve la marca "Calculado: <cálculo>" junto al dato; un visitante, una vez publicado, ve el mismo valor sin la marca (RN-07, D-01).
4. **AC-5.4** — **Dado** una carga terminada, **cuando** el administrador vuelve más tarde a "Cargar sorteo", **entonces** ve la lista de cargas anteriores (fecha y hora, administrador, archivos y resultado de cada uno) y puede abrir el resumen final de cualquiera de ellas y descargar cada archivo de esa carga tal como se subió, con su nombre original (FR-015).

---

### Historia de usuario 6 (HU-06) — Encontrar sorteos con páginas y filtros (Prioridad: P1)

Como administrador, quiero que "Administrar sorteos" se muestre por páginas y que pueda filtrarlo por año, número de sorteo, período de fechas, estado y situación de revisión, para encontrar rápido los sorteos con los que tengo que trabajar entre los cientos que cargo desde los archivos anuales.

**Por qué esta prioridad**: con más de 500 sorteos el listado actual es inmanejable, y los filtros son también la forma de elegir qué sorteos se publican en lote (HU-08).

**Prueba independiente**: con 520 sorteos de cinco años cargados, un administrador abre "Administrar sorteos", ve la primera página con 50 sorteos y el total, filtra por el año 2024, avanza a la página 2 sin perder el filtro, filtra después por los números 3200 a 3210 y por un período de fechas, y quita los filtros. Sin scripts, el recorrido funciona igual.

**Escenarios de aceptación**:

1. **AC-6.1** — **Dado** más de 50 sorteos cargados, **cuando** el administrador abre "Administrar sorteos", **entonces** ve los 50 más recientes **no publicados** (D-24; por fecha del sorteo y, a igual fecha, por número, como hoy), el filtro aplicado "Estado: No publicados", el texto "Sorteos 1 a 50 de 523" y los controles "Anterior", "Siguiente" y los números de página, con la página actual señalada (RN-21).
2. **AC-6.2** — **Dado** el listado, **cuando** el administrador elige un año en el filtro "Año" y aplica los filtros, **entonces** ve solo los sorteos con fecha del sorteo en ese año, el total de sorteos que coinciden y la primera página de esos resultados. El filtro "Año" ofrece solo los años que tienen sorteos cargados.
3. **AC-6.3** — **Dado** el listado, **cuando** el administrador completa "Número desde" y "Número hasta" (o solo uno de los dos), **entonces** ve los sorteos con número dentro de ese rango, incluidos los extremos; con el mismo número en los dos campos, ve ese sorteo.
4. **AC-6.4** — **Dado** el listado, **cuando** el administrador completa "Fecha desde" y "Fecha hasta" (o solo una) con el calendario del navegador o escribiendo la fecha, **entonces** ve los sorteos con fecha del sorteo dentro de ese período, incluidos los extremos ([002] campos de fecha).
5. **AC-6.5** — **Dado** el listado, **cuando** el administrador elige un valor en "Estado" (No publicados, por defecto; Todos; Sin resultados, Incompleto, Completo, [001] RN-19; D-24) o en "Revisión" (los valores de RN-22), **entonces** ve solo los sorteos con ese estado o esa situación.
6. **AC-6.6** — **Dado** varios filtros completos a la vez, **cuando** el administrador los aplica, **entonces** ve los sorteos que cumplen **todos** los filtros, y los filtros aplicados se siguen viendo en el formulario y en un resumen ("Filtros: año 2024 · revisión: con errores bloqueantes"). **Enmendado por [005] AC-5.3, RN-04 (01/12/2026)**: el resumen de texto se reemplaza por la barra de resultados, con cada filtro aplicado como un enlace que lo quita de a uno ("Año: 2024", "Revisión: Con errores bloqueantes") y "Quitar filtros" ([spec 005](../005-sistema-diseno-patrones/spec.md)); `resumen_texto` sigue en la API por compatibilidad.
7. **AC-6.7** — **Dado** un listado filtrado, **cuando** el administrador cambia de página, abre un sorteo y vuelve con "Volver a sorteos" o con el botón "Atrás" del navegador, o recarga la página, **entonces** ve la misma página con los mismos filtros; la dirección de la página incluye los filtros y la página, de modo que se puede guardar o compartir con otro administrador.
8. **AC-6.8** — **Dado** "Número desde" mayor que "Número hasta", o "Fecha desde" posterior a "Fecha hasta", o una fecha o un número inválidos, **cuando** el administrador aplica los filtros, **entonces** ve, junto al campo, el motivo ("El número desde no puede ser mayor que el número hasta", "La fecha desde no puede ser posterior a la fecha hasta") y el listado no cambia.
9. **AC-6.9** — **Dado** filtros con los que ningún sorteo coincide, **cuando** se aplican, **entonces** el administrador ve "Ningún sorteo coincide con los filtros." y la acción "Quitar filtros", que vuelve al listado completo.
10. **AC-6.10** — **Dado** una dirección con un número de página mayor que la última (por ejemplo, porque se eliminaron sorteos), **cuando** el administrador la abre, **entonces** ve la última página disponible.
11. **AC-6.11** — **Dado** un teléfono de 360 px, **cuando** el administrador usa los filtros y las páginas, **entonces** el formulario de filtros se ve completo (plegado bajo "Filtros" con la cantidad de filtros aplicados), sin desplazamiento horizontal, y todo se usa con el teclado y con un lector de pantalla, que anuncia el total de resultados (NFR-001, NFR-002).

---

### Historia de usuario 7 (HU-07) — Ver qué sorteos necesitan revisión (Prioridad: P1)

Como administrador, quiero ver en el listado una columna que indique si cada sorteo tiene errores bloqueantes, advertencias o está listo para publicar, para identificar de un vistazo los sorteos que debo revisar sin abrirlos uno por uno.

**Por qué esta prioridad**: es la información que el administrador necesita para decidir qué publicar y qué corregir; sin ella, la publicación en lote no se entiende.

**Prueba independiente**: con un sorteo Observado, uno sin fuente, uno cuya corrección dejaría sin valor un importe publicado, uno con dos modalidades con los mismos números, uno listo para publicar y uno completamente publicado, un administrador ve en la columna "Revisión" los valores "Con errores bloqueantes", "Con errores bloqueantes", "Requiere publicación individual", "Con advertencias", "Listo para publicar" y "Sin pendientes", y filtra por "Con errores bloqueantes" para ver solo los dos primeros.

**Escenarios de aceptación**:

1. **AC-7.1** — **Dado** el listado, **cuando** se muestra, **entonces** cada sorteo tiene, además de las columnas actuales, la columna "Revisión" con uno de estos valores, en este orden de prioridad: "Con errores bloqueantes", "Requiere publicación individual", "Con advertencias", "Listo para publicar" o "Sin pendientes", cada uno con su icono y su texto (nunca solo con color, [003] componentes § 2) (RN-22). **Enmendado por [005] AC-5.5 (01/12/2026)**: la columna "Modalidad" deja de mostrar una insignia por bloque y resume los bloques en una línea ("7 de 9 bloques publicados · 2 sin cargar") con su tono ([spec 005](../005-sistema-diseno-patrones/spec.md)); la columna "Revisión" no cambia.
2. **AC-7.2** — **Dado** un sorteo con al menos un bloque Observado, o un bloque en Borrador con un error bloqueante de [001] RN-22 (por ejemplo, sin fuente registrada), **cuando** se muestra el listado, **entonces** su revisión es "Con errores bloqueantes" con la cantidad de bloques afectados ("Con errores bloqueantes: 2 bloques"), aunque otros bloques del mismo sorteo estén listos.
3. **AC-7.3** — **Dado** un sorteo sin errores bloqueantes con al menos un bloque en Borrador que, al publicarse, perdería un dato publicado (RN-11), **cuando** se muestra el listado, **entonces** su revisión es "Requiere publicación individual", con la cantidad de bloques: esos bloques no se publican en lote y se publican desde el sorteo con la confirmación de AC-2.4. **Dado** un sorteo sin esos casos con al menos un bloque en Borrador que tiene advertencias ([001] RN-22 o datos "Sin corroborar" de RN-12), su revisión es "Con advertencias", con la cantidad de bloques.
4. **AC-7.4** — **Dado** un sorteo con al menos un bloque en Borrador, todos sin errores bloqueantes ni advertencias, **cuando** se muestra el listado, **entonces** su revisión es "Listo para publicar"; **dado** un sorteo sin bloques en Borrador ni Observado (todo publicado, en revisión o sin cargar), su revisión es "Sin pendientes".
5. **AC-7.5** — **Dado** un sorteo "Con errores bloqueantes", "Requiere publicación individual" o "Con advertencias", **cuando** el administrador lo abre desde el listado, **entonces** ve, en cada bloque afectado, los errores bloqueantes y las advertencias con el mismo texto que impide o condiciona su publicación ([001] panel de revisión).
6. **AC-7.6** — **Dado** cualquier sorteo, **cuando** el administrador compara su revisión en el listado con lo que ocurre al intentar publicarlo, **entonces** coinciden: un bloque contado como bloqueado no se puede publicar y uno contado como listo se publica sin pedir confirmar advertencias (salvo el cotejo con la fuente) (RN-22).
7. **AC-7.7** — **Dado** que un administrador resuelve una observación o publica un bloque, **cuando** vuelve al listado, **entonces** la revisión del sorteo refleja el cambio en esa consulta.

---

### Historia de usuario 8 (HU-08) — Publicar los sorteos filtrados (Prioridad: P1)

Como administrador, quiero publicar en una sola operación todos los bloques listos de los sorteos que filtré, después de ver qué se publica y qué queda fuera por errores bloqueantes, para no tener que entrar a cada sorteo y publicar por separado los números y los premios de cada modalidad.

**Por qué esta prioridad**: es el mayor ahorro de trabajo del pedido: un archivo anual tiene más de 100 sorteos y cada uno requiere hoy siete publicaciones o más.

**Prueba independiente**: con los 105 sorteos de 2024 cargados en Borrador, 3 de ellos Observados y 2 con advertencias, un administrador filtra por el año 2024, elige "Publicar sorteos filtrados", ve en la confirmación cuántos bloques se publican, los 3 sorteos que quedan fuera con su motivo y las advertencias de los otros 2, confirma el cotejo con la fuente y las advertencias, y publica. Como visitante, comprueba que los 102 sorteos aparecen en los resultados y en las estadísticas, y que los 3 Observados siguen "Pendiente de validación".

**Escenarios de aceptación**:

1. **AC-8.1** — **Dado** un listado filtrado (o sin filtros), **cuando** el administrador mira las acciones del listado, **entonces** ve el botón "Publicar sorteos filtrados", que se aplica a **todos** los sorteos que cumplen los filtros, no solo a los de la página visible. Sin filtros aplicados, el botón también está disponible y la confirmación muestra destacado "No hay filtros aplicados: se publican los bloques listos de todos los sorteos (<N>)." (RN-23 g).
2. **AC-8.2** — **Dado** que el administrador eligió "Publicar sorteos filtrados", **cuando** se muestra la página de confirmación, **entonces** ve, sin que se haya publicado nada: los filtros aplicados; la cantidad de sorteos y de bloques que se publicarían (números y premios, por modalidad), indicando cuántos son correcciones de valores ya publicados; y la lista de **bloques que quedan fuera**, agrupada por sorteo, con el motivo de cada uno: "Error bloqueante: <texto de [001] RN-22>", "Observado: <motivo>" o "Perdería un dato publicado: publíquelo desde el sorteo" (RN-11, RN-23).
3. **AC-8.3** — **Dado** que algún bloque que se publicaría tiene advertencias de [001] RN-22 o datos "Sin corroborar", **cuando** se muestra la confirmación, **entonces** ve la lista completa de esas advertencias, agrupada por sorteo y bloque, y la casilla "Confirmo las advertencias listadas". **Si no la marca**, esos bloques no se publican y el resto sí; la confirmación lo indica antes de publicar ("Sin confirmar las advertencias se publican N bloques").
4. **AC-8.4** — **Dado** la página de confirmación, **cuando** el administrador intenta publicar sin marcar "Confirmo que cotejé la información con la fuente", **entonces** ve, junto a la casilla, el mismo motivo que en una publicación individual ([001] RN-17 e, texto del catálogo) y no se publica nada; **cuando** la marca y confirma "Publicar N bloques", **entonces** se publican los bloques listados con las mismas condiciones de [001] RN-17 que una publicación individual (RN-23).
5. **AC-8.5** — **Dado** que la publicación del lote terminó, **cuando** el administrador ve el resumen, **entonces** ve cuántos bloques y sorteos se publicaron y cuántos quedaron fuera, con la lista de los que quedaron fuera y su motivo, incluidos los que cambiaron entre la confirmación y la publicación (AC-8.7). Vuelve al listado con los mismos filtros y la columna "Revisión" actualizada.
6. **AC-8.6** — **Dado** un lote publicado, **cuando** un visitante consulta esos sorteos, **entonces**, en la siguiente consulta, ve sus resultados y premios, las estadísticas y su gráfico los cuentan y las jugadas se comparan con ellos, igual que con una publicación individual; las correcciones publicadas muestran "Corregido el dd/mm/aaaa" ([001] RN-24); y Premio Extra se muestra solo cuando sus tres extracciones están publicadas ([001] RN-20).
7. **AC-8.7** — **Dado** que, entre la confirmación y la publicación, otro administrador modificó, observó o publicó alguno de los bloques listados, o cargó un archivo que creó una versión nueva, **cuando** se publica el lote, **entonces** ese bloque no se publica y el resumen lo informa ("Cambió después de la confirmación"); nunca se publica una versión que el administrador no vio en la confirmación (RN-23).
8. **AC-8.8** — **Dado** que ningún sorteo filtrado tiene bloques listos para publicar, **cuando** el administrador elige "Publicar sorteos filtrados", **entonces** la confirmación indica "Ningún bloque de los sorteos filtrados se puede publicar." con la lista de los que quedan fuera y sin el botón de publicar.
9. **AC-8.9** — **Dado** que el administrador confirmó la publicación, **cuando** reenvía el formulario (botón "Atrás" o doble clic), **entonces** el lote no se publica dos veces y ve el resumen del lote ya publicado ([003] FR-031).
10. **AC-8.10** — **Dado** un lote que no termina dentro de la misma solicitud, **cuando** el administrador espera o se va y vuelve a "Administrar sorteos", **entonces** ve un aviso con el avance (bloques publicados sobre el total) y el enlace al resumen del lote; al terminar, el resumen queda en su propia dirección, enlazada desde el aviso de publicación terminada, que ve **una sola vez quien inició el lote**, la primera vez que abre "Administrar sorteos" o la página del lote después de terminado (en cualquier sesión). No hay una pantalla con la lista de lotes: lo publicado se rastrea en el historial de cada sorteo (AC-8.11).
11. **AC-8.11** — **Dado** cualquier bloque publicado en lote, **cuando** el administrador consulta el historial del sorteo, **entonces** ve la publicación con la fecha y hora, el administrador y la indicación "Publicación de sorteos filtrados", igual que una publicación individual en lo demás ([001] RegistroCambio).
12. **AC-8.12** — **Dado** un navegador sin scripts, **cuando** el administrador filtra, confirma y publica el lote, **entonces** el recorrido completo funciona (NFR-003).

---

### Historia de usuario 9 (HU-09) — Eliminar un sorteo (Prioridad: P2)

Como administrador, quiero eliminar un sorteo desde el listado, sabiendo antes de confirmar qué se pierde, para quitar un sorteo cargado por error (por ejemplo, con un número equivocado) sin depender de la consola.

**Por qué esta prioridad**: es poco frecuente y hoy existe la alternativa de corregir el sorteo; pero sin ella un sorteo erróneo queda para siempre en el listado y en los filtros.

**Prueba independiente**: con un sorteo en Borrador sin jugadas y otro publicado con 3 jugadas de usuarios, un administrador elimina el primero con una confirmación simple; para el segundo, la confirmación le informa que está publicado y que se eliminan 3 jugadas, y le pide escribir el número del sorteo. Después comprueba como visitante que el sorteo publicado desapareció de los resultados y las estadísticas, y como administrador que ninguno de los dos figura en el listado, en los filtros ni en ningún historial.

**Escenarios de aceptación**:

1. **AC-9.1** — **Dado** el listado, **cuando** el administrador abre el menú de acciones ⋮ de un sorteo, **entonces** ve la opción "Eliminar sorteo" ([002] patrón de acciones por fila).
2. **AC-9.2** — **Dado** que el administrador eligió "Eliminar sorteo", **cuando** se muestra la página de confirmación, **entonces** ve el número y la fecha del sorteo, su estado, su revisión, y lo que se elimina: todas sus versiones de números y premios y su historial de cambios, y la cantidad de jugadas de usuarios de ese sorteo ("Se eliminan 3 jugadas de usuarios"), sin ningún dato de esas cuentas (Const. IV). También ve que la acción no se puede deshacer.
3. **AC-9.3** — **Dado** un sorteo con algún bloque publicado o en revisión, o con jugadas de usuarios, **cuando** se muestra la confirmación, **entonces** ve además "Este sorteo está publicado: desaparecerá de los resultados, los premios, las estadísticas y las comparaciones de jugadas" (si corresponde) y debe escribir el número del sorteo para habilitar "Eliminar sorteo"; si escribe otro número, ve "El número no coincide con el del sorteo." y no se elimina nada (RN-24).
4. **AC-9.4** — **Dado** la confirmación, **cuando** el administrador confirma, **entonces** vuelve al listado con los mismos filtros y página (o la última disponible), con el aviso "Se eliminó el sorteo N.º <n>.", y el sorteo ya no figura en el listado ni en los filtros.
5. **AC-9.5** — **Dado** un sorteo publicado eliminado, **cuando** un visitante o un usuario consulta los resultados, los premios, las estadísticas, el gráfico o sus jugadas en la siguiente consulta, **entonces** el sorteo no figura, las estadísticas se calculan sin él y las jugadas de ese sorteo ya no están en el historial del usuario; el usuario no recibe aviso (D-05). La dirección del sorteo eliminado responde como un sorteo inexistente.
6. **AC-9.6** — **Dado** un sorteo eliminado, **cuando** un administrador busca cualquier rastro de él en la aplicación (listado, filtros, historial de cambios, panel de revisión, publicaciones en lote), **entonces** no encuentra nada: la eliminación es completa y no deja registro ni copia de sus valores (RN-25). La única excepción es la lista de cargas: si el sorteo vino de un archivo, la carga, su resumen ("Sorteo <n>: creado") y el archivo original se conservan sin cambios (RN-24).
7. **AC-9.7** — **Dado** un sorteo que forma parte de una carga en curso o de una publicación en lote en curso, **cuando** el administrador intenta eliminarlo, **entonces** ve "El sorteo se está usando en una carga o en una publicación en curso. Inténtelo cuando termine." y no se elimina nada ([002] solo se eliminan entidades que ningún proceso usa).
8. **AC-9.8** — **Dado** un sorteo eliminado, **cuando** un administrador vuelve a crearlo a mano o lo carga desde un archivo con el mismo número, **entonces** se crea como un sorteo nuevo, sin las versiones ni el historial del eliminado ([001] RN-21 se aplica solo a los sorteos existentes).
9. **AC-9.9** — **Dado** que dos administradores confirman a la vez la eliminación del mismo sorteo, o que uno lo elimina mientras otro lo está publicando, **cuando** se procesan, **entonces** una sola operación tiene efecto y la otra recibe "El sorteo ya no existe." (o la publicación no se hace), sin datos a medio eliminar.

---

### Historia de usuario 10 (HU-10) — Eliminar varios sorteos a la vez (Prioridad: P2)

Como administrador, quiero eliminar de una vez los sorteos que marco en el listado, o todos los filtrados, para quitar lo cargado por error sin eliminarlos uno por uno (D-25).

**Por qué esta prioridad**: una extracción o una carga equivocada deja decenas de sorteos sin publicar; eliminarlos de a uno exige dos pantallas por sorteo.

**Prueba independiente**: con 5 sorteos en Borrador y 1 publicado, el administrador marca los 6 y elige "Eliminar los seleccionados"; la confirmación muestra que se eliminan 5 y que el publicado queda fuera con su motivo; al confirmar, el avance llega a 5 de 5 y el listado ya no muestra esos 5. Después filtra por un año y elige "Eliminar los ‹n› sorteos filtrados", que alcanza a todos los sorteos de ese año que no piden escribir su número, no solo a la página visible.

**Escenarios de aceptación**:

1. **AC-10.1** — **Dado** el listado, **cuando** el administrador lo ve, **entonces** cada sorteo tiene una casilla junto a su número ("Seleccionar el sorteo N.º ‹n›") y la barra de resultados ofrece "Eliminar los seleccionados" y "Eliminar los ‹n› sorteos filtrados" (secundarios), con los filtros vigentes; "Eliminar los seleccionados" sin ninguna casilla marcada vuelve al listado, con sus filtros, y el aviso "Seleccione al menos un sorteo para eliminar.".
2. **AC-10.2** — **Dado** una selección o los sorteos filtrados, **cuando** el administrador elige eliminarlos, **entonces** ve una confirmación y todavía no se eliminó nada ("Todavía no se eliminó nada.", NFR-010).
3. **AC-10.3** — **Dado** la confirmación, **cuando** se muestra, **entonces** ve cuántos sorteos se eliminan y cuántos quedan fuera, que la acción no se puede deshacer y lo que se elimina de cada uno (sus versiones y su historial de cambios), y la lista de los sorteos, paginada de a 50, con "Se elimina" o "Queda fuera: ‹motivo›"; quedan fuera los publicados, en revisión o con jugadas ("Está publicado, en revisión o tiene jugadas: se elimina uno por uno, desde su menú.") y los que se están usando en una carga o una publicación en curso (RN-27 a).
4. **AC-10.4** — **Dado** la confirmación, **cuando** el administrador elige "Eliminar ‹n› sorteos" (destructivo), **entonces** la eliminación queda en curso y el trabajador elimina los sorteos uno por uno, cada uno con todo lo que depende de él, igual que la eliminación individual (RN-24).
5. **AC-10.5** — **Dado** una eliminación en curso, **cuando** el administrador la mira, **entonces** ve el avance ("3 de 5 sorteos procesados"), que se actualiza solo cada 3 s con scripts y al recargar sin ellos.
6. **AC-10.6** — **Dado** una eliminación terminada, **cuando** el administrador la mira, **entonces** ve "Eliminación terminada. Sorteos eliminados: ‹n›. Sorteos que quedaron fuera: ‹m›." y solo la lista de los que quedaron fuera, con su motivo: no queda constancia de cuáles se eliminaron (RN-25).
7. **AC-10.7** — **Dado** una confirmación ya enviada, **cuando** se reenvía, **entonces** no cambia nada; **dado** un sorteo que cambió entre la confirmación y su turno (se publicó, se modificó o recibió jugadas), **cuando** le toca, **entonces** queda fuera con "Cambió después de la confirmación" (RN-27 c).
8. **AC-10.8** — **Dado** que ninguno de los sorteos elegidos se puede eliminar en lote, **cuando** se muestra la confirmación, **entonces** ve "Ninguno de estos sorteos se puede eliminar desde aquí." y no hay botón para confirmar.

---

### Casos límite (Edge Cases)

- **Archivo vacío o solo con encabezados**: no se puede cargar (RN-15); los demás archivos del lote siguen.
- **El mismo sorteo en dos archivos del mismo lote**: los archivos se procesan en el orden en que figuran en la revisión previa; el segundo reemplaza al primero como cualquier carga posterior, y la revisión previa advierte "El sorteo <n> figura también en <archivo>".
- **Un archivo con dos filas para el mismo sorteo, modalidad y categoría** ([002] RN-37): las dos filas se informan como error y esa categoría no se carga.
- **Datos del sorteo que no coinciden entre filas del mismo sorteo** (fecha o estado distintos): las filas del sorteo se informan como error y el sorteo no se carga.
- **Seis números distintos entre filas de una misma modalidad**: el bloque de números de esa modalidad no se carga y se informa el error.
- **Sorteo con fecha "No disponible" o "Sin determinar"**: si el sorteo ya existe, se usa la fecha registrada y se advierte; si no existe, no se carga, porque [001] exige una fecha para crear un sorteo (RN-01).
- **Sorteo existente con una fecha distinta en el archivo**: el sorteo no se carga y se informa "La fecha del archivo no coincide con la registrada" (RN-01, D-03); los demás sorteos del archivo se cargan.
- **Modalidad informada por el archivo que no es aplicable a un sorteo existente**: no se agrega ni se cargan sus datos; se advierte "La modalidad <nombre> no es aplicable a este sorteo" y los demás datos del sorteo se cargan (RN-02).
- **Premio Extra en un sorteo sin Primer Sorteo, La Segunda o Revancha aplicables**: no se agrega ([001] RN-13) y se informa por fila.
- **"Categoría de N aciertos"** (sorteos anteriores al 18/06/2024): no tiene lugar en las categorías de [001] RN-26; no se carga y se advierte (RN-04).
- **Bloque publicado "En revisión"**: el archivo crea una corrección en Borrador, igual que sobre un bloque publicado; la marca "En revisión" se mantiene hasta publicar la corrección ([001] RN-16).
- **Bloque con una versión en Borrador u Observado cargada a mano por otro administrador**: el archivo reemplaza siempre los valores de esa versión en preparación y el historial registra el valor anterior (RN-11 b). La revisión previa lo advierte: "Reemplaza un borrador en preparación".
- **La aplicación cambió entre la revisión previa y la confirmación** (otro administrador cargó o publicó el mismo sorteo): la carga se decide con el estado al confirmar, y el resumen final refleja lo que realmente ocurrió.
- **Dos administradores cargan archivos con el mismo sorteo a la vez**: una carga espera a la otra; ningún bloque termina con dos versiones en preparación ([001] modelo de versiones).
- **Sesión vencida mientras se revisa el lote**: al volver a ingresar, el administrador vuelve a "Cargar sorteo" con el aviso de [003] y debe elegir los archivos de nuevo (los de la revisión sin confirmar se descartan a los 60 minutos).
- **Un archivo con celdas que empiezan con `=`, `+`, `-` o `@` sin el apóstrofo de protección**: la fila se informa como error; nunca se interpreta como fórmula (RN-14).
- **El administrador pierde el permiso mientras carga**: la operación en curso se rechaza con la respuesta de [001] AC-2.12, sin carga parcial del archivo en proceso.
- **Fin de línea distinto de `\r\n`, codificación distinta de UTF-8 o marca BOM**: el archivo no se puede cargar (RN-15).
- (Ampliación) **Filtro por año combinado con un período de fechas**: se muestran los sorteos que cumplen los dos (la intersección); si no hay ninguno, AC-6.9.
- (Ampliación) **Filtros en la dirección con valores inválidos** (escritos a mano o de una dirección vieja): se informan junto al campo, como en AC-6.8, y no se aplica ningún filtro hasta corregirlos.
- (Ampliación) **Sorteo con bloques bloqueados y bloques listos**: en el listado figura "Con errores bloqueantes"; en la publicación en lote se publican sus bloques listos y quedan fuera solo los bloqueados (RN-23). Un sorteo puede quedar "Incompleto" después del lote.
- (Ampliación) **Premio Extra en el lote**: su bloque de premios se publica como cualquier otro; el público ve el conjunto de Premio Extra solo cuando Primer Sorteo, La Segunda y Revancha están publicados ([001] RN-20), aunque alguna de ellas haya quedado fuera del lote.
- (Ampliación) **Advertencia "fecha del sorteo posterior a la fecha actual"** ([001] RN-22) en el lote: se lista como cualquier advertencia y se publica solo con "Confirmo las advertencias listadas".
- (Ampliación) **Bloque "En revisión" sin corrección en Borrador**: no está pendiente; no entra en el lote ni lo cuenta la columna "Revisión" (la marca se quita desde el sorteo, [001] P-01).
- (Ampliación) **Lote muy grande** (por ejemplo, 500 sorteos sin filtros): se publica igual, con el avance de AC-8.10; cada bloque se publica por separado, de modo que si la publicación se interrumpe, lo publicado queda publicado y lo demás sigue en Borrador, y el resumen lo refleja.
- (Ampliación) **El administrador pierde el permiso durante la publicación en lote**: los bloques que faltan no se publican y el resumen lo informa; los ya publicados quedan publicados.
- (Ampliación) **Eliminar el sorteo que se está mirando en otra pestaña**: cualquier acción posterior sobre él responde "El sorteo ya no existe." y vuelve al listado.
- (Ampliación) **Eliminar un sorteo cuyos datos vinieron de una carga**: la carga y sus archivos se conservan en la lista de cargas, y su resumen sigue mostrando el resultado que tuvo ese sorteo en su momento.
- (Ampliación) **Jugada de un sorteo eliminado que el usuario está editando**: al guardar, recibe la respuesta de jugada inexistente de [001] (404 idéntico).

---

## Requisitos (Requirements) *(obligatorio)*

### Requisitos funcionales (Functional Requirements)

**Navegación (HU-03)**

- **FR-001**: El enlace "Administración" del menú DEBE llevar a una pantalla de entrada con dos opciones de igual apariencia: "Administrar sorteos" y "Administrar permisos".
- **FR-002**: "Administrar sorteos" DEBE mostrar el listado de sorteos de [001] y los botones "Extraer sorteo" y "Cargar sorteo" con la misma variante visual. El enlace "Extracción histórica de sorteos" se retira de esa pantalla.
- **FR-003**: "Extraer sorteo" DEBE llevar a la pantalla de Extracción histórica de [002], sin cambios en su funcionamiento.
- **FR-004**: "Cargar sorteo" DEBE llevar a una pantalla con la subida de archivos CSV y, como alternativa, la carga manual de [001].
- **FR-005**: Todas las pantallas de Administración DEBEN mostrar la ruta de navegación con sus niveles ([003] HU-05).

**Carga de archivos (HU-01)**

- **FR-006**: El administrador DEBE poder elegir uno o varios archivos CSV en una misma operación.
- **FR-007**: Antes de guardar, el sistema DEBE mostrar una revisión previa por archivo (AC-1.2) sin modificar ningún dato de la aplicación.
- **FR-008**: El sistema DEBE aceptar archivos de las versiones 1.0, 2.0 y 3.0 del contrato de [002] y aplicar a cada uno la gramática de su versión ([002] RN-44).
- **FR-009**: Cada archivo DEBE procesarse de forma independiente: el fallo de un archivo no impide cargar los demás, y al final se informa el resultado de cada uno con su motivo.
- **FR-010**: Dentro de un archivo, el sistema DEBE cargar todo lo que pueda interpretar según RN-01 a RN-14 e informar cada fila no interpretada con su número y su motivo.
- **FR-011**: Todo bloque cargado DEBE quedar en Borrador u Observado (RN-12); el sistema NUNCA publica automáticamente.
- **FR-012**: La carga DEBE escribir en la misma información de resultados que usan las consultas públicas, las estadísticas y las comparaciones de [001], sin información paralela que esas pantallas deban leer aparte.
- **FR-013**: Cuando el sorteo ya existe, los valores del archivo DEBEN reemplazar a los existentes según RN-11, sin borrar ninguna versión anterior; los datos publicados que el archivo no trae (`No disponible`) se conservan en la versión nueva.
- **FR-014**: Reenviar la misma confirmación DEBE devolver el resultado de la carga ya hecha sin repetirla ([003] FR-031), y cargar valores idénticos a los de la versión más reciente NO DEBE crear versiones nuevas (RN-16).
- **FR-015**: El sistema DEBE conservar cada carga con su fecha y hora, el administrador, los archivos (nombre, tamaño, versión del contrato y **su contenido tal como se subió**, sin modificarlo) y el resultado por archivo y por sorteo, y mostrar la lista de cargas en "Cargar sorteo", desde donde se descarga cada archivo con su nombre original (AC-5.4). Los archivos de una revisión previa que no se confirma se descartan a los 60 minutos.
- **FR-016**: El sistema DEBE rechazar, con un motivo claro y antes de procesar el lote, los archivos de más de 5 MB y los lotes de más de 20 archivos o de más de 50 MB en total (D-02).
- **FR-017**: Si la carga de un lote no termina dentro de la misma solicitud, la pantalla DEBE mostrar el avance por archivo y permitir que el administrador se vaya y vuelva a consultar el resumen, igual que las extracciones de [003] HU-03.

**Revisión y publicación (HU-02)**

- **FR-018**: El panel de revisión de [001] DEBE mostrar, para todo bloque cargado desde un archivo, el origen y los metadatos de RN-10.
- **FR-019**: Para todo bloque que reemplaza valores publicados, el panel DEBE mostrar el valor publicado vigente junto al nuevo y destacar los cambios.
- **FR-020**: Publicar un bloque cargado desde un archivo DEBE exigir las mismas condiciones de [001] RN-17, más la confirmación expresa de la advertencia "Se pierde un dato publicado" de RN-11 cuando corresponda.

**Permisos (HU-04)**

- **FR-021**: "Administrar permisos" DEBE listar las cuentas con permiso de administrador por su correo y permitir otorgar el permiso a una cuenta existente ingresando su correo.
- **FR-022**: El administrador DEBE poder quitar el permiso a cualquier administrador, incluido él mismo, previa página de confirmación, siempre que se respete RN-18.
- **FR-023**: El permiso DEBE verificarse en el servidor en cada consulta y cada envío: una cuenta que pierde el permiso no accede a ninguna función de administración desde su siguiente consulta, aunque tenga la sesión abierta.
- **FR-024**: Cada otorgamiento y cada quita DEBEN quedar en un historial de solo agregado (RN-19), visible en "Administrar permisos".

**Trazabilidad (HU-05)**

- **FR-025**: Cada versión cargada desde un archivo DEBE conservar el nombre del archivo, la carga a la que pertenece, la versión del contrato y, por dato, la procedencia, las discrepancias, las observaciones y la marca de dato sin corroborar o calculado (RN-10).
- **FR-026**: El historial de cambios del sorteo DEBE registrar cada carga desde archivo con la acción, la fecha y hora, el autor, el archivo, el valor anterior y el valor nuevo (AC-5.1, AC-5.2).

**Dos interfaces ([003])**

- **FR-027**: Las pantallas nuevas (Administración, Cargar sorteo con su revisión, resumen y lista de cargas, y Administrar permisos) y los cambios en "Administrar sorteos" DEBEN existir en las dos interfaces de [003] con el mismo contenido, comportamiento, textos y nombres accesibles, de modo que un mismo recorrido de prueba sirva para ambas.
- **FR-028**: Cada operación nueva DEBE autorizarse en el servidor, sin depender de la interfaz que la presente ([003], Const. IV).
- **FR-029**: Todo texto visible nuevo DEBE agregarse al catálogo de textos de [003]; los existentes que no cambian conservan su redacción.

**Páginas y filtros (HU-06, ampliación)**

- **FR-030**: "Administrar sorteos" DEBE mostrar los sorteos por páginas de 50, con el total de sorteos que coinciden, el rango que se muestra y la navegación entre páginas (RN-21).
- **FR-031**: El listado DEBE poder filtrarse por año, número de sorteo (desde y hasta), fecha del sorteo (desde y hasta), estado de completitud ([001] RN-19, con "No publicados" por defecto y "Todos", D-24) y situación de revisión (RN-22), combinados entre sí; los filtros y la página DEBEN conservarse en la dirección, al cambiar de página, al volver desde un sorteo y al recargar.
- **FR-032**: Los filtros inválidos DEBEN informarse junto al campo, con el mismo texto en las dos interfaces, sin aplicar ningún filtro hasta corregirlos.

**Revisión en el listado (HU-07, ampliación)**

- **FR-033**: El listado DEBE mostrar, por sorteo, la columna "Revisión" con su situación y la cantidad de bloques afectados, calculada en cada consulta con los mismos controles que se aplican al publicar (RN-22).

**Publicación en lote (HU-08, ampliación)**

- **FR-034**: El listado DEBE ofrecer "Publicar sorteos filtrados", aplicable a todos los sorteos que cumplen los filtros vigentes.
- **FR-035**: Antes de publicar, el sistema DEBE mostrar una página de confirmación, sin modificar nada, con lo que se publicaría, lo que queda fuera con su motivo y las advertencias, y exigir la confirmación del cotejo con la fuente y, para publicar los bloques con advertencias, la de "Confirmo las advertencias listadas" (RN-23).
- **FR-036**: El sistema DEBE publicar solo las versiones que figuraron en la confirmación y que siguen sin cambios y cumplen [001] RN-17 al publicarse; cada bloque se publica por separado y con el mismo efecto y el mismo registro que una publicación individual.
- **FR-037**: El sistema DEBE mostrar al terminar un resumen del lote (publicados y fuera, con motivo) en su propia dirección y, mientras el lote está en curso, un aviso con el avance y el enlace al resumen en "Administrar sorteos"; no se agrega una pantalla con la lista de lotes. Reenviar la confirmación NO DEBE publicar dos veces ([003] FR-031).

**Eliminación (HU-09, ampliación)**

- **FR-038**: Cada sorteo del listado DEBE tener la acción "Eliminar sorteo" en su menú ⋮, con una página de confirmación que informe lo que se elimina (versiones, historial, cantidad de jugadas, si está publicado) y, para un sorteo publicado, en revisión o con jugadas, exija escribir su número (RN-24).
- **FR-039**: Al confirmar, el sistema DEBE eliminar el sorteo con sus modalidades, versiones, historial de cambios, orígenes de carga y las jugadas de usuarios de ese sorteo, en una sola operación que se completa entera o no se hace, y rechazarla si el sorteo forma parte de una carga o una publicación en lote en curso.
- **FR-040**: La eliminación NO DEBE dejar registro ni copia de los datos del sorteo eliminado (RN-25).
- **FR-042**: El listado DEBE ofrecer una casilla por sorteo y las acciones "Eliminar los seleccionados" y "Eliminar los ‹n› sorteos filtrados", que preparan una eliminación en lote sin eliminar nada y llevan a su confirmación (D-25, AC-10.1, AC-10.2).
- **FR-043**: La eliminación en lote DEBE alcanzar a los sorteos marcados o a **todos** los que cumplen los filtros (no solo la página visible) y eliminar solo los que no exigen escribir su número (RN-24, RN-27 a); los demás quedan fuera con su motivo.
- **FR-044**: Al confirmar, el trabajador `procesar_cargas` DEBE eliminar cada sorteo en su propia transacción y siempre con la eliminación individual (FR-039), solo si no cambió desde la confirmación (RN-27 c), y mostrar el avance y el resumen (AC-10.5, AC-10.6).
- **FR-045**: La eliminación en lote NO DEBE guardar cuáles sorteos se eliminaron, solo cuántos (RN-25).
- **FR-041**: Las pantallas y operaciones de HU-06 a HU-10 DEBEN cumplir FR-027 a FR-029 (dos interfaces, autorización en el servidor, catálogo de textos).

### Requisitos de calidad (no funcionales)

- **NFR-001 (Accesibilidad)**: Las pantallas nuevas y modificadas cumplen [003] NFR-001 y NFR-002 (WCAG 2.2 AA, contraste, foco visible, uso con teclado y lector de pantalla), sin incidencias críticas ni graves en la revisión automática.
- **NFR-002 (Adaptabilidad)**: Uso completo desde 360 px, sin desplazamiento horizontal; las listas de errores por fila y los resúmenes se leen en tarjetas en pantallas angostas ([003] NFR-003).
- **NFR-003 (Mejora progresiva)**: La elección de varios archivos, la revisión, la carga, el resumen y la gestión de permisos funcionan sin scripts ([003] NFR-007).
- **NFR-004 (Respuesta)**: La revisión previa de un archivo anual habitual (≈ 1,1 MB) se muestra en 30 segundos o menos; toda acción muestra una respuesta visible en menos de 100 ms ([003] NFR-005).
- **NFR-005 (Seguridad)**: Las pantallas de esta spec no se guardan en el navegador ni en intermediarios (`no-store`, [001]); los archivos subidos se tratan como datos, nunca como instrucciones, ninguna celda se interpreta como fórmula (RN-14), y la descarga de un archivo conservado solo la pueden hacer los administradores y se entrega como descarga de CSV, nunca para mostrarse como página.
- **NFR-006 (Exactitud)**: Ningún valor desconocido se guarda como 0 ni como vacante; los importes se guardan con precisión decimal exacta, sin redondeos (Const. VIII y IX).
- **NFR-007 (Aislamiento de la extracción)**: La extracción de [002] sigue sin escribir en resultados ni en jugadas ([002] RN-41); la carga es siempre una acción separada y expresa de un administrador.
- **NFR-008 (Localización)**: Textos en español de Argentina con tratamiento neutro ([003] D-01); fechas dd/mm/aaaa, horas HH:MM e importes $ 1.234,56 (Const. VII).
- **NFR-009 (Respuesta del listado, ampliación)**: Con 1.000 sorteos cargados, cada página del listado, con o sin filtros y con la columna "Revisión", se muestra en 2 segundos o menos; la página de confirmación de un lote de 500 sorteos, en 15 segundos o menos.
- **NFR-010 (Confirmaciones destructivas, ampliación)**: La eliminación y la publicación en lote se hacen siempre en dos pasos (consulta de confirmación que no modifica nada y envío confirmado), nunca con un solo clic ni con una consulta que solo lee ([002] patrón de eliminación).

### Reglas de carga y de permisos

Estado: **Aprobada** = surge directamente del pedido, de la Constitución o de una spec aprobada, o la aprobó expresamente el responsable del proyecto (Clarifications, 25/11/2026). Ninguna regla queda en estado "Propuesta".

Correspondencia de nombres: en el CSV ([002] D-15) → en [001]: `Tradicional` → Tradicional – Primer Sorteo; `La Segunda` → Tradicional – La Segunda; `Revancha` → Revancha; `Siempre Sale` → Siempre Sale; `Pozo Extra` → Premio Extra. Los nombres de la versión 1.0 se toman de su gramática (ver Dependencias).

| ID | Regla | Estado | Historias |
|----|-------|--------|-----------|
| RN-01 | **Identificación del sorteo**: un sorteo se identifica por `sorteo_numero` ([001] RN-11). Para **crear** un sorteo hace falta además una fecha válida (`AAAA-MM-DD`), porque [001] RN-12 exige una única fecha. Si la fecha es `No disponible` o `Sin determinar`: en un sorteo existente se conserva la fecha registrada y se advierte; en uno nuevo, el sorteo no se carga y se informa "Sin fecha: no se puede crear el sorteo". Si el sorteo existe con una fecha distinta de la del archivo, el sorteo no se carga y se informa "La fecha del archivo no coincide con la registrada"; la fecha registrada no cambia (D-03). | Aprobada (fecha distinta: D-03; resto: 25/11/2026) | HU-01 |
| RN-02 | **Modalidades aplicables**: un sorteo nuevo se crea con las modalidades que el archivo informa (al menos una fila con categoría distinta de `No disponible`). En un sorteo existente, las modalidades aplicables no cambian: una modalidad informada que no figura como aplicable no se agrega, sus datos no se cargan y se advierte "La modalidad <nombre> no es aplicable a este sorteo" (el administrador la marca a mano si corresponde y vuelve a cargar el archivo); las que el archivo no informa no se quitan. En un sorteo nuevo, Premio Extra solo se agrega si Primer Sorteo, La Segunda y Revancha son aplicables ([001] RN-13). Una modalidad con la observación "No informada por las fuentes" no se agrega ni se modifica. | Aprobada (sorteo existente: clarify; resto: 25/11/2026) | HU-01 |
| RN-03 | **Números**: los seis números de una modalidad con extracción propia se cargan solo si los seis son válidos (`00`–`45`, distintos y en orden ascendente) e iguales en todas las filas de esa modalidad. Si alguno es `No disponible` o `Sin determinar`, el bloque de números de esa modalidad no se carga (conserva su estado actual) y se advierte ("Números no disponibles: no se cargan" o "Números sin determinar: no se cargan"). Si los seis son válidos pero el archivo informa una discrepancia de números (en las versiones 2.0 y 3.0 la columna trae el valor de la fuente de mayor prioridad), se carga ese valor con el bloque Observado (RN-12). Los números de Pozo Extra (`numeros_pozo_extra`) no se cargan, porque [001] los deriva de las otras extracciones (RN-15 y RN-31). Si no coinciden con los que se derivan de los números cargados, se advierte. | Aprobada (`Sin determinar`: clarify; resto: 25/11/2026) | HU-01 |
| RN-04 | **Categorías**: `Primer Premio`, `Segundo Premio` y `Tercer Premio` → las de Tradicional – Primer Sorteo y La Segunda; `Premio Revancha` → la única de Revancha; `Categoría ganadora` → la de Siempre Sale y la de Premio Extra ([001] RN-26). `Categoría de N aciertos` no tiene lugar en [001] y no se carga (advertencia). Una categoría que no pertenece a la modalidad es un error de fila. Una categoría que el archivo no trae queda "no disponible". | Aprobada (25/11/2026) | HU-01 |
| RN-05 | **Aciertos**: en Siempre Sale, el valor `0`–`6` de la categoría ganadora se carga como cantidad de aciertos de la categoría ganadora; en Premio Extra, `6`, `5` o `4` se cargan como esa cantidad y `Sin ganadores` como la indicación "sin ganadores" ([001] RN-26). En las categorías de aciertos fijos se verifica que el valor coincida (6, 5, 4; 6 en Revancha) y, si no, se advierte. Un valor fuera de lo que permite [001] RN-22 queda "no disponible" y el bloque Observado. | Aprobada (25/11/2026) | HU-01 |
| RN-06 | **Ganadores**: un entero ≥ 0 se carga tal cual; `No disponible` queda "no disponible"; `Sin determinar` queda "no disponible" con el bloque Observado. Nunca se convierte en 0. | Aprobada (25/11/2026) | HU-01 |
| RN-07 | **Importes**: `pozo_destinado` → importe destinado a la categoría; `importe_individual` → importe individual por ganador; con dos decimales y sin redondeo. `No disponible` queda "no disponible"; `Sin determinar` queda "no disponible" con el bloque Observado. El pozo vacante o acumulado de [001] queda "no disponible", porque ninguna versión del contrato lo publica ([002] D-22). **Valores calculados por la extracción** (tramo `Calculado` en `procedencia`: pozo destinado = importe individual × ganadores, e importe individual `0.00` de una vacante) se cargan **como valores comunes**, en las mismas columnas. Al publicarse, el público los ve igual que un valor publicado. La marca "Calculado: <cálculo>" se conserva con el dato (RN-10) y solo la ven los administradores (D-01: excepción aprobada a [001] RN-27 y a Const. VIII). Solo se cargan como valores comunes `pozo_destinado` con `Calculado: importe individual × ganadores` e `importe_individual` con `Calculado: sin ganadores`; cualquier otro valor `Calculado` en una columna que se carga queda "no disponible" y se advierte "{dato}: el valor fue calculado de una forma no prevista y no se carga". | Aprobada (calculados: D-01; otros cálculos: 25/11/2026, `/speckit-analyze` G2; resto: 25/11/2026) | HU-01, HU-02 |
| RN-08 | **Estado del pozo**: `estado_pozo` no se guarda como dato propio, porque [001] lo deriva de la cantidad de ganadores; se usa para verificar coherencia. `Vacante` con ganadores distintos de 0, o `Con ganadores` con 0 ganadores, es una advertencia. `Pendiente` deja los datos de la fila como "no disponible". | Aprobada (25/11/2026) | HU-01 |
| RN-09 | **Fuente del bloque**: la fuente registrada de cada bloque ([001] RN-17 b) se arma con los nombres de las fuentes que figuran en la `procedencia` de sus datos, y su fecha de consulta es la más reciente de esos tramos. Si ningún dato del bloque tiene procedencia, el bloque queda sin fuente y no se puede publicar hasta que un administrador la registre, como en [001]. | Aprobada (clarify) | HU-01, HU-02 |
| RN-10 | **Metadatos conservados**: con cada versión cargada se guardan, sin interpretarlos como valores, `procedencia`, `discrepancias`, `observaciones` y `datos_sin_corroborar` de cada fila, el `sorteo_estado`, `sorteo_motivos`, `sorteo_combina_fuentes` y `sorteo_sin_corroborar` del sorteo, el nombre del archivo y la versión del contrato. Solo los ven los administradores; las pantallas públicas no cambian. | Aprobada (pedido § 2, HU-E) | HU-02, HU-05 |
| RN-11 | **Reemplazo**: para cada bloque (números o premios de una modalidad) con algún dato cargable: (a) si es idéntico a la versión más reciente, no cambia nada ("Sin cambios"); (b) si hay una versión en Borrador u Observado, cualquiera sea su origen (carga manual, corrección o archivo anterior), sus valores se reemplazan siempre por los del archivo, el historial registra los anteriores y la revisión previa lo advierte ("Reemplaza un borrador en preparación"); (c) si solo hay una versión publicada (o "En revisión"), se crea una corrección en Borrador con el motivo "Carga desde el archivo <nombre>", y el público sigue viendo la publicada hasta que la corrección se publica ([001] RN-23); (d) si no existe, se crea en Borrador. Un bloque cuyos datos son todos `No disponible` no genera versión. **Datos que el archivo no trae**: si un dato figura `No disponible` en el archivo y la versión publicada vigente lo tiene, la versión nueva conserva el valor publicado, con la marca "Conservado de la versión anterior" (solo para administradores); el archivo reemplaza únicamente los datos que trae. Si, aun así, la versión que se va a publicar deja "no disponible" un dato que la publicada tenía (por ejemplo, un dato `Sin determinar` que el administrador no completó al resolver la observación), publicarla exige confirmar la advertencia "Se pierde un dato publicado: <dato>". | Aprobada (pedido § 3 y § 6.1; reemplazo de borradores y conservación de datos publicados: clarify) | HU-01, HU-02 |
| RN-12 | **Observado al cargar**: un bloque de premios con algún dato `Sin determinar`, un bloque (de números o de premios) con una discrepancia entre fuentes o con un valor rechazado por [001] RN-22 se carga Observado, con un motivo que nombra cada dato y, si las hay, los valores de cada fuente. No se puede publicar hasta resolver la observación ([001] RN-16). Un sorteo "Con inconsistencias" sin datos `Sin determinar` se carga en Borrador, con la advertencia. Un dato sin corroborar (`datos_sin_corroborar`, `sorteo_sin_corroborar`) no deja el bloque Observado: queda en Borrador, con la marca "Sin corroborar" en el panel de revisión y una advertencia en la revisión previa y en el resumen. | Aprobada (pedido HU-D; sin corroborar: clarify; resto: 25/11/2026) | HU-01, HU-02 |
| RN-13 | **Sorteos "No recuperado"**: no crean ni modifican nada; el resumen los informa con sus motivos. | Aprobada (pedido HU-C; 25/11/2026) | HU-01 |
| RN-14 | **Errores de fila** (la fila se descarta y se informa con su número y motivo): cantidad de columnas distinta del encabezado; columna de valor vacía ([002] RN-36); valor que no corresponde a los valores posibles de su columna; `version_contrato` distinta de la del archivo; fila repetida para el mismo sorteo, modalidad y categoría; celda que empieza con `=`, `+`, `-`, `@`, tabulación o retorno de carro sin el apóstrofo de protección. El apóstrofo de protección se quita antes de interpretar la celda. | Aprobada (25/11/2026) | HU-01 |
| RN-15 | **Motivos por los que un archivo no se puede cargar** (lista cerrada): (1) no es un archivo `.csv`; (2) supera el tamaño máximo (FR-016); (3) no está en UTF-8 o tiene marca BOM; (4) el fin de línea no es `\r\n`; (5) está vacío o solo tiene encabezados; (6) el encabezado no corresponde a ninguna versión del contrato; (7) la versión del contrato de las filas no es 1.0, 2.0 ni 3.0, o no coincide con el encabezado; (8) ninguna fila se pudo interpretar. Cualquier otro problema se informa por fila o por sorteo. | Aprobada (pedido HU-C; 25/11/2026) | HU-01 |
| RN-16 | **Idempotencia**: reenviar la misma confirmación no repite la carga; cargar un archivo cuyos valores ya coinciden con la versión más reciente de cada bloque deja "Sin cambios" y no crea versiones ni registros de cambio de valores. | Aprobada (pedido § 3) | HU-01 |
| RN-17 | **Orden dentro del lote**: los archivos de un lote se procesan en el orden de la revisión previa; si un sorteo figura en más de uno, el posterior reemplaza al anterior según RN-11. | Aprobada (clarify) | HU-01 |
| RN-18 | **Al menos un administrador**: ninguna operación (pantalla o consola) puede dejar la aplicación sin cuentas con permiso de administrador, tampoco dos quitas simultáneas. | Aprobada (pedido § 6.7) | HU-04 |
| RN-19 | **Historial de permisos**: cada otorgamiento y cada quita registran fecha y hora, autor (cuenta o "consola"), cuenta afectada y acción. El historial es de solo agregado. | Aprobada (pedido HU-A; visibilidad en pantalla: 25/11/2026) | HU-04 |
| RN-20 | **Enmienda de [001] RN-37**: el permiso de administrador sigue sin poder obtenerse por el registro público, y desde esta feature también lo otorga o lo quita cualquier administrador desde "Administrar permisos". El primer administrador se sigue creando por consola. | Aprobada (pedido § 1) | HU-04 |
| RN-21 | **Páginas y filtros**: 50 sorteos por página, del más reciente al más antiguo (fecha del sorteo y, a igual fecha, número). Filtros: año (los años con sorteos), número desde/hasta, fecha desde/hasta (`AAAA-MM-DD` o `dd/mm/aaaa`, [002]), estado ([001] RN-19) y revisión (RN-22); todos opcionales, combinados con "y", con los extremos incluidos. El estado vale "No publicados" por defecto y admite "Todos" (D-24). Cambiar un filtro vuelve a la página 1; una página inexistente muestra la última. Los filtros solo cambian lo que se muestra: no modifican datos. | Aprobada (ampliación 26/11/2026; tamaño de página y filtros adicionales "estado" y "revisión": propuesta del pedido "etc.") | HU-06 |
| RN-22 | **Situación de revisión de un sorteo** (se calcula en cada consulta, no se guarda), considerando solo los bloques **pendientes** (con una versión en Borrador u Observado, incluidas las correcciones de un bloque publicado): **Con errores bloqueantes** si algún bloque pendiente está Observado o tiene un error bloqueante de [001] RN-22 (incluida la falta de fuente); si no, **Requiere publicación individual** si alguno perdería un dato publicado (RN-11: la publicación en lote lo deja fuera, RN-23 a); si no, **Con advertencias** si alguno tiene advertencias de [001] RN-22 o datos "Sin corroborar" (RN-12); si no, **Listo para publicar** si hay al menos un bloque pendiente; si no, **Sin pendientes**. Se muestra con la cantidad de bloques en esa situación. Los controles son los mismos que aplica la publicación (individual o en lote), de modo que el listado y la publicación nunca discrepan. | Aprobada (ampliación 26/11/2026) | HU-07, HU-08 |
| RN-23 | **Publicación de los sorteos filtrados**: alcanza a todos los bloques pendientes de los sorteos que cumplen los filtros. (a) **Quedan fuera**, listados con su motivo antes de confirmar: los Observados, los que tienen un error bloqueante de [001] RN-22 y los que perderían un dato publicado (RN-11: se publican uno por uno, desde el sorteo). (b) Los bloques con advertencias ([001] RN-22 o "Sin corroborar") se publican solo si el administrador marca "Confirmo las advertencias listadas", con todas las advertencias a la vista; si no la marca, quedan fuera. (c) El cotejo con la fuente ([001] RN-17 e) se confirma **una vez** para todo el lote y es obligatorio. (d) Se publican solo las versiones mostradas en la confirmación: una versión que cambió, se reemplazó o dejó de cumplir [001] RN-17 al momento de publicar queda fuera ("Cambió después de la confirmación"). (e) Cada bloque se publica por separado, con el mismo efecto y registro que una publicación individual ([001] RN-17, RN-23, RN-24), más la indicación "Publicación de sorteos filtrados" y la referencia al lote. (f) Reenviar la confirmación no publica dos veces. (g) Sin filtros, el lote alcanza a todos los sorteos y la confirmación lo advierte de forma destacada, con la cantidad de sorteos (clarify 26/11/2026). | Aprobada (D-06, D-07: 26/11/2026) | HU-08 |
| RN-24 | **Eliminación de un sorteo**: se puede eliminar **cualquier** sorteo (D-04), salvo mientras forma parte de una carga o de una publicación en lote en curso. Se eliminan en una sola operación el sorteo, sus modalidades, sus versiones de números y premios, sus registros de cambios, sus orígenes de carga y **las jugadas de usuarios de ese sorteo** (D-05), sin aviso a los usuarios. La confirmación informa lo que se elimina y la cantidad de jugadas (nunca de qué cuentas); si el sorteo tiene algún bloque publicado o en revisión, o jugadas, exige escribir su número. Después de eliminarlo, su número queda libre para crear o cargar un sorteo nuevo. Las cargas, sus resúmenes (incluida la línea del sorteo eliminado) y sus archivos originales no se eliminan ni se modifican (clarify 26/11/2026). | Aprobada (D-04, D-05: 26/11/2026) | HU-09 |
| RN-25 | **Sin registro de eliminaciones**: eliminar un sorteo borra todo lo relacionado con él (RN-24) y no guarda ningún registro de la eliminación ni copia de sus valores; no existe una pantalla de sorteos eliminados. Las jugadas eliminadas tampoco dejan rastro. Excepción: las cargas de archivos se conservan como están (RN-24). Desviación de Const. IX (trazabilidad) que el plan debe registrar en su verificación de la Constitución. | Aprobada (`/speckit-clarify` 26/11/2026) | HU-09 |
| RN-26 | **Enmiendas de [001]** de la ampliación: (a) [001] RN-08 ("la jugada permanece en el historial") deja de cumplirse cuando un administrador elimina el sorteo de la jugada (RN-24); (b) [001] RN-17 (d) y (e) se cumplen en el lote con una sola confirmación del cotejo para todos los bloques y una sola confirmación de las advertencias listadas (RN-23); (c) [001] RN-23 ("una corrección no borra la información anterior") se mantiene para las correcciones, pero no impide eliminar el sorteo completo, que no deja registro (RN-25). | Aprobada (D-05, D-07: 26/11/2026) | HU-08, HU-09 |
| RN-27 | **Eliminación de varios sorteos** (D-25): (a) alcanza a los sorteos marcados o a todos los filtrados; se eliminan solo los que no exigen escribir su número (RN-24: sin bloques publicados ni en revisión y sin jugadas) y que ningún proceso usa; los demás quedan fuera con su motivo, listados antes de confirmar. (b) Se confirma una vez, con el efecto a la vista (cantidad, irreversible, qué se elimina de cada uno). (c) Se elimina solo lo que se vio en la confirmación: un sorteo cuyas versiones, modalidades o jugadas cambiaron queda fuera ("Cambió después de la confirmación"). (d) Cada sorteo se elimina por separado, con la misma operación y el mismo efecto que la eliminación individual (RN-24, RN-25), y la eliminación en lote guarda solo cuántos se eliminaron. (e) Reenviar la confirmación no repite nada; sin confirmar, vence a los 60 minutos, como el lote de publicación. | Aprobada (D-25: 12/12/2026) | HU-10 |

### Entidades clave (Key Entities)

- **Carga de archivos**: operación de un administrador sobre un lote. Atributos: administrador, fecha y hora de inicio y fin, estado (en revisión, en curso, terminada) y resultado por archivo.
- **Archivo cargado**: uno de los archivos del lote. Atributos: nombre, tamaño, contenido original (sin modificar, descargable por los administradores; temporal mientras la carga está en revisión), versión del contrato, cantidad de filas y de sorteos, resultado ("Cargado", "Cargado con advertencias", "No se pudo cargar" con motivo), errores por fila, advertencias y resultado por sorteo (creado, reemplazado, sin cambios, no cargado y por qué).
- **Origen de una versión**: vínculo entre una versión de números o de premios de [001] y el archivo del que proviene, con los metadatos de RN-10 por dato y la marca "Conservado de la versión anterior" en los datos que se tomaron de la versión publicada (RN-11). Las pantallas públicas no lo leen.
- **Sorteo, modalidad, versión de números, versión de premios, categoría de premio, registro de cambios**: las de [001], sin entidades paralelas. La carga crea o modifica estas mismas entidades.
- **Cambio de permiso**: registro de solo agregado de cada otorgamiento o quita (RN-19).
- **Publicación en lote** (ampliación): operación de un administrador sobre los sorteos filtrados. Atributos: administrador, fecha y hora de inicio y fin, filtros aplicados, estado (en curso, terminada), si se confirmaron las advertencias, y por bloque la versión mostrada en la confirmación y su resultado (publicado o fuera, con motivo).
- **Situación de revisión** (ampliación): valor derivado por sorteo (RN-22); no se guarda.

### Dependencias

| Funcionalidad | Depende de | Motivo |
|---------------|------------|--------|
| Toda la feature | [001] permiso de administrador y respuestas ante accesos no permitidos | Acceso (AC-3.6) |
| Carga | [001] modelo de sorteos, versiones, estados (RN-16), publicación (RN-17), correcciones (RN-23) y controles (RN-22) | Destino de los datos |
| Carga | [002] contrato del CSV v3.0 y gramáticas de las versiones 1.0 y 2.0 | Lectura. `csv.md` solo describe la 1.0 y la 2.0 por diferencia con la 3.0 (columnas `se_acumula_segun_fuente` e `importe_trasladado`, valores de `modalidad`, `pozo_destinado` e `importe_individual` anteriores a D-15 y D-16, y ausencia de `numeros_pozo_extra` en la 1.0). El plan debe reconstruirlas con certeza a partir del historial y de archivos guardados; si alguna regla no puede reconstruirse, se consulta al responsable. |
| Extraer sorteo | [002] pantalla de Extracción histórica | Se reutiliza sin cambios |
| Pantallas | [003] catálogo de textos, componentes, ruta de navegación, convivencia de interfaces, envíos repetidos (FR-031) y sesión vencida | Presentación y comportamiento comunes |
| Permisos | Comandos de consola de [001] | Se conservan y aplican RN-18 y RN-19 |
| Revisión y publicación en lote (ampliación) | [001] controles de RN-22, condiciones de RN-17, correcciones de RN-23 y RN-24; [004] RN-11 y RN-12 | Mismos controles que la publicación individual |
| Eliminación (ampliación) | [001] jugadas (RN-08) y registro de cambios; [002] patrón de acciones por fila y eliminación con confirmación | Efecto sobre jugadas e historial; presentación |
| Filtros (ampliación) | [002] campos de fecha; [003] componentes, formularios, convivencia de interfaces | Presentación y comportamiento comunes |

---

## Criterios de éxito (Success Criteria) *(obligatorio)*

### Resultados medibles (Measurable Outcomes)

- **SC-001**: Un administrador que nunca usó la función hace el recorrido completo (Administración → Administrar sorteos → Extraer → descargar → Cargar sorteo → revisar → publicar un sorteo) sin ayuda en 10 minutos o menos, sin contar la espera de la extracción.
- **SC-002**: Al comparar 20 sorteos elegidos al azar de un archivo anual válido con lo que muestra la revisión después de cargarlo, el 100 % de los números, ganadores e importes coincide con el archivo.
- **SC-003**: Con un archivo de prueba que contiene cada estado (`No disponible`, `No corresponde`, `Sin determinar`, `Sin ganadores`, vacante), ningún valor desconocido aparece como 0 ni como vacante después de la carga, ni en la revisión ni, tras publicar, en las pantallas públicas.
- **SC-004**: Cargar dos veces el mismo archivo crea cero versiones nuevas la segunda vez.
- **SC-005**: En un lote de 5 archivos con 1 dañado, los 4 válidos quedan cargados y el resumen final nombra el archivo dañado con su motivo, en el 100 % de los intentos.
- **SC-006**: Antes de publicar, ningún valor cargado desde un archivo es visible para un visitante; después de publicar, el sorteo aparece en resultados, premios, estadísticas y comparación de jugadas en la siguiente consulta, sin otros pasos.
- **SC-007**: En el 100 % de los intentos de dejar la aplicación sin administradores (pantalla, consola o dos quitas simultáneas), la operación se rechaza con su motivo.
- **SC-008**: La revisión previa de un archivo anual habitual (≈ 1,1 MB) se muestra en 30 segundos o menos.
- **SC-009**: Las pantallas nuevas pasan la revisión automática de accesibilidad sin incidencias críticas ni graves, a 360 px no tienen desplazamiento horizontal, y el mismo recorrido de prueba se cumple en las dos interfaces y sin scripts.
- **SC-010** (ampliación): Con 500 sorteos cargados, un administrador encuentra un sorteo por su número, o los sorteos de un año, en 30 segundos o menos, y ninguna página del listado muestra más de 50 sorteos.
- **SC-011** (ampliación): Publicar los sorteos listos de un archivo anual (más de 100 sorteos) desde el listado requiere 6 acciones o menos (filtrar, aplicar, "Publicar sorteos filtrados", marcar las confirmaciones y publicar), frente a una publicación por bloque de hoy.
- **SC-012** (ampliación): En el 100 % de las publicaciones en lote, ningún bloque Observado, con error bloqueante o que perdería un dato publicado se publica, y cada bloque que queda fuera figura en la confirmación o en el resumen con su motivo.
- **SC-013** (ampliación): En el 100 % de los sorteos de prueba, la columna "Revisión" coincide con el resultado de intentar publicarlos: ningún bloque contado como bloqueado se publica y ninguno contado como listo pide confirmar advertencias.
- **SC-014** (ampliación): Después de eliminar un sorteo publicado, en la siguiente consulta no figura en resultados, premios, estadísticas, gráfico ni en las jugadas de los usuarios, y no queda ningún dato suyo en Administración, en el 100 % de los intentos.

---

## Supuestos (Assumptions)

- Los archivos que se cargan son los que genera la extracción de [002] o copias que respetan su contrato; no se contemplan archivos armados con otras columnas.
- "Administrar sorteos" es el listado de sorteos actual de [001], con los dos botones arriba; no es una pantalla intermedia nueva (pedido § 1; aprobado el 25/11/2026).
- La revisión previa es un paso obligatorio: el administrador primero revisa y después confirma la carga (pedido HU-C, "antes de guardar").
- Los archivos de una revisión previa que no se confirma (porque el administrador no sigue o porque se vence su sesión) se descartan a los 60 minutos y no se retoman en una sesión nueva: deberá elegirlos de nuevo. Los archivos de una carga confirmada se conservan sin plazo de vencimiento (FR-015).
- Las marcas "Sin corroborar" y "Calculado", la procedencia, las discrepancias y las observaciones se muestran solo a los administradores; las pantallas públicas de [001] no cambian (D-01).
- Si la carga corre dentro de la solicitud o en el proceso trabajador de [002] es una decisión del plan, siempre que se cumplan FR-017 y NFR-004.
- El historial de permisos puede no caber en el registro de cambios de [001], que hoy se asocia siempre a un sorteo; el plan decide dónde se guarda, respetando RN-19.
- "Cuenta actual" y los demás textos citados en los escenarios son propuestas de redacción; los definitivos se fijan en el catálogo de textos.
- (Ampliación) El tamaño de página (50) y los filtros "Estado" y "Revisión" completan el "etc." del pedido; los demás filtros (año, número, período de fechas) son los pedidos. El filtro de número es un rango para cubrir también la búsqueda de un sorteo puntual.
- (Ampliación) Si la publicación en lote corre dentro de la solicitud o en un proceso trabajador es una decisión del plan, siempre que se cumplan AC-8.10 y NFR-009.
- (Ampliación) La eliminación es poco frecuente y la hace un administrador consciente del efecto; por eso es una por vez, sin deshacer, con confirmación reforzada cuando afecta datos públicos o de usuarios.
- (Ampliación) La columna "Estado" actual (completitud, [001] RN-19) y el estado de cada bloque por modalidad se conservan; "Revisión" se agrega a su lado.

---

## Decisiones pendientes

### D-01 — Importes calculados por la extracción — **Resuelta (25/11/2026)**

El CSV marca como calculados el pozo destinado de una categoría con ganadores (importe individual × ganadores) y el importe individual `0.00` de una vacante. [001] RN-27 y Const. VIII prohíben presentar importes calculados como oficiales, y [002] D-23 ya aceptó que en su pantalla un valor calculado se vea igual que uno publicado. **Decisión del responsable**: se cargan como valores comunes. Es una excepción aprobada a [001] RN-27 y a Const. VIII, limitada a estos dos cálculos. El público los ve igual que un valor publicado, y la marca "Calculado" queda solo para los administradores (RN-07, RN-10, AC-5.3). El plan debe registrar esta desviación en su verificación de la Constitución.

### D-02 — Tamaño máximo por archivo y por lote — **Resuelta (25/11/2026)**

Dato del responsable: un archivo anual pesa unos 1.113 KB. **Decisión**: 5 MB por archivo (unas 4 veces un archivo anual) y hasta 20 archivos y 50 MB por lote (FR-016, AC-1.11).

### D-03 — Sorteo existente con fecha distinta en el archivo — **Resuelta (25/11/2026)**

La fecha del sorteo no es parte de las versiones de [001]: cambiarla impacta de inmediato en lo que ve el público, sin pasar por Borrador. **Decisión**: ese sorteo no se carga y se informa "La fecha del archivo no coincide con la registrada"; el administrador corrige la fecha a mano si hace falta (RN-01).

### D-04 — Qué sorteos se pueden eliminar — **Resuelta (26/11/2026)**

Las jugadas de los usuarios y el registro de cambios dependen del sorteo, y [001] no prevé eliminarlo. Alternativas: solo los nunca publicados y sin jugadas; también los publicados sin jugadas; cualquiera. **Decisión del responsable**: **cualquiera**, con una confirmación que informa el efecto (RN-24). En `/speckit-clarify` (26/11/2026) el responsable decidió además que la eliminación **no deja ningún registro** ni copia de los valores (RN-25). El plan debe registrar en su verificación de la Constitución la desviación de Const. IX (trazabilidad) y decidir si requiere una enmienda.

### D-05 — Jugadas de un sorteo eliminado — **Resuelta (26/11/2026)**

Alternativas: conservarlas sin sorteo, con un aviso, y volver a compararlas si el sorteo se carga de nuevo; o eliminarlas con el sorteo. **Decisión del responsable**: **se eliminan con el sorteo**, sin aviso al usuario; la confirmación informa al administrador la cantidad. Enmienda [001] RN-08 (RN-26 a). El plan debe registrar en su verificación de la Constitución el efecto sobre Const. III (historial personal del usuario).

### D-06 — Publicación en lote con sorteos bloqueados — **Resuelta (26/11/2026)**

**Decisión del responsable**: se publican los bloques listos y quedan fuera los bloqueados, informados con su motivo antes de confirmar (RN-23 a). Alternativa descartada: rechazar todo el lote mientras haya un sorteo bloqueado.

### D-07 — Confirmaciones de [001] RN-17 en el lote — **Resuelta (26/11/2026)**

**Decisión del responsable**: una sola página de confirmación; el cotejo con la fuente se confirma una vez, y los bloques con advertencias se publican solo si se marca "Confirmo las advertencias listadas", con todas a la vista. Los que perderían un dato publicado (RN-11) quedan fuera. Alternativas descartadas: excluir del lote todo bloque con advertencias; o una sola confirmación que cubra también la pérdida de datos publicados (RN-23 b y c, RN-26 b).

---

## Relación con las especificaciones 001, 002 y 003

- **[001]**: se enmienda RN-37 (RN-20 de esta spec) y se aprueba una excepción a RN-27 para los importes calculados por la extracción (D-01). La ampliación enmienda RN-08 (jugadas de un sorteo eliminado) y la forma de confirmar RN-17 (d) y (e) en la publicación en lote (RN-26); el listado de administración de US2 suma páginas, filtros y la columna "Revisión". Se reutilizan sin cambios los estados, la publicación, las correcciones y los controles de consistencia; el panel de revisión suma el origen del archivo y la comparación con lo publicado (FR-018 a FR-020). Las pantallas públicas no cambian.
- **[002]**: se cumple la "futura ingesta" que anuncian RN-40 y el contrato del CSV. La extracción no cambia y sigue sin escribir en resultados (RN-41). Se resuelven las brechas de "Correspondencia con el modelo vigente": "No corresponde" frente a "No disponible" (RN-03, RN-06), el estado del pozo (RN-08) y la procedencia por dato (RN-09, RN-10).
- **[003]**: las pantallas nuevas siguen sus componentes, textos, ruta de navegación, convivencia de interfaces y protección contra envíos repetidos. El destino del enlace "Administración" cambia, así que los recorridos de prueba existentes que lo usan se ajustan.

---

## Propuestas futuras (fuera del alcance de esta especificación)

- Botón "Cargar este archivo" en el detalle de una extracción terminada, para evitar descargar y volver a subir el archivo.
- ~~Publicar en bloque varios sorteos cargados desde un mismo archivo, con una sola confirmación.~~ Incorporada en la ampliación como HU-08 (sobre los sorteos filtrados).
- (Ampliación) Filtrar el listado por carga o por archivo de origen, para publicar exactamente lo que trajo un archivo.
- (Ampliación) ~~Eliminar varios sorteos a la vez (por ejemplo, los filtrados)~~ Incorporada como HU-10 (D-25), solo para los sorteos sin publicar y sin jugadas. Queda como propuesta avisar a los usuarios cuyas jugadas se eliminaron.
- Cargar las "Categoría de N aciertos" anteriores al 18/06/2024, lo que exige ampliar las categorías de [001].
- Mostrar al público la marca "Sin corroborar" de los datos cargados desde un archivo.

---

## Trazabilidad

| Historia | Escenarios | Requisitos | Reglas | Criterios |
|----------|------------|------------|--------|-----------|
| HU-01 Cargar CSV | AC-1.1 a AC-1.13 | FR-006 a FR-017, FR-027 a FR-029 | RN-01 a RN-17 | SC-002 a SC-005, SC-008 |
| HU-02 Revisar y publicar | AC-2.1 a AC-2.7 | FR-011, FR-018 a FR-020 | RN-07, RN-09 a RN-12 | SC-003, SC-006 |
| HU-03 Navegación | AC-3.1 a AC-3.7 | FR-001 a FR-005, FR-027 | — | SC-001, SC-009 |
| HU-04 Permisos | AC-4.1 a AC-4.8 | FR-021 a FR-024 | RN-18 a RN-20 | SC-007 |
| HU-05 Trazabilidad | AC-5.1 a AC-5.4 | FR-015, FR-025, FR-026 | RN-10, RN-11 | SC-002 |
| HU-06 Páginas y filtros | AC-6.1 a AC-6.11 | FR-030 a FR-032, FR-041 | RN-21 | SC-010, SC-009 |
| HU-07 Columna "Revisión" | AC-7.1 a AC-7.7 | FR-033, FR-041 | RN-22 | SC-013 |
| HU-08 Publicar sorteos filtrados | AC-8.1 a AC-8.12 | FR-034 a FR-037, FR-041 | RN-22, RN-23, RN-26 | SC-011, SC-012 |
| HU-09 Eliminar sorteo | AC-9.1 a AC-9.9 | FR-038 a FR-041 | RN-24 a RN-26 | SC-014 |
| HU-10 Eliminar varios sorteos | AC-10.1 a AC-10.8 | FR-041 a FR-045 | RN-24, RN-25, RN-27 | SC-014 |
