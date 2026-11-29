"""[004] SC-008, NFR-004, R-06: revisión de un archivo anual (T029)."""

import time

import pytest

from cargas import consultas
from tests import cargas_muestras as muestras
from tests.integration.carga_apoyo import cargar, subir

pytestmark = pytest.mark.django_db


def test_revision_de_un_archivo_anual_en_menos_de_30_segundos(cliente_admin):
    contenido = muestras.anual_3_0()
    assert 1_000_000 < len(contenido) < 1_300_000
    inicio = time.perf_counter()
    r = subir(cliente_admin, "anual-3.0.csv", contenidos={"anual-3.0.csv": contenido})
    assert r.status_code == 303
    assert cliente_admin.get(r["Location"]).status_code == 200
    assert time.perf_counter() - inicio < 30


def test_la_instantanea_usa_a_lo_sumo_3_consultas(cliente_admin, django_assert_max_num_queries):
    cargar(cliente_admin, "valido-3.0.csv")
    with django_assert_max_num_queries(3):
        estado = consultas.instantanea({3420, 3421, 3422, 9999})
    assert set(estado) == {3420, 3421, 3422}
