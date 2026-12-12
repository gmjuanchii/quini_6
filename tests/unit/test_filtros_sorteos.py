"""[004] RN-21, FR-031, FR-032, AC-6.8, R-21: validación de los filtros de "Administrar sorteos"."""

from datetime import date

import pytest

from dominio.filtros_sorteos import (
    NO_PUBLICADO,
    TODOS,
    ErroresFiltros,
    FiltrosSorteos,
    leer_filtros,
)
from dominio.revision_sorteo import SituacionRevision

ANIOS = (2023, 2024)


def test_sin_parametros_solo_el_estado_no_publicados():
    """[004] D-24: sin parámetros se aplica "No publicados", que no va en la dirección."""
    filtros = leer_filtros({}, ANIOS)
    assert filtros == FiltrosSorteos() and filtros.estado == NO_PUBLICADO
    assert not filtros.vacio and filtros.aplicados == 1
    assert filtros.a_parametros() == {}


def test_estado_todos_quita_el_filtro_por_defecto():
    """[004] D-24: ``estado=todos`` no cuenta como filtro y se conserva en la dirección."""
    filtros = leer_filtros({"estado": "todos"}, ANIOS)
    assert filtros.estado == TODOS
    assert filtros.vacio and filtros.aplicados == 0 and filtros.resumen() == []
    assert filtros.a_parametros() == {"estado": "todos"}


def test_cada_filtro_valido_se_normaliza():
    filtros = leer_filtros(
        {
            "anio": "2024",
            "numero_desde": "3200",
            "numero_hasta": "3210",
            "fecha_desde": "01/03/2024",
            "fecha_hasta": "2024-03-31",
            "estado": "incompleto",
            "revision": "con_errores",
        },
        ANIOS,
    )
    assert filtros == FiltrosSorteos(
        anio=2024,
        numero_desde=3200,
        numero_hasta=3210,
        fecha_desde=date(2024, 3, 1),
        fecha_hasta=date(2024, 3, 31),
        estado="INCOMPLETO",
        revision=SituacionRevision.CON_ERRORES,
    )
    assert filtros.aplicados == 7
    assert filtros.a_parametros() == {
        "anio": "2024",
        "numero_desde": "3200",
        "numero_hasta": "3210",
        "fecha_desde": "2024-03-01",
        "fecha_hasta": "2024-03-31",
        "estado": "incompleto",
        "revision": "con_errores",
    }


def test_mismo_numero_en_los_dos_campos_es_valido():
    """AC-6.3."""
    filtros = leer_filtros({"numero_desde": "3205", "numero_hasta": "3205"}, ANIOS)
    assert filtros.numero_desde == filtros.numero_hasta == 3205


@pytest.mark.parametrize(
    ("parametros", "campo", "clave"),
    [
        ({"anio": "2019"}, "anio", "listado.anio_invalido"),
        ({"anio": "dos mil"}, "anio", "listado.anio_invalido"),
        ({"numero_desde": "abc"}, "numero_desde", "listado.numero_invalido"),
        ({"numero_hasta": "-3"}, "numero_hasta", "listado.numero_invalido"),
        ({"numero_hasta": "0"}, "numero_hasta", "listado.numero_invalido"),
        ({"fecha_desde": "31/02/2024"}, "fecha_desde", "listado.fecha_invalida"),
        ({"fecha_hasta": "2024-13-01"}, "fecha_hasta", "listado.fecha_invalida"),
        ({"estado": "publicado"}, "estado", "listado.opcion_invalida"),
        ({"revision": "todo"}, "revision", "listado.opcion_invalida"),
        ({"numero_desde": "3300", "numero_hasta": "3200"}, "numero_desde", "listado.numero_rango"),
        (
            {"fecha_desde": "2024-05-01", "fecha_hasta": "2024-04-01"},
            "fecha_desde",
            "listado.fecha_rango",
        ),
    ],
)
def test_filtro_invalido_se_informa_junto_al_campo(parametros, campo, clave):
    resultado = leer_filtros(parametros, ANIOS)
    assert isinstance(resultado, ErroresFiltros)
    assert resultado.por_campo == {campo: clave}


def test_con_un_filtro_invalido_no_se_aplica_ninguno():
    """FR-032: los válidos tampoco se aplican; se conserva lo escrito para volver a mostrarlo."""
    resultado = leer_filtros({"anio": "2024", "numero_desde": "x"}, ANIOS)
    assert isinstance(resultado, ErroresFiltros)
    assert resultado.valores == {"anio": "2024", "numero_desde": "x"}


def test_parametros_desconocidos_y_vacios_se_ignoran():
    filtros = leer_filtros({"pagina": "3", "orden": "x", "anio": "", "estado": " "}, ANIOS)
    assert filtros == FiltrosSorteos()  # D-24: solo el estado por defecto


def test_valores_repetidos_toman_el_ultimo():
    filtros = leer_filtros({"anio": ["2023", "2024"]}, ANIOS)
    assert filtros.anio == 2024


def test_resumen_de_los_filtros_aplicados():
    """AC-6.6: "Filtros: año 2024 · revisión: con errores bloqueantes"."""
    filtros = FiltrosSorteos(anio=2024, estado=TODOS, revision=SituacionRevision.CON_ERRORES)
    assert filtros.resumen() == [
        ("listado.resumen_anio", {"anio": 2024}),
        ("listado.resumen_revision", {"revision": SituacionRevision.CON_ERRORES}),
    ]


def test_el_modulo_no_importa_django():
    import ast
    from pathlib import Path

    for modulo in ("filtros_sorteos.py", "revision_sorteo.py"):
        arbol = ast.parse((Path("dominio") / modulo).read_text(encoding="utf-8"))
        nombres = {
            n.module if isinstance(n, ast.ImportFrom) else a.name
            for n in ast.walk(arbol)
            if isinstance(n, ast.Import | ast.ImportFrom)
            for a in (n.names if isinstance(n, ast.Import) else [n])
        }
        assert not any(str(n).split(".")[0] in ("django", "resultados", "cargas") for n in nombres)
