"""[004] FR-005, AC-3.5, contracts/componentes.md § 1: RutaNavegacion de Django (T009)."""

import re

from django.template import Context, Template


def _render(texto: str, **contexto) -> str:
    return Template("{% load ui %}" + texto).render(Context(contexto))


NIVELES = [
    ("adm.titulo", "/administracion/"),
    ("adm.opcion_sorteos", "/administracion/concursos/"),
    ("carga.titulo", None),
]


def test_nav_con_nombre_accesible_y_lista():
    salida = _render("{% ruta_navegacion niveles %}", niveles=NIVELES)
    assert re.search(r'<nav[^>]*aria-label="Ruta de navegación"', salida)
    assert salida.count("<ol") == 1
    assert salida.count("<li") == 3


def test_niveles_anteriores_son_enlaces_y_el_ultimo_es_la_pagina_actual():
    salida = _render("{% ruta_navegacion niveles %}", niveles=NIVELES)
    assert '<a href="/administracion/"' in salida
    assert '<a href="/administracion/concursos/"' in salida
    assert salida.count("<a ") == 2
    assert re.search(r'<span[^>]*aria-current="page"[^>]*>Cargar sorteo</span>', salida)
    assert ">Administración</a>" in salida and ">Administrar sorteos</a>" in salida


def test_separadores_ocultos_al_lector():
    salida = _render("{% ruta_navegacion niveles %}", niveles=NIVELES)
    separadores = re.findall(r'<span[^>]*aria-hidden="true"[^>]*>›</span>', salida)
    assert len(separadores) == 2


def test_un_solo_nivel():
    salida = _render('{% ruta_navegacion "adm.titulo" %}')
    assert salida.count("<li") == 1 and "<a " not in salida
    assert 'aria-current="page"' in salida and "›" not in salida


def test_niveles_por_pares_en_la_plantilla():
    salida = _render(
        '{% ruta_navegacion "adm.titulo" "/administracion/" actual %}',
        actual="Carga del 01/10/2026",
    )
    assert '<a href="/administracion/"' in salida
    assert re.search(r'aria-current="page"[^>]*>Carga del 01/10/2026<', salida)


def test_valores_escapados():
    salida = _render("{% ruta_navegacion niveles %}", niveles=[("<b>x</b>", '/a/"b')])
    assert "<b>x</b>" not in salida and "&lt;b&gt;x&lt;/b&gt;" in salida
    assert '"b"' not in salida


def test_se_parte_en_varias_lineas():
    salida = _render("{% ruta_navegacion niveles %}", niveles=NIVELES)
    assert "flex-wrap" in salida


def test_005_la_ruta_del_encabezado_es_la_misma():
    """[005] T132, R-20: PageHeader deriva la ruta de sus niveles: los anteriores son enlaces, el
    último no lo es y lleva aria-current="page"; "Volver" apunta al penúltimo."""
    salida = _render("{% encabezado_pagina niveles %}", niveles=NIVELES)
    ruta = salida[salida.index("<nav") : salida.index("</nav>")]
    assert ruta.count("<a ") == 2
    assert re.search(r'<span[^>]*aria-current="page"[^>]*>Cargar sorteo</span>', ruta)
    assert re.search(r'<a data-volver href="/administracion/concursos/"', salida)
    assert re.search(r"<h1[^>]*>Cargar sorteo</h1>", salida)
