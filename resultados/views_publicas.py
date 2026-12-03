"""Consulta pública de resultados (US1, FR-001 a FR-005). Sin sesión."""

from datetime import datetime

from django.shortcuts import redirect, render

from dominio.extraccion.periodo import parsear_fecha
from dominio.mensajes import MENSAJES, mensaje, mensaje_cantidad
from dominio.periodos import error_de_fecha
from quini6.tablas import paginar
from quini6.templatetags.formato_ar import fecha_ar
from resultados import consultas
from resultados.models import Concurso

PAGINA_INEXISTENTE = MENSAJES["gral.pagina_inexistente"]


def inicio(request):
    return redirect("/resultados/")


ORDEN_PUBLICO = ("-fecha_sorteo", "-numero")  # más reciente primero


def _filas(concursos) -> list[dict]:
    """[005] AC-6.6: la completitud como insignia (ui/patrones.md § 4.5)."""
    return [
        {
            "concurso": c,
            "insignia": consultas.insignia_completitud(consultas.completitud(c)),
        }
        for c in concursos
    ]


def _listado(numero_pagina) -> tuple:
    """[005] HU-10, T141 (FR-026): "Todos los sorteos" en páginas de 20, más recientes primero;
    una página inválida → la primera y una mayor que la última → la última, sin redirigir."""
    pagina = paginar(Concurso.objects.order_by(*ORDEN_PUBLICO), numero_pagina, tamano=20)
    ids = [c.pk for c in pagina.elementos]
    de_la_pagina = Concurso.objects.filter(pk__in=ids).order_by(*ORDEN_PUBLICO)
    concursos = consultas.con_versiones(de_la_pagina)
    return pagina, _filas(concursos)


def resultados(request):
    ultimos, pendiente = consultas.ultimos_resultados()
    pagina, concursos = _listado(request.GET.get("pagina"))
    rango = mensaje_cantidad(
        "res.rango", pagina.total, desde=pagina.desde, hasta=pagina.hasta, total=pagina.total
    )
    return render(
        request,
        "resultados/index.html",
        {
            "ultimos": consultas.vista_publica_concurso(ultimos) if ultimos else None,
            "insignia_ultimos": consultas.insignia_completitud(consultas.completitud(ultimos))
            if ultimos
            else None,
            "href_ultimos": f"/resultados/{ultimos.numero}/" if ultimos else "",
            "pendiente": pendiente,
            "concursos": concursos,
            "pagina": pagina,
            "rango": rango,
        },
    )


def buscar(request):
    numero = (request.GET.get("numero") or "").strip()
    fecha_texto = (request.GET.get("fecha") or "").strip()
    contexto = {"numero": numero, "fecha": fecha_texto}
    if numero:
        if not numero.isdigit():
            contexto["error"] = MENSAJES["admin.numero_sorteo_invalido"]
        elif Concurso.objects.filter(numero=int(numero)).exists():
            return redirect(f"/resultados/{int(numero)}/")
        else:
            # [005] AC-7.2, T123: nombra lo buscado, sin vocabulario de filtro.
            contexto["sin_coincidencias"] = {
                "titulo": mensaje("busqueda.sin_sorteo", N=int(numero)),
                "explicacion": MENSAJES["busqueda.sin_sorteo_explicacion"],
            }
    elif fecha_texto:
        try:
            fecha = datetime.strptime(fecha_texto, "%d/%m/%Y").date()
        except ValueError:
            # [003] R-07: sin scripts el calendario del navegador envía AAAA-MM-DD.
            fecha = parsear_fecha(fecha_texto) if "-" in fecha_texto else None
        if fecha is None:
            contexto["error"] = MENSAJES["gral.fecha_invalida"]
            # [003] AC-4.5, FR-012: el mensaje concreto junto al campo.
            clave, valores = error_de_fecha(fecha_texto) or ("gral.fecha_invalida", {})
            contexto["error_fecha"] = mensaje(clave, **valores)
        else:
            concursos = consultas.con_versiones(
                Concurso.objects.filter(fecha_sorteo=fecha).order_by("-numero")
            )
            contexto["resultados"] = _filas(concursos)
            contexto["fecha_texto"] = fecha_ar(fecha)
            if not contexto["resultados"]:
                contexto["sin_coincidencias"] = {
                    "titulo": mensaje("busqueda.sin_fecha", fecha=fecha_ar(fecha)),
                    "explicacion": MENSAJES["busqueda.sin_fecha_explicacion"],
                }
    else:
        return redirect("/resultados/")
    return render(request, "resultados/busqueda.html", contexto)


def detalle(request, numero: int):
    concurso = consultas.cargar_concurso(numero)
    if concurso is None:
        return render(request, "404.html", {"mensaje": PAGINA_INEXISTENTE}, status=404)
    return render(
        request,
        "resultados/detalle.html",
        {
            "vista": consultas.vista_publica_concurso(concurso),
            "concurso": concurso,
            "admite_jugadas": consultas.admite_jugadas(concurso),
            # [005] AC-6.1, AC-6.6: la completitud junto al título, como insignia (§ 4.5); la fecha
            # como dato y "Registrar una jugada" como única acción principal.
            "insignia": consultas.insignia_completitud(consultas.completitud(concurso)),
            "datos": [
                {
                    "rotulo": mensaje("rot.fecha_del_sorteo"),
                    "valor": fecha_ar(concurso.fecha_sorteo),
                }
            ],
            "acciones": [
                {
                    "texto": mensaje("rot.registrar_jugada"),
                    "href": f"/mis-jugadas/nueva/?concurso={concurso.numero}",
                    "variante": "principal",
                }
            ]
            if consultas.admite_jugadas(concurso)
            else [],
        },
    )
