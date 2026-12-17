# Contrato de textos

**Plan**: [../plan.md](../plan.md) | **Research**: R-19 | **Base**: [003] [mensajes.md](../../003-modernizacion-ui-ux/contracts/mensajes.md)

Todos los textos entran al catálogo único `dominio/mensajes.py` ([003] R-13) y se exportan a `contratos/mensajes.json`. Tratamiento neutro ([003] D-01), "sorteo" como término único. **Spec** = redacción citada por la spec (se usa tal cual). **‡** = propuesta del plan, **aprobada por el responsable el 25/11/2026** (P-03). Las variables van entre llaves.

**Formato verificable** (el mismo de [003], lo lee `tests/contrato_mensajes.py`): una clave por fila, la clave entre comillas invertidas en la primera celda y el texto en la segunda (o en la columna "Ahora" de § 1). Las claves de columnas y rótulos se nombran aquí; su redacción es la aprobada con P-03.

## 1. Textos que cambian

| Clave | Antes | Ahora | Ref. |
|-------|-------|-------|------|
| `admin.titulo_listado` | Administración de sorteos | Administrar sorteos | Spec AC-3.2 |

`admin.crear` ("Cargar sorteo") conserva su texto, pero el botón ahora lleva a `/administracion/cargas/`.

## 2. Navegación y entrada (HU-03)

| Clave | Texto | Origen |
|-------|-------|--------|
| `adm.titulo` | Administración | Spec |
| `adm.opcion_sorteos` | Administrar sorteos | Spec |
| `adm.opcion_sorteos_ayuda` | Cargar, revisar y publicar sorteos, y extraerlos de las fuentes. | ‡ |
| `adm.opcion_permisos` | Administrar permisos | Spec |
| `adm.opcion_permisos_ayuda` | Otorgar y quitar el permiso de administrador a las cuentas. | ‡ |
| `adm.extraer` | Extraer sorteo | Spec |
| `nav.ruta` | Ruta de navegación | ‡ (nombre accesible de `RutaNavegacion`) |

## 3. Cargar sorteo (HU-01, HU-05)

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.titulo` | Cargar sorteo | Spec |
| `carga.archivos` | Archivos CSV de la extracción histórica | ‡ |
| `carga.archivos_ayuda` | Puede elegir hasta 20 archivos, de 5 MB como máximo cada uno y 50 MB en total. | ‡ |
| `carga.elegidos` | Archivos elegidos | ‡ |
| `carga.revisar` | Revisar archivos | ‡ |
| `form.trabajando_revisar` | Revisando… | ‡ |
| `carga.manual` | Cargar a mano | ‡ |
| `carga.manual_ayuda` | Ingresar un sorteo con el formulario de carga manual. | ‡ |
| `carga.falta_archivo` | Falta elegir al menos un archivo | ‡ |
| `carga.archivo_excedido` | El archivo {nombre} supera el tamaño máximo de 5 MB | Spec |
| `carga.lote_excedido` | El lote supera el máximo de 20 archivos o 50 MB | Spec |
| `carga.anteriores` | Cargas anteriores | ‡ |
| `carga.sin_cargas` | Todavía no hay cargas de archivos. | ‡ |
| `carga.titulo_carga` | Carga del {fecha_hora} | ‡ |
| `carga.sin_guardar` | Todavía no se guardó nada. Revise el resumen de cada archivo y confirme con "Cargar archivos". | ‡ |
| `carga.confirmar` | Cargar archivos | Spec |
| `form.trabajando_cargar` | Cargando… | ‡ |
| `carga.revision_vencida` | La revisión previa venció: elija los archivos de nuevo. | ‡ |
| `carga.avance` | {procesados} de {total} archivos procesados | ‡ |
| `carga.estado_en_revision` | En revisión | ‡ |
| `carga.estado_en_curso` | En curso | ‡ |
| `carga.estado_terminada` | Terminada | ‡ |
| `carga.descargar` | Descargar {nombre} | ‡ |

### 3.0 Columnas de la revisión (AC-1.2)

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.col_version` | Versión del contrato | ‡ |
| `carga.col_filas` | Filas | ‡ |
| `carga.col_sorteos` | Sorteos | ‡ |
| `carga.col_crear` | Se crean | ‡ |
| `carga.col_reemplazar` | Reemplazan valores | ‡ |
| `carga.col_sin_cambios` | Sin cambios | ‡ |
| `carga.col_no_cargar` | No se cargan | ‡ |
| `carga.errores_fila` | Errores por fila | ‡ |
| `carga.advertencias` | Advertencias | ‡ |

### 3.1 Resultado por archivo y por sorteo

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.archivo_cargado` | Cargado | Spec |
| `carga.archivo_con_advertencias` | Cargado con advertencias | Spec |
| `carga.archivo_no_cargado` | No se pudo cargar | Spec |
| `carga.sorteo_crear` | Se crea | ‡ |
| `carga.sorteo_creado` | Creado | ‡ |
| `carga.sorteo_reemplazar` | Reemplaza valores | ‡ |
| `carga.sorteo_reemplazado` | Reemplazado | ‡ |
| `carga.sorteo_sin_cambios` | Sin cambios | Spec |
| `carga.sorteo_no_cargar` | No se carga | ‡ |
| `carga.sorteo_no_cargado` | No cargado | ‡ |

### 3.2 Motivos por los que un archivo no se puede cargar (RN-15)

| Clave | Texto | Código | Origen |
|-------|-------|--------|--------|
| `carga.motivo_no_csv` | No es un archivo .csv | `NO_CSV` | ‡ |
| `carga.archivo_excedido` | El archivo {nombre} supera el tamaño máximo de 5 MB | `TAMANO` | Spec (misma clave que § 3) |
| `carga.motivo_codificacion` | El archivo no está en UTF-8 o tiene marca BOM | `CODIFICACION` | ‡ |
| `carga.motivo_fin_de_linea` | Las líneas del archivo no terminan en \r\n, como exige el contrato | `FIN_DE_LINEA` | ‡ |
| `carga.motivo_vacio` | El archivo está vacío o solo tiene encabezados | `VACIO` | ‡ |
| `carga.motivo_encabezado` | El encabezado no corresponde a ninguna versión del contrato | `ENCABEZADO` | Spec AC-1.4 |
| `carga.motivo_version` | La versión del contrato de las filas no es 1.0, 2.0 ni 3.0, o no coincide con el encabezado | `VERSION` | ‡ |
| `carga.motivo_sin_filas` | Ninguna fila se pudo interpretar | `SIN_FILAS_VALIDAS` | ‡ |
| `carga.motivo_sin_permiso` | No se procesó: la cuenta que confirmó la carga ya no tiene permiso de administrador | `SIN_PERMISO` | ‡ (P-03) |

### 3.3 Errores por fila (RN-14)

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.fila_numero` | Fila {fila}: el valor {valor} de {columna} no es un número del 00 al 45 | Spec AC-1.8 |
| `carga.fila_valor` | Fila {fila}: el valor {valor} no es válido en {columna} | ‡ |
| `carga.fila_columnas` | Fila {fila}: tiene {cantidad} columnas y el encabezado tiene {esperadas} | ‡ |
| `carga.fila_vacia` | Fila {fila}: la columna {columna} está vacía | ‡ |
| `carga.fila_version` | Fila {fila}: la versión del contrato {valor} no coincide con la del encabezado ({version}) | ‡ |
| `carga.fila_repetida` | Fila {fila}: repite el sorteo {sorteo}, {modalidad}, {categoria} de la fila {otra} | ‡ |
| `carga.fila_formula` | Fila {fila}: la columna {columna} empieza como una fórmula y no tiene el apóstrofo de protección | ‡ |
| `carga.fila_datos_sorteo` | Fila {fila}: los datos del sorteo {sorteo} no coinciden con los de sus otras filas | ‡ |
| `carga.fila_categoria` | Fila {fila}: la categoría {categoria} no pertenece a {modalidad} | ‡ |

### 3.4 Sorteos que no se cargan y advertencias (RN-01 a RN-13, RN-17)

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.sin_fecha` | Sin fecha: no se puede crear el sorteo | Spec RN-01 |
| `carga.fecha_distinta` | La fecha del archivo no coincide con la registrada | Spec RN-01 |
| `carga.no_recuperado` | No recuperado: no se carga | Spec AC-1.7 |
| `carga.fecha_conservada` | El archivo no trae la fecha del sorteo: se conserva la registrada | ‡ |
| `carga.modalidad_no_aplicable` | La modalidad {nombre} no es aplicable a este sorteo | Spec RN-02 |
| `carga.numeros_no_disponibles` | Números no disponibles: no se cargan | Spec RN-03 |
| `carga.numeros_sin_determinar` | Números sin determinar: no se cargan | Spec RN-03 |
| `carga.numeros_distintos` | Los números de {modalidad} no son iguales en todas sus filas: no se cargan | ‡ |
| `carga.pozo_extra_distinto` | Los números de POZO EXTRA del archivo no coinciden con los de TRADICIONAL, LA SEGUNDA y REVANCHA | ‡ |
| `admin.premio_extra_requiere` | POZO EXTRA requiere TRADICIONAL, LA SEGUNDA y REVANCHA | Existente ([001] RN-13) |
| `carga.categoria_n_aciertos` | {categoria}: no tiene lugar en las categorías de premios y no se carga | ‡ |
| `carga.aciertos_distintos` | {categoria} de {modalidad}: el archivo informa {valor} aciertos | ‡ |
| `carga.estado_pozo_incoherente` | {categoria} de {modalidad}: el estado del pozo ({estado}) no coincide con la cantidad de ganadores | ‡ |
| `carga.calculo_no_previsto` | {dato}: el valor fue calculado de una forma no prevista y no se carga | ‡ (RN-07, aprobado el 25/11/2026) |
| `carga.con_inconsistencias` | El archivo informa este sorteo "Con inconsistencias" | ‡ |
| `carga.sin_corroborar` | Datos sin corroborar: {datos} | ‡ |
| `carga.reemplaza_borrador` | Reemplaza un borrador en preparación | Spec RN-11 |
| `carga.sorteo_en_otro_archivo` | El sorteo {n} figura también en {archivo} | Spec |
| `carga.procedencia_no_reconocida` | Procedencia no reconocida | ‡ |

## 4. Revisión y publicación (HU-02, HU-05)

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.marca_sin_corroborar` | Sin corroborar | Spec |
| `carga.marca_calculado` | Calculado: {calculo} | Spec AC-5.3 |
| `carga.marca_conservado` | Conservado de la versión anterior | Spec |
| `carga.motivo_correccion` | Carga desde el archivo {nombre} | Spec RN-11 |
| `carga.motivo_observado` | Cargado desde el archivo {nombre} con datos en conflicto: {detalle} | ‡ |
| `carga.perdida_dato` | Se pierde un dato publicado: {dato} | Spec |
| `admin.accion_cargar_archivo` | Cargar desde archivo | Spec AC-5.1 |

### 4.1 Rótulos del origen y de la comparación

| Clave | Texto | Origen |
|-------|-------|--------|
| `carga.origen` | Origen | ‡ |
| `carga.origen_archivo` | Archivo | ‡ |
| `carga.origen_version` | Versión del contrato | ‡ |
| `carga.origen_cargado_el` | Cargado el | ‡ |
| `carga.origen_cargado_por` | Cargado por | ‡ |
| `carga.origen_fuente` | Fuente registrada | ‡ |
| `carga.origen_procedencia` | Procedencia | ‡ |
| `carga.origen_discrepancias` | Discrepancias | ‡ |
| `carga.origen_observaciones` | Observaciones | ‡ |
| `carga.origen_publicado` | Publicado vigente | ‡ |
| `carga.origen_nuevo` | Nuevo | ‡ |
| `carga.origen_cambia` | Cambia | ‡ |

## 5. Administrar permisos (HU-04)

| Clave | Texto | Origen |
|-------|-------|--------|
| `permisos.titulo` | Administrar permisos | Spec |
| `permisos.administradores` | Cuentas con permiso de administrador | ‡ |
| `permisos.cuenta_actual` | Cuenta actual | Spec (propuesta de redacción, Supuestos) |
| `permisos.correo` | Correo electrónico de la cuenta | ‡ |
| `permisos.otorgar` | Otorgar permiso | Spec |
| `form.trabajando_otorgar` | Otorgando… | ‡ |
| `permisos.otorgado` | Se otorgó el permiso de administrador a {correo}. | Spec |
| `permisos.no_existe` | No existe una cuenta con ese correo. | Spec |
| `permisos.ya_es_admin` | La cuenta ya tiene permiso de administrador. | Spec |
| `permisos.quitar` | Quitar permiso | Spec |
| `form.trabajando_quitar` | Quitando… | ‡ |
| `permisos.confirmar_quitar` | ¿Quitar el permiso de administrador a {correo}? | ‡ |
| `permisos.confirmar_quitar_ayuda` | Esa cuenta deja de acceder a Administración desde su siguiente consulta. | ‡ |
| `permisos.quitado` | Se quitó el permiso de administrador a {correo}. | Spec |
| `permisos.quitado_propio` | Se quitó el permiso de administrador a su cuenta. | Spec |
| `permisos.ultimo_admin` | Debe quedar al menos un administrador. Otorgue el permiso a otra cuenta antes de quitar este. | Spec |
| `permisos.historial` | Historial de permisos | ‡ |
| `permisos.col_fecha_hora` | Fecha y hora | ‡ |
| `permisos.col_autor` | Realizado por | ‡ |
| `permisos.col_cuenta` | Cuenta | ‡ |
| `permisos.col_accion` | Acción | ‡ |
| `permisos.accion_otorgar` | Otorgó el permiso | ‡ |
| `permisos.accion_quitar` | Quitó el permiso | ‡ |
| `permisos.consola` | consola | Spec RN-19 |
| `permisos.sin_historial` | Todavía no hay cambios de permisos. | ‡ |

Los comandos de consola escriben los textos `permisos.otorgado`, `permisos.quitado`, `permisos.no_existe` y `permisos.ultimo_admin` (con código de salida 1 en los dos últimos, [001] contracts/comandos.md).

## Ampliación (26/11/2026): HU-06 a HU-09

Textos aprobados por el responsable el 26/11/2026 (P-06; incluidos los cuatro de la tabla por modalidad del hallazgo U2). Se reutilizan sin cambios: `form.trabajando_publicar`, `form.trabajando_eliminar`, `rot.cancelar`, `carga.motivo_sin_permiso` y los textos de completitud de [001] RN-19 tal como los muestra la columna "Estado".

## 6. Páginas y filtros (HU-06)

| Clave | Texto | Origen |
|-------|-------|--------|
| `listado.filtros` | Filtros | ‡ |
| `listado.filtros_aplicados` | ({n} aplicados) | ‡ |
| `listado.filtrar_aria` | Filtrar sorteos | ‡ (nombre accesible del formulario) |
| `listado.anio` | Año | Spec AC-6.2 |
| `listado.todos` | Todos | ‡ |
| `listado.no_publicados` | No publicados | D-24 (opción por defecto del filtro "Estado") |
| `listado.eliminar_seleccionados` | Eliminar los seleccionados | D-25 (HU-10) |
| `listado.eliminar_n` | Eliminar los {n} sorteos filtrados | D-25 (HU-10) |
| `listado.eliminar_n_uno` | Eliminar el sorteo filtrado | D-25 (HU-10) |
| `listado.seleccionar` | Seleccionar el sorteo N.º {numero} | D-25 (HU-10) |
| `elim_lote.titulo` | Eliminar sorteos | D-25 (HU-10) |
| `elim_lote.ninguno_seleccionado` | Seleccione al menos un sorteo para eliminar. | D-25 (HU-10) |
| `elim_lote.nada_eliminado` | Todavía no se eliminó nada. | D-25 (HU-10) |
| `elim_lote.se_elimina` | De cada sorteo se eliminan todas sus versiones de números y premios y su historial de cambios. Ninguno está publicado, en revisión ni tiene jugadas de usuarios. | D-25 (HU-10) |
| `elim_lote.fuera_publicado` | Está publicado, en revisión o tiene jugadas: se elimina uno por uno, desde su menú. | D-25 (HU-10) |
| `elim_lote.conteo_eliminar` | Sorteos que se eliminan | D-25 (HU-10) |
| `elim_lote.conteo_fuera` | Sorteos que quedan fuera | D-25 (HU-10) |
| `elim_lote.caption` | Sorteos elegidos y qué pasa con cada uno | D-25 (HU-10) |
| `elim_lote.col_resultado` | Resultado | D-25 (HU-10) |
| `elim_lote.se_elimina_fila` | Se elimina | D-25 (HU-10) |
| `elim_lote.queda_fuera` | Queda fuera: {motivo} | D-25 (HU-10) |
| `elim_lote.accion` | Eliminar {n} sorteos | D-25 (HU-10) |
| `elim_lote.accion_uno` | Eliminar 1 sorteo | D-25 (HU-10) |
| `elim_lote.ninguno` | Ninguno de estos sorteos se puede eliminar desde aquí. | D-25 (HU-10) |
| `elim_lote.avance` | {procesados} de {total} sorteos procesados | D-25 (HU-10) |
| `elim_lote.avance_uno` | {procesados} de 1 sorteo procesado | D-25 (HU-10) |
| `elim_lote.terminado` | Eliminación terminada. Sorteos eliminados: {eliminados}. Sorteos que quedaron fuera: {fuera}. | D-25 (HU-10) |
| `elim_lote.quedaron_fuera` | Quedaron fuera | D-25 (HU-10) |
| `listado.numero_desde` | Número desde | Spec AC-6.3 |
| `listado.numero_hasta` | Número hasta | Spec AC-6.3 |
| `listado.fecha_desde` | Fecha desde | Spec AC-6.4 |
| `listado.fecha_hasta` | Fecha hasta | Spec AC-6.4 |
| `listado.estado` | Estado | Spec AC-6.5 |
| `listado.revision` | Revisión | Spec AC-6.5 |
| `listado.aplicar` | Aplicar filtros | ‡ |
| `listado.quitar` | Quitar filtros | Spec AC-6.9 |
| `listado.resumen` | Filtros: {filtros} | Spec AC-6.6 |
| `listado.resumen_anio` | año {anio} | Spec AC-6.6 |
| `listado.resumen_numero` | número {desde} a {hasta} | ‡ |
| `listado.resumen_fecha` | fecha {desde} a {hasta} | ‡ |
| `listado.resumen_estado` | estado: {estado} | ‡ |
| `listado.resumen_revision` | revisión: {revision} | Spec AC-6.6 |
| `listado.rango` | Sorteos {desde} a {hasta} de {total} | Spec AC-6.1 |
| `listado.sin_coincidencias` | Ningún sorteo coincide con los filtros. | Spec AC-6.9 |
| `listado.numero_invalido` | Ingrese un número de sorteo válido. | ‡ |
| `listado.fecha_invalida` | Ingrese una fecha válida, con el formato dd/mm/aaaa. | ‡ |
| `listado.anio_invalido` | Elija un año de la lista. | ‡ |
| `listado.opcion_invalida` | Elija una opción de la lista. | ‡ |
| `listado.numero_rango` | El número desde no puede ser mayor que el número hasta | Spec AC-6.8 |
| `listado.fecha_rango` | La fecha desde no puede ser posterior a la fecha hasta | Spec AC-6.8 |
| `listado.col_revision` | Revisión | Spec AC-7.1 |
| `listado.col_acciones` | Acciones | ‡ |
| `listado.ver` | Ver sorteo | ‡ |
| `listado.volver` | Volver a sorteos | Spec AC-6.7 |

## 7. Situación de revisión (HU-07)

| Clave | Texto | Origen |
|-------|-------|--------|
| `revision.con_errores` | Con errores bloqueantes | Spec RN-22 |
| `revision.individual` | Requiere publicación individual | Spec RN-22 |
| `revision.con_advertencias` | Con advertencias | Spec RN-22 |
| `revision.listo` | Listo para publicar | Spec RN-22 |
| `revision.sin_pendientes` | Sin pendientes | Spec RN-22 |
| `revision.bloques` | {situacion}: {n} bloques | Spec AC-7.2 |
| `revision.un_bloque` | {situacion}: 1 bloque | ‡ |

## 8. Publicar sorteos filtrados (HU-08)

| Clave | Texto | Origen |
|-------|-------|--------|
| `lote.publicar_filtrados` | Publicar sorteos filtrados | Spec AC-8.1 |
| `form.trabajando_preparar` | Preparando… | ‡ |
| `lote.nada_publicado` | Todavía no se publicó nada. | ‡ |
| `lote.sin_filtros` | No hay filtros aplicados: se publican los bloques listos de todos los sorteos ({n}). | Spec AC-8.1 |
| `lote.conteo_sorteos` | Sorteos | ‡ |
| `lote.conteo_bloques` | Bloques que se publican | ‡ |
| `lote.conteo_correcciones` | Correcciones de valores publicados | ‡ |
| `lote.conteo_advertencias` | Bloques con advertencias | ‡ |
| `lote.conteo_fuera` | Bloques que quedan fuera | ‡ |
| `lote.por_modalidad` | Bloques que se publican por modalidad | ‡ (U2: `<caption>` de la tabla) |
| `lote.col_modalidad` | Modalidad | ‡ (U2) |
| `lote.col_numeros` | Números | ‡ (U2) |
| `lote.col_premios` | Premios | ‡ (U2) |
| `lote.fuera` | Quedan fuera | ‡ |
| `lote.fuera_bloqueante` | Error bloqueante: {texto} | Spec AC-8.2 |
| `lote.fuera_observado` | Observado: {motivo} | Spec AC-8.2 |
| `lote.fuera_perdida` | Perdería un dato publicado: publíquelo desde el sorteo | Spec AC-8.2 |
| `lote.fuera_cambio` | Cambió después de la confirmación | Spec AC-8.7 |
| `lote.fuera_sin_confirmar` | Advertencias sin confirmar | ‡ |
| `lote.advertencias` | Advertencias | ‡ |
| `lote.confirmo_cotejo` | Confirmo que cotejé la información con la fuente | Spec AC-8.4 |
| `admin.falta_cotejo` | Confirmá que cotejaste esta información con la fuente oficial. | [001] (texto que estaba en el código; se cataloga sin cambios para AC-8.4) |
| `lote.confirmo_advertencias` | Confirmo las advertencias listadas | Spec AC-8.3 |
| `lote.sin_confirmar_ayuda` | Sin confirmar las advertencias se publican {n} bloques | Spec AC-8.3 |
| `lote.publicar_n` | Publicar {n} bloques | Spec AC-8.4 |
| `lote.ninguno` | Ningún bloque de los sorteos filtrados se puede publicar. | Spec AC-8.8 |
| `lote.avance` | {procesados} de {total} bloques procesados | ‡ |
| `lote.en_curso` | Hay una publicación de sorteos filtrados en curso, iniciada por {correo}: {procesados} de {total} bloques. | ‡ |
| `lote.ver_avance` | Ver el avance | ‡ |
| `lote.terminado` | Se publicaron {publicados} bloques de {sorteos} sorteos; {fuera} quedaron fuera. | ‡ |
| `lote.publicados` | Publicados | ‡ |
| `lote.quedaron_fuera` | Quedaron fuera | ‡ |
| `lote.vencido` | La confirmación venció. Vuelva a elegir "Publicar sorteos filtrados". | ‡ |
| `lote.estado_preparada` | Por confirmar | ‡ |
| `lote.estado_en_curso` | En curso | ‡ |
| `lote.estado_terminada` | Terminada | ‡ |
| `historial.publicacion_lote` | Publicación de sorteos filtrados | Spec AC-8.11 |

## 9. Eliminar sorteo (HU-09)

| Clave | Texto | Origen |
|-------|-------|--------|
| `eliminar.accion` | Eliminar sorteo | Spec AC-9.1 |
| `eliminar.titulo` | ¿Eliminar el sorteo N.º {numero}? | ‡ |
| `eliminar.se_elimina` | Se elimina: | ‡ |
| `eliminar.versiones` | Todas sus versiones de números y premios, y su historial de cambios. | ‡ (AC-9.2) |
| `eliminar.jugadas` | Se eliminan {n} jugadas de usuarios | Spec AC-9.2 |
| `eliminar.sin_jugadas` | No tiene jugadas de usuarios. | ‡ |
| `eliminar.irreversible` | Esta acción no se puede deshacer. | ‡ (AC-9.2) |
| `eliminar.publicado` | Este sorteo está publicado: desaparecerá de los resultados, los premios, las estadísticas y las comparaciones de jugadas | Spec AC-9.3 |
| `eliminar.escribir_numero` | Escriba el número del sorteo para confirmar | ‡ |
| `eliminar.numero_no_coincide` | El número no coincide con el del sorteo. | Spec AC-9.3 |
| `eliminar.hecho` | Se eliminó el sorteo N.º {numero}. | Spec AC-9.4 |
| `eliminar.en_uso` | El sorteo se está usando en una carga o en una publicación en curso. Inténtelo cuando termine. | Spec AC-9.7 |
| `eliminar.no_existe` | El sorteo ya no existe. | Spec AC-9.9 |

**Enmienda del 13/12/2026** (aprobada por el responsable): los textos de `carga.pozo_extra_distinto` y `admin.premio_extra_requiere` se alinearon con el catálogo vigente (`dominio/mensajes.py`) tras el renombre de modalidades del commit 9437b16 ("nueva pantalla de Resultados", 05/12/2026), que pasó los nombres de las modalidades a mayúsculas (TRADICIONAL, LA SEGUNDA, REVANCHA, POZO EXTRA).
