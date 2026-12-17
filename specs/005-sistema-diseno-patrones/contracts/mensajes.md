# Catálogo de mensajes — textos nuevos y modificados de la spec 005

**Plan**: [../plan.md](../plan.md) | **Catálogos anteriores**: [003](../../003-modernizacion-ui-ux/contracts/mensajes.md) (reglas de redacción y formato, sin cambios), [004](../../004-administracion-carga-csv/contracts/mensajes.md) | **Research**: R-03, R-20 | **Requisito**: FR-023 (todo texto nuevo o modificado se registra con su texto anterior y se aprueba **antes** de implementarse)

**Formato verificable** (el de [003]): una clave por fila; el texto es la celda "Ahora" (o "Texto" en las claves nuevas) hasta la primera marca. La prueba `tests/unit/test_mensajes_catalogo.py` suma este catálogo a los de [001] a [004]: para una clave que figura aquí, manda este texto.

**Marcas**: **✓** texto aprobado · **‡** texto propuesto, **pendiente de aprobación** del responsable · sin marca: cambio mecánico (gemela singular de una clave existente con el mismo texto en singular).

**Aprobación (T004, FR-023)**: el responsable aprobó el **30/11/2026** todos los textos que figuraban con ‡ (§§ 4 a 9 y § 11) y las tres claves agregadas en § 12; desde entonces llevan ✓. Hoy no queda ningún texto pendiente.

**Gemelas en singular** (R-03): `‹clave›_uno` se usa cuando la cantidad vale 1; `‹clave›` en cualquier otro caso (0 incluido). En la tabla, la fila de la gemela muestra solo el texto en singular.

**Forma neutra** ([003] D-01, FR-035; spec 005 P-09, AC-8.4): sin voseo, tuteo ni usted. Se aclara en `CLAUDE.md` que "sin cambiar la redacción" de los rótulos migrados no impide neutralizarlos con aprobación.

---

## 1. Reglas que se agregan a las de [003] § 1

6. **Cantidades** (FR-004): todo texto con una cantidad que puede valer 1 tiene su gemela `_uno`. Si un texto tiene varias cantidades, se redacta como "rótulo: cantidad" para no combinar plurales.
7. **Nombre por destino** (RN-12): el destino tiene el mismo nombre en el botón, la ruta, el título y "Volver" (tabla en [patrones.md](../../../ui/patrones.md) § 4.6). Excepción: "Extraer sorteo" → "Extracción histórica".
8. **"Volver"** = "← " + nombre del nivel anterior de la ruta.
9. **Nombre accesible** = empieza con el texto visible (FR-007).
10. **Ejemplos de importe** con separador de miles: "1.500,50" (AC-4.6; `dominio/importes.py` lo acepta).

## 2. Plurales (HU-01, AC-1.4, UX-TXT-01)

| Clave | Antes | Ahora |
|-------|-------|-------|
| `comp.aciertos_sin_premio_uno` | — | 1 acierto — Sin premio ✓ |
| `rot.n_aciertos_uno` | — | 1 acierto ✓ |
| `rot.n_aciertos_conjunto_uno` | — | 1 acierto en el conjunto |
| `rot.n_ganadores_uno` | — | 1 ganador |
| `est.huecos_uno` | — | El período incluye 1 sorteo sin información disponible para esta modalidad ✓ |
| `eliminar.jugadas_uno` | — | Se elimina 1 jugada de usuarios ✓ |
| `jugada.faltan_uno` | — | Falta 1 número |
| `form.no_avanza_uno` | — | No se puede continuar: hay 1 campo con error |
| `ext.avance_uno` | — | {n} de 1 sorteo procesado |
| `ext.termino_advertencias_uno` | — | La extracción terminó con advertencias: 1 sorteo requiere revisión |
| `ext.termino_error_uno` | — | La extracción terminó con error: 1 sorteo no se pudo recuperar |
| `obs.numeros_cantidad_uno` | — | {modalidad}: la fuente publica 1 número en lugar de seis. No se usan. |
| `rot.est_numero_consultado_uno` | — | El {numero} salió en {frecuencia} de 1 sorteo considerado ({porcentaje}). |
| `carga.avance_uno` | — | {procesados} de 1 archivo procesado |
| `carga.fila_columnas_uno` | — | Fila {fila}: tiene 1 columna y el encabezado tiene {esperadas} |
| `revision.bloques_uno` | — | {situacion}: 1 bloque |
| `lote.sin_confirmar_ayuda_uno` | — | Sin confirmar las advertencias se publica 1 bloque |
| `lote.publicar_n_uno` | — | Publicar 1 bloque |
| `lote.avance_uno` | — | {procesados} de 1 bloque procesado |
| `lote.en_curso_uno` | — | Hay una publicación de sorteos filtrados en curso, iniciada por {correo}: {procesados} de 1 bloque. |
| `lote.terminado` | Se publicaron {publicados} bloques de {sorteos} sorteos; {fuera} quedaron fuera. | Publicación terminada. Bloques publicados: {publicados}. Sorteos: {sorteos}. Bloques que quedaron fuera: {fuera}. ✓ (aprobado el 30/11/2026) |
| `listado.rango_uno` | — | 1 sorteo ✓ (con un solo resultado, en lugar de "Sorteos 1 a 1 de 1") |

**Excluidas de la regla**, con su motivo (lista cerrada de la prueba): `rot.adm_categoria_ganadora` (una categoría premia 4 o más aciertos), `comp.numeros_resaltados`, `rot.res_numeros_distintos` y `rot.conjunto_explicacion` (el conjunto tiene 6 números o más), `pag.pagina` (sin sustantivo), `lote.sin_filtros` (la cantidad va entre paréntesis, sin sustantivo).

## 3. Correcciones de HU-01

| Clave | Antes | Ahora |
|-------|-------|-------|
| `rot.costo_ayuda` | Por ejemplo, 1500,50 | Por ejemplo, 1.500,50 ✓ |
| `jugada.importe_formato` | El importe debe tener hasta dos decimales (por ejemplo, 1500,50) | El importe debe tener hasta dos decimales (por ejemplo, 1.500,50) ✓ |
| `jugada.costo_invalido` | El importe debe ser mayor o igual a cero y tener hasta dos decimales (por ejemplo, 1500,50) | El importe debe ser mayor o igual a cero y tener hasta dos decimales (por ejemplo, 1.500,50) ✓ |
| `eliminar.ruta` (nueva; arma el último nivel de la ruta con el número como texto, UX-NAV-02) | — | Eliminar sorteo N.º {numero} ✓ |
| `nav.logotipo` (nombre accesible del enlace del logotipo, AC-1.9) | QUINI_6, ir al inicio | QUINI_6 ✓ (el isotipo "Q6" queda oculto para los lectores) |

## 4. Listados con filtros (HU-05)

| Clave | Antes | Texto / Ahora |
|-------|-------|---------------|
| `resumen.bloques_publicados` | — | {n} de {m} bloques publicados ✓ |
| `resumen.sin_cargar` | — | {n} sin cargar ✓ (invariable) |
| `resumen.en_borrador` | — | {n} en borrador ✓ (invariable) |
| `resumen.observados` | — | {n} observados ✓ |
| `resumen.observados_uno` | — | 1 observado ✓ |
| `resumen.con_correccion` | — | {n} con corrección en preparación ✓ (invariable) |
| `resumen.sin_modalidades` | — | Sin modalidades aplicables ✓ |
| `filtros.grupo_sorteo` | — | Sorteo ✓ |
| `filtros.grupo_fecha` | — | Fecha del sorteo ✓ |
| `filtros.grupo_situacion` | — | Situación ✓ |
| `listado.filtros_n` | — | Filtros ({n}) ✓ |
| `listado.filtros_aplicados` | ({n} aplicados) | *(se retira: lo reemplaza `listado.filtros_n`)* |
| `filtro.aplicado` | — | {rotulo}: {valor} ✓ ("Año: 2026") |
| `filtro.quitar_nombre` | — | {filtro}, quitar filtro ✓ (decidido el 30/11/2026) |
| `filtro.lista` | — | Filtros aplicados ✓ (nombre de la lista) |
| `listado.publicar_n` | — | Publicar los {n} sorteos filtrados ✓ |
| `listado.publicar_n_uno` | — | Publicar el sorteo filtrado ✓ |
| `ext.filtrar` | Filtrar | Aplicar filtros ✓ (mismo texto que `listado.aplicar`) |
| `ext.rango` | — | Extracciones {desde} a {hasta} de {total} ✓ |
| `ext.rango_uno` | — | 1 extracción ✓ |
| `vacio.filtro.accion` | Limpiar filtros | Quitar filtros ✓ (el mismo nombre que en la barra de resultados) |
| `listado.ver` | Ver sorteo | *(se retira del ⋮, AC-5.6)* |
| `pag.ir_a` | — | Página {n} ✓ (nombre accesible del enlace de cada número) |
| `pag.nav` | — | Paginación ✓ (si no existe ya en el catálogo con ese texto) |

## 5. Confirmaciones (HU-03)

| Clave | Antes | Ahora |
|-------|-------|-------|
| `jugada.eliminar_titulo` (nueva) | — | ¿Eliminar la jugada del sorteo N.º {N}? ✓ |
| `jugada.confirmar_eliminacion` | ¿Eliminar esta jugada? Esta acción no se puede deshacer. | Esta acción no se puede deshacer. ✓ (la pregunta pasa al título) |
| `ext.eliminar_pregunta` (nueva) | — | ¿Eliminar la extracción del {fecha_hora}? ✓ |
| `ext.eliminar_confirmar` | ¿Eliminar la extracción del {fecha_hora} ({desde} al {hasta})? Esta acción no se … | Período: {desde} al {hasta}. Esta acción no se puede deshacer. ✓ (la pregunta pasa al título; el período, a la lista de datos) |
| `rot.adm_publicar_pregunta` (nueva) | — | ¿Publicar {bloque} de {modalidad}? ✓ |
| `eliminar.escribir_numero` | Escriba el número del sorteo para confirmar | Escribir el número del sorteo para confirmar ✓ |

## 6. Consultas públicas (HU-07)

| Clave | Antes | Texto / Ahora |
|-------|-------|---------------|
| `rot.boton_buscar_numero` | — (antes `rot.buscar`, "Buscar") | Buscar por número ✓ |
| `rot.boton_buscar_fecha` | — (antes `rot.buscar`, "Buscar") | Buscar por fecha ✓ |
| `busqueda.sin_sorteo` | — | No hay un sorteo N.º {N} ✓ |
| `busqueda.sin_sorteo_explicacion` | — | El número no corresponde a ningún sorteo cargado. Probar con otro número o buscar por fecha. ✓ |
| `busqueda.sin_fecha` | — | No hay sorteos del {fecha} ✓ |
| `busqueda.sin_fecha_explicacion` | — | Probar con otra fecha o buscar por número. ✓ |
| `busqueda.ver_todos` | — | Ver todos los sorteos ✓ |
| `est.aplicar` | — | Aplicar ✓ |
| `est.periodo` | — | Período ✓ (leyenda del grupo) |
| `res.rango` | — | Sorteos {desde} a {hasta} de {total} ✓ (listado público, HU-10) |
| `res.rango_uno` | — | 1 sorteo ✓ |

**Enmienda del 13/12/2026** (aprobada por el responsable): se registran las claves que agregó el commit 9437b16 ("nueva pantalla de Resultados", 05/12/2026): el último sorteo y los sorteos anteriores, la búsqueda por número o fecha, "Mostrar más sorteos" y "Mis 6 números". Los textos son los vigentes en `dominio/mensajes.py`.

| Clave | Antes | Texto |
|-------|-------|-------|
| `res.ultimo` | — | Último sorteo ✓ |
| `res.anteriores` | — | Sorteos anteriores ✓ |
| `res.anteriores_corto` | — | Anteriores ✓ |
| `res.que_ver` | — | Qué sorteos ver ✓ |
| `res.mis_numeros` | — | Mis 6 números ✓ |
| `res.mis_numeros_ayuda` | — | Escribilos y se pintan en cada jugada donde salieron. ✓ |
| `res.mi_numero` | — | Número {posicion} de 6 ✓ |
| `res.repetido` | — | El {nn} está repetido ✓ |
| `res.borrar` | — | Limpiar ✓ |
| `res.buscar` | — | Número o fecha del sorteo ✓ |
| `res.buscar_ejemplo` | — | {numero} o {fecha} ✓ |
| `res.mostrar_mas` | — | Mostrar más sorteos ✓ |
| `res.mas_recientes` | — | Volver a los más recientes ✓ |
| `res.ver_premios` | — | Ver premios del sorteo ✓ |
| `res.por_ganador` | — | Importe por ganador ✓ |
| `res.destinado` | — | Destinado a la categoría ✓ |

## 7. Navegación, títulos y vocabulario (HU-08, RN-12)

| Clave | Antes | Ahora |
|-------|-------|-------|
| `ext.titulo` | Extracción histórica de sorteos | Extracción histórica ✓ |
| `rot.adm_extraccion` | Extracción histórica de sorteos | Extracción histórica ✓ |
| `adm.extraer` | Extraer sorteo | Extraer sorteo ✓ (sin cambio: excepción de RN-12) |
| `ext.titulo_detalle` (nueva; `h1` del detalle) | — (repetía `ext.titulo`) | Extracción del {fecha_hora} ✓ |
| `carga.titulo_manual` (nueva; `h1` de "Cargar a mano") | — (repetía "Cargar sorteo") | Cargar a mano ✓ |
| `nav.volver_sorteos` | ← Sorteos | ← Administrar sorteos ✓ |
| `admin.volver_listado` | ← Sorteos | ← Administrar sorteos ✓ |
| `listado.volver` | Volver a sorteos | ← Administrar sorteos ✓ |
| `nav.volver_administracion` (nueva) | — | ← Administración ✓ |
| `nav.volver_sorteo` (nueva) | — | ← Sorteo N.º {numero} ✓ |
| `nav.volver_permisos` (nueva) | — | ← Administrar permisos ✓ |
| `nav.volver_cargas` (nueva) | — | ← Cargar sorteo ✓ |
| `nav.volver_jugada` (nueva) | — | ← Jugada del sorteo N.º {N} ✓ |
| `rot.adm_historial_titulo` | Historial de cambios del sorteo N.º {numero} | sin cambio (ya nombra el destino; la ruta usa el mismo texto) |
| `rot.adm_publicar_titulo` | {accion}: {bloque} de {modalidad} | Publicar {bloque} de {modalidad} ✓ (la ruta y el título nombran el destino; el botón conserva "Revisar y publicar" o "Publicar corrección") |

## 8. Entrada de Administración (HU-11)

| Clave | Texto |
|-------|-------|
| `adm.estado_listos` | {n} listos para publicar ✓ |
| `adm.estado_listos_uno` | 1 listo para publicar |
| `adm.estado_errores` | {n} con errores bloqueantes ✓ |
| `adm.estado_errores_uno` | 1 con errores bloqueantes |
| `adm.estado_ver_listos` | {n} listos para publicar: ver esos sorteos ✓ |
| `adm.estado_ver_listos_uno` | 1 listo para publicar: ver ese sorteo ✓ |
| `adm.estado_ver_errores` | {n} con errores bloqueantes: ver esos sorteos ✓ |
| `adm.estado_ver_errores_uno` | 1 con errores bloqueantes: ver ese sorteo ✓ |
| `adm.estado_sin_pendientes` | Sin pendientes ✓ |
| `adm.estado_admins` | {n} cuentas administradoras ✓ |
| `adm.estado_admins_uno` | 1 cuenta administradora |

**Conciliación con FR-007** (decidida el 30/11/2026, spec Clarifications `/speckit-plan`): el nombre accesible empieza con el texto visible y dice qué abre; AC-11.5 se actualizó con esta forma.

## 9. Forma neutra (HU-08, AC-8.4, P-09)

| Clave | Antes | Ahora |
|-------|-------|-------|
| `rot.adm_correccion_explicacion` | El público sigue viendo los valores publicados hasta que publiques la corrección. | El público sigue viendo los valores publicados hasta que se publique la corrección. ✓ |
| `rot.adm_borrador_explicacion` | Lo que guardes queda en Borrador y no es visible para el público. | Lo que se guarde queda en Borrador y no es visible para el público. ✓ |
| `rot.adm_premios_explicacion` | Las categorías son fijas. Dejá vacío un dato para registrarlo como no disponible. Importes con coma decimal (por ejemplo, 1.500,50). | Las categorías son fijas. Un dato vacío se registra como no disponible. Importes con coma decimal (por ejemplo, 1.500,50). ✓ |
| `carga.archivos_ayuda` | Puede elegir hasta 20 archivos, de 5 MB como máximo cada uno y 50 MB en total. | Hasta 20 archivos: 5 MB por archivo y 50 MB por lote. ✓ (AC-8.5, D-03) |
| `carga.sin_guardar` | Todavía no se guardó nada. Revise el resumen de cada archivo y confirme con "Cargar archivos". | Todavía no se guardó nada. Antes de confirmar con "Cargar archivos", conviene revisar el resumen de cada archivo. ✓ |
| `listado.numero_invalido` | Ingrese un número de sorteo válido. | El número de sorteo no es válido ✓ |
| `listado.fecha_invalida` | Ingrese una fecha válida, con el formato dd/mm/aaaa. | La fecha no es válida: el formato es dd/mm/aaaa ✓ |
| `listado.anio_invalido` | Elija un año de la lista. | El año tiene que ser uno de la lista ✓ |
| `listado.opcion_invalida` | Elija una opción de la lista. | La opción tiene que ser una de la lista ✓ |
| `lote.vencido` | La confirmación venció. Vuelva a elegir "Publicar sorteos filtrados". | La confirmación venció. Para publicar, es necesario volver a elegir "Publicar sorteos filtrados". ✓ |
| `admin.confirmar_advertencias` (nueva; hoy literal en `resultados/servicios.py`, "Confirmá expresamente las advertencias antes de publicar.") | — | Antes de publicar, es necesario confirmar expresamente las advertencias. ✓ |
| `admin.falta_cotejo` (agregada el 01/12/2026 en `/speckit-implement`, aprobada por el responsable: la encontró la prueba ampliada de T130) | Confirmá que cotejaste esta información con la fuente oficial. | Falta confirmar que la información se cotejó con la fuente oficial. ✓ |

La prueba `tests/unit/test_textos_prohibidos.py` suma las formas `publiques`, `guardes`, `Dejá`, `Confirmá`, `Puede elegir`, `Ingrese`, `Elija`, `Escriba`, `Revise`, `Vuelva`.

## 10. Textos literales de plantillas que se catalogan (UX-SIS-03)

Al aplicar cada patrón, los textos visibles literales de las plantillas tocadas ("Ver premios y detalle", "Premios", "Fuente:", "Marcar como Observado", "Editar", "Eliminar", "Guardar cambios", "Registrar jugada", "Cancelar"…) pasan al catálogo como `rot.*` **sin cambiar su redacción** ([003], `CLAUDE.md`). No requieren aprobación: no cambian. La tarea de cada historia lista las claves agregadas.

| Clave | Antes | Texto |
|-------|-------|-------|
| `rot.adm_correccion_insignia` | literal en `templates/resultados/admin/_estado.html` | corrección en preparación ✓ (insignia del encabezado del bloque, AC-1.6; HU-01, T026) |

## 11. Agregados de los patrones (AC-2.8, AC-4.7; `/speckit-checklist`)

| Clave | Texto |
|-------|-------|
| `gral.cargando` | Cargando… (existente, sin cambios: marcador de carga de AC-2.8) |
| `form.salir_sin_guardar` (nueva) | Hay cambios sin guardar. ¿Salir de todos modos? ✓ (confirmación de Next.js antes de seguir un enlace interno; al cerrar o recargar, el navegador muestra su propio texto, que no se puede cambiar) |

## 12. Claves agregadas en la puerta de textos (T004)

Las pedían los patrones y el contrato no las listaba (aprobadas el 30/11/2026).

| Clave | Antes | Texto |
|-------|-------|-------|
| `adm.numeros_leyenda` | — | Números sorteados ✓ (leyenda del formulario de números, AC-4.1) |
| `adm.numero_posicion` | — | {n} ✓ (rótulos "1" a "6" de los campos del formulario de números, AC-4.1) |
| `nav.volver_resultados` | — | ← Resultados ✓ ("Volver" del detalle público y de la búsqueda; hasta ahora usaban `nav.volver_sorteos`, que pasa a "← Administrar sorteos") |

Agregadas el 01/12/2026 (aprobadas por el responsable en `/speckit-implement`): el total de la barra de resultados de la variante sin filtros del patrón Listado (ui/patrones.md § 3.1, RN-04) en Mis jugadas, Cargas anteriores e Historial de permisos.

| Clave | Antes | Texto |
|-------|-------|-------|
| `jugada.rango` | — | Jugadas {desde} a {hasta} de {total} ✓ |
| `jugada.rango_uno` | — | 1 jugada ✓ |
| `carga.rango` | — | Cargas {desde} a {hasta} de {total} ✓ |
| `carga.rango_uno` | — | 1 carga ✓ |
| `permisos.rango` | — | Cambios {desde} a {hasta} de {total} ✓ |
| `permisos.rango_uno` | — | 1 cambio ✓ |

## 13. Estadísticas: resumen informativo, evolución del monto destinado y frecuencias (rediseño del 08/12/2026, corregido el 09/12/2026)

Agregadas el 08/12/2026 y corregidas el 09/12/2026 a pedido del responsable del proyecto (rama `rediseno-estadisticas`): resumen informativo del período, gráfico de líneas del monto destinado, POZO EXTRA en las estadísticas y encabezado de la hoja de frecuencias.

| Clave | Antes | Texto |
|-------|-------|-------|
| `est.premios_titulo` | — | Resumen Informativo - {modalidad} ✓ (título de la hoja de premios; corregido el 09/12/2026) |
| `rot.est_premios_periodo` | — | (Del {desde} al {hasta}) ✓ (junto al título) |
| `est.premios_destinado` | — | Destinado a premios ✓ |
| `est.premios_repartido` | — | Repartido entre ganadores ✓ |
| `est.premios_sorteos` | — | Sorteos ✓ |
| `est.premios_ganadores` | — | Ganadores ✓ |
| `est.premios_vacantes` | — | Cantidad de pozos vacantes ✓ (sorteos con la categoría de más aciertos sin ganadores) |
| `est.premios_casilleros` | — | Cada casillero es un sorteo: lleno, con ganadores; vacío, vacante. ✓ (aclaración de la tira de casilleros) |
| `rot.est_casillero_vacante` | — | N.º {sorteo} ({fecha}): vacante ✓ (título de un casillero) |
| `rot.est_casillero_ganado` | — | N.º {sorteo} ({fecha}): con ganadores ✓ (título de un casillero) |
| `est.premios_maximo` | — | Premio individual más alto ✓ |
| `est.premios_promedio` | — | Premio individual promedio ✓ (reemplaza al más bajo, 09/12/2026) |
| `est.premios_promedio_ayuda` | — | Lo repartido dividido por la cantidad de ganadores. ✓ |
| `est.premios_procedencia` | — | {categoria}, sorteo N.º {sorteo} del {fecha} ✓ |
| `est.premios_sin_ganadores` | — | Sin ganadores en el período ✓ |
| `est.premios_mas_frecuentes` | — | Los 6 números que más salieron ✓ (empates por número ascendente; solo describe el período (RN-47)) |
| `rot.est_mas_frecuente` | — | {numero}: {frecuencia} apariciones ({porcentaje}) ✓ (texto del globo de cada número) |
| `rot.est_mas_frecuente_uno` | — | {numero}: {frecuencia} aparición ({porcentaje}) ✓ |
| `est.premios_nota` | — | Lo destinado suma el pozo de cada sorteo: un pozo vacante se acumula y vuelve a contarse en el sorteo siguiente. El pozo mayor es la categoría con más aciertos. ✓ |
| `est.premios_sin_datos` | — | No hay premios publicados de {modalidad} en el período seleccionado ✓ |
| `est.evolucion_titulo` | — | Evolución del monto destinado ✓ |
| `est.evolucion_mostrar` | — | Mostrar ✓ (leyenda del grupo de enlaces) |
| `est.evolucion_todas` | — | Todas las modalidades ✓ |
| `rot.est_evolucion_grafico` | — | Monto destinado a premios en cada sorteo: {modalidades} ✓ (título del SVG) |
| `rot.est_evolucion_desc` | — | Del {desde} al {hasta}. Eje vertical en millones de pesos, desde cero. ✓ (descripción del SVG) |
| `rot.est_evolucion_punto` | — | {modalidad}, N.º {sorteo} ({fecha}): {monto} ✓ (título de cada punto) |
| `rot.est_millones` | — | $ {monto} M ✓ (importe en millones) |
| `est.evolucion_resumen` | — | Primer y último sorteo del período ✓ (nombre accesible de la lista de modalidades) |
| `est.evolucion_rango` | — | De {inicio} a {fin} ✓ |
| `est.tendencia_sube` | — | Subió {porcentaje} ✓ |
| `est.tendencia_baja` | — | Bajó {porcentaje} ✓ |
| `est.tendencia_sube_sin_base` | — | Subió ✓ (el primer sorteo destinó $ 0) |
| `est.tendencia_igual` | — | Sin cambios ✓ |
| `est.evolucion_pie` | — | Cada punto es un sorteo; el eje vertical empieza en cero. ✓ (hasta 40 sorteos por modalidad) |
| `est.evolucion_pie_picos` | — | Cada punto marca un pico (el monto más alto antes de una baja) o el último sorteo; el eje vertical empieza en cero. ✓ (con más de 40 sorteos, 09/12/2026) |
| `est.premio_extra_numeros` | — | En POZO EXTRA cuenta el conjunto de números de TRADICIONAL, LA SEGUNDA y REVANCHA de cada sorteo, sin repetir. ✓ |
| `rot.est_frecuencia_titulo` | — | Frecuencia de apariciones - {modalidad} ✓ (título de la hoja de números, 09/12/2026) |
| `rot.est_frecuencia_periodo` | — | ({n} sorteos del {desde} al {hasta}) ✓ (junto al título) |
| `rot.est_frecuencia_periodo_uno` | — | ({n} sorteo del {desde} al {hasta}) ✓ |
| `rot.est_barra_consultar` | — | Consultar el {numero}: {frecuencia} apariciones ✓ (nombre del enlace de cada barra) |
| `rot.est_barra_consultar_uno` | — | Consultar el {numero}: {frecuencia} aparición ✓ |
| `rot.est_grafico_pie` | Alto de cada barra proporcional a su cantidad de apariciones. La tabla siguiente tiene los mismos datos. | El alto de cada barra es proporcional a su cantidad de apariciones. ✓ (antes: «… La tabla siguiente tiene los mismos datos.») |

## 14. Ingresar: la boleta con talón (rediseño del 09/12/2026)

Agregada el 09/12/2026 a pedido del responsable del proyecto (rama `rediseno-ingresar`): bajada del talón de "Ingresar", debajo del título.

| Clave | Antes | Texto |
|-------|-------|-------|
| `cuenta.ingresar_bajada` | — | Para ver las jugadas guardadas y compararlas con los resultados oficiales. ✓ |

## 15. Crear cuenta: contraseña repetida y requisitos (rediseño del 09/12/2026)

Agregadas el 09/12/2026 a pedido del responsable del proyecto (rama `rediseno-registrarse`): la contraseña se escribe dos veces y cumple cinco requisitos ([001] NFR-005 enmendado, `dominio/contrasena.py`), que se marcan mientras se escribe. Reemplazan a `cuenta.contrasena_corta` y `rot.contrasena_ayuda` en Crear cuenta (las claves siguen en el catálogo).

| Clave | Antes | Texto |
|-------|-------|-------|
| `rot.repetir_contrasena` | — | Repetir contraseña ✓ |
| `cuenta.falta_repetir_contrasena` | — | Falta repetir la contraseña ✓ |
| `cuenta.contrasenas_distintas` | — | Las contraseñas no coinciden ✓ |
| `cuenta.contrasenas_coinciden` | — | Las contraseñas coinciden ✓ (bajo la contraseña repetida, con scripts) |
| `cuenta.contrasena_insegura` | — | La contraseña no cumple todos los requisitos ✓ |
| `cuenta.requisitos_titulo` | — | La contraseña necesita: ✓ |
| `cuenta.requisito_largo` | — | Al menos 10 caracteres ✓ |
| `cuenta.requisito_mayuscula` | — | Una letra mayúscula ✓ |
| `cuenta.requisito_minuscula` | — | Una letra minúscula ✓ |
| `cuenta.requisito_numero` | — | Un número ✓ |
| `cuenta.requisito_simbolo` | — | Un símbolo, como ! ? # $ % o - ✓ |
| `cuenta.requisito_cumplido` | — | (cumplido) ✓ (solo para lectores de pantalla) |
| `cuenta.requisito_pendiente` | — | (pendiente) ✓ (solo para lectores de pantalla) |
| `cuenta.ir_a_ingreso` | ¿Ya hay una cuenta? Ingresar | ¿Ya tienes una cuenta? Ingresar ✓ (pedido del responsable, 09/12/2026) |

## 16. Menú del encabezado: tema y ayuda (09/12/2026)

Agregadas el 09/12/2026 a pedido del responsable del proyecto (rama `menu-ajustes-ayuda`): el botón "Menú" se ve en todos los anchos y despliega el selector de tema (que deja el pie) y una sección de ayuda con preguntas frecuentes (`ui/patrones.md` § 4.2).

| Clave | Antes | Texto |
|-------|-------|-------|
| `ayuda.titulo` | — | Ayuda ✓ (título de la sección de ayuda del menú) |
| `ayuda.que_es` | — | ¿Qué es QUINI_6? ✓ |
| `ayuda.que_es_texto` | — | Un sitio para consultar los resultados, los premios y las estadísticas del Quini 6. Para consultar no hace falta una cuenta. QUINI_6 no vende apuestas ni realiza pagos. ✓ |
| `ayuda.sorteo` | — | ¿Cómo se consulta un sorteo? ✓ |
| `ayuda.sorteo_texto` | — | En Resultados están el último sorteo y la lista de los anteriores, con un buscador por número o por fecha. Cada sorteo muestra los números de cada modalidad y sus premios. ✓ |
| `ayuda.estadisticas` | — | ¿Qué muestran las estadísticas? ✓ |
| `ayuda.estadisticas_texto` | — | Cuántas veces salió cada número, los premios repartidos y la evolución del monto destinado en el período elegido. Describen sorteos pasados: no anticipan resultados. ✓ |
| `ayuda.cuenta` | — | ¿Para qué sirve una cuenta? ✓ |
| `ayuda.cuenta_texto` | — | Para guardar jugadas en Mis jugadas y compararlas con los resultados oficiales de cada sorteo. ✓ |
| `ayuda.fuente` | — | ¿De dónde salen los resultados? ✓ |
| `ayuda.fuente_texto` | — | Del extracto oficial que se indica en cada resultado. La información es de consulta: ante cualquier diferencia, vale el extracto oficial. ✓ |
