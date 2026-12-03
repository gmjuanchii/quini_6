"""[005] HU-08 (T129): un nombre por destino y "Volver" al nivel anterior (ui/patrones.md § 4.6).

Para cada destino de Administración: el ``h1`` es igual al último nivel de la ruta y "Volver" dice
"← ‹penúltimo nivel›" y apunta a su dirección (RN-08, RN-12, R-20, AC-8.1, AC-8.2).
"""

import html as html_lib
import re

import pytest

from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=12)


def _niveles(contenido: str) -> list[tuple[str, str]]:
    ruta = re.search(
        r'<nav aria-label="[^"]*" class="ruta-navegacion[^"]*">(.*?)</nav>', contenido, re.S
    )
    assert ruta, "sin ruta de navegación"
    niveles = []
    for li in re.findall(r"<li>(.*?)</li>", ruta.group(1), re.S):
        enlace = re.search(r'<a href="([^"]*)"[^>]*>(.*?)</a>', li, re.S)
        if enlace:
            niveles.append((html_lib.unescape(enlace.group(2)).strip(), enlace.group(1)))
        else:
            texto = re.sub(r"<[^>]+>", "", li)
            niveles.append((html_lib.unescape(texto).strip(), ""))
    return niveles


def _destinos(escenario) -> list[str]:
    n = escenario["listo"]
    return [
        "/administracion/concursos/",
        f"/administracion/concursos/{n}/",
        f"/administracion/concursos/{n}/modificar/",
        f"/administracion/concursos/{n}/historial/",
        f"/administracion/concursos/{n}/eliminar/",
        "/administracion/concursos/nuevo/",
        "/administracion/cargas/",
        "/administracion/extracciones/",
        "/administracion/permisos/",
    ]


def test_h1_igual_al_ultimo_nivel_y_volver_al_anterior(cliente_admin, escenario):
    for ruta in _destinos(escenario):
        contenido = cliente_admin.get(ruta).content.decode()
        niveles = _niveles(contenido)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", contenido, re.S)
        if "data-confirmacion" not in contenido:  # las confirmaciones titulan con su pregunta
            assert (
                h1
                and html_lib.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() == niveles[-1][0]
            ), ruta
        volver = re.search(
            r'<a data-volver href="([^"]*)"[^>]*>.*?<span>(.*?)</span></a>', contenido, re.S
        )
        assert volver, ruta
        anterior_texto, anterior_href = niveles[-2]
        assert html_lib.unescape(volver.group(2)) == anterior_texto, ruta
        assert volver.group(1).split("?")[0] == anterior_href.split("?")[0], ruta


def test_la_entrada_es_el_primer_nivel(cliente_admin):
    contenido = cliente_admin.get("/administracion/").content.decode()
    assert [t for t, _ in _niveles(contenido)] == ["Administración"]
    assert "data-volver" not in contenido
