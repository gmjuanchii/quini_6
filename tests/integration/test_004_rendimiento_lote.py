"""[004] NFR-009 (T172): preparar un lote de 500 sorteos y mostrar su confirmación en ≤ 15 s.

Se repite contra PostgreSQL 16 en el CI (``QUINI6_DB_NAME``).
"""

import time

import pytest

from resultados.models import PublicacionLote
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
LIMITE = 15.0


def test_preparar_y_mostrar_500_sorteos(cliente_admin, admin):
    crear_escenario_listado(cantidad=500, anios=(2020, 2024), con_pendientes=500)
    inicio = time.perf_counter()
    respuesta = cliente_admin.post("/administracion/concursos/publicaciones/", {})
    lote = PublicacionLote.objects.latest("id")
    confirmacion = cliente_admin.get(f"/administracion/concursos/publicaciones/{lote.pk}/")
    duracion = time.perf_counter() - inicio
    assert respuesta.status_code == 302 and confirmacion.status_code == 200
    assert lote.bloques.count() > 3000
    assert duracion <= LIMITE, f"{duracion:.2f} s"
