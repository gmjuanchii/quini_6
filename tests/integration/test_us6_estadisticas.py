"""US6 — Estadísticas históricas de frecuencia (AC-6.1 a AC-6.11; RN-41, RN-46, RN-47)."""

import re
from datetime import date

import pytest

from dominio.mensajes import MENSAJES
from dominio.tipos import Modalidad
from tests.fabricas import cargar_numeros, cargar_premios, crear_concurso, marcar_en_revision

pytestmark = pytest.mark.django_db

PS, LS, RV, SS, PE = (
    Modalidad.PRIMER_SORTEO,
    Modalidad.LA_SEGUNDA,
    Modalidad.REVANCHA,
    Modalidad.SIEMPRE_SALE,
    Modalidad.PREMIO_EXTRA,
)
LEYENDA = "Estadística descriptiva de sorteos pasados. No predice resultados futuros."


#: [001] RN-42 (enmendada el 17/12/2026): sin período, el año en curso; los datos son de 2025.
HOY = date(2025, 12, 31)


@pytest.fixture(autouse=True)
def hoy_fijo(monkeypatch):
    monkeypatch.setattr("estadisticas.forms.hoy_buenos_aires", lambda: HOY)


@pytest.fixture
def sorteos(db):
    """Ocho concursos de enero de 2025. En Primer Sorteo, el 14 sale una sola vez."""
    for i in range(8):
        c = crear_concurso(100 + i, date(2025, 1, 1 + i * 3), modalidades=[PS, LS])
        ps = {14, 1, 2, 3, 4, 5} if i == 0 else {20 + i, 1, 2, 3, 4, 5}
        cargar_numeros(c, PS, frozenset(ps))
        cargar_numeros(c, LS, frozenset({40, 41, 42, 43, 44, 14}))
    return None


def _get(client, **params):
    r = client.get("/estadisticas/", params)
    assert r.status_code == 200
    return r.content.decode()


def _fila(contenido, numero):
    # [005] AC-7.4: la fila del número consultado lleva aria-current.
    m = re.search(rf'<tr id="frecuencia-{numero:02d}"[^>]*>(.*?)</tr>', contenido, re.S)
    assert m, f"no está la fila de {numero:02d}"
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()


class TestConsulta:
    def test_rn_42_sin_periodo_el_anio_en_curso(self, client, sorteos):
        """RN-42 (enmendada el 17/12/2026): sin período, del 01/01 hasta hoy; "Todo el historial"
        sigue incluyendo los años anteriores."""
        c = crear_concurso(99, date(2024, 12, 30), modalidades=[PS])
        cargar_numeros(c, PS, frozenset({1, 2, 3, 4, 5, 6}))
        contenido = _get(client)
        assert 'name="desde" id="est-desde" value="2025-01-01"' in contenido
        assert 'name="hasta" id="est-hasta" value="2025-12-31"' in contenido
        assert "(8 sorteos del 01/01/2025 al 22/01/2025)" in contenido
        assert "(9 sorteos del 30/12/2024 al 22/01/2025)" in _get(client, atajo="todo_el_historial")

    def test_ac_6_1_predeterminado(self, client, sorteos):
        contenido = _get(client)
        assert "TRADICIONAL" in contenido
        assert "<svg" in contenido and 'role="img"' in contenido
        assert contenido.count('<tr id="frecuencia-') == 46
        assert "(8 sorteos del" in contenido
        assert "01/01/2025" in contenido and "22/01/2025" in contenido
        assert _fila(contenido, 1) == "01 8 100,00 %"
        assert LEYENDA in contenido

    def test_ac_6_2_cambio_de_modalidad(self, client, sorteos):
        contenido = _get(client, modalidad="LA_SEGUNDA")
        assert _fila(contenido, 14) == "14 8 100,00 %"
        assert _fila(contenido, 1) == "01 0 0,00 %"

    def test_ac_6_3_periodo(self, client, sorteos):
        contenido = _get(client, desde="04/01/2025", hasta="10/01/2025")
        assert "(3 sorteos del" in contenido
        assert _fila(contenido, 14) == "14 0 0,00 %"

    def test_ac_6_5_numero_sin_apariciones(self, client, sorteos):
        assert _fila(_get(client), 45) == "45 0 0,00 %"


class TestMensajes:
    def test_ac_6_4_sin_sorteos(self, client, sorteos):
        contenido = _get(client, desde="01/06/2025")
        assert ("No hay sorteos publicados de TRADICIONAL en el período seleccionado") in contenido
        # [003] La página trae íconos SVG (avisos); lo que no debe estar es el gráfico.
        assert 'aria-label="Gráfico de barras' not in contenido
        assert 'id="frecuencia-' not in contenido
        assert LEYENDA in contenido

    def test_ac_6_4_sin_datos(self, client, db):
        contenido = _get(client)
        assert ("No hay sorteos publicados de TRADICIONAL en el período seleccionado") in contenido

    def test_ac_6_6_numero(self, client, sorteos):
        contenido = _get(client, numero="14")
        bloque = contenido[contenido.index('id="numero-consultado"') :][:400]
        assert "salió en 1 de 8 sorteos" in bloque
        assert "12,50 %" in bloque

    def test_ac_6_7_concursos_sin_informacion(self, client, sorteos):
        crear_concurso(200, date(2025, 1, 30), modalidades=[PS])
        otro = crear_concurso(201, date(2025, 1, 31), modalidades=[PS])
        cargar_numeros(otro, PS, frozenset({1, 2, 3, 4, 5, 6}), estado="BORRADOR")
        crear_concurso(202, date(2025, 1, 31), modalidades=[LS])  # no aplica a Primer Sorteo
        contenido = _get(client)
        assert MENSAJES["est.huecos"].format(n=2) in contenido

    def test_ac_6_8_periodo_invalido_repite_consulta_anterior(self, client, sorteos):
        contenido = _get(
            client,
            modalidad="PRIMER_SORTEO",
            desde="10/01/2025",
            hasta="01/01/2025",
            numero="",
            anterior_modalidad="LA_SEGUNDA",
            anterior_desde="04/01/2025",
            anterior_hasta="10/01/2025",
            anterior_numero="14",
        )
        assert MENSAJES["est.periodo_invalido"] in contenido
        assert "(3 sorteos del" in contenido
        assert _fila(contenido, 14) == "14 3 100,00 %"
        assert 'name="anterior_modalidad" value="LA_SEGUNDA"' in contenido
        assert 'name="anterior_desde" value="04/01/2025"' in contenido
        assert 'name="anterior_numero" value="14"' in contenido

    def test_ac_6_8_sin_consulta_anterior_usa_predeterminados(self, client, sorteos):
        contenido = _get(client, desde="10/01/2025", hasta="01/01/2025")
        assert MENSAJES["est.periodo_invalido"] in contenido
        assert "(8 sorteos del" in contenido

    def test_campos_ocultos_con_la_consulta_mostrada(self, client, sorteos):
        contenido = _get(client, modalidad="LA_SEGUNDA", numero="7")
        assert 'name="anterior_modalidad" value="LA_SEGUNDA"' in contenido
        assert 'name="anterior_numero" value="07"' in contenido


class TestDatos:
    def test_ac_6_11_valores_corregidos(self, client, db):
        c = crear_concurso(1, date(2025, 1, 1), modalidades=[PS])
        cargar_numeros(c, PS, frozenset({1, 2, 3, 4, 5, 6}))
        cargar_numeros(c, PS, frozenset({1, 2, 3, 4, 5, 7}), es_correccion=True)
        contenido = _get(client)
        assert _fila(contenido, 6) == "06 0 0,00 %"
        assert _fila(contenido, 7) == "07 1 100,00 %"

    def test_rn_41_revision_entra_borrador_no(self, client, db):
        a = crear_concurso(1, date(2025, 1, 1), modalidades=[PS])
        cargar_numeros(a, PS, frozenset({1, 2, 3, 4, 5, 6}))
        marcar_en_revision(a, PS, "numeros", "Revisar")
        b = crear_concurso(2, date(2025, 1, 2), modalidades=[PS])
        cargar_numeros(b, PS, frozenset({40, 41, 42, 43, 44, 45}), estado="BORRADOR")
        contenido = _get(client)
        assert "(1 sorteo del" in contenido
        assert _fila(contenido, 1) == "01 1 100,00 %"
        assert _fila(contenido, 45) == "45 0 0,00 %"

    def test_premio_extra_cuenta_el_conjunto_de_las_tres_extracciones(self, client):
        """Rediseño (08/12/2026): POZO EXTRA se ofrece (antes RN-46 lo excluía). Sus números son
        el conjunto de TRADICIONAL, LA SEGUNDA y REVANCHA (RN-31, AC-5.26): un número repetido
        entre extracciones cuenta una vez; sin las tres publicadas, el sorteo no se considera."""
        a = crear_concurso(1, date(2025, 1, 1), modalidades=[PS, LS, RV, PE])
        cargar_numeros(a, PS, frozenset({1, 2, 3, 4, 5, 6}))
        cargar_numeros(a, LS, frozenset({1, 7, 8, 9, 10, 11}))
        cargar_numeros(a, RV, frozenset({1, 12, 13, 14, 15, 16}))
        b = crear_concurso(2, date(2025, 1, 4), modalidades=[PS, LS, RV, PE])
        cargar_numeros(b, PS, frozenset({1, 2, 3, 4, 5, 6}))
        contenido = _get(client, modalidad="PREMIO_EXTRA")
        assert 'value="PREMIO_EXTRA" selected' in contenido
        assert "POZO EXTRA no se ofrece" not in contenido
        assert "(1 sorteo del" in contenido
        assert MENSAJES["est.premio_extra_numeros"] in contenido
        assert _fila(contenido, 1) == "01 1 100,00 %"
        assert _fila(contenido, 16) == "16 1 100,00 %"
        assert _fila(contenido, 17) == "17 0 0,00 %"
        assert "El período incluye 1 sorteo sin información" in contenido

    def test_rn_47_sin_recomendaciones(self, client, sorteos):
        contenido = _get(client).lower()
        for palabra in ("recomendado", "caliente", "frío", "frio"):
            assert palabra not in contenido


def test_grafico_sin_decimales_localizados(client, sorteos):
    """Los atributos del SVG usan punto decimal aunque la página esté en es-AR."""
    contenido = _get(client, desde="04/01/2025", hasta="10/01/2025")
    inicio = contenido.index('<svg viewBox="0 0 ')  # [003] el gráfico, no los íconos
    svg = contenido[inicio : contenido.index("</svg>", inicio)]
    assert not re.search(r'(?:x|y|width|height)="[\d.]*,', svg)
    assert svg.count('<rect class="barra') == 46


class TestPremiosDelPeriodo:
    """Rediseño (08/12/2026): premios del período y evolución del monto destinado."""

    @pytest.fixture
    def premios(self, db):
        for i, (ganadores, pozo) in enumerate([(0, "354668162.00"), (0, "459130389.00")]):
            c = crear_concurso(3179 + i, date(2024, 7, 3 + i * 4), modalidades=[PS, LS])
            cargar_numeros(c, PS, frozenset({1, 2, 3, 4, 5, 6}))
            cargar_premios(
                c,
                PS,
                {
                    "PRIMER": {"ganadores": ganadores, "importe_categoria": pozo},
                    "SEGUNDO": {
                        "ganadores": 16,
                        "importe_categoria": "12534416.00",
                        "importe_individual": "783401.00",
                    },
                },
            )
            cargar_premios(c, LS, {"PRIMER": {"ganadores": 0, "importe_categoria": "6.00"}})

    def test_resumen_y_grafico_de_la_modalidad(self, client, premios):
        contenido = _get(client, desde="01/07/2024", hasta="31/07/2024")
        assert "Resumen Informativo - TRADICIONAL" in contenido
        assert "(Del 03/07/2024 al 07/07/2024)" in contenido
        assert "con premios publicados" not in contenido
        assert "Frecuencia de apariciones - TRADICIONAL" in contenido
        assert "(2 sorteos del 03/07/2024 al 07/07/2024)" in contenido
        assert "$ 838.867.383,00" in contenido  # destinado: pozos + segundos premios
        assert "$ 25.068.832,00" in contenido  # repartido: 2 × 16 × 783.401
        assert "Cantidad de pozos vacantes" in contenido
        assert "de 2 sorteos" not in contenido
        # Promedio: 25.068.832 repartidos entre 32 ganadores.
        assert "Premio individual promedio" in contenido and "$ 783.401,00" in contenido
        assert "Premio individual más bajo" not in contenido
        assert "Segundo Premio, sorteo N.º 3179 del 03/07/2024" in contenido
        assert contenido.count('class="serie serie--') == 2  # una línea en cada tamaño
        assert "Subió 28,45 %" in contenido
        assert 'aria-current="true">TRADICIONAL</a>' in contenido

    def test_todas_las_modalidades(self, client, premios):
        contenido = _get(client, desde="01/07/2024", hasta="31/07/2024", evolucion="todas")
        assert contenido.count('class="serie serie--') == 4
        assert "serie--la-segunda" in contenido
        assert 'aria-current="true">Todas las modalidades</a>' in contenido
        assert '<input type="hidden" name="evolucion" value="todas">' in contenido
        assert "Sin cambios" in contenido  # LA SEGUNDA: $ 6 en los dos sorteos

    def test_sin_premios_publicados(self, client, sorteos):
        contenido = _get(client)
        assert "No hay premios publicados de TRADICIONAL en el período seleccionado" in contenido
        assert "est-panel-premios" not in contenido

    def test_mas_frecuentes_y_barras_que_consultan(self, client, premios):
        """09/12/2026: los 6 números con más apariciones (empates por número) y las barras son
        enlaces que consultan su número y vuelven a la hoja de frecuencias."""
        contenido = _get(client, desde="01/07/2024", hasta="31/07/2024", evolucion="todas")
        lista = re.search(r'<ol class="est-mas-frecuentes__lista".*?</ol>', contenido, re.S).group(
            0
        )
        assert re.findall(r'aria-hidden="true">(\d\d)</span>', lista) == [
            "01",
            "02",
            "03",
            "04",
            "05",
            "06",
        ]
        assert "01: 2 apariciones (100,00 %)" in lista
        enlace = (
            "?modalidad=PRIMER_SORTEO&amp;desde=01%2F07%2F2024&amp;hasta=31%2F07%2F2024"
            "&amp;evolucion=todas&amp;numero=07#frecuencias"
        )
        assert f'<a href="{enlace}" class="barra-enlace">' in contenido
        assert 'id="frecuencias"' in contenido
        assert 'formaction="/estadisticas/#frecuencias"' in contenido
        assert "El alto de cada barra es proporcional a su cantidad de apariciones." in contenido
        assert "La tabla siguiente" not in contenido
