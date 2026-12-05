"""[005] HU-07 (T120): composiciones de Resultados y Estadísticas (ui/patrones.md § 5.1, § 5.2).

Resultados (prototipo/interface-design): un solo campo busca por número o fecha en los anteriores.
AC-7.2: sin coincidencias, el estado vacío nombra lo buscado y ofrece "Ver todos los sorteos".
AC-7.3: el período es un grupo con su propio "Aplicar". AC-7.5: el gráfico en dos orientaciones.
Orden de Resultados: último sorteo, "Sorteos anteriores" y su búsqueda; sin un principal.
"""

import re
from datetime import date

import pytest

from dominio.mensajes import MENSAJES, mensaje
from dominio.tipos import Modalidad
from tests.fabricas import cargar_numeros, crear_concurso

pytestmark = pytest.mark.django_db
PS = Modalidad.PRIMER_SORTEO


@pytest.fixture
def sorteos(db):
    for i, numero in enumerate((3318, 3319, 3320)):
        concurso = crear_concurso(numero, date(2026, 3, 1 + i), modalidades=[PS])
        cargar_numeros(concurso, PS, frozenset({1, 2, 3, 4, 5, 6 + i}))


def _main(client, ruta, datos=None):
    html = client.get(ruta, datos).content.decode()
    return html[html.index("<main") :]


def test_orden_de_resultados_y_sin_principal(client, sorteos):
    html = _main(client, "/resultados/")
    posiciones = [
        html.index('id="ultimos-resultados"'),
        html.index('id="todos-los-sorteos"'),
        html.index('id="buscar-sorteo"'),
        html.index('id="lista-anteriores"'),
    ]
    assert posiciones == sorted(posiciones)
    assert 'data-variante="principal"' not in html


@pytest.mark.parametrize("buscado", ["3319", "02/03/2026", "2026-03-02"])
def test_un_solo_campo_busca_por_numero_o_fecha(client, sorteos, buscado):
    html = _main(client, "/resultados/", {"buscar": buscado})
    lista = html[html.index('id="lista-anteriores"') :]
    assert re.findall(r'href="/resultados/(\d+)/"', lista) == ["3319"]


@pytest.mark.parametrize(
    ("buscado", "titulo", "explicacion"),
    [
        (
            "9999",
            mensaje("busqueda.sin_sorteo", N=9999),
            "busqueda.sin_sorteo_explicacion",
        ),
        (
            "01/01/2020",
            mensaje("busqueda.sin_fecha", fecha="01/01/2020"),
            "busqueda.sin_fecha_explicacion",
        ),
    ],
)
def test_busqueda_sin_coincidencias(client, sorteos, buscado, titulo, explicacion):
    html = _main(client, "/resultados/", {"buscar": buscado})
    assert titulo in html and MENSAJES[explicacion] in html
    assert MENSAJES["busqueda.ver_todos"] in html
    # El bloque de búsqueda va arriba del resultado.
    assert html.index('id="buscar-sorteo"') < html.index("data-estado-vacio")


def test_estadisticas_periodo_con_su_aplicar(client, sorteos):
    html = _main(client, "/estadisticas/")
    grupo = html[html.index("data-grupo-periodo") : html.index("data-consultar-numero")]
    assert MENSAJES["est.periodo"] in grupo and MENSAJES["est.aplicar"] in grupo
    assert MENSAJES["est.consultar_numero"] not in grupo


def test_grafico_en_dos_orientaciones(client, sorteos):
    html = _main(client, "/estadisticas/?numero=03")
    svgs = re.findall(r"<svg [^>]*data-orientacion=\"(\w+)\"", html)
    assert svgs == ["vertical", "horizontal"]
    assert html.count('role="img"') >= 2
    assert re.search(r'<svg viewBox="0 0 360 \d+"', html)
    assert 'aria-current="true"' in html  # la fila del número consultado
