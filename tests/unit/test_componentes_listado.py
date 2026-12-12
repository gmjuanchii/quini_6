"""[004] contracts/componentes.md § 4.1 (T145, T160): marcado de los filtros de "Administrar
sorteos" e ``InsigniaRevision`` en Django (el mismo que los componentes de React).

[005] T097: ``FiltrosSorteos`` pasó a ser el componente común ``Filtros`` (``ui/_filtros.html``,
RN-03): tres grupos con leyenda, "Filtros (n)" y abierto solo con un error; los aplicados se ven en
la barra de resultados (RN-04) y ya no como resumen de texto."""

import re

import pytest
from django.template.loader import render_to_string

from dominio.filtros_sorteos import TODOS, ErroresFiltros, FiltrosSorteos
from dominio.revision_sorteo import RevisionSorteo, SituacionRevision
from resultados.consultas import vista_revision
from resultados.views_admin import _formulario_filtros


def _filtros(filtros_o_errores):
    return render_to_string(
        "ui/_filtros.html",
        {"filtros": _formulario_filtros(filtros_o_errores, [2024, 2023])},
    )


def test_formulario_de_filtros_plegado_sin_filtros():
    html = _filtros(FiltrosSorteos(estado=TODOS))
    assert re.search(r'<details class="filtros" data-filtros>', html)
    assert ">Filtros (0)</summary>" in html
    assert '<option value="todos" selected>Todos</option>' in html
    leyendas = re.findall(r"<legend>(.*?)</legend>", html)
    assert leyendas == ["Sorteo", "Fecha del sorteo", "Situación"]
    assert '<form method="get"' in html and 'role="search" aria-label="Filtrar sorteos"' in html
    for etiqueta in ("Año", "Número desde", "Número hasta", "Fecha desde", "Fecha hasta"):
        assert f">{etiqueta}</label>" in html
    assert ">Estado</label>" in html and ">Revisión</label>" in html
    assert html.count('inputmode="numeric"') == 2
    assert html.count('type="date"') == 2 and "showPicker" not in html
    assert ">Aplicar filtros</span></button>" in html


def test_por_defecto_estado_no_publicados():
    """[004] D-24: la opción vacía de "Estado" es "No publicados" y cuenta como filtro."""
    html = _filtros(FiltrosSorteos())
    assert ">Filtros (1)</summary>" in html
    assert '<option value="">No publicados</option>' in html
    assert '<option value="todos">Todos</option>' in html


def test_con_filtros_cuenta_los_aplicados_y_sigue_plegado():
    html = _filtros(FiltrosSorteos(anio=2024, estado=TODOS, revision=SituacionRevision.CON_ERRORES))
    assert re.search(r'<details class="filtros" data-filtros>', html)  # sin error: plegado
    assert ">Filtros (2)</summary>" in html
    assert '<option value="2024" selected>' in html
    assert '<option value="con_errores" selected>' in html


def test_errores_junto_al_campo():
    html = _filtros(ErroresFiltros({"numero_desde": "listado.numero_rango"}, {"numero_desde": "9"}))
    assert re.search(r"<details[^>]*open>", html)
    assert 'aria-invalid="true" aria-describedby="filtro-numero_desde_error"' in html
    assert 'id="filtro-numero_desde_error"' in html
    assert "El número desde no puede ser mayor que el número hasta" in html
    assert 'value="9"' in html


def test_valores_escapados():
    html = _filtros(
        ErroresFiltros(
            {"numero_desde": "listado.numero_invalido"}, {"numero_desde": '"><script>x</script>'}
        )
    )
    assert "<script>x</script>" not in html


@pytest.mark.parametrize(
    ("situacion", "bloques", "texto", "variante"),
    [
        (SituacionRevision.CON_ERRORES, 2, "Con errores bloqueantes: 2 bloques", "danger"),
        (
            SituacionRevision.PUBLICACION_INDIVIDUAL,
            1,
            "Requiere publicación individual: 1 bloque",
            "warning",
        ),
        (SituacionRevision.CON_ADVERTENCIAS, 3, "Con advertencias: 3 bloques", "warning"),
        (SituacionRevision.LISTO, 8, "Listo para publicar: 8 bloques", "success"),
        (SituacionRevision.SIN_PENDIENTES, 0, "Sin pendientes", "neutral"),
    ],
)
def test_insignia_de_revision(situacion, bloques, texto, variante):
    """AC-7.1: icono decorativo + texto completo; nunca solo color."""
    html = render_to_string(
        "ui/_insignia_revision.html", {"r": vista_revision(RevisionSorteo(situacion, bloques))}
    )
    assert f"<span>{texto}</span>" in html
    assert 'aria-hidden="true"' in html
    assert f"bg-{variante}-soft" in html
