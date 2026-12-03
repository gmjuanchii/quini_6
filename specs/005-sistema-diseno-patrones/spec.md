# Especificación funcional (Feature Specification): Sistema de diseño y patrones de pantalla

**Feature Branch**: `005-sistema-diseno-patrones`

**Created**: 30/11/2026

**Status**: **Aprobada (30/11/2026)** por el responsable del proyecto, después de resolver los hallazgos de `/speckit-analyze` (Clarifications, sesión `/speckit-analyze`). Las decisiones de alcance y los conflictos con [003] y [004] los resolvió el responsable el 30/11/2026 antes de especificar (Clarifications, sesión 30/11/2026). Las preguntas de `/speckit-specify` (D-01 y D-02) y las dos propuestas pendientes (D-03 y D-04) las respondió el mismo día: no quedan decisiones abiertas.

**Input**: Pedido del responsable del proyecto: "Implementar las mejoras visuales identificadas en la auditoría integral de UI/UX: una interfaz moderna, profesional, consistente, intuitiva y adaptable, con criterios de diseño reutilizables aplicados de manera consistente a toda la aplicación". Insumos: [auditoría UI/UX del 30/11/2026](../../docs/audits/ui-ux-audit-2026-11-30.md) (fuente principal; sus hallazgos se citan como `UX-…`), [dirección visual](../../docs/diseno/direccion-visual-2026-11-30.md) (decisiones D-01 a D-11 de ese documento, citadas como "DV D-…") y [propuesta de implementación](../../docs/diseno/propuesta-implementacion-2026-11-30.md) (decisiones P-01 a P-15).

**Marco normativo**: [Constitución del proyecto QUINI_6 v1.3.1](../../.specify/memory/constitution.md), citada como "Const. N". Se apoya en las especificaciones aprobadas [001](../001-quini6-mvp/spec.md), [002](../002-extraccion-historica-csv/spec.md), [003](../003-modernizacion-ui-ux/spec.md) y [004](../004-administracion-carga-csv/spec.md), y enmienda las reglas de [003] y [004] que se listan en "Relación con las especificaciones anteriores".

**Convención de identificadores**: los IDs de este documento (HU-, AC-, FR-, NFR-, RN-, SC-, D-) son locales a la spec 005. Desde otra spec o desde el código se citan con el prefijo `[005]`. Las referencias a specs anteriores llevan su prefijo, por ejemplo `[003] RN-11` o `[004] AC-6.6`. "Las dos interfaces" son la actual y la nueva de [003] (HU-14), que conviven hasta la conmutación.

---

## Contexto y alcance

### Objetivo

Que **todas las pantallas resuelvan el mismo problema de la misma manera** —encabezado, acciones, filtros, tablas, estados, confirmaciones y formularios— para que una persona aprenda a usar la aplicación una vez y lo aplique en todas partes; corregir los defectos visuales que hoy afectan la exactitud de los datos o la lectura, y renovar el aspecto visual sin cambiar la identidad (el azul de acción, el naranja para destacar y la bolilla).

### Situación actual (auditoría del 30/11/2026)

- **El formulario de premios está roto en las dos interfaces**: los cuatro campos de cada categoría quedan apilados bajo "Ganadores" y las otras columnas vacías; quien no usa lector de pantalla no sabe qué importe va en cada campo (UX-FOR-01, crítico).
- **Cuatro maneras distintas de filtrar** un listado, una de ellas con envío automático al cambiar un desplegable; en Estadísticas, el único botón para aplicar la modalidad y el período está dentro de "Consultar un número" (UX-FIL-01, UX-FIL-02, UX-FIL-04).
- **"Administrar sorteos" es muy largo**: la columna "Modalidad" dibuja hasta 10 insignias por fila; con 24 sorteos la página mide 5.698 px en escritorio y 13.541 px en el teléfono (UX-TAB-01).
- **La navegación parte palabras** entre 768 y 880 px ("Resulta/dos", "Administra/ción") y lo mismo ocurre en celdas de tablas (UX-NAV-01).
- **Hasta tres botones principales** compitiendo en una pantalla; en el panel del sorteo, el paso siguiente se ve igual que "Editar" (UX-ACC-01, UX-ACC-02).
- **Cinco composiciones distintas de confirmación**, "Cancelar" con tres apariencias, títulos que no identifican la página, enlaces "Volver" ausentes o con destinos distintos (UX-ACC-04, UX-FOR-05, UX-NAV-03, UX-NAV-04).
- Plurales incorrectos ("1 aciertos", "1 jugadas"), dos estilos de insignia, cifras desalineadas de su encabezado, objetivos táctiles de 36 px en el teléfono y un gráfico ilegible a 360 px (UX-TXT-01, UX-TAB-02, UX-TAB-03, UX-A11Y-01, UX-A11Y-02).
- Tres diferencias entre las dos interfaces (UX-PAR-01 a UX-PAR-03).
- Lo que funciona bien y se conserva: contraste AA en ambos temas, foco visible, "Saltar al contenido", tablas que se apilan en tarjetas en el teléfono, ningún desplazamiento horizontal y el mismo marcado en las dos interfaces (auditoría § 4.10).

### Incluido

- **Correcciones** de los defectos de la auditoría que contradicen lo ya aprobado (HU-01).
- **Patrones de pantalla** documentados y **componentes compartidos** en las dos interfaces (HU-02).
- **Aplicación de los patrones** a todas las pantallas existentes: confirmaciones, formularios, listados con filtros, detalles, consultas públicas, navegación y vocabulario (HU-03 a HU-08).
- **Renovación visual**: valores de color, forma de botones e insignias, bordes en lugar de sombras, encabezado global y tipografía (HU-09), aprobada por el responsable (P-02, P-15).
- **Dos cambios de comportamiento**, aprobados por el responsable (P-08): páginas en el listado público "Todos los sorteos" (HU-10) y datos de estado en la entrada de Administración (HU-11).
- **Dos agregados de los patrones**, aprobados por el responsable (`/speckit-checklist`): aviso de cambios sin guardar en los formularios de datos oficiales y de jugada (HU-04, AC-4.7) y marcador de carga en la interfaz nueva (HU-02, AC-2.8).

### Fuera del alcance

- Agregar, quitar o mover funciones, pantallas o datos, salvo HU-10, HU-11, AC-2.8 y AC-4.7. Los filtros activos que se quitan de a uno (HU-05) solo llevan a direcciones de listado que ya existen.
- Cambiar reglas del Quini 6, cálculos de aciertos, premios o estadísticas, o reglas de publicación, carga, extracción y permisos ([001], [002], [004]).
- Cambiar la identidad: logotipo, isotipo, favicon, el azul de acción, el naranja de acento y la forma de la bolilla ([003] RN-08).
- La conmutación de pantallas en producción de [003] (Etapa 3), que se retoma después de esta feature (P-03).
- Filtros u orden nuevos en las pantallas públicas, más allá de las páginas de HU-10.
- Comprar cartones, realizar apuestas o incorporar pagos (Const. V).

### Actores y permisos

Sin cambios respecto de [001], [003] y [004]: **visitante** (pantallas públicas), **usuario registrado** (además, sus jugadas) y **administrador** (además, Administración). Ninguna pantalla cambia de perfil ni de permisos; los datos de HU-11 solo los ve un administrador.

---

## Clarifications

### Session 2026-11-30 (decisiones del responsable del proyecto, antes de `/speckit-specify`)

- Q: ¿Las correcciones inmediatas de la auditoría se hacen en una rama aparte o dentro de esta feature? (P-01) → A: **Primera historia de esta feature** (HU-01), entregable por separado.
- Q: La dirección visual contradice [003] RN-11 ("sombra sutil") y RN-12 (fondo `#F3F4F6`, texto `#1F2937`) y el pedido de conservar los tokens. ¿Qué se hace con el restilado? (P-02) → A: **Se incluye completo en esta feature** (HU-09), con la enmienda de RN-11, RN-12 y del contrato de tokens de [003].
- Q: ¿Esta feature va antes o después de la conmutación de [003] Etapa 3? (P-03) → A: **Antes, en las dos interfaces.**
- Q: ¿Cómo se concilia un solo botón principal por pantalla ([003] RN-11) con "Extraer sorteo" y "Cargar sorteo" del mismo tamaño, forma y color ([004] AC-3.2)? (P-04) → A: **Los dos pasan a botones secundarios, iguales entre sí**, igual que "Aplicar filtros". Se cumplen ambas reglas sin enmienda.
- Q: ¿Cómo se compacta la columna "Modalidad" de "Administrar sorteos"? (P-05) → A: **Con un texto resumen por sorteo** (por ejemplo, "7 de 9 bloques publicados · 2 sin cargar"); el detalle por bloque queda en el panel del sorteo.
- Q: ¿Los filtros aplicados se muestran como texto ([004] AC-6.6) o como elementos que se quitan de a uno? (P-06) → A: **Como elementos que se quitan de a uno**, junto al total. Se enmienda [004] AC-6.6.
- Q: ¿Una o dos variantes de paginación? (P-07) → A: **Una sola, con números de página**, conservando "Página N de M".
- Q: ¿La paginación del listado público y los datos de estado en la entrada de Administración entran en esta feature? (P-08) → A: **Sí, los dos**, como historias funcionales (HU-10, HU-11).
- Q: ¿Se neutraliza el voseo de los textos de administración ([003] FR-035) aunque `CLAUDE.md` pida no cambiar la redacción de los rótulos migrados? (P-09) → A: **Sí, se neutralizan**, con la aprobación de cada texto.
- Q: ¿Cómo se elige la tipografía? (P-10) → A: **Con una prueba visual**: capturas de las bolillas, la tabla de premios y la navegación con la fuente del sistema y con una grotesca libre autoalojada; decide el responsable.
- Q: ¿Se oculta la ruta de navegación en el teléfono? (P-11) → A: **No**: ruta y "Volver" siguen visibles en todos los anchos ([004] AC-3.5), con menos espacio vertical.
- Q: ¿Qué decisiones de la dirección visual se aprueban? (P-15) → A: **DV D-01 a D-06, D-08 y D-09 tal como están**: neutros cálidos en el tema claro y grafito en el oscuro, botón principal azul con texto blanco en ambos temas, botones en forma de píldora, insignias sin borde, bordes en lugar de sombras (sombra solo en lo que flota) y encabezado global sobre el fondo con borde inferior. DV D-04: se mantiene el azul; DV D-07 = P-10; DV D-10 = P-04; DV D-11: esta feature.

### Session 2026-11-30 (`/speckit-specify`)

- Q: ¿Cuántos sorteos por página tiene el listado público "Todos los sorteos"? (D-01) → A: **20**, como la Extracción histórica. Se actualiza AC-10.1.
- Q: ¿Qué dato de estado muestra cada opción de la entrada de Administración y es un enlace? (D-02) → A: **"Administrar sorteos": cantidades de "Listos para publicar" y "Con errores bloqueantes", cada una como enlace al listado filtrado; "Administrar permisos": cantidad de cuentas administradoras.** Se actualizan AC-11.1, AC-11.2 y AC-11.4, y se agrega AC-11.5.
- Q: ¿Qué unidad muestran los límites de subida, si los reales son 5 y 50 MiB? (D-03, P-13) → A: **"MB"**, como simplificación aprobada. Se confirma AC-8.5.
- Q: ¿Las casillas de la grilla de números usan el borde decorativo o el de los campos? (D-04, P-12) → A: **El borde de los campos** (≥ 3:1). Se actualiza AC-4.5.

### Session 2026-11-30 (`/speckit-clarify`)

- Q: ¿Cuáles de las cinco confirmaciones se muestran como diálogo con scripts en la interfaz nueva? (AC-3.5) → A: **Solo las dos que ya lo son** (eliminar una extracción y quitar un permiso); eliminar un sorteo, publicar un bloque y eliminar una jugada siguen siendo páginas. Todas con la composición de RN-09. Se actualizan AC-3.5 y FR-012.
- Q: ¿Qué dice exactamente el resumen de la columna "Modalidad" después de "N de M bloques publicados"? (AC-5.5) → A: **Siempre "N de M bloques publicados"; tras "·", la cantidad de cada estado distinto de cero en orden fijo: "sin cargar", "en borrador", "observados", "con corrección en preparación"; sin modalidades aplicables, "Sin modalidades aplicables"; en gris si solo quedan sin cargar o no queda nada pendiente.** Se actualizan AC-5.5, el caso límite y la entidad "Resumen de modalidades".
- Q: Al cambiar de página en "Todos los sorteos", ¿la vista queda arriba de Resultados o en el listado? (AC-10.1) → A: **En el listado**: los enlaces de página llevan a la sección "Todos los sorteos" (fragmento en la dirección), cuyo título recibe el foco. Se actualizan AC-10.1 y FR-026.
- Q: ¿Las pruebas con personas de SC-010 y SC-011 son condición para cerrar la feature? → A: **No**: se hacen después del cierre, su resultado se registra y, si no alcanza 4 de 5, las mejoras van a otra feature. Se actualizan SC-010, SC-011 y Supuestos.

### Session 2026-11-30 (`/speckit-plan`)

- Q: AC-5.1 y [004] AC-3.2 fijan el botón "Extraer sorteo", pero RN-12 y AC-8.2 piden un único nombre por destino en el botón, la ruta, el título y "Volver" ("Extracción histórica"). ¿Cómo se nombra? → A: **El botón conserva "Extraer sorteo"** (nombre de la acción, AC-5.1 y [004] AC-3.2); el título, la ruta y "Volver" dicen **"Extracción histórica"**. Es la única excepción de RN-12 y no enmienda [004]. Se actualiza RN-12.
- Q: Con sesión de administrador, las cuatro secciones y la cuenta no entran en una fila entre 768 y 1023 px sin partir palabras (AC-1.2). ¿Qué se muestra en ese rango? → A: **El botón "Menú" hasta 1023 px**; la navegación horizontal empieza en 1024 px. [003] AC-5.4 (menú por debajo de 768 px) se sigue cumpliendo.
- Q: ¿Qué color toman "Observado", "En revisión" y "Premio pendiente de determinación"? → A: **RN-05 completa**: "Observado" y "En revisión" pasan de rojo a ámbar (piden atención, no son un error); "Premio pendiente de determinación" pasa de ámbar a gris (la persona no puede hacer nada). El rojo queda solo para "Con errores bloqueantes" y "Con error".
- Q: RN-05 reserva el verde para "publicado" o "con premio", pero [003] RN-01 fija "Finalizada" en verde y "En curso" en azul. ¿Cuál gana? → A: **Se conserva [003] RN-01** como excepción explícita de RN-05; no se enmienda [003]. Se actualiza RN-05.
- Q: Dos ejemplos de nombre accesible ("Quitar filtro: Año: 2026", "Ver los 3 sorteos listos para publicar") no empiezan con el texto visible (FR-007). ¿Qué se hace? → A: **Se invierten**: "Año: 2026, quitar filtro" y "3 listos para publicar: ver esos sorteos". Se actualiza AC-11.5.
- Q: Al cambiar de página en "Todos los sorteos", ¿el foco debe quedar puesto en el título o alcanza con la vista y el punto de partida del teclado? → A: **La vista y el punto de partida**: con el ancla, la vista queda en el título y la siguiente Tab parte de él, igual con y sin scripts y sin JavaScript nuevo; se confirma con NVDA. Se actualiza AC-10.1.

### Session 2026-11-30 (`/speckit-checklist`, [checklists/diseno-ui.md](checklists/diseno-ui.md))

- Q: AC-9.7 dice "peso medio" y RN-11 fija 600. ¿Cuál vale? (CHK022) → A: **600 (seminegrita)**; se corrige AC-9.7.
- Q: AC-9.9 pide que la tipografía se vea igual "en todos los sistemas operativos", pero una opción es la fuente del sistema. (CHK023) → A: **Igual en las dos interfaces siempre**; también igual en todos los sistemas solo si se elige la fuente propia. Se actualiza AC-9.9.
- Q: RN-05 reserva el verde para "publicado" o "con premio", pero "Listo para publicar" y "Completo" son verdes. (CHK024) → A: **Se amplía RN-05**: verde para lo correcto o terminado (publicado, con premio, listo para publicar, completo). Las insignias no cambian.
- Q: ¿Cuándo se usa el azul (info) en las insignias? (CHK025) → A: **Para información sin acción pendiente o un proceso en marcha** ("corrección en preparación", "Corregido", "En curso"). Se actualiza RN-05.
- Q: NFR-005 (presupuesto de [003]) y SC-009 (nada más que antes) fijan dos límites distintos para el JavaScript del navegador. (CHK026) → A: **Rige el presupuesto de [003] R-24**: una pantalla puede sumar JavaScript mientras no lo supere. Se actualizan NFR-005 y SC-009.
- Q: `ConfirmDialog` necesita scripts y envuelve `Confirmacion`, que debe ser componente de servidor. (CHK027) → A: **La página dibuja `Confirmacion` y la pasa a `ConfirmDialog` como `children`**; solo `ConfirmDialog` es de cliente (contracts/componentes.md).
- Q: A 360 px la acción se ve arriba y "Cancelar" debajo, pero en el DOM "Cancelar" va primero. (CHK029) → A: **Se mantiene "Cancelar" primero en el DOM** (con el foco inicial en las confirmaciones) y la diferencia con el orden visual queda aceptada: son dos botones contiguos y la salida segura va primero. Se actualiza RN-02.
- Q: La sección actual se señala con un fondo `muted` que contra el fondo mide ~1,1:1. (CHK033) → A: **Píldora `muted` con borde `border-input` (≥ 3:1)**, como único indicador. Se actualiza AC-9.5.
- Q: El resumen en ámbar sobre una fila con cursor (`muted`) mide 4,37:1. (CHK035) → A: **Las filas cuyo enlace es solo el primer dato no cambian de fondo con el cursor, y `warning-text` nunca va sobre `muted`.** No cambia ningún color.
- Q: Sin sombras, el borde de las tarjetas mide 1,24:1 (claro) y 1,33:1 (oscuro) contra el fondo. (CHK036) → A: **Se acepta como decorativo**: cada tarjeta tiene título y contenido que la identifican (DV D-08). No cambia ningún color.
- Q: A 360 px, ¿qué números muestra la paginación? (CHK044) → A: **La primera, la actual y la última** ("← Anterior 1 … [5] … 12 Siguiente →"); "Anterior" y "Siguiente" cubren las vecinas. Se actualiza RN-10.
- Q: ¿FR-006 (44 × 44 px) incluye los enlaces dentro de un texto y la ruta de navegación? (CHK018) → A: **No: quedan exceptuados, con un mínimo de 24 px** (WCAG 2.5.8). Se actualiza FR-006.
- Q: ¿Qué forma tiene el filtro aplicado y dónde va el ✕? (CHK015, CHK021) → A: **Píldora con borde de campo, como un botón secundario pequeño, con el ✕ al final** ("Año: 2026 ✕"), distinta de las insignias. Se actualiza RN-04.
- Q: ¿Entran en esta feature el aviso de cambios sin guardar y un marcador de carga? (CHK008, CHK009) → A: **Sí, los dos**, dentro de HU-04 (AC-4.7, FR-028) y HU-02 (AC-2.8, FR-029). El aviso cubre Números, Premios, Cargar a mano, Modificar sorteo y Registrar/Editar jugada, ante toda salida (cerrar, recargar y, en la interfaz nueva, enlaces internos), solo con scripts. El marcador es "Cargando…" simple con su icono, sin esqueletos.
- Q: ¿Qué muestra la entrada de Administración si falla el cálculo de su dato de estado? (CHK010) → A: **La opción sin el dato**: nombre y descripción, el resto de la página funciona y el error queda registrado. Se agrega AC-11.6.
- Q: ¿Cuánto puede pesar la fuente propia, si se elige? (CHK039) → A: **≤ 120 kB en total**: como mucho dos `woff2` de subconjunto latino de ≤ 60 kB cada uno, y se precarga solo el normal. Se actualiza NFR-005.
- Q: Sin soporte de `::details-content`, los filtros quedan plegados en escritorio. ¿Se acepta? (CHK041) → A: **Sí, como mejora progresiva.** Se actualiza RN-03.
- Q: ¿Cuándo está "listo para avanzar" un bloque del panel? (CHK013) → A: **Cuando la evaluación por bloque de [004] RN-22 permite publicarlo** (con advertencias también). Se actualiza AC-6.2.
- Q: HU-01 cambia lo que se ve antes de aprobar los patrones (Const. X). (CHK031) → A: **Excepción escrita**: HU-01 corrige defectos frente a reglas ya aprobadas y no espera el documento de patrones. Se actualiza FR-009.
- Q: ¿Qué pasa si una insignia no entra ni sola en la línea? (CHK040) → A: **Pasa a dos líneas dentro de la insignia, solo como último recurso**, sin desplazamiento horizontal. Se actualiza el caso límite.
- Q: ¿Qué tiempo de respuesta tiene la entrada de Administración? (CHK047) → A: **≤ 2 s con 1.000 sorteos**, como [004] NFR-009. Se agrega NFR-007.
- Los puntos restantes del checklist (CHK001–007, 011, 012, 014, 016, 017, 019, 020, 028, 030, 032, 034, 037, 038, 042, 043, 045, 046, 048–050) se resolvieron con la propuesta aprobada en bloque por el responsable: se completan o aclaran la spec, los patrones, los componentes y los tokens, sin cambiar decisiones anteriores.

### Session 2026-11-30 (`/speckit-analyze`)

- Q: La spec figuraba como borrador, pero la Constitución I exige una spec aprobada para implementar. (C1) → A: **Se aprueba el 30/11/2026**, con las decisiones de esta sesión aplicadas.
- Q: AC-11.6 (opción sin dato si falla su cálculo) no se puede comprobar desde la aplicación: una persona no puede provocar la falla y el registro del error no se ve (Const. VI). (C2) → A: **Pasa a requisito**: se retira AC-11.6 y la conducta queda en FR-027, verificada con una prueba de integración.
- Q: Un `loading.tsx` en la raíz de la interfaz nueva haría que, sin scripts, el contenido llegue oculto detrás de "Cargando…" (NFR-003) y que un sorteo inexistente responda 200 en lugar de 404 (AC-1.5). (I1) → A: **El marcador se muestra solo al pasar de una pantalla a otra con scripts**; la carga inicial y la navegación sin scripts entregan la página completa, sin transmisión por partes. Se actualizan AC-2.8 y FR-029.
- Q: Varias tareas de la historia 2 cambian pantallas en uso (colores de insignias, paginación numerada, "Ver detalle →") antes de aprobar el documento de patrones, y una adelanta la renovación visual (estado vacío sin sombra). (I4) → A: **Esperan la aprobación del documento de patrones**; la sombra se quita recién con la renovación visual (HU-09).
- Q: Insignias y botones van en una sola línea, pero con zoom al 200 % un texto largo no entraría sin desplazamiento horizontal. (I5) → A: **Una sola línea por defecto y, si no cabe en el ancho disponible, dos líneas dentro del mismo elemento** (insignias y botones). Se actualiza el caso límite.
- Q: ¿Los datos de prueba de HU-11 (3 listos, 2 con errores) están dentro de los 105 sorteos publicados de HU-10? (U1) → A: **Aparte y exactos**: 105 sorteos con todos sus bloques publicados, más exactamente 3 listos y 2 con errores.
- Q: ¿Cómo se prepara la comprobación manual de NFR-007 con 1.000 sorteos? (U2) → A: **Con una opción del comando de datos de prueba** que fija la cantidad de sorteos.
- Q: AC-4.5, AC-5.10 y AC-9.10 piden medir contraste o alto de página. ¿Cómo los verifica una persona no técnica? (A1) → A: **El quickstart nombra la herramienta** (verificador de contraste, medición del guion de capturas); los criterios no cambian.
- AC-11.4 se aclara según la decisión 3 de patrones § 6: el dato de estado no lleva color en ningún caso (A2).

---

## Escenarios de usuario y pruebas (User Scenarios & Testing) *(obligatorio)*

Todas las historias se verifican **en las dos interfaces**, con y sin scripts, en tema claro y oscuro, a 360 px y a 1280 px (y a 768 px cuando el escenario lo indica).

### Historia de usuario 1 (HU-01) — Corregir los defectos que afectan los datos y la lectura (Prioridad: P1)

Como persona que usa QUINI_6 (visitante, usuario o administrador), quiero que cada pantalla muestre sus datos y controles en el lugar correcto y con el texto correcto, para no cargar un dato en el campo equivocado ni dudar de lo que leo.

**Por qué esta prioridad**: incluye el único defecto crítico de la auditoría, que pone en riesgo la exactitud de los premios publicados (Const. VIII), y defectos pequeños visibles en muchas pantallas.

**Prueba independiente**: un administrador abre los premios de una modalidad a 1280 px y completa cada campo guiándose solo por los encabezados visibles; luego recorre la aplicación a 768 px con su sesión iniciada, abre la eliminación de un sorteo y el detalle de una jugada con un acierto. Todo se ve igual en las dos interfaces.

**Escenarios de aceptación**:

1. **AC-1.1** — **Dado** el formulario de premios de una modalidad a 1280 px, **cuando** el administrador lo mira, **entonces** cada categoría ocupa una fila y sus cuatro campos quedan uno bajo cada encabezado ("Ganadores", "Importe destinado", "Importe individual", "Pozo vacante"), sin columnas vacías; a 360 px, cada campo se ve con su rótulo visible (UX-FOR-01).
2. **AC-1.2** — **Dado** cualquier ancho entre 768 y 1280 px con una sesión de administrador, **cuando** se mira la navegación principal y las celdas de las tablas, **entonces** ninguna palabra aparece partida en dos líneas ("Resultados", "Estadísticas", "Administración", "Resultados pendientes"); los textos largos que escribe una persona (correos, nombres de archivo) siguen pasando de línea sin desplazamiento horizontal (UX-NAV-01).
3. **AC-1.3** — **Dado** la confirmación para eliminar el sorteo 3319, **cuando** el administrador mira la ruta de navegación, **entonces** ve "Administración › Administrar sorteos › Eliminar sorteo N.º 3319" en las dos interfaces (UX-NAV-02, [004] AC-3.5).
4. **AC-1.4** — **Dado** una cantidad igual a 1, **cuando** se muestra en cualquier texto de la aplicación, **entonces** el sustantivo va en singular: "1 acierto", "1 acierto — Sin premio", "Se elimina 1 jugada de usuarios", "El período incluye 1 sorteo sin información"; con 0 o más de 1, en plural (UX-TXT-01).
5. **AC-1.5** — **Dado** la dirección de un sorteo inexistente (por ejemplo, "Sorteo N.º 1"), **cuando** un visitante la abre en la interfaz nueva, **entonces** ve la misma página "Página inexistente" que en la interfaz actual, con su título y su enlace al inicio, nunca una página en blanco (UX-PAR-01).
6. **AC-1.6** — **Dado** un sorteo con un bloque publicado que tiene una corrección en preparación, **cuando** el administrador abre su panel en la interfaz nueva, **entonces** ve en el encabezado del bloque la indicación "corrección en preparación", igual que en la interfaz actual (UX-PAR-02).
7. **AC-1.7** — **Dado** un navegador sin scripts, **cuando** una persona abre en la interfaz nueva un formulario con fecha o "Registrar jugada", **entonces** ve los mismos controles que en la interfaz actual: un solo control de calendario por campo de fecha y la misma forma de elegir números (UX-PAR-03).
8. **AC-1.8** — **Dado** un teléfono de 360 px, **cuando** una persona toca los atajos de período ("Año en curso", "Año anterior", "Todo el historial") o los enlaces alternativos de "Ingresar" y "Crear cuenta", **entonces** cada uno mide al menos 44 px de alto (UX-A11Y-01, [003] NFR-001).
9. **AC-1.9** — **Dado** una persona que usa control por voz, **cuando** dice "QUINI_6" o el texto visible del logotipo, **entonces** se activa el enlace al inicio (UX-A11Y-04).
10. **AC-1.10** — **Dado** cualquier tabla, **cuando** se la mira en escritorio, **entonces** los números de sorteo y las fechas quedan alineados con su encabezado a la izquierda, y los importes, cantidades y porcentajes quedan alineados a la derecha con su encabezado también a la derecha (UX-TAB-02).
11. **AC-1.11** — **Dado** "Registrar jugada" a 360 px, **cuando** se mira la grilla de números, **entonces** el campo "Número" y el botón "Agregar" quedan separados de la grilla con el mismo espacio que el resto del formulario (UX-FOR-06).

---

### Historia de usuario 2 (HU-02) — Un sistema común de patrones y componentes (Prioridad: P1)

Como responsable del proyecto, quiero un documento de patrones de pantalla aprobado y un catálogo de componentes compartidos por las dos interfaces, para que cada pantalla —las actuales y las futuras— se arme con las mismas piezas y reglas.

**Por qué esta prioridad**: la auditoría identifica la falta de patrones como la causa raíz de la mayoría de los hallazgos (UX-SIS-01); sin él, las historias HU-03 a HU-08 repetirían el problema. La Constitución (X) y `CLAUDE.md` exigen aprobar el patrón antes de modificar pantallas.

**Prueba independiente**: el responsable lee el documento de patrones y lo aprueba; abre la galería de componentes y ve cada componente nuevo o consolidado con todos sus estados, en tema claro y oscuro, y comprueba que una pantalla de ejemplo de cada patrón se ve igual en las dos interfaces.

**Escenarios de aceptación**:

1. **AC-2.1** — **Dado** el documento de patrones de pantalla, **cuando** el responsable lo revisa, **entonces** encuentra cinco patrones (Listado con filtros, Detalle, Formulario, Estado vacío y Confirmación), las composiciones propias de Resultados, Estadísticas y el panel del sorteo, y las reglas comunes de RN-01 a RN-12, cada una con un ejemplo, qué resuelve y cómo se ve a 360 y a 1280 px. Ninguna pantalla de HU-03 a HU-08 cambia antes de esa aprobación.
2. **AC-2.2** — **Dado** la galería de componentes, **cuando** el responsable la recorre, **entonces** ve el encabezado de página, la barra de resultados, el filtro aplicado que se puede quitar, la lista de datos, los filtros, la insignia de estado, la confirmación, la paginación, el estado vacío y la tabla, cada uno con todos sus estados (reposo, cursor, foco, deshabilitado, error, vacío, trabajando, según corresponda) en ambos temas, y a 360 px cuando el componente cambia con el ancho; incluye también los componentes de [004] que hoy faltan (UX-SIS-02).
3. **AC-2.3** — **Dado** un componente compartido, **cuando** se lo compara en las dos interfaces, **entonces** tiene el mismo aspecto, el mismo texto y se anuncia igual con un lector de pantalla (NVDA con Firefox y con Chrome: mismo rol, nombre y estado).
4. **AC-2.4** — **Dado** una página con poco contenido (por ejemplo, el historial vacío de un sorteo), **cuando** se la mira en una pantalla alta, **entonces** el pie queda al final de la ventana, sin una franja de fondo debajo (UX-SIS-04).
5. **AC-2.5** — **Dado** una tarjeta con título, **cuando** se la mira, **entonces** el espacio superior y el inferior de su contenido son iguales (UX-SIS-04).
6. **AC-2.6** — **Dado** un título largo a 360 px (por ejemplo, "Sorteo N.º 3320 — sorteo del 02/12/2026"), **cuando** pasa a dos líneas, **entonces** ninguna línea queda con una sola palabra si se puede evitar (UX-A11Y-06).
7. **AC-2.7** — **Dado** un teléfono en tema oscuro, **cuando** se abre la aplicación, **entonces** la barra del navegador toma el color de fondo del tema oscuro (UX-A11Y-06).
8. **AC-2.8** — **Dado** un navegador con scripts en la interfaz nueva, **cuando** la persona sigue un enlace a otra pantalla cuyos datos tardan en llegar, **entonces** ve en el área de contenido el marcador de carga común: el icono `loader-circle` y "Cargando…", anunciado a los lectores de pantalla y sin animación si pidió menos movimiento; sin esqueletos. Al abrir una dirección directamente, al recargar o sin scripts, la página llega completa, sin marcador (FR-029, [001] NFR-004, NFR-003).

---

### Historia de usuario 3 (HU-03) — Confirmar acciones importantes siempre de la misma manera (Prioridad: P2)

Como administrador o usuario, quiero que toda confirmación de una acción importante tenga la misma forma, para saber siempre dónde está la salida y dónde la acción, sobre todo antes de algo irreversible.

**Por qué esta prioridad**: las cinco confirmaciones existentes protegen acciones irreversibles (Const. IX) y hoy tienen cinco composiciones distintas (UX-ACC-04).

**Prueba independiente**: un administrador abre las confirmaciones de eliminar una extracción, quitar un permiso, eliminar un sorteo y publicar un bloque, y un usuario la de eliminar una jugada; en todas encuentra los mismos elementos en el mismo lugar, con y sin scripts.

**Escenarios de aceptación**:

1. **AC-3.1** — **Dado** cualquiera de las cinco confirmaciones, **cuando** se abre, **entonces** muestra, en este orden: la ruta de navegación (en Administración) y el enlace "Volver" al nivel anterior; un título en forma de pregunta que nombra la entidad ("¿Eliminar el sorteo N.º 3319?"); los datos de la entidad; el aviso de consecuencias (de error si es irreversible); el campo de confirmación si corresponde ([004] RN-24); y al pie "Cancelar" a la izquierda y la acción a la derecha (RN-09).
2. **AC-3.2** — **Dado** cualquier confirmación, **cuando** se mira "Cancelar", **entonces** es un botón secundario, con el mismo aspecto en las cinco, y recibe el foco al abrir (UX-FOR-05, [003] AC-2.3).
3. **AC-3.3** — **Dado** una acción irreversible (eliminar, quitar), **cuando** se mira su botón, **entonces** tiene la variante destructiva con su icono y su texto; una acción no destructiva (publicar) usa la variante principal.
4. **AC-3.4** — **Dado** un teléfono de 360 px, **cuando** se abre una confirmación, **entonces** la acción ocupa el ancho y "Cancelar" queda debajo, también a todo el ancho.
5. **AC-3.5** — **Dado** un navegador con scripts, **cuando** se abre la confirmación de eliminar una extracción o de quitar un permiso (las únicas que se muestran como diálogo; las otras tres siguen siendo páginas), **entonces** el diálogo tiene la misma composición que su página sin scripts.

---

### Historia de usuario 4 (HU-04) — Formularios fáciles de completar (Prioridad: P2)

Como administrador o usuario, quiero que los formularios tengan sus campos alineados, sus acciones reconocibles y el botón principal al alcance del pulgar, para cargar datos sin errores.

**Por qué esta prioridad**: los formularios de números, premios y carga son los que alimentan los datos oficiales; hoy tienen rótulos partidos, controles sin estilo y acciones que no parecen acciones (UX-FOR-02 a UX-FOR-04, UX-ACC-03).

**Prueba independiente**: un administrador carga los números de una modalidad, marca un bloque como Observado con su motivo y selecciona un archivo CSV; un usuario registra una jugada en el teléfono. En cada caso reconoce cada campo y cada acción sin ayuda.

**Escenarios de aceptación**:

1. **AC-4.1** — **Dado** el formulario de números de una modalidad, **cuando** se lo mira a 1280 px, **entonces** los seis campos quedan en una fila de columnas iguales, con rótulos de una sola línea y alineados entre sí; a 360 px, en dos filas de tres (UX-FOR-02).
2. **AC-4.2** — **Dado** el panel del sorteo, **cuando** el administrador mira "Marcar como Observado", "Marcar en revisión" o "Corregir", **entonces** cada uno se ve como un botón secundario de al menos 44 px de alto, y los errores de su formulario se muestran con icono y texto junto al campo del motivo, como en el resto de los formularios (UX-FOR-03).
3. **AC-4.3** — **Dado** "Cargar sorteo", **cuando** el administrador mira el selector de archivos, **entonces** ve un área delimitada con un botón secundario para elegir archivos, de al menos 44 px de alto, que funciona sin scripts (UX-FOR-04).
4. **AC-4.4** — **Dado** cualquier formulario, **cuando** se miran sus acciones, **entonces** están al pie, con la acción principal a la derecha en escritorio y "Cancelar" como botón secundario a su izquierda; a 360 px, la principal ocupa el ancho y "Cancelar" queda debajo (UX-ACC-03, UX-FOR-05, RN-02).
5. **AC-4.5** — **Dado** "Registrar jugada" o "Editar jugada", **cuando** se mira la grilla de números 00 a 45, **entonces** el borde de cada casilla no elegida tiene el mismo contraste que el borde de los demás campos, de al menos 3:1 (UX-A11Y-05, D-04).
6. **AC-4.6** — **Dado** cualquier campo de importe, **cuando** se lee su ayuda, **entonces** el ejemplo usa el formato con separador de miles ("por ejemplo, 1.500,50") (UX-TXT-04).
7. **AC-4.7** — **Dado** Números, Premios, Cargar a mano, Modificar sorteo, Registrar jugada o Editar jugada con un cambio sin guardar y un navegador con scripts, **cuando** la persona cierra o recarga la pestaña, o (en la interfaz nueva) sigue un enlace interno, **entonces** el navegador le pide confirmar antes de salir; al guardar o cancelar con "Cancelar" no se pide nada. Sin scripts, no hay aviso (FR-028).

---

### Historia de usuario 5 (HU-05) — Encontrar y acotar listados de la misma manera (Prioridad: P2)

Como administrador, quiero que los listados con filtros tengan la misma composición, que los filtros aplicados se vean junto al total y se puedan quitar de a uno, y que cada fila sea compacta, para recorrer cientos de sorteos sin perderme.

**Por qué esta prioridad**: "Administrar sorteos" es la pantalla de trabajo más usada en Administración y la más difícil de recorrer (UX-TAB-01, UX-FIL-01, UX-FIL-03).

**Prueba independiente**: con 60 sorteos cargados, un administrador abre "Administrar sorteos", filtra por el año 2026 y por la revisión "Listo para publicar", ve los dos filtros aplicados junto al total, quita solo el del año, cambia de página y publica los sorteos filtrados; luego filtra la Extracción histórica por estado. Sin scripts, el recorrido funciona igual.

**Escenarios de aceptación**:

1. **AC-5.1** — **Dado** "Administrar sorteos", **cuando** se abre, **entonces** "Extraer sorteo" y "Cargar sorteo" están en el encabezado de la página como botones secundarios, del mismo tamaño, forma y color ([004] AC-3.2); "Aplicar filtros" y "Publicar los … sorteos filtrados" también son secundarios, de modo que la pantalla no muestra ningún botón principal (RN-01, UX-ACC-01).
2. **AC-5.2** — **Dado** el formulario de filtros de "Administrar sorteos", **cuando** se lo mira, **entonces** los campos están en tres grupos con su nombre ("Sorteo": año, número desde y hasta; "Fecha del sorteo": desde y hasta; "Situación": estado y revisión), cada par "desde/hasta" junto en la misma fila desde 768 px, y el botón "Aplicar filtros" es secundario y está al pie (UX-FIL-03).
3. **AC-5.3** — **Dado** filtros aplicados, **cuando** se mira el listado, **entonces** arriba de la tabla se ve el total ("Sorteos 1 a 12 de 12") y cada filtro aplicado como un elemento propio ("Año: 2026", "Revisión: Listo para publicar") con su control para quitarlo, seguido de "Quitar filtros"; al quitar uno, el listado se actualiza conservando los demás, y la dirección de la página refleja el cambio (enmienda [004] AC-6.6).
4. **AC-5.4** — **Dado** filtros aplicados, **cuando** se mira la acción masiva, **entonces** está junto al total y su texto dice cuántos sorteos abarca ("Publicar los 12 sorteos filtrados"); sin filtros, conserva el aviso de [004] AC-8.1 (UX-FIL-05).
5. **AC-5.5** — **Dado** un sorteo del listado, **cuando** se mira la columna "Modalidad", **entonces** muestra una sola línea de resumen: siempre "N de M bloques publicados" y, después de "·", la cantidad de cada estado que no esté en cero, en este orden: "sin cargar", "en borrador", "observados", "con corrección en preparación" (por ejemplo, "7 de 9 bloques publicados · 2 sin cargar" o "5 de 9 bloques publicados · 3 sin cargar · 1 observado"), con singular o plural según FR-004; el detalle por bloque se ve en el panel del sorteo. El resumen va en gris cuando solo quedan bloques sin cargar o no queda nada pendiente, y en ámbar cuando hay bloques en borrador, observados o con corrección en preparación (enmienda [004] AC-7.1, UX-TAB-01, RN-05).
6. **AC-5.6** — **Dado** una fila de cualquier listado de Administración, **cuando** el administrador la usa, **entonces** el primer dato de la fila es el enlace al detalle, y el menú ⋮ solo agrupa acciones que no son "ver" (UX-TAB-06).
7. **AC-5.7** — **Dado** la Extracción histórica, **cuando** el administrador elige un estado en el filtro, **entonces** el listado no cambia hasta que pulsa "Aplicar filtros", y el filtro sigue la misma composición que en "Administrar sorteos" (UX-FIL-04, UX-FIL-01).
8. **AC-5.8** — **Dado** cualquier listado paginado de Administración (sorteos, extracciones, cargas, permisos), **cuando** tiene más de una página, **entonces** muestra los números de página, "Anterior", "Siguiente" y "Página N de M", con la página actual señalada (RN-10, UX-FIL-08).
9. **AC-5.9** — **Dado** un teléfono de 360 px, **cuando** se abre un listado con filtros, **entonces** los filtros están plegados bajo "Filtros (n)" con la cantidad aplicada, "Aplicar filtros" ocupa el ancho, y cada fila se muestra como una tarjeta compacta, con rótulo y valor en la misma línea para los datos cortos (UX-A11Y-03).
10. **AC-5.10** — **Dado** 50 sorteos en una página de "Administrar sorteos", **cuando** se mide la página, **entonces** mide como mucho 4.000 px de alto a 1280 px y 12.000 px a 360 px (SC-003).

---

### Historia de usuario 6 (HU-06) — Detalles que dicen qué es y qué hacer ahora (Prioridad: P2)

Como administrador o usuario, quiero que cada página de detalle muestre arriba qué estoy viendo y en qué estado está, y que el paso siguiente se destaque, para decidir qué hacer sin leer toda la pantalla.

**Por qué esta prioridad**: el panel del sorteo es la pantalla de trabajo principal de Administración y hoy no responde "¿qué hago ahora?" (UX-ACC-02); los detalles de extracción muestran tablas fuera del sistema (UX-TAB-04).

**Prueba independiente**: un administrador abre el panel de un sorteo con un bloque listo y otro sin cargar, identifica en segundos qué bloque se puede publicar, abre el detalle de una extracción y compara los premios de dos categorías en una sola tabla; un usuario abre el detalle de una jugada con un acierto.

**Escenarios de aceptación**:

1. **AC-6.1** — **Dado** cualquier página de detalle, **cuando** se abre, **entonces** el título nombra la entidad, la insignia de estado está junto al título, los datos de la entidad están debajo en una lista de datos, y las acciones de la página están a la derecha del título en escritorio y debajo, a todo el ancho, en el teléfono (RN-08).
2. **AC-6.2** — **Dado** el panel de un sorteo, **cuando** un bloque está listo para avanzar (la misma evaluación por bloque de [004] RN-22 permite publicarlo, aunque tenga advertencias), **entonces** su paso siguiente ("Revisar y publicar", "Publicar corrección") es el único botón principal del bloque y "Editar" es secundario; un bloque que no está listo no muestra ningún botón principal (UX-ACC-02).
3. **AC-6.3** — **Dado** el panel de un sorteo, **cuando** se lo mira, **entonces** cada modalidad es una sección con su título y un separador, y los bloques no aparecen como tarjetas dentro de tarjetas (RN-07).
4. **AC-6.4** — **Dado** el detalle de una extracción, **cuando** se abre, **entonces** el título es "Extracción del ‹fecha y hora›", el resumen es una lista de datos, y las tablas de fuentes y sorteos tienen el mismo aspecto que el resto de las tablas (UX-NAV-03, UX-TAB-04).
5. **AC-6.5** — **Dado** el sorteo de una extracción, **cuando** se miran los premios de una modalidad, **entonces** están en una sola tabla con las categorías como filas y los datos como columnas; a 360 px, cada categoría es una tarjeta con sus datos rotulados (UX-TAB-04).
6. **AC-6.6** — **Dado** cualquier estado que se muestra con una insignia (de un sorteo, un bloque, una extracción, una jugada o una revisión), **cuando** se lo compara entre pantallas, **entonces** se ve con un único estilo de insignia, su texto no pasa a dos líneas y la misma información (por ejemplo, la completitud de un sorteo) tiene la misma forma en todas las pantallas (UX-TAB-03, RN-05).
7. **AC-6.7** — **Dado** el detalle de una jugada, **cuando** se mira cada modalidad, **entonces** la cantidad de aciertos aparece una sola vez (UX-TXT-05).
8. **AC-6.8** — **Dado** una extracción terminada con error, **cuando** se abre su detalle, **entonces** el aviso que la acompaña tiene la misma severidad que su insignia (de error, no informativo) (UX-TXT-05).
9. **AC-6.9** — **Dado** cualquier pantalla sin datos (por ejemplo, el historial vacío de un sorteo o un sorteo sin modalidades aplicables), **cuando** se abre, **entonces** muestra el estado vacío común: icono acorde al contenido, título, explicación y, si el perfil la tiene, una acción ([003] RN-06, UX-SIS-05).

---

### Historia de usuario 7 (HU-07) — Consultar resultados y estadísticas sin dudas (Prioridad: P2)

Como visitante, quiero buscar un sorteo con un solo bloque de búsqueda y aplicar los filtros de las estadísticas con su propio botón, para encontrar lo que busco sin adivinar qué botón usar.

**Por qué esta prioridad**: son las pantallas públicas más usadas; Estadísticas tiene un defecto de alta severidad (UX-FIL-02) y la búsqueda tiene dos botones con el mismo nombre (UX-FIL-06).

**Prueba independiente**: un visitante en el teléfono busca el sorteo 3320 por número, luego un sorteo por fecha, busca un número inexistente, cambia la modalidad y el período en Estadísticas y consulta un número; lee el gráfico sin ampliar la pantalla.

**Escenarios de aceptación**:

1. **AC-7.1** — **Dado** Resultados o Buscar sorteos, **cuando** se mira la búsqueda, **entonces** es un solo bloque "Buscar un sorteo" con los dos campos juntos y un botón por campo con nombre propio ("Buscar por número", "Buscar por fecha"), siempre arriba del resultado (UX-FIL-06).
2. **AC-7.2** — **Dado** una búsqueda sin coincidencias (por ejemplo, el sorteo 9999), **cuando** se muestra el resultado, **entonces** el estado vacío nombra lo buscado ("No hay un sorteo N.º 9999") y ofrece "Ver todos los sorteos", sin hablar de filtros (UX-FIL-06).
3. **AC-7.3** — **Dado** Estadísticas, **cuando** el visitante cambia la modalidad o el período, **entonces** tiene un botón "Aplicar" en el grupo del período, y "Consultar" queda solo para el número consultado, separado de los filtros ([003] AC-7.4, UX-FIL-02).
4. **AC-7.4** — **Dado** la tabla de frecuencias a 1280 px, **cuando** se la mira, **entonces** cada cifra queda cerca de su número (la tabla no ocupa todo el ancho o se reparte en varias columnas), y el número consultado resalta su fila entera (UX-TAB-05).
5. **AC-7.5** — **Dado** un teléfono de 360 px, **cuando** se mira el gráfico de frecuencias, **entonces** sus rótulos se leen sin ampliar (al menos 12 px) y la tabla con la misma información sigue presente (UX-A11Y-02, [003] AC-7.5).
6. **AC-7.6** — **Dado** Resultados, **cuando** se lo mira, **entonces** lo primero debajo del título es el último sorteo publicado con las bolillas de cada modalidad; después, el bloque "Buscar un sorteo" y, al final, "Todos los sorteos" (auditoría § 6.3).

---

### Historia de usuario 8 (HU-08) — Saber siempre dónde estoy y con un solo nombre por lugar (Prioridad: P2)

Como administrador, quiero que cada pantalla tenga su ruta, su "Volver" al nivel anterior y un título que repita el último nivel de la ruta, y que cada destino tenga un solo nombre en todo el recorrido, para no tener que adivinar si dos nombres son lo mismo.

**Por qué esta prioridad**: hoy faltan enlaces "Volver", los títulos repiten el de otra pantalla y un mismo destino tiene hasta cuatro nombres (UX-NAV-03, UX-NAV-04, UX-TXT-03).

**Prueba independiente**: un administrador recorre Administración → Administrar sorteos → un sorteo → Modificar sorteo, y Administración → Administrar permisos → Quitar permiso, y vuelve en cada nivel con "Volver"; en cada pantalla el título coincide con el último nivel de la ruta.

**Escenarios de aceptación**:

1. **AC-8.1** — **Dado** cualquier pantalla de Administración, **cuando** se abre, **entonces** muestra la ruta de navegación y el enlace "Volver" con el nombre del nivel anterior de esa ruta (por ejemplo, en "Modificar sorteo", "← Sorteo N.º 3319"), y su título es el último nivel de la ruta (UX-NAV-03, UX-NAV-04).
2. **AC-8.2** — **Dado** un destino (por ejemplo, la Extracción histórica o la carga manual), **cuando** se lo nombra en un botón, en la ruta, en el título y en el enlace "Volver", **entonces** el nombre es el mismo en todos ("Extracción histórica", "Cargar a mano") (UX-TXT-03, RN-12).
3. **AC-8.3** — **Dado** un teléfono de 360 px, **cuando** se abre una pantalla de Administración, **entonces** la ruta y "Volver" siguen visibles ([004] AC-3.5) y, con el título, ocupan menos alto que antes de esta feature en la misma pantalla y con el mismo título (UX-NAV-05).
4. **AC-8.4** — **Dado** los textos de los formularios de administración, **cuando** se los lee, **entonces** usan la forma neutra ("Un dato vacío se registra como no disponible"), sin voseo ([003] FR-035, UX-TXT-02).
5. **AC-8.5** — **Dado** el selector de archivos, **cuando** se leen los límites, **entonces** dicen "5 MB por archivo" y "50 MB por lote", y ningún archivo que respete esos números se rechaza por tamaño (UX-TXT-04, D-03).

---

### Historia de usuario 9 (HU-09) — Un aspecto renovado, sereno y propio (Prioridad: P3)

Como persona que usa QUINI_6, quiero una interfaz de aspecto moderno y tranquilo, en la que el color señale solo lo importante y el número sorteado sea el protagonista, para leer los datos sin distracciones en cualquier tema.

**Por qué esta prioridad**: mejora la calidad percibida de toda la aplicación (Const. X), pero va después de la composición para poder atribuirle sus efectos por separado.

**Prueba independiente**: con las pantallas de las historias anteriores ya compuestas, una persona recorre Resultados, el detalle de una jugada, "Administrar sorteos" y una confirmación en tema claro, oscuro y "Según el dispositivo", y compara con las capturas de antes; el responsable elige la tipografía a partir de la prueba visual.

**Escenarios de aceptación**:

1. **AC-9.1** — **Dado** el tema claro, **cuando** se mira cualquier pantalla, **entonces** el fondo es casi blanco con un tono cálido apenas perceptible, el texto es casi negro cálido y los separadores son líneas finas (valores de RN-11); el botón principal y los enlaces siguen siendo azules.
2. **AC-9.2** — **Dado** el tema oscuro, **cuando** se mira cualquier pantalla, **entonces** el fondo es grafito sin tinte azul y el botón principal es azul con texto blanco, igual que en el tema claro (RN-11).
3. **AC-9.3** — **Dado** cualquier botón, **cuando** se lo mira, **entonces** tiene los extremos completamente redondeados (forma de píldora), y las insignias de estado son etiquetas rectangulares de esquinas suaves, sin borde, de modo que un estado no se confunde con un botón.
4. **AC-9.4** — **Dado** tarjetas y superficies, **cuando** se las mira, **entonces** se separan del fondo con un borde fino, sin sombra; solo el menú ⋮, los avisos breves y los diálogos tienen sombra.
5. **AC-9.5** — **Dado** el encabezado global, **cuando** se lo mira, **entonces** está sobre el fondo de la página con una línea inferior, y la sección actual se señala con un único indicador: una píldora de fondo apagado con borde de campo (≥ 3:1).
6. **AC-9.6** — **Dado** cualquier tabla, **cuando** se la mira, **entonces** su encabezado no tiene banda de color: los rótulos son texto apagado de 14 px con mayúscula inicial, y las filas se separan con líneas finas.
7. **AC-9.7** — **Dado** los títulos de página y de sección, **cuando** se los mira, **entonces** van en seminegrita (peso 600) y forman tres niveles claros (título de página, sección y datos), sin que un título de tarjeta compita con el de la página.
8. **AC-9.8** — **Dado** los últimos resultados y la comparación de una jugada, **cuando** se los mira, **entonces** las bolillas son más grandes que en el resto de la aplicación; fuera de esas pantallas no se usan como decoración.
9. **AC-9.9** — **Dado** la prueba visual de tipografía, **cuando** el responsable compara las capturas de las bolillas, la tabla de premios y la navegación con la fuente del sistema y con la alternativa, **entonces** elige una, y la elegida se ve igual en las dos interfaces; si es la fuente propia, también en todos los sistemas operativos; si es la del sistema, cada sistema muestra la suya (P-10).
10. **AC-9.10** — **Dado** cualquier par de texto y fondo, icono o borde de campo de los temas renovados, **cuando** se mide su contraste, **entonces** cumple AA (texto ≥ 4,5:1; iconos, bordes de campos y foco ≥ 3:1) en ambos temas.

---

### Historia de usuario 10 (HU-10) — Recorrer todos los sorteos por páginas (Prioridad: P3)

Como visitante, quiero que el listado "Todos los sorteos" se divida en páginas, para recorrer el historial en el teléfono sin una página interminable.

**Por qué esta prioridad**: el listado público crece con cada sorteo (6.829 px a 360 px con 24 sorteos; el uso real tiene cientos) y hoy pedir otra página muestra lo mismo (UX-FIL-07). Es un cambio de comportamiento aprobado (P-08).

**Prueba independiente**: con 105 sorteos publicados, un visitante sin sesión abre Resultados, avanza a la página 2 de "Todos los sorteos", recarga, vuelve con el botón "Atrás" y abre una dirección con una página mayor que la última. Sin scripts, funciona igual.

**Escenarios de aceptación**:

1. **AC-10.1** — **Dado** más de 20 sorteos publicados (20 por página, D-01), **cuando** un visitante abre Resultados, **entonces** "Todos los sorteos" muestra los más recientes primero (el mismo orden de hoy), el total ("Sorteos 1 a 20 de 105") y la paginación común (RN-10); cada enlace de página lleva directo a la sección "Todos los sorteos" (con su fragmento en la dirección, por ejemplo `?pagina=2#todos-los-sorteos`), de modo que la vista queda en el título del listado y la siguiente tecla Tab parte de él (el lector de pantalla lee desde el título), con y sin scripts.
2. **AC-10.2** — **Dado** la página 2 del listado, **cuando** el visitante recarga, vuelve con "Atrás" o comparte la dirección, **entonces** ve la misma página.
3. **AC-10.3** — **Dado** una dirección con una página mayor que la última, **cuando** se abre, **entonces** se ve la última página disponible (como [004] AC-6.10); con una página inválida (texto o cero), se ve la primera. En ambos casos, sin redirigir: la dirección no cambia, igual en las dos interfaces.
4. **AC-10.4** — **Dado** cualquier página del listado, **cuando** se mira Resultados, **entonces** "Últimos resultados" y la búsqueda se ven igual que en la primera página y no se paginan.
5. **AC-10.5** — **Dado** un visitante sin sesión, **cuando** usa las páginas, **entonces** no se le pide ingresar (Const. III).

---

### Historia de usuario 11 (HU-11) — Ver en la entrada de Administración qué necesita atención (Prioridad: P3)

Como administrador, quiero ver en las opciones de la entrada de Administración un dato de estado, para saber si hay trabajo pendiente antes de entrar.

**Por qué esta prioridad**: la entrada de Administración hoy deja el 70 % de la pantalla vacío y no orienta (UX-ACC-05). Es un cambio de comportamiento aprobado (P-08).

**Prueba independiente**: con 3 sorteos listos para publicar y 2 con errores bloqueantes, un administrador abre Administración, lee los datos de la opción "Administrar sorteos", entra y comprueba que el listado filtrado por revisión muestra las mismas cantidades.

**Escenarios de aceptación**:

1. **AC-11.1** — **Dado** la entrada de Administración, **cuando** el administrador la abre, **entonces** cada opción muestra, además de su nombre y su descripción, su dato de estado (D-02): en "Administrar sorteos", cuántos sorteos están "Listos para publicar" y cuántos "Con errores bloqueantes" ("3 listos para publicar · 2 con errores bloqueantes"); en "Administrar permisos", cuántas cuentas administradoras hay ("2 cuentas administradoras"). Las cantidades usan singular o plural según corresponda (FR-004).
2. **AC-11.2** — **Dado** el dato de "Administrar sorteos", **cuando** el administrador pulsa una de sus cantidades, **entonces** se abre "Administrar sorteos" filtrado por esa situación de revisión ([004] AC-6.5), con el filtro aplicado visible (RN-04), y el total del listado coincide con la cantidad pulsada ([004] RN-22, AC-7.6).
3. **AC-11.3** — **Dado** que un administrador publica un bloque o resuelve una observación, **cuando** vuelve a la entrada de Administración, **entonces** el dato refleja el cambio en esa consulta.
4. **AC-11.4** — **Dado** que no hay sorteos listos ni con errores bloqueantes, **cuando** se abre la entrada, **entonces** "Administrar sorteos" dice "Sin pendientes", sin color (como el resto del dato, que nunca lleva color de estado) y sin enlace; una cantidad en cero no se muestra como enlace.
5. **AC-11.5** — **Dado** un navegador sin scripts o un lector de pantalla, **cuando** se usa la entrada, **entonces** las cantidades son enlaces comunes cuyo nombre accesible empieza con el texto visible y dice qué abren ("3 listos para publicar: ver esos sorteos", FR-007).

*(AC-11.6 se retiró el 30/11/2026, `/speckit-analyze`: su conducta ante una falla del cálculo está en FR-027.)*

---

### Casos límite (Edge Cases)

- **Correos y nombres de archivo muy largos** en la navegación, en tablas y en resúmenes: pasan de línea o se acortan con el texto completo accesible, sin desplazamiento horizontal ni palabras comunes partidas ([003] FR-030).
- **Muchos filtros aplicados a la vez** (siete): los filtros aplicados pasan de línea dentro de la barra de resultados, sin desplazamiento horizontal a 360 px.
- **Un filtro aplicado que deja el listado vacío**: el estado vacío "sin coincidencias" nombra los filtros y ofrece "Quitar filtros"; los filtros aplicados siguen visibles y se pueden quitar de a uno.
- **Un filtro inválido** ([004] AC-6.8): el error se muestra junto al campo, el formulario queda desplegado en el teléfono y los filtros aplicados anteriores siguen visibles.
- **Un sorteo sin modalidades aplicables o sin ningún bloque cargado**: el resumen de "Modalidad" lo dice en gris: "0 de 9 bloques publicados · 9 sin cargar" o, sin modalidades aplicables, "Sin modalidades aplicables".
- **Un bloque del panel listo y otro no**: solo el listo tiene botón principal; si ninguno está listo, la pantalla no tiene ninguno.
- **Textos de insignia o de botón largos** ("Premio pendiente de determinación", "Publicar los 105 sorteos filtrados") a 360 px: el elemento no se parte; si no cabe, pasa entero a la línea siguiente; si tampoco entra solo en una línea (por ejemplo, con zoom al 200 %), su texto pasa a dos líneas dentro de la insignia o del botón, nunca con desplazamiento horizontal.
- **Tema "Según el dispositivo"** cambiado con la página abierta: la pantalla y la barra del navegador toman el tema nuevo.
- **Ampliación del navegador al 200 %**: sin desplazamiento horizontal y con todo usable con el teclado ([003] NFR).
- **Sin scripts**: las confirmaciones son páginas, los filtros se aplican con su botón, los filtros aplicados se quitan con enlaces y los menús ⋮ siguen funcionando (NFR-003).
- **La interfaz nueva no responde** durante la convivencia: la actual atiende con el mismo aspecto ([003] HU-14).
- **Una fuente tipográfica que no carga** (HU-09): la pantalla se ve con la fuente del sistema, sin texto invisible y con un desplazamiento acumulado del diseño (CLS) de 0,1 o menos.
- **El listado público con un solo sorteo o ninguno** (HU-10): sin paginación; sin sorteos, el estado vacío de [003].

---

## Requisitos (Requirements) *(obligatorio)*

### Requisitos funcionales (Functional Requirements)

**Correcciones (HU-01)**

- **FR-001**: El formulario de premios DEBE mostrar cada campo bajo su encabezado visible en escritorio y con su rótulo visible en el teléfono. *(HU-01, AC-1.1)*
- **FR-002**: Ningún texto de la navegación, de los encabezados ni de las celdas de tablas DEBE partirse a mitad de palabra en ningún ancho; solo el contenido escrito por personas puede cortarse donde haga falta. *(AC-1.2)*
- **FR-003**: Las rutas de navegación DEBEN mostrar todos sus niveles en las dos interfaces. *(AC-1.3)*
- **FR-004**: Todo texto con una cantidad DEBE usar singular para 1 y plural para las demás. *(AC-1.4)*
- **FR-005**: Las dos interfaces DEBEN mostrar el mismo contenido en las páginas de error, en el panel del sorteo y en los formularios sin scripts. *(AC-1.5 a AC-1.7)*
- **FR-006**: Todo control DEBE medir al menos 44 × 44 px por debajo de 768 px. Se exceptúan los enlaces dentro de un texto y los de la ruta de navegación, que DEBEN medir al menos 24 px (WCAG 2.5.8). *(AC-1.8)*
- **FR-007**: El nombre accesible de todo enlace o botón DEBE comenzar con su texto visible. *(AC-1.9)*
- **FR-008**: La alineación de cada columna DEBE seguir RN-06. *(AC-1.10)*

**Sistema (HU-02)**

- **FR-009**: DEBE existir un documento de patrones de pantalla aprobado por el responsable, con los cinco patrones y las reglas RN-01 a RN-12, antes de modificar cualquier pantalla de HU-03 a HU-08. HU-01 no espera esa aprobación: corrige defectos frente a reglas ya aprobadas ([003], [004] y las decisiones del 30/11/2026), como excepción de la Constitución X. *(HU-02, AC-2.1)*
- **FR-010**: Cada componente compartido DEBE existir en las dos interfaces con el mismo aspecto, texto y nombre accesible, y figurar en la galería de componentes con todos sus estados en ambos temas. *(AC-2.2, AC-2.3)*
- **FR-011**: Toda página DEBE mantener el pie al final de la ventana cuando el contenido es corto, igualar el espacio superior e inferior de las tarjetas, evitar palabras solas en la última línea de los títulos y ajustar el color de la barra del navegador al tema. *(AC-2.4 a AC-2.7)*

**Aplicación de los patrones (HU-03 a HU-08)**

- **FR-012**: Las cinco confirmaciones DEBEN seguir la composición de RN-09 como página; las de eliminar una extracción y quitar un permiso, además, como diálogo con scripts. Esta feature no agrega confirmaciones en diálogo. *(HU-03, AC-3.5)*
- **FR-013**: Todos los formularios DEBEN seguir el patrón Formulario (RN-02, RN-01): campos alineados, acciones al pie, "Cancelar" secundario, principal a todo el ancho en el teléfono, controles con apariencia de control. *(HU-04)*
- **FR-014**: Los listados con filtros de Administración DEBEN seguir RN-03 y RN-04: filtros agrupados con aplicación explícita, total y filtros aplicados que se quitan de a uno, y acción masiva con su alcance. *(HU-05, AC-5.2 a AC-5.4, AC-5.7)*
- **FR-015**: La columna "Modalidad" de "Administrar sorteos" DEBE mostrar un resumen de una línea por sorteo calculado con los mismos estados que el panel del sorteo. *(AC-5.5)*
- **FR-016**: Todos los listados paginados DEBEN usar la paginación común de RN-10. *(AC-5.8, AC-10.1)*
- **FR-017**: Las páginas de detalle DEBEN seguir RN-08, con el paso siguiente como único botón principal cuando corresponda. *(HU-06, AC-6.1 a AC-6.3)*
- **FR-018**: Todos los estados DEBEN mostrarse con el único estilo de insignia y los colores de RN-05. *(AC-6.6)*
- **FR-019**: Todas las tablas DEBEN tener el mismo aspecto, y todos los estados vacíos, el componente común. *(AC-6.4, AC-6.5, AC-6.9)*
- **FR-020**: Resultados y Estadísticas DEBEN seguir sus composiciones propias del documento de patrones: un solo bloque de búsqueda con botones de nombre propio, botón propio para aplicar los filtros de Estadísticas, tabla de frecuencias compacta y gráfico legible a 360 px. *(HU-07)*
- **FR-021**: Toda pantalla de Administración DEBE mostrar ruta, "Volver" al nivel anterior con su nombre y un título igual al último nivel de la ruta. *(HU-08, AC-8.1, AC-8.3)*
- **FR-022**: Cada destino DEBE tener un único nombre en botones, rutas, títulos y enlaces "Volver" (RN-12), y los textos DEBEN usar la forma neutra. *(AC-8.2, AC-8.4)*
- **FR-023**: Todo texto nuevo o modificado DEBE registrarse con su texto anterior en el contrato de mensajes y aprobarse antes de implementarse ([003] contrato de mensajes). *(HU-01, HU-05, HU-07, HU-08)*

**Renovación visual (HU-09)**

- **FR-024**: Los colores, la forma de botones e insignias, las sombras, el encabezado global, los títulos y las tablas DEBEN seguir RN-11 en ambos temas y en las dos interfaces. *(HU-09, AC-9.1 a AC-9.8)*
- **FR-025**: La tipografía DEBE elegirla el responsable a partir de una prueba visual comparativa; si es una fuente propia, DEBE servirse desde la propia aplicación, sin terceros, con la del sistema como reserva. *(AC-9.9)*

**Cambios de comportamiento (HU-10, HU-11)**

- **FR-026**: El listado público "Todos los sorteos" DEBE dividirse en páginas, con la página en la dirección y enlaces de página que llevan a la sección del listado, sin exigir sesión, sin afectar "Últimos resultados" ni la búsqueda. *(HU-10)*
- **FR-027**: La entrada de Administración DEBE mostrar en cada opción su dato de estado, calculado en cada consulta con la misma evaluación que el listado de sorteos, sin guardarlo. Si el dato de una opción no se puede calcular, esa opción DEBE mostrarse con su nombre y su descripción, sin el dato, el resto de la página DEBE seguir funcionando y el error DEBE quedar registrado; se verifica con una prueba de integración (antes AC-11.6, Const. VI). *(HU-11)*

**Agregados de los patrones (HU-02, HU-04)**

- **FR-028**: Los formularios de Números, Premios, Cargar a mano, Modificar sorteo y Registrar/Editar jugada DEBEN, con scripts, pedir confirmación antes de salir con cambios sin guardar, en las dos interfaces y ante toda salida (cerrar, recargar y enlaces internos de la interfaz nueva). Es una mejora: sin scripts, el formulario funciona igual. *(AC-4.7)*
- **FR-029**: Al pasar de una pantalla a otra de la interfaz nueva con scripts, DEBE mostrarse el marcador de carga común mientras llegan sus datos. La carga inicial, la recarga y la navegación sin scripts DEBEN entregar la página completa, sin marcador ni transmisión por partes, de modo que funcione sin scripts (NFR-003) y una página inexistente responda como tal (AC-1.5). *(AC-2.8)*

### Requisitos de calidad (no funcionales)

- **NFR-001 (paridad)**: Cada cambio DEBE aplicarse a las dos interfaces a la vez; una misma prueba de recorrido DEBE pasar en las dos.
- **NFR-002 (accesibilidad)**: Contraste AA en ambos temas; sin incidencias críticas ni graves en las revisiones automáticas de accesibilidad (incluido WCAG 2.1 A); foco visible; todo usable con teclado y lector de pantalla.
- **NFR-003 (sin scripts)**: Toda pantalla DEBE funcionar sin scripts; los scripts solo mejoran ([003] NFR-007).
- **NFR-004 (adaptación)**: Sin desplazamiento horizontal desde 360 px, con zoom al 200 % y en ambos temas.
- **NFR-005 (rendimiento)**: Ninguna historia DEBE aumentar el código que se descarga para ejecutar en el navegador por encima del presupuesto de [003] (R-24); la tipografía, si se elige una propia, pesa como mucho 120 kB en total (hasta dos `woff2` de subconjunto latino de ≤ 60 kB cada uno; se precarga solo el normal) y se mide aparte.
- **NFR-006 (sin datos nuevos)**: Ninguna historia DEBE guardar datos nuevos; los resúmenes y datos de estado se calculan en cada consulta.
- **NFR-007 (respuesta de la entrada de Administración)**: Con 1.000 sorteos cargados, la entrada de Administración con sus datos de estado DEBE mostrarse en 2 segundos o menos, como el listado de [004] NFR-009.

### Reglas de presentación

| ID | Regla | Estado | Historias |
|----|-------|--------|-----------|
| RN-01 | **Acción principal**: como mucho un botón principal por pantalla (puede no haber ninguno); en el panel del sorteo, como mucho uno por bloque, solo si el bloque está listo para avanzar. Por debajo de 768 px, el botón principal de la pantalla y el de cada formulario ocupan el ancho y el secundario queda debajo. El botón del encabezado global queda fuera de la regla. | Aprobada (P-04, [003] RN-11) | HU-04, HU-05, HU-06 |
| RN-02 | **"Cancelar"**: siempre botón secundario, a la izquierda de la acción, en formularios y confirmaciones. En el DOM va antes que la acción; por debajo de 768 px se ve debajo de ella (RN-01), y esa diferencia entre el orden visual y el del foco está aceptada (CHK029). | Aprobada (auditoría UX-FOR-05) | HU-03, HU-04 |
| RN-03 | **Filtros de un listado**: entre el encabezado de la página y el listado; agrupados por concepto con su nombre; cada rango "desde/hasta" junto; se aplican solo con su botón "Aplicar filtros" (secundario), nunca al cambiar un control; plegados en el teléfono bajo "Filtros (n)" y desplegados en escritorio donde el navegador lo permite sin scripts (en los demás quedan plegados también en escritorio, como mejora progresiva). Estadísticas y la búsqueda pública toman la ubicación y el botón explícito, con su composición propia. | Aprobada (P-06) | HU-05, HU-07 |
| RN-04 | **Barra de resultados**: arriba del listado, el total anunciado a los lectores de pantalla, cada filtro aplicado con su control para quitarlo (que lleva al mismo listado sin ese filtro; en forma de píldora con borde de campo y el ✕ al final, "Año: 2026 ✕", distinta de las insignias), "Quitar filtros" y la acción masiva con su alcance en el texto. Reemplaza el resumen en texto de [004] AC-6.6. | Aprobada (P-06) | HU-05 |
| RN-05 | **Insignias y color de estado**: un único estilo de insignia, siempre con icono y texto. Ámbar solo para lo que pide atención; verde solo para lo correcto o terminado ("publicado", "con premio", "Listo para publicar", "Completo"); rojo solo para error; azul para información sin acción pendiente o un proceso en marcha ("corrección en preparación", "Corregido"); gris para "Sin cargar", "Sin pendientes" y estados sin novedad. "Observado" y "En revisión" van en ámbar; "Premio pendiente de determinación", en gris. Excepción: las etiquetas de extracción conservan los colores de [003] RN-01 ("Finalizada" verde, "En curso" azul). El texto en ámbar nunca va sobre un fondo apagado (`muted`). | Aprobada (auditoría § 9.4; colores y excepción del 30/11/2026, `/speckit-plan`; verde, azul y fondo del 30/11/2026, `/speckit-checklist`) | HU-05, HU-06 |
| RN-06 | **Alineación de columnas**: importes, cantidades y porcentajes a la derecha, con su encabezado también a la derecha; números de sorteo, fechas y textos a la izquierda. Todas las cifras con dígitos de ancho fijo. | Aprobada (auditoría UX-TAB-02) | HU-01, HU-06 |
| RN-07 | **Tarjetas y secciones**: una tarjeta representa una entidad (un sorteo, una jugada, un formulario); las partes de un detalle son secciones con título y separador, nunca tarjetas dentro de tarjetas. | Aprobada (auditoría § 9.1) | HU-06 |
| RN-08 | **Encabezado de página**: ruta (en Administración) → "Volver" al nivel anterior con su nombre → título con la insignia de estado al lado → datos de la entidad → acciones de la página a la derecha en escritorio y debajo, a todo el ancho, en el teléfono. | Aprobada (auditoría § 9.3, P-11) | HU-06, HU-08 |
| RN-09 | **Confirmación**: misma composición como página y como diálogo: tarjeta centrada; título en forma de pregunta con el nombre de la entidad; datos de la entidad; aviso de consecuencias (de error si es irreversible); campo de confirmación si corresponde; "Cancelar" (con el foco inicial) a la izquierda y la acción (destructiva con icono, o principal) a la derecha; ruta y "Volver" arriba. | Aprobada (auditoría § 6.2) | HU-03 |
| RN-10 | **Paginación**: una sola variante en todos los listados paginados: números de página con la actual señalada, "Anterior", "Siguiente" y "Página N de M"; por debajo de 768 px, solo la primera, la actual y la última página; conserva filtros y orden en la dirección. Enmienda [003] RN-07 (que sigue fijando 20 elementos por página en Extracción histórica). | Aprobada (P-07) | HU-05, HU-10 |
| RN-11 | **Renovación visual** (valores medidos en la dirección visual § 6 a § 8): **claro** — fondo `#FAFAF9`, superficie `#FFFFFF`, apagado `#F0EFED`, texto `#1C1917`, texto secundario `#57534E`, separador `#E4E2DE`, borde de campo `#78716C`, insignia neutral `#ECEBE8`/`#44403C`; el azul de acción y los colores de estado sin cambios. **Oscuro** — fondo `#161616`, superficie `#1D1D1D`, apagado `#282828`, texto `#EDEDED`, texto secundario `#A3A3A3`, separador `#2E2E2E`, borde de campo `#8A8A8A`, botón principal `#2563EB` con texto `#FFFFFF` (cursor `#1D4ED8`), insignia neutral `#2E2E2E`/`#E5E5E5`. **Forma** — botones en píldora; campos con radio de 8 px; tarjetas de 12 px; insignias de 6 px sin borde. **Sombras** — bordes de 1 px en lugar de sombra; sombra solo en lo que flota (menú ⋮, avisos breves, diálogos). **Títulos** — página 32 px y sección 24 px en peso 600 con interletraje −0,02 em; título de tarjeta 18 px. **Tablas** — rótulos de 14 px, peso 500, color apagado, sin banda de fondo. **Encabezado global** — sobre el fondo de la página con borde inferior; sección actual con un único indicador. **Bolillas** — más grandes solo en los últimos resultados y en la comparación de jugada. Enmienda [003] RN-11 (sombras) y RN-12 (fondo y texto). | Aprobada (P-02, P-15) | HU-09 |
| RN-12 | **Vocabulario por destino**: cada destino tiene un único nombre en el botón que lleva a él, la ruta, el título y el enlace "Volver" (por ejemplo, "Extracción histórica", "Cargar a mano", "Administrar sorteos"); las acciones conservan su nombre en todo el recorrido ([003] RN-10, glosario). Única excepción: el botón "Extraer sorteo" (AC-5.1, [004] AC-3.2) lleva a "Extracción histórica". | Aprobada (auditoría UX-TXT-03; excepción del 30/11/2026, `/speckit-plan`) | HU-08 |

### Entidades clave (Key Entities)

Esta feature no agrega datos guardados (NFR-006).

- **Patrón de pantalla**: composición documentada para un tipo de pantalla (Listado con filtros, Detalle, Formulario, Estado vacío, Confirmación), con sus reglas y ejemplos; vive en el documento de patrones.
- **Componente compartido**: pieza de interfaz con el mismo aspecto, texto y nombre accesible en las dos interfaces, con sus estados en la galería.
- **Resumen de modalidades de un sorteo** (calculado): cantidad de bloques publicados sobre el total de bloques del sorteo y cantidad de bloques sin cargar, en borrador, observados y con corrección en preparación (HU-05, AC-5.5).
- **Dato de estado de una opción de Administración** (calculado): cantidad de sorteos "Listos para publicar" y "Con errores bloqueantes" según [004] RN-22, y cantidad de cuentas administradoras (HU-11, D-02).

### Dependencias

- [003]: componentes, tokens, contrato de mensajes, glosario, convivencia de las dos interfaces y presupuesto de rendimiento.
- [004]: "Administrar sorteos" (páginas, filtros, columna "Revisión", publicación de los filtrados), ruta de navegación, carga de archivos y permisos.
- [001] y [002]: pantallas de resultados, jugadas, estadísticas y extracción histórica, sin cambios de reglas.

---

## Criterios de éxito (Success Criteria) *(obligatorio)*

### Resultados medibles (Measurable Outcomes)

- **SC-001**: En el formulario de premios, una persona sin lector de pantalla identifica qué dato va en cada uno de los campos de una categoría guiándose solo por lo visible, sin error, en el 100 % de los campos.
- **SC-002**: Cero palabras partidas a la mitad en la navegación y en las tablas a 768, 820, 880, 1024, 1280 y 1440 px, y en el menú abierto a 360 y a 768 px, en ambos temas y en las dos interfaces.
- **SC-003**: Con 50 sorteos en una página, "Administrar sorteos" mide como mucho 4.000 px de alto a 1280 px y 12.000 px a 360 px (hoy, con 24 sorteos, 5.698 y 13.541 px).
- **SC-004**: Las 33 pantallas del inventario de la auditoría tienen como mucho un botón principal (uno por bloque en el panel del sorteo); los dos listados con filtros de Administración comparten una única composición de filtros; las cinco confirmaciones, una única composición.
- **SC-005**: Las revisiones automáticas de accesibilidad no informan incidencias críticas ni graves en ninguna de las 33 pantallas, en las dos interfaces, a 360 y a 1280 px, en ambos temas; ninguna pantalla tiene desplazamiento horizontal a 360 px.
- **SC-006**: Todos los controles miden al menos 44 px de alto a 360 px en todas las pantallas.
- **SC-007**: Para cada estado de pantalla recorrido en la auditoría (40 estados, enumerados en el guion `npm run capturas -w e2e` de la Etapa 0, cuyas capturas son también la línea base de AC-8.3), las dos interfaces muestran el mismo título, los mismos encabezados y los mismos botones.
- **SC-008**: Todos los pares de color de ambos temas cumplen AA (texto ≥ 4,5:1; iconos, bordes de campos y foco ≥ 3:1).
- **SC-009**: Ninguna pantalla supera el presupuesto de código para ejecutar en el navegador de [003] (R-24), medido con `npm run lhci` al cerrar cada etapa.
- **SC-010**: En una prueba con al menos 5 personas con perfil de administrador, al menos 4 identifican sin ayuda, en menos de 30 segundos, qué bloque de un sorteo se puede publicar y cómo quitar un filtro aplicado. *(Se mide después del cierre; no condiciona terminar la feature.)*
- **SC-011**: En una prueba con al menos 5 visitantes en el teléfono, al menos 4 encuentran un sorteo por número y aplican un período en Estadísticas sin pulsar un botón equivocado. *(Se mide después del cierre; no condiciona terminar la feature.)*

---

## Supuestos (Assumptions)

- No hay un archivo de Figma vigente ([003] P-02): el archivo de tokens del repositorio es la fuente de verdad de los valores visuales, y el documento de patrones (`ui/patrones.md`) la de la composición.
- La conmutación de [003] Etapa 3 queda en pausa hasta terminar esta feature (P-03); ningún cambio de esta feature se publica en la misma ventana que una conmutación ([003] R-28).
- Los textos nuevos y modificados (plurales, títulos, vocabulario, forma neutra, búsqueda) se proponen con su texto anterior en el contrato de mensajes durante el plan y los aprueba el responsable (FR-023).
- Hasta que el responsable elija la tipografía (AC-9.9), se usa la del sistema.
- La revisión manual con lector de pantalla (NVDA) y las pruebas con personas de SC-010 y SC-011 las coordina el responsable, como en [003]. Las pruebas con personas se hacen después de cerrar la feature: su resultado se registra y, si alguna no alcanza 4 de 5, las mejoras se proponen en otra feature.
- El listado público paginado (HU-10) conserva el orden actual (más reciente primero) y las direcciones existentes; "Últimos resultados" y la búsqueda no cambian.
- Las capturas de antes de cada historia se toman con los mismos anchos, temas y estados que la auditoría, para comparar.

---

## Decisiones pendientes

### D-01 — Sorteos por página en el listado público (HU-10) — **Resuelta (30/11/2026)**

**20 por página**, como la Extracción histórica ([003] RN-07): páginas cortas en el teléfono (AC-10.1).

### D-02 — Dato de estado de cada opción de Administración (HU-11) — **Resuelta (30/11/2026)**

"Administrar sorteos": cuántos sorteos están "Listos para publicar" y cuántos "Con errores bloqueantes", cada cantidad como enlace al listado filtrado por esa revisión. "Administrar permisos": cuántas cuentas administradoras hay, sin enlace (AC-11.1, AC-11.2).

### D-03 — Unidades de los límites de subida — **Resuelta (30/11/2026)**

**"MB"** como simplificación aprobada (P-13): la interfaz dice "5 MB" y "50 MB"; los límites reales (5 y 50 MiB) son algo mayores, de modo que nunca se rechaza un archivo que respete lo que dice la pantalla (AC-8.5).

### D-04 — Borde de la grilla de números de la jugada — **Resuelta (30/11/2026)**

**Borde de campo** (P-12): las casillas no elegidas de la grilla 00 a 45 usan el mismo borde que los demás campos, con contraste de al menos 3:1 (AC-4.5).

---

## Relación con las especificaciones anteriores

| Spec | Regla o contrato | Cambio |
|------|------------------|--------|
| [003] | RN-11 (sistema visual) | "Sombra sutil" en tarjetas → borde fino; sombra solo en lo que flota; botones en píldora (RN-11 de esta spec). Se mantienen "un único botón principal por pantalla" y "en móvil, botones principales a todo el ancho" |
| [003] | RN-12 (paleta) | Fondo `#F3F4F6` → `#FAFAF9` y texto `#1F2937` → `#1C1917`; el azul `#1E40AF`, el naranja y los colores de estado no cambian; en oscuro, el botón principal pasa a azul con texto blanco |
| [003] | RN-07 (paginación) | Se agregan los números de página (RN-10 de esta spec); se conservan los 20 elementos por página en Extracción histórica |
| [003] | Contrato de tokens | Valores nuevos de RN-11 con su contraste medido |
| [003] | Contrato de componentes | Componentes nuevos (encabezado de página, barra de resultados, filtro aplicado, lista de datos) y consolidados (insignia, confirmación, filtros, paginación); `Button` en píldora; ampliación del uso del icono `x`; "Ver" sin el icono `eye` |
| [003] | FR-035 (forma neutra) | Se aplica también a los textos de administración migrados con voseo (P-09); se aclara la línea correspondiente de `CLAUDE.md` |
| [004] | AC-6.6 (resumen de filtros) | El resumen en texto se reemplaza por los filtros aplicados que se quitan de a uno (RN-04) |
| [004] | AC-7.1 (columnas del listado) | La columna "Modalidad" se mantiene, presentada como resumen de una línea (AC-5.5) |
| [004] | AC-3.2 (botones de "Administrar sorteos") | Sin cambios: "Extraer sorteo" y "Cargar sorteo" quedan iguales entre sí, como secundarios (P-04) |
| [004] | AC-3.5 (ruta de navegación) | Sin cambios (P-11) |

Cada enmienda rige desde que se fusiona la etapa que la aplica (plan, "Fases de implementación"): componentes, patrones y RN-07 de [003] desde las Etapas 2 y 3; tokens, RN-11 y RN-12 de [003] desde la Etapa 5; AC-6.6 y AC-7.1 de [004] desde HU-05. Hasta entonces, cada pantalla se verifica con las reglas vigentes.

---

## Propuestas futuras (fuera del alcance de esta especificación)

- Un archivo de diseño (Figma) que refleje los tokens y patrones aprobados, si el proyecto vuelve a usarlo.
- Filtros u orden en las pantallas públicas más allá de las páginas de HU-10.

---

## Trazabilidad

| Historia | Escenarios | Requisitos | Reglas | Éxito | Hallazgos de la auditoría |
|----------|------------|------------|--------|-------|---------------------------|
| HU-01 | AC-1.1 a AC-1.11 | FR-001 a FR-008, FR-023 | RN-06 | SC-001, SC-002, SC-006, SC-007 | UX-FOR-01, UX-NAV-01, UX-NAV-02, UX-TXT-01, UX-PAR-01 a 03, UX-A11Y-01, UX-A11Y-04, UX-TAB-02, UX-FOR-06 |
| HU-02 | AC-2.1 a AC-2.8 | FR-009 a FR-011, FR-029 | RN-01 a RN-12 | SC-004 | UX-SIS-01, UX-SIS-02, UX-SIS-04, UX-A11Y-06 |
| HU-03 | AC-3.1 a AC-3.5 | FR-012 | RN-02, RN-09 | SC-004 | UX-ACC-04, UX-FOR-05 |
| HU-04 | AC-4.1 a AC-4.7 | FR-013, FR-028 | RN-01, RN-02 | SC-006, SC-010 | UX-FOR-02 a 05, UX-ACC-03, UX-A11Y-05, UX-TXT-04 |
| HU-05 | AC-5.1 a AC-5.10 | FR-014 a FR-016 | RN-01, RN-03 a RN-05, RN-10 | SC-003, SC-004, SC-010 | UX-FIL-01, 03, 04, 05, 08, UX-TAB-01, UX-TAB-06, UX-ACC-01, UX-A11Y-03 |
| HU-06 | AC-6.1 a AC-6.9 | FR-017 a FR-019 | RN-05, RN-07, RN-08 | SC-010 | UX-ACC-02, UX-TAB-03, UX-TAB-04, UX-TXT-05, UX-SIS-05, UX-NAV-03 |
| HU-07 | AC-7.1 a AC-7.6 | FR-020 | RN-03 | SC-011 | UX-FIL-02, UX-FIL-06, UX-TAB-05, UX-A11Y-02 |
| HU-08 | AC-8.1 a AC-8.5 | FR-021 a FR-023 | RN-08, RN-12 | SC-004 | UX-NAV-03 a 05, UX-TXT-02 a 04, UX-SIS-03 |
| HU-09 | AC-9.1 a AC-9.10 | FR-024, FR-025 | RN-11 | SC-008 | UX-SIS-06; dirección visual |
| HU-10 | AC-10.1 a AC-10.5 | FR-016, FR-026 | RN-10 | SC-005 | UX-FIL-07 |
| HU-11 | AC-11.1 a AC-11.5 | FR-027, NFR-007 | RN-05 | — | UX-ACC-05 |
