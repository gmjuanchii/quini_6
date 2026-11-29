"""[004] data-model § 1 y § 2: restricciones de los modelos nuevos (T008)."""

from datetime import date, timedelta

import pytest
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.utils import timezone

from cargas.models import ArchivoCargado, Carga
from dominio.tipos import Modalidad
from resultados.models import Accion, Bloque, OrigenVersion, RegistroCambio
from tests.fabricas import (
    cargar_numeros,
    cargar_premios,
    crear_archivo_cargado,
    crear_carga,
    crear_concurso,
)

pytestmark = pytest.mark.django_db


def _falla(funcion):
    with pytest.raises(IntegrityError), transaction.atomic():
        funcion()


def test_carga_en_revision_sin_confirmacion(admin):
    carga = crear_carga(admin)
    assert carga.estado == Carga.Estado.EN_REVISION and carga.confirmada_en is None
    carga.confirmada_en = timezone.now()
    _falla(carga.save)


def test_carga_confirmada_exige_fecha_de_confirmacion(admin):
    carga = crear_carga(admin)
    carga.estado = Carga.Estado.EN_CURSO
    _falla(carga.save)


def test_carga_terminada_exige_fecha_de_fin_y_solo_ella(admin):
    carga = crear_carga(admin, estado=Carga.Estado.EN_CURSO)
    carga.finalizada_en = timezone.now()
    _falla(carga.save)
    carga = crear_carga(admin, estado=Carga.Estado.EN_CURSO)
    carga.estado = Carga.Estado.TERMINADA
    _falla(carga.save)
    terminada = crear_carga(admin, estado=Carga.Estado.TERMINADA)
    assert terminada.finalizada_en is not None


def test_archivo_orden_unico_por_carga(admin):
    carga = crear_carga(admin)
    crear_archivo_cargado(carga, orden=1)
    _falla(lambda: crear_archivo_cargado(carga, orden=1))


def test_archivo_procesado_si_y_solo_si_tiene_resultado(admin):
    carga = crear_carga(admin)
    archivo = crear_archivo_cargado(carga)
    archivo.procesado_en = timezone.now()
    _falla(archivo.save)
    archivo = crear_archivo_cargado(carga, orden=2)
    archivo.resultado = ArchivoCargado.Resultado.CARGADO
    _falla(archivo.save)


def test_archivo_motivo_si_y_solo_si_no_se_pudo_cargar(admin):
    carga = crear_carga(admin, estado=Carga.Estado.EN_CURSO)
    sin_motivo = crear_archivo_cargado(carga, orden=1)
    sin_motivo.resultado = ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR
    sin_motivo.procesado_en = timezone.now()
    _falla(sin_motivo.save)
    con_motivo = crear_archivo_cargado(carga, orden=2)
    con_motivo.resultado = ArchivoCargado.Resultado.CARGADO
    con_motivo.procesado_en = timezone.now()
    con_motivo.motivo = "ENCABEZADO"
    _falla(con_motivo.save)
    valido = crear_archivo_cargado(
        carga, orden=3, resultado=ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR, motivo="ENCABEZADO"
    )
    assert valido.motivo == "ENCABEZADO"


def test_archivo_conserva_el_contenido_byte_a_byte(admin):
    contenido = "sorteo;ñandú\r\n".encode("latin-1")
    archivo = crear_archivo_cargado(crear_carga(admin), contenido=contenido)
    archivo.refresh_from_db()
    assert bytes(archivo.contenido) == contenido


def _versiones():
    concurso = crear_concurso(3420, date(2026, 10, 1))
    numeros = cargar_numeros(concurso, Modalidad.PRIMER_SORTEO, {1, 2, 3, 4, 5, 6}, "BORRADOR")
    premios = cargar_premios(concurso, Modalidad.PRIMER_SORTEO, estado="BORRADOR")
    return numeros, premios


def test_origen_exactamente_una_version(admin):
    numeros, premios = _versiones()
    archivo = crear_archivo_cargado(crear_carga(admin, estado=Carga.Estado.EN_CURSO))
    base = {"archivo": archivo, "cargado_por": admin, "sorteo": {}, "datos": {}}
    _falla(lambda: OrigenVersion.objects.create(**base))
    _falla(
        lambda: OrigenVersion.objects.create(
            version_numeros=numeros, version_premios=premios, **base
        )
    )
    assert OrigenVersion.objects.create(version_numeros=numeros, **base).pk
    assert OrigenVersion.objects.create(version_premios=premios, **base).pk


def test_origen_protege_el_archivo(admin):
    numeros, _ = _versiones()
    carga = crear_carga(admin, estado=Carga.Estado.EN_CURSO)
    archivo = crear_archivo_cargado(carga)
    OrigenVersion.objects.create(
        version_numeros=numeros, archivo=archivo, cargado_por=admin, sorteo={}, datos={}
    )
    with pytest.raises(ProtectedError):
        archivo.delete()


def test_registro_de_cambio_con_origen_nulo_y_accion_nueva(admin):
    concurso = crear_concurso(3421, date(2026, 10, 4))
    anterior = RegistroCambio.objects.create(
        concurso=concurso, bloque=Bloque.CONCURSO, accion=Accion.CREAR_CONCURSO, autor=admin
    )
    assert anterior.origen is None
    assert Accion.CARGAR_DESDE_ARCHIVO.label == "Cargar desde archivo"
    assert len(Accion.CARGAR_DESDE_ARCHIVO.value) <= 24
    nuevo = RegistroCambio.objects.create(
        concurso=concurso,
        bloque=Bloque.NUMEROS,
        accion=Accion.CARGAR_DESDE_ARCHIVO,
        autor=admin,
        origen={"carga": 1, "archivo": "a.csv", "version_contrato": "3.0"},
    )
    nuevo.refresh_from_db()
    assert nuevo.origen["archivo"] == "a.csv"


def test_vencimiento_por_defecto_es_a_los_60_minutos(admin):
    carga = crear_carga(admin)
    assert carga.vence_en - carga.creada_en == timedelta(minutes=60)
