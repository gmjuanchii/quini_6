"""[005] HU-05 (T085): resumen de una línea de la columna "Modalidad" (AC-5.5, FR-015, R-04).

Casos de data-model.md § 1. ``resumir`` recibe ``(EstadoBloque, corrección en preparación)`` por
bloque; ``texto_resumen`` arma el texto con el catálogo en el orden fijo sin cargar → en borrador →
observados → con corrección.
"""

import pytest

from dominio.resumen_modalidades import resumir, texto_resumen
from dominio.tipos import EstadoBloque

P, S, B, OB, R = (
    EstadoBloque.PUBLICADO,
    EstadoBloque.SIN_CARGAR,
    EstadoBloque.BORRADOR,
    EstadoBloque.OBSERVADO,
    EstadoBloque.EN_REVISION,
)


def _bloques(*estados, correccion=()):
    return [(e, i in correccion) for i, e in enumerate(estados)]


@pytest.mark.parametrize(
    ("bloques", "texto", "tono"),
    [
        (_bloques(*[P] * 7, S, S), "7 de 9 bloques publicados · 2 sin cargar", "neutral"),
        (
            _bloques(*[P] * 5, S, S, S, OB),
            "5 de 9 bloques publicados · 3 sin cargar · 1 observado",
            "warning",
        ),
        (_bloques(*[S] * 9), "0 de 9 bloques publicados · 9 sin cargar", "neutral"),
        (_bloques(*[P] * 9), "9 de 9 bloques publicados", "neutral"),
        (
            _bloques(*[P] * 8, R, correccion=(8,)),
            "9 de 9 bloques publicados · 1 con corrección en preparación",
            "warning",
        ),
        (_bloques(*[P] * 7, B, B), "7 de 9 bloques publicados · 2 en borrador", "warning"),
        (
            _bloques(*[P] * 6, OB, OB, S),
            "6 de 9 bloques publicados · 1 sin cargar · 2 observados",
            "warning",
        ),
        ([], "Sin modalidades aplicables", "neutral"),
    ],
)
def test_texto_y_tono(bloques, texto, tono):
    resumen = resumir(bloques)
    assert texto_resumen(resumen) == texto
    assert resumen.tono == tono


def test_orden_fijo_de_las_partes():
    resumen = resumir(_bloques(P, P, R, OB, B, S, correccion=(1,)))
    assert texto_resumen(resumen) == (
        "3 de 6 bloques publicados · 1 sin cargar · 1 en borrador · 1 observado"
        " · 1 con corrección en preparación"
    )
    assert (resumen.total, resumen.publicados, resumen.con_correccion) == (6, 3, 1)


def test_la_correccion_solo_cuenta_en_bloques_publicados():
    assert resumir([(B, True)]).con_correccion == 0
