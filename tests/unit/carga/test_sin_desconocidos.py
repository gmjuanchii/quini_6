"""[004] SC-003, NFR-006: ningún desconocido termina como 0 ni como vacante (T023).

Con ``estados-3.0.csv`` (cada estado de [002] RN-20) y con su variante 1.0, ningún valor
``No disponible``, ``No corresponde``, ``Sin determinar`` ni ``Sin ganadores`` se convierte en
``0`` (ni en un importe ``0.00`` que no sea la vacante calculada de la 2.0/3.0) en los valores del
plan.
"""

import csv
import io

import pytest

from dominio.carga.gramaticas import CATEGORIAS
from dominio.carga.rotulos import ACIERTOS
from dominio.carga.tipos import PREMIOS
from dominio.tipos import Modalidad
from tests import cargas_muestras as muestras
from tests.unit.carga.apoyo import plan_de

DESCONOCIDOS = {"No disponible", "No corresponde", "Sin determinar", "Sin ganadores"}
COLUMNA_A_CAMPO = {
    "ganadores": "ganadores",
    "pozo_destinado": "importe_categoria",
    "importe_individual": "importe_individual",
}
MODALIDAD = {
    "Tradicional": Modalidad.PRIMER_SORTEO,
    "Tradicional – Primer Sorteo": Modalidad.PRIMER_SORTEO,
    "La Segunda": Modalidad.LA_SEGUNDA,
    "Tradicional – La Segunda": Modalidad.LA_SEGUNDA,
    "Revancha": Modalidad.REVANCHA,
    "Siempre Sale": Modalidad.SIEMPRE_SALE,
    "Pozo Extra": Modalidad.PREMIO_EXTRA,
    "Premio Extra": Modalidad.PREMIO_EXTRA,
}


def _estados_1_0() -> bytes:
    return muestras.a_bytes(muestras.a_1_0(muestras.estados_3_0().decode("utf-8")))


@pytest.mark.parametrize("contenido", [muestras.estados_3_0, _estados_1_0], ids=["3.0", "1.0"])
def test_ningun_desconocido_es_cero_ni_vacante(contenido):
    datos = contenido()
    plan = plan_de(datos, numero=3424)
    premios = {b.modalidad: b for b in plan.bloques if b.bloque == PREMIOS}
    revisados = 0
    for fila in csv.DictReader(io.StringIO(datos.decode("utf-8"), newline="")):
        if fila["sorteo_numero"] != "3424" or fila["categoria"] not in CATEGORIAS:
            continue
        modalidad = MODALIDAD[fila["modalidad"]]
        codigo = CATEGORIAS[fila["categoria"]]
        bloque = premios.get(modalidad)
        if bloque is None:
            continue
        for columna, campo in COLUMNA_A_CAMPO.items():
            if fila[columna] in DESCONOCIDOS:
                valor = bloque.valores[f"{codigo}.{campo}"]
                assert valor is None, (modalidad, codigo, columna, valor)
                revisados += 1
        if codigo == "GANADORA" and fila["aciertos"] in DESCONOCIDOS:
            assert bloque.valores[ACIERTOS] is None
    assert revisados >= 6
    for bloque in premios.values():
        for clave, valor in bloque.valores.items():
            if clave.endswith(".pozo_vacante_acumulado"):
                assert valor is None


def test_sin_ganadores_no_es_cero_ganadores():
    plan = plan_de(muestras.estados_3_0(), numero=3424)
    extra = next(
        b for b in plan.bloques if b.modalidad is Modalidad.PREMIO_EXTRA and b.bloque == PREMIOS
    )
    assert extra.valores["sin_ganadores"] is True
    assert extra.valores[ACIERTOS] is None
    assert extra.valores["GANADORA.importe_individual"] is None
