"""[005] HU-03 (T062): las cinco confirmaciones con la misma composición, en Django.

AC-3.1 (orden: ruta en Administración → "Volver" → ``h1`` con la pregunta → datos → aviso → campo →
pie), AC-3.2 ("Cancelar" secundario con el foco inicial), AC-3.3 (acción destructiva con icono o
principal), FR-012, RN-09, ui/patrones.md § 3.5. La interfaz nueva se verifica con Vitest y con
e2e/recorridos/005-hu03-confirmaciones.spec.ts.
"""

import re
from datetime import date

import pytest

from dominio.mensajes import mensaje
from dominio.tipos import Modalidad
from jugadas.models import Jugada
from quini6.templatetags.formato_ar import fecha_hora_ar
from tests.contrato_mensajes import normalizar
from tests.extraccion_estados import crear_extraccion
from tests.fabricas import cargar_numeros, crear_concurso, crear_usuario

pytestmark = pytest.mark.django_db
PS = Modalidad.PRIMER_SORTEO


def _orden(html: str, *marcas: str) -> None:
    """Cada marca aparece y en ese orden dentro de ``<main>``."""
    principal = html[html.index("<main") :]
    posiciones = [principal.find(m) for m in marcas]
    assert -1 not in posiciones, dict(zip(marcas, posiciones, strict=True))
    assert posiciones == sorted(posiciones), dict(zip(marcas, posiciones, strict=True))


def _composicion(html: str, titulo: str, aviso: str, variante: str, con_ruta: bool) -> None:
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    assert [re.sub(r"\s+", " ", t).strip() for t in h1] == [normalizar(titulo)]  # [005] T134
    marcas = ["data-volver", "<h1", "<dl", aviso, "data-cancelar", f'data-variante="{variante}"']
    if con_ruta:
        marcas.insert(0, 'aria-label="Ruta de navegación"')
    else:
        assert 'aria-label="Ruta de navegación"' not in html
    _orden(html, *marcas)
    cancelar = re.search(r"<a[^>]*data-cancelar[^>]*>", html).group(0)
    assert 'data-variante="secundario"' in cancelar
    assert "autofocus" in cancelar
    accion = re.search(rf'<button[^>]*data-variante="{variante}"[^>]*>.*?</button>', html, re.S)
    assert accion
    if variante == "destructivo":
        assert "<svg" in accion.group(0)  # AC-3.3: trash-2


def _aviso(html: str, severidad: str) -> None:
    clase = {"danger": "border-danger bg-danger-soft", "info": "border-primary bg-info-soft"}[
        severidad
    ]
    assert re.search(rf'<div class="[^"]*{clase}[^"]*"', html), severidad


def test_eliminar_jugada(cliente_a, usuario_a):
    concurso = crear_concurso(3320, date(2026, 12, 2), modalidades=[PS])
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
    html = cliente_a.get(f"/mis-jugadas/{jugada.pk}/eliminar/").content.decode()
    titulo = mensaje("jugada.eliminar_titulo", N=3320)
    _composicion(html, titulo, mensaje("jugada.confirmar_eliminacion"), "destructivo", False)
    _aviso(html, "danger")
    assert sin_flecha(mensaje("nav.volver_jugada", N=3320)) in html
    assert f'href="/mis-jugadas/{jugada.pk}/" data-variante="secundario" data-cancelar' in html


def test_eliminar_extraccion_pagina_y_dialogo(cliente_admin, admin):
    extraccion = crear_extraccion(admin, "con-advertencias")
    url = f"/administracion/extracciones/{extraccion.pk}/eliminar/"
    momento = fecha_hora_ar(extraccion.iniciada_en)
    titulo = mensaje("ext.eliminar_pregunta", fecha_hora=momento)
    html = cliente_admin.get(url).content.decode()
    _composicion(html, titulo, "Período: ", "destructivo", True)
    _aviso(html, "danger")
    ruta = re.search(r'<nav aria-label="Ruta de navegación".*?</nav>', html, re.S).group(0)
    assert mensaje("ext.titulo_detalle", fecha_hora=momento) in ruta
    assert mensaje("ext.eliminar_titulo") in ruta
    # Con scripts: el diálogo recibe la misma Confirmacion, sin la ruta ni "Volver" (AC-3.5).
    fragmento = cliente_admin.get(url, HTTP_HX_REQUEST="true").content.decode()
    assert "<html" not in fragmento and "data-volver" not in fragmento
    assert 'id="confirmacion-titulo"' in fragmento and titulo in fragmento


def test_quitar_permiso_pagina_y_dialogo(cliente_admin):
    otra = crear_usuario("otra@prueba.local", admin=True)
    url = f"/administracion/permisos/{otra.pk}/quitar/"
    html = cliente_admin.get(url).content.decode()
    titulo = mensaje("permisos.confirmar_quitar", correo=otra.email)
    _composicion(html, titulo, mensaje("permisos.confirmar_quitar_ayuda"), "destructivo", True)
    assert sin_flecha(mensaje("nav.volver_permisos")) in html
    fragmento = cliente_admin.get(url, HTTP_HX_REQUEST="true").content.decode()
    assert "<html" not in fragmento and titulo in fragmento
    # La página del listado incluye el diálogo para abrirlo con scripts (AC-3.5).
    html = cliente_admin.get("/administracion/permisos/").content.decode()
    assert 'id="dialogo-confirmar"' in html


def test_eliminar_sorteo(cliente_admin):
    crear_concurso(3319, date(2026, 11, 29), modalidades=[PS])
    html = cliente_admin.get("/administracion/concursos/3319/eliminar/").content.decode()
    titulo = mensaje("eliminar.titulo", numero=3319)
    _composicion(html, titulo, mensaje("eliminar.irreversible"), "destructivo", True)
    _aviso(html, "danger")
    assert sin_flecha(mensaje("nav.volver_sorteo", numero=3319)) in html
    assert mensaje("eliminar.escribir_numero") in html or "numero_confirmado" not in html


def test_publicar_bloque(cliente_admin):
    concurso = crear_concurso(3321, date(2026, 12, 6), modalidades=[PS])
    cargar_numeros(concurso, PS, [3, 8, 17, 25, 34, 42], estado="BORRADOR")
    html = cliente_admin.get(
        "/administracion/concursos/3321/primer-sorteo/numeros/publicar/"
    ).content.decode()
    titulo = mensaje("rot.adm_publicar_pregunta", bloque="números", modalidad=PS.nombre)
    _composicion(html, titulo, "border-primary bg-info-soft", "principal", True)
    # Una sola tarjeta (antes, dos): toda la confirmación en un formulario (T069).
    assert html.count("data-confirmacion") == 1
    assert sin_flecha(mensaje("nav.volver_sorteo", numero=3321)) in html


def sin_flecha(texto: str) -> str:
    return texto.removeprefix("← ")
