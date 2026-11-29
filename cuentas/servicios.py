"""Registro e ingreso con bloqueo por intentos fallidos (R-04, NFR-005)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from django.contrib.auth import login
from django.db import IntegrityError, transaction
from django.utils import timezone

from cuentas.models import CambioPermiso, Usuario, UsuarioManager

MAX_INTENTOS = 5
DURACION_BLOQUEO = timedelta(minutes=15)


@dataclass(frozen=True)
class ErrorRegistro:
    codigo: str  # CORREO_EXISTENTE


@dataclass(frozen=True)
class Ingreso:
    resultado: str  # OK, CREDENCIALES_INCORRECTAS o BLOQUEADO
    hasta: datetime | None = None

    @property
    def ok(self) -> bool:
        return self.resultado == "OK"


def registrar(email: str, password: str) -> Usuario | ErrorRegistro:
    email = UsuarioManager.normalizar(email)
    if Usuario.objects.filter(email=email).exists():
        return ErrorRegistro("CORREO_EXISTENTE")
    try:
        with transaction.atomic():
            return Usuario.objects.create_user(email=email, password=password)
    except IntegrityError:
        return ErrorRegistro("CORREO_EXISTENTE")


def ingresar(request, email: str, password: str) -> Ingreso:
    email = UsuarioManager.normalizar(email)
    ahora = timezone.now()
    with transaction.atomic():
        usuario = Usuario.objects.select_for_update().filter(email=email).first()
        if usuario is None:
            # Se calcula un hash igual para no revelar por el tiempo si la cuenta existe.
            Usuario().set_password(password)
            return Ingreso("CREDENCIALES_INCORRECTAS")
        if usuario.bloqueado_hasta and usuario.bloqueado_hasta > ahora:
            return Ingreso("BLOQUEADO", usuario.bloqueado_hasta)
        if not usuario.check_password(password) or not usuario.is_active:
            usuario.intentos_fallidos += 1
            if usuario.intentos_fallidos >= MAX_INTENTOS:
                usuario.bloqueado_hasta = ahora + DURACION_BLOQUEO
                usuario.intentos_fallidos = 0
            usuario.save(update_fields=["intentos_fallidos", "bloqueado_hasta"])
            return Ingreso("CREDENCIALES_INCORRECTAS")
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        usuario.save(update_fields=["intentos_fallidos", "bloqueado_hasta"])
    login(request, usuario, backend="django.contrib.auth.backends.ModelBackend")
    return Ingreso("OK")


# --- [004] HU-04: permiso de administrador (R-15, RN-18, RN-19) ----------------------------


@dataclass(frozen=True)
class ErrorPermiso:
    """Código ``NO_EXISTE``, ``YA_ES_ADMIN``, ``NO_ES_ADMIN`` o ``ULTIMO_ADMIN`` y su clave."""

    codigo: str
    clave: str


_ERRORES = {
    "NO_EXISTE": "permisos.no_existe",
    "YA_ES_ADMIN": "permisos.ya_es_admin",
    "NO_ES_ADMIN": "permisos.no_existe",
    "ULTIMO_ADMIN": "permisos.ultimo_admin",
}


def _error(codigo: str) -> ErrorPermiso:
    return ErrorPermiso(codigo, _ERRORES[codigo])


def otorgar_permiso(autor: Usuario | None, correo: str) -> Usuario | ErrorPermiso:
    """[004] AC-4.2, AC-4.3, RN-19: otorga el permiso y registra el cambio (``autor=None`` =
    consola). Si la cuenta ya es administradora, no cambia ni registra nada."""
    correo = UsuarioManager.normalizar(correo)
    with transaction.atomic():
        cuenta = Usuario.objects.select_for_update().filter(email=correo).first()
        if cuenta is None:
            return _error("NO_EXISTE")
        if cuenta.es_administrador:
            return _error("YA_ES_ADMIN")
        cuenta.es_administrador = True
        cuenta.save(update_fields=["es_administrador"])
        CambioPermiso.objects.create(
            autor=autor, cuenta=cuenta, accion=CambioPermiso.Accion.OTORGAR
        )
    return cuenta


def quitar_permiso(autor: Usuario | None, cuenta: Usuario) -> Usuario | ErrorPermiso:
    """[004] AC-4.4 a AC-4.6, AC-4.8, RN-18, SC-007: en una transacción, bloquea con
    ``select_for_update`` todas las cuentas administradoras en orden de id, cuenta las que quedan
    y rechaza si la quita dejaría cero; dos quitas simultáneas se serializan y la segunda ve una
    sola cuenta. Cada cambio agrega un ``CambioPermiso``."""
    with transaction.atomic():
        administradoras = list(
            Usuario.objects.select_for_update().filter(es_administrador=True).order_by("id")
        )
        afectada = next((u for u in administradoras if u.pk == cuenta.pk), None)
        if afectada is None:
            return _error("NO_ES_ADMIN")
        if len(administradoras) <= 1:
            return _error("ULTIMO_ADMIN")
        afectada.es_administrador = False
        afectada.save(update_fields=["es_administrador"])
        CambioPermiso.objects.create(
            autor=autor, cuenta=afectada, accion=CambioPermiso.Accion.QUITAR
        )
    return afectada
