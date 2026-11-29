"""[004] RN-14, RN-15, R-03, AC-1.8: lectura estricta de un archivo (T019)."""

import pytest

from dominio.carga.gramaticas import COLUMNAS_3_0
from dominio.carga.lectura import leer_archivo
from dominio.carga.limites import MAX_BYTES_ARCHIVO
from dominio.carga.tipos import ArchivoIlegible, ArchivoLeido
from dominio.mensajes import mensaje
from tests import cargas_muestras as muestras
from tests.unit.carga.apoyo import armar, fila_de, filas_3_0, leer


def _motivo(nombre: str, contenido: bytes) -> ArchivoIlegible:
    resultado = leer_archivo(nombre, contenido)
    assert isinstance(resultado, ArchivoIlegible), resultado
    return resultado


# --- Los ocho motivos de RN-15, en el orden de R-03 ----------------------------------------


@pytest.mark.parametrize(
    ("nombre", "contenido", "codigo", "clave"),
    [
        ("resultados.txt", muestras.valido_3_0(), "NO_CSV", "carga.motivo_no_csv"),
        ("latin1.csv", muestras.motivo_latin1(), "CODIFICACION", "carga.motivo_codificacion"),
        ("con-bom.csv", muestras.motivo_bom(), "CODIFICACION", "carga.motivo_codificacion"),
        ("lf.csv", muestras.motivo_fin_de_linea(), "FIN_DE_LINEA", "carga.motivo_fin_de_linea"),
        ("vacio.csv", muestras.motivo_vacio(), "VACIO", "carga.motivo_vacio"),
        ("solo.csv", muestras.motivo_solo_encabezado(), "VACIO", "carga.motivo_vacio"),
        ("roto.csv", muestras.encabezado_roto(), "ENCABEZADO", "carga.motivo_encabezado"),
        ("v4.csv", muestras.motivo_version_4(), "VERSION", "carga.motivo_version"),
        (
            "sin.csv",
            muestras.motivo_sin_filas_validas(),
            "SIN_FILAS_VALIDAS",
            "carga.motivo_sin_filas",
        ),
    ],
)
def test_motivos_de_rn_15(nombre, contenido, codigo, clave):
    resultado = _motivo(nombre, contenido)
    assert resultado.codigo == codigo
    assert resultado.texto == mensaje(clave)


def test_motivo_tamano():
    resultado = _motivo("grande.csv", b"x" * (MAX_BYTES_ARCHIVO + 1))
    assert resultado.codigo == "TAMANO"
    assert resultado.texto == "El archivo grande.csv supera el tamaño máximo de 5 MB"


def test_texto_del_encabezado_alterado_es_el_de_la_spec():
    resultado = _motivo("encabezado-roto.csv", muestras.encabezado_roto())
    assert resultado.texto == "El encabezado no corresponde a ninguna versión del contrato"


def test_orden_de_comprobacion():
    """Un .txt con BOM y \\n: el primer motivo es el de la extensión (R-03)."""
    contenido = b"\xef\xbb\xbf" + muestras.motivo_fin_de_linea()
    assert _motivo("a.txt", contenido).codigo == "NO_CSV"
    assert _motivo("a.csv", contenido).codigo == "CODIFICACION"
    assert isinstance(leer_archivo("A.CSV", muestras.valido_3_0()), ArchivoLeido)


def test_cr_suelto_es_fin_de_linea_invalido():
    contenido = muestras.valido_3_0().replace(b"\r\n", b"\r", 1)
    assert _motivo("a.csv", contenido).codigo == "FIN_DE_LINEA"


def test_saltos_dentro_de_comillas_no_son_fin_de_linea():
    filas = filas_3_0()
    filas[0]["observaciones"] = "línea uno\nlínea dos"
    leido = leer(armar(filas))
    assert not leido.errores
    assert leido.filas[0].observaciones == ("línea uno\nlínea dos",)


# --- Versión de las filas (RN-15 (7) y RN-14) ---------------------------------------------


def test_version_distinta_en_algunas_filas_es_error_de_fila():
    filas = filas_3_0()
    filas[2]["version_contrato"] = "2.0"
    leido = leer(armar(filas))
    (error,) = leido.errores
    assert error.codigo == "VERSION" and error.fila == 4
    assert error.texto == (
        "Fila 4: la versión del contrato 2.0 no coincide con la del encabezado (3.0)"
    )
    assert len(leido.filas) == len(filas) - 1


# --- Errores de fila (RN-14) ------------------------------------------------------------


def _error(filas, **esperado):
    leido = leer(armar(filas))
    (error,) = leido.errores
    for campo, valor in esperado.items():
        assert getattr(error, campo) == valor, (campo, error)
    return error


def test_numero_fuera_de_rango_ac_1_8():
    leido = leer(muestras.parcial_3_0(), "parcial-3.0.csv")
    (error,) = leido.errores
    assert error.fila == 12 and error.codigo == "VALOR" and error.columna == "numero_3"
    assert error.texto == "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45"
    assert 12 not in {f.fila for f in leido.filas}
    assert len(leido.filas) == leido.total_filas - 1


def test_columnas_de_mas_o_de_menos():
    filas = filas_3_0()
    contenido = armar(filas).replace(b"\r\n3.0,", b"\r\n3.0,extra,", 1)
    leido = leer(contenido)
    (error,) = leido.errores
    assert error.codigo == "COLUMNAS" and error.fila == 2
    assert error.texto == "Fila 2: tiene 26 columnas y el encabezado tiene 25"


def test_columna_de_valor_vacia():
    filas = filas_3_0()
    filas[0]["ganadores"] = ""
    _error(filas, codigo="VACIA", columna="ganadores", fila=2)


def test_columnas_de_texto_vacias_son_validas():
    filas = filas_3_0()
    for columna in ("sorteo_motivos", "datos_sin_corroborar", "discrepancias", "observaciones"):
        filas[0][columna] = ""
    filas[0]["procedencia"] = ""
    assert not leer(armar(filas)).errores


@pytest.mark.parametrize(
    ("columna", "valor"),
    [
        ("ganadores", "-1"),
        ("ganadores", "uno"),
        ("pozo_destinado", "1100000000"),
        ("pozo_destinado", "1.100.000.000,00"),
        ("importe_individual", "No corresponde"),
        ("sorteo_estado", "Recuperadísimo"),
        ("sorteo_fecha", "2026-02-30"),
        ("aciertos", "7"),
        ("aciertos", "Sin ganadores"),
        ("estado_pozo", "Acumulado"),
        ("sorteo_combina_fuentes", "Si"),
        ("categoria", "Cuarto Premio"),
    ],
)
def test_valor_fuera_de_los_posibles(columna, valor):
    filas = filas_3_0()
    filas[0][columna] = valor
    leido = leer(armar(filas))
    (error,) = leido.errores
    assert error.fila == 2 and error.columna == columna
    assert error.codigo in ("VALOR", "FORMULA")


def test_no_corresponde_en_numeros_fuera_de_pozo_extra():
    filas = filas_3_0()
    filas[0]["numero_1"] = "No corresponde"
    _error(filas, codigo="VALOR", columna="numero_1")


def test_categoria_ajena_a_la_modalidad():
    filas = filas_3_0()
    fila_de(filas, "Revancha", "Premio Revancha")["categoria"] = "Primer Premio"
    error = _error(filas, codigo="CATEGORIA")
    assert error.texto.endswith("la categoría Primer Premio no pertenece a Revancha")


def test_fila_repetida_se_informan_las_dos():
    filas = filas_3_0()
    filas.insert(3, dict(filas[1]))
    leido = leer(armar(filas))
    assert [e.codigo for e in leido.errores] == ["REPETIDA", "REPETIDA"]
    assert [e.fila for e in leido.errores] == [3, 5]
    assert leido.errores[0].texto == (
        "Fila 3: repite el sorteo 3420, Tradicional – Primer Sorteo, Segundo Premio de la fila 5"
    )
    assert leido.errores[1].texto.endswith("de la fila 3")
    assert all(f.fila not in (3, 5) for f in leido.filas)


@pytest.mark.parametrize("prefijo", ["=", "+", "-", "@", "\t", "\r"])
def test_celda_con_formula_sin_apostrofo(prefijo):
    filas = filas_3_0()
    filas[0]["observaciones"] = f"{prefijo}SUMA(A1:A2)"
    error = _error(filas, codigo="FORMULA", columna="observaciones", fila=2)
    assert "apóstrofo" in error.texto


def test_el_apostrofo_de_proteccion_se_quita():
    filas = filas_3_0()
    filas[0]["observaciones"] = "'=SUMA(A1:A2)"
    leido = leer(armar(filas))
    assert not leido.errores
    assert leido.filas[0].observaciones == ("=SUMA(A1:A2)",)


def test_valor_citado_recortado_a_40_caracteres():
    filas = filas_3_0()
    filas[0]["ganadores"] = "x" * 80
    error = _error(filas, codigo="VALOR")
    citado = error.texto.split("el valor ", 1)[1].split(" no es válido", 1)[0]
    assert len(citado) == 40


def test_ninguna_celda_se_evalua():
    filas = filas_3_0()
    filas[0]["ganadores"] = "1e3"
    filas[1]["pozo_destinado"] = "__import__('os')"
    leido = leer(armar(filas))
    assert {e.codigo for e in leido.errores} == {"VALOR"}


def test_numero_de_fila_cuenta_el_encabezado():
    filas = filas_3_0()
    filas[4]["ganadores"] = "?"
    error = _error(filas, codigo="VALOR")
    assert error.fila == 6 and error.texto.startswith("Fila 6:")


def test_el_encabezado_debe_ser_exacto():
    texto = armar(filas_3_0()).replace(b"version_contrato", b"Version_contrato", 1)
    assert _motivo("a.csv", texto).codigo == "ENCABEZADO"
    assert len(COLUMNAS_3_0) == 25
