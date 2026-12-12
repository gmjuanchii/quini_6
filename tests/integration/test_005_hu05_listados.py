"""[005] HU-05 (T088): patrón Listado con filtros en Django (ui/patrones.md § 3.1).

AC-5.1 (sin principal en "Administrar sorteos"; "Extraer sorteo" y "Cargar sorteo"
secundarios), AC-5.2 (tres grupos), AC-5.3 (filtros aplicados que se quitan de a uno), AC-5.4
(acción masiva con su alcance), AC-5.5 (resumen de una línea en "Modalidad"), AC-5.6 (sin "Ver
sorteo" en el ⋮), AC-5.7 (Extracción histórica sin envío automático), RN-10 (paginación numerada).
La interfaz nueva se verifica con e2e/recorridos/005-hu05-listados.spec.ts.
"""

import re
from datetime import date

import pytest

from dominio.mensajes import MENSAJES, mensaje
from dominio.tipos import Modalidad
from tests.extraccion_estados import crear_extraccion
from tests.fabricas import cargar_numeros, crear_concurso

pytestmark = pytest.mark.django_db
PS = Modalidad.PRIMER_SORTEO
LISTADO = "/administracion/concursos/"


def _main(html: str) -> str:
    return html[html.index("<main") :]


@pytest.fixture
def sorteos(db):
    for i in range(12):
        concurso = crear_concurso(3400 + i, date(2026, 1, 1 + i), modalidades=[PS])
        if i % 2:
            cargar_numeros(concurso, PS, [1, 2, 3, 4, 5, 6])


def test_administrar_sorteos_sin_principal_y_acciones_secundarias(cliente_admin, sorteos):
    html = _main(cliente_admin.get(LISTADO).content.decode())
    assert 'data-variante="principal"' not in html
    encabezado = re.search(r"<div class=\"encabezado-pagina\".*?<h1", html, re.S)
    assert encabezado
    for href in ("/administracion/extracciones/", "/administracion/cargas/"):
        assert re.search(rf'<a href="{href}" data-variante="secundario"', html)


def test_filtros_en_tres_grupos(cliente_admin, sorteos):
    html = _main(cliente_admin.get(LISTADO).content.decode())
    assert re.findall(r"<legend>(.*?)</legend>", html)[:3] == [
        MENSAJES["filtros.grupo_sorteo"],
        MENSAJES["filtros.grupo_fecha"],
        MENSAJES["filtros.grupo_situacion"],
    ]


def test_barra_con_filtros_que_se_quitan_y_accion_masiva(cliente_admin, sorteos):
    html = _main(cliente_admin.get(LISTADO + "?anio=2026&estado=sin_resultados").content.decode())
    barra = re.search(r"<div class=\"barra-resultados.*?</form>", html, re.S).group(0)
    assert 'role="status"' in barra
    lista = re.search(r'<ul [^>]*aria-label="Filtros aplicados">(.*?)</ul>', barra, re.S).group(1)
    assert lista.count("data-filtro-aplicado") == 2
    assert 'href="/administracion/concursos/?estado=sin_resultados"' in lista
    # [004] D-24: "Quitar filtros" lleva a "Todos" (sin ``estado`` vuelve "No publicados").
    assert re.search(
        r'href="/administracion/concursos/\?estado=todos"[^>]*>.*?Quitar filtros', barra, re.S
    )
    boton = re.search(r"<button[^>]*>.*?</button>", barra, re.S).group(0)
    assert 'data-variante="secundario"' in boton
    assert "Publicar los 6 sorteos filtrados" in boton


def test_modalidad_con_resumen_de_una_linea_y_menu_sin_ver(cliente_admin, sorteos):
    html = _main(cliente_admin.get(LISTADO).content.decode())
    celdas = re.findall(r"<span [^>]*data-resumen-modalidades[^>]*>(.*?)</span></td>", html, re.S)
    assert len(celdas) == 12
    assert any("1 de 2 bloques publicados" in c for c in celdas)
    assert all('<span aria-hidden="true">·</span>' in c for c in celdas)
    assert "insignia" not in "".join(celdas)
    assert "Ver sorteo" not in html


def test_extraccion_historica_sin_envio_automatico(cliente_admin, admin):
    crear_extraccion(admin, "finalizada")
    html = _main(cliente_admin.get("/administracion/extracciones/").content.decode())
    assert "onchange" not in html
    assert ">Aplicar filtros</span></button>" in html
    filtrado = _main(
        cliente_admin.get("/administracion/extracciones/?estado=finalizada").content.decode()
    )
    assert (
        f'aria-label="{mensaje("filtro.quitar_nombre", filtro="Estado: Finalizada")}"' in filtrado
    )


def test_paginacion_numerada_en_extracciones(cliente_admin, admin):
    for _ in range(21):
        crear_extraccion(admin, "finalizada")
    html = _main(cliente_admin.get("/administracion/extracciones/").content.decode())
    assert 'aria-label="Paginación"' in html and 'aria-current="page"' in html
    assert re.search(r'role="status">Extracciones 1 a 20 de 21</p>', html)


def test_claves_retiradas_del_catalogo():
    assert "listado.filtros_aplicados" not in MENSAJES
    assert "listado.ver" not in MENSAJES
