"""[005] FR-023, T005: los textos de la spec 005 están en el catálogo único con su redacción.

T173: todas las secciones están aplicadas; ``catalogo_esperado()`` (tests/contrato_mensajes.py)
suma el catálogo 005 completo y esta prueba verifica cada sección por separado.
"""

import pytest

from dominio.mensajes import MENSAJES
from tests.contrato_mensajes import CATALOGO_005, RETIRADA, SIN_CAMBIO, leer_seccion, normalizar
from tests.contrato_mensajes import SECCIONES_005 as SECCIONES_DEL_CONTRATO


def test_cada_seccion_del_contrato_tiene_claves():
    """La lectura por sección encuentra las tablas de las §§ 2 a 15 (ninguna queda vacía)."""
    vacias = [n for n in SECCIONES_DEL_CONTRATO if not leer_seccion(CATALOGO_005, n)]
    assert not vacias, vacias


@pytest.mark.parametrize("numero", SECCIONES_DEL_CONTRATO)
def test_seccion_implementada_coincide_con_el_catalogo(numero):
    contrato = leer_seccion(CATALOGO_005, numero)
    retiradas = [k for k, v in contrato.items() if v.startswith(RETIRADA)]
    vigentes = {
        k: v for k, v in contrato.items() if k not in retiradas and not v.startswith(SIN_CAMBIO)
    }
    faltan = sorted(k for k in vigentes if k not in MENSAJES)
    distintos = {
        k: (MENSAJES[k], v) for k, v in vigentes.items() if normalizar(MENSAJES.get(k, v)) != v
    }
    siguen = sorted(k for k in retiradas if k in MENSAJES)
    assert not faltan, faltan
    assert not distintos, distintos
    assert not siguen, f"Claves que la spec 005 retira y siguen en el catálogo: {siguen}"
