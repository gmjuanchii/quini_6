"""[004] HU-07 (T158): columna "Revisión" y su coincidencia con la publicación (SC-013).

AC-7.1 a AC-7.7, FR-033, RN-22.
"""

import re

import pytest

from dominio.revision_sorteo import SituacionRevision
from resultados import consultas, servicios
from resultados.models import Concurso
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"

ESPERADO = {
    # La fábrica deja Observados o sin fuente los dos bloques de Primer Sorteo, y los números
    # iguales afectan a Primer Sorteo y a La Segunda (dos bloques).
    "observado": "Con errores bloqueantes: 2 bloques",
    "sin_fuente": "Con errores bloqueantes: 2 bloques",
    "perdida": "Requiere publicación individual: 1 bloque",
    "mismos_numeros": "Con advertencias: 2 bloques",
    "sin_corroborar": "Con advertencias: 1 bloque",
    "listo": "Listo para publicar: 8 bloques",
    "publicado": "Sin pendientes",
    "en_revision": "Sin pendientes",
    "con_jugadas": "Sin pendientes",
}


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=12)


def _fila(html, numero):
    return re.search(rf'<tr[^>]*data-sorteo="{numero}".*?</tr>', html, re.S).group(0)


def test_cada_caso_con_su_situacion_icono_y_texto(cliente_admin, escenario):
    """AC-7.1 a AC-7.4 (con "Todos": los publicados no se ven por defecto, [004] D-24)."""
    html = cliente_admin.get(URL + "?estado=todos").content.decode()
    assert ">Revisión</th>" in html
    for caso, texto in ESPERADO.items():
        fila = _fila(html, escenario[caso])
        assert f"<span>{texto}</span>" in fila, caso
        assert 'aria-hidden="true"' in fila  # el icono es decorativo; el texto, el nombre


def test_filtrar_por_con_errores_bloqueantes(cliente_admin, escenario):
    html = cliente_admin.get(URL + "?revision=con_errores").content.decode()
    numeros = {int(n) for n in re.findall(r'data-sorteo="(\d+)"', html)}
    assert numeros == {escenario["observado"], escenario["sin_fuente"]}


def test_el_panel_muestra_la_misma_situacion(cliente_admin, escenario):
    """AC-7.5: el panel del sorteo muestra la situación y el texto que impide publicar."""
    panel = cliente_admin.get(f"{URL}{escenario['sin_fuente']}/").content.decode()
    assert "<span>Con errores bloqueantes: 2 bloques</span>" in panel
    assert "Falta registrar" in panel  # el mismo texto que impide publicar ([001] panel)


def test_la_columna_refleja_el_cambio_en_la_consulta_siguiente(cliente_admin, escenario, admin):
    """AC-7.7: resolver la observación cambia la columna."""
    from resultados.models import VersionNumeros

    concurso = Concurso.objects.get(numero=escenario["observado"])
    for version in VersionNumeros.objects.filter(
        modalidad_concurso__concurso=concurso, estado="OBSERVADO"
    ):
        servicios.resolver_observacion(admin, version)
    from resultados.models import VersionPremios

    for version in VersionPremios.objects.filter(
        modalidad_concurso__concurso=concurso, estado="OBSERVADO"
    ):
        servicios.resolver_observacion(admin, version)
    fila = _fila(cliente_admin.get(URL).content.decode(), escenario["observado"])
    assert "Listo para publicar" in fila


def test_coincide_con_lo_que_pasa_al_publicar(escenario, admin):
    """AC-7.6, SC-013: bloqueado no se publica; listo se publica sin confirmar advertencias;
    con advertencias (salvo solo "Sin corroborar") y la pérdida de dato piden confirmar."""
    ids = list(Concurso.objects.values_list("id", flat=True))
    versiones = consultas.versiones_pendientes(ids)
    evaluaciones = servicios.evaluar_versiones(versiones)
    assert versiones
    for version in versiones:
        evaluacion = evaluaciones[servicios.clave_version(version)]
        if evaluacion.situacion is SituacionRevision.CON_ERRORES:
            with pytest.raises(servicios.ErrorResultados):
                servicios.publicar(admin, version, True, True)
        elif evaluacion.situacion is SituacionRevision.LISTO:
            servicios.publicar(admin, version, False, True)
        elif evaluacion.advertencias:
            with pytest.raises(servicios.ErrorResultados):
                servicios.publicar(admin, version, False, True)
        else:  # solo "Sin corroborar": la publicación individual no lo exige (R-23)
            servicios.publicar(admin, version, False, True)
