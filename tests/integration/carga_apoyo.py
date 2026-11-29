"""Ayudas de las pruebas de integración de la carga ([004] T024 a T030)."""

from __future__ import annotations

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command

from cargas.models import Carga
from resultados.models import (
    Concurso,
    ModalidadConcurso,
    OrigenVersion,
    PremioCategoria,
    RegistroCambio,
    VersionNumeros,
    VersionPremios,
)
from tests import cargas_muestras as muestras

INICIO = "/administracion/cargas/"

MUESTRAS = {
    "valido-3.0.csv": muestras.valido_3_0,
    "parcial-3.0.csv": muestras.parcial_3_0,
    "estados-3.0.csv": muestras.estados_3_0,
    "encabezado-roto.csv": muestras.encabezado_roto,
    "valido-1.0.csv": muestras.valido_1_0,
    "valido-2.0.csv": muestras.valido_2_0,
}


def archivo(nombre: str, contenido: bytes | None = None) -> SimpleUploadedFile:
    if contenido is None:
        contenido = MUESTRAS[nombre]()
    return SimpleUploadedFile(nombre, contenido, content_type="text/csv")


def subir(cliente, *nombres, clave: str | None = None, contenidos=None, **extra):
    archivos = [archivo(n, (contenidos or {}).get(n)) for n in nombres]
    datos = {"archivos": archivos}
    if clave:
        datos["clave_idempotencia"] = clave
    return cliente.post(INICIO, datos, **extra)


def ultima_carga() -> Carga:
    return Carga.objects.order_by("-id").first()


def confirmar(cliente, carga: Carga, clave: str | None = None):
    datos = {"clave_idempotencia": clave} if clave else {}
    return cliente.post(f"{INICIO}{carga.pk}/confirmar/", datos)


def procesar() -> str:
    from io import StringIO

    salida = StringIO()
    call_command("procesar_cargas", "--una-vez", stdout=salida)
    return salida.getvalue()


def cargar(cliente, *nombres) -> Carga:
    """Sube, confirma y procesa: el recorrido completo de HU-01."""
    respuesta = subir(cliente, *nombres)
    assert respuesta.status_code == 303, respuesta.content[:500]
    carga = ultima_carga()
    assert confirmar(cliente, carga).status_code == 303
    procesar()
    carga.refresh_from_db()
    return carga


def volcado_resultados() -> tuple:
    """Todas las tablas de ``resultados`` (para comprobar que la revisión no escribe nada)."""
    return (
        list(Concurso.objects.values_list().order_by("id")),
        list(ModalidadConcurso.objects.values_list().order_by("id")),
        list(VersionNumeros.objects.values_list().order_by("id")),
        list(VersionPremios.objects.values_list().order_by("id")),
        list(PremioCategoria.objects.values_list().order_by("id")),
        list(RegistroCambio.objects.values_list().order_by("id")),
        list(OrigenVersion.objects.values_list().order_by("id")),
    )
