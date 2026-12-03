"""[004] HU-04: "Administrar permisos" (contracts/rutas.md § 1, T101).

Nivel Admin en cada GET y POST (``administrador_requerido`` con ``no-store``); el permiso se lee de
la base en cada pedido, así una cuenta a la que se le quita deja de acceder en su siguiente consulta
(FR-023). Los cambios pasan por ``cuentas.servicios`` (RN-18, RN-19); los POST exitosos responden
303 con su aviso.
"""

from django.contrib import messages
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import render
from django.utils.cache import patch_vary_headers
from django.views.decorators.http import require_http_methods

from cuentas import consultas, servicios
from cuentas.decoradores import administrador_requerido
from cuentas.forms import OtorgarPermisoForm
from cuentas.models import Usuario
from dominio.mensajes import mensaje
from quini6.confirmacion import confirmacion, datos
from quini6.formulario_pendiente import con_pendiente, reanudable
from quini6.idempotencia import con_idempotencia

INICIO = "/administracion/permisos/"


class _RedireccionVerOtra(HttpResponseRedirect):
    status_code = 303


def _confirmar_quita(cuenta: Usuario) -> dict:
    """[005] HU-03, T067 (ui/patrones.md § 3.5, UX-NAV-04): ruta, "Volver" a "Administrar permisos"
    y la Confirmacion; la quita se puede deshacer otorgando de nuevo el permiso: aviso ``info``."""
    return {
        "cuenta": cuenta,
        "niveles": [
            ("adm.titulo", "/administracion/"),
            ("permisos.titulo", INICIO),
            ("permisos.quitar", None),
        ],
        "confirmacion": confirmacion(
            titulo=mensaje("permisos.confirmar_quitar", correo=cuenta.email),
            datos=datos(("permisos.col_cuenta", cuenta.email, True)),
            consecuencia=mensaje("permisos.confirmar_quitar_ayuda"),
            severidad="info",
            accion="permisos.quitar",
            trabajando="form.trabajando_quitar",
            cancelar=INICIO,
            accion_url=f"{INICIO}{cuenta.pk}/quitar/",
        ),
    }


def _opciones(cuenta: Usuario) -> list[dict]:
    return [
        {
            "texto": mensaje("permisos.quitar"),
            "href": f"{INICIO}{cuenta.pk}/quitar/",
            "icono": "x",
            "destructivo": True,
            "confirmar": True,
        }
    ]


def _pantalla(request, form, status: int = 200):
    administradores = consultas.administradores()
    for cuenta in administradores:
        cuenta.es_actual = cuenta.pk == request.user.pk
        cuenta.opciones = _opciones(cuenta)
        cuenta.nombre_acciones = f"{mensaje('rot.acciones')}: {cuenta.email}"
    contexto = {
        "form": form,
        "administradores": administradores,
        "historial": consultas.historial_permisos(request.GET.get("pagina")),
    }
    return render(request, "cuentas/permisos.html", contexto, status=status)


@administrador_requerido
@reanudable("permisos.otorgar")
@require_http_methods(["GET", "POST"])
@con_idempotencia("permisos.otorgar")
def permisos(request):
    """[004] AC-4.1 a AC-4.3, AC-4.7: administradores, "Otorgar permiso" e historial."""
    if request.method == "POST":
        form = OtorgarPermisoForm(request.POST)
        if form.is_valid():
            resultado = servicios.otorgar_permiso(request.user, form.cleaned_data["correo"])
            if isinstance(resultado, servicios.ErrorPermiso):
                form.add_error("correo", mensaje(resultado.clave))
            else:
                messages.success(request, mensaje("permisos.otorgado", correo=resultado.email))
                return _RedireccionVerOtra(INICIO)
        return _pantalla(request, form)
    form = OtorgarPermisoForm(initial=con_pendiente(request, {}, OtorgarPermisoForm))
    return _pantalla(request, form)


def _administradora(id: int) -> Usuario:
    cuenta = Usuario.objects.filter(pk=id, es_administrador=True).first()
    if cuenta is None:
        raise Http404
    return cuenta


@administrador_requerido
@reanudable("permisos.quitar")
@require_http_methods(["GET", "POST"])
@con_idempotencia("permisos.quitar")
def quitar(request, id):
    """[004] AC-4.4 a AC-4.6, RN-18: confirmación (GET) y quita (POST). Quitarse el propio permiso
    → 303 a "/" con ``permisos.quitado_propio``; el último administrador → 303 a "Administrar
    permisos" con ``permisos.ultimo_admin`` y el permiso se conserva."""
    cuenta = _administradora(id)
    if request.method == "GET":
        # [005] AC-3.5: con ``HX-Request`` (el diálogo del menú ⋮), solo la Confirmacion.
        dialogo = request.headers.get("HX-Request") == "true"
        plantilla = "cuentas/_quitar_contenido.html" if dialogo else "cuentas/permisos_quitar.html"
        respuesta = render(request, plantilla, _confirmar_quita(cuenta))
        patch_vary_headers(respuesta, ["HX-Request"])
        return respuesta
    resultado = servicios.quitar_permiso(request.user, cuenta)
    if isinstance(resultado, servicios.ErrorPermiso):
        if resultado.codigo == "NO_ES_ADMIN":
            raise Http404
        messages.error(request, mensaje(resultado.clave))
        return _RedireccionVerOtra(INICIO)
    if resultado.pk == request.user.pk:
        messages.success(request, mensaje("permisos.quitado_propio"))
        return _RedireccionVerOtra("/")
    messages.success(request, mensaje("permisos.quitado", correo=resultado.email))
    return _RedireccionVerOtra(INICIO)
