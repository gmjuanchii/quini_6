"""Vistas de la extracción histórica ([002] contracts/rutas.md).

Todas usan ``administrador_requerido`` en GET y POST, que agrega ``Cache-Control: no-store``
(NFR-004). Las vistas cargan datos, delegan en el dominio y en los servicios, y renderizan.
"""

import json

from django.contrib import messages
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils.cache import patch_vary_headers
from django.views.decorators.http import require_http_methods

from cuentas.decoradores import administrador_requerido
from dominio import periodos
from dominio.extraccion.etiqueta import EtiquetaEstado, desde_slug
from dominio.mensajes import MENSAJES, mensaje
from extracciones import consultas, forms, servicios
from extracciones.forms import PeriodoForm
from extracciones.models import Extraccion
from quini6 import tablas
from quini6.confirmacion import confirmacion, datos
from quini6.formulario_pendiente import con_pendiente, reanudable
from quini6.idempotencia import con_idempotencia
from quini6.templatetags.formato_ar import fecha_ar, fecha_hora_ar


class _RedireccionVerOtra(HttpResponseRedirect):
    status_code = 303


_INICIO = "/administracion/extracciones/"


def _url(extraccion) -> str:
    return f"/administracion/extracciones/{extraccion.pk}/"


def _acciones(extraccion) -> list[dict]:
    """[003] AC-2.1, AC-2.6: opciones del menú ⋮ de una fila ("Eliminar" solo si terminó).
    [005] AC-5.6: sin "Ver detalle": la fecha (primer dato) es el enlace al detalle; sin opciones,
    el ⋮ no se dibuja."""
    acciones = []
    if consultas.puede_descargar(extraccion):
        acciones.append(
            {
                "texto": mensaje("ext.boton_descargar"),
                "href": f"{_url(extraccion)}csv/",
                "icono": "download",
                "descarga": True,  # sin "Cargando…": no cambia de página
            }
        )
    if not extraccion.en_curso:
        acciones.append(
            {
                "texto": mensaje("ext.eliminar"),
                "href": f"{_url(extraccion)}eliminar/",
                "icono": "trash-2",
                "destructivo": True,
                "confirmar": True,
            }
        )
    return acciones


def _atajos() -> list[periodos.Atajo]:
    """[003] RN-04: "Año en curso" y "Año anterior" con la fecha de hoy en Buenos Aires."""
    return periodos.atajos(forms.hoy_buenos_aires(), "extraccion", None)


def _formulario_vacio(request) -> PeriodoForm:
    """[003] AC-4.4: ``?atajo=<clave>`` (sin scripts) precarga las dos fechas."""
    atajo = periodos.buscar(_atajos(), request.GET.get("atajo"))
    if atajo is None:
        return PeriodoForm()
    return PeriodoForm(initial={"inicio": atajo.desde, "fin": atajo.hasta})


#: [003] RN-05: nombres únicos de las columnas del listado ("Fecha" = inicio, [002] D-24).
_COLUMNAS = [
    ("fecha", "Fecha"),
    ("ejecutada_por", "Ejecutada por"),
    ("periodo", "Período"),
    ("estado", "Estado"),
]


def _contexto_pantalla(request, form, en_curso, error_inicio=None) -> dict:
    filtro = desde_slug(request.GET.get("estado"))  # [003] AC-1.4: inválido → sin filtro
    # [003] AC-9.1, AC-9.2, RN-07: orden y página en la dirección; se conservan entre sí.
    orden = tablas.orden_valido(
        request.GET.get("orden"), consultas.COLUMNAS_ORDEN, consultas.ORDEN_PREDETERMINADO
    )
    pagina = consultas.listado_extracciones(filtro, orden, request.GET.get("pagina"))
    _con_acciones(pagina.elementos)
    parametros = tablas.parametros_de(
        {"estado": filtro.slug if filtro else "", "orden": orden if orden != "-fecha" else ""}
    )
    return {
        "atajos": _atajos(),
        "form": form,
        "en_curso": en_curso,
        "avance": consultas.avance(en_curso) if en_curso else None,
        "extracciones": pagina.elementos,
        "pagina": pagina,
        "parametros": parametros,
        "encabezados": tablas.encabezados(
            parametros, _COLUMNAS, orden, ordenables=consultas.COLUMNAS_ORDEN
        ),
        "filtro": filtro,
        "orden": orden,
        "error_inicio": error_inicio,
        # [005] HU-05, AC-5.7, RN-03: Filtros con el grupo "Situación"; se aplica solo con
        # "Aplicar filtros" (nunca al cambiar el control, UX-FIL-04).
        "filtros": {
            "accion": "/administracion/extracciones/",
            "nombre": mensaje("ext.anteriores"),
            "aplicados": 1 if filtro else 0,
            "abierto": False,
            "ocultos": {k: v for k, v in parametros.items() if k == "orden"},
            "grupos": [
                {
                    "leyenda": mensaje("filtros.grupo_situacion"),
                    "campos": [
                        {
                            "nombre": "estado",
                            "etiqueta": mensaje("ext.filtro_estado"),
                            "tipo": "select",
                            "valor": filtro.slug if filtro else "",
                            "error": "",
                            "opciones": [(e.slug, mensaje(e.clave_texto)) for e in EtiquetaEstado],
                            "todos": mensaje("ext.filtro_todos"),
                        }
                    ],
                }
            ],
        },
        # [005] RN-04: el filtro aplicado se quita con un enlace (mismo cálculo que la API).
        "aplicados": [
            {"texto": f.texto, "quitar": f"/administracion/extracciones/{f.quitar}"}
            for f in consultas.filtros_aplicados_extracciones(filtro, parametros)
        ],
    }


@administrador_requerido
@reanudable("extraccion.iniciar")
@require_http_methods(["GET", "POST"])
@con_idempotencia("extraccion.iniciar")
def inicio(request):
    """Formulario o avance propio, y "Extracciones anteriores" (AC-1.1, AC-1.11, AC-1.14).

    [003] AC-3.1, FR-004: con ``HX-Request`` el inicio responde la pantalla actualizada (la fila
    nueva "En curso" y su avance) sin cambiar de página; sin scripts, 303 al detalle como en [002].
    [003] RN-03, AC-3.5: un período idéntico a otro en curso no se inicia.
    """
    en_curso = servicios.extraccion_en_curso(request.user)
    form = None
    error_inicio = None
    if request.method == "POST":
        if en_curso is not None and not _es_htmx(request):
            return _RedireccionVerOtra(_url(en_curso))  # AC-1.11: no se inicia otra
        form = PeriodoForm(request.POST)
        if en_curso is None and form.is_valid():
            resultado = servicios.iniciar_extraccion(request.user, form.periodo)
            if isinstance(resultado, servicios.ErrorInicio):
                error_inicio = resultado
            elif not _es_htmx(request):
                return _RedireccionVerOtra(_url(resultado))
            else:
                en_curso, form = resultado, None
        elif en_curso is not None:
            form = None
    elif en_curso is None and getattr(request, "reanudar", None):
        form = PeriodoForm(initial=con_pendiente(request, {}, PeriodoForm))  # [003] FR-032
    elif en_curso is None:
        form = _formulario_vacio(request)
    contexto = _contexto_pantalla(request, form, en_curso, error_inicio)
    if _es_htmx(request) and request.method == "POST":
        respuesta = render(request, "extracciones/_pantalla.html", contexto)
    else:
        respuesta = render(request, "extracciones/inicio.html", contexto)
    patch_vary_headers(respuesta, ["HX-Request"])
    return respuesta


def _aviso_final(avance: dict) -> str:
    return json.dumps({"aviso": avance["aviso_final"]}, ensure_ascii=False)


@administrador_requerido
@require_http_methods(["GET"])
def extraccion(request, id):
    """Detalle de una extracción. [003] R-10: con ``HX-Request`` responde solo el avance (o la fila
    del listado con ``?fila=1``) y, si terminó, el aviso final en la cabecera ``HX-Trigger``."""
    objeto = consultas.obtener_extraccion(id)
    if _es_htmx(request):
        avance = consultas.avance(objeto)
        if request.GET.get("fila"):
            objeto.etiqueta = avance["etiqueta"]
            _con_acciones([objeto])
            respuesta = render(request, "extracciones/_fila.html", {"e": objeto})
        else:
            respuesta = render(
                request, "extracciones/_avance.html", {"extraccion": objeto, "avance": avance}
            )
        if not avance["en_curso"]:
            respuesta["HX-Trigger"] = _aviso_final(avance)
        patch_vary_headers(respuesta, ["HX-Request"])
        return respuesta
    respuesta = render(request, "extracciones/extraccion.html", _contexto_detalle(objeto))
    patch_vary_headers(respuesta, ["HX-Request"])
    return respuesta


def _contexto_sorteo(datos: dict) -> dict:
    """[005] T110, AC-6.5 (ui/patrones.md § 3.2): el estado junto al título, la fecha como dato
    (con el formato y el estado explícito del Dato de [002]) y las marcas del sorteo."""
    from django.template.loader import render_to_string

    from quini6.templatetags.ui import insignia

    fecha = render_to_string("extracciones/_dato.html", {"d": datos["fecha"]}).strip()
    datos["insignia"] = insignia(datos["estado_texto"], datos["clase_estado"])
    datos["datos_encabezado"] = [{"rotulo": MENSAJES["ext.col_fecha"], "valor": fecha}]
    datos["marcas"] = [
        insignia(MENSAJES[clave], clase)
        for clave, clase, activa in (
            ("sorteo.combina", "estado--info", datos["combina_fuentes"]),
            ("dato.sin_corroborar", "estado--warning", datos["sin_corroborar"]),
            ("sorteo.reglas_no_verificadas", "estado--warning", datos["reglas_no_verificadas"]),
        )
        if activa
    ]
    return datos


def _contexto_detalle(objeto) -> dict:
    """[005] T109, AC-6.4, AC-6.8 (ui/patrones.md § 3.2): la etiqueta junto al título, el aviso con
    su misma severidad ("Sin sorteos" es informativo), el resumen como lista de datos y "Descargar
    CSV" como acción de la página."""
    datos = consultas.datos_pagina(objeto)
    etiqueta = datos["etiqueta"]
    datos["insignia"] = {"etiqueta": etiqueta}
    datos["variante_aviso"] = "info" if etiqueta.variante == "neutral" else etiqueta.variante
    datos["acciones"] = (
        [
            {
                "texto": MENSAJES["ext.boton_descargar"],
                "href": f"/administracion/extracciones/{objeto.pk}/csv/",
                "variante": "principal",
                "descarga": True,  # sin "Cargando…": no cambia de página
            }
        ]
        if datos["puede_descargar"]
        else []
    )
    resumen = datos["resumen"]
    if resumen:
        datos["huecos_texto"] = ", ".join(str(h) for h in resumen["huecos"])
        datos["datos_resumen"] = [
            {
                "rotulo": MENSAJES["rot.periodo_consultado"],
                "valor": mensaje(
                    "rot.periodo_rango", desde=fecha_ar(objeto.desde), hasta=fecha_ar(objeto.hasta)
                ),
            },
            {"rotulo": MENSAJES["rot.sorteos_identificados"], "valor": resumen["identificados"]},
            {"rotulo": MENSAJES["rot.recuperados"], "valor": resumen["recuperados"]},
            {"rotulo": MENSAJES["rot.recuperados_parcialmente"], "valor": resumen["parciales"]},
            {"rotulo": MENSAJES["sorteo.inconsistencias"], "valor": resumen["inconsistencias"]},
            {"rotulo": MENSAJES["rot.no_recuperados"], "valor": resumen["no_recuperados"]},
        ]
    return datos


@administrador_requerido
@require_http_methods(["GET"])
def sorteo(request, id, numero):
    datos = consultas.detalle_sorteo(consultas.obtener_extraccion(id), numero)
    return render(request, "extracciones/sorteo.html", _contexto_sorteo(datos))


def _con_acciones(extracciones):
    for extraccion in extracciones:
        extraccion.acciones = _acciones(extraccion)
        extraccion.nombre_acciones = mensaje(
            "ext.acciones", fecha_hora=fecha_hora_ar(extraccion.iniciada_en)
        )
    return extracciones


def _es_htmx(request) -> bool:
    return request.headers.get("HX-Request") == "true"


@administrador_requerido
@require_http_methods(["GET", "POST"])
@con_idempotencia("extraccion.eliminar")
def eliminar(request, id):
    """Confirmación (GET) y eliminación (POST) de una extracción terminada.

    [002] AC-1.18, AC-1.19. [003] AC-2.3 a AC-2.5: con ``HX-Request`` responde solo el contenido
    del diálogo; sin scripts, la página aparte. Si ya no existe, avisa y vuelve al listado.
    """
    extraccion = Extraccion.objects.select_related("creada_por").filter(pk=id).first()
    if extraccion is None:
        messages.error(request, mensaje("ext.no_existe"))
        return _RedireccionVerOtra(_INICIO)
    if extraccion.en_curso:
        messages.error(request, servicios.NO_ELIMINABLE_EN_CURSO)
        return _RedireccionVerOtra(_INICIO)
    if request.method == "POST":
        momento = fecha_hora_ar(extraccion.iniciada_en)
        error = servicios.eliminar_extraccion(extraccion)
        if error is not None:
            messages.error(request, error)
        else:
            messages.success(request, mensaje("ext.eliminada", fecha_hora=momento))
        return _RedireccionVerOtra(_INICIO)
    plantilla = (
        "extracciones/_eliminar_contenido.html"
        if _es_htmx(request)
        else ("extracciones/eliminar.html")
    )
    respuesta = render(request, plantilla, _confirmar_eliminacion(extraccion))
    patch_vary_headers(respuesta, ["HX-Request"])
    return respuesta


def _confirmar_eliminacion(extraccion) -> dict:
    """[005] HU-03, T066 (ui/patrones.md § 3.5): ruta hasta el detalle de la extracción, "Volver" a
    él y la Confirmacion; con scripts, el diálogo recibe solo la Confirmacion (AC-3.5)."""
    momento = fecha_hora_ar(extraccion.iniciada_en)
    detalle = _url(extraccion)
    desde, hasta = fecha_ar(extraccion.desde), fecha_ar(extraccion.hasta)
    return {
        "extraccion": extraccion,
        "niveles": [
            ("adm.titulo", "/administracion/"),
            ("ext.titulo", _INICIO),
            (mensaje("ext.titulo_detalle", fecha_hora=momento), detalle),
            ("ext.eliminar_titulo", None),
        ],
        "confirmacion": confirmacion(
            titulo=mensaje("ext.eliminar_pregunta", fecha_hora=momento),
            datos=datos(
                ("rot.ejecutada_por", extraccion.creada_por.email, True),
                ("rot.periodo_consultado", mensaje("rot.periodo_rango", desde=desde, hasta=hasta)),
            ),
            consecuencia=mensaje("ext.eliminar_confirmar", desde=desde, hasta=hasta),
            detalle=mensaje("ext.eliminar_consecuencias"),
            accion="ext.eliminar",
            cancelar=detalle,
            accion_url=f"{detalle}eliminar/",
        ),
    }


@administrador_requerido
@require_http_methods(["GET"])
def descargar_csv(request, id):
    """AC-5.1, AC-5.10: siempre el mismo archivo guardado, en UTF-8 sin BOM."""
    nombre, contenido = consultas.archivo(consultas.obtener_extraccion(id))
    respuesta = HttpResponse(contenido.encode("utf-8"), content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = f'attachment; filename="{nombre}"'
    return respuesta
