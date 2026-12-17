"""[004] R-21, AC-6.7 (T148): "Volver a sorteos" solo acepta rutas propias del listado."""

import pytest

from quini6.navegacion import ruta_volver, seccion_de, volver_a_simulacion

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


@pytest.mark.parametrize(
    ("ruta", "seccion"),
    [
        ("/", "resultados"),
        ("/resultados/3420/", "resultados"),
        ("/estadisticas/", "estadisticas"),
        ("/simulacion/", "simulacion"),  # [006] R-08
        ("/mis-jugadas/", "jugadas"),
        ("/administracion/concursos/", "administracion"),
        ("/ingresar/", None),
    ],
)
def test_seccion_de(ruta, seccion):
    """[003] AC-5.1: la sección activa sale del prefijo de la dirección."""
    assert seccion_de(ruta) == seccion



# 16/12/2026: "← Simulación" desde el detalle de un sorteo abierto en la tabla de premios.
SIM = "/simulacion/?n1=04&n2=08&n3=13&n4=22&n5=32&n6=45"
COMBINACION = (4, 8, 13, 22, 32, 45)


@pytest.mark.parametrize(
    ("valor", "numeros"),
    [
        (SIM, COMBINACION),
        (f"{SIM}&desde=2020-01-01&pagina=2", COMBINACION),
        ("/simulacion/?n1=45&n2=4&n3=8&n4=13&n5=22&n6=32", (45, 4, 8, 13, 22, 32)),  # su orden
    ],
)
def test_volver_a_simulacion_acepta_una_consulta_valida(valor, numeros):
    assert volver_a_simulacion(valor) == (valor, numeros)


@pytest.mark.parametrize(
    "valor",
    [
        None,
        "",
        "/simulacion/",  # sin consulta
        "/simulacion/?n1=04&n2=04&n3=13&n4=22&n5=32&n6=45",  # repetido
        "/simulacion/?n1=04&n2=08&n3=13&n4=22&n5=32&n6=99",  # fuera de rango
        f"{SIM}&desde=2021-01-01&hasta=2020-01-01",  # período invertido
        "/estadisticas/?n1=04&n2=08&n3=13&n4=22&n5=32&n6=45",
        f"//otro.sitio{SIM}",
        f"https://otro.sitio{SIM}",
        f"{SIM}\r\nSet-Cookie: x",
    ],
)
def test_volver_a_simulacion_rechaza_lo_demas(valor):
    assert volver_a_simulacion(valor) is None
