"""[004] R-21, AC-6.7 (T148): "Volver a sorteos" solo acepta rutas propias del listado."""

import pytest

from quini6.navegacion import ruta_volver

LISTADO = "/administracion/concursos/"


@pytest.mark.parametrize(
    "valor",
    [
        "/administracion/concursos/",
        "/administracion/concursos/?anio=2024&pagina=2",
        "/administracion/concursos/?fecha_desde=2024-03-01&revision=con_errores",
    ],
)
def test_acepta_la_direccion_del_listado(valor):
    assert ruta_volver(valor) == valor


@pytest.mark.parametrize(
    "valor",
    [
        None,
        "",
        "https://otro.sitio/administracion/concursos/",
        "//otro.sitio/administracion/concursos/",
        "/administracion/concursos//otro.sitio",
        "/administracion/permisos/",
        "/administracion/concursos/../permisos/",
        "/administracion/concursos/\\otro",
        "/administracion/concursos/\r\nSet-Cookie: x",
        "javascript:alert(1)",
        "/",
    ],
)
def test_rechaza_lo_demas(valor):
    assert ruta_volver(valor) == LISTADO
