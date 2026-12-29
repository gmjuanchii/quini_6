"""Consulta pública de resultados (US1, FR-001 a FR-005). Sin sesión."""

from urllib.parse import urlencode

from django.shortcuts import redirect, render
from django.utils.cache import patch_vary_headers

from dominio.extraccion.periodo import parsear_fecha
from dominio.mensajes import MENSAJES, mensaje
from dominio.numeros import formatear
from dominio.periodos import error_de_fecha
from quini6.navegacion import volver_a_simulacion
from quini6.tablas import paginar
from quini6.tema import COLOR_TEMA_RESULTADOS
from quini6.templatetags.formato_ar import fecha_ar
from resultados import consultas
from resultados.models import Concurso

PAGINA_INEXISTENTE = MENSAJES["gral.pagina_inexistente"]


def inicio(request):
    return redirect("/resultados/")


ORDEN_PUBLICO = ("-fecha_sorteo", "-numero")  # más reciente primero


def _estado(concurso) -> dict | None:
    """La completitud como insignia, solo si falta publicar algo: "Completo" no se muestra."""
    codigo = consultas.completitud(concurso)
    return None if codigo == "COMPLETO" else consultas.insignia_completitud(codigo)


def _coincidencias(busqueda: str) -> list[int]:
    """Sorteos cuyo número o fecha (``dd/mm/aaaa``) empieza con lo buscado."""
    fecha = parsear_fecha(busqueda) if "-" in busqueda else None
    texto = fecha_ar(fecha) if fecha else busqueda
    return [
        pk
        for pk, numero, dia in Concurso.objects.values_list("pk", "numero", "fecha_sorteo")
        if str(numero).startswith(texto) or fecha_ar(dia).startswith(texto)
    ]


def _sin_coincidencias(busqueda: str) -> dict:
    """[005] AC-7.2: nombra lo buscado."""
    if busqueda.isdecimal():
        return {
            "titulo": mensaje("busqueda.sin_sorteo", N=int(busqueda)),
            "explicacion": MENSAJES["busqueda.sin_sorteo_explicacion"],
        }
    if error := error_de_fecha(busqueda):
        clave, valores = error
        return {"titulo": mensaje(clave, **valores), "explicacion": ""}
    return {
        "titulo": mensaje("busqueda.sin_fecha", fecha=fecha_ar(parsear_fecha(busqueda))),
        "explicacion": MENSAJES["busqueda.sin_fecha_explicacion"],
    }


def _anteriores(request, aparte: list[Concurso]) -> dict:
    """Los sorteos que no se muestran aparte o, con una búsqueda, todos los que coinciden."""
    busqueda = (request.GET.get("buscar") or "").strip()[:20]
    if busqueda:
        concursos = Concurso.objects.filter(pk__in=_coincidencias(busqueda))
    else:
        concursos = Concurso.objects.exclude(pk__in=[c.pk for c in aparte])
    pagina = paginar(concursos.order_by(*ORDEN_PUBLICO), request.GET.get("pagina"), tamano=8)
    de_la_pagina = Concurso.objects.filter(pk__in=[c.pk for c in pagina.elementos])
    return {
        "busqueda": busqueda,
        "pagina": pagina,
        "anteriores": [
            {"vista": consultas.vista_publica_concurso(c), "estado": _estado(c)}
            for c in consultas.con_versiones(de_la_pagina.order_by(*ORDEN_PUBLICO))
        ],
        "sin_coincidencias": _sin_coincidencias(busqueda)
        if busqueda and not pagina.total
        else None,
    }


def resultados(request):
    """El último sorteo publicado y, aparte, los anteriores con su búsqueda. Con ``HX-Request``
    responde solo la lista de anteriores."""
    ultimos, pendiente = consultas.ultimos_resultados()
    contexto = _anteriores(request, [c for c in (ultimos, pendiente) if c])
    if request.headers.get("HX-Request") == "true":
        respuesta = render(request, "resultados/_anteriores.html", contexto | {"fragmento": True})
    else:
        contexto |= {
            "ultimos": consultas.vista_publica_concurso(ultimos) if ultimos else None,
            "estado_ultimos": _estado(ultimos) if ultimos else None,
            "pendiente": pendiente,
            "color_tema": COLOR_TEMA_RESULTADOS,
        }
        respuesta = render(request, "resultados/index.html", contexto)
    patch_vary_headers(respuesta, ["HX-Request"])
    return respuesta


def buscar(request):
    """Dirección anterior de la búsqueda: un número existente abre su sorteo y lo demás se busca en
    "Sorteos anteriores"."""
    numero = (request.GET.get("numero") or "").strip()[:20]
    if numero.isdecimal() and Concurso.objects.filter(numero=int(numero)).exists():
        return redirect(f"/resultados/{int(numero)}/")
    busqueda = numero or (request.GET.get("fecha") or "").strip()
    if not busqueda:
        return redirect("/resultados/")
    return redirect(f"/resultados/?{urlencode({'buscar': busqueda})}#todos-los-sorteos")


def detalle(request, numero: int):
    """Con ``?volver=`` de la Simulación (16/12/2026, ``volver_a_simulacion``): "Mis 6 números"
    con la combinación simulada, sus números pintados en cada modalidad y "← Simulación" de vuelta
    a la consulta (``#premios``); sin él, o si no es una consulta válida, "← Resultados"."""
    concurso = consultas.cargar_concurso(numero)
    if concurso is None:
        return render(request, "404.html", {"mensaje": PAGINA_INEXISTENTE}, status=404)
    simulacion = volver_a_simulacion(request.GET.get("volver"))
    return render(
        request,
        "resultados/detalle.html",
        {
            "vista": consultas.vista_publica_concurso(concurso),
            "concurso": concurso,
            "estado": _estado(concurso),
            "admite_jugadas": consultas.admite_jugadas_nuevas(concurso),
            "color_tema": COLOR_TEMA_RESULTADOS,
            "simulados": [formatear(n) for n in simulacion[1]] if simulacion else None,
            "volver_href": f"{simulacion[0]}#premios" if simulacion else "/resultados/",
            "volver_texto": mensaje("nav.volver_simulacion" if simulacion else "nav.resultados"),
        },
    )
