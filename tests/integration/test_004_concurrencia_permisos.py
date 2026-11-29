"""[004] SC-007, RN-18: dos quitas simultáneas entre dos administradores (T095).

Solo con PostgreSQL 16 (CI): SQLite serializa las escrituras y ``select_for_update`` no actúa.
"""

import threading

import pytest
from django.db import connection, connections

from cuentas import servicios
from cuentas.models import Usuario
from tests.fabricas import crear_usuario

pytestmark = [
    pytest.mark.django_db(transaction=True),
    pytest.mark.skipif(connection.vendor != "postgresql", reason="Solo con PostgreSQL 16 (CI)"),
]


def test_exactamente_una_quita_se_rechaza():
    a = crear_usuario("a@prueba.local", admin=True)
    b = crear_usuario("b@prueba.local", admin=True)
    resultados = []
    barrera = threading.Barrier(2)

    def quitar(autor, cuenta):
        try:
            barrera.wait()
            resultados.append(servicios.quitar_permiso(autor, cuenta))
        finally:
            connections.close_all()

    hilos = [
        threading.Thread(target=quitar, args=(a, b)),
        threading.Thread(target=quitar, args=(b, a)),
    ]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    rechazos = [r for r in resultados if isinstance(r, servicios.ErrorPermiso)]
    assert len(rechazos) == 1 and rechazos[0].codigo == "ULTIMO_ADMIN"
    assert Usuario.objects.filter(es_administrador=True).count() == 1
