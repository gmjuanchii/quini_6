"""[001] RN-05 (enmienda del 22/12/2026): modalidades elegidas en una jugada."""

from datetime import date

import pytest

from dominio.comparacion import comparar_jugada
from dominio.modalidades import error_modalidades
from dominio.tipos import DatosConcurso, Modalidad

PS, LS, RV, SS, PE = Modalidad


@pytest.mark.parametrize(
    ("elegidas", "aplicables", "clave"),
    [
        ({PS}, set(Modalidad), None),
        (set(Modalidad), set(Modalidad), None),
        ({PS, LS, RV, PE}, None, None),
        (set(), set(Modalidad), "jugada.falta_modalidad"),
        ({PS, SS}, {PS, LS}, "jugada.modalidad_no_aplicable"),
        ({PE}, set(Modalidad), "admin.premio_extra_requiere"),
        ({PS, LS, PE}, None, "admin.premio_extra_requiere"),
    ],
)
def test_error_modalidades(elegidas, aplicables, clave):
    error = error_modalidades(elegidas, aplicables)
    assert (error and error[0]) == clave


def test_comparar_solo_las_elegidas_que_el_concurso_tiene():
    datos = DatosConcurso(date(2025, 3, 2), frozenset({PS, LS, RV}))
    jugada = frozenset({1, 2, 3, 4, 5, 6})
    assert [r.modalidad for r in comparar_jugada(jugada, datos, {LS, PS, SS})] == [PS, LS]
    assert [r.modalidad for r in comparar_jugada(jugada, datos)] == [PS, LS, RV]
