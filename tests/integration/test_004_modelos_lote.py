"""[004] data-model § 6 (T136): restricciones de ``PublicacionLote`` y ``BloqueLote``."""

from datetime import date, timedelta

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from dominio.tipos import Modalidad
from resultados.models import BloqueLote, PublicacionLote
from tests.fabricas import (
    cargar_numeros,
    cargar_premios,
    crear_bloque_lote,
    crear_concurso,
    crear_lote,
)

pytestmark = pytest.mark.django_db
PS = Modalidad.PRIMER_SORTEO


def _falla(funcion):
    with pytest.raises(IntegrityError), transaction.atomic():
        funcion()


@pytest.fixture
def version(admin):
    concurso = crear_concurso(3500, date(2024, 3, 3))
    return cargar_numeros(concurso, PS, {1, 2, 3, 4, 5, 6}, estado="BORRADOR")


def test_lote_preparado_vence_a_los_60_minutos(admin):
    lote = crear_lote(admin)
    assert lote.estado == PublicacionLote.Estado.PREPARADA
    assert lote.vence_en == lote.creada_en + timedelta(minutes=60)
    assert lote.filtros == {} and not lote.aviso_mostrado


def test_lote_preparado_no_tiene_confirmacion(admin):
    lote = crear_lote(admin)
    lote.confirmada_en = timezone.now()
    _falla(lote.save)


def test_lote_confirmado_exige_fecha_de_confirmacion(admin):
    lote = crear_lote(admin)
    lote.estado = PublicacionLote.Estado.EN_CURSO
    _falla(lote.save)


def test_lote_terminado_exige_fecha_de_fin(admin):
    lote = crear_lote(admin, estado="EN_CURSO")
    lote.estado = PublicacionLote.Estado.TERMINADA
    _falla(lote.save)
    lote.finalizada_en = timezone.now()
    lote.save()


def test_bloque_de_lote_con_exactamente_una_version(admin, version):
    lote = crear_lote(admin)
    bloque = crear_bloque_lote(lote, version)
    assert bloque.version == version and bloque.estado_visto == "BORRADOR"
    premios = cargar_premios(version.modalidad_concurso.concurso, PS, estado="BORRADOR")
    bloque.version_premios = premios
    _falla(bloque.save)


def test_bloque_procesado_si_no_esta_pendiente(admin, version):
    bloque = crear_bloque_lote(crear_lote(admin), version)
    bloque.resultado = BloqueLote.Resultado.PUBLICADO
    _falla(bloque.save)


@pytest.mark.parametrize("campo", ["clase", "resultado"])
def test_valores_posibles(campo):
    choices = {
        "clase": {"PUBLICAR", "CON_ADVERTENCIAS", "FUERA"},
        "resultado": {"PENDIENTE", "PUBLICADO", "FUERA"},
    }
    assert {v for v, _ in BloqueLote._meta.get_field(campo).choices} == choices[campo]


def test_los_bloques_se_borran_con_el_lote(admin, version):
    lote = crear_lote(admin)
    crear_bloque_lote(lote, version)
    lote.delete()
    assert not BloqueLote.objects.exists()
