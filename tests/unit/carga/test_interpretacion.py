"""[004] RN-01 a RN-08, RN-10, RN-12, RN-13, contracts/carga.md § 3.1 a § 3.4 (T020)."""

from decimal import Decimal

import pytest

from dominio.carga.tipos import NO_CORRESPONDE, NO_DISPONIBLE, SIN_DETERMINAR, Valor
from dominio.tipos import Modalidad
from tests import cargas_muestras as muestras
from tests.unit.carga.apoyo import armar, fila_de, filas_3_0, sorteo_de, sorteos_de

M = Modalidad


def _sorteo(filas):
    return sorteo_de(armar(filas))


def _codigos(sorteo):
    return [a.codigo for a in sorteo.advertencias]


# --- Sorteo (§ 3.1) -------------------------------------------------------------------------


def test_fecha_valida():
    sorteo = sorteo_de(muestras.valido_3_0(), 3420)
    assert sorteo.fecha == Valor(muestras.FECHA_BASE)


@pytest.mark.parametrize("estado", ["No disponible", "Sin determinar"])
def test_fecha_sin_valor(estado):
    filas = filas_3_0()
    for fila in filas:
        fila["sorteo_fecha"] = estado
    assert _sorteo(filas).fecha in (NO_DISPONIBLE, SIN_DETERMINAR)


def test_no_recuperado_no_se_carga_con_sus_motivos():
    sorteo = sorteo_de(muestras.estados_3_0(), 3425)
    assert sorteo.no_cargar.startswith("No recuperado: no se carga")
    assert "Ninguna fuente informa este número de sorteo" in sorteo.no_cargar
    assert not sorteo.modalidades


def test_datos_del_sorteo_distintos_entre_filas():
    filas = filas_3_0()
    filas[3]["sorteo_estado"] = "Recuperado parcialmente"
    sorteo = _sorteo(filas)
    assert sorteo.no_cargar
    assert len(sorteo.errores) == len(filas)
    assert {e.codigo for e in sorteo.errores} == {"DATOS_SORTEO"}
    assert sorteo.errores[0].texto == (
        "Fila 2: los datos del sorteo 3420 no coinciden con los de sus otras filas"
    )


def test_con_inconsistencias_se_advierte():
    assert "CON_INCONSISTENCIAS" in _codigos(sorteo_de(muestras.estados_3_0(), 3424))


# --- Modalidades (§ 3.2) --------------------------------------------------------------------


def test_modalidades_informadas_y_no_informadas():
    sorteo = sorteo_de(muestras.valido_3_0(), 3420)
    assert all(sorteo.modalidades[m].informada for m in M)
    filas = [f for f in filas_3_0() if f["modalidad"] != "Siempre Sale"]
    no_informada = dict(fila_de(filas_3_0(), "Siempre Sale", "Categoría ganadora"))
    no_informada.update(
        categoria="No disponible",
        observaciones="No informada por las fuentes",
        **{c: "No disponible" for c in ("aciertos", "ganadores", "pozo_destinado")},
        importe_individual="No disponible",
        estado_pozo="No disponible",
        **{f"numero_{i}": "No disponible" for i in range(1, 7)},
    )
    sorteo = _sorteo([*filas, no_informada])
    assert sorteo.modalidades[M.SIEMPRE_SALE].informada is False


# --- Números (§ 3.3) ------------------------------------------------------------------------


def test_numeros_validos():
    sorteo = sorteo_de(muestras.valido_3_0(), 3420)
    numeros = sorteo.modalidades[M.PRIMER_SORTEO].numeros
    assert isinstance(numeros.dato.v, frozenset) and len(numeros.dato.v) == 6
    assert numeros.observado is None
    assert sorteo.modalidades[M.PREMIO_EXTRA].numeros is None


def test_numeros_con_discrepancia_quedan_observados():
    filas = filas_3_0()
    for fila in filas:
        if fila["modalidad"] == "La Segunda":
            fila["discrepancias"] = "numeros: Valor distinto — 01 02 03 04 05 06 (quiniya.com.ar)"
    numeros = _sorteo(filas).modalidades[M.LA_SEGUNDA].numeros
    assert numeros.dato is not None and "Valor distinto" in numeros.observado


@pytest.mark.parametrize(
    ("estado", "codigo"),
    [("No disponible", "NUMEROS_NO_DISPONIBLES"), ("Sin determinar", "NUMEROS_SIN_DETERMINAR")],
)
def test_numeros_sin_valor_no_se_cargan(estado, codigo):
    filas = filas_3_0()
    for fila in filas:
        if fila["modalidad"] == "Revancha":
            fila["numero_4"] = estado
    sorteo = _sorteo(filas)
    assert sorteo.modalidades[M.REVANCHA].numeros is None
    assert codigo in _codigos(sorteo)


def test_numeros_distintos_entre_filas():
    filas = filas_3_0()
    segunda = fila_de(filas, "Tradicional", "Segundo Premio")
    segunda["numero_6"] = "45" if segunda["numero_6"] != "45" else "44"
    sorteo = _sorteo(filas)
    assert sorteo.modalidades[M.PRIMER_SORTEO].numeros is None
    assert [e.codigo for e in sorteo.errores] == ["NUMEROS"]
    assert "Tradicional – Primer Sorteo" in sorteo.errores[0].texto


def test_numeros_no_ascendentes_no_se_cargan():
    filas = filas_3_0()
    for fila in filas:
        if fila["modalidad"] == "Siempre Sale":
            fila["numero_1"], fila["numero_2"] = fila["numero_2"], fila["numero_1"]
    sorteo = _sorteo(filas)
    assert sorteo.modalidades[M.SIEMPRE_SALE].numeros is None
    assert [e.codigo for e in sorteo.errores] == ["VALOR"]


def test_pozo_extra_no_corresponde_y_su_union():
    mod = sorteo_de(muestras.valido_3_0(), 3420).modalidades[M.PREMIO_EXTRA]
    assert mod.numeros is None
    assert isinstance(mod.numeros_pozo_extra.v, frozenset)


# --- Premios (§ 3.4) ------------------------------------------------------------------------


def test_categorias_de_cada_modalidad():
    sorteo = sorteo_de(muestras.valido_3_0(), 3420)
    assert set(sorteo.modalidades[M.PRIMER_SORTEO].categorias) == {"PRIMER", "SEGUNDO", "TERCER"}
    assert set(sorteo.modalidades[M.REVANCHA].categorias) == {"UNICO"}
    assert set(sorteo.modalidades[M.SIEMPRE_SALE].categorias) == {"GANADORA"}


def test_categoria_de_n_aciertos_no_se_carga():
    sorteo = sorteo_de(muestras.estados_3_0(), 3424)
    assert "ACIERTOS_5" not in sorteo.modalidades[M.PRIMER_SORTEO].categorias
    aviso = next(a for a in sorteo.advertencias if a.codigo == "CATEGORIA_N_ACIERTOS")
    assert aviso.texto.startswith("Categoría de 5 aciertos:")


@pytest.mark.parametrize("valor", [0, 3, 6])
def test_aciertos_de_siempre_sale(valor):
    filas = filas_3_0()
    fila_de(filas, "Siempre Sale", "Categoría ganadora")["aciertos"] = str(valor)
    mod = _sorteo(filas).modalidades[M.SIEMPRE_SALE]
    assert mod.aciertos_categoria_ganadora.dato == Valor(valor)


@pytest.mark.parametrize("valor", [6, 5, 4])
def test_aciertos_de_premio_extra(valor):
    filas = filas_3_0()
    fila_de(filas, "Pozo Extra", "Categoría ganadora")["aciertos"] = str(valor)
    mod = _sorteo(filas).modalidades[M.PREMIO_EXTRA]
    assert mod.aciertos_categoria_ganadora.dato == Valor(valor)
    assert mod.sin_ganadores.dato == Valor(False)


def test_premio_extra_sin_ganadores():
    mod = sorteo_de(muestras.estados_3_0(), 3424).modalidades[M.PREMIO_EXTRA]
    assert mod.sin_ganadores.dato == Valor(True)
    assert mod.aciertos_categoria_ganadora.dato is NO_CORRESPONDE


def test_aciertos_fijos_distintos_se_advierten():
    filas = filas_3_0()
    fila_de(filas, "Tradicional", "Tercer Premio")["aciertos"] = "3"
    sorteo = _sorteo(filas)
    aviso = next(a for a in sorteo.advertencias if a.codigo == "ACIERTOS_DISTINTOS")
    assert (
        aviso.texto == "Tercer Premio de Tradicional – Primer Sorteo: el archivo informa 3 aciertos"
    )


@pytest.mark.parametrize(
    ("valor", "esperado", "observado"),
    [
        ("12", Valor(12), False),
        ("0", Valor(0), False),
        ("No disponible", NO_DISPONIBLE, False),
        ("Sin determinar", SIN_DETERMINAR, True),
    ],
)
def test_ganadores_con_cada_estado(valor, esperado, observado):
    filas = filas_3_0()
    fila = fila_de(filas, "Tradicional", "Tercer Premio")
    fila["ganadores"] = valor
    fila["estado_pozo"] = "Sin determinar"
    dato = _sorteo(filas).modalidades[M.PRIMER_SORTEO].categorias["TERCER"].ganadores
    assert dato.dato == esperado
    assert (dato.observado is not None) is observado
    assert dato.valor != 0 or valor == "0"


@pytest.mark.parametrize("columna", ["pozo_destinado", "importe_individual"])
@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        ("1234.50", Valor(Decimal("1234.50"))),
        ("No disponible", NO_DISPONIBLE),
        ("Sin determinar", SIN_DETERMINAR),
    ],
)
def test_importes_con_cada_estado(columna, valor, esperado):
    filas = filas_3_0()
    fila = fila_de(filas, "Revancha", "Premio Revancha")
    fila[columna] = valor
    fila["procedencia"] = ""
    categoria = _sorteo(filas).modalidades[M.REVANCHA].categorias["UNICO"]
    dato = (
        categoria.importe_categoria if columna == "pozo_destinado" else categoria.importe_individual
    )
    assert dato.dato == esperado


def test_no_corresponde_de_la_1_0_queda_no_disponible():
    sorteo = sorteo_de(muestras.valido_1_0(), 3410)
    dato = sorteo.modalidades[M.PRIMER_SORTEO].categorias["PRIMER"].importe_individual
    assert dato.dato is NO_CORRESPONDE and dato.valor is None and not dato.cargable


def test_estado_pozo_incoherente():
    filas = filas_3_0()
    fila_de(filas, "Tradicional", "Primer Premio")["estado_pozo"] = "Con ganadores"
    assert "ESTADO_POZO_INCOHERENTE" in _codigos(_sorteo(filas))


def test_estado_pozo_pendiente_deja_los_datos_no_disponibles():
    filas = filas_3_0()
    fila_de(filas, "Tradicional", "Segundo Premio")["estado_pozo"] = "Pendiente"
    categoria = _sorteo(filas).modalidades[M.PRIMER_SORTEO].categorias["SEGUNDO"]
    assert categoria.ganadores.dato is NO_DISPONIBLE
    assert categoria.importe_individual.dato is NO_DISPONIBLE


def test_calculados_previstos_se_cargan_con_su_calculo():
    mod = sorteo_de(muestras.valido_3_0(), 3420).modalidades[M.PRIMER_SORTEO]
    vacante = mod.categorias["PRIMER"].importe_individual
    assert vacante.dato == Valor(Decimal("0.00")) and vacante.calculo == "sin ganadores"
    pozo = mod.categorias["SEGUNDO"].importe_categoria
    assert isinstance(pozo.dato, Valor) and pozo.calculo == "importe individual × ganadores"
    assert pozo.observado is None


def test_otro_calculado_queda_no_disponible_sin_observar():
    filas = filas_3_0()
    fila = fila_de(filas, "Tradicional", "Tercer Premio")
    fila["procedencia"] = "ganadores: Calculado: estimación propia"
    sorteo = _sorteo(filas)
    dato = sorteo.modalidades[M.PRIMER_SORTEO].categorias["TERCER"].ganadores
    assert dato.dato is NO_DISPONIBLE and dato.observado is None
    aviso = next(a for a in sorteo.advertencias if a.codigo == "CALCULO_NO_PREVISTO")
    assert aviso.texto.endswith("el valor fue calculado de una forma no prevista y no se carga")


def test_calculado_de_otra_forma_en_una_columna_prevista():
    filas = filas_3_0()
    fila = fila_de(filas, "Tradicional", "Tercer Premio")
    fila["procedencia"] = "pozo_destinado: Calculado: sin ganadores"
    dato = _sorteo(filas).modalidades[M.PRIMER_SORTEO].categorias["TERCER"].importe_categoria
    assert dato.dato is NO_DISPONIBLE


def test_metadatos_conservados_como_texto():
    sorteo = sorteo_de(muestras.estados_3_0(), 3424)
    tercer = sorteo.modalidades[M.LA_SEGUNDA].categorias["TERCER"].importe_individual
    assert tercer.discrepancia.startswith("importe_individual: Valor distinto — 5015.00")
    assert "Valor distinto" in tercer.observado
    revancha = sorteo.modalidades[M.REVANCHA].categorias["UNICO"].ganadores
    assert revancha.sin_corroborar and revancha.observado is None
    assert revancha.procedencia and revancha.procedencia[0].startswith("numerosganadores.com.ar")
    assert sorteo.metadatos() == {
        "estado": "Con inconsistencias",
        "motivos": ["Las fuentes informan importes distintos"],
        "combina_fuentes": True,
        "sin_corroborar": True,
    }
    assert "SIN_CORROBORAR" in _codigos(sorteo)


def test_procedencia_no_reconocida():
    filas = filas_3_0()
    filas[0]["procedencia"] = "ganadores: un sitio cualquiera"
    sorteo = _sorteo(filas)
    aviso = next(a for a in sorteo.advertencias if a.codigo == "PROCEDENCIA_NO_RECONOCIDA")
    assert aviso.texto == "Procedencia no reconocida" and aviso.fila == 2
    assert not sorteo.errores


def test_un_sorteo_por_numero_en_orden():
    assert [s.numero for s in sorteos_de(muestras.valido_3_0())] == [3420, 3421, 3422]
