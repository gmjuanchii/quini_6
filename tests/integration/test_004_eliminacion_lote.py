"""[004] HU-10 (D-25, RN-27, FR-042 a FR-045): eliminar los sorteos seleccionados o filtrados.

Preparar sin modificar nada, solo los sorteos sin publicar y sin jugadas (los demás quedan fuera
con su motivo), confirmación, idempotencia, vencimiento y sesión (AC-10.1 a AC-10.4, AC-10.7,
AC-10.8); y el procesamiento en ``procesar_cargas`` con ``servicios.eliminar_concurso``: un sorteo
que cambió después de confirmar queda fuera y los eliminados no dejan rastro (AC-10.5, AC-10.6,
RN-25). Formularios comunes: funciona sin scripts.
"""

import re
from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.utils import timezone

from resultados.models import (
    Concurso,
    EliminacionLote,
    SorteoEliminacion,
    VersionNumeros,
)
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"
PREPARAR = URL + "eliminaciones/"
ELIMINABLES = ("observado", "sin_fuente", "mismos_numeros", "sin_corroborar", "listo")
FUERA = ("perdida", "publicado", "en_revision", "con_jugadas")


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=14, anios=(2024,), con_pendientes=2)


def _preparar(cliente, datos):
    respuesta = cliente.post(PREPARAR, datos)
    assert respuesta.status_code == 302, respuesta.content[:300]
    lote = EliminacionLote.objects.latest("id")
    assert respuesta["Location"] == f"{PREPARAR}{lote.pk}/"
    return lote


def _seleccion(*numeros, **filtros):
    return {"alcance": "seleccion", "numeros": [str(n) for n in numeros], **filtros}


def _trabajar():
    salida = StringIO()
    call_command("procesar_cargas", "--una-vez", stdout=salida)
    return salida.getvalue()


def test_el_listado_ofrece_casillas_y_botones(cliente_admin, escenario):
    """AC-10.1: una casilla por sorteo (del formulario ``eliminar-seleccion``), "Eliminar los
    seleccionados" y "Eliminar los ‹n› sorteos filtrados" con los filtros vigentes."""
    html = cliente_admin.get(URL + "?estado=todos&anio=2024").content.decode()
    numero = escenario["listo"]
    assert re.search(
        rf'<input type="checkbox" name="numeros" value="{numero}" form="eliminar-seleccion"', html
    )
    assert f"Seleccionar el sorteo N.º {numero}" in html
    seleccion = re.search(r'<form id="eliminar-seleccion".*?</form>', html, re.S).group(0)
    assert 'name="alcance" value="seleccion"' in seleccion
    assert "Eliminar los seleccionados" in seleccion
    assert 'name="anio" value="2024"' in seleccion
    assert 'name="estado" value="todos"' in seleccion
    filtrados = re.search(
        r'<form method="post" action="[^"]*eliminaciones/[^"]*"[^>]*>(?:(?!</form>).)*'
        r'value="filtrados".*?</form>',
        html,
        re.S,
    ).group(0)
    assert "Eliminar los 14 sorteos filtrados" in filtrados


def test_preparar_no_elimina_nada_y_clasifica(cliente_admin, escenario):
    """AC-10.2, AC-10.3, RN-27 a: solo los que no piden escribir su número se eliminan; los
    publicados, en revisión o con jugadas quedan fuera con su motivo."""
    todos = [escenario[c] for c in ELIMINABLES + FUERA]
    lote = _preparar(cliente_admin, _seleccion(*todos, estado="todos"))
    assert Concurso.objects.filter(numero__in=todos).count() == len(todos)
    clases = {f.concurso.numero: f.clase for f in lote.sorteos.select_related("concurso").all()}
    for caso in ELIMINABLES:
        assert clases[escenario[caso]] == SorteoEliminacion.Clase.ELIMINAR, caso
    for caso in FUERA:
        assert clases[escenario[caso]] == SorteoEliminacion.Clase.FUERA, caso
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "Todavía no se eliminó nada." in html
    assert "Esta acción no se puede deshacer." in html
    assert "Queda fuera: Está publicado, en revisión o tiene jugadas" in html
    assert "Eliminar 5 sorteos" in html
    assert 'data-variante="destructivo"' in html


def test_alcance_filtrados_toma_todos_los_que_cumplen_los_filtros(cliente_admin, escenario):
    """FR-043: "Eliminar los ‹n› sorteos filtrados" alcanza a todos los filtrados (por defecto,
    los no publicados, [004] D-24), no solo a la página visible."""
    lote = _preparar(cliente_admin, {"alcance": "filtrados"})
    assert lote.filtros == {} and not lote.seleccion
    numeros = set(lote.sorteos.values_list("concurso__numero", flat=True))
    assert {escenario[c] for c in ELIMINABLES} <= numeros
    assert escenario["publicado"] not in numeros


def test_sin_seleccion_vuelve_al_listado_con_el_aviso(cliente_admin, escenario):
    """AC-10.1: "Eliminar los seleccionados" sin ninguna casilla marcada."""
    respuesta = cliente_admin.post(PREPARAR, {"alcance": "seleccion", "anio": "2024"})
    assert respuesta.status_code == 302 and respuesta["Location"] == f"{URL}?anio=2024"
    assert not EliminacionLote.objects.exists()
    html = cliente_admin.get(respuesta["Location"]).content.decode()
    assert "Seleccione al menos un sorteo para eliminar." in html


def test_confirmar_y_procesar_elimina_sin_rastro(cliente_admin, escenario):
    """AC-10.4 a AC-10.6, RN-25: se eliminan con ``eliminar_concurso``; la eliminación guarda
    solo cuántos, nunca cuáles."""
    elegidos = [escenario["listo"], escenario["observado"], escenario["publicado"]]
    lote = _preparar(cliente_admin, _seleccion(*elegidos))
    respuesta = cliente_admin.post(f"{PREPARAR}{lote.pk}/confirmar/")
    assert respuesta.status_code == 302
    lote.refresh_from_db()
    assert lote.estado == EliminacionLote.Estado.EN_CURSO and lote.total == 2
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "0 de 2 sorteos procesados" in html and 'hx-trigger="every 3s"' in html
    assert "Eliminación 1: 2 eliminados, 1 fuera" in _trabajar().replace(str(lote.pk), "1", 1)
    lote.refresh_from_db()
    assert lote.estado == EliminacionLote.Estado.TERMINADA and lote.eliminados == 2
    assert not Concurso.objects.filter(numero__in=elegidos[:2]).exists()
    assert Concurso.objects.filter(numero=escenario["publicado"]).exists()
    assert list(lote.sorteos.values_list("concurso__numero", flat=True)) == [escenario["publicado"]]
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "Sorteos eliminados: 2. Sorteos que quedaron fuera: 1." in html
    assert f"N.º {escenario['listo']}" not in html


def test_un_sorteo_que_cambio_despues_de_confirmar_queda_fuera(cliente_admin, escenario):
    """RN-27 c: solo se elimina lo que se vio en la confirmación."""
    numero = escenario["listo"]
    lote = _preparar(cliente_admin, _seleccion(numero))
    cliente_admin.post(f"{PREPARAR}{lote.pk}/confirmar/")
    version = VersionNumeros.objects.filter(modalidad_concurso__concurso__numero=numero).first()
    version.actualizada_en = timezone.now() + timedelta(seconds=5)
    version.save(update_fields=["actualizada_en"])
    _trabajar()
    lote.refresh_from_db()
    assert lote.eliminados == 0 and Concurso.objects.filter(numero=numero).exists()
    fila = lote.sorteos.get()
    assert fila.resultado == SorteoEliminacion.Resultado.FUERA
    assert fila.motivo_resultado == "Cambió después de la confirmación"


def test_ninguno_eliminable_sin_boton(cliente_admin, escenario):
    """AC-10.8."""
    lote = _preparar(cliente_admin, _seleccion(escenario["publicado"], escenario["con_jugadas"]))
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "Ninguno de estos sorteos se puede eliminar desde aquí." in html
    assert "confirmar/" not in html
    respuesta = cliente_admin.post(f"{PREPARAR}{lote.pk}/confirmar/")
    assert respuesta.status_code == 200
    lote.refresh_from_db()
    assert lote.estado == EliminacionLote.Estado.PREPARADA


def test_confirmar_dos_veces_no_cambia_nada(cliente_admin, escenario):
    """AC-10.7: idempotente."""
    lote = _preparar(cliente_admin, _seleccion(escenario["listo"]))
    cliente_admin.post(f"{PREPARAR}{lote.pk}/confirmar/")
    lote.refresh_from_db()
    confirmada = lote.confirmada_en
    assert cliente_admin.post(f"{PREPARAR}{lote.pk}/confirmar/").status_code == 302
    lote.refresh_from_db()
    assert lote.confirmada_en == confirmada and lote.total == 1


def test_vencida_y_de_otra_sesion(cliente_admin, escenario, admin, client):
    """Como la publicación en lote: vencida u otra sesión → 404; confirmar vencida → listado."""
    lote = _preparar(cliente_admin, _seleccion(escenario["listo"]))
    client.force_login(admin)
    assert client.get(f"{PREPARAR}{lote.pk}/").status_code == 404
    EliminacionLote.objects.filter(pk=lote.pk).update(
        vence_en=timezone.now() - timedelta(minutes=1)
    )
    assert cliente_admin.get(f"{PREPARAR}{lote.pk}/").status_code == 404
    respuesta = cliente_admin.post(f"{PREPARAR}{lote.pk}/confirmar/")
    assert respuesta.status_code == 302 and respuesta["Location"] == URL
    _trabajar()
    assert not EliminacionLote.objects.filter(pk=lote.pk).exists()


def test_solo_administradores(cliente_a, escenario):
    assert cliente_a.post(PREPARAR, _seleccion(escenario["listo"])).status_code in (403, 404)
    assert Concurso.objects.filter(numero=escenario["listo"]).exists()
