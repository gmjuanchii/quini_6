"""Catálogo único de textos visibles de QUINI_6 ([003] R-13, HU-11).

Todo texto visible sale de aquí por su clave: plantillas con ``{% msg "clave" %}``, Python con
``mensaje("clave", **valores)`` y Next.js con ``contratos/mensajes.json`` (``exportar_contratos``).
Las claves y los textos son los de specs/003-modernizacion-ui-ux/contracts/mensajes.md y, para lo
que [003] no reescribe, los catálogos de [001] y [002]; tests/unit/test_mensajes_catalogo.py
verifica que coincidan. Sin dependencias de Django (módulo puro del dominio).
"""

from __future__ import annotations

MENSAJES: dict[str, str] = {
    # admin
    "admin.ayuda_modalidades": (
        "Las modalidades se pueden agregar en cualquier momento. Solo se puede quitar una "
        "modalidad sin información cargada, y la fecha se puede cambiar mientras no haya "
        "números sorteados publicados."
    ),
    "admin.bloque_publicado": (
        "Este bloque ya está publicado. Para modificarlo, es necesario iniciar una corrección."
    ),
    "admin.concurso_duplicado": "El sorteo N.º {N} ya existe",
    "admin.confirmar_cotejo": "Confirmo que cotejé esta información con la fuente oficial",
    "admin.corregir_bloqueantes": "Hay errores bloqueantes que corregir antes de publicar.",
    "admin.crear": "Cargar sorteo",
    "admin.falta_modalidad": "Falta elegir al menos una modalidad",
    "admin.falta_numero_sorteo": "Falta el número de sorteo",
    "admin.fecha_futura": (
        "La fecha del sorteo es posterior a hoy: es necesario verificar que el sorteo ya "
        "se realizó."
    ),
    "admin.ganadores_invalidos": "La cantidad de ganadores debe ser 0 o más",
    "admin.modalidades_invalidas": "Hay modalidades no válidas",
    "admin.numero_repetido": "El {nn} está repetido en los números sorteados",
    "admin.numero_sorteo_invalido": "El número de sorteo no es válido",
    "admin.numeros_rango": "Los números deben estar entre 00 y 45",
    "admin.premio_extra_requiere": "POZO EXTRA requiere TRADICIONAL, LA SEGUNDA y REVANCHA",
    "admin.sin_concursos": "Todavía no hay sorteos cargados",
    "admin.sin_ganadores_y_categoria": (
        'Se indicó "sin ganadores" y también una categoría ganadora: corresponde elegir '
        "una sola opción."
    ),
    "admin.sin_permiso": "Sin permisos para acceder a esta sección",
    "admin.titulo_listado": "Administrar sorteos",  # [004] AC-3.2
    "admin.volver_listado": "← Administrar sorteos",
    # api
    "api.dato_invalido": "El dato no es válido",
    "api.detalle_no_encontrado": "El recurso buscado no existe.",
    "api.detalle_sin_sesion": "Es necesario ingresar para continuar.",
    "api.detalle_validacion": "Hay campos con errores.",
    "api.titulo_conflicto": "Conflicto",
    "api.titulo_csrf": "Formulario vencido",
    "api.titulo_no_encontrado": "No encontrado",
    "api.titulo_sin_permiso": "Sin permisos",
    "api.titulo_sin_sesion": "Sin sesión",
    "api.titulo_validacion": "Datos inválidos",
    # aviso
    "aviso.cerrar": "Cerrar aviso",
    "aviso.region": "Avisos",
    "aviso.corregido": "Corregido el {fecha}",
    "aviso.en_revision": "Información en revisión",
    # calculo
    "calculo.pozo": "importe individual × ganadores",
    "calculo.pozo_extra": "unión de Tradicional, La Segunda y Revancha",
    "calculo.vacante": "sin ganadores",
    # comp
    "comp.aciertos_sin_premio": "{n} aciertos — Sin premio",
    "comp.aciertos_superan": (
        "Los aciertos de la jugada superan la categoría ganadora publicada. Es necesario "
        "verificar los números y el sorteo de la jugada."
    ),
    "comp.actualizado": "Actualizado por corrección del resultado oficial el {fecha}",
    "comp.con_premio": "Con premio — {categoría}",
    "comp.en_revision": "Información en revisión: el resultado podría cambiar",
    "comp.excluida": "Excluida del POZO EXTRA: obtuvo 6 aciertos en {sorteo}",
    "comp.numeros_resaltados": (
        "Conjunto de números del POZO EXTRA: {n} números distintos. Los números de la "
        "jugada están resaltados."
    ),
    "comp.participa": "Participa",
    "comp.pendiente_determinacion": "Premio pendiente de determinación",
    "comp.tu_jugada": "Números de la jugada (los acertados están resaltados):",
    # concurso
    "concurso.completo": "Completo",
    "concurso.incompleto": "Incompleto",
    # cuenta
    "cuenta.bloqueada": (
        "Por seguridad, el acceso quedó bloqueado por 15 minutos. Es posible volver a "
        "intentarlo a las {hora}."
    ),
    "cuenta.contrasena_corta": "La contraseña debe tener al menos 8 caracteres.",
    "cuenta.contrasena_oculta": "Contraseña oculta",
    "cuenta.contrasena_visible": "Contraseña visible",
    "cuenta.correo_existente": "Ya existe una cuenta con este correo electrónico.",
    "cuenta.correo_invalido": "El correo electrónico no tiene un formato válido",
    "cuenta.credenciales_incorrectas": "Correo electrónico o contraseña incorrectos",
    "cuenta.falta_contrasena": "Falta la contraseña",
    "cuenta.falta_correo": "Falta el correo electrónico",
    "cuenta.ingresando": "Ingresando…",
    "cuenta.ir_a_ingreso": "¿Ya tienes una cuenta? Ingresar",
    "cuenta.ir_a_registro": "¿Todavía sin cuenta? Crear cuenta",
    "cuenta.mostrar": "Mostrar",
    "cuenta.ocultar": "Ocultar",
    "cuenta.sesion_vencida": (
        "La sesión venció. Para continuar, es necesario ingresar de nuevo; lo escrito se "
        "conserva para revisarlo y enviarlo."
    ),
    "cuenta.volver_formulario": "Volver al formulario",
    "cuenta.volver_formulario_texto": (
        "Ingreso correcto. El formulario que se estaba completando se conserva para "
        "revisarlo y enviarlo."
    ),
    # dato
    "dato.calculado": "Calculado: {cálculo}",
    "dato.no_corresponde": "No corresponde",
    "dato.no_disponible": "No disponible",
    "dato.sin_corroborar": "Sin corroborar",
    "dato.sin_determinar": "Sin determinar",
    # disc
    "disc.centavos": "Diferencia de centavos o redondeo (menor al 1 %)",
    "disc.mayoria": "Resuelto por coincidencia de 2 de 3 fuentes",
    "disc.omision": "Omisión",
    "disc.valor": "Valor distinto",
    # est
    "est.atajo_todo": "Todo el historial",
    "est.ayuda_periodo": "Sin período, se consideran los sorteos publicados del año en curso.",
    "est.consultar_numero": "Consultar un número",
    "est.huecos": "El período incluye {n} sorteos sin información disponible para esta modalidad",
    "est.leyenda": "Estadística descriptiva de sorteos pasados. No predice resultados futuros.",
    "est.numero_ayuda": "Entre 00 y 45",
    "est.periodo_invalido": "La fecha «Desde» no puede ser posterior a la fecha «Hasta»",
    "est.sin_sorteos": "No hay sorteos publicados de {modalidad} en el período seleccionado",
    # etiqueta
    "etiqueta.con_advertencias": "Con advertencias",
    "etiqueta.con_advertencias.explicacion": (
        "Hay sorteos del período que requieren revisión manual. El detalle los muestra."
    ),
    "etiqueta.con_error": "Con error",
    "etiqueta.con_error.explicacion": (
        "Hay sorteos del período que no se pudieron recuperar. El detalle muestra cuáles "
        "y qué respondió cada fuente."
    ),
    "etiqueta.en_curso": "En curso",
    "etiqueta.en_curso.explicacion": (
        "La extracción se está procesando. El avance se actualiza en esta pantalla."
    ),
    "etiqueta.finalizada": "Finalizada",
    "etiqueta.finalizada.explicacion": (
        "Todos los sorteos del período se recuperaron sin novedades."
    ),
    "etiqueta.sin_sorteos": "Sin sorteos",
    "etiqueta.sin_sorteos.explicacion": (
        "Las fuentes no informaron sorteos en el período consultado."
    ),
    # ext
    "ext.acciones": "Acciones de la extracción del {fecha_hora}",
    "ext.anteriores": "Extracciones anteriores",
    "ext.atajo_anio_anterior": "Año anterior",
    "ext.atajo_anio_en_curso": "Año en curso",
    "ext.avance": "{n} de {m} sorteos procesados",
    "ext.boton_descargar": "Descargar CSV",
    "ext.boton_iniciar": "Iniciar extracción",
    "ext.boton_iniciar_trabajando": "Iniciando…",
    "ext.campo_fin": "Fecha de finalización",
    "ext.campo_inicio": "Fecha de inicio",
    "ext.cancelar": "Cancelar",
    "ext.col_fecha": "Fecha",
    "ext.con_advertencias": "Extracción finalizada con advertencias que requieren revisión",
    "ext.eliminada": "Se eliminó la extracción del {fecha_hora}",
    "ext.eliminar": "Eliminar",
    # [005] § 5: la pregunta pasa al título (ext.eliminar_pregunta); el período, a la lista.
    "ext.eliminar_confirmar": "Período: {desde} al {hasta}. Esta acción no se puede deshacer.",
    "ext.eliminar_consecuencias": (
        "Se pierden su resumen, el detalle de sus sorteos y su archivo CSV."
    ),
    "ext.eliminar_en_curso": "No se puede eliminar una extracción en curso",
    "ext.eliminar_titulo": "Eliminar extracción",
    "ext.en_curso": "Extracción en curso",
    "ext.fecha_invalida": "La fecha no es válida. Formato: dd/mm/aaaa",
    "ext.filtro_aplicado": "Filtro aplicado: {filtro}",
    "ext.filtro_estado": "Estado",
    "ext.filtro_todos": "Todos los estados",
    "ext.filtrar": "Aplicar filtros",  # [005] § 4
    "ext.fin_futura": "La fecha de finalización no puede ser posterior a hoy",
    "ext.finalizada": "Extracción finalizada",
    "ext.huecos": "Hay números de sorteo que ninguna fuente informa: {lista}",
    "ext.identificando": "Identificando los sorteos del período…",
    "ext.inicio_posterior": "La fecha de inicio no puede ser posterior a la fecha de finalización",
    "ext.ninguna_fuente": (
        "No se pudo consultar ninguna fuente. El detalle muestra qué respondió cada una; "
        "es posible volver a intentarlo más tarde."
    ),
    "ext.no_existe": "La extracción ya no existe",
    "ext.requiere_revision": "Requiere revisión",
    "ext.periodo_en_curso": "Ya hay una extracción en curso para el período del {desde} al {hasta}",
    "ext.periodo_largo": "El período no puede superar los 12 meses",
    "ext.requiere_mantenimiento": "Requiere mantenimiento",
    "ext.sin_cobertura": "Las fuentes no cubren el período anterior al {fecha}",
    "ext.sin_sorteos": "No se identificaron sorteos en el período consultado",
    "ext.termino_advertencias": (
        "La extracción terminó con advertencias: {n} sorteos requieren revisión"
    ),
    "ext.termino_error": "La extracción terminó con error: {n} sorteos no se pudieron recuperar",
    "ext.termino_finalizada": "La extracción terminó sin novedades",
    "ext.termino_sin_sorteos": (
        "La extracción terminó: las fuentes no informaron sorteos en el período"
    ),
    "ext.titulo": "Extracción histórica",
    "ext.ver_detalle": "Ver detalle →",
    "ext.ver_existente": "Ver esa extracción",
    # fecha
    "fecha.abrir_calendario": "Abrir calendario",
    "fecha.falta_fin": "Falta la fecha de finalización",
    "fecha.falta_inicio": "Falta la fecha de inicio",
    "fecha.fin_anterior": "La fecha de finalización no puede ser anterior al {fecha}",
    "fecha.inexistente": "La fecha {fecha} no existe",
    "fecha.mes_anterior": "Mes anterior",
    "fecha.mes_siguiente": "Mes siguiente",
    "fecha.periodo": "Período",
    # form
    "form.no_avanza": "No se puede continuar: hay {n} campos con errores",
    "form.trabajando_consultar": "Consultando…",
    "form.trabajando_crear_cuenta": "Creando la cuenta…",
    "form.trabajando_eliminar": "Eliminando…",
    "form.trabajando_guardar": "Guardando…",
    "form.trabajando_publicar": "Publicando…",
    "form.trabajando_registrar": "Registrando…",
    # gral
    "gral.cargando": "Cargando…",
    "gral.csrf_vencido": (
        "No se pudo procesar el formulario porque venció. Es necesario volver a cargar la "
        "página e intentarlo de nuevo."
    ),
    "gral.error": "Ocurrió un error. Es posible volver a intentarlo en unos minutos.",
    "gral.fecha_invalida": "La fecha no es válida. Formato: dd/mm/aaaa",
    "gral.no_disponible": (
        "El servicio no está disponible en este momento. Es posible volver a intentarlo "
        "en unos minutos."
    ),
    "gral.titulo_acceso_restringido": "Acceso restringido",
    "gral.titulo_error": "Error",
    "gral.titulo_pagina_inexistente": "Página inexistente",
    "gral.titulo_sin_permisos": "Sin permisos",
    "gral.volver_resultados": "Volver a los resultados",
    "gral.pagina_inexistente": "La página buscada no existe",
    "gral.reintentar": "Reintentar",
    "gral.sin_conexion": (
        "No se pudo conectar. Es necesario comprobar la conexión y volver a intentarlo."
    ),
    # intento
    "intento.estructura": "Estructura no reconocida",
    "intento.fuera_cobertura": "Fuera de cobertura",
    "intento.incompleto": "Incompleto",
    "intento.no_disp_o_no_enc": "No disponible o no encontrado",
    "intento.no_disponible": "No disponible",
    "intento.no_encontrado": "No encontrado",
    "intento.no_requerida": "No requerida",
    "intento.obtenido": "Obtenido",
    # jugada
    "jugada.actualizada": "Jugada actualizada",
    "jugada.ayuda_modalidades": (
        "Una o varias. POZO EXTRA requiere TRADICIONAL, LA SEGUNDA y REVANCHA."
    ),
    "jugada.campo_modalidades": "Modalidades",
    "jugada.campo_sorteo": "Sorteo",
    "jugada.concurso_cerrado": (
        "Ya no se pueden registrar jugadas para este sorteo porque sus resultados fueron publicados"
    ),
    "jugada.concurso_no_disponible": (
        "Este sorteo todavía no está disponible para registrar jugadas"
    ),
    "jugada.concurso_pasado": (
        "Ya no se pueden registrar jugadas para este sorteo porque su fecha ya pasó"
    ),
    "jugada.confirmar_eliminacion": "Esta acción no se puede deshacer.",  # [005] § 5
    "jugada.costo_invalido": (
        "El importe debe ser mayor o igual a cero y tener hasta dos decimales (por "
        "ejemplo, 1.500,50)"
    ),
    "jugada.costo_vacio": "Falta el costo de la jugada",
    "jugada.duplicada": (
        "Ya hay una jugada registrada con estos números para este sorteo. ¿Guardarla igual?"
    ),
    "jugada.elegi_concurso": "Falta el sorteo de la jugada",
    "jugada.elegir_numeros": "Seis números (00 a 45)",
    "jugada.eliminada": "Jugada eliminada",
    "jugada.exactamente_seis": "La jugada admite exactamente seis números",
    "jugada.falta_modalidad": "Falta elegir al menos una modalidad",
    "jugada.faltan": "Faltan {n} números",
    "jugada.fija": (
        "Esta jugada no se puede modificar ni eliminar porque los resultados de su sorteo "
        "ya fueron publicados"
    ),
    "jugada.fuera_de_rango": "El número debe estar entre 00 y 45",
    "jugada.historial_vacio": "Todavía no hay jugadas registradas",
    "jugada.importe_formato": ("El importe debe tener hasta dos decimales (por ejemplo, 1.500,50)"),
    "jugada.intro": (
        "Registro de una jugada hecha fuera de la aplicación. QUINI_6 no vende apuestas "
        "ni realiza pagos."
    ),
    "jugada.modalidad_no_aplicable": "El sorteo elegido no tiene {modalidad}",
    "jugada.no_existe": "La jugada no existe o no está disponible",
    "jugada.opcion_sorteo": "Elegir un sorteo",
    "jugada.registrada": "Jugada registrada",
    "jugada.repetido": "El {nn} ya está en la jugada",
    # modalidad
    "modalidad.no_informada": "No informada por las fuentes",
    "modalidad.pendiente_validacion": "Pendiente de validación",
    "modalidad.resultado_pendiente": "Resultado pendiente",
    # motivo
    "motivo.error_inesperado": "Error inesperado al procesar el sorteo",
    # nav
    "nav.administracion": "Administración",
    "nav.cuenta": "Cuenta de {correo}",
    "nav.crear_cuenta": "Crear cuenta",
    "nav.estadisticas": "Estadísticas",
    "nav.ingresar": "Ingresar",
    "nav.mis_jugadas": "Mis jugadas",
    "nav.logotipo": "QUINI_6",
    "nav.menu": "Menú",
    "nav.principal": "Navegación principal",
    "nav.resultados": "Resultados",
    "nav.salir": "Salir",
    "nav.saltar": "Saltar al contenido",
    "nav.volver_extraccion": "← Extracción del {fecha_hora}",
    "nav.volver_extracciones": "← Extracción histórica",
    "nav.volver_jugadas": "← Mis jugadas",
    "nav.volver_sorteos": "← Administrar sorteos",
    # obs
    "obs.categoria_fuera_catalogo": "Categoría fuera del catálogo: «{texto}». No se asignó.",
    "obs.concepto_importe": (
        "No se pudo determinar si el importe «{texto}» es pozo o premio individual."
    ),
    "obs.direccion_no_coincide": (
        "El número o la fecha de la página no coinciden con los de la dirección consultada"
    ),
    "obs.error_interprete": "La página de la fuente no se pudo interpretar",
    "obs.extracciones_iguales": (
        "{modalidad} y {modalidad}: la fuente publica los mismos seis números"
    ),
    "obs.falta": "Falta: {lista de datos}",
    "obs.importe_corregido": "Importe corregido: «{texto}» → {importe}",
    "obs.importe_invalido": "Importe con formato no reconocido: «{texto}»",
    "obs.negativo": "La fuente publica un valor negativo: «{texto}». No se usa.",
    "obs.no_correlativo": "El número y la fecha no son correlativos con el sorteo N.º {N}",
    "obs.numeros_cantidad": (
        "{modalidad}: la fuente publica {n} números en lugar de seis. No se usan."
    ),
    "obs.numeros_rango": "{modalidad}: la fuente publica «{texto}», fuera de 00 a 45. No se usan.",
    "obs.numeros_repetido": "{modalidad}: la fuente repite el número {nn}. No se usan.",
    "obs.pozo_premio_extra_texto": "Pozo Extra publicado como «{texto}»",
    "obs.premio_extra_invalida": (
        'Pozo Extra: la categoría ganadora informada no es 6, 5, 4 ni "Sin ganadores"'
    ),
    "obs.premio_extra_no_coincide": (
        "Los números de Pozo Extra de la fuente no coinciden con sus extracciones"
    ),
    "obs.rotulo_desconocido": (
        "Rótulo no reconocido: «{texto}». Ese bloque no se asignó a ninguna modalidad."
    ),
    "obs.siempre_sale_invalida": (
        "Siempre Sale: la categoría ganadora informada no es válida (debe tener entre 0 y "
        "6 aciertos y al menos un ganador)"
    ),
    "obs.sin_fuente": "Ninguna fuente informa este número de sorteo",
    # pag
    "pag.anterior": "Anterior",
    "pag.pagina": "Página {n} de {m}",
    "pag.siguiente": "Siguiente",
    # pie
    "pie.legal": (
        "Información de consulta. QUINI_6 no vende apuestas ni realiza pagos. La fuente "
        "de cada resultado es el extracto oficial indicado."
    ),
    # pozo
    "pozo.con_ganadores": "Con ganadores",
    "pozo.pendiente": "Pendiente",
    "pozo.vacante": "Vacante",
    # premios
    "premios.cero_ganadores": "0 ganadores",
    "premios.pendientes": "Información de premios pendiente de publicación",
    # resultados
    "resultados.concurso_inexistente": "No hay información del sorteo N.º {N}",
    "resultados.fecha_sin_concursos": "No hay información de sorteos del {fecha}",
    "resultados.pendientes": "Resultados pendientes",
    "resultados.sin_publicar": "Todavía no hay resultados publicados",
    # rot ([003] Etapa 2: rótulos de [002] que las plantillas tenían escritos, sin cambiar el texto)
    "rot.acciones": "Acciones",
    "rot.calculado": "Calculado: {calculo}",
    "rot.caption_fuentes_sorteo": "Resultado de la consulta a cada fuente",
    "rot.caption_resumen": "Resumen de la extracción",
    "rot.caption_sorteos_extraccion": "Sorteos de la extracción con su estado",
    "rot.dato": "Dato",
    "rot.direccion_consultada": "Dirección consultada",
    "rot.ejecutada_por": "Ejecutada por",
    "rot.estado": "Estado",
    "rot.extraccion_del": "Extracción del {fecha_hora}",
    "rot.fecha_con_valor": "Fecha: {valor}",
    "rot.fecha_del_sorteo": "Fecha del sorteo",
    "rot.fecha_y_hora": "Fecha y hora",
    "rot.fuente": "Fuente",
    "rot.fuentes_consultadas": "Fuentes consultadas",
    "rot.fuentes_utilizadas": "Fuentes utilizadas",
    "rot.intentos_fallidos": "Intentos fallidos",
    "rot.no_recuperados": "No recuperados",
    "rot.numero_sorteo": "N.º {numero}",
    "rot.numeros": "Números",
    "rot.observaciones": "Observaciones",
    "rot.periodo": "Período",
    "rot.periodo_consultado": "Período consultado",
    "rot.periodo_consultado_valor": "Período consultado: {desde} al {hasta}",
    "rot.periodo_rango": "{desde} al {hasta}",
    "rot.recuperados": "Recuperados",
    "rot.recuperados_parcialmente": "Recuperados parcialmente",
    "rot.resultado": "Resultado",
    "rot.resumen": "Resumen",
    "rot.sorteo": "Sorteo",
    "rot.sorteo_numero": "Sorteo N.º {numero}",
    "rot.sorteos": "Sorteos",
    "rot.sorteos_a_revisar": "Sorteos que requieren revisión",
    "rot.sorteos_aportados": "Sorteos aportados",
    "rot.sorteos_identificados": "Sorteos identificados",
    "rot.valor": "Valor",
    "rot.ver_en_curso": "Ver la extracción en curso",
    "rot.est_titulo": "Estadísticas de frecuencia",
    "rot.modalidad": "Modalidad",
    "rot.desde": "Desde",
    "rot.hasta": "Hasta",
    "rot.numero": "Número",
    "rot.consultar": "Consultar",
    "rot.frecuencia": "Frecuencia",
    "rot.porcentaje": "Porcentaje",
    "rot.est_considerados_uno": "{n} sorteo considerado, del {desde} al {hasta}.",
    "rot.est_considerados": "{n} sorteos considerados, del {desde} al {hasta}.",
    "rot.est_numero_consultado": (
        "El {numero} salió en {frecuencia} de {total} sorteos considerados ({porcentaje})."
    ),
    "rot.est_caption": "Apariciones de cada número en {modalidad}",
    "rot.est_grafico_titulo": "Frecuencia de cada número en {modalidad}",
    "rot.est_grafico_desc_uno": (
        "Gráfico de barras con las apariciones de cada número de 00 a 45 en {n} sorteo considerado"
    ),
    "rot.est_grafico_desc": (
        "Gráfico de barras con las apariciones de cada número de 00 a 45 en {n} sorteos "
        "considerados"
    ),
    "rot.est_grafico_resaltado": "; el {numero} aparece resaltado",
    "rot.est_barra": "{numero}: {frecuencia} apariciones",
    "rot.est_grafico_pie": "El alto de cada barra es proporcional a su cantidad de apariciones.",
    "rot.res_titulo": "Resultados del Quini 6",
    "rot.res_sorteo_del": "Sorteo N.º {numero} — sorteo del {fecha}",
    "rot.res_pendientes": "Resultados pendientes",
    "rot.ver_sorteo": "Ver el sorteo",
    "rot.res_ultimos": "Últimos resultados: Sorteo N.º {numero} — sorteo del {fecha}",
    "rot.res_estado_sorteo": "Estado del sorteo:",
    "rot.res_numeros_distintos": "{n} números distintos",
    "rot.numeros_ganadores": "Números ganadores",
    "rot.en_revision": "Información en revisión",
    "rot.ver_premios": "Ver premios y detalle",
    "rot.todos_los_sorteos": "Todos los sorteos",
    "rot.caption_sorteos": "Sorteos, del más reciente al más antiguo",
    "rot.buscar_sorteo": "Buscar un sorteo",
    "rot.buscar_por_numero": "Buscar por número de sorteo",
    "rot.numero_de_sorteo": "Número de sorteo",
    "rot.buscar": "Buscar",
    "rot.buscar_por_fecha": "Buscar por fecha del sorteo",
    "rot.buscar_sorteos": "Buscar sorteos",
    "rot.sorteos_del": "Sorteos del {fecha}",
    "rot.sorteo_del": "Sorteo del {fecha}",
    "rot.registrar_jugada": "Registrar una jugada",
    "rot.sin_modalidades": "Este sorteo no tiene modalidades aplicables.",
    "rot.conjunto_premio_extra": "Conjunto de números del POZO EXTRA",
    "rot.conjunto_explicacion": (
        "{n} números distintos, reunidos de TRADICIONAL, LA SEGUNDA y REVANCHA."
    ),
    "rot.corregido_el": "Corregido el {fecha}",
    "rot.fuente_consultada": "Fuente: {fuente}, consultada el {fecha}",
    "rot.fuente_sola": "Fuente: {fuente}",
    "rot.fuente_premios_consultada": "Fuente de los premios: {fuente}, consultada el {fecha}",
    "rot.fuente_premios_sola": "Fuente de los premios: {fuente}",
    "rot.premios": "Premios",
    "rot.aciertos_condicion": "Aciertos o condición",
    "rot.ganadores": "Ganadores",
    "rot.un_ganador": "1 ganador",
    "rot.n_ganadores": "{n} ganadores",
    "rot.no_disponible": "No disponible",
    "rot.importe_categoria": "Importe destinado a la categoría",
    "rot.importe_individual": "Importe individual por ganador",
    "rot.premios_pendientes": "Información de premios pendiente de publicación",
    "rot.pozo_vacante": "Pozo vacante o acumulado",
    "rot.numeros_bolillas": "Números",
    "rot.mis_jugadas": "Mis jugadas",
    "rot.caption_jugadas": "Mis jugadas, de la más reciente a la más antigua",
    "rot.numeros_jugada": "Números de la jugada",
    "rot.participa_en": "Participa en: {modalidades}",
    "rot.participa_en_rotulo": "Participa en",
    "rot.aciertos": "Aciertos",
    "rot.costo": "Costo",
    "rot.editar_jugada": "Editar jugada",
    "rot.guardar_igual": "Guardar igual",
    "rot.cancelar": "Cancelar",
    "rot.seis_elegidos": "Seis números elegidos",
    "rot.costo_jugada": "Costo de la jugada (en pesos)",
    "rot.costo_ayuda": "Por ejemplo, 1.500,50",
    "rot.guardar_cambios": "Guardar cambios",
    "rot.registrar_jugada_boton": "Registrar jugada",
    "rot.jugada_del_sorteo": "Jugada del sorteo N.º {numero}",
    "rot.editar": "Editar",
    "rot.estado_dos_puntos": "Estado:",
    "rot.comparacion_titulo": "Comparación con los resultados oficiales",
    "rot.eliminar_jugada": "Eliminar jugada",
    "rot.jugada_resumen": "Sorteo N.º {numero} — sorteo del {fecha} · {costo}",
    "rot.jugada_no_disponible": "Jugada no disponible",
    "rot.volver_mis_jugadas": "Volver a mis jugadas",
    "rot.publicado_en_revision": "Publicado · Información en revisión",
    "rot.resultado_publicado": "Resultado publicado",
    "rot.acertado": "(acertado)",
    "rot.numeros_oficiales": "Números oficiales: {numeros}",
    "rot.n_aciertos": "{n} aciertos",
    "rot.n_aciertos_conjunto": "{n} aciertos en el conjunto",
    "rot.elegibilidad": "Elegibilidad:",
    "rot.importe": "Importe:",
    "rot.opcion_sorteo": "Sorteo N.º {numero} — {fecha}",
    "rot.ingresar": "Ingresar",
    "rot.crear_cuenta": "Crear cuenta",
    "rot.crear_cuenta_intro": "Solo se pide un correo electrónico y una contraseña.",
    "rot.correo": "Correo electrónico",
    "rot.contrasena": "Contraseña",
    "rot.contrasena_ayuda": "Al menos 8 caracteres.",
    "rot.adm_sorteos": "Sorteos",
    "rot.adm_extraccion": "Extracción histórica",
    "rot.adm_caption": "Sorteos cargados, del más reciente al más antiguo",
    "rot.adm_numeros_estado": "Números {numeros} · Premios {premios}",
    "rot.adm_premios_estado": "Premios {premios}",
    "rot.adm_modificar_sorteo": "Modificar sorteo",
    "rot.adm_ver_historial": "Ver historial",
    "rot.adm_ver_publica": "Ver página pública",
    "rot.adm_resumen": "Sorteo del {fecha} · Completitud: {completitud} · {jugadas}",
    "rot.adm_admite_jugadas": "Admite jugadas",
    "rot.adm_no_admite_jugadas": "Ya no admite jugadas",
    "rot.adm_premio_extra_explicacion": (
        "POZO EXTRA no tiene números propios: su conjunto surge de TRADICIONAL, LA SEGUNDA y "
        "REVANCHA."
    ),
    "rot.adm_bloque_estado": "{bloque}: {estado}",
    "rot.adm_publicado_el": "Publicado el {fecha_hora}",
    "rot.adm_publicado_el_fuente": "Publicado el {fecha_hora} · Fuente: {fuente}",
    "rot.adm_numeros_publicados": "Números publicados",
    "rot.adm_en_revision_motivo": "En revisión: {motivo}",
    "rot.adm_correccion_preparacion": "Corrección en preparación",
    "rot.adm_actualizado": "{estado} — actualizado el {fecha_hora}.",
    "rot.adm_numeros_preparacion": "Números en preparación",
    "rot.adm_observado_motivo": "Observado: {motivo}",
    "rot.adm_cargar": "Cargar",
    "rot.adm_publicar_correccion": "Publicar corrección",
    "rot.adm_revisar_publicar": "Revisar y publicar",
    "rot.adm_resolver": "Resolver observación",
    "rot.adm_marcar_observado": "Marcar como Observado",
    "rot.adm_motivo_observacion": "Motivo de la observación",
    "rot.adm_observar": "Observar",
    "rot.adm_marcar_revision": "Marcar en revisión",
    "rot.adm_motivo_revision": "Motivo de la revisión",
    "rot.adm_quitar_revision": "Quitar revisión",
    "rot.adm_motivo_quitar": "Motivo para quitar la revisión",
    "rot.adm_corregir": "Corregir",
    "rot.adm_motivo_correccion": "Motivo de la corrección",
    "rot.adm_iniciar_correccion": "Iniciar corrección",
    "rot.adm_fuente_correccion": "Fuente de la corrección (descripción)",
    "rot.adm_fecha_fuente": "Fecha de consulta de la fuente",
    "rot.adm_sin_modalidades": "El sorteo no tiene modalidades aplicables.",
    "rot.adm_modificar_titulo": "Modificar el sorteo N.º {numero}",
    "rot.adm_duplicado": "El sorteo N.º {numero} ya existe.",
    "rot.adm_ir_existente": "Ir al sorteo existente",
    "rot.adm_modalidades_aplicables": "Modalidades aplicables",
    "rot.adm_premio_extra_requiere": "POZO EXTRA requiere TRADICIONAL, LA SEGUNDA y REVANCHA.",
    "rot.adm_numeros_de": "Números de {modalidad}",
    "rot.adm_premios_de": "Premios de {modalidad}",
    "rot.adm_correccion_explicacion": (
        "El público sigue viendo los valores publicados hasta que se publique la corrección."
    ),
    "rot.adm_borrador_explicacion": (
        "Lo que se guarde queda en Borrador y no es visible para el público."
    ),
    "rot.adm_seis_numeros": "Seis números distintos de 00 a 45",
    "rot.adm_guardar_borrador": "Guardar borrador",
    "rot.adm_premios_explicacion": (
        "Las categorías son fijas. Un dato vacío se registra como no disponible. Importes con "
        "coma decimal (por ejemplo, 1.500,50)."
    ),
    "rot.adm_caption_premios": "Datos por categoría (vacío = no disponible)",
    "rot.adm_categoria": "Categoría",
    "rot.adm_publicar": "Publicar",
    "rot.adm_publicar_titulo": "Publicar {bloque} de {modalidad}",
    "rot.adm_no_se_publico": "No se publicó la información:",
    "rot.adm_info_publicar": "Información a publicar",
    "rot.adm_categoria_ganadora_sin": "Categoría ganadora: Sin ganadores",
    "rot.adm_categoria_ganadora": "Categoría ganadora: {n} aciertos",
    "rot.adm_importe_destinado": "Importe destinado",
    "rot.adm_importe_individual": "Importe individual",
    "rot.adm_no_disponible": "no disponible",
    "rot.adm_fuente_publicar": "Fuente: {fuente}",
    "rot.adm_sin_registrar": "sin registrar",
    "rot.adm_fuente_consultada": "Fuente: {fuente}, consultada el {fecha}",
    "rot.adm_motivo_correccion_valor": "Motivo de la corrección: {motivo}",
    "rot.adm_errores_publicar": "Errores que impiden publicar",
    "rot.adm_sin_bloqueantes": "No hay errores bloqueantes.",
    "rot.adm_advertencias": "Advertencias",
    "rot.adm_historial_titulo": "Historial de cambios del sorteo N.º {numero}",
    "rot.adm_historial_caption": "Cambios, del más reciente al más antiguo",
    "rot.adm_accion": "Acción",
    "rot.adm_modalidad_bloque": "Modalidad y bloque",
    "rot.adm_valor_anterior": "Valor anterior",
    "rot.adm_valor_nuevo": "Valor nuevo",
    "rot.adm_autor": "Autor",
    "rot.adm_motivo": "Motivo",
    "rot.adm_sin_cambios": "Todavía no hay cambios registrados.",
    # sorteo
    "sorteo.combina": "Combina fuentes",
    "sorteo.inconsistencias": "Con inconsistencias",
    "sorteo.no_recuperado": "No recuperado",
    "sorteo.parcial": "Recuperado parcialmente",
    "sorteo.recuperado": "Recuperado",
    "sorteo.reglas_no_verificadas": "Reglas del período no verificadas",
    # tabla
    "tabla.orden_asc": "Orden ascendente",
    "tabla.orden_desc": "Orden descendente",
    # tema
    "tema.claro": "Claro",
    "tema.dispositivo": "Según el dispositivo",
    "tema.guardar": "Guardar tema",
    "tema.oscuro": "Oscuro",
    "tema.titulo": "Tema",
    # vacio
    "vacio.estadisticas.explicacion": 'Probar con otro período o con "Todo el historial".',
    "vacio.extracciones.explicacion": (
        "Cada extracción histórica genera un archivo CSV con los sorteos del período elegido."
    ),
    "vacio.extracciones.titulo": "Todavía no hay extracciones",
    "vacio.filtro.accion": "Quitar filtros",  # [005] § 4
    "vacio.filtro.explicacion": "Ningún elemento coincide con: {filtro}",
    "vacio.filtro.titulo": "Sin resultados para el filtro",
    "vacio.jugadas.accion": "Registrar mi primera jugada",
    "vacio.jugadas.explicacion": (
        "Cada jugada registrada muestra cuántos aciertos tuvo en cada sorteo"
    ),
    "vacio.jugadas.titulo": "Todavía no hay jugadas registradas",
    "vacio.resultados.accion_cargar": "Cargar sorteo",
    "vacio.resultados.accion_extraccion": "Extracción histórica",
    "vacio.resultados.explicacion": "Los resultados aparecen aquí cuando se publica cada sorteo.",
    "vacio.resultados.titulo": "Todavía no hay resultados publicados",
    "vacio.resultados_nota_admin": (
        "La extracción histórica genera un archivo CSV; no carga sorteos en la aplicación"
    ),
    # [004] contracts/mensajes.md (adm.*, nav.ruta, carga.*, permisos.*, form.trabajando_*)
    "adm.titulo": "Administración",
    "adm.opcion_sorteos": "Administrar sorteos",
    "adm.opcion_sorteos_ayuda": "Cargar, revisar y publicar sorteos, y extraerlos de las fuentes.",
    "adm.opcion_permisos": "Administrar permisos",
    "adm.opcion_permisos_ayuda": "Otorgar y quitar el permiso de administrador a las cuentas.",
    "adm.extraer": "Extraer sorteo",
    "nav.ruta": "Ruta de navegación",
    "carga.titulo": "Cargar sorteo",
    "carga.archivos": "Archivos CSV de la extracción histórica",
    "carga.archivos_ayuda": "Hasta 20 archivos: 5 MB por archivo y 50 MB por lote.",
    "carga.elegidos": "Archivos elegidos",
    "carga.revisar": "Revisar archivos",
    "form.trabajando_revisar": "Revisando…",
    "carga.manual": "Cargar a mano",
    "carga.manual_ayuda": "Ingresar un sorteo con el formulario de carga manual.",
    "carga.falta_archivo": "Falta elegir al menos un archivo",
    "carga.archivo_excedido": "El archivo {nombre} supera el tamaño máximo de 5 MB",
    "carga.lote_excedido": "El lote supera el máximo de 20 archivos o 50 MB",
    "carga.anteriores": "Cargas anteriores",
    "carga.sin_cargas": "Todavía no hay cargas de archivos.",
    "carga.titulo_carga": "Carga del {fecha_hora}",
    "carga.sin_guardar": (
        'Todavía no se guardó nada. Antes de confirmar con "Cargar archivos", conviene revisar el '
        "resumen de cada archivo."
    ),
    "carga.confirmar": "Cargar archivos",
    "form.trabajando_cargar": "Cargando…",
    "carga.revision_vencida": "La revisión previa venció: elija los archivos de nuevo.",
    "carga.avance": "{procesados} de {total} archivos procesados",
    "carga.estado_en_revision": "En revisión",
    "carga.estado_en_curso": "En curso",
    "carga.estado_terminada": "Terminada",
    "carga.descargar": "Descargar {nombre}",
    "carga.col_version": "Versión del contrato",
    "carga.col_filas": "Filas",
    "carga.col_sorteos": "Sorteos",
    "carga.col_crear": "Se crean",
    "carga.col_reemplazar": "Reemplazan valores",
    "carga.col_sin_cambios": "Sin cambios",
    "carga.col_no_cargar": "No se cargan",
    "carga.errores_fila": "Errores por fila",
    "carga.advertencias": "Advertencias",
    "carga.archivo_cargado": "Cargado",
    "carga.archivo_con_advertencias": "Cargado con advertencias",
    "carga.archivo_no_cargado": "No se pudo cargar",
    "carga.sorteo_crear": "Se crea",
    "carga.sorteo_creado": "Creado",
    "carga.sorteo_reemplazar": "Reemplaza valores",
    "carga.sorteo_reemplazado": "Reemplazado",
    "carga.sorteo_sin_cambios": "Sin cambios",
    "carga.sorteo_no_cargar": "No se carga",
    "carga.sorteo_no_cargado": "No cargado",
    "carga.motivo_no_csv": "No es un archivo .csv",
    "carga.motivo_codificacion": "El archivo no está en UTF-8 o tiene marca BOM",
    "carga.motivo_fin_de_linea": (
        "Las líneas del archivo no terminan en \\r\\n, como exige el contrato"
    ),
    "carga.motivo_vacio": "El archivo está vacío o solo tiene encabezados",
    "carga.motivo_encabezado": "El encabezado no corresponde a ninguna versión del contrato",
    "carga.motivo_version": (
        "La versión del contrato de las filas no es 1.0, 2.0 ni 3.0, o no coincide con el "
        "encabezado"
    ),
    "carga.motivo_sin_filas": "Ninguna fila se pudo interpretar",
    "carga.motivo_sin_permiso": (
        "No se procesó: la cuenta que confirmó la carga ya no tiene permiso de administrador"
    ),
    "carga.fila_numero": "Fila {fila}: el valor {valor} de {columna} no es un número del 00 al 45",
    "carga.fila_valor": "Fila {fila}: el valor {valor} no es válido en {columna}",
    "carga.fila_columnas": (
        "Fila {fila}: tiene {cantidad} columnas y el encabezado tiene {esperadas}"
    ),
    "carga.fila_vacia": "Fila {fila}: la columna {columna} está vacía",
    "carga.fila_version": (
        "Fila {fila}: la versión del contrato {valor} no coincide con la del encabezado ({version})"
    ),
    "carga.fila_repetida": (
        "Fila {fila}: repite el sorteo {sorteo}, {modalidad}, {categoria} de la fila {otra}"
    ),
    "carga.fila_formula": (
        "Fila {fila}: la columna {columna} empieza como una fórmula y no tiene el apóstrofo de "
        "protección"
    ),
    "carga.fila_datos_sorteo": (
        "Fila {fila}: los datos del sorteo {sorteo} no coinciden con los de sus otras filas"
    ),
    "carga.fila_categoria": "Fila {fila}: la categoría {categoria} no pertenece a {modalidad}",
    "carga.sin_fecha": "Sin fecha: no se puede crear el sorteo",
    "carga.fecha_distinta": "La fecha del archivo no coincide con la registrada",
    "carga.no_recuperado": "No recuperado: no se carga",
    "carga.fecha_conservada": "El archivo no trae la fecha del sorteo: se conserva la registrada",
    "carga.modalidad_no_aplicable": "La modalidad {nombre} no es aplicable a este sorteo",
    "carga.numeros_no_disponibles": "Números no disponibles: no se cargan",
    "carga.numeros_sin_determinar": "Números sin determinar: no se cargan",
    "carga.numeros_distintos": (
        "Los números de {modalidad} no son iguales en todas sus filas: no se cargan"
    ),
    "carga.pozo_extra_distinto": (
        "Los números de POZO EXTRA del archivo no coinciden con los de TRADICIONAL, LA "
        "SEGUNDA y REVANCHA"
    ),
    "carga.categoria_n_aciertos": (
        "{categoria}: no tiene lugar en las categorías de premios y no se carga"
    ),
    "carga.aciertos_distintos": "{categoria} de {modalidad}: el archivo informa {valor} aciertos",
    "carga.estado_pozo_incoherente": (
        "{categoria} de {modalidad}: el estado del pozo ({estado}) no coincide con la cantidad "
        "de ganadores"
    ),
    "carga.calculo_no_previsto": (
        "{dato}: el valor fue calculado de una forma no prevista y no se carga"
    ),
    "carga.con_inconsistencias": 'El archivo informa este sorteo "Con inconsistencias"',
    "carga.sin_corroborar": "Datos sin corroborar: {datos}",
    "carga.reemplaza_borrador": "Reemplaza un borrador en preparación",
    "carga.sorteo_en_otro_archivo": "El sorteo {n} figura también en {archivo}",
    "carga.procedencia_no_reconocida": "Procedencia no reconocida",
    "carga.marca_sin_corroborar": "Sin corroborar",
    "carga.marca_calculado": "Calculado: {calculo}",
    "carga.marca_conservado": "Conservado de la versión anterior",
    "carga.motivo_correccion": "Carga desde el archivo {nombre}",
    "carga.motivo_observado": "Cargado desde el archivo {nombre} con datos en conflicto: {detalle}",
    "carga.perdida_dato": "Se pierde un dato publicado: {dato}",
    "admin.accion_cargar_archivo": "Cargar desde archivo",
    "carga.origen": "Origen",
    "carga.origen_archivo": "Archivo",
    "carga.origen_version": "Versión del contrato",
    "carga.origen_cargado_el": "Cargado el",
    "carga.origen_cargado_por": "Cargado por",
    "carga.origen_fuente": "Fuente registrada",
    "carga.origen_procedencia": "Procedencia",
    "carga.origen_discrepancias": "Discrepancias",
    "carga.origen_observaciones": "Observaciones",
    "carga.origen_publicado": "Publicado vigente",
    "carga.origen_nuevo": "Nuevo",
    "carga.origen_cambia": "Cambia",
    "permisos.titulo": "Administrar permisos",
    "permisos.administradores": "Cuentas con permiso de administrador",
    "permisos.cuenta_actual": "Cuenta actual",
    "permisos.correo": "Correo electrónico de la cuenta",
    "permisos.otorgar": "Otorgar permiso",
    "form.trabajando_otorgar": "Otorgando…",
    "permisos.otorgado": "Se otorgó el permiso de administrador a {correo}.",
    "permisos.no_existe": "No existe una cuenta con ese correo.",
    "permisos.ya_es_admin": "La cuenta ya tiene permiso de administrador.",
    "permisos.quitar": "Quitar permiso",
    "form.trabajando_quitar": "Quitando…",
    "permisos.confirmar_quitar": "¿Quitar el permiso de administrador a {correo}?",
    "permisos.confirmar_quitar_ayuda": (
        "Esa cuenta deja de acceder a Administración desde su siguiente consulta."
    ),
    "permisos.quitado": "Se quitó el permiso de administrador a {correo}.",
    "permisos.quitado_propio": "Se quitó el permiso de administrador a su cuenta.",
    "permisos.ultimo_admin": (
        "Debe quedar al menos un administrador. Otorgue el permiso a otra cuenta antes de "
        "quitar este."
    ),
    "permisos.historial": "Historial de permisos",
    "permisos.col_fecha_hora": "Fecha y hora",
    "permisos.col_autor": "Realizado por",
    "permisos.col_cuenta": "Cuenta",
    "permisos.col_accion": "Acción",
    "permisos.accion_otorgar": "Otorgó el permiso",
    "permisos.accion_quitar": "Quitó el permiso",
    "permisos.consola": "consola",
    "permisos.sin_historial": "Todavía no hay cambios de permisos.",
    # [004] ampliación HU-06 a HU-09 (contracts/mensajes.md § 6 a § 9)
    # Texto que [001] tenía literal en resultados/servicios.py, catalogado sin cambiar la redacción
    # para que Next.js muestre lo mismo al confirmar el lote sin cotejo (AC-8.4).
    "admin.falta_cotejo": "Falta confirmar que la información se cotejó con la fuente oficial.",
    "listado.filtros": "Filtros",
    "listado.filtrar_aria": "Filtrar sorteos",
    "listado.anio": "Año",
    "listado.todos": "Todos",
    "listado.no_publicados": "No publicados",
    # [004] HU-10, D-25: eliminar varios sorteos (seleccionados o filtrados).
    "listado.eliminar_seleccionados": "Eliminar los seleccionados",
    "listado.eliminar_n": "Eliminar los {n} sorteos filtrados",
    "listado.eliminar_n_uno": "Eliminar el sorteo filtrado",
    "listado.seleccionar": "Seleccionar el sorteo N.º {numero}",
    "elim_lote.titulo": "Eliminar sorteos",
    "elim_lote.ninguno_seleccionado": "Seleccione al menos un sorteo para eliminar.",
    "elim_lote.nada_eliminado": "Todavía no se eliminó nada.",
    "elim_lote.se_elimina": (
        "De cada sorteo se eliminan todas sus versiones de números y premios y su historial de "
        "cambios. Ninguno está publicado, en revisión ni tiene jugadas de usuarios."
    ),
    "elim_lote.fuera_publicado": (
        "Está publicado, en revisión o tiene jugadas: se elimina uno por uno, desde su menú."
    ),
    "elim_lote.conteo_eliminar": "Sorteos que se eliminan",
    "elim_lote.conteo_fuera": "Sorteos que quedan fuera",
    "elim_lote.caption": "Sorteos elegidos y qué pasa con cada uno",
    "elim_lote.col_resultado": "Resultado",
    "elim_lote.se_elimina_fila": "Se elimina",
    "elim_lote.queda_fuera": "Queda fuera: {motivo}",
    "elim_lote.accion": "Eliminar {n} sorteos",
    "elim_lote.accion_uno": "Eliminar 1 sorteo",
    "elim_lote.ninguno": "Ninguno de estos sorteos se puede eliminar desde aquí.",
    "elim_lote.avance": "{procesados} de {total} sorteos procesados",
    "elim_lote.avance_uno": "{procesados} de 1 sorteo procesado",
    "elim_lote.terminado": (
        "Eliminación terminada. Sorteos eliminados: {eliminados}. Sorteos que quedaron fuera: "
        "{fuera}."
    ),
    "elim_lote.quedaron_fuera": "Quedaron fuera",
    "listado.numero_desde": "Número desde",
    "listado.numero_hasta": "Número hasta",
    "listado.fecha_desde": "Fecha desde",
    "listado.fecha_hasta": "Fecha hasta",
    "listado.estado": "Estado",
    "listado.revision": "Revisión",
    "listado.aplicar": "Aplicar filtros",
    "listado.quitar": "Quitar filtros",
    "listado.resumen": "Filtros: {filtros}",
    "listado.resumen_anio": "año {anio}",
    "listado.resumen_numero": "número {desde} a {hasta}",
    "listado.resumen_fecha": "fecha {desde} a {hasta}",
    "listado.resumen_estado": "estado: {estado}",
    "listado.resumen_revision": "revisión: {revision}",
    "listado.rango": "Sorteos {desde} a {hasta} de {total}",
    "listado.sin_coincidencias": "Ningún sorteo coincide con los filtros.",
    "listado.numero_invalido": "El número de sorteo no es válido",
    "listado.fecha_invalida": "La fecha no es válida: el formato es dd/mm/aaaa",
    "listado.anio_invalido": "El año tiene que ser uno de la lista",
    "listado.opcion_invalida": "La opción tiene que ser una de la lista",
    "listado.numero_rango": "El número desde no puede ser mayor que el número hasta",
    "listado.fecha_rango": "La fecha desde no puede ser posterior a la fecha hasta",
    "listado.col_revision": "Revisión",
    "listado.col_acciones": "Acciones",
    "listado.volver": "← Administrar sorteos",
    "revision.con_errores": "Con errores bloqueantes",
    "revision.individual": "Requiere publicación individual",
    "revision.con_advertencias": "Con advertencias",
    "revision.listo": "Listo para publicar",
    "revision.sin_pendientes": "Sin pendientes",
    "revision.bloques": "{situacion}: {n} bloques",
    "revision.un_bloque": "{situacion}: 1 bloque",
    "lote.publicar_filtrados": "Publicar sorteos filtrados",
    "form.trabajando_preparar": "Preparando…",
    "lote.nada_publicado": "Todavía no se publicó nada.",
    "lote.sin_filtros": (
        "No hay filtros aplicados: se publican los bloques listos de todos los sorteos ({n})."
    ),
    "lote.conteo_sorteos": "Sorteos",
    "lote.conteo_bloques": "Bloques que se publican",
    "lote.conteo_correcciones": "Correcciones de valores publicados",
    "lote.conteo_advertencias": "Bloques con advertencias",
    "lote.conteo_fuera": "Bloques que quedan fuera",
    "lote.por_modalidad": "Bloques que se publican por modalidad",
    "lote.col_modalidad": "Modalidad",
    "lote.col_numeros": "Números",
    "lote.col_premios": "Premios",
    "lote.fuera": "Quedan fuera",
    "lote.fuera_bloqueante": "Error bloqueante: {texto}",
    "lote.fuera_observado": "Observado: {motivo}",
    "lote.fuera_perdida": "Perdería un dato publicado: publíquelo desde el sorteo",
    "lote.fuera_cambio": "Cambió después de la confirmación",
    "lote.fuera_sin_confirmar": "Advertencias sin confirmar",
    "lote.advertencias": "Advertencias",
    "lote.confirmo_cotejo": "Confirmo que cotejé la información con la fuente",
    "lote.confirmo_advertencias": "Confirmo las advertencias listadas",
    "lote.sin_confirmar_ayuda": "Sin confirmar las advertencias se publican {n} bloques",
    "lote.publicar_n": "Publicar {n} bloques",
    "lote.ninguno": "Ningún bloque de los sorteos filtrados se puede publicar.",
    "lote.avance": "{procesados} de {total} bloques procesados",
    "lote.en_curso": (
        "Hay una publicación de sorteos filtrados en curso, iniciada por {correo}: "
        "{procesados} de {total} bloques."
    ),
    "lote.ver_avance": "Ver el avance",
    # [005] § 2: "rótulo: cantidad" para no combinar tres plurales en una frase.
    "lote.terminado": (
        "Publicación terminada. Bloques publicados: {publicados}. Sorteos: {sorteos}. "
        "Bloques que quedaron fuera: {fuera}."
    ),
    "lote.publicados": "Publicados",
    "lote.quedaron_fuera": "Quedaron fuera",
    "lote.vencido": (
        'La confirmación venció. Para publicar, es necesario volver a elegir "Publicar sorteos '
        'filtrados".'
    ),
    "lote.estado_preparada": "Por confirmar",
    "lote.estado_en_curso": "En curso",
    "lote.estado_terminada": "Terminada",
    "historial.publicacion_lote": "Publicación de sorteos filtrados",
    "eliminar.accion": "Eliminar sorteo",
    "eliminar.titulo": "¿Eliminar el sorteo N.º {numero}?",
    "eliminar.se_elimina": "Se elimina:",
    "eliminar.versiones": "Todas sus versiones de números y premios, y su historial de cambios.",
    "eliminar.jugadas": "Se eliminan {n} jugadas de usuarios",
    "eliminar.sin_jugadas": "No tiene jugadas de usuarios.",
    "eliminar.irreversible": "Esta acción no se puede deshacer.",
    "eliminar.publicado": (
        "Este sorteo está publicado: desaparecerá de los resultados, los premios, "
        "las estadísticas y las comparaciones de jugadas"
    ),
    "eliminar.escribir_numero": "Escribir el número del sorteo para confirmar",  # [005] § 5
    "eliminar.numero_no_coincide": "El número no coincide con el del sorteo.",
    "eliminar.hecho": "Se eliminó el sorteo N.º {numero}.",
    "eliminar.en_uso": (
        "El sorteo se está usando en una carga o en una publicación en curso. "
        "Inténtelo cuando termine."
    ),
    "eliminar.no_existe": "El sorteo ya no existe.",
    # [005] contracts/mensajes.md: claves nuevas (T006). Las que cambian de texto o se retiran
    # se tocan en la historia que cambia su pantalla. Gemelas `_uno`: R-03, mensaje_cantidad().
    "comp.aciertos_sin_premio_uno": "1 acierto — Sin premio",
    "rot.n_aciertos_uno": "1 acierto",
    "rot.n_aciertos_conjunto_uno": "1 acierto en el conjunto",
    "rot.n_ganadores_uno": "1 ganador",
    "est.huecos_uno": "El período incluye 1 sorteo sin información disponible para esta modalidad",
    "eliminar.jugadas_uno": "Se elimina 1 jugada de usuarios",
    "jugada.faltan_uno": "Falta 1 número",
    "form.no_avanza_uno": "No se puede continuar: hay 1 campo con error",
    "ext.avance_uno": "{n} de 1 sorteo procesado",
    "ext.termino_advertencias_uno": (
        "La extracción terminó con advertencias: 1 sorteo requiere revisión"
    ),
    "ext.termino_error_uno": "La extracción terminó con error: 1 sorteo no se pudo recuperar",
    "obs.numeros_cantidad_uno": (
        "{modalidad}: la fuente publica 1 número en lugar de seis. No se usan."
    ),
    "rot.est_numero_consultado_uno": (
        "El {numero} salió en {frecuencia} de 1 sorteo considerado ({porcentaje})."
    ),
    "carga.avance_uno": "{procesados} de 1 archivo procesado",
    "carga.fila_columnas_uno": "Fila {fila}: tiene 1 columna y el encabezado tiene {esperadas}",
    "revision.bloques_uno": "{situacion}: 1 bloque",
    "lote.sin_confirmar_ayuda_uno": "Sin confirmar las advertencias se publica 1 bloque",
    "lote.publicar_n_uno": "Publicar 1 bloque",
    "lote.avance_uno": "{procesados} de 1 bloque procesado",
    "lote.en_curso_uno": (
        "Hay una publicación de sorteos filtrados en curso, iniciada por {correo}: {procesados}"
        " de 1 bloque."
    ),
    "listado.rango_uno": "1 sorteo",
    "eliminar.ruta": "Eliminar sorteo N.º {numero}",
    "resumen.bloques_publicados": "{n} de {m} bloques publicados",
    "resumen.sin_cargar": "{n} sin cargar",
    "resumen.en_borrador": "{n} en borrador",
    "resumen.observados": "{n} observados",
    "resumen.observados_uno": "1 observado",
    "resumen.con_correccion": "{n} con corrección en preparación",
    "resumen.sin_modalidades": "Sin modalidades aplicables",
    "filtros.grupo_sorteo": "Sorteo",
    "filtros.grupo_fecha": "Fecha del sorteo",
    "filtros.grupo_situacion": "Situación",
    "listado.filtros_n": "Filtros ({n})",
    "filtro.aplicado": "{rotulo}: {valor}",
    "filtro.quitar_nombre": "{filtro}, quitar filtro",
    "filtro.lista": "Filtros aplicados",
    "listado.publicar_n": "Publicar los {n} sorteos filtrados",
    "listado.publicar_n_uno": "Publicar el sorteo filtrado",
    "ext.rango": "Extracciones {desde} a {hasta} de {total}",
    "ext.rango_uno": "1 extracción",
    "pag.ir_a": "Página {n}",
    "pag.nav": "Paginación",
    "jugada.eliminar_titulo": "¿Eliminar la jugada del sorteo N.º {N}?",
    "ext.eliminar_pregunta": "¿Eliminar la extracción del {fecha_hora}?",
    "rot.adm_publicar_pregunta": "¿Publicar {bloque} de {modalidad}?",
    "rot.boton_buscar_numero": "Buscar por número",
    "rot.boton_buscar_fecha": "Buscar por fecha",
    "busqueda.sin_sorteo": "No hay un sorteo N.º {N}",
    "busqueda.sin_sorteo_explicacion": (
        "El número no corresponde a ningún sorteo cargado. Probar con otro número o buscar por "
        "fecha."
    ),
    "busqueda.sin_fecha": "No hay sorteos del {fecha}",
    "busqueda.sin_fecha_explicacion": "Probar con otra fecha o buscar por número.",
    "busqueda.ver_todos": "Ver todos los sorteos",
    "est.aplicar": "Aplicar",
    "est.periodo": "Período",
    # Resultados: último sorteo y sorteos anteriores (prototipo/interface-design)
    "res.ultimo": "Último sorteo",
    "res.anteriores": "Sorteos anteriores",
    "res.anteriores_corto": "Anteriores",
    "res.que_ver": "Qué sorteos ver",
    "res.mis_numeros": "Mis 6 números",
    "res.mis_numeros_ayuda": "Escribilos y se pintan en cada jugada donde salieron.",
    "res.mi_numero": "Número {posicion} de 6",
    "res.repetido": "El {nn} está repetido",
    "res.borrar": "Limpiar",
    "res.buscar": "Número o fecha del sorteo",
    "res.buscar_ejemplo": "{numero} o {fecha}",
    "res.mostrar_mas": "Mostrar más sorteos",
    "res.mas_recientes": "Volver a los más recientes",
    "res.ver_premios": "Ver premios del sorteo",
    "res.por_ganador": "Importe por ganador",
    "res.destinado": "Destinado a la categoría",
    "res.rango": "Sorteos {desde} a {hasta} de {total}",
    "res.rango_uno": "1 sorteo",
    # [005] § 12 (01/12/2026): total de la variante sin filtros del patrón Listado.
    "jugada.rango": "Jugadas {desde} a {hasta} de {total}",
    "jugada.rango_uno": "1 jugada",
    "carga.rango": "Cargas {desde} a {hasta} de {total}",
    "carga.rango_uno": "1 carga",
    "permisos.rango": "Cambios {desde} a {hasta} de {total}",
    "permisos.rango_uno": "1 cambio",
    "ext.titulo_detalle": "Extracción del {fecha_hora}",
    "carga.titulo_manual": "Cargar a mano",
    "nav.volver_administracion": "← Administración",
    "nav.volver_sorteo": "← Sorteo N.º {numero}",
    "nav.volver_permisos": "← Administrar permisos",
    "nav.volver_cargas": "← Cargar sorteo",
    "nav.volver_jugada": "← Jugada del sorteo N.º {N}",
    "adm.estado_listos": "{n} listos para publicar",
    "adm.estado_listos_uno": "1 listo para publicar",
    "adm.estado_errores": "{n} con errores bloqueantes",
    "adm.estado_errores_uno": "1 con errores bloqueantes",
    "adm.estado_ver_listos": "{n} listos para publicar: ver esos sorteos",
    "adm.estado_ver_listos_uno": "1 listo para publicar: ver ese sorteo",
    "adm.estado_ver_errores": "{n} con errores bloqueantes: ver esos sorteos",
    "adm.estado_ver_errores_uno": "1 con errores bloqueantes: ver ese sorteo",
    "adm.estado_sin_pendientes": "Sin pendientes",
    "adm.estado_admins": "{n} cuentas administradoras",
    "adm.estado_admins_uno": "1 cuenta administradora",
    "admin.confirmar_advertencias": (
        "Antes de publicar, es necesario confirmar expresamente las advertencias."
    ),
    "form.salir_sin_guardar": "Hay cambios sin guardar. ¿Salir de todos modos?",
    "adm.numeros_leyenda": "Números sorteados",
    "adm.numero_posicion": "{n}",
    "nav.volver_resultados": "← Resultados",
    # [005] § 10: literales de plantillas catalogados sin cambiar la redacción.
    "rot.adm_correccion_insignia": "corrección en preparación",
    # Rediseño de Estadísticas (08/12 y 09/12/2026): resumen, evolución y frecuencias ([005] § 13).
    "est.premios_titulo": "Resumen Informativo - {modalidad}",
    "rot.est_premios_periodo": "(Del {desde} al {hasta})",
    "est.premios_destinado": "Destinado a premios",
    "est.premios_repartido": "Repartido entre ganadores",
    "est.premios_sorteos": "Sorteos",
    "est.premios_ganadores": "Ganadores",
    "est.premios_vacantes": "Cantidad de pozos vacantes",
    "est.premios_casilleros": "Cada casillero es un sorteo: lleno, con ganadores; vacío, vacante.",
    "rot.est_casillero_vacante": "N.º {sorteo} ({fecha}): vacante",
    "rot.est_casillero_ganado": "N.º {sorteo} ({fecha}): con ganadores",
    "est.premios_maximo": "Premio individual más alto",
    "est.premios_promedio": "Premio individual promedio",
    "est.premios_promedio_ayuda": "Lo repartido dividido por la cantidad de ganadores.",
    "est.premios_procedencia": "{categoria}, sorteo N.º {sorteo} del {fecha}",
    "est.premios_sin_ganadores": "Sin ganadores en el período",
    "est.premios_mas_frecuentes": "Los 6 números que más salieron",
    "rot.est_mas_frecuente": "{numero}: {frecuencia} apariciones ({porcentaje})",
    "rot.est_mas_frecuente_uno": "{numero}: {frecuencia} aparición ({porcentaje})",
    "est.premios_nota": (
        "Lo destinado suma el pozo de cada sorteo: un pozo vacante se acumula y vuelve a "
        "contarse en el sorteo siguiente. El pozo mayor es la categoría con más aciertos."
    ),
    "est.premios_sin_datos": "No hay premios publicados de {modalidad} en el período seleccionado",
    "est.evolucion_titulo": "Evolución del monto destinado",
    "est.evolucion_mostrar": "Mostrar",
    "est.evolucion_todas": "Todas las modalidades",
    "rot.est_evolucion_grafico": "Monto destinado a premios en cada sorteo: {modalidades}",
    "rot.est_evolucion_desc": (
        "Del {desde} al {hasta}. Eje vertical en millones de pesos, desde cero."
    ),
    "rot.est_evolucion_punto": "{modalidad}, N.º {sorteo} ({fecha}): {monto}",
    "rot.est_millones": "$ {monto} M",
    "est.evolucion_resumen": "Primer y último sorteo del período",
    "est.evolucion_rango": "De {inicio} a {fin}",
    "est.tendencia_sube": "Subió {porcentaje}",
    "est.tendencia_baja": "Bajó {porcentaje}",
    "est.tendencia_sube_sin_base": "Subió",
    "est.tendencia_igual": "Sin cambios",
    "est.evolucion_pie": "Cada punto es un sorteo; el eje vertical empieza en cero.",
    "est.evolucion_pie_picos": (
        "Cada punto marca un pico (el monto más alto antes de una baja) o el último "
        "sorteo; el eje vertical empieza en cero."
    ),
    "est.premio_extra_numeros": (
        "En POZO EXTRA cuenta el conjunto de números de TRADICIONAL, LA SEGUNDA y "
        "REVANCHA de cada sorteo, sin repetir."
    ),
    "rot.est_frecuencia_titulo": "Frecuencia de apariciones - {modalidad}",
    "rot.est_frecuencia_periodo": "({n} sorteos del {desde} al {hasta})",
    "rot.est_frecuencia_periodo_uno": "({n} sorteo del {desde} al {hasta})",
    "rot.est_barra_consultar": "Consultar el {numero}: {frecuencia} apariciones",
    "rot.est_barra_consultar_uno": "Consultar el {numero}: {frecuencia} aparición",
    # Rediseño de Ingresar (09/12/2026): bajada del talón ([005] § 14).
    "cuenta.ingresar_bajada": (
        "Para ver las jugadas guardadas y compararlas con los resultados oficiales."
    ),
    # Rediseño de Crear cuenta (09/12/2026): contraseña repetida y requisitos ([005] § 15).
    "rot.repetir_contrasena": "Repetir contraseña",
    "cuenta.falta_repetir_contrasena": "Falta repetir la contraseña",
    "cuenta.contrasenas_distintas": "Las contraseñas no coinciden",
    "cuenta.contrasenas_coinciden": "Las contraseñas coinciden",
    "cuenta.contrasena_insegura": "La contraseña no cumple todos los requisitos",
    "cuenta.requisitos_titulo": "La contraseña necesita:",
    "cuenta.requisito_largo": "Al menos 10 caracteres",
    "cuenta.requisito_mayuscula": "Una letra mayúscula",
    "cuenta.requisito_minuscula": "Una letra minúscula",
    "cuenta.requisito_numero": "Un número",
    "cuenta.requisito_simbolo": "Un símbolo, como ! ? # $ % o -",
    "cuenta.requisito_cumplido": "(cumplido)",
    "cuenta.requisito_pendiente": "(pendiente)",
    # Menú del encabezado con tema y ayuda (09/12/2026, [005] § 16).
    "ayuda.titulo": "Ayuda",
    "ayuda.que_es": "¿Qué es QUINI_6?",
    "ayuda.que_es_texto": (
        "Un sitio para consultar los resultados, los premios y las estadísticas del Quini 6. "
        "Para consultar no hace falta una cuenta. QUINI_6 no vende apuestas ni realiza pagos."
    ),
    "ayuda.sorteo": "¿Cómo se consulta un sorteo?",
    "ayuda.sorteo_texto": (
        "En Resultados están el último sorteo y la lista de los anteriores, con un buscador por "
        "número o por fecha. Cada sorteo muestra los números de cada modalidad y sus premios."
    ),
    "ayuda.estadisticas": "¿Qué muestran las estadísticas?",
    "ayuda.estadisticas_texto": (
        "Cuántas veces salió cada número, los premios repartidos y la evolución del monto "
        "destinado en el período elegido. Describen sorteos pasados: no anticipan resultados."
    ),
    "ayuda.cuenta": "¿Para qué sirve una cuenta?",
    "ayuda.cuenta_texto": (
        "Para guardar jugadas en Mis jugadas y compararlas con los resultados oficiales de "
        "cada sorteo."
    ),
    "ayuda.fuente": "¿De dónde salen los resultados?",
    "ayuda.fuente_texto": (
        "Del extracto oficial que se indica en cada resultado. La información es de consulta: "
        "ante cualquier diferencia, vale el extracto oficial."
    ),
    # Simulación sobre el histórico ([006] contracts/mensajes.md, R-11).
    "nav.simulacion": "Simulación",
    "nav.volver_simulacion": "← Simulación",  # detalle de un sorteo abierto desde la Simulación
    "sim.titulo": "Simulación",
    "sim.bajada": (
        "Qué premios habría obtenido una combinación de seis números en los sorteos ya publicados."
    ),
    "sim.leyenda": "Simulación sobre sorteos pasados. No predice resultados futuros.",
    "sim.combinacion": "Combinación",
    "sim.numero_n": "Número {n}",
    "sim.ayuda_combinacion": "Seis números distintos entre 00 y 45, en cualquier orden.",
    "sim.periodo": "Período (opcional)",
    "sim.ayuda_periodo": "Sin fechas, se consideran todos los sorteos publicados.",
    "sim.simular": "Simular",
    "sim.simulando": "Simulando…",
    "sim.otra_combinacion": "Simular otra combinación",  # enlace a /simulacion/ vacía (16/12/2026)
    "sim.falta_numero": "Falta el número {n}",
    "sim.repetido": "El {nn} ya está en la combinación",
    "sim.periodo_invertido": "La fecha hasta no puede ser anterior a la fecha desde",
    "sim.errores_resumen": "Revisar los datos marcados para simular.",
    "sim.error_campo": "{campo}: {mensaje}",  # línea de error de la rejilla (patrones.md § 2)
    "sim.resumen": "Resumen",
    "sim.dato_combinacion": "Combinación",
    "sim.dato_periodo": "Período",
    "sim.periodo_del_al": "del {desde} al {hasta}",
    "sim.dato_sorteos": "Sorteos considerados",
    "sim.dato_premios": "Premios",
    "sim.premios_modalidad": "{modalidad}: {n}",
    "sim.pendientes": (
        "{n} resultados no se pudieron determinar porque falta información publicada."
    ),
    "sim.pendientes_uno": "1 resultado no se pudo determinar porque falta información publicada.",
    "sim.titulo_premios": "Premios",
    "sim.barra_premios": "Premios {desde} a {hasta} de {total}",
    "sim.barra_premios_uno": "1 premio",
    "sim.col_sorteo": "Sorteo",
    "sim.col_fecha": "Fecha",
    "sim.col_modalidad": "Modalidad",
    "sim.col_aciertos": "Aciertos",
    "sim.col_categoria": "Categoría",
    "sim.col_importe": "Importe individual",
    "sim.sin_premios": "La combinación no obtuvo premios en los {n} sorteos considerados.",
    "sim.sin_premios_uno": "La combinación no obtuvo premios en el único sorteo considerado.",
    "sim.sin_informacion": (
        "No hay sorteos publicados en el período elegido (0 sorteos considerados)."
    ),
}


def mensaje(clave: str, **valores: object) -> str:
    """Texto de ``clave`` con sus variables completas (``{n}``, ``{fecha}``…).

    Una clave inexistente es un error de programación (``KeyError``), nunca un texto vacío.
    """
    texto = MENSAJES[clave]
    return texto.format_map(valores) if valores else texto


def mensaje_cantidad(clave: str, cantidad: int, /, **valores: object) -> str:
    """[005] R-03, FR-004: texto de una cantidad, en singular si vale 1.

    Usa ``‹clave›_uno`` cuando ``cantidad == 1`` y la gemela existe; si no, ``clave`` (0 incluido).
    La cantidad va como ``{n}``, salvo que ``valores`` traiga otro ``n`` (por ejemplo, los
    procesados de ``ext.avance``, donde la cantidad que decide el número es ``{m}``). Los dos
    primeros parámetros son solo posicionales: un texto puede usar ``{cantidad}`` como variable.
    """
    singular = f"{clave}_uno"
    elegida = singular if cantidad == 1 and singular in MENSAJES else clave
    return mensaje(elegida, **{"n": cantidad, **valores})
