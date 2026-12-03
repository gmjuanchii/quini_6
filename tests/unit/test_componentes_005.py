"""[005] AC-2.3, FR-010, T033: los componentes nuevos de Django tienen el mismo rol, nombre
accesible, orden y atributos que sus pares de React (frontend/src/components/*.test.tsx, mismos
datos): PageHeader, BarraResultados, FiltroAplicado, ListaDatos, Confirmacion y SeccionDetalle.
"""

import re

from django.template import Context, Template

from dominio.mensajes import MENSAJES


def _render(texto: str, **contexto) -> str:
    return Template("{% load ui %}" + texto).render(Context(contexto))


def _limpio(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def test_page_header_ruta_volver_y_titulo():
    html = _render(
        '{% encabezado_pagina "adm.titulo" "/administracion/" "adm.opcion_sorteos" '
        '"/administracion/concursos/" "Sorteo N.º 3319" %}'
    )
    ruta = re.search(r'<nav aria-label="Ruta de navegación".*?</nav>', html, re.S).group(0)
    assert re.search(r'<span aria-current="page"[^>]*>Sorteo N.º 3319</span>', ruta)
    volver = re.search(r"<a data-volver[^>]*>.*?</a>", html, re.S).group(0)
    assert 'href="/administracion/concursos/"' in volver
    assert _limpio(volver) == MENSAJES["adm.opcion_sorteos"]
    assert 'aria-hidden="true"' in volver  # la flecha es decorativa
    assert re.search(r'<h1 class="m-0[^"]*">Sorteo N.º 3319</h1>', html)


def test_page_header_sin_ruta_conserva_volver_y_acciones_en_orden():
    html = _render(
        '{% encabezado_pagina "nav.resultados" "/resultados/" "Sorteo N.º 1" con_ruta=False '
        "acciones=acciones %}",
        acciones=[{"texto": "A", "href": "/a/"}, {"texto": "B", "href": "/b/"}],
    )
    assert "Ruta de navegación" not in html
    assert re.search(r'<a data-volver href="/resultados/"', html)
    assert [a for a in re.findall(r'href="(/[ab]/)"', html)] == ["/a/", "/b/"]
    assert html.count('data-variante="secundario"') == 2


def test_barra_resultados_sin_y_con_filtros():
    sin = _render('{% include "ui/_barra_resultados.html" with rango="Sorteos 1 a 12 de 12" %}')
    assert re.search(r'<p class="m-0 font-medium" role="status">Sorteos 1 a 12 de 12</p>', sin)
    assert "<ul" not in sin
    con = _render(
        '{% componente "ui/_barra_resultados.html" rango="Sorteos 1 a 12 de 12" '
        'aplicados=aplicados quitar_todos="/administracion/concursos/" %}'
        '<button type="submit">Publicar los 12 sorteos filtrados</button>{% endcomponente %}',
        aplicados=[{"texto": "Año: 2026", "quitar": "?revision=listo"}],
    )
    lista = MENSAJES["filtro.lista"]
    assert f'<ul class="m-0 flex list-none flex-wrap gap-2 p-0" aria-label="{lista}">' in con
    assert re.search(r'<a href="/administracion/concursos/"[^>]*>.*?Quitar filtros', con, re.S)
    assert "Publicar los 12 sorteos filtrados</button>" in con


def test_filtro_aplicado_nombre_con_el_texto_visible_primero():
    html = _render(
        '{% include "ui/_filtro_aplicado.html" with f=f %}',
        f={"texto": "Año: 2026", "quitar": "?revision=listo"},
    )
    assert 'href="?revision=listo"' in html
    assert 'aria-label="Año: 2026, quitar filtro"' in html
    assert _limpio(html) == "Año: 2026"
    assert re.search(r"<span>Año: 2026</span><svg[^>]*aria-hidden=\"true\"", html)


def test_lista_datos_en_linea_y_contenido_de_usuario():
    html = _render(
        '{% include "ui/_lista_datos.html" with datos=datos en_linea=True %}',
        datos=[
            {"rotulo": "Fecha", "valor": "28/11/2026"},
            {"rotulo": "Cuenta", "valor": "una.cuenta@e2e.local", "usuario": True},
        ],
    )
    assert 'class="lista-datos lista-datos--en-linea"' in html
    assert re.findall(r"<dt>([^<]+)</dt>", html) == ["Fecha", "Cuenta"]
    assert '<dd class="contenido-usuario">una.cuenta@e2e.local</dd>' in html


def test_seccion_detalle_nombrada_por_su_titulo():
    for nivel in (2, 3):
        html = _render(
            '{% componente "ui/_seccion.html" id="fuentes" titulo="Fuentes" nivel=nivel %}'
            "<p>contenido</p>{% endcomponente %}",
            nivel=nivel,
        )
        assert '<section class="seccion-detalle" aria-labelledby="fuentes"' in html
        assert f'<h{nivel} id="fuentes" class="m-0">Fuentes</h{nivel}>' in html
        assert "<p>contenido</p>" in html


def test_confirmacion_cancelar_primero_secundario_con_foco_inicial():
    html = _render(
        '{% componente "ui/_confirmacion.html" titulo="¿Eliminar el sorteo N.º 3319?" '
        "datos=datos consecuencia=consecuencia accion=accion "
        'cancelar="/administracion/concursos/3319/" '
        'accion_url="/administracion/concursos/3319/eliminar/" %}'
        '<input type="hidden" name="volver" value="/x/">{% endcomponente %}',
        datos=[{"rotulo": "Fecha", "valor": "28/11/2026"}],
        consecuencia={"variante": "danger", "texto": MENSAJES["eliminar.irreversible"]},
        accion={
            "texto": MENSAJES["eliminar.accion"],
            "variante": "destructivo",
            "icono": "trash-2",
        },
    )
    assert (
        '<h1 class="m-0 text-2xl" id="confirmacion-titulo">¿Eliminar el sorteo N.º 3319?</h1>'
        in html
    )
    cancelar = re.search(r"<a [^>]*data-cancelar[^>]*>[^<]*</a>", html).group(0)
    assert 'data-variante="secundario"' in cancelar and "autofocus" in cancelar
    accion = re.search(r'<button type="submit" data-variante="destructivo".*?</button>', html, re.S)
    assert accion and "<svg" in accion.group(0)
    assert html.index("data-cancelar") < html.index('type="submit"')
    assert '<input type="hidden" name="volver" value="/x/">' in html


def _filtros(abierto=False, error=""):
    return {
        "accion": "/administracion/concursos/",
        "aplicados": 2,
        "abierto": abierto,
        "grupos": [
            {
                "leyenda": MENSAJES["filtros.grupo_sorteo"],
                "campos": [
                    {
                        "nombre": "anio",
                        "etiqueta": MENSAJES["listado.anio"],
                        "tipo": "select",
                        "opciones": [("2026", "2026")],
                        "valor": "2026",
                    },
                    {
                        "nombre": "numero_desde",
                        "etiqueta": MENSAJES["listado.numero_desde"],
                        "tipo": "numero",
                        "error": error,
                    },
                ],
            },
        ],
    }


def test_filtros_plegados_con_grupos_y_aplicar_secundario():
    """[005] RN-03, T054: mismo marcado que frontend/src/components/filtros.tsx."""
    html = _render('{% include "ui/_filtros.html" with filtros=f %}', f=_filtros())
    assert re.search(r'<details class="filtros" data-filtros>', html)
    resumen = re.search(r"<summary[^>]*>([^<]+)</summary>", html).group(1)
    assert resumen == MENSAJES["listado.filtros_n"].format(n=2)
    assert f"<legend>{MENSAJES['filtros.grupo_sorteo']}</legend>" in html
    assert re.search(r'<form method="get"[^>]*role="search"', html)
    boton = re.search(r'<button[^>]*type="submit"[^>]*>', html).group(0)
    assert 'data-variante="secundario"' in boton
    assert '<option value="2026" selected>2026</option>' in html
    assert "onchange" not in html  # nunca envío automático (AC-5.7)


def test_filtros_abiertos_con_un_error_asociado_al_campo():
    html = _render(
        '{% include "ui/_filtros.html" with filtros=f %}',
        f=_filtros(abierto=True, error=MENSAJES["listado.numero_invalido"]),
    )
    assert '<details class="filtros" data-filtros open>' in html
    campo = re.search(r'<input[^>]*id="filtro-numero_desde"[^>]*>', html).group(0)
    assert (
        'aria-invalid="true"' in campo and 'aria-describedby="filtro-numero_desde_error"' in campo
    )
    assert 'id="filtro-numero_desde_error"' in html
