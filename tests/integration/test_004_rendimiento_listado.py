"""[004] NFR-009, R-22 (T159): cada página del listado en ≤ 2 s con 1.000 sorteos.

Dos escenarios: 300 sorteos con bloques pendientes y el peor caso, el 100 % pendiente (cinco
archivos anuales cargados sin publicar, hallazgo H1 de ``/speckit-analyze``). Se repite contra
PostgreSQL 16 en el CI (``QUINI6_DB_NAME``). Si el peor caso no cumple, no se cambia la meta ni el
diseño sin consultar al responsable (R-22).
"""

import time

import pytest

from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"
LIMITE = 2.0


@pytest.fixture(params=[300, 1000], ids=["300-pendientes", "todo-pendiente"])
def escenario(request, admin):
    return crear_escenario_listado(cantidad=1000, anios=(2020, 2024), con_pendientes=request.param)


@pytest.mark.parametrize(
    "consulta",
    ["", "?anio=2024", "?revision=con_errores", "?revision=listo&pagina=3"],
    ids=["sin-filtros", "anio", "revision", "revision-pagina-3"],
)
def test_cada_pagina_en_dos_segundos(cliente_admin, escenario, consulta):
    cliente_admin.get(URL)  # calienta plantillas y conexiones
    inicio = time.perf_counter()
    respuesta = cliente_admin.get(URL + consulta)
    duracion = time.perf_counter() - inicio
    assert respuesta.status_code == 200
    assert duracion <= LIMITE, f"{consulta or 'sin filtros'}: {duracion:.2f} s"


def test_las_consultas_no_crecen_con_los_sorteos(
    cliente_admin, escenario, django_assert_max_num_queries
):
    with django_assert_max_num_queries(40):
        cliente_admin.get(URL + "?revision=con_advertencias")
