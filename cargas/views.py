"""[004] contracts/rutas.md § 1: vistas de la carga de archivos (T046, T112, T113).

Todas con ``administrador_requerido`` (sesión y permiso en cada GET y POST, ``no-store``). Las
vistas cargan datos, delegan en ``cargas.servicios`` (que usa ``dominio.carga``) y renderizan; los
POST exitosos responden 303.
"""

from __future__ import annotations

from urllib.parse import quote

from django.contrib import messages
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils.cache import patch_vary_headers
from django.views.decorators.http import require_http_methods

from cargas import consultas, servicios
from cargas.forms import SubirArchivosForm
from cargas.models import ArchivoCargado, Carga
from cuentas.decoradores import administrador_requerido
from dominio.carga.limites import MAX_ARCHIVOS, MAX_BYTES_ARCHIVO, MAX_BYTES_LOTE
from dominio.mensajes import mensaje
from quini6.formulario_pendiente import reanudable
from quini6.idempotencia import con_idempotencia
from quini6.templatetags.formato_ar import fecha_hora_ar

INICIO = "/administracion/cargas/"


class _RedireccionVerOtra(HttpResponseRedirect):
    status_code = 303


def url_carga(carga: Carga) -> str:
    return f"{INICIO}{carga.pk}/"


def titulo_carga(carga: Carga) -> str:
    return mensaje("carga.titulo_carga", fecha_hora=fecha_hora_ar(carga.creada_en))


def _sesion(request) -> str:
    if not request.session.session_key:
        request.session.save()
    return servicios.resumen_sesion(request.session.session_key)


def limites() -> dict:
    return {
        "archivos": MAX_ARCHIVOS,
        "bytes_archivo": MAX_BYTES_ARCHIVO,
        "bytes_lote": MAX_BYTES_LOTE,
    }


def _pantalla_inicio(request, form, status: int = 200):
    contexto = {
        "form": form,
        "cargas": consultas.listar_cargas(request.GET.get("pagina")),
        "limites": limites(),
    }
    return render(request, "cargas/inicio.html", contexto, status=status)


@administrador_requerido
@reanudable("carga.subir")
@require_http_methods(["GET", "POST"])
@con_idempotencia("carga.subir")
def inicio(request):
    """ "Cargar sorteo": subida de archivos (FR-006), "Cargar a mano" (AC-1.12) y las cargas
    anteriores (AC-5.4). POST → revisión previa En revisión y 303 a su página (FR-007); con un
    límite excedido, 200 con el error junto al campo sin guardar nada (AC-1.11). Sin sesión, el
    formulario pendiente vuelve a esta pantalla sin los archivos (los archivos nunca viajan en el
    token, contracts/rutas.md § 1)."""
    if request.method == "POST":
        form = SubirArchivosForm(request.POST, request.FILES)
        if form.is_valid():
            resultado = servicios.subir(
                request.user, _sesion(request), form.cleaned_data["archivos"]
            )
            if isinstance(resultado, Carga):
                return _RedireccionVerOtra(url_carga(resultado))
            form.add_error("archivos", resultado.texto)
        return _pantalla_inicio(request, form)
    servicios.descartar_vencidas()
    return _pantalla_inicio(request, SubirArchivosForm())


@administrador_requerido
def lote_excedido(request):
    """[004] R-13: la respuesta del middleware ``quini6.limite_cuerpo`` a un lote que supera el
    máximo, **sin** leer el cuerpo ni ``@reanudable`` (sin sesión no se firma el POST)."""
    form = SubirArchivosForm()
    form.errors["archivos"] = form.error_class([mensaje("carga.lote_excedido")])
    return _pantalla_inicio(request, form)


def _carga_visible(request, id: int) -> Carga:
    carga = consultas.carga_de_sesion(id, _sesion(request))
    if carga is None:
        raise Http404
    return carga


@administrador_requerido
@require_http_methods(["GET"])
def carga(request, id):
    """[004] FR-007, FR-017, AC-1.2, AC-1.3: revisión previa (En revisión), avance por archivo
    (En curso; con ``HX-Request``, solo el fragmento sondeable) o resumen final (Terminada).
    ``?archivo={orden}&pagina={n}`` pagina los errores de un archivo. Una revisión vencida o de
    otra sesión → 404 (R-06)."""
    objeto = _carga_visible(request, id)
    datos = consultas.detalle_carga(objeto, request.GET.get("archivo"), request.GET.get("pagina"))
    datos["titulo"] = titulo_carga(objeto)
    datos["parametros"] = request.GET
    plantilla = (
        "cargas/_avance.html"
        if request.headers.get("HX-Request") == "true"
        else "cargas/carga.html"
    )
    respuesta = render(request, plantilla, datos)
    patch_vary_headers(respuesta, ["HX-Request"])
    return respuesta


def _vencida(request):
    messages.error(request, mensaje("carga.revision_vencida"))
    return _RedireccionVerOtra(INICIO)


@administrador_requerido
@reanudable("carga.confirmar")
@require_http_methods(["GET", "POST"])
@con_idempotencia("carga.confirmar")
def confirmar(request, id):
    """[004] FR-009, FR-014, AC-1.10: confirma (idempotente) → 303 a la carga. Una revisión
    vencida o que ya no corresponde a esta sesión → 303 a "Cargar sorteo" con
    ``carga.revision_vencida``. Un GET (al reanudar tras ingresar) no confirma nada."""
    objeto = consultas.carga_de_sesion(id, _sesion(request))
    if objeto is None:
        return _vencida(request)
    if request.method == "GET":
        return _RedireccionVerOtra(url_carga(objeto))
    resultado = servicios.confirmar(request.user, objeto)
    if isinstance(resultado, servicios.ErrorCarga):
        return _vencida(request)
    return _RedireccionVerOtra(url_carga(resultado))


def _nombre_ascii(nombre: str) -> str:
    seguro = "".join(c if c.isascii() and (c.isalnum() or c in "._- ") else "_" for c in nombre)
    return seguro.strip() or "archivo.csv"


@administrador_requerido
@require_http_methods(["GET"])
def descargar(request, id, orden):
    """[004] FR-015, AC-5.4, NFR-005, R-14: el archivo byte a byte como se subió, como CSV
    adjunto (nunca como página); solo de cargas confirmadas."""
    archivo = (
        ArchivoCargado.objects.select_related("carga")
        .filter(carga_id=id, orden=orden)
        .exclude(carga__estado=Carga.Estado.EN_REVISION)
        .first()
    )
    if archivo is None:
        raise Http404
    respuesta = HttpResponse(bytes(archivo.contenido), content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = (
        f'attachment; filename="{_nombre_ascii(archivo.nombre)}"; '
        f"filename*=UTF-8''{quote(archivo.nombre, safe='')}"
    )
    respuesta["X-Content-Type-Options"] = "nosniff"
    return respuesta
