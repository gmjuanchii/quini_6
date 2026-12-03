"""[005] HU-04 (T073): patrón Formulario en Django (ui/patrones.md § 3.3).

AC-4.1 (números: ``fieldset`` "Números sorteados" con rótulos "1" a "6"), AC-4.2 (disparadores de
motivo como botón secundario; error con icono junto al motivo), AC-4.4 (acciones al pie: "Cancelar"
secundario primero en el DOM y la acción a su derecha), AC-4.7 (``data-aviso-cambios`` solo en los
formularios que editan datos), UX-SIS-03 (sin ``style="…"``). La interfaz nueva se verifica con
Vitest y con e2e/recorridos/005-hu04-formularios.spec.ts.
"""

import re
from datetime import date
from pathlib import Path

import pytest
from django.conf import settings

from dominio.mensajes import mensaje
from dominio.tipos import Modalidad
from jugadas.models import Jugada
from tests.fabricas import cargar_numeros, crear_concurso

pytestmark = pytest.mark.django_db
PS = Modalidad.PRIMER_SORTEO
PLANTILLAS = Path(settings.BASE_DIR) / "templates"

#: Plantillas de formulario de esta historia (T076 a T082).
FORMULARIOS = [
    "resultados/admin/numeros.html",
    "resultados/admin/premios.html",
    "resultados/admin/concurso_form.html",
    "resultados/admin/_form_motivo.html",
    "jugadas/formulario.html",
    "ui/_selector_archivos.html",
    "cargas/inicio.html",
    "cuentas/permisos.html",
    "extracciones/_pantalla.html",
]


def _main(html: str) -> str:
    return html[html.index("<main") :]


def _pie(html: str) -> str:
    """El pie de formulario: "Cancelar" (secundario, ``data-cancelar``) y después la acción."""
    pie = re.search(r'<div class="acciones-formulario[^"]*"[^>]*>(.*?)</div>', html, re.S)
    assert pie, "sin pie de formulario"
    return pie.group(1)


def _pie_correcto(html: str, accion: str) -> None:
    pie = _pie(_main(html))
    cancelar = re.search(r"<a[^>]*data-cancelar[^>]*>", pie)
    assert cancelar and 'data-variante="secundario"' in cancelar.group(0)
    assert pie.index("data-cancelar") < pie.index('data-variante="principal"')
    assert accion in pie


@pytest.mark.parametrize("plantilla", FORMULARIOS)
def test_sin_estilos_en_linea(plantilla):
    assert 'style="' not in (PLANTILLAS / plantilla).read_text(encoding="utf-8")


def test_ac_4_1_numeros_en_fieldset_con_rotulos_de_posicion(cliente_admin):
    crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
    html = cliente_admin.get("/administracion/concursos/3320/primer-sorteo/numeros/")
    html = _main(html.content.decode())
    grupo = re.search(r"<fieldset[^>]*>\s*<legend[^>]*>(.*?)</legend>(.*?)</fieldset>", html, re.S)
    assert grupo and grupo.group(1).strip() == mensaje("adm.numeros_leyenda")
    rotulos = re.findall(r'<label for="id_n\d"[^>]*>(.*?)</label>', grupo.group(2))
    assert rotulos == [str(i) for i in range(1, 7)]
    assert re.findall(r'inputmode="numeric"', grupo.group(2)).__len__() == 6
    _pie_correcto(html, "Guardar borrador")


def test_ac_4_4_premios_y_formularios_de_sorteo_con_el_pie_comun(cliente_admin):
    crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
    premios = cliente_admin.get("/administracion/concursos/3320/primer-sorteo/premios/")
    _pie_correcto(premios.content.decode(), "Guardar borrador")
    nuevo = cliente_admin.get("/administracion/concursos/nuevo/").content.decode()
    _pie_correcto(nuevo, mensaje("admin.crear"))
    modificar = cliente_admin.get("/administracion/concursos/3320/modificar/").content.decode()
    _pie_correcto(modificar, "Guardar cambios")


def test_t084_error_de_premios_con_icono_y_asociado_a_su_campo(cliente_admin):
    crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
    url = "/administracion/concursos/3320/primer-sorteo/premios/"
    html = _main(cliente_admin.get(url).content.decode())
    campo = re.search(r'name="(\w+_ganadores)"', html).group(1)
    html = _main(cliente_admin.post(url, {campo: "tres"}).content.decode())
    control = re.search(rf'<input[^>]*name="{campo}"[^>]*>', html).group(0)
    assert f'aria-describedby="id_{campo}_error"' in control and 'aria-invalid="true"' in control
    error = re.search(rf'<p[^>]*id="id_{campo}_error"[^>]*>.*?</p>', html, re.S).group(0)
    assert "<svg" in error and mensaje("admin.ganadores_invalidos") in error


def test_ac_4_4_registrar_y_editar_jugada_con_el_pie_comun(cliente_a, usuario_a):
    concurso = crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
    _pie_correcto(cliente_a.get("/mis-jugadas/nueva/").content.decode(), "Registrar jugada")
    jugada = Jugada.objects.create(
        usuario=usuario_a,
        concurso=concurso,
        costo="1500.50",
        n1=3,
        n2=8,
        n3=17,
        n4=25,
        n5=34,
        n6=42,
    )
    editar = cliente_a.get(f"/mis-jugadas/{jugada.pk}/editar/").content.decode()
    _pie_correcto(editar, "Guardar cambios")


def test_ac_4_4_otorgar_permiso_con_el_pie_comun(cliente_admin):
    html = _main(cliente_admin.get("/administracion/permisos/").content.decode())
    pie = _pie(html)
    assert 'data-variante="principal"' in pie or 'data-variante="secundario"' in pie


def test_ac_4_2_disparadores_de_motivo_como_boton_secundario(cliente_admin):
    concurso = crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
    cargar_numeros(concurso, PS, [3, 8, 17, 25, 34, 42])
    html = _main(cliente_admin.get("/administracion/concursos/3320/").content.decode())
    resumenes = re.findall(r"<summary[^>]*>", html)
    con_motivo = [s for s in resumenes if "data-motivo" in s]
    assert con_motivo, "el panel no muestra ningún disparador de motivo"
    for s in con_motivo:
        assert 'data-variante="secundario"' in s, s
    motivo = re.search(r'<textarea[^>]*name="motivo"[^>]*>', html).group(0)
    identificador = re.search(r'id="([^"]+)"', motivo).group(1)
    assert f'aria-describedby="{identificador}_error"' in motivo
    error = re.search(rf'<p[^>]*id="{identificador}_error"[^>]*>.*?</p>', html, re.S).group(0)
    assert "<svg" in error  # circle-x


def test_ac_4_7_aviso_de_cambios_solo_en_los_formularios_que_editan(cliente_admin, cliente_a):
    crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
    con_aviso = [
        (cliente_admin, "/administracion/concursos/3320/primer-sorteo/numeros/"),
        (cliente_admin, "/administracion/concursos/3320/primer-sorteo/premios/"),
        (cliente_admin, "/administracion/concursos/nuevo/"),
        (cliente_admin, "/administracion/concursos/3320/modificar/"),
        (cliente_a, "/mis-jugadas/nueva/"),
    ]
    sin_aviso = [
        (cliente_admin, "/administracion/permisos/"),
        (cliente_admin, "/administracion/cargas/"),
        (cliente_admin, "/administracion/extracciones/"),
        (cliente_admin, "/administracion/concursos/3320/"),
    ]
    for cliente, url in con_aviso:
        html = cliente.get(url).content.decode()
        assert "data-aviso-cambios" in html, url
        assert "js/aviso-cambios.js" in html, url
    for cliente, url in sin_aviso:
        assert "data-aviso-cambios" not in cliente.get(url).content.decode(), url


def test_ac_4_3_selector_de_archivos_con_area_y_rotulo_visible(cliente_admin):
    html = _main(cliente_admin.get("/administracion/cargas/").content.decode())
    area = re.search(r'<label[^>]*class="[^"]*selector-archivos[^"]*"[^>]*>', html)
    assert area, "el selector de archivos no es un área rotulada"
    assert 'type="file"' in html
