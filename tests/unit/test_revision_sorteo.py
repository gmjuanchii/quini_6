"""[004] RN-22, R-23, data-model § 9: situación de revisión de un sorteo."""

import pytest

from dominio.consistencia import Observacion
from dominio.revision_sorteo import (
    SituacionRevision,
    evaluar_bloque,
    situacion,
)

S = SituacionRevision
OBSERVADO = Observacion("OBSERVADO", "Observado")
SIN_FUENTE = Observacion("SIN_FUENTE", "Falta registrar la fuente.")
PERDIDA = Observacion("PERDIDA_DATO", "Se pierde un dato publicado: Premio")
IGUALES = Observacion("NUMEROS_IGUALES", "Los seis números son iguales…")


@pytest.mark.parametrize(
    ("estado", "bloqueantes", "advertencias", "sin_corroborar", "esperada"),
    [
        ("OBSERVADO", [OBSERVADO], [], False, S.CON_ERRORES),
        ("OBSERVADO", [], [], False, S.CON_ERRORES),  # el estado alcanza
        ("BORRADOR", [SIN_FUENTE], [IGUALES], False, S.CON_ERRORES),
        ("BORRADOR", [], [PERDIDA, IGUALES], False, S.PUBLICACION_INDIVIDUAL),
        ("BORRADOR", [], [IGUALES], False, S.CON_ADVERTENCIAS),
        ("BORRADOR", [], [], True, S.CON_ADVERTENCIAS),  # "Sin corroborar" (RN-12)
        ("BORRADOR", [], [], False, S.LISTO),
    ],
)
def test_clasificacion_por_codigo(estado, bloqueantes, advertencias, sin_corroborar, esperada):
    evaluacion = evaluar_bloque(estado, bloqueantes, advertencias, sin_corroborar)
    assert evaluacion.situacion is esperada


def test_advertencias_a_confirmar_excluyen_la_perdida_de_dato():
    evaluacion = evaluar_bloque("BORRADOR", [], [PERDIDA, IGUALES])
    assert evaluacion.advertencias_a_confirmar == (IGUALES,)


def test_prioridad_y_cantidad_de_bloques():
    """AC-7.2: "Con errores bloqueantes: 2 bloques" aunque otros bloques estén listos."""
    evaluaciones = [
        evaluar_bloque("OBSERVADO", [OBSERVADO], []),
        evaluar_bloque("BORRADOR", [SIN_FUENTE], []),
        evaluar_bloque("BORRADOR", [], []),
        evaluar_bloque("BORRADOR", [], [IGUALES]),
    ]
    revision = situacion(evaluaciones)
    assert revision.situacion is S.CON_ERRORES
    assert revision.bloques_afectados == 2


@pytest.mark.parametrize(
    ("situaciones", "esperada", "cantidad"),
    [
        ([S.LISTO, S.PUBLICACION_INDIVIDUAL, S.CON_ADVERTENCIAS], S.PUBLICACION_INDIVIDUAL, 1),
        ([S.LISTO, S.CON_ADVERTENCIAS, S.CON_ADVERTENCIAS], S.CON_ADVERTENCIAS, 2),
        ([S.LISTO, S.LISTO, S.LISTO], S.LISTO, 3),
    ],
)
def test_orden_de_prioridad_de_rn22(situaciones, esperada, cantidad):
    from dominio.revision_sorteo import EvaluacionBloque

    revision = situacion(EvaluacionBloque(s) for s in situaciones)
    assert (revision.situacion, revision.bloques_afectados) == (esperada, cantidad)


def test_sin_bloques_pendientes_es_sin_pendientes():
    revision = situacion([])
    assert revision.situacion is S.SIN_PENDIENTES
    assert revision.bloques_afectados == 0


def test_cada_situacion_tiene_su_texto_en_el_catalogo():
    from dominio.mensajes import MENSAJES

    assert [MENSAJES[s.clave] for s in S] == [
        "Con errores bloqueantes",
        "Requiere publicación individual",
        "Con advertencias",
        "Listo para publicar",
        "Sin pendientes",
    ]
    assert S.desde_valor("listo") is S.LISTO
    assert S.desde_valor("otro") is None
