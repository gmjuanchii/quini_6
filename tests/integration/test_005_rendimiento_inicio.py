"""[005] NFR-007 (T147): la entrada de Administración con su dato de estado en ≤ 2 s con 1.000
sorteos, como el listado de [004] (tests/integration/test_004_rendimiento_listado.py)."""

import time

import pytest

from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
LIMITE = 2.0


@pytest.fixture(params=[300, 1000], ids=["300-pendientes", "todo-pendiente"])
def escenario(request, admin):
    return crear_escenario_listado(cantidad=1000, anios=(2020, 2024), con_pendientes=request.param)


def test_entrada_en_dos_segundos(cliente_admin, escenario):
    cliente_admin.get("/administracion/")  # calienta plantillas y conexiones
    inicio = time.perf_counter()
    respuesta = cliente_admin.get("/administracion/")
    duracion = time.perf_counter() - inicio
    assert respuesta.status_code == 200
    assert duracion <= LIMITE, f"{duracion:.2f} s"
