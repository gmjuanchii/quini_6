"""[004] HU-06 (T143): "Administrar sorteos" con páginas de 50 y filtros en la dirección.

AC-6.1 a AC-6.11, FR-030 a FR-032, RN-21. Formularios GET comunes: funciona sin scripts.
"""

import re
from urllib.parse import parse_qs, unquote, urlsplit

import pytest
from django.db import connection

from resultados.models import Concurso
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=120, anios=(2023, 2024))


def _html(cliente, consulta="", todos=True):
    """Con ``todos``, agrega ``estado=todos`` si la consulta no trae ``estado`` ([004] D-24): estas
    pruebas miden páginas y filtros sobre todos los sorteos, no solo los no publicados."""
    if todos and "estado=" not in consulta:
        consulta += ("&" if consulta else "?") + "estado=todos"
    respuesta = cliente.get(URL + consulta)
    assert respuesta.status_code == 200
    return respuesta.content.decode()


def _numeros(html):
    return [int(n) for n in re.findall(r'data-sorteo="(\d+)"', html)]


def test_primera_pagina_con_50_y_el_rango(cliente_admin, escenario):
    """AC-6.1: los 50 más recientes, "Sorteos 1 a 50 de 120" anunciado y la paginación."""
    html = _html(cliente_admin)
    numeros = _numeros(html)
    assert len(numeros) == 50
    esperado = list(
        Concurso.objects.order_by("-fecha_sorteo", "-numero").values_list("numero", flat=True)[:50]
    )
    assert numeros == esperado
    assert 'role="status">Sorteos 1 a 50 de 120</p>' in html  # [005] RN-04: BarraResultados
    assert 'aria-label="Paginación"' in html
    assert 'aria-current="page"' in html and "pagina=2" in html


def _rango(html):
    return re.search(r'role="status">([^<]*)</p>', html).group(1)


def test_d_24_por_defecto_solo_los_no_publicados(cliente_admin, escenario):
    """[004] D-24: sin ``estado`` se ven los sorteos con algún bloque sin publicar o pendiente,
    con el filtro aplicado "Estado: No publicados", que se quita hacia ``estado=todos``."""
    from resultados.consultas import es_no_publicado, resumen_por_bloque

    html = _html(cliente_admin, "?pagina=1", todos=False)
    resumenes = resumen_por_bloque(Concurso.objects.values_list("id", flat=True))
    no_publicados = {c.numero for c in Concurso.objects.all() if es_no_publicado(resumenes[c.id])}
    assert 0 < len(no_publicados) < 120
    assert f"de {len(no_publicados)}</p>" in _rango(html) + "</p>"
    assert set(_numeros(html)) <= no_publicados
    assert "<span>Estado: No publicados</span>" in html
    assert 'href="/administracion/concursos/?estado=todos"' in html  # quitar y "Quitar filtros"
    assert '<option value="" selected>' not in html and '<option value="">No publicados' in html


def test_ultima_pagina_y_pagina_fuera_de_rango(cliente_admin, escenario):
    """AC-6.10: una página mayor que la última muestra la última."""
    html = _html(cliente_admin, "?pagina=999")
    assert len(_numeros(html)) == 20
    assert "Sorteos 101 a 120 de 120" in html


def test_filtro_por_anio(cliente_admin, escenario):
    """AC-6.2: solo los de 2024; "Año" ofrece solo los años con sorteos."""
    html = _html(cliente_admin, "?anio=2024")
    anios = set(Concurso.objects.filter(numero__in=_numeros(html)).dates("fecha_sorteo", "year"))
    assert {d.year for d in anios} == {2024}
    total = Concurso.objects.filter(fecha_sorteo__year=2024).count()
    assert f"de {total}</p>" in html
    opciones = re.findall(r'<option value="(\d{4})"', html)
    assert opciones == ["2024", "2023"]


def test_la_pagina_conserva_los_filtros(cliente_admin, escenario):
    """AC-6.7 y RN-21: los enlaces de página llevan los filtros; cambiar un filtro quita la
    página (el formulario no envía ``pagina``)."""
    html = _html(cliente_admin, "?anio=2023")
    enlaces = re.findall(r'href="(\?[^"]*pagina=2[^"]*)"', html)
    assert enlaces and all("anio=2023" in e for e in enlaces)
    assert 'name="pagina"' not in html


def test_rango_de_numeros_con_extremos(cliente_admin, escenario):
    """AC-6.3."""
    html = _html(cliente_admin, "?numero_desde=3010&numero_hasta=3020")
    assert sorted(_numeros(html)) == list(range(3010, 3021))
    html = _html(cliente_admin, "?numero_desde=3015&numero_hasta=3015")
    assert _numeros(html) == [3015]
    html = _html(cliente_admin, "?numero_desde=3110")
    assert sorted(_numeros(html)) == list(range(3110, 3120))


def test_periodo_de_fechas_en_los_dos_formatos(cliente_admin, escenario):
    """AC-6.4: extremos incluidos; ``dd/mm/aaaa`` y ``AAAA-MM-DD``."""
    primero = Concurso.objects.get(numero=3010).fecha_sorteo
    ultimo = Concurso.objects.get(numero=3012).fecha_sorteo
    consulta = f"?fecha_desde={primero:%d/%m/%Y}&fecha_hasta={ultimo.isoformat()}"
    html = _html(cliente_admin, consulta)
    assert sorted(_numeros(html)) == [3010, 3011, 3012]
    assert f'value="{primero.isoformat()}"' in html  # el campo vuelve en AAAA-MM-DD


def test_filtro_por_estado(cliente_admin, escenario):
    """AC-6.5: "Estado" con los textos de la columna ([001] RN-19)."""
    html = _html(cliente_admin, "?estado=completo")
    assert _numeros(html) and "Resultados pendientes</strong>" not in html
    assert "Incompleto</strong>" not in html
    assert ">Resultados pendientes</option>" in html


def test_filtro_por_revision_y_resumen(cliente_admin, escenario):
    """AC-6.5, AC-6.6 (enmendado por [005] AC-5.3, RN-04): los que cumplen todos los filtros y
    cada filtro aplicado, que se quita con un enlace que conserva el otro."""
    html = _html(cliente_admin, "?anio=2024&revision=con_errores")
    assert sorted(_numeros(html)) == sorted([escenario["observado"], escenario["sin_fuente"]])
    lista = re.search(r'<ul [^>]*aria-label="Filtros aplicados">(.*?)</ul>', html, re.S).group(1)
    assert 'href="/administracion/concursos/?revision=con_errores&amp;estado=todos"' in lista
    assert "<span>Año: 2024</span>" in lista
    assert "<span>Revisión: Con errores bloqueantes</span>" in lista


def test_filtros_invalidos_junto_al_campo_y_listado_sin_filtrar(cliente_admin, escenario):
    """AC-6.8, FR-032."""
    html = _html(cliente_admin, "?numero_desde=3300&numero_hasta=3200&anio=2024")
    assert "El número desde no puede ser mayor que el número hasta" in html
    assert 'aria-invalid="true" aria-describedby="filtro-numero_desde_error"' in html
    assert _rango(html) == _rango(_html(cliente_admin, todos=False))  # sin filtrar (D-24)
    assert '<details class="filtros' in html and " open>" in html
    html = _html(cliente_admin, "?fecha_desde=31/02/2024")
    assert "La fecha no es válida: el formato es dd/mm/aaaa" in html  # [005] § 9: forma neutra


def test_sin_coincidencias_y_quitar_filtros(cliente_admin, escenario):
    """AC-6.9."""
    html = _html(cliente_admin, "?numero_desde=9000")
    assert "Ningún sorteo coincide con los filtros." in html
    assert re.search(
        r'href="/administracion/concursos/\?estado=todos"[^>]*>.*?Quitar filtros', html, re.S
    )


def test_formulario_plegable_y_accesible(cliente_admin, escenario):
    """AC-6.11 (enmendado por [005] RN-03): plegado en el teléfono y abierto solo con un error;
    "Filtros (n)" cuenta los aplicados; búsqueda con nombre."""
    html = _html(cliente_admin)
    assert re.search(r'<details class="filtros" data-filtros>', html)
    assert 'role="search" aria-label="Filtrar sorteos"' in html
    html = _html(cliente_admin, "?anio=2024&revision=listo")
    assert ">Filtros (2)</summary>" in html


def test_ver_sorteo_lleva_volver_y_el_panel_lo_usa(cliente_admin, escenario):
    """AC-6.7: "Volver a sorteos" vuelve a la misma página filtrada."""
    html = _html(cliente_admin, "?anio=2023&pagina=2")
    href = re.search(r'href="(/administracion/concursos/\d+/\?volver=[^"]+)"', html).group(1)
    volver = unquote(parse_qs(urlsplit(href.replace("&amp;", "&")).query)["volver"][0])
    assert volver.startswith(URL) and "anio=2023" in volver and "pagina=2" in volver
    panel = cliente_admin.get(href.replace("&amp;", "&")).content.decode()
    assert f'href="{volver.replace("&", "&amp;")}"' in panel


def test_volver_ajeno_se_ignora(cliente_admin, escenario):
    numero = escenario["listo"]
    panel = cliente_admin.get(f"{URL}{numero}/?volver=https://otro.sitio/").content.decode()
    volver = re.search(r'<a data-volver href="([^"]*)"', panel).group(1)
    assert volver == URL


def test_filtrar_no_modifica_nada(cliente_admin, escenario):
    """RN-21: los filtros solo cambian lo que se muestra."""

    def volcado():
        with connection.cursor() as cursor:
            tablas = [t for t in connection.introspection.table_names() if "resultados" in t]
            return {t: cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tablas}

    antes = volcado()
    _html(cliente_admin, "?anio=2024&revision=con_errores&estado=sin_resultados")
    assert volcado() == antes


def test_cuenta_comun_y_visitante(client, usuario_a):
    assert client.get(URL).status_code == 302
    client.force_login(usuario_a)
    assert client.get(URL + "?anio=2024").status_code == 403
