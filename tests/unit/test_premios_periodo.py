"""Rediseño de Estadísticas (08/12/2026): premios del período y evolución del monto destinado.

Funciones puras de ``dominio/premios_periodo.py``, el formato en millones de
``dominio/importes.py`` y la geometría de ``estadisticas/graficos.py``.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from dominio.estadisticas import calcular_frecuencias, mas_frecuentes
from dominio.importes import formatear_millones
from dominio.premios_periodo import (
    CategoriaSorteo,
    PremiosSorteo,
    resumir_premios,
    series_destinado,
)
from dominio.tipos import Modalidad
from estadisticas.graficos import calcular_evolucion, paso_redondo, picos

PS, SS, PE = Modalidad.PRIMER_SORTEO, Modalidad.SIEMPRE_SALE, Modalidad.PREMIO_EXTRA
D = Decimal


def _ps(concurso, fecha, primer=0, segundo=(10, "1000.00"), tercer=(100, "50.00"), pozo="1000000"):
    return PremiosSorteo(
        concurso=concurso,
        fecha=fecha,
        modalidad=PS,
        categorias=(
            CategoriaSorteo("PRIMER", primer, D(pozo), D(pozo) / primer if primer else D("0")),
            CategoriaSorteo("SEGUNDO", segundo[0], D(segundo[1]) * segundo[0], D(segundo[1])),
            CategoriaSorteo("TERCER", tercer[0], D(tercer[1]) * tercer[0], D(tercer[1])),
        ),
    )


class TestResumen:
    def test_sin_sorteos_no_hay_resumen(self):
        assert resumir_premios([]) is None

    def test_suma_ganadores_destinado_y_repartido(self):
        r = resumir_premios([_ps(2, date(2024, 7, 7), primer=2), _ps(1, date(2024, 7, 3))])
        assert r.cantidad_sorteos == 2
        assert (r.primera_fecha, r.ultima_fecha) == (date(2024, 7, 3), date(2024, 7, 7))
        assert r.ganadores == 2 + 2 * (10 + 100)
        # Destinado: pozo + segundo + tercer de cada sorteo.
        assert r.destinado == 2 * (D("1000000") + D("10000.00") + D("5000.00"))
        # Repartido: ganadores × individual (el pozo solo en el sorteo con ganadores).
        assert r.repartido == D("1000000") + 2 * (D("10000.00") + D("5000.00"))

    def test_vacantes_en_orden_de_fecha(self):
        r = resumir_premios([_ps(2, date(2024, 7, 7), primer=1), _ps(1, date(2024, 7, 3))])
        assert [s.vacante for s in r.sorteos] == [True, False]
        assert r.sorteos_vacantes == 1

    def test_maximo_con_procedencia_y_promedio(self):
        r = resumir_premios([_ps(1, date(2024, 7, 3)), _ps(2, date(2024, 7, 7), tercer=(5, "20"))])
        assert (r.maximo.importe, r.maximo.categoria, r.maximo.concurso) == (
            D("1000.00"),
            "Segundo Premio",
            1,  # empate: gana el primer sorteo del período
        )
        # (10×1000 + 100×50) + (10×1000 + 5×20) = 25.100 entre 125 ganadores.
        assert r.promedio == D("200.80")

    def test_categoria_ganadora_y_sin_ganadores(self):
        pe = PremiosSorteo(
            1, date(2024, 7, 3), PE, (CategoriaSorteo("GANADORA", 0, D("65000000")),), True
        )
        ss = PremiosSorteo(
            1, date(2024, 7, 3), SS, (CategoriaSorteo("GANADORA", 4, D("80"), D("20")),), False, 5
        )
        assert resumir_premios([pe]).sorteos_vacantes == 1
        assert resumir_premios([pe]).maximo is None
        assert resumir_premios([pe]).promedio is None
        assert resumir_premios([ss]).maximo.categoria == "SIEMPRE SALE (5 aciertos)"

    def test_datos_no_disponibles_no_suman(self):
        s = PremiosSorteo(1, date(2024, 7, 3), PS, (CategoriaSorteo("PRIMER"),))
        r = resumir_premios([s])
        assert (r.destinado, r.repartido, r.ganadores, r.sorteos_vacantes) == (0, 0, 0, 0)


class TestSeries:
    def test_una_serie_por_modalidad_en_orden_de_presentacion(self):
        pe = PremiosSorteo(1, date(2024, 7, 3), PE, (CategoriaSorteo("GANADORA", 1, D("5")),))
        series = series_destinado([pe, _ps(2, date(2024, 7, 7)), _ps(1, date(2024, 7, 3))])
        assert [s.modalidad for s in series] == [PS, PE]
        assert [p.concurso for p in series[0].puntos] == [1, 2]

    @pytest.mark.parametrize(
        ("pozos", "tendencia", "variacion"),
        [
            (("1000000", "2000000"), "sube", D("98.52")),  # destinado: pozo + 15.000
            (("2000000", "1500000"), "baja", D("-24.81")),
            (("1000000", "1000000"), "igual", D("0.00")),
            (("1000000", "1000000.01"), "igual", D("0.00")),  # redondea a 0,00 %
        ],
    )
    def test_tendencia_del_primero_al_ultimo(self, pozos, tendencia, variacion):
        serie = series_destinado(
            [_ps(1, date(2024, 7, 3), pozo=pozos[0]), _ps(2, date(2024, 7, 7), pozo=pozos[1])]
        )[0]
        assert serie.tendencia == tendencia
        assert serie.variacion == variacion


@pytest.mark.parametrize(
    ("valor", "decimales", "texto"),
    [
        (D("354668162"), 1, "354,7"),
        (D("1316822171"), 1, "1.316,8"),
        (D("1500000000"), 0, "1.500"),
        (D("250000"), 2, "0,25"),
        (D("0"), 0, "0"),
    ],
)
def test_formatear_millones(valor, decimales, texto):
    assert formatear_millones(valor, decimales) == texto


@pytest.mark.parametrize(
    ("maximo", "paso"),
    [
        (D("1119900000"), D("500000000")),
        (D("3500000000"), D("1000000000")),
        (D("85000000"), D("25000000")),
    ],
)
def test_paso_redondo(maximo, paso):
    assert paso_redondo(maximo) == paso


class TestGrafico:
    def test_el_eje_cubre_el_maximo_y_la_consultada_va_ultima(self):
        pe = PremiosSorteo(1, date(2024, 7, 3), PE, (CategoriaSorteo("GANADORA", 1, D("5")),))
        series = series_destinado(
            [pe, _ps(1, date(2024, 7, 3), pozo="1100000000"), _ps(2, date(2024, 7, 31))]
        )
        g = calcular_evolucion(series, PS, "ancho")
        assert [c["texto"] for c in g["cuadricula"]] == ["", "$ 500 M", "$ 1.000 M", "$ 1.500 M"]
        assert all(
            0 <= float(p.split(",")[1]) <= g["base"]
            for s in g["series"]
            for p in s["puntos"].split()
        )
        assert [s["slug"] for s in g["series"]] == ["premio-extra", "primer-sorteo"]
        assert g["series"][-1]["consultada"] and g["series"][0]["area"] is None

    def test_una_sola_serie_lleva_area_y_rotulos_de_fecha(self):
        series = series_destinado([_ps(1, date(2024, 7, 3)), _ps(2, date(2024, 7, 7))])
        g = calcular_evolucion(series, PS, "angosto")
        assert g["series"][0]["area"].startswith("M4.0,")
        assert [m["texto"] for m in g["marcas_x"]] == ["03/07", "07/07"]
        assert [m["anclaje"] for m in g["marcas_x"]] == ["start", "end"]

    def test_un_anio_se_rotula_por_mes(self):
        series = series_destinado(
            [_ps(1, date(2024, 1, 3)), _ps(2, date(2024, 6, 15)), _ps(3, date(2024, 12, 31))]
        )
        g = calcular_evolucion(series, PS, "ancho")
        assert [m["texto"] for m in g["marcas_x"]] == [
            "02/2024",
            "04/2024",
            "06/2024",
            "08/2024",
            "10/2024",
            "12/2024",
        ]

    def test_con_muchos_sorteos_solo_los_picos_y_el_ultimo(self):
        """09/12/2026: con más de 40 sorteos se marcan los picos (sube y después baja)."""
        pozos = [1, 2, 3, 1, 2, 2, 1] * 7  # picos en 2 y en 4 (meseta: el primero)
        sorteos = [
            _ps(i + 1, date(2024, 1, 1) + timedelta(days=3 * i), pozo=str(v * 1_000_000))
            for i, v in enumerate(pozos)
        ]
        serie = series_destinado(sorteos)[0]
        assert picos(serie)[:2] == [2, 4]
        g = calcular_evolucion((serie,), PS, "ancho")
        assert g["solo_picos"] is True
        assert len(g["series"][0]["circulos"]) == len(picos(serie)) + 1  # + el último


def test_mas_frecuentes():
    """09/12/2026: los 6 con más apariciones; empates por número; sin los que no salieron."""
    sorteos = [
        (date(2024, 7, 3), frozenset({1, 2, 3, 4, 5, 6})),
        (date(2024, 7, 7), frozenset({9, 2, 3, 4, 5, 6})),
    ]
    f = calcular_frecuencias(sorteos, 0, None, None)
    assert [x.numero for x in mas_frecuentes(f)] == [2, 3, 4, 5, 6, 1]
    assert [x.numero for x in mas_frecuentes(f, 10)] == [2, 3, 4, 5, 6, 1, 9]
