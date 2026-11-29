"""[004] R-07, R-08, contracts/comandos.md: trabajador ``procesar_cargas`` (T028)."""

import pytest
from django.utils import timezone

from cargas import servicios
from cargas.models import ArchivoCargado, Carga
from resultados.models import Concurso, RegistroCambio
from tests import cargas_muestras as muestras
from tests.fabricas import crear_archivo_cargado, crear_carga
from tests.integration.carga_apoyo import procesar

pytestmark = pytest.mark.django_db


def _confirmada(autor, *contenidos, minutos_antes: int = 0):
    carga = crear_carga(autor, estado=Carga.Estado.EN_CURSO)
    Carga.objects.filter(pk=carga.pk).update(
        confirmada_en=timezone.now() - timezone.timedelta(minutes=minutos_antes)
    )
    for orden, (nombre, contenido) in enumerate(contenidos, start=1):
        crear_archivo_cargado(carga, orden=orden, nombre=nombre, contenido=contenido)
    return carga


def _csv(numero: int) -> bytes:
    return muestras.a_bytes(muestras.csv_3_0(muestras.sorteo_recuperado(numero)))


def test_procesa_por_confirmacion_y_por_orden(admin):
    segunda = _confirmada(admin, ("b.csv", _csv(3441)), minutos_antes=1)
    primera = _confirmada(admin, ("a.csv", _csv(3440)), ("c.csv", _csv(3442)), minutos_antes=5)
    salida = procesar().splitlines()
    assert salida == [
        f"Carga {primera.pk}, archivo 1: Cargado",
        f"Carga {primera.pk}, archivo 2: Cargado",
        f"Carga {segunda.pk}, archivo 1: Cargado",
    ]
    for carga in (primera, segunda):
        carga.refresh_from_db()
        assert carga.estado == Carga.Estado.TERMINADA and carga.finalizada_en


def test_un_fallo_a_mitad_de_archivo_no_deja_nada_escrito(admin, monkeypatch):
    carga = _confirmada(
        admin,
        ("falla.csv", muestras.valido_3_0()),
        ("sigue.csv", _csv(3450)),
    )
    original = servicios._aplicar_sorteo
    llamadas = {"n": 0}

    def fallar_en_el_segundo(autor, archivo, sorteo):
        if archivo.nombre == "falla.csv":
            llamadas["n"] += 1
            if llamadas["n"] == 2:
                raise RuntimeError("fallo inyectado")
        return original(autor, archivo, sorteo)

    monkeypatch.setattr(servicios, "_aplicar_sorteo", fallar_en_el_segundo)
    procesar()
    archivos = {a.nombre: a for a in carga.archivos.all()}
    assert archivos["falla.csv"].resultado == ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR
    assert archivos["falla.csv"].motivo == servicios.ERROR_INESPERADO
    assert archivos["sigue.csv"].resultado == ArchivoCargado.Resultado.CARGADO
    assert not Concurso.objects.filter(numero__in=(3420, 3421, 3422)).exists()
    assert Concurso.objects.filter(numero=3450).exists()
    assert not RegistroCambio.objects.filter(origen__archivo="falla.csv").exists()


def test_un_archivo_interrumpido_se_vuelve_a_procesar_entero(admin):
    """El archivo quedó Pendiente (el proceso se cortó): al volver, se procesa entero."""
    carga = _confirmada(admin, ("a.csv", muestras.valido_3_0()))
    procesar()
    ArchivoCargado.objects.filter(carga=carga).update(
        resultado=ArchivoCargado.Resultado.PENDIENTE, procesado_en=None, detalle=None
    )
    Carga.objects.filter(pk=carga.pk).update(estado=Carga.Estado.EN_CURSO, finalizada_en=None)
    antes = RegistroCambio.objects.count()
    assert procesar().strip() == f"Carga {carga.pk}, archivo 1: Cargado"
    assert RegistroCambio.objects.count() == antes  # todo "Sin cambios": idempotente


def test_revisiones_vencidas_se_eliminan_en_cada_vuelta(admin):
    vencida = crear_carga(admin)
    Carga.objects.filter(pk=vencida.pk).update(vence_en=timezone.now())
    procesar()
    assert not Carga.objects.filter(pk=vencida.pk).exists()
