"""[005] HU-05 (T086): filtros aplicados que se quitan de a uno (RN-04, R-05, data-model.md § 3)."""

from django.http import QueryDict

from quini6.tablas import FiltroAplicado, filtros_aplicados, paginar

ROTULOS = {
    "anio": "Año",
    "numero_desde": "Número desde",
    "fecha_desde": "Fecha desde",
    "fecha_hasta": "Fecha hasta",
    "revision": "Revisión",
}


def test_uno_por_filtro_valido_en_el_orden_del_formulario():
    parametros = QueryDict("revision=listo&anio=2026&fecha_desde=2026-03-01&pagina=3&orden=-numero")
    aplicados = filtros_aplicados(
        parametros,
        ROTULOS,
        {"anio": "2026", "fecha_desde": "01/03/2026", "revision": "Listo para publicar"},
    )
    assert [f.texto for f in aplicados] == [
        "Año: 2026",
        "Fecha desde: 01/03/2026",
        "Revisión: Listo para publicar",
    ]
    anio = aplicados[0]
    assert anio == FiltroAplicado(
        "anio", "Año: 2026", "?revision=listo&fecha_desde=2026-03-01&orden=-numero"
    )


def test_quitar_el_unico_filtro_deja_la_direccion_sin_parametros():
    aplicados = filtros_aplicados(QueryDict("anio=2026&pagina=2"), ROTULOS, {"anio": "2026"})
    assert aplicados[0].quitar == ""


def test_desde_y_hasta_del_mismo_grupo_son_elementos_propios():
    parametros = QueryDict("fecha_desde=2026-03-01&fecha_hasta=2026-03-31")
    valores = {"fecha_desde": "01/03/2026", "fecha_hasta": "31/03/2026"}
    aplicados = filtros_aplicados(parametros, ROTULOS, valores)
    assert [f.campo for f in aplicados] == ["fecha_desde", "fecha_hasta"]
    assert aplicados[0].quitar == "?fecha_hasta=2026-03-31"


def test_un_filtro_invalido_no_aparece():
    # El año "20x6" no es válido: quien llama no le da valor visible ([004] AC-6.8).
    aplicados = filtros_aplicados(
        QueryDict("anio=20x6&revision=listo"), ROTULOS, {"revision": "Listo"}
    )
    assert [f.campo for f in aplicados] == ["revision"]


def test_la_pagina_informa_su_primer_y_ultimo_elemento():
    pagina = paginar(list(range(45)), 3)
    assert (pagina.desde, pagina.hasta) == (41, 45)
    vacia = paginar([], 1)
    assert (vacia.desde, vacia.hasta) == (0, 0)
