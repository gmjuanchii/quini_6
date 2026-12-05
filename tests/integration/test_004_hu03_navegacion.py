"""[004] HU-03: Administración en dos niveles (T076). AC-3.1 a AC-3.6, FR-001 a FR-005."""

import re

import pytest
from django.test import Client

from dominio.mensajes import MENSAJES
from tests.fabricas import crear_concurso

pytestmark = pytest.mark.django_db

SIN_PERMISO = "Sin permisos para acceder a esta sección"


def _html(cliente, ruta: str) -> str:
    r = cliente.get(ruta)
    assert r.status_code == 200, (ruta, r.status_code)
    return r.content.decode()


def _ruta_navegacion(html: str) -> list[str]:
    nav = re.search(r'<nav aria-label="Ruta de navegación".*?</nav>', html, re.S)
    assert nav, "no está la ruta de navegación"
    return [
        re.sub(r"<[^>]+>|›", "", li).strip()
        for li in re.findall(r"<li.*?</li>", nav.group(0), re.S)
    ]


def test_el_enlace_del_encabezado_apunta_a_la_entrada(cliente_admin, cliente_a, client):
    assert 'href="/administracion/"' in _html(cliente_admin, "/resultados/")
    assert 'href="/administracion/"' not in _html(cliente_a, "/resultados/")
    assert 'href="/administracion/"' not in _html(client, "/resultados/")


def test_entrada_con_dos_tarjetas(cliente_admin):
    html = _html(cliente_admin, "/administracion/")
    # [005] ui/patrones.md § 5.4: el título es el enlace (cubre la tarjeta, FR-007).
    tarjetas = re.findall(r'<a href="([^"]+)" class="tarjeta-opcion__enlace', html)
    assert tarjetas == ["/administracion/concursos/", "/administracion/permisos/"]
    assert re.search(r"<h2[^>]*><a[^>]*>Administrar sorteos</a></h2>", html)
    assert re.search(r"<h2[^>]*><a[^>]*>Administrar permisos</a></h2>", html)
    assert 'aria-describedby="opcion-sorteos-ayuda"' in html
    assert "Cargar, revisar y publicar sorteos" in html
    assert _ruta_navegacion(html) == ["Administración"]


def test_administrar_sorteos_con_dos_botones_iguales(cliente_admin):
    html = _html(cliente_admin, "/administracion/concursos/")
    assert re.search(r"<h1[^>]*>Administrar sorteos</h1>", html)
    # [005] R-12, AC-5.1: en el encabezado de la página, la misma variante (secundario) en los dos.
    extraer = re.search(
        r'<a href="/administracion/extracciones/" data-variante="(\w+)" class="([^"]+)">'
        r"<span>Extraer sorteo</span></a>",
        html,
    )
    cargar = re.search(
        r'<a href="/administracion/cargas/" data-variante="(\w+)" class="([^"]+)">'
        r"<span>Cargar sorteo</span></a>",
        html,
    )
    assert extraer and cargar and extraer.groups() == cargar.groups()
    assert extraer.group(1) == "secundario"
    assert "Extracción histórica de sorteos" not in html
    assert _ruta_navegacion(html) == ["Administración", "Administrar sorteos"]


@pytest.mark.parametrize(
    ("ruta", "niveles"),
    [
        (
            "/administracion/extracciones/",
            ["Administración", "Administrar sorteos", MENSAJES["ext.titulo"]],  # [005] RN-12
        ),
        ("/administracion/cargas/", ["Administración", "Administrar sorteos", "Cargar sorteo"]),
        (
            "/administracion/concursos/nuevo/",
            ["Administración", "Administrar sorteos", "Cargar sorteo", "Cargar a mano"],
        ),
        (
            "/administracion/concursos/3420/",
            ["Administración", "Administrar sorteos", "Sorteo N.º 3420"],
        ),
        (
            "/administracion/concursos/3420/historial/",
            # [005] RN-12, § 4.6: el último nivel nombra el destino como su título.
            [
                "Administración",
                "Administrar sorteos",
                "Sorteo N.º 3420",
                "Historial de cambios del sorteo N.º 3420",
            ],
        ),
        (
            "/administracion/concursos/3420/revancha/premios/",
            ["Administración", "Administrar sorteos", "Sorteo N.º 3420", "Premios de REVANCHA"],
        ),
    ],
)
def test_ruta_de_navegacion_en_cada_pantalla(cliente_admin, ruta, niveles):
    from datetime import date

    crear_concurso(3420, date(2026, 10, 1))
    html = _html(cliente_admin, ruta)
    assert _ruta_navegacion(html) == niveles
    assert 'aria-current="page"' in html


def test_los_enlaces_volver_siguen(cliente_admin):
    assert "data-volver" in _html(cliente_admin, "/administracion/extracciones/")


@pytest.mark.parametrize("ruta", ["/administracion/", "/administracion/cargas/"])
def test_acceso_negado(cliente_a, ruta):
    assert Client().get(ruta)["Location"].startswith("/ingresar/")
    r = cliente_a.get(ruta)
    assert r.status_code == 403 and SIN_PERMISO in r.content.decode()
