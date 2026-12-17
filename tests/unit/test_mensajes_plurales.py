"""[005] R-03, FR-004, AC-1.4: singular para 1 y plural para las demás cantidades.

Toda clave cuyo texto lleva una cantidad (``{n}``, ``{m}``, ``{total}``, ``{cantidad}``) tiene su
gemela ``‹clave›_uno``, salvo la lista cerrada de ``EXCLUIDAS`` (contracts/mensajes.md § 2,
"Excluidas de la regla", y las claves de la spec 005 sin sustantivo o invariables).
"""

import re

import pytest

from dominio.mensajes import MENSAJES, mensaje, mensaje_cantidad

CANTIDAD = re.compile(r"\{(n|m|total|cantidad)\}")

#: Lista cerrada: clave → motivo por el que no necesita gemela en singular.
EXCLUIDAS = {
    "rot.adm_categoria_ganadora": "una categoría premia 4 aciertos o más",
    "comp.numeros_resaltados": "el conjunto tiene 6 números o más",
    "rot.res_numeros_distintos": "el conjunto tiene 6 números o más",
    "rot.conjunto_explicacion": "el conjunto tiene 6 números o más",
    "pag.pagina": "sin sustantivo",
    "pag.ir_a": "sin sustantivo ([005] § 4)",
    "lote.sin_filtros": "la cantidad va entre paréntesis, sin sustantivo",
    "listado.filtros_n": "la cantidad va entre paréntesis, sin sustantivo ([005] § 4)",
    "adm.numero_posicion": "rótulo de posición (1 a 6), no una cantidad ([005] § 12)",
    "carga.sorteo_en_otro_archivo": "{n} es el número del sorteo, no una cantidad",
    "resumen.sin_cargar": "invariable ([005] § 4)",
    "resumen.en_borrador": "invariable ([005] § 4)",
    "resumen.con_correccion": "invariable ([005] § 4)",
    "resumen.bloques_publicados": "aprobado sin gemela: M es el total de bloques ([005] § 4)",
    "sim.numero_n": "rótulo de posición (1 a 6), no una cantidad ([006] § 2)",
    "sim.falta_numero": "{n} es la posición (1 a 6), no una cantidad ([006] § 3)",
    "sim.premios_modalidad": "sin sustantivo ([006] § 4)",
}


def test_toda_clave_con_cantidad_tiene_su_gemela_en_singular():
    sin_gemela = sorted(
        clave
        for clave, texto in MENSAJES.items()
        if not clave.endswith("_uno")
        and CANTIDAD.search(texto)
        and f"{clave}_uno" not in MENSAJES
        and clave not in EXCLUIDAS
    )
    assert not sin_gemela, sin_gemela


def test_la_lista_de_excluidas_no_tiene_claves_viejas():
    """Una excluida que ya no existe o que ganó su gemela sale de la lista."""
    sobran = [c for c in EXCLUIDAS if c not in MENSAJES or f"{c}_uno" in MENSAJES]
    assert not sobran, sobran


def test_cada_gemela_tiene_su_clave_base():
    huerfanas = [
        c for c in MENSAJES if c.endswith("_uno") and c.removesuffix("_uno") not in MENSAJES
    ]
    assert not huerfanas, huerfanas


@pytest.mark.parametrize(
    ("n", "esperado"),
    [
        (1, "Se elimina 1 jugada de usuarios"),
        (0, "Se eliminan 0 jugadas de usuarios"),
        (2, "Se eliminan 2 jugadas de usuarios"),
    ],
)
def test_mensaje_cantidad_elige_singular_solo_con_uno(n, esperado):
    assert mensaje_cantidad("eliminar.jugadas", n) == esperado


def test_mensaje_cantidad_pasa_n_salvo_que_venga_otro():
    """La cantidad que decide el número va como ``{n}``; si el texto usa ``{n}`` para otra cosa
    (por ejemplo, los procesados de ``ext.avance``), el valor explícito manda."""
    assert mensaje_cantidad("eliminar.jugadas", 3) == mensaje("eliminar.jugadas", n=3)
    assert mensaje_cantidad("ext.avance", 1, n=0, m=1) == "0 de 1 sorteo procesado"
    assert mensaje_cantidad("ext.avance", 3, n=2, m=3) == mensaje("ext.avance", n=2, m=3)


def test_mensaje_cantidad_sin_gemela_usa_la_clave_base():
    assert mensaje_cantidad("pag.pagina", 1, m=1) == "Página 1 de 1"  # [005] T134
