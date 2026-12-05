"""Resultados (prototipo/interface-design): "Sorteos anteriores" de a 8, con "Mostrar más sorteos".

La página va en la dirección, fuera de rango no redirige y todo funciona sin sesión ni scripts.
"""

import re

import pytest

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
    return re.findall(r'class="sorteo__ver" href="/resultados/(\d+)/"', html)


def _siguiente(html):
    m = re.search(r'name="pagina" value="(\d+)"', html)
    return m and m.group(1)


def test_la_pagina_2_sigue_donde_termino_la_primera(client, escenario):
    primera, segunda = _html(client), _html(client, "?pagina=2")
    assert len(_numeros(primera)) == len(_numeros(segunda)) == 8
    assert min(map(int, _numeros(primera))) > max(map(int, _numeros(segunda)))
    assert _siguiente(primera) == "2" and _siguiente(segunda) == "3"


def test_mostrar_mas_recorre_todos_sin_repetir(client, escenario):
    vistos, pagina = [], "1"
    while pagina:
        html = _html(client, f"?pagina={pagina}")
        vistos += _numeros(html)
        pagina = _siguiente(html)
    ultimo = re.search(r"N\.º\s(\d+)", html[html.index('id="ultimos-resultados"') :]).group(1)
    assert len(vistos) == len(set(vistos)) and ultimo not in vistos
    assert len(vistos) >= 103  # 105 menos el último y el pendiente, que van aparte


def test_fuera_de_rango_sin_redirigir(client, escenario):
    assert _siguiente(_html(client, "?pagina=99")) is None
    assert _numeros(_html(client, "?pagina=abc")) == _numeros(_html(client))


def test_htmx_recibe_solo_la_lista(client, escenario):
    respuesta = client.get("/resultados/?pagina=2", headers={"HX-Request": "true"})
    html = respuesta.content.decode()
    assert "<main" not in html and len(_numeros(html)) == 8
    assert "HX-Request" in respuesta["Vary"]


def test_con_un_sorteo_sin_mostrar_mas(client):
    crear_escenario_listado(cantidad=1, especiales=False)
    assert _siguiente(_html(client)) is None
