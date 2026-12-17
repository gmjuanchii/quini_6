"""[006] T009, R-11: los textos de la spec 006 están en el catálogo único con su redacción.

Las filas "=" del contrato reutilizan claves existentes sin cambiar su texto: se verifica que
existan, no su redacción. ``catalogo_esperado()`` (tests/contrato_mensajes.py) suma el resto.
"""

import pytest

from dominio.mensajes import MENSAJES
from tests.contrato_mensajes import CATALOGO_006, REUTILIZADA, leer_seccion, normalizar
from tests.contrato_mensajes import SECCIONES_006 as SECCIONES_DEL_CONTRATO


def test_cada_seccion_del_contrato_tiene_claves():
    """La lectura por sección encuentra las tablas de las §§ 1 a 5 (ninguna queda vacía)."""
    vacias = [n for n in SECCIONES_DEL_CONTRATO if not leer_seccion(CATALOGO_006, n)]
    assert not vacias, vacias


@pytest.mark.parametrize("numero", SECCIONES_DEL_CONTRATO)
def test_seccion_implementada_coincide_con_el_catalogo(numero):
    contrato = leer_seccion(CATALOGO_006, numero)
    reutilizadas = sorted(k for k, v in contrato.items() if v.startswith(REUTILIZADA))
    nuevas = {k: v for k, v in contrato.items() if k not in reutilizadas}
    faltan = sorted(k for k in [*nuevas, *reutilizadas] if k not in MENSAJES)
    distintos = {
        k: (MENSAJES[k], v) for k, v in nuevas.items() if normalizar(MENSAJES.get(k, v)) != v
    }
    assert not faltan, faltan
    assert not distintos, distintos


def test_las_cantidades_tienen_su_gemela_en_singular():
    """[006] contracts/mensajes.md, "Cantidades": las claves con cantidad tienen su ``_uno``."""
    for clave in ("sim.pendientes", "sim.barra_premios", "sim.sin_premios"):
        assert f"{clave}_uno" in MENSAJES, clave
