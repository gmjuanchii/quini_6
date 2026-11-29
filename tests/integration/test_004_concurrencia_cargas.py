"""[004] R-08, casos límite: dos cargas del mismo sorteo a la vez (T030).

Solo con PostgreSQL 16 (CI): SQLite serializa las escrituras y ``select_for_update`` no tiene
efecto, así que la prueba no diría nada.
"""

import threading

import pytest
from django.db import connection, connections

from cargas import servicios
from cargas.models import Carga
from resultados import servicios as resultados
from resultados.models import ESTADOS_EN_TRABAJO, Concurso, VersionNumeros
from tests import cargas_muestras as muestras
from tests.fabricas import crear_archivo_cargado, crear_carga

pytestmark = [
    pytest.mark.django_db(transaction=True),
    pytest.mark.skipif(connection.vendor != "postgresql", reason="Solo con PostgreSQL 16 (CI)"),
]


def _carga(autor, contenido: bytes):
    carga = crear_carga(autor, estado=Carga.Estado.EN_CURSO)
    crear_archivo_cargado(carga, nombre="a.csv", contenido=contenido)
    return carga


def _en_hilos(*funciones):
    errores = []

    def correr(funcion):
        try:
            funcion()
        except Exception as error:  # pragma: no cover - se informa abajo
            errores.append(error)
        finally:
            connections.close_all()

    hilos = [threading.Thread(target=correr, args=(f,)) for f in funciones]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    assert not errores, errores


def test_dos_cargas_del_mismo_sorteo_nunca_dejan_dos_versiones_en_trabajo(admin):
    contenido = muestras.valido_3_0()
    otra = contenido.replace(b"1450000000.00", b"1999999999.99")
    a, b = _carga(admin, contenido), _carga(admin, otra)
    _en_hilos(lambda: servicios.procesar_carga(a), lambda: servicios.procesar_carga(b))
    for numero in (3420, 3421, 3422):
        for mc in Concurso.objects.get(numero=numero).modalidades.all():
            assert mc.versiones_numeros.filter(estado__in=ESTADOS_EN_TRABAJO).count() <= 1
            assert mc.versiones_premios.filter(estado__in=ESTADOS_EN_TRABAJO).count() <= 1


def test_sorteo_creado_en_el_medio_se_planifica_como_existente(admin, monkeypatch):
    carga = _carga(admin, muestras.valido_3_0())
    original = resultados.crear_concurso_desde_archivo

    def otro_lo_crea_antes(autor, numero, fecha, modalidades, origen):
        if not Concurso.objects.filter(numero=numero).exists():
            original(autor, numero, fecha, modalidades, origen)
        raise resultados.ConcursoDuplicado(numero)

    monkeypatch.setattr(resultados, "crear_concurso_desde_archivo", otro_lo_crea_antes)
    servicios.procesar_carga(carga)
    assert VersionNumeros.objects.filter(modalidad_concurso__concurso__numero=3420).count() == 4
