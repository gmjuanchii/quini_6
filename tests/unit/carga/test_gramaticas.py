"""[004] FR-008, R-02, P-01, contracts/carga.md § 1: gramáticas 1.0, 2.0 y 3.0 (T018)."""

from datetime import date
from decimal import Decimal

import pytest

from dominio.carga.gramaticas import (
    COLUMNAS_1_0,
    COLUMNAS_2_0,
    COLUMNAS_3_0,
    GRAMATICAS,
    gramatica_por_encabezado,
    normalizar,
)
from dominio.carga.tipos import (
    NO_CORRESPONDE,
    NO_DISPONIBLE,
    FilaNormalizada,
    Valor,
    VersionContrato,
)
from dominio.extraccion.archivo_csv import ENCABEZADOS
from dominio.tipos import Modalidad
from tests import cargas_muestras as muestras
from tests.unit.carga.apoyo import fila_de, filas_3_0, leer

V1, V2, V3 = VersionContrato.V1_0, VersionContrato.V2_0, VersionContrato.V3_0


def test_encabezados_por_version():
    assert len(COLUMNAS_3_0) == 25 and len(COLUMNAS_2_0) == 27 and len(COLUMNAS_1_0) == 26
    assert COLUMNAS_2_0[20:22] == ("se_acumula_segun_fuente", "importe_trasladado")
    assert COLUMNAS_2_0[-1] == "numeros_pozo_extra" and "numeros_pozo_extra" not in COLUMNAS_1_0


def test_la_3_0_es_la_que_genera_la_extraccion():
    """R-02: si [002] cambia el contrato sin subir la versión, esta prueba se rompe."""
    assert tuple(ENCABEZADOS) == COLUMNAS_3_0


@pytest.mark.parametrize(
    ("columnas", "version"),
    [(COLUMNAS_1_0, "1.0"), (COLUMNAS_2_0, "2.0"), (COLUMNAS_3_0, "3.0")],
)
def test_version_por_encabezado_completo(columnas, version):
    assert gramatica_por_encabezado(list(columnas)).version.value == version
    alterado = list(columnas)
    alterado[1], alterado[2] = alterado[2], alterado[1]
    assert gramatica_por_encabezado(alterado) is None


@pytest.mark.parametrize(
    ("version", "texto", "modalidad"),
    [
        (V1, "Tradicional – Primer Sorteo", Modalidad.PRIMER_SORTEO),
        (V1, "Tradicional – La Segunda", Modalidad.LA_SEGUNDA),
        (V1, "Premio Extra", Modalidad.PREMIO_EXTRA),
        (V2, "Tradicional", Modalidad.PRIMER_SORTEO),
        (V2, "La Segunda", Modalidad.LA_SEGUNDA),
        (V3, "Pozo Extra", Modalidad.PREMIO_EXTRA),
        (V3, "Revancha", Modalidad.REVANCHA),
        (V3, "Siempre Sale", Modalidad.SIEMPRE_SALE),
    ],
)
def test_nombres_de_modalidad_por_version(version, texto, modalidad):
    assert GRAMATICAS[version].modalidades[texto] is modalidad


@pytest.mark.parametrize(("version", "texto"), [(V1, "Tradicional"), (V3, "Premio Extra")])
def test_nombre_de_otra_version_es_un_valor_invalido(version, texto):
    assert texto not in GRAMATICAS[version].modalidades
    error = normalizar(GRAMATICAS[version], 2, _celdas(version, modalidad=texto))
    assert error[1] == "modalidad"


def _celdas(version: VersionContrato, **cambios) -> dict[str, str]:
    fila = fila_de(filas_3_0(), "Tradicional", "Primer Premio")
    if version is not V3:
        fila = {
            **fila,
            "version_contrato": version.value,
            "se_acumula_segun_fuente": "No disponible",
            "importe_trasladado": "No disponible",
        }
        if version is V1:
            fila["modalidad"] = "Tradicional – Primer Sorteo"
    fila.update(cambios)
    return {c: fila[c] for c in GRAMATICAS[version].columnas}


def test_no_corresponde_en_el_importe_individual_solo_en_la_1_0():
    celdas = _celdas(V1, importe_individual="No corresponde")
    fila = normalizar(GRAMATICAS[V1], 2, celdas)
    assert isinstance(fila, FilaNormalizada) and fila.importe_individual is NO_CORRESPONDE
    error = normalizar(GRAMATICAS[V3], 2, _celdas(V3, importe_individual="No corresponde"))
    assert error[1] == "importe_individual"


@pytest.mark.parametrize("valor", ["Sí", "No", "No disponible", "Sin determinar"])
def test_se_acumula_segun_fuente_se_valida_y_se_ignora(valor):
    celdas = _celdas(V2, se_acumula_segun_fuente=valor)
    assert isinstance(normalizar(GRAMATICAS[V2], 2, celdas), FilaNormalizada)


@pytest.mark.parametrize("valor", ["No disponible", "Sin determinar"])
def test_importe_trasladado_se_valida_y_se_ignora(valor):
    celdas = _celdas(V1, importe_trasladado=valor)
    assert isinstance(normalizar(GRAMATICAS[V1], 2, celdas), FilaNormalizada)


@pytest.mark.parametrize(
    ("columna", "valor"), [("se_acumula_segun_fuente", "Quizás"), ("importe_trasladado", "10.00")]
)
def test_columnas_ignoradas_con_valor_invalido(columna, valor):
    error = normalizar(GRAMATICAS[V2], 2, _celdas(V2, **{columna: valor}))
    assert error[1] == columna


@pytest.mark.parametrize(
    ("nombre", "contenido"),
    [
        ("valido-1.0.csv", muestras.valido_1_0),
        ("valido-2.0.csv", muestras.valido_2_0),
        ("valido-3.0.csv", muestras.valido_3_0),
    ],
)
def test_cada_version_se_lleva_a_filas_normalizadas(nombre, contenido):
    leido = leer(contenido(), nombre)
    assert not leido.errores
    primera = leido.filas[0]
    assert primera.modalidad is Modalidad.PRIMER_SORTEO
    assert isinstance(primera.sorteo_fecha, Valor) and isinstance(primera.sorteo_fecha.v, date)
    assert isinstance(primera.numeros.v, tuple) and len(primera.numeros.v) == 6
    assert primera.categoria == "PRIMER" and primera.ganadores == Valor(0)
    assert isinstance(primera.pozo_destinado.v, Decimal)
    pozo_extra = [f for f in leido.filas if f.modalidad is Modalidad.PREMIO_EXTRA]
    assert pozo_extra and pozo_extra[0].numeros is NO_CORRESPONDE
    calculados = [t for f in leido.filas for ts in f.procedencia.values() for t in ts if t.calculo]
    if nombre == "valido-1.0.csv":
        assert pozo_extra[0].numeros_pozo_extra is NO_DISPONIBLE
        assert primera.importe_individual is NO_CORRESPONDE
        assert not calculados
    else:
        assert isinstance(pozo_extra[0].numeros_pozo_extra.v, frozenset)
        assert primera.importe_individual == Valor(Decimal("0.00"))
        assert primera.procedencia["importe_individual"][0].calculo == "sin ganadores"
        assert calculados


def test_procedencia_por_fuente_con_su_momento():
    tramos = leer(muestras.valido_3_0()).filas[0].procedencia["numeros"]
    assert [t.fuente for t in tramos] == ["numerosganadores.com.ar", "quiniya.com.ar"]
    assert tramos[0].direccion.startswith("https://numerosganadores.com.ar/")
    assert tramos[0].consultado_en.strftime("%Y-%m-%d %H:%M") == "2026-11-19 10:15"


def test_categorias_y_aciertos():
    filas = leer(muestras.estados_3_0()).filas
    codigos = {(f.modalidad, f.categoria) for f in filas if f.sorteo_numero == 3424}
    assert (Modalidad.PRIMER_SORTEO, "ACIERTOS_5") in codigos
    assert (Modalidad.REVANCHA, "UNICO") in codigos
    extra = next(f for f in filas if f.modalidad is Modalidad.PREMIO_EXTRA)
    assert extra.aciertos == Valor("Sin ganadores")
