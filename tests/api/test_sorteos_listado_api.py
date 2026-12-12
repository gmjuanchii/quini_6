"""[004] contracts/api.md § 5 (T144, T161): ``GET /api/v1/admin/sorteos/listado/``.

Listado filtrado y paginado (50 por página) con la situación de revisión; ``GET /admin/sorteos/``
sigue igual (R-26).
"""

import pytest
from django.test import Client

from tests.fabricas import crear_escenario_listado, crear_usuario

pytestmark = pytest.mark.django_db
API = "/api/v1/admin/sorteos/listado/"


@pytest.fixture
def cliente(db):
    cliente = Client()
    cliente.force_login(crear_usuario("admin@listado.local", admin=True))
    return cliente


@pytest.fixture
def escenario(cliente):
    return crear_escenario_listado(cantidad=120)


def test_primera_pagina(cliente, escenario):
    respuesta = cliente.get(API, {"estado": "todos"})
    assert respuesta.status_code == 200
    assert "no-store" in respuesta["Cache-Control"]
    datos = respuesta.json()
    pagina = datos["pagina"]
    assert (pagina["pagina"], pagina["paginas"], pagina["total"]) == (1, 3, 120)
    assert (pagina["desde"], pagina["hasta"]) == (1, 50)
    assert len(pagina["elementos"]) == 50
    assert datos["filtros"]["aplicados"] == 0 and datos["filtros"]["resumen_texto"] == ""
    assert datos["filtros"]["estado"] == "todos" and datos["filtros"]["aplicados_lista"] == []
    assert [o["valor"] for o in datos["opciones"]["estados"]] == [
        "todos",
        "sin_resultados",
        "incompleto",
        "completo",
    ]
    assert datos["opciones"]["anios"] == [2024, 2023]
    assert [o["valor"] for o in datos["opciones"]["revisiones"]] == [
        "con_errores",
        "individual",
        "con_advertencias",
        "listo",
        "sin_pendientes",
    ]
    elemento = pagina["elementos"][0]
    assert elemento["acciones"] == ["ver", "eliminar"]
    assert set(elemento["revision"]) == {"situacion", "texto", "bloques", "clase", "icono"}


def test_d_24_por_defecto_no_publicados(cliente, escenario):
    """[004] D-24: sin ``estado``, solo los no publicados, con su filtro aplicado."""
    from resultados.consultas import es_no_publicado, resumen_por_bloque
    from resultados.models import Concurso

    datos = cliente.get(API).json()
    resumenes = resumen_por_bloque(Concurso.objects.values_list("id", flat=True))
    esperados = sum(1 for r in resumenes.values() if es_no_publicado(r))
    assert 0 < datos["pagina"]["total"] == esperados < 120
    filtros = datos["filtros"]
    assert filtros["estado"] is None and filtros["aplicados"] == 1
    assert filtros["aplicados_lista"] == [
        {"campo": "estado", "texto": "Estado: No publicados", "quitar": "?estado=todos"}
    ]


def test_filtros_y_resumen(cliente, escenario):
    datos = cliente.get(API, {"anio": "2024", "revision": "con_errores"}).json()
    numeros = {e["numero"] for e in datos["pagina"]["elementos"]}
    assert numeros == {escenario["observado"], escenario["sin_fuente"]}
    assert datos["filtros"]["anio"] == 2024 and datos["filtros"]["revision"] == "con_errores"
    assert datos["filtros"]["resumen_texto"] == (
        "Filtros: año 2024 · estado: no publicados · revisión: con errores bloqueantes"
    )
    situaciones = {e["revision"]["situacion"] for e in datos["pagina"]["elementos"]}
    assert situaciones == {"CON_ERRORES"}


def test_fechas_en_aaaa_mm_dd(cliente, escenario):
    datos = cliente.get(API, {"fecha_desde": "01/03/2024", "fecha_hasta": "2024-03-31"}).json()
    assert datos["filtros"]["fecha_desde"] == "2024-03-01"
    assert datos["filtros"]["fecha_hasta"] == "2024-03-31"


def test_pagina_fuera_de_rango_es_la_ultima(cliente, escenario):
    pagina = cliente.get(API, {"pagina": "999", "estado": "todos"}).json()["pagina"]
    assert pagina["pagina"] == 3 and (pagina["desde"], pagina["hasta"]) == (101, 120)


def test_filtros_invalidos_422_por_campo(cliente, escenario):
    respuesta = cliente.get(API, {"numero_desde": "3300", "numero_hasta": "3200", "anio": "1990"})
    assert respuesta.status_code == 422
    problema = respuesta.json()
    errores = {e["campo"]: e["codigo"] for e in problema["errores"]}
    assert errores == {"numero_desde": "listado.numero_rango", "anio": "listado.anio_invalido"}
    assert problema["opciones"]["anios"] == [2024, 2023]


def test_panel_con_la_situacion_de_revision(cliente, escenario):
    """[004] AC-7.5 (T161): ``PanelSorteo.revision``."""
    datos = cliente.get(f"/api/v1/admin/sorteos/{escenario['perdida']}/").json()
    assert datos["revision"]["situacion"] == "PUBLICACION_INDIVIDUAL"
    assert datos["revision"]["texto"] == "Requiere publicación individual: 1 bloque"


def test_la_operacion_anterior_no_cambia(cliente, escenario):
    respuesta = cliente.get("/api/v1/admin/sorteos/")
    assert respuesta.status_code == 200
    assert isinstance(respuesta.json(), list) and len(respuesta.json()) == 120


def test_acceso(client, escenario):
    assert client.get(API).status_code == 401
    client.force_login(crear_usuario("comun@listado.local"))
    assert client.get(API).status_code == 403


# -- [005] HU-10 (T138): GET /sorteos/ pagina de a 20 (contracts/api.md § 2.3) --------------------


PUBLICO = "/api/v1/sorteos/"


def test_005_listado_publico_en_paginas_de_20(client, escenario_105):
    primera = client.get(PUBLICO)
    assert primera.status_code == 200 and "no-cache" in primera["Cache-Control"]
    datos = primera.json()
    assert (datos["pagina"], datos["paginas"], datos["total"]) == (1, 6, 105)
    assert (
        len(datos["elementos"]) == 20 and not datos["tiene_anterior"] and datos["tiene_siguiente"]
    )
    segunda = client.get(f"{PUBLICO}?pagina=2").json()
    assert (segunda["desde"], segunda["hasta"], segunda["tiene_anterior"]) == (21, 40, True)
    ultima = client.get(f"{PUBLICO}?pagina=6").json()
    assert len(ultima["elementos"]) == 5 and not ultima["tiene_siguiente"]
    for invalida in ("0", "abc"):
        assert client.get(f"{PUBLICO}?pagina={invalida}").json()["pagina"] == 1
    assert client.get(f"{PUBLICO}?pagina=99").json()["pagina"] == 6
    # Más recientes primero, sin repetir entre páginas.
    numeros = [
        s["numero"]
        for p in range(1, 7)
        for s in client.get(f"{PUBLICO}?pagina={p}").json()["elementos"]
    ]
    assert len(set(numeros)) == 105


@pytest.mark.parametrize("cantidad", [0, 1])
def test_005_listado_publico_con_0_y_1_sorteo(client, cantidad):
    if cantidad:
        crear_escenario_listado(cantidad=1, especiales=False)
    datos = client.get(PUBLICO).json()
    assert (datos["pagina"], datos["paginas"], datos["total"]) == (1, 1, cantidad)


@pytest.fixture
def escenario_105(db):
    return crear_escenario_listado(cantidad=105, especiales=False)
