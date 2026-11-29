"""[004] R-23, SC-013 (T135): una sola evaluación por bloque.

``revisar_para_publicar`` (publicación individual) y ``evaluar_versiones`` (listado y lote) dan
exactamente lo mismo para cada bloque pendiente, y la evaluación en bloque no consulta por bloque.
"""

from datetime import date

import pytest

from dominio.revision_sorteo import SituacionRevision
from resultados import servicios
from resultados.models import ESTADOS_EN_TRABAJO, VersionNumeros, VersionPremios
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
HOY = date(2026, 11, 26)

#: Lo que la publicación individual devolvía antes de dividir la función (referencia fijada
#: con el código de [001] y 004 HU-02): códigos de (bloqueantes, advertencias) por caso.
REFERENCIA = {
    ("observado", "PRIMER_SORTEO", "numeros"): (["OBSERVADO"], []),
    ("sin_fuente", "PRIMER_SORTEO", "numeros"): (["SIN_FUENTE"], []),
    ("perdida", "PRIMER_SORTEO", "premios"): ([], ["PERDIDA_DATO", "PERDIDA_DATO"]),
    ("mismos_numeros", "LA_SEGUNDA", "numeros"): ([], ["NUMEROS_IGUALES"]),
    ("listo", "REVANCHA", "premios"): ([], []),
}


def _pendientes(numeros):
    filtro = {
        "estado__in": ESTADOS_EN_TRABAJO,
        "modalidad_concurso__concurso__numero__in": numeros,
    }
    return [
        *VersionNumeros.objects.filter(**filtro).select_related("modalidad_concurso__concurso"),
        *VersionPremios.objects.filter(**filtro).select_related("modalidad_concurso__concurso"),
    ]


def _codigos(observaciones):
    return [o.codigo for o in observaciones]


def test_la_publicacion_individual_conserva_su_resultado():
    escenario = crear_escenario_listado(cantidad=12)
    for (caso, modalidad, bloque), esperado in REFERENCIA.items():
        modelo = VersionNumeros if bloque == "numeros" else VersionPremios
        version = modelo.objects.get(
            estado__in=ESTADOS_EN_TRABAJO,
            modalidad_concurso__concurso__numero=escenario[caso],
            modalidad_concurso__modalidad=modalidad,
        )
        bloqueantes, advertencias = servicios.revisar_para_publicar(version, hoy=HOY)
        assert (_codigos(bloqueantes), _codigos(advertencias)) == esperado, caso


def test_evaluacion_en_bloque_igual_a_la_individual():
    escenario = crear_escenario_listado(cantidad=12)
    versiones = _pendientes(escenario.todos)
    evaluaciones = servicios.evaluar_versiones(versiones, hoy=HOY)
    assert len(evaluaciones) == len(versiones)
    for version in versiones:
        individual = servicios.revisar_para_publicar(version, hoy=HOY)
        evaluacion = evaluaciones[servicios.clave_version(version)]
        assert [list(evaluacion.bloqueantes), list(evaluacion.advertencias)] == list(individual)


def test_sin_corroborar_cuenta_como_advertencia_en_la_evaluacion():
    """R-23: la publicación individual no lo exige, pero la columna y el lote lo cuentan."""
    escenario = crear_escenario_listado(cantidad=12)
    versiones = [
        v
        for v in _pendientes([escenario["sin_corroborar"]])
        if isinstance(v, VersionNumeros) and v.modalidad_concurso.modalidad == "PRIMER_SORTEO"
    ]
    evaluacion = servicios.evaluar_versiones(versiones, hoy=HOY)[
        servicios.clave_version(versiones[0])
    ]
    assert evaluacion.sin_corroborar
    assert evaluacion.situacion is SituacionRevision.CON_ADVERTENCIAS
    assert servicios.revisar_para_publicar(versiones[0], hoy=HOY) == ([], [])


@pytest.mark.parametrize("cantidad", [20, 60])
def test_la_evaluacion_en_bloque_no_consulta_por_bloque(cantidad, django_assert_max_num_queries):
    escenario = crear_escenario_listado(cantidad=cantidad, con_pendientes=cantidad)
    versiones = _pendientes(escenario.todos)
    with django_assert_max_num_queries(8):
        servicios.evaluar_versiones(versiones, hoy=HOY)
