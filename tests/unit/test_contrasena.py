"""Requisitos de la contraseña nueva (rediseño de Crear cuenta, 09/12/2026; [001] NFR-005
enmendado). Mismos casos que ``frontend/src/lib/contrasena.test.ts``."""

from dominio.contrasena import REQUISITOS, es_segura, evaluar


def test_marca_cada_requisito_por_separado():
    assert evaluar("") == dict.fromkeys((n for n, _ in REQUISITOS), False)
    assert evaluar("abcdefghij") == {
        "largo": True,
        "mayuscula": False,
        "minuscula": True,
        "numero": False,
        "simbolo": False,
    }
    assert evaluar("A1-") == {
        "largo": False,
        "mayuscula": True,
        "minuscula": False,
        "numero": True,
        "simbolo": True,
    }


def test_letras_acentuadas_y_enie():
    assert evaluar("Ñ")["mayuscula"]
    assert evaluar("ñá")["minuscula"] and not evaluar("ñá")["mayuscula"]


def test_largo_en_caracteres():
    assert evaluar("🎱" * 9 + "a")["largo"]
    assert not evaluar("🎱" * 9)["largo"]


def test_solo_la_que_cumple_todo():
    assert es_segura("Quini-6-2026")
    assert not es_segura("Quini 6 2026")  # el espacio no es un símbolo
    assert not es_segura("quini-6-2026")
    assert not es_segura("Qu-6")
