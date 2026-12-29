"""Jugadas personales (US4) y su comparación con los resultados oficiales (US5).

Toda consulta se filtra por la cuenta en sesión: una jugada ajena responde igual que una
inexistente (RN-36, AC-4.12).
"""

from django.contrib import messages
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from cuentas.decoradores import sesion_requerida
from dominio.comparacion import (
    EstadoResumido,
    ResultadoPremio,
    cambio_por_correccion,
    comparar_jugada,
    resumir_jugada,
)
from dominio.mensajes import MENSAJES, mensaje, mensaje_cantidad
from dominio.tipos import ORDEN_MODALIDADES
from jugadas import servicios
from jugadas.forms import JugadaForm
from jugadas.models import Jugada
from quini6.confirmacion import confirmacion, datos
from quini6.formulario_pendiente import con_pendiente, reanudable
from quini6.idempotencia import con_idempotencia
from quini6.templatetags.formato_ar import dos_digitos, fecha_ar
from resultados import consultas
from resultados.models import VersionPremios

NO_EXISTE = "La jugada no existe o no está disponible"


def _prefetch_jugadas(qs):
    return qs.select_related("concurso").prefetch_related(
        "concurso__modalidades__versiones_numeros",
        Prefetch(
            "concurso__modalidades__versiones_premios",
            queryset=VersionPremios.objects.prefetch_related("categorias"),
        ),
    )


def _jugada_propia(request, id_: int):
    jugada = _prefetch_jugadas(Jugada.objects.filter(pk=id_, usuario=request.user)).first()
    if jugada is None:
        return None, render(request, "jugadas/no_existe.html", {"mensaje": NO_EXISTE}, status=404)
    return jugada, None


def _modalidades(jugada) -> list[str]:
    """RN-05: las elegidas que su concurso tiene como aplicables."""
    return [
        mc.modalidad_enum.nombre
        for mc in consultas._modalidades(jugada.concurso)
        if mc.modalidad_enum in jugada.modalidades_elegidas
    ]


CLASE_RESUMEN = {
    # [005] RN-05, ui/patrones.md § 4.5: "Premio pendiente de determinación" en gris.
    EstadoResumido.CON_PREMIO: "estado--success",
    EstadoResumido.CON_PREMIO_IMPORTE_PENDIENTE: "estado--success",
    EstadoResumido.PENDIENTE_DETERMINACION: "estado--determinacion",  # gris con loader-circle
    EstadoResumido.RESULTADO_PENDIENTE: "estado--neutral",
    EstadoResumido.SIN_PREMIO: "estado--neutral",
}


# [005] RN-05, T108 (ui/patrones.md § 4.5, "Resultado de una jugada"): la insignia del resultado de
# cada modalidad en la comparación.
CLASE_RESULTADO = {
    ResultadoPremio.CON_PREMIO: "estado--success",
    ResultadoPremio.SIN_PREMIO: "estado--neutral",
    ResultadoPremio.PENDIENTE_DETERMINACION: "estado--determinacion",
}


def _comparacion(jugada, cache: dict | None = None):
    """Compara la jugada con los datos publicados vigentes de su concurso (RN-32).

    ``cache`` evita recalcular ``DatosConcurso`` para cada jugada del mismo concurso (NFR-004).
    """
    if cache is not None and jugada.concurso_id in cache:
        datos = cache[jugada.concurso_id]
    else:
        datos = consultas.datos_concurso(jugada.concurso)
        if cache is not None:
            cache[jugada.concurso_id] = datos
    return comparar_jugada(jugada.numeros, datos, jugada.modalidades_elegidas)


def _resumen(resultados) -> dict:
    estado = resumir_jugada(resultados)
    return {"texto": estado.texto, "clase": CLASE_RESUMEN[estado]}


@sesion_requerida
def lista(request):
    jugadas = _prefetch_jugadas(
        Jugada.objects.filter(usuario=request.user).order_by(
            "-concurso__fecha_sorteo", "-creada_en"
        )
    )
    cache: dict = {}
    filas = [
        {
            "jugada": j,
            "modalidades_texto": ", ".join(_modalidades(j)),
            "estado": _resumen(_comparacion(j, cache)),
        }
        for j in jugadas
    ]
    total = len(filas)
    # [005] T108, ui/patrones.md § 3.1 (variante sin filtros): total y "Registrar una jugada" como
    # único principal del encabezado.
    return render(
        request,
        "jugadas/lista.html",
        {
            "filas": filas,
            "rango": mensaje_cantidad("jugada.rango", total, desde=1, hasta=total, total=total),
            "acciones": [
                {
                    "texto": MENSAJES["rot.registrar_jugada"],
                    "href": "/mis-jugadas/nueva/",
                    "variante": "principal",
                    "icono": "plus",
                }
            ],
        },
    )


def _render_formulario(request, form, jugada=None, duplicado=False, error_concurso=None):
    return render(
        request,
        "jugadas/formulario.html",
        {
            "form": form,
            "jugada": jugada,
            "duplicado": duplicado,
            "error_concurso": error_concurso,
        },
    )


def _guardar(request, form, jugada=None):
    """Devuelve una respuesta si terminó (éxito o jugada fija) o ``None`` para re-renderizar."""
    datos = form.cleaned_data
    if jugada is None:
        resultado = servicios.registrar_jugada(
            request.user,
            datos["concurso"],
            datos["numeros_validos"],
            datos["modalidades"],
            datos["confirmar_duplicado"],
        )
    else:
        resultado = servicios.editar_jugada(
            jugada,
            datos["concurso"],
            datos["numeros_validos"],
            datos["modalidades"],
            datos["confirmar_duplicado"],
        )
    if isinstance(resultado, servicios.ErrorJugada):
        if resultado.codigo == "REQUIERE_CONFIRMACION":
            return "duplicado"
        if resultado.codigo == "FIJA":
            messages.error(request, resultado.mensaje)
            return redirect(f"/mis-jugadas/{jugada.pk}/")
        form.add_error("concurso", resultado.mensaje)
        return None
    if jugada is None:
        messages.success(request, MENSAJES["jugada.registrada"])
        return redirect("/mis-jugadas/")
    messages.success(request, MENSAJES["jugada.actualizada"])
    return redirect("/mis-jugadas/")


@sesion_requerida
@reanudable("jugada.registrar")
@require_http_methods(["GET", "POST"])
@con_idempotencia("jugada.registrar")  # [003] FR-031
def nueva(request):
    error_concurso = None
    inicial = {}
    if request.method == "GET" and request.GET.get("concurso"):
        resultado = servicios.resolver_concurso(request.GET["concurso"])
        if isinstance(resultado, servicios.ErrorJugada):
            error_concurso = resultado.mensaje
        else:
            inicial["concurso"] = str(resultado.numero)
    inicial = con_pendiente(request, inicial, JugadaForm)  # [003] FR-032
    form = JugadaForm(request.POST or None, initial=inicial)
    if request.method == "POST" and form.is_valid():
        respuesta = _guardar(request, form)
        if respuesta == "duplicado":
            return _render_formulario(request, form, duplicado=True)
        if respuesta is not None:
            return respuesta
    return _render_formulario(request, form, error_concurso=error_concurso)


@sesion_requerida
def detalle(request, id: int):
    jugada, error = _jugada_propia(request, id)
    if error:
        return error
    resultados = _comparacion(jugada)
    actualizaciones = cambio_por_correccion(
        jugada.numeros,
        consultas.historial_versiones(jugada.concurso),
        jugada.modalidades_elegidas,
    )
    from quini6.templatetags.ui import insignia

    modificable = servicios.es_modificable(jugada)
    resumen = _resumen(resultados)
    numero = jugada.concurso.numero
    # [005] T108, AC-6.1, AC-6.7 (ui/patrones.md § 3.2 y § 4.5).
    return render(
        request,
        "jugadas/detalle.html",
        {
            "jugada": jugada,
            "modificable": modificable,
            "fija": servicios.FIJA,
            "insignia": insignia(resumen["texto"], resumen["clase"]),
            "datos": [
                {
                    "rotulo": MENSAJES["rot.sorteo"],
                    "valor": mensaje("rot.numero_sorteo", numero=numero),
                    "href": f"/resultados/{numero}/",
                },
                {
                    "rotulo": MENSAJES["rot.fecha_del_sorteo"],
                    "valor": fecha_ar(jugada.concurso.fecha_sorteo),
                },
                {
                    "rotulo": MENSAJES["rot.participa_en_rotulo"],
                    "valor": ", ".join(_modalidades(jugada)),
                },
            ],
            "acciones": [
                {"texto": MENSAJES["rot.editar"], "href": f"/mis-jugadas/{jugada.pk}/editar/"},
                {
                    "texto": MENSAJES["ext.eliminar"],
                    "href": f"/mis-jugadas/{jugada.pk}/eliminar/",
                    "icono": "trash-2",
                },
            ]
            if modificable
            else [],
            "comparacion": [
                {
                    "r": r,
                    "actualizado": actualizaciones.get(r.modalidad),
                    "oficiales": ", ".join(map(dos_digitos, sorted(r.numeros_oficiales or []))),
                    "clase_resultado": CLASE_RESULTADO.get(r.resultado_premio, ""),
                }
                for r in resultados
            ],
        },
    )


@sesion_requerida
@reanudable("jugada.editar")
@require_http_methods(["GET", "POST"])
def editar(request, id: int):
    jugada, error = _jugada_propia(request, id)
    if error:
        return error
    if not servicios.es_modificable(jugada):
        messages.error(request, servicios.FIJA)
        return redirect(f"/mis-jugadas/{jugada.pk}/")
    inicial = {
        "concurso": str(jugada.concurso.numero),
        "numeros": [f"{n:02d}" for n in jugada.numeros_ordenados],
        "modalidades": [m.slug for m in ORDEN_MODALIDADES if m in jugada.modalidades_elegidas],
    }
    inicial = con_pendiente(request, inicial, JugadaForm)  # [003] FR-032
    form = JugadaForm(request.POST or None, initial=inicial, concurso_actual=jugada.concurso)
    if request.method == "POST" and form.is_valid():
        respuesta = _guardar(request, form, jugada)
        if respuesta == "duplicado":
            return _render_formulario(request, form, jugada=jugada, duplicado=True)
        if respuesta is not None:
            return respuesta
    return _render_formulario(request, form, jugada=jugada)


@sesion_requerida
@require_http_methods(["GET", "POST"])
@con_idempotencia("jugada.eliminar")  # [003] FR-031
def eliminar(request, id: int):
    jugada, error = _jugada_propia(request, id)
    if error:
        return error
    if not servicios.es_modificable(jugada):
        messages.error(request, servicios.FIJA)
        return redirect(f"/mis-jugadas/{jugada.pk}/")
    if request.method == "POST":
        resultado = servicios.eliminar_jugada(jugada)
        if resultado is not None:
            messages.error(request, resultado.mensaje)
            return redirect(f"/mis-jugadas/{jugada.pk}/")
        messages.success(request, MENSAJES["jugada.eliminada"])
        return redirect("/mis-jugadas/")
    return render(request, "jugadas/eliminar.html", _confirmar_eliminacion(jugada))


def _confirmar_eliminacion(jugada) -> dict:
    """[005] HU-03, T070: "Volver" a la jugada y la Confirmacion (ui/patrones.md § 3.5)."""
    numero = jugada.concurso.numero
    detalle = f"/mis-jugadas/{jugada.pk}/"
    return {
        "jugada": jugada,
        "niveles": [
            (mensaje("rot.jugada_del_sorteo", numero=numero), detalle),
            ("rot.eliminar_jugada", None),
        ],
        "confirmacion": confirmacion(
            titulo=mensaje("jugada.eliminar_titulo", N=numero),
            datos=datos(
                ("rot.fecha_del_sorteo", fecha_ar(jugada.concurso.fecha_sorteo)),
                ("rot.numeros_jugada", " ".join(dos_digitos(n) for n in jugada.numeros_ordenados)),
            ),
            consecuencia=mensaje("jugada.confirmar_eliminacion"),
            accion="ext.eliminar",
            cancelar=detalle,
        ),
    }
