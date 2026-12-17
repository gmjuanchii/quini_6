"""[006] T050, R-04, NFR-004, SC-003: rendimiento de la simulación con el histórico completo.

1.300 sorteos con las cinco modalidades, números y premios publicados, creados con
``bulk_create`` (sin pasar por los servicios). Cada simulación (``datos_publicados(None, None)``
+ ``simular``, lo que hace una consulta de la vista o de la API) debe tardar menos de 1,5 s, con
margen sobre los 2 s de NFR-004. Corre en la suite normal (SQLite) y, en la verificación final
(T052), también contra PostgreSQL en el entorno paritario. Los tiempos quedan en el informe de
pytest (``record_property("tiempos")``, visible con ``--junitxml``).
"""

import random
import time
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from dominio.simulacion import simular
from dominio.tipos import ORDEN_MODALIDADES, Modalidad
from resultados.consultas import datos_publicados
from resultados.models import (
    Concurso,
    EstadoVersion,
    ModalidadConcurso,
    PremioCategoria,
    VersionNumeros,
    VersionPremios,
)
from tests.fabricas import crear_usuario

pytestmark = pytest.mark.django_db

SORTEOS = 1300  # NFR-004: "alrededor de 1.300 sorteos" desde 2014
UMBRAL_SEGUNDOS = 1.5  # R-04
COMBINACIONES = [
    frozenset({3, 7, 11, 15, 28, 42}),
    frozenset({1, 2, 3, 4, 5, 6}),
    frozenset({0, 9, 18, 27, 36, 45}),
    frozenset({5, 12, 19, 26, 33, 40}),
    frozenset({8, 14, 21, 32, 40, 44}),
]
PE = Modalidad.PREMIO_EXTRA


def _categoria(azar: random.Random, version, codigo: str) -> PremioCategoria:
    ganadores = azar.choice([0, 0, 1, 3, 25, 180])
    importe = Decimal(azar.randint(1_000, 50_000_000)) if ganadores else Decimal("0.00")
    return PremioCategoria(
        version_premios=version,
        categoria=codigo,
        ganadores=ganadores,
        importe_categoria=importe * max(ganadores, 1),
        importe_individual=importe,
        pozo_vacante_acumulado=None,
    )


@pytest.fixture
def historico(db):
    """``SORTEOS`` sorteos de dos por semana desde 2014, todo publicado (semilla fija)."""
    azar = random.Random(6)
    autor = crear_usuario("rendimiento@prueba.local", admin=True)
    momento = timezone.now()
    publicada = {
        "estado": EstadoVersion.PUBLICADA,
        "fuente_descripcion": "Extracto sintético",
        "fuente_fecha_consulta": date(2026, 12, 1),
        "creada_por": autor,
        "actualizada_por": autor,
        "publicada_por": autor,
        "publicada_en": momento,
    }
    concursos = Concurso.objects.bulk_create(
        Concurso(
            numero=1000 + i,
            fecha_sorteo=date(2014, 1, 5) + timedelta(days=(7 * i) // 2),
            creado_por=autor,
        )
        for i in range(SORTEOS)
    )
    mcs = ModalidadConcurso.objects.bulk_create(
        ModalidadConcurso(concurso=c, modalidad=m.value)
        for c in concursos
        for m in ORDEN_MODALIDADES
    )
    numeros = []
    for mc in mcs:
        if mc.modalidad != PE.value:  # POZO EXTRA no tiene números propios (RN-15)
            n1, n2, n3, n4, n5, n6 = sorted(azar.sample(range(46), 6))
            numeros.append(
                VersionNumeros(
                    modalidad_concurso=mc, n1=n1, n2=n2, n3=n3, n4=n4, n5=n5, n6=n6, **publicada
                )
            )
    VersionNumeros.objects.bulk_create(numeros)
    premios = VersionPremios.objects.bulk_create(
        VersionPremios(
            modalidad_concurso=mc,
            aciertos_categoria_ganadora=(
                azar.choice([5, 6]) if mc.modalidad == Modalidad.SIEMPRE_SALE.value else None
            ),
            **publicada,
        )
        for mc in mcs
    )
    PremioCategoria.objects.bulk_create(
        _categoria(azar, version, codigo)
        for version, mc in zip(premios, mcs, strict=True)
        for codigo in Modalidad(mc.modalidad).categorias
    )


def test_simulacion_con_el_historico_completo(historico, record_property):
    """[006] R-04, NFR-004: cada una de las 5 combinaciones, por debajo de 1,5 s."""
    tiempos = []
    for combinacion in COMBINACIONES:
        inicio = time.perf_counter()
        simulacion = simular(combinacion, datos_publicados(None, None))
        tiempos.append(round(time.perf_counter() - inicio, 3))
        assert simulacion.sorteos_considerados == SORTEOS
    record_property("tiempos", tiempos)
    assert max(tiempos) < UMBRAL_SEGUNDOS, tiempos
