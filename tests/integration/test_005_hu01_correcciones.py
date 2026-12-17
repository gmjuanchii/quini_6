"""[005] HU-01 (T015): correcciones de los defectos que afectan los datos y la lectura, en Django.

AC-1.1 (premios), AC-1.3 (ruta de "Eliminar sorteo"), AC-1.4 (singular con 1), AC-1.9
(logotipo), AC-4.6 (ejemplos de importe) y UX-FOR-06 (token inexistente). La interfaz nueva se
verifica con las pruebas de Vitest y con e2e/recorridos/005-hu01-correcciones.spec.ts.
"""

import re
from datetime import date
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

import pytest
from django.conf import settings

from dominio.mensajes import MENSAJES
from dominio.tipos import Modalidad
from jugadas.forms import JugadaForm
from jugadas.models import Jugada
from tests.fabricas import cargar_numeros, crear_concurso

#: Sin período, Estadísticas usa el año en curso ([001] RN-42, enmendada el 17/12/2026).
ANIO_2025 = {"desde": "01/01/2025", "hasta": "31/12/2025"}

pytestmark = pytest.mark.django_db
PS, SS = Modalidad.PRIMER_SORTEO, Modalidad.SIEMPRE_SALE


class _Elementos(HTMLParser):
    """Etiquetas de apertura con sus atributos y la pila de ancestros de cada una."""

    VACIAS = {"input", "br", "img", "meta", "link", "hr", "source", "path", "rect", "circle"}

    def __init__(self):
        super().__init__()
        self.pila: list[tuple[str, dict]] = []
        self.elementos: list[tuple[str, dict, list[tuple[str, dict]]]] = []

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        self.elementos.append((tag, atributos, list(self.pila)))
        if tag not in self.VACIAS:
            self.pila.append((tag, atributos))

    def handle_endtag(self, tag):
        for i in range(len(self.pila) - 1, -1, -1):
            if self.pila[i][0] == tag:
                del self.pila[i:]
                break


def _elementos(html: str):
    analizador = _Elementos()
    analizador.feed(html)
    return analizador.elementos


def _clases(atributos: dict) -> list[str]:
    return (atributos.get("class") or "").split()


def _texto(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def test_ac_1_1_premios_cada_campo_en_un_envoltorio_dentro_de_su_celda(cliente_admin):
    """UX-FOR-01, FR-001: ningún ``<td>`` es ``.campo`` (dejaría de ser celda de tabla)."""
    concurso = crear_concurso(3319, date(2026, 11, 29), modalidades=[PS])
    respuesta = cliente_admin.get(
        f"/administracion/concursos/{concurso.numero}/primer-sorteo/premios/"
    )
    assert respuesta.status_code == 200
    elementos = _elementos(respuesta.content.decode())
    celdas = [a for t, a, _ in elementos if t == "td"]
    assert celdas
    assert not [a for a in celdas if "campo" in _clases(a)]
    entradas = [
        (a, pila)
        for t, a, pila in elementos
        if t == "input" and a.get("type") != "hidden" and "td" in [e for e, _ in pila]
    ]
    assert entradas
    for _, pila in entradas:
        etiquetas = [t for t, _ in pila]
        assert "td" in etiquetas
        posicion_td = len(etiquetas) - 1 - etiquetas[::-1].index("td")
        assert any("campo" in _clases(a) for _, a in pila[posicion_td + 1 :])
    assert 'style="max-width:none"' not in respuesta.content.decode()


def test_ac_1_3_ruta_de_eliminar_sorteo_con_el_numero(cliente_admin):
    """UX-NAV-02: el último nivel dice "Eliminar sorteo N.º 3319" (antes quedaba vacío)."""
    crear_concurso(3319, date(2026, 11, 29), modalidades=[PS])
    html = cliente_admin.get("/administracion/concursos/3319/eliminar/").content.decode()
    ruta = re.search(r'<nav aria-label="Ruta de navegación".*?</nav>', html, re.S)
    assert ruta
    assert _texto(ruta.group(0)).endswith("Eliminar sorteo N.º 3319")


def test_ac_1_4_eliminar_sorteo_con_una_jugada(cliente_admin, usuario_a):
    concurso = crear_concurso(3319, date(2026, 11, 29), modalidades=[PS])
    jugada = Jugada(usuario=usuario_a, concurso=concurso, costo=Decimal("1500.00"))
    jugada.asignar_numeros([1, 2, 3, 4, 5, 6])
    jugada.save()
    html = cliente_admin.get("/administracion/concursos/3319/eliminar/").content.decode()
    assert "Se elimina 1 jugada de usuarios" in html
    assert "1 jugadas" not in html


def test_ac_1_4_detalle_de_jugada_con_un_acierto(cliente_a, usuario_a):
    concurso = crear_concurso(3319, date(2026, 11, 29), modalidades=[PS])
    cargar_numeros(concurso, PS, [1, 10, 20, 30, 40, 45])
    jugada = Jugada(usuario=usuario_a, concurso=concurso, costo=Decimal("1500.00"))
    jugada.asignar_numeros([1, 2, 3, 4, 5, 6])
    jugada.save()
    texto = _texto(cliente_a.get(f"/mis-jugadas/{jugada.pk}/").content.decode())
    assert "1 acierto — Sin premio" in texto
    assert "1 aciertos" not in texto


def test_ac_1_4_estadisticas_con_un_sorteo_sin_informacion(client):
    publicado = crear_concurso(500, date(2025, 1, 5), modalidades=[SS])
    cargar_numeros(publicado, SS, [1, 2, 3, 4, 5, 6])
    crear_concurso(501, date(2025, 1, 8), modalidades=[SS])
    html = client.get("/estadisticas/", {"modalidad": "SIEMPRE_SALE", **ANIO_2025}).content.decode()
    assert "El período incluye 1 sorteo sin información disponible para esta modalidad" in html


def test_ac_1_9_logotipo_con_su_texto_visible_como_nombre(client):
    """UX-A11Y-04, FR-007: el enlace se nombra con el texto visible "QUINI_6"; el isotipo "Q6"
    queda oculto para los lectores y el nombre de la marca no se traduce."""
    html = client.get("/resultados/").content.decode()
    enlace = re.search(r'<a href="/"[^>]*>.*?</a>', html, re.S)
    assert enlace
    apertura = enlace.group(0)[: enlace.group(0).index(">") + 1]
    assert "aria-label" not in apertura
    assert 'translate="no"' in apertura
    assert re.search(r'<svg[^>]*role="img"[^>]*aria-label="QUINI_6"', enlace.group(0))
    assert re.search(r'<text[^>]*aria-hidden="true"[^>]*>Q6</text>', enlace.group(0))


def test_ac_4_6_ejemplos_de_importe_con_separador_de_miles():
    for clave in ("rot.costo_ayuda", "jugada.importe_formato", "jugada.costo_invalido"):
        assert "1.500,50" in MENSAJES[clave], clave
        assert "1500,50" not in MENSAJES[clave], clave
    assert JugadaForm.base_fields["costo"].help_text == MENSAJES["rot.costo_ayuda"]


def test_ninguna_plantilla_usa_el_token_inexistente_espacio_3():
    """UX-FOR-06: ``--espacio-3`` no existe en ui/tokens.css."""
    plantillas = Path(settings.BASE_DIR, "templates").rglob("*.html")
    usan = [p.name for p in plantillas if "--espacio-3" in p.read_text(encoding="utf-8")]
    assert not usan, usan
