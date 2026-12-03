"""[005] HU-06 (T102): patrón Detalle en Django (ui/patrones.md § 3.2 y § 5.3).

AC-6.2: en el panel del sorteo, el paso siguiente ("Revisar y publicar" o "Publicar corrección") es
el principal solo en el bloque listo para avanzar, calculado con la **misma** evaluación por bloque
que la publicación, el lote y el filtro "Revisión" ([004] RN-22): verdadero también con
advertencias; falso con errores bloqueantes, en Observado o sin versión en trabajo.
"""

import re

import pytest

from dominio.revision_sorteo import SituacionRevision
from resultados import consultas, servicios
from resultados.models import Concurso
from resultados.views_admin import _filas
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=12)


def _bloques(numero: int) -> list[dict]:
    concurso = Concurso.objects.get(numero=numero)
    return [b for f in _filas(concurso) for b in f["bloques"]]


@pytest.mark.parametrize(
    ("caso", "alguno_listo", "alguno_no_listo"),
    [
        ("listo", True, False),
        ("mismos_numeros", True, False),  # con advertencias: se publica confirmándolas
        ("perdida", True, False),  # publicación individual
        ("sin_fuente", True, True),  # Primer Sorteo con errores bloqueantes; el resto, listo
        ("observado", True, True),  # Primer Sorteo en Observado
        ("publicado", False, False),  # sin trabajo
    ],
)
def test_listo_para_avanzar_por_bloque(escenario, caso, alguno_listo, alguno_no_listo):
    bloques = _bloques(escenario[caso])
    listos = [b["listo_para_avanzar"] for b in bloques if b["trabajo"] is not None]
    assert any(listos) is alguno_listo
    assert (not all(listos)) is alguno_no_listo
    assert not any(b["listo_para_avanzar"] for b in bloques if b["trabajo"] is None)


def test_la_misma_evaluacion_que_la_publicacion(escenario):
    for caso in ("listo", "mismos_numeros", "perdida", "sin_fuente", "observado"):
        for b in _bloques(escenario[caso]):
            if b["trabajo"] is None:
                continue
            evaluacion = servicios.evaluar_versiones([b["trabajo"]])[
                consultas.clave_version(b["trabajo"])
            ]
            esperado = evaluacion.situacion is not SituacionRevision.CON_ERRORES
            assert b["listo_para_avanzar"] is esperado, (caso, b["bloque"])


def test_el_panel_dibuja_el_principal_solo_en_el_bloque_listo(cliente_admin, escenario):
    for caso, hay_principal in (("listo", True), ("publicado", False)):
        html = cliente_admin.get(f"{URL}{escenario[caso]}/").content.decode()
        principal = html[html.index("<main") :]
        enlaces = re.findall(r'<a [^>]*href="[^"]*/publicar/"[^>]*>', principal)
        variantes = {re.search(r'data-variante="(\w+)"', e).group(1) for e in enlaces}
        if hay_principal:
            assert "principal" in variantes, caso
        else:
            assert "principal" not in variantes, caso
