"""[005] HU-10 (T139): "Todos los sorteos" en páginas de 20 en Django (ui/patrones.md § 5.1, RN-10).

AC-10.1 a AC-10.5: la página en la dirección, los enlaces vuelven al título del listado
(``#todos-los-sorteos``), fuera de rango sin redirigir y sin sesión.
"""

import re

import pytest

from dominio.mensajes import mensaje
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db


@pytest.fixture
def escenario(db):
    return crear_escenario_listado(cantidad=105, especiales=False)


def _html(client, consulta=""):
    respuesta = client.get(f"/resultados/{consulta}")
    assert respuesta.status_code == 200  # sin sesión y sin redirigir
    return respuesta.content.decode()


def _numeros(html):
    return re.findall(r'<a href="/resultados/(\d+)/">N\.º', html)


def test_la_pagina_2_muestra_los_sorteos_21_a_40(client, escenario):
    html = _html(client, "?pagina=2")
    assert mensaje("res.rango", desde=21, hasta=40, total=105) in html
    assert len(_numeros(html)) == 20
    assert set(_numeros(html)).isdisjoint(_numeros(_html(client)))


def test_fuera_de_rango_sin_redirigir(client, escenario):
    assert mensaje("res.rango", desde=101, hasta=105, total=105) in _html(client, "?pagina=99")
    assert mensaje("res.rango", desde=1, hasta=20, total=105) in _html(client, "?pagina=abc")


def test_enlaces_al_titulo_del_listado(client, escenario):
    html = _html(client, "?pagina=3")
    assert 'id="todos-los-sorteos" tabindex="-1"' in html
    enlaces = re.findall(r'href="(\?[^"]*pagina=\d+[^"]*)"', html)
    assert enlaces and all(e.endswith("#todos-los-sorteos") for e in enlaces)
    # "Últimos resultados" y la búsqueda siguen en la página 3.
    assert 'id="ultimos-resultados"' in html or 'id="concurso-actual"' in html
    assert 'id="titulo-buscar"' in html


def test_con_un_sorteo_sin_paginacion(client):
    crear_escenario_listado(cantidad=1, especiales=False)
    html = _html(client)
    assert "data-paginacion" not in html
    assert mensaje("res.rango_uno") in html
