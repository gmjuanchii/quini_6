"""Operaciones de sesión y cuentas de la API v1 ([003] contracts/api.md § 2) y "Administrar
permisos" ([004] contracts/api.md § 2 "Permisos", T104)."""

from datetime import datetime

from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import HttpResponse, QueryDict
from django.middleware.csrf import get_token
from django.utils import timezone
from ninja import Router, Schema, Status

from cuentas import servicios
from cuentas.forms import IngresoForm, RegistroForm
from dominio.mensajes import MENSAJES, mensaje
from quini6 import formulario_pendiente, idempotencia
from quini6.api_base import ProblemaAPI, error_de_campo, nivel

router = Router(tags=["Sesión y cuentas"])


class Sesion(Schema):
    """DTO ``Sesion`` ([003] data-model § 5)."""

    correo: str | None
    es_administrador: bool
    vence_en: datetime | None


@router.get("/sesion/", response=Sesion)
@nivel("P", sin_cache=True)
def consultar_sesion(request):
    """Sesión actual; fija la cookie ``csrftoken`` para las mutaciones siguientes."""
    get_token(request)
    usuario = request.user
    if not usuario.is_authenticated:
        return {"correo": None, "es_administrador": False, "vence_en": None}
    return {
        "correo": usuario.email,
        "es_administrador": bool(getattr(usuario, "es_administrador", False)),
        "vence_en": request.session.get_expiry_date(),
    }


# -- Ingresar, salir y crear cuenta (pantalla 5, T199) ------------------------------------------

_CLAVE_DE_TEXTO = {texto: clave for clave, texto in MENSAJES.items()}
#: Campo de la API ← campo de los formularios de Django.
_CAMPOS = {
    "email": "correo",
    "password": "contrasena",
    "password2": "contrasena_repetida",
    "__all__": "",
}


class Reanudar(Schema):
    ruta: str
    campos: dict[str, list[str]]


class SesionIniciada(Sesion):
    reanudar: Reanudar | None = None


class Ingreso(Schema):
    correo: str = ""
    contrasena: str = ""
    pendiente: str | None = None


class NuevaCuenta(Schema):
    correo: str = ""
    contrasena: str = ""
    #: Rediseño de Crear cuenta (09/12/2026): obligatoria; sin ella, "Falta repetir la contraseña".
    contrasena_repetida: str | None = None


def _datos_sesion(request) -> dict:
    get_token(request)  # login() rota el token CSRF: el nuevo vuelve en Set-Cookie
    usuario = request.user
    return {
        "correo": usuario.email,
        "es_administrador": bool(getattr(usuario, "es_administrador", False)),
        "vence_en": request.session.get_expiry_date(),
    }


def _invalido(form) -> ProblemaAPI:
    errores = [
        {
            "campo": _CAMPOS.get(campo, campo),
            "codigo": _CLAVE_DE_TEXTO.get(str(texto), "api.dato_invalido"),
            "mensaje": str(texto),
        }
        for campo, lista in form.errors.items()
        for texto in lista
    ]
    return ProblemaAPI(422, "api.detalle_validacion", tipo="validacion", errores=errores)


def _formulario(form_clase, correo: str, contrasena: str, repetida: str | None = None):
    datos = QueryDict(mutable=True)
    datos["email"] = correo
    datos["password"] = contrasena
    if repetida is not None:
        datos["password2"] = repetida
    return form_clase(datos)


@router.post("/sesion/", response=SesionIniciada)
@nivel("P", sin_cache=True)
def ingresar(request, datos: Ingreso):
    """[001] AC-3.4 a AC-3.7, R-04 (bloqueo); [003] FR-020, R-12. Los mismos servicios y mensajes
    que la vista HTML: credenciales incorrectas sin revelar si el correo existe; con un
    ``pendiente`` válido, devuelve lo escrito para reabrir ese formulario (sin enviarlo)."""
    form = _formulario(IngresoForm, datos.correo, datos.contrasena)
    if not form.is_valid():
        raise _invalido(form)
    ingreso = servicios.ingresar(request, form.cleaned_data["email"], form.cleaned_data["password"])
    if ingreso.resultado == "BLOQUEADO":
        hora = timezone.localtime(ingreso.hasta).strftime("%H:%M")
        raise ProblemaAPI(422, "cuenta.bloqueada", tipo="validacion", valores={"hora": hora})
    if not ingreso.ok:
        raise ProblemaAPI(422, "cuenta.credenciales_incorrectas", tipo="validacion")
    contenido = formulario_pendiente.contenido(datos.pendiente)
    reanudar = {"ruta": contenido[0], "campos": contenido[1]} if contenido else None
    return {**_datos_sesion(request), "reanudar": reanudar}


@router.delete("/sesion/")
@nivel("U")
def salir(request):
    """[001] AC-3.8: cierra la sesión (Django borra la cookie)."""
    logout(request)
    return HttpResponse(status=204)


@router.post("/cuentas/", response={201: Sesion})
@nivel("P", sin_cache=True)
def crear_cuenta(request, datos: NuevaCuenta):
    """[001] AC-3.1 a AC-3.3. ⟳ ``Idempotency-Key``. Crea la cuenta e ingresa (como la vista
    HTML)."""
    clave, anterior = idempotencia.anterior_api(request, "cuenta.crear")
    if anterior is not None and request.user.is_authenticated:
        return Status(201, _datos_sesion(request))
    form = _formulario(RegistroForm, datos.correo, datos.contrasena, datos.contrasena_repetida)
    if not form.is_valid():
        raise _invalido(form)
    resultado = servicios.registrar(form.cleaned_data["email"], form.cleaned_data["password"])
    if isinstance(resultado, servicios.ErrorRegistro):
        raise ProblemaAPI(
            422,
            "cuenta.correo_existente",
            tipo="validacion",
            errores=[error_de_campo("correo", "cuenta.correo_existente")],
        )
    login(request, resultado, backend="django.contrib.auth.backends.ModelBackend")
    if clave is not None:
        idempotencia.registrar(request, clave, "cuenta.crear", str(resultado.pk))
    return Status(201, _datos_sesion(request))


# --- [004] HU-04: Administrar permisos (contracts/api.md § 2 y § 3) ------------------------


class AdministradorDTO(Schema):
    id: int
    correo: str
    es_cuenta_actual: bool


class CambioPermisoDTO(Schema):
    fecha_hora: datetime
    autor: str
    cuenta: str
    accion: str
    accion_texto: str


class PaginaCambiosPermiso(Schema):
    elementos: list[CambioPermisoDTO]
    pagina: int
    paginas: int
    total: int
    tiene_anterior: bool
    tiene_siguiente: bool
    # [005] contracts/api.md § 2.6 (T099): posición del primero y del último (0 sin elementos).
    desde: int = 0
    hasta: int = 0


class PermisosDTO(Schema):
    administradores: list[AdministradorDTO]
    historial: PaginaCambiosPermiso


class OtorgarPermiso(Schema):
    correo: str = ""


class PermisoQuitado(Schema):
    correo: str
    era_cuenta_actual: bool


_TEXTOS_ACCION = {"OTORGAR": "permisos.accion_otorgar", "QUITAR": "permisos.accion_quitar"}


def _administrador(request, cuenta) -> dict:
    return {
        "id": cuenta.pk,
        "correo": cuenta.email,
        "es_cuenta_actual": cuenta.pk == request.user.pk,
    }


def _cambio(cambio) -> dict:
    return {
        "fecha_hora": cambio.fecha_hora,
        "autor": cambio.autor.email if cambio.autor else mensaje("permisos.consola"),
        "cuenta": cambio.cuenta.email,
        "accion": cambio.accion,
        "accion_texto": mensaje(_TEXTOS_ACCION[cambio.accion]),
    }


def _cuenta_administradora(id: int):
    from cuentas.models import Usuario

    cuenta = Usuario.objects.filter(pk=id, es_administrador=True).first()
    if cuenta is None:
        raise ProblemaAPI(404, "api.detalle_no_encontrado", tipo="no-encontrado")
    return cuenta


@router.get("/admin/permisos/", response=PermisosDTO)
@nivel("A")
def ver_permisos(request, pagina: str = "1"):
    """[004] AC-4.1, AC-4.7: administradores (por correo) e historial paginado."""
    from cuentas import consultas

    historial = consultas.historial_permisos(pagina)
    return {
        "administradores": [_administrador(request, c) for c in consultas.administradores()],
        "historial": {
            "elementos": [_cambio(c) for c in historial.elementos],
            "pagina": historial.pagina,
            "paginas": historial.paginas,
            "total": historial.total,
            "desde": historial.desde,
            "hasta": historial.hasta,
            "tiene_anterior": historial.tiene_anterior,
            "tiene_siguiente": historial.tiene_siguiente,
        },
    }


@router.post("/admin/permisos/", response={201: AdministradorDTO})
@nivel("A", ruta_pendiente="/administracion/permisos/")
def otorgar(request, datos: OtorgarPermiso):
    """[004] AC-4.2, AC-4.3: 201; 422 en ``correo`` con ``permisos.no_existe`` o
    ``permisos.ya_es_admin``. ⟳ ``Idempotency-Key``. Aviso ``permisos.otorgado``."""
    from cuentas.forms import OtorgarPermisoForm
    from cuentas.models import Usuario

    clave, anterior = idempotencia.anterior_api(request, "permisos.otorgar")
    if anterior is not None:
        cuenta = Usuario.objects.filter(pk=int(anterior["resultado"])).first()
        if cuenta is not None:
            return Status(201, _administrador(request, cuenta))
    form = OtorgarPermisoForm({"correo": datos.correo})
    if not form.is_valid():
        errores = [
            {"campo": "correo", "codigo": "api.dato_invalido", "mensaje": str(texto)}
            for texto in form.errors.get("correo", [])
        ]
        raise ProblemaAPI(422, "api.detalle_validacion", tipo="validacion", errores=errores)
    resultado = servicios.otorgar_permiso(request.user, form.cleaned_data["correo"])
    if isinstance(resultado, servicios.ErrorPermiso):
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo("correo", resultado.clave)],
        )
    messages.success(request, mensaje("permisos.otorgado", correo=resultado.email))
    if clave is not None:
        idempotencia.registrar(request, clave, "permisos.otorgar", str(resultado.pk))
    return Status(201, _administrador(request, resultado))


@router.get("/admin/permisos/{id}/quitar/", response=AdministradorDTO)
@nivel("A")
def datos_para_quitar(request, id: int):
    """[004] AC-4.4: la cuenta a la que se quitaría el permiso; 404 si no es administradora."""
    return _administrador(request, _cuenta_administradora(id))


@router.post("/admin/permisos/{id}/quitar/", response=PermisoQuitado)
@nivel("A")
def quitar(request, id: int):
    """[004] AC-4.4 a AC-4.6, RN-18: 200 ``{correo, era_cuenta_actual}``; 409
    ``permisos.ultimo_admin``; 404. ⟳ ``Idempotency-Key`` (repetir → el mismo resultado)."""
    clave, anterior = idempotencia.anterior_api(request, "permisos.quitar")
    if anterior is not None:
        correo, _, propia = anterior["resultado"].partition("|")
        return {"correo": correo, "era_cuenta_actual": propia == "1"}
    cuenta = _cuenta_administradora(id)
    resultado = servicios.quitar_permiso(request.user, cuenta)
    if isinstance(resultado, servicios.ErrorPermiso):
        if resultado.codigo == "ULTIMO_ADMIN":
            raise ProblemaAPI(409, "permisos.ultimo_admin", tipo="conflicto")
        raise ProblemaAPI(404, "api.detalle_no_encontrado", tipo="no-encontrado")
    propia = resultado.pk == request.user.pk
    if propia:
        messages.success(request, mensaje("permisos.quitado_propio"))
    else:
        messages.success(request, mensaje("permisos.quitado", correo=resultado.email))
    if clave is not None:
        idempotencia.registrar(
            request, clave, "permisos.quitar", f"{resultado.email}|{'1' if propia else '0'}"
        )
    return {"correo": resultado.email, "era_cuenta_actual": propia}
