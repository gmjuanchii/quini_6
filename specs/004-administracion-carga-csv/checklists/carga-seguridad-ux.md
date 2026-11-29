# Checklist de calidad de requisitos: carga CSV, seguridad y permisos, UX y dos interfaces

**Propósito**: compuerta antes de `/speckit-tasks`. Evalúa si los requisitos de la spec 004 y su coherencia con el plan, el modelo de datos y los contratos están completos, claros, coherentes y verificables en tres áreas: reglas de carga CSV (RN-01 a RN-17), seguridad y permisos (HU-04, NFR-005, RN-18 a RN-20) y UX, navegación y dos interfaces (HU-03, FR-027 a FR-029, NFR-001 a NFR-003).
**Creado**: 25/11/2026
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [research.md](../research.md) · [data-model.md](../data-model.md) · [contracts/](../contracts/)

**Nota**: checklist generada por `/speckit-checklist` a partir de la spec, el plan y los contratos de la feature.
**Responsable de la revisión**: esta checklist pertenece al revisor y evalúa la calidad de los requisitos. Un ítem se marca `[x]` solo cuando el revisor determina que se cumple el criterio.
**Significado de las marcas**: `[x]` significa que el criterio se revisó y que los requisitos lo cumplen. No significa que la implementación esté terminada.

Referencias: `Spec §` = spec.md · `Plan R-nn` / `P-nn` = research.md · `carga.md`, `rutas`, `api`, `componentes`, `mensajes` = contracts/ · `data-model §` = data-model.md.

## Completitud de los requisitos

- [ ] CHK001 - ¿Define la spec qué pasa con una modalidad que trae seis números válidos pero tiene todas sus categorías en `No disponible`? RN-02 la considera "informada" solo si al menos una categoría es distinta de `No disponible`, así que en un sorteo nuevo esa modalidad no se crearía y sus números no se cargarían. [Brecha, Spec §RN-02, §RN-03]
- [ ] CHK002 - ¿Está especificado qué se hace con seis números válidos y distintos que no vienen en orden ascendente: error de fila, bloque que no se carga o números que se ordenan? RN-03 exige el orden ascendente y carga.md §3.3 no incluye ese caso. [Brecha, Spec §RN-03, carga.md §3.3]
- [ ] CHK003 - ¿Especifica la spec qué queda en el bloque de premios cuando una categoría se descarta por un error de fila o por una fila repetida? Puede quedar "no disponible" sin más, o puede conservar el valor publicado según RN-11. [Brecha, Spec §RN-11, §RN-14, Casos límite]
- [ ] CHK004 - ¿Define la spec si un `estado_pozo = Pendiente`, que deja la fila "no disponible", cuenta como `No disponible` para conservar el valor publicado (RN-11)? [Ambigüedad, Spec §RN-08, §RN-11, carga.md §3.5]
- [ ] CHK005 - ¿Está definido el resultado de un archivo legible cuyos sorteos son todos "No recuperado" o "No se carga"? carga.md §3.6 da "Cargado con advertencias", y RN-15 (8) prevé "Ninguna fila se pudo interpretar". [Brecha, Spec §RN-13, §RN-15, carga.md §3.6]
- [ ] CHK006 - ¿Define la spec si el administrador puede descartar una revisión previa o elegir otros archivos antes de que venza, en lugar de esperar los 60 minutos? [Brecha, Spec §FR-015, Supuestos]
- [ ] CHK007 - ¿Están definidas las condiciones que debe cumplir una cuenta para recibir el permiso? Por ejemplo, si se puede otorgar a una cuenta bloqueada por intentos fallidos, sin confirmar o desactivada. [Brecha, Spec §FR-021, §AC-4.2]
- [ ] CHK008 - ¿Está especificado qué pasa con el historial de permisos, las cargas y el origen de las versiones si se elimina la cuenta que hizo el cambio o la cuenta afectada? data-model usa `PROTECT` en `creada_por`, `cargado_por`, `autor` y `cuenta`. [Brecha, data-model §1.1, §1.3, §1.4]
- [ ] CHK009 - ¿Define la spec si "Cargas anteriores" incluye las cargas En revisión (de la sesión propia o de otras) y las En curso, y cómo se muestra el estado de cada una? [Completitud, Spec §AC-5.4, rutas §1]
- [ ] CHK010 - ¿Están en el catálogo los rótulos de todos los niveles de la ruta de navegación? Faltan por confirmar, entre otros, "Extracción del …", "Cargar a mano", "Quitar permiso" y los niveles del panel, del bloque y del historial. [Completitud, Spec §FR-005, §FR-029, rutas §3, mensajes §2]

## Claridad de los requisitos

- [ ] CHK011 - ¿Fija la spec si "MB" son 1.000.000 o 1.048.576 bytes? La spec dice "5 MB", research R-13 define MiB y el enrutador usa `52MB`. [Ambigüedad, Spec §FR-016, D-02, Plan R-13]
- [ ] CHK012 - ¿Define la spec con qué criterio un archivo "no es un archivo .csv": la extensión, el tipo declarado o el contenido? [Claridad, Spec §RN-15 (1), Plan R-03]
- [ ] CHK013 - ¿Fija la spec cómo se numeran las filas que citan los errores? Por ejemplo, si el encabezado cuenta como fila 1 y qué pasa con las celdas entre comillas que tienen saltos de línea. [Claridad, Spec §AC-1.8, §RN-14, Plan R-03]
- [ ] CHK014 - ¿Distingue la spec cuándo una `version_contrato` inválida es un error de fila (RN-14) y cuándo es un motivo para no cargar el archivo (RN-15 (7))? El criterio de "todas las filas" figura solo en research R-03. [Ambigüedad, Spec §RN-14, §RN-15, Plan R-03]
- [ ] CHK015 - ¿Enumera la spec qué "datos del sorteo" deben coincidir entre filas? Los casos límite nombran la fecha o el estado; research R-04 agrega combina fuentes, sin corroborar y motivos. [Claridad, Spec Casos límite, Plan R-04]
- [ ] CHK016 - ¿Está definida la zona horaria en que se leen las fechas y horas de `procedencia`, que en el CSV no la indican, para calcular la fecha de consulta de RN-09? [Claridad, Spec §RN-09, Plan R-12]
- [ ] CHK017 - ¿Está especificado si los 60 minutos de la revisión previa se cuentan desde la subida o desde la última acción del administrador? [Claridad, Spec §FR-015, data-model §1.1]
- [ ] CHK018 - ¿Especifica la spec qué variante comparten "Extraer sorteo" y "Cargar sorteo" (principal o secundaria), o solo que ambos usan la misma? [Claridad, Spec §FR-002, §AC-3.2, componentes §3]
- [ ] CHK019 - ¿"Con los que cambian destacados" (AC-2.3) tiene un criterio verificable que no dependa solo del color? [Claridad, Spec §AC-2.3, componentes §1 ComparacionValores]
- [ ] CHK020 - ¿Está definido si la búsqueda del correo para otorgar el permiso distingue mayúsculas y espacios al principio o al final, igual que el correo como identificador de [001]? [Claridad, Spec §AC-4.2, §AC-4.3]

## Coherencia de los requisitos

- [ ] CHK021 - ¿Son coherentes RN-15 (2) y FR-016? RN-15 (2) trata el tamaño como motivo de un solo archivo, y por FR-009 el resto del lote seguiría. AC-1.11 y FR-016 dicen que un archivo excedido impide procesar todo el lote. Con esa regla, el código `TAMANO` de `ArchivoCargado.motivo` nunca se usaría. [Conflicto, Spec §RN-15, §FR-009, §FR-016, §AC-1.11, data-model §1.2]
- [ ] CHK022 - ¿Coincide AC-1.11 con R-13? AC-1.11 dice que con más de 20 archivos se ve el texto del catálogo, pero en R-13 Django rechaza más de 100 archivos con un 400 que no muestra ese texto. [Conflicto, Spec §AC-1.11, Plan R-13]
- [ ] CHK023 - ¿Son coherentes los límites de tamaño de Django (50 MiB + 1 MiB), Caddy (`52MB`) y Next.js (`52mb`)? Si no se definen en la misma unidad, un nivel podría rechazar un lote válido de 50 MB antes que los otros. [Consistencia, Plan R-13, rutas §4]
- [ ] CHK024 - ¿Es coherente RN-07 con carga.md §3.5? RN-07 dice que el pozo vacante o acumulado "queda no disponible", y carga.md §3.5 conserva `pozo_vacante_acumulado` de la versión publicada. [Conflicto, Spec §RN-07, §RN-11, carga.md §3.4, §3.5]
- [ ] CHK025 - ¿Coincide el caso límite "pierde el permiso mientras carga" con R-08? El caso límite dice que la operación en curso se rechaza; en R-08, una quita que llega a mitad de un archivo espera y ese archivo se carga entero. [Conflicto, Spec Casos límite, Plan R-08]
- [ ] CHK026 - ¿Es coherente AC-1.1 con NFR-003 y AC-1.13? AC-1.1 pide que la pantalla muestre el nombre de cada archivo antes de enviar. Sin scripts solo queda el control nativo, y en algunos navegadores ese control muestra la cantidad de archivos, no sus nombres. [Conflicto, Spec §AC-1.1, §AC-1.13, §NFR-003, Plan R-17]
- [ ] CHK027 - ¿Es coherente el trato de una revisión vencida en cada ruta? GET de la carga responde 404 sin aviso, POST de confirmación responde 303 con `carga.revision_vencida` y la API responde 404 con esa clave. [Consistencia, rutas §1, api §2]
- [ ] CHK028 - ¿Aclara la spec que la revisión previa evalúa cada archivo contra el estado actual y no contra los archivos anteriores del mismo lote? En ese caso, cuando un sorteo se repite, los conteos de AC-1.2 pueden diferir del resumen final (RN-17). [Consistencia, Spec §AC-1.2, §RN-17, Plan R-06]
- [ ] CHK029 - ¿La excepción D-01 tiene el mismo alcance en RN-07, AC-5.3, la verificación de la Constitución del plan y carga.md: solo los dos cálculos y la marca visible solo para los administradores? [Consistencia, Spec D-01, §RN-07, §AC-5.3, Plan Const. VIII, carga.md §3.4]

## Calidad de los criterios de aceptación

- [ ] CHK030 - ¿Tiene FR-017 (avance por archivo, irse y volver) un escenario de aceptación propio en HU-01? Hoy la tabla de trazabilidad lo cubre solo dentro de un rango de requisitos. [Trazabilidad, Spec §FR-017, Trazabilidad]
- [ ] CHK031 - ¿Definen NFR-004 y SC-008 el entorno en que se mide el umbral de 30 s (equipo, motor de base de datos, carga simultánea)? [Medibilidad, Spec §NFR-004, §SC-008]
- [ ] CHK032 - ¿Hay un requisito de tiempo para la revisión previa de un lote máximo (20 archivos, 50 MB)? Research R-06 la calcula dentro de la solicitud, y R-07 descarta procesar dentro de la solicitud por los límites de tiempo de espera. [Brecha, Spec §NFR-004, Plan R-06, R-07]
- [ ] CHK033 - ¿Se puede comprobar objetivamente que un archivo se conserva "tal como se subió" (FR-015), por ejemplo con el mismo tamaño o el mismo resumen criptográfico? [Medibilidad, Spec §FR-015, §AC-5.4]

## Cobertura de escenarios y casos límite

- [ ] CHK034 - ¿Define la spec qué pasa cuando los valores del archivo coinciden con la versión en trabajo pero cambian su estado o sus metadatos? Por ejemplo, un bloque Observado que un archivo nuevo trae sin conflicto: RN-16 lo deja "Sin cambios" y no actualiza ni el estado ni el origen. [Caso límite, Spec §RN-11 (a), §RN-16, Plan R-05]
- [ ] CHK035 - ¿Especifica la spec cómo decide el administrador el orden de procesamiento (RN-17)? El orden de selección lo fija el selector del sistema operativo y no se puede cambiar en pantalla. [Cobertura, Spec §RN-17, Casos límite]
- [ ] CHK036 - ¿Está definido qué pasa con el encabezado de una versión futura del contrato (por ejemplo, 3.1 o 4.0, ya que [002] solo agrega columnas al final)? El archivo podría rechazarse por RN-15 (6) o leerse con las columnas conocidas. [Caso límite, Spec §FR-008, §RN-15]
- [ ] CHK037 - ¿Define la spec quién puede ver y confirmar una revisión previa: solo la misma sesión (R-06), cualquier sesión de la misma cuenta u otro administrador? [Cobertura, Spec §FR-007, Plan R-06, api §2]
- [ ] CHK038 - ¿Hay requisitos para listas muy largas de errores por fila, por ejemplo miles de filas (paginación, tope o resumen por tipo de error)? Hoy solo componentes.md fija 25 por página. [Cobertura, Spec §AC-1.2, §NFR-002, componentes §1 ResumenArchivo]
- [ ] CHK039 - ¿Cubre la spec otros escenarios simultáneos de permisos además de dos quitas? Por ejemplo, otorgar y quitar el permiso de la misma cuenta a la vez, o quitárselo a quien está confirmando una carga. [Cobertura, Spec §RN-18, §AC-4.5, Plan R-08, R-15]

## Requisitos no funcionales: seguridad y accesibilidad

- [ ] CHK040 - ¿Documenta la spec como riesgo aceptado que la descarga devuelve tal como se subieron las celdas que RN-14 rechazó como fórmulas? Esas celdas pueden ejecutarse al abrir el archivo en una planilla, así que hay una tensión entre FR-015 (sin modificar) y NFR-005. [Conflicto, Spec §FR-015, §RN-14, §NFR-005]
- [ ] CHK041 - ¿Exige la spec que los nombres de archivo y los valores citados en errores y advertencias se muestren escapados y recortados en las dos interfaces? Hoy eso figura solo en research R-03, R-14 y R-19. [Brecha, Spec §NFR-005, Plan R-03, R-14, R-19]
- [ ] CHK042 - ¿Hay requisitos sobre cómo anuncia el lector de pantalla el avance de la carga y los cambios de estado de cada archivo (región que se anuncia sola, frecuencia de los anuncios)? [Brecha, Spec §FR-017, §NFR-001, componentes §2 ProgressPanel]
- [ ] CHK043 - ¿Está definido dónde queda el foco después de cada redirección del recorrido (revisión previa, resumen, error de límites, quitar permiso), en las dos interfaces? [Brecha, Spec §NFR-001, §AC-3.7]
- [ ] CHK044 - ¿La página 413 que sirve Caddy (`infra/lote-excedido.html`), fuera de las dos interfaces, debe cumplir los mismos requisitos de textos del catálogo, ambos temas, contraste AA y 360 px? [Cobertura, Spec §NFR-001, §NFR-002, §FR-029, rutas §4]
- [ ] CHK045 - ¿Está definido cómo se actualiza la página de avance sin scripts (el administrador recarga, o la página se recarga sola) para cumplir NFR-003 y FR-017? [Claridad, Spec §FR-017, §NFR-003, Plan R-07]

## Dependencias y supuestos

- [ ] CHK046 - ¿Es intencional que la revisión se guarde 60 minutos aunque la sesión vence a los 30 minutos sin actividad? Después de volver a ingresar, la revisión deja de ser accesible (R-06), así que esos archivos esperan sin uso hasta que se descartan. [Supuesto, Spec Supuestos, Plan R-06, CLAUDE.md Auth]
- [ ] CHK047 - ¿Queda registrado como riesgo que las gramáticas 1.0 y 2.0 se reconstruyeron sin archivos reales (P-01), junto con qué hacer si se rechaza un archivo real? [Dependencia, Spec Dependencias, Plan R-02, P-01]
- [ ] CHK048 - ¿Documenta la spec las excepciones a la paridad entre interfaces de FR-027? La descarga del archivo siempre la atiende Django, y la página 413 la sirve el enrutador. [Dependencia, Spec §FR-027, rutas §4, api §2]

## Notas

- Marcar los ítems `[x]` solo cuando la revisión confirme que los requisitos cumplen el criterio.
- Dejar sin marcar los ítems que todavía necesitan una aclaración, una corrección o la evaluación del revisor.
- `/speckit-implement` lee el estado de las casillas como compuerta y no debe cambiarlas.
- `checklists/requirements.md` tiene su propio ciclo, a cargo de `/speckit-specify` y `/speckit-clarify`.
- Los comentarios y hallazgos se agregan junto al ítem.
- Los ítems marcados [Conflicto] (CHK021 a CHK026, CHK040) conviene resolverlos antes de `/speckit-tasks`, porque cambian lo que hay que construir.
