"""Vistas de administración de resultados (US2, US7). Todas exigen permiso de administrador
en cada GET y POST (FR-011, Const. IV)."""

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods, require_POST

from cuentas.decoradores import administrador_requerido
from dominio.mensajes import MENSAJES, mensaje, mensaje_cantidad
from dominio.tipos import EstadoBloque, Modalidad, nombre_categoria
from quini6.confirmacion import confirmacion, datos
from quini6.formulario_pendiente import con_pendiente, reanudable
from quini6.idempotencia import con_idempotencia
from quini6.navegacion import ruta_volver
from quini6.templatetags.formato_ar import fecha_ar
from resultados import consultas, servicios
from resultados.forms import (
    ConcursoForm,
    CorreccionForm,
    MotivoForm,
    NumerosForm,
    PremiosForm,
    PublicarForm,
)
from resultados.models import Concurso

NUMEROS = consultas.NUMEROS
PREMIOS = consultas.PREMIOS
BASE = "/administracion/concursos"

TEXTO_ESTADO_ADMIN = {
    EstadoBloque.SIN_CARGAR: "Sin cargar",
    EstadoBloque.BORRADOR: "Borrador",
    EstadoBloque.OBSERVADO: "Observado",
    EstadoBloque.PUBLICADO: "Publicado",
    EstadoBloque.EN_REVISION: "En revisión",
}
CLASE_ESTADO = {
    # [005] RN-05, ui/patrones.md § 4.5: gris sin novedad, ámbar pide atención, verde terminado.
    EstadoBloque.SIN_CARGAR: "estado--neutral",
    EstadoBloque.BORRADOR: "estado--warning",
    EstadoBloque.OBSERVADO: "estado--warning",
    EstadoBloque.PUBLICADO: "estado--success",
    EstadoBloque.EN_REVISION: "estado--warning",
}
#: [005] RN-05, AC-6.6, ui/patrones.md § 4.5 ("Bloque (admin)"): variante e icono de la insignia;
#: el mismo cuadro que ``INSIGNIA_BLOQUE`` de frontend/…/concursos/_componentes/estado-bloque.tsx.
INSIGNIA_BLOQUE = {
    EstadoBloque.SIN_CARGAR: ("neutral", "circle-dashed"),
    EstadoBloque.BORRADOR: ("warning", "triangle-alert"),
    EstadoBloque.OBSERVADO: ("warning", "triangle-alert"),
    EstadoBloque.PUBLICADO: ("success", "circle-check"),
    EstadoBloque.EN_REVISION: ("warning", "triangle-alert"),
}
NOMBRE_BLOQUE = {NUMEROS: "Números", PREMIOS: "Premios"}


def _url_panel(numero: int) -> str:
    return f"{BASE}/{numero}/"


class SorteoInexistente(Http404):
    """[004] AC-9.9, caso límite "otra pestaña" (T195): el sorteo no existe o se eliminó."""


def _concurso(numero: int) -> Concurso:
    concurso = consultas.cargar_concurso(numero)
    if concurso is None:
        raise SorteoInexistente
    return concurso


def sorteo_existente(vista):
    """[004] T195: si el sorteo no existe (o se eliminó en otra pestaña), 404 con "El sorteo ya
    no existe." y "Volver a sorteos". Como no queda registro (RN-25), el texto es el mismo para
    un sorteo que nunca existió."""
    from functools import wraps

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        try:
            return vista(request, *args, **kwargs)
        except SorteoInexistente:
            return render(
                request,
                "resultados/admin/no_existe.html",
                {"volver": ruta_volver(request.GET.get("volver") or request.POST.get("volver"))},
                status=404,
            )

    return envoltura


def _contexto_bloque(numero: int, modalidad: Modalidad, bloque: str):
    if bloque == NUMEROS and not modalidad.tiene_extraccion_propia:
        raise Http404  # RN-15: premio-extra/numeros no existe
    concurso = _concurso(numero)
    mc = consultas.modalidad_concurso(concurso, modalidad)
    if mc is None:
        raise Http404
    return concurso, mc


def _info_bloque(mc, bloque: str) -> dict:
    estado = consultas.estado_bloque(mc, bloque)
    trabajo = consultas.version_en_trabajo(mc, bloque)
    vigente = consultas.version_vigente(mc, bloque)
    return {
        "bloque": bloque,
        "nombre": NOMBRE_BLOQUE[bloque],
        "estado": estado,
        "texto_estado": TEXTO_ESTADO_ADMIN[estado],
        "clase_estado": CLASE_ESTADO[estado],
        "insignia": {
            "texto": TEXTO_ESTADO_ADMIN[estado],
            "variante": INSIGNIA_BLOQUE[estado][0],
            "icono": INSIGNIA_BLOQUE[estado][1],
        },
        "trabajo": trabajo,
        "vigente": vigente,
        "correccion_en_preparacion": vigente is not None and trabajo is not None,
        "en_revision": estado is EstadoBloque.EN_REVISION,
        "motivo_revision": getattr(mc, f"{bloque}_motivo_revision"),
        "url": f"{BASE}/{mc.concurso.numero}/{mc.modalidad_enum.slug}/{bloque}",
        # [004] FR-018, FR-019 (R-10, R-11): origen del archivo y comparación con lo publicado.
        "origen": consultas.origen_de_bloque(trabajo or vigente),
        "comparacion": consultas.comparacion_de_bloque(trabajo),
    }


def _filas(concurso: Concurso) -> list[dict]:
    filas = []
    for mc in consultas._modalidades(concurso):
        bloques = []
        if mc.modalidad_enum.tiene_extraccion_propia:
            bloques.append(_info_bloque(mc, NUMEROS))
        bloques.append(_info_bloque(mc, PREMIOS))
        filas.append({"modalidad": mc.modalidad_enum, "mc": mc, "bloques": bloques})
    # [004] AC-7.5, R-23: la evaluación de cada bloque pendiente, la misma de la columna
    # "Revisión"; [005] AC-6.2, T105: el paso siguiente es principal solo en el bloque listo para
    # avanzar (la publicación lo permite, aunque tenga advertencias).
    trabajos = [b["trabajo"] for f in filas for b in f["bloques"] if b["trabajo"] is not None]
    evaluaciones = servicios.evaluar_versiones(trabajos)
    for fila in filas:
        for b in fila["bloques"]:
            evaluacion = (
                evaluaciones[consultas.clave_version(b["trabajo"])] if b["trabajo"] else None
            )
            b["evaluacion"] = evaluacion
            b["listo_para_avanzar"] = bool(evaluacion and evaluacion.listo_para_avanzar)
    return filas


def _direccion_listado(parametros: dict) -> str:
    """La dirección del listado con sus filtros y su página (para ``?volver=``, AC-6.7)."""
    from quini6.tablas import con_parametros

    consulta = con_parametros(parametros)
    return f"{BASE}/" + (consulta if consulta != "?" else "")


def _formulario_filtros(filtros_o_errores, anios: list[int]) -> dict:
    """Datos de ``ui/_filtros.html`` ([005] RN-03, R-06, AC-5.2): los grupos "Sorteo", "Fecha del
    sorteo" y "Situación"; abierto en el teléfono solo si hay un error."""
    from dominio.filtros_sorteos import ErroresFiltros

    if isinstance(filtros_o_errores, ErroresFiltros):
        valores, errores, aplicados = filtros_o_errores.valores, filtros_o_errores.por_campo, 0
    else:
        valores, errores = filtros_o_errores.a_parametros(), {}
        aplicados = filtros_o_errores.aplicados

    def campo(nombre, clave, tipo, opciones=None, todos=None):
        datos = {
            "nombre": nombre,
            "etiqueta": MENSAJES[clave],
            "tipo": tipo,
            "valor": valores.get(nombre, ""),
            "error": MENSAJES[errores[nombre]] if nombre in errores else "",
        }
        if opciones is not None:
            datos["opciones"] = opciones
        if todos is not None:
            datos["todos"] = todos
        return datos

    return {
        "accion": f"{BASE}/",
        "abierto": bool(errores),
        "aplicados": aplicados,
        "grupos": [
            {
                "leyenda": MENSAJES["filtros.grupo_sorteo"],
                "campos": [
                    campo("anio", "listado.anio", "select", [(str(a), str(a)) for a in anios]),
                    campo("numero_desde", "listado.numero_desde", "numero"),
                    campo("numero_hasta", "listado.numero_hasta", "numero"),
                ],
            },
            {
                "leyenda": MENSAJES["filtros.grupo_fecha"],
                "campos": [
                    campo("fecha_desde", "listado.fecha_desde", "fecha"),
                    campo("fecha_hasta", "listado.fecha_hasta", "fecha"),
                ],
            },
            {
                "leyenda": MENSAJES["filtros.grupo_situacion"],
                "campos": [
                    # D-24: la opción vacía es el valor por defecto, "No publicados".
                    campo(
                        "estado",
                        "listado.estado",
                        "select",
                        consultas.opciones_estado(),
                        MENSAJES["listado.no_publicados"],
                    ),
                    campo("revision", "listado.revision", "select", consultas.opciones_revision()),
                ],
            },
        ],
    }


def _resumen_fila(resumen: consultas.ResumenSorteo) -> dict:
    """[005] AC-5.5: el resumen de una línea de la columna "Modalidad", en partes para dibujar
    cada "·" aparte (``aria-hidden``) y con su tono (RN-05)."""
    from dominio.resumen_modalidades import texto_resumen

    datos = resumen.resumen_modalidades
    return {"partes": texto_resumen(datos).split(" · "), "tono": datos.tono}


def contexto_listado(request) -> dict:
    """[004] HU-06, HU-07: listado filtrado y paginado (50 por página) con la columna
    "Revisión". Con un filtro inválido se muestran los errores y el listado sin filtrar
    (FR-032); los filtros y la página quedan en la dirección (FR-031)."""
    from urllib.parse import urlencode

    from dominio.filtros_sorteos import ESTADO_TODOS, ErroresFiltros, FiltrosSorteos, leer_filtros
    from resultados import lotes

    anios = consultas.anios_con_sorteos()
    leidos = leer_filtros(request.GET, anios)
    filtros = FiltrosSorteos() if isinstance(leidos, ErroresFiltros) else leidos
    pagina = consultas.listado_admin(filtros, request.GET.get("pagina"))
    parametros = filtros.a_parametros()
    volver = _direccion_listado({**parametros, "pagina": pagina.pagina})
    sorteos = [
        {
            "concurso": s.concurso,
            "completitud": s.texto_completitud,
            # [005] AC-6.6, T117: la completitud como insignia, igual que en el panel (§ 4.5).
            "insignia_completitud": consultas.insignia_completitud(s.resumen.completitud),
            "resumen": _resumen_fila(s.resumen),
            "revision": consultas.vista_revision(s.revision),
            "href": f"{BASE}/{s.concurso.numero}/?" + urlencode({"volver": volver}),
            "nombre_menu": f"{MENSAJES['listado.col_acciones']}: N.º {s.concurso.numero}",
        }
        for s in pagina.elementos
    ]
    for item in sorteos:
        # AC-9.1: menú ⋮ por fila ([002] patrón de acciones por fila); [005] AC-5.6: sin "Ver
        # sorteo" (el número del sorteo es el enlace).
        item["acciones"] = [
            {  # [004] AC-9.1
                "texto": MENSAJES["eliminar.accion"],
                "href": f"{BASE}/{item['concurso'].numero}/eliminar/?"
                + urlencode({"volver": volver}),
                "icono": "trash-2",
                "destructivo": True,
            },
        ]
    desde = (pagina.pagina - 1) * consultas.TAMANO_PAGINA_SORTEOS + 1 if pagina.total else 0
    return {
        "concursos": sorteos,
        # [005] AC-5.1, [004] AC-3.2: "Extraer sorteo" y "Cargar sorteo" secundarios e iguales.
        "acciones_encabezado": [
            {"texto": MENSAJES["adm.extraer"], "href": "/administracion/extracciones/"},
            {"texto": MENSAJES["admin.crear"], "href": "/administracion/cargas/"},
        ],
        "pagina": pagina,
        "parametros": parametros,
        "filtros": _formulario_filtros(leidos, anios),
        # [005] RN-04, AC-5.3: los filtros aplicados que se quitan de a uno.
        "aplicados": [
            {"texto": f.texto, "quitar": f"{BASE}/{f.quitar}"}
            for f in consultas.filtros_aplicados_sorteos(leidos, request.GET, anios)
        ],
        "rango": {"desde": desde, "hasta": desde + len(sorteos) - 1, "total": pagina.total},
        "hay_sorteos": bool(anios),
        "volver": volver,
        # D-24: "Quitar filtros" muestra todos los sorteos (sin ``estado`` volvería el defecto).
        "sin_filtros": f"{BASE}/?estado={ESTADO_TODOS}",
        # [004] AC-8.1, AC-8.10: botón del lote con los filtros vigentes, lote en curso y aviso.
        "filtros_ocultos": parametros,
        "lote_en_curso": lotes.lote_en_curso(),
        "lote_terminado": aviso_lote_terminado(request.user),
    }


@administrador_requerido
def listado(request):
    return render(request, "resultados/admin/listado.html", contexto_listado(request))


@administrador_requerido
@reanudable("sorteo.crear")
@require_http_methods(["GET", "POST"])
@con_idempotencia("sorteo.crear")  # [003] FR-031
def nuevo(request):
    inicial = con_pendiente(request, {}, ConcursoForm)  # [003] FR-032
    form = ConcursoForm(request.POST or None, initial=inicial)
    duplicado = None
    if request.method == "POST" and form.is_valid():
        try:
            concurso = servicios.crear_concurso(
                request.user,
                form.cleaned_data["numero"],
                form.cleaned_data["fecha_sorteo"],
                form.cleaned_data["modalidades"],
            )
        except servicios.ConcursoDuplicado as error:
            duplicado = error.numero
        except servicios.ErrorResultados as error:
            for mensaje in error.mensajes:
                form.add_error("modalidades", mensaje)
        else:
            messages.success(request, f"Se creó el sorteo N.º {concurso.numero}.")
            return redirect(_url_panel(concurso.numero))
    return render(
        request,
        "resultados/admin/concurso_form.html",
        {"form": form, "duplicado": duplicado, "modificar": False},
    )


@administrador_requerido
@sorteo_existente
@reanudable("sorteo.modificar")
@require_http_methods(["GET", "POST"])
def modificar(request, numero: int):
    concurso = _concurso(numero)
    inicial = {
        "fecha_sorteo": concurso.fecha_sorteo,
        "modalidades": [mc.modalidad for mc in concurso.modalidades.all()],
    }
    inicial = con_pendiente(request, inicial, ConcursoForm)  # [003] FR-032
    form = ConcursoForm(request.POST or None, initial=inicial, modificar=True)
    if request.method == "POST" and form.is_valid():
        try:
            servicios.modificar_concurso(
                request.user,
                concurso,
                form.cleaned_data["fecha_sorteo"],
                form.cleaned_data["modalidades"],
            )
        except servicios.ErrorResultados as error:
            for mensaje in error.mensajes:
                form.add_error(None, mensaje)
        else:
            messages.success(request, "Se guardaron los cambios del sorteo.")
            return redirect(_url_panel(numero))
    return render(
        request,
        "resultados/admin/concurso_form.html",
        {"form": form, "modificar": True, "concurso": concurso},
    )


@administrador_requerido
@sorteo_existente
def panel(request, numero: int):
    from dominio.revision_sorteo import situacion

    concurso = _concurso(numero)
    filas = _filas(concurso)
    evaluaciones = [b["evaluacion"] for f in filas for b in f["bloques"] if b["evaluacion"]]
    revision = situacion(evaluaciones)
    admite = consultas.admite_jugadas_nuevas(concurso)
    numero_texto = str(concurso.numero)
    return render(
        request,
        "resultados/admin/panel.html",
        {
            "concurso": concurso,
            "filas": filas,
            "volver": ruta_volver(request.GET.get("volver")),  # [004] AC-6.7, R-21
            # [004] AC-7.5, RN-22: la misma situación que la columna "Revisión" del listado;
            # [005] AC-6.1: junto al título.
            "revision": consultas.vista_revision(revision),
            # [005] AC-6.1, AC-6.6: datos del sorteo (la completitud como insignia, § 4.5).
            "datos_encabezado": [
                {
                    "rotulo": MENSAJES["rot.fecha_del_sorteo"],
                    "valor": fecha_ar(concurso.fecha_sorteo),
                },
                {
                    "rotulo": MENSAJES["rot.estado"],
                    "insignia": consultas.insignia_completitud(consultas.completitud(concurso)),
                },
            ],
            "jugadas": MENSAJES[
                "rot.adm_admite_jugadas" if admite else "rot.adm_no_admite_jugadas"
            ],
            "acciones_encabezado": [
                {
                    "texto": MENSAJES["rot.adm_modificar_sorteo"],
                    "href": f"{BASE}/{numero_texto}/modificar/",
                },
                {
                    "texto": MENSAJES["rot.adm_ver_historial"],
                    "href": f"{BASE}/{numero_texto}/historial/",
                },
                {"texto": MENSAJES["rot.adm_ver_publica"], "href": f"/resultados/{numero_texto}/"},
            ],
        },
    )


def _redirigir_publicado(request, numero):
    messages.error(request, MENSAJES["admin.bloque_publicado"])
    return redirect(_url_panel(numero))


def _fuente_inicial(version) -> dict:
    if version is None:
        return {}
    return {
        "fuente_descripcion": version.fuente_descripcion,
        "fuente_fecha_consulta": version.fuente_fecha_consulta,
        "motivo_correccion": version.motivo_correccion,
    }


@administrador_requerido
@sorteo_existente
@reanudable("sorteo.numeros")
@require_http_methods(["GET", "POST"])
def numeros(request, numero: int, modalidad: Modalidad):
    concurso, mc = _contexto_bloque(numero, modalidad, NUMEROS)
    trabajo = consultas.version_en_trabajo(mc, NUMEROS)
    if trabajo is None and consultas.version_vigente(mc, NUMEROS) is not None:
        return _redirigir_publicado(request, numero)
    inicial = _fuente_inicial(trabajo)
    if trabajo is not None:
        for i, n in enumerate(sorted(trabajo.numeros), start=1):
            inicial[f"n{i}"] = f"{n:02d}"
    es_correccion = bool(trabajo and trabajo.es_correccion)
    inicial = con_pendiente(request, inicial, NumerosForm)  # [003] FR-032
    form = NumerosForm(request.POST or None, initial=inicial, es_correccion=es_correccion)
    if request.method == "POST" and form.is_valid():
        try:
            servicios.guardar_borrador_numeros(
                request.user,
                mc,
                form.cleaned_data["numeros"],
                form.cleaned_data.get("fuente_descripcion") or "",
                form.cleaned_data.get("fuente_fecha_consulta"),
                form.cleaned_data.get("motivo_correccion") or "",
            )
        except servicios.ErrorResultados as error:
            for mensaje in error.mensajes:
                form.add_error(None, mensaje)
        else:
            messages.success(request, f"Se guardó el borrador de números de {modalidad.nombre}.")
            return redirect(_url_panel(numero))
    return render(
        request,
        "resultados/admin/numeros.html",
        {
            "form": form,
            "concurso": concurso,
            "modalidad": modalidad,
            "trabajo": trabajo,
            "es_correccion": es_correccion,
        },
    )


@administrador_requerido
@sorteo_existente
@reanudable("sorteo.premios")
@require_http_methods(["GET", "POST"])
def premios(request, numero: int, modalidad: Modalidad):
    concurso, mc = _contexto_bloque(numero, modalidad, PREMIOS)
    trabajo = consultas.version_en_trabajo(mc, PREMIOS)
    if trabajo is None and consultas.version_vigente(mc, PREMIOS) is not None:
        return _redirigir_publicado(request, numero)
    inicial = _fuente_inicial(trabajo)
    if trabajo is not None:
        if trabajo.sin_ganadores:
            inicial["aciertos_categoria_ganadora"] = "SIN"
        elif trabajo.aciertos_categoria_ganadora is not None:
            inicial["aciertos_categoria_ganadora"] = str(trabajo.aciertos_categoria_ganadora)
        for cat in trabajo.categorias.all():
            for campo in servicios.CAMPOS_PREMIO:
                valor = getattr(cat, campo)
                if valor is None:
                    continue
                if campo == "ganadores":
                    inicial[f"{cat.categoria}_{campo}"] = str(valor)
                else:
                    inicial[f"{cat.categoria}_{campo}"] = f"{valor:.2f}".replace(".", ",")
    es_correccion = bool(trabajo and trabajo.es_correccion)
    inicial = con_pendiente(request, inicial, PremiosForm)  # [003] FR-032
    form = PremiosForm(
        request.POST or None, initial=inicial, modalidad=modalidad, es_correccion=es_correccion
    )
    if request.method == "POST" and form.is_valid():
        try:
            servicios.guardar_borrador_premios(
                request.user,
                mc,
                form.cleaned_data["datos_por_categoria"],
                form.cleaned_data["aciertos"],
                form.cleaned_data["sin_ganadores"],
                form.cleaned_data.get("fuente_descripcion") or "",
                form.cleaned_data.get("fuente_fecha_consulta"),
                form.cleaned_data.get("motivo_correccion") or "",
            )
        except servicios.ErrorResultados as error:
            for mensaje in error.mensajes:
                form.add_error(None, mensaje)
        else:
            messages.success(request, f"Se guardó el borrador de premios de {modalidad.nombre}.")
            return redirect(_url_panel(numero))
    return render(
        request,
        "resultados/admin/premios.html",
        {
            "form": form,
            "concurso": concurso,
            "modalidad": modalidad,
            "trabajo": trabajo,
            "es_correccion": es_correccion,
        },
    )


def _trabajo_o_error(request, mc, bloque):
    trabajo = consultas.version_en_trabajo(mc, bloque)
    if trabajo is None:
        messages.error(request, "No hay información en Borrador u Observado en este bloque.")
    return trabajo


@administrador_requerido
@sorteo_existente
@require_POST
def observar(request, numero: int, modalidad: Modalidad, bloque: str):
    _, mc = _contexto_bloque(numero, modalidad, bloque)
    trabajo = _trabajo_o_error(request, mc, bloque)
    if trabajo is not None:
        form = MotivoForm(request.POST)
        try:
            if not form.is_valid():
                raise servicios.ErrorResultados("Falta el motivo de la observación.")
            servicios.observar(request.user, trabajo, form.cleaned_data["motivo"])
        except servicios.ErrorResultados as error:
            for mensaje in error.mensajes:
                messages.error(request, mensaje)
        else:
            messages.success(request, "La información quedó Observada.")
    return redirect(_url_panel(numero))


@administrador_requerido
@sorteo_existente
@require_POST
def resolver(request, numero: int, modalidad: Modalidad, bloque: str):
    _, mc = _contexto_bloque(numero, modalidad, bloque)
    trabajo = _trabajo_o_error(request, mc, bloque)
    if trabajo is not None:
        try:
            servicios.resolver_observacion(request.user, trabajo)
        except servicios.ErrorResultados as error:
            for mensaje in error.mensajes:
                messages.error(request, mensaje)
        else:
            messages.success(
                request, "Se resolvió la observación: la información volvió a Borrador."
            )
    return redirect(_url_panel(numero))


@administrador_requerido
@sorteo_existente
@require_http_methods(["GET", "POST"])
def publicar(request, numero: int, modalidad: Modalidad, bloque: str):
    concurso, mc = _contexto_bloque(numero, modalidad, bloque)
    trabajo = _trabajo_o_error(request, mc, bloque)
    if trabajo is None:
        return redirect(_url_panel(numero))
    form = PublicarForm(request.POST or None)
    errores = []
    if request.method == "POST" and form.is_valid():
        try:
            servicios.publicar(
                request.user,
                trabajo,
                advertencias_confirmadas=form.cleaned_data["confirmar_advertencias"],
                cotejo_confirmado=form.cleaned_data["cotejo"],
            )
        except servicios.ErrorResultados as error:
            errores = error.mensajes
        else:
            texto = "Se publicó la corrección" if trabajo.es_correccion else "Se publicó"
            messages.success(
                request, f"{texto}: {NOMBRE_BLOQUE[bloque].lower()} de {modalidad.nombre}."
            )
            return redirect(_url_panel(numero))
    bloqueantes, advertencias = servicios.revisar_para_publicar(trabajo)
    contexto = {
        "form": form,
        "concurso": concurso,
        "modalidad": modalidad,
        "bloque": bloque,
        "nombre_bloque": NOMBRE_BLOQUE[bloque],
        "trabajo": trabajo,
        "bloqueantes": bloqueantes,
        "advertencias": advertencias,
        "errores": errores,
        # [004] FR-018, FR-019, AC-2.2 a AC-2.4: origen (abierto) y comparación con lo publicado.
        "origen": consultas.origen_de_bloque(trabajo),
        "comparacion": consultas.comparacion_de_bloque(trabajo),
    }
    if bloque == PREMIOS:
        contexto["categorias"] = [
            {
                "nombre": nombre_categoria(
                    modalidad, c.categoria, trabajo.aciertos_categoria_ganadora
                ),
                "datos": c,
            }
            for c in sorted(
                trabajo.categorias.all(), key=lambda c: modalidad.categorias.index(c.categoria)
            )
        ]
    contexto.update(_confirmar_publicacion(concurso, modalidad, bloque, trabajo, bloqueantes))
    return render(request, "resultados/admin/publicar.html", contexto)


def _confirmar_publicacion(concurso, modalidad, bloque, trabajo, bloqueantes) -> dict:
    """[005] HU-03, T069 (ui/patrones.md § 3.5): ruta hasta el sorteo, "Volver" a su panel y una
    sola Confirmacion: pregunta, fuente (y motivo de una corrección), aviso (los errores que impiden
    publicar o, si no hay, ``info``), y la acción principal ("Publicar" o "Publicar corrección")."""
    nombre = NOMBRE_BLOQUE[bloque].lower()
    panel = _url_panel(concurso.numero)
    pares = [("rot.fuente", trabajo.fuente_descripcion or mensaje("rot.adm_sin_registrar"))]
    if trabajo.fuente_fecha_consulta:
        pares.append(("rot.adm_fecha_fuente", fecha_ar(trabajo.fuente_fecha_consulta)))
    if trabajo.es_correccion:
        pares.append(("rot.adm_motivo_correccion", trabajo.motivo_correccion, True))
    accion = "rot.adm_publicar_correccion" if trabajo.es_correccion else "rot.adm_publicar"
    return {
        "niveles": [
            ("adm.titulo", "/administracion/"),
            ("adm.opcion_sorteos", f"{BASE}/"),
            (mensaje("rot.sorteo_numero", numero=concurso.numero), panel),
            (
                mensaje(
                    "rot.adm_publicar_titulo",
                    accion=mensaje(accion),
                    bloque=nombre,
                    modalidad=modalidad.nombre,
                ),
                None,
            ),
        ],
        "confirmacion": confirmacion(
            titulo=mensaje("rot.adm_publicar_pregunta", bloque=nombre, modalidad=modalidad.nombre),
            datos=datos(*pares),
            consecuencia=mensaje(
                "rot.adm_errores_publicar" if bloqueantes else "rot.adm_sin_bloqueantes"
            ),
            severidad="danger" if bloqueantes else "info",
            lista=[b.texto for b in bloqueantes],
            accion=accion,
            variante="principal",
            icono="",
            trabajando="form.trabajando_publicar",
            cancelar=panel,
        ),
    }


# --- US7: revisión, corrección e historial ---------------------------------------------


def _con_motivo(request, accion, *args):
    form = MotivoForm(request.POST)
    try:
        if not form.is_valid():
            raise servicios.ErrorResultados("Falta el motivo.")
        accion(request.user, *args, form.cleaned_data["motivo"])
    except servicios.ErrorResultados as error:
        for mensaje in error.mensajes:
            messages.error(request, mensaje)
        return False
    return True


@administrador_requerido
@sorteo_existente
@require_POST
def revision(request, numero: int, modalidad: Modalidad, bloque: str):
    _, mc = _contexto_bloque(numero, modalidad, bloque)
    if _con_motivo(request, servicios.marcar_revision, mc, bloque):
        messages.success(request, "El bloque quedó En revisión.")
    return redirect(_url_panel(numero))


@administrador_requerido
@sorteo_existente
@require_POST
def quitar_revision(request, numero: int, modalidad: Modalidad, bloque: str):
    _, mc = _contexto_bloque(numero, modalidad, bloque)
    if _con_motivo(request, servicios.quitar_revision, mc, bloque):
        messages.success(request, "Se quitó la marca de revisión.")
    return redirect(_url_panel(numero))


@administrador_requerido
@sorteo_existente
@require_POST
def corregir(request, numero: int, modalidad: Modalidad, bloque: str):
    _, mc = _contexto_bloque(numero, modalidad, bloque)
    form = CorreccionForm(request.POST)
    try:
        if not form.is_valid():
            mensajes = [e for errores in form.errors.values() for e in errores]
            raise servicios.ErrorResultados(mensajes)
        servicios.iniciar_correccion(
            request.user,
            mc,
            bloque,
            form.cleaned_data["motivo"],
            form.cleaned_data["fuente_descripcion"],
            form.cleaned_data["fuente_fecha_consulta"],
        )
    except servicios.ErrorResultados as error:
        for mensaje in error.mensajes:
            messages.error(request, mensaje)
        return redirect(_url_panel(numero))
    messages.success(
        request, "Se inició la corrección. El público sigue viendo los valores publicados."
    )
    return redirect(f"{BASE}/{numero}/{modalidad.slug}/{bloque}/")


@administrador_requerido
@sorteo_existente
def historial(request, numero: int):
    concurso = _concurso(numero)
    return render(
        request,
        "resultados/admin/historial.html",
        {"concurso": concurso, "cambios": consultas.historial_cambios(concurso)},
    )


# --- [004] HU-08: publicar los sorteos filtrados (R-24, contracts/rutas.md § 5) -------------


def _url_lote(lote) -> str:
    return f"{BASE}/publicaciones/{lote.pk}/"


def _volver_de_lote(lote) -> str:
    return _direccion_listado(dict(lote.filtros or {}))


def aviso_lote_terminado(usuario, lote=None) -> dict | None:
    """[004] AC-8.10 (U1): quien inició el lote ve una sola vez "Se publicaron N bloques…",
    enlazado al resumen, la primera vez que abre el listado o el lote después de terminado. Se
    muestra en la página (no como aviso de sesión, que es solo texto en [003])."""
    from resultados import lotes

    terminado = lotes.tomar_aviso_terminado(usuario, lote)
    if terminado is None:
        return None
    resultado = lotes.resultado_lote(terminado)
    return {
        "id": terminado.pk,
        "texto": mensaje(
            "lote.terminado",
            publicados=resultado["publicados"],
            sorteos=resultado["sorteos_publicados"],
            fuera=resultado["fuera"],
        ),
        "href": _url_lote(terminado),
    }


@administrador_requerido
@reanudable("lote.preparar")
@require_POST
@con_idempotencia("lote.preparar")
def preparar_publicacion(request):
    """[004] FR-034, FR-035: prepara el lote con los filtros enviados (campos ocultos) → 303 a la
    confirmación. Filtros inválidos → 303 al listado con esos filtros (que muestra los errores)."""
    from dominio.filtros_sorteos import CAMPOS, ErroresFiltros, leer_filtros
    from resultados import lotes

    filtros = leer_filtros(request.POST, consultas.anios_con_sorteos())
    if isinstance(filtros, ErroresFiltros):
        valores = {c: request.POST.get(c, "") for c in CAMPOS}
        return redirect(_direccion_listado(valores), permanent=False)
    lote = lotes.preparar_lote(request.user, request.session.session_key, filtros)
    return redirect(_url_lote(lote))


def _contexto_lote(request, lote, errores=None) -> dict:
    from dominio.filtros_sorteos import ErroresFiltros, leer_filtros
    from resultados import lotes

    filtros = leer_filtros(lote.filtros or {}, consultas.anios_con_sorteos())
    return {
        **lotes.detalle_lote(lote, request.GET.get("pagina")),
        "resumen_filtros": ""
        if isinstance(filtros, ErroresFiltros)
        else consultas.texto_resumen_filtros(filtros),
        "volver": _volver_de_lote(lote),
        "errores": errores or {},
        "url": _url_lote(lote),
        "parametros_paginacion": {},
    }


@administrador_requerido
@require_http_methods(["GET"])
def publicacion(request, id: int):
    """[004] AC-8.2 a AC-8.5, AC-8.8, AC-8.10: confirmación (``PREPARADA``), avance (``EN_CURSO``,
    fragmento sondeable cada 3 s) o resumen (``TERMINADA``). Vencido o de otra sesión → 404."""
    from resultados import lotes

    lote = lotes.lote_de_sesion(id, request.session.session_key)
    if lote is None:
        raise Http404
    if lote.estado == lote.Estado.TERMINADA and lote.creada_por_id == request.user.pk:
        aviso_lote_terminado(request.user, lote)  # ya lo está viendo: no se repite en el listado
    contexto = _contexto_lote(request, lote)
    if request.headers.get("HX-Request") and lote.estado != lote.Estado.PREPARADA:
        return render(request, "resultados/admin/_avance_lote.html", contexto)
    return render(request, "resultados/admin/publicacion_lote.html", contexto)


@administrador_requerido
@reanudable("lote.confirmar")
@require_POST
@con_idempotencia("lote.confirmar")
def confirmar_publicacion(request, id: int):
    """[004] AC-8.3, AC-8.4, AC-8.9: confirma el lote (idempotente). Sin cotejo → 200 con el error
    junto a la casilla. Vencido → 303 al listado con ``lote.vencido``."""
    from resultados import lotes

    lote = lotes.lote_de_sesion(id, request.session.session_key)
    if lote is None:
        messages.error(request, MENSAJES["lote.vencido"])
        return redirect(f"{BASE}/")
    resultado = lotes.confirmar_lote(
        request.user,
        lote,
        cotejo=request.POST.get("cotejo") in ("on", "1", "true"),
        advertencias=request.POST.get("advertencias") in ("on", "1", "true"),
    )
    if isinstance(resultado, lotes.ErrorLote):
        if resultado.clave == "lote.vencido":
            messages.error(request, resultado.texto)
            return redirect(f"{BASE}/")
        errores = {resultado.campo or "general": resultado.texto}
        return render(
            request,
            "resultados/admin/publicacion_lote.html",
            _contexto_lote(request, lote, errores),
        )
    return redirect(_url_lote(resultado))


# --- [004] HU-10: eliminar varios sorteos (D-25, RN-27) -----------------------------------


def _url_eliminacion(lote) -> str:
    return f"{BASE}/eliminaciones/{lote.pk}/"


def numeros_elegidos(valores) -> list[int]:
    """Los números de las casillas marcadas, sin repetidos (lo que no es un número se ignora)."""
    return sorted({int(v) for v in valores if str(v).strip().isdigit()})


@administrador_requerido
@reanudable("elim_lote.preparar")
@require_POST
@con_idempotencia("elim_lote.preparar")
def preparar_eliminacion(request):
    """[004] FR-042, FR-043: prepara la eliminación de los sorteos marcados
    (``alcance=seleccion``) o de todos los filtrados → 303 a la confirmación. Sin ninguno marcado
    → 303 al listado con ``elim_lote.ninguno_seleccionado``."""
    from dominio.filtros_sorteos import CAMPOS, ErroresFiltros, leer_filtros
    from resultados import eliminaciones

    filtros = leer_filtros(request.POST, consultas.anios_con_sorteos())
    if isinstance(filtros, ErroresFiltros):
        valores = {c: request.POST.get(c, "") for c in CAMPOS}
        return redirect(_direccion_listado(valores), permanent=False)
    numeros = None
    if request.POST.get("alcance") == "seleccion":
        numeros = numeros_elegidos(request.POST.getlist("numeros"))
        if not numeros:
            messages.error(request, MENSAJES["elim_lote.ninguno_seleccionado"])
            return redirect(_direccion_listado(filtros.a_parametros()))
    lote = eliminaciones.preparar(request.user, request.session.session_key, filtros, numeros)
    return redirect(_url_eliminacion(lote))


def _contexto_eliminacion(request, lote, error: str = "") -> dict:
    from resultados import eliminaciones

    return {
        **eliminaciones.detalle(lote, request.GET.get("pagina")),
        "volver": _direccion_listado(dict(lote.filtros or {})),
        "error": error,
        "url": _url_eliminacion(lote),
        "parametros_paginacion": {},
    }


@administrador_requerido
@require_http_methods(["GET"])
def eliminacion(request, id: int):
    """[004] AC-10.3, AC-10.5, AC-10.6: confirmación (``PREPARADA``), avance (``EN_CURSO``,
    fragmento sondeable cada 3 s) o resumen (``TERMINADA``). Vencida o de otra sesión → 404."""
    from resultados import eliminaciones

    lote = eliminaciones.de_sesion(id, request.session.session_key)
    if lote is None:
        raise Http404
    contexto = _contexto_eliminacion(request, lote)
    if request.headers.get("HX-Request") and lote.estado != lote.Estado.PREPARADA:
        return render(request, "resultados/admin/_avance_eliminacion.html", contexto)
    return render(request, "resultados/admin/eliminacion_lote.html", contexto)


@administrador_requerido
@reanudable("elim_lote.confirmar")
@require_POST
@con_idempotencia("elim_lote.confirmar")
def confirmar_eliminacion(request, id: int):
    """[004] AC-10.4, AC-10.7: confirma (idempotente). Vencida → 303 al listado con
    ``lote.vencido``; ninguno se puede eliminar → 200 con el error."""
    from resultados import eliminaciones, lotes

    lote = eliminaciones.de_sesion(id, request.session.session_key)
    if lote is None:
        messages.error(request, MENSAJES["lote.vencido"])
        return redirect(f"{BASE}/")
    resultado = eliminaciones.confirmar(request.user, lote)
    if isinstance(resultado, lotes.ErrorLote):
        if resultado.clave == "lote.vencido":
            messages.error(request, resultado.texto)
            return redirect(f"{BASE}/")
        return render(
            request,
            "resultados/admin/eliminacion_lote.html",
            _contexto_eliminacion(request, lote, resultado.texto),
        )
    return redirect(_url_eliminacion(resultado))


# --- [004] HU-09: eliminar un sorteo (contracts/rutas.md § 5, R-25) -------------------------


def _contexto_eliminar(request, concurso, error: str = "") -> dict:
    """[004] HU-09; [005] HU-03, T068 (ui/patrones.md § 3.5): ruta hasta el sorteo, "Volver" a su
    panel y la Confirmacion (datos con la revisión como insignia, aviso irreversible con lo que se
    elimina y el campo del número, [004] RN-24)."""
    datos_eliminacion = servicios.datos_eliminacion(concurso)
    revision = consultas.vista_revision(servicios.revision_de_sorteos([concurso.id])[concurso.id])
    volver = ruta_volver(request.GET.get("volver") or request.POST.get("volver"))
    panel = _url_panel(concurso.numero)
    jugadas = datos_eliminacion["jugadas"]
    return {
        "concurso": concurso,
        "datos": datos_eliminacion,
        "error": error,
        "volver": volver,
        "niveles": [
            ("adm.titulo", "/administracion/"),
            ("adm.opcion_sorteos", volver),
            (mensaje("rot.sorteo_numero", numero=concurso.numero), panel),
            (mensaje("eliminar.ruta", numero=concurso.numero), None),
        ],
        "confirmacion": confirmacion(
            titulo=mensaje("eliminar.titulo", numero=concurso.numero),
            datos=datos(
                ("rot.fecha_del_sorteo", fecha_ar(concurso.fecha_sorteo)),
                ("rot.estado", consultas.TEXTO_COMPLETITUD[consultas.completitud(concurso)]),
                (
                    "listado.col_revision",
                    render_to_string("ui/_insignia_revision.html", {"r": revision}),
                ),
            ),
            consecuencia=mensaje("eliminar.irreversible"),
            detalle=mensaje("eliminar.se_elimina"),
            lista=[
                mensaje("eliminar.versiones"),
                mensaje_cantidad("eliminar.jugadas", jugadas)
                if jugadas
                else mensaje("eliminar.sin_jugadas"),
            ],
            accion="eliminar.accion",
            cancelar=panel,
            accion_url=f"{BASE}/{concurso.numero}/eliminar/",
        ),
    }


@administrador_requerido
@sorteo_existente
@reanudable("sorteo.eliminar")
@require_http_methods(["GET", "POST"])
@con_idempotencia("sorteo.eliminar")
def eliminar(request, numero: int):
    """[004] AC-9.1 a AC-9.4, AC-9.7, AC-9.9, FR-038 a FR-040: confirmación (GET, no modifica
    nada) y eliminación (POST). Número que no coincide → 200 con el error junto al campo; en uso
    → 303 a la confirmación con ``eliminar.en_uso``; ya eliminado → 404 ``eliminar.no_existe``."""
    concurso = _concurso(numero)
    if request.method == "POST":
        resultado = servicios.eliminar_concurso(
            request.user, concurso, request.POST.get("numero_confirmado")
        )
        if isinstance(resultado, servicios.ResumenEliminacion):
            messages.success(request, mensaje("eliminar.hecho", numero=resultado.numero))
            return redirect(ruta_volver(request.POST.get("volver")))
        texto = resultado.mensajes[0]
        if texto == MENSAJES["eliminar.no_existe"]:
            raise SorteoInexistente
        if texto == MENSAJES["eliminar.en_uso"]:
            messages.error(request, texto)
            destino = f"{BASE}/{numero}/eliminar/"
            volver = request.POST.get("volver")
            if volver:
                from urllib.parse import urlencode

                destino += "?" + urlencode({"volver": ruta_volver(volver)})
            return redirect(destino)
        return render(
            request,
            "resultados/admin/eliminar.html",
            _contexto_eliminar(request, concurso, error=texto),
        )
    return render(request, "resultados/admin/eliminar.html", _contexto_eliminar(request, concurso))
