"""[004] HU-08 (T170, T171): publicar los sorteos filtrados.

Preparación sin escrituras en resultados, exclusiones con motivo, advertencias, cotejo obligatorio,
idempotencia, vencimiento y sesión (AC-8.1 a AC-8.4, AC-8.8, AC-8.9, AC-8.12, RN-23); y el
procesamiento en ``procesar_cargas``: una transacción por bloque, cambios después de confirmar,
pérdida del permiso, reanudación, registro e historial, aviso de terminado (AC-8.5 a AC-8.11,
FR-036, FR-037, P-05).
"""

import re
from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.db import connection
from django.utils import timezone

from resultados.models import (
    BloqueLote,
    Concurso,
    EstadoVersion,
    PublicacionLote,
    RegistroCambio,
    VersionNumeros,
    VersionPremios,
)
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"
PREPARAR = URL + "publicaciones/"


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=70, anios=(2023, 2024))


def _volcado_resultados():
    with connection.cursor() as cursor:
        tablas = [
            t
            for t in connection.introspection.table_names()
            if t.startswith("resultados_") and "lote" not in t
        ]
        return {t: cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tablas}


def _preparar(cliente, **filtros):
    respuesta = cliente.post(PREPARAR, filtros)
    assert respuesta.status_code == 302, respuesta.content[:300]
    lote = PublicacionLote.objects.latest("id")
    assert respuesta["Location"] == f"{PREPARAR}{lote.pk}/"
    return lote


def _confirmar(cliente, lote, cotejo=True, advertencias=True, **extra):
    datos = {}
    if cotejo:
        datos["cotejo"] = "on"
    if advertencias:
        datos["advertencias"] = "on"
    datos.update(extra)
    return cliente.post(f"{PREPARAR}{lote.pk}/confirmar/", datos)


def _trabajar():
    salida = StringIO()
    call_command("procesar_cargas", "--una-vez", stdout=salida)
    return salida.getvalue()


# --- Preparar y confirmar (T170) ------------------------------------------------------------


def test_el_listado_ofrece_el_boton_con_los_filtros(cliente_admin, escenario):
    html = cliente_admin.get(URL + "?anio=2024&revision=listo").content.decode()
    formulario = re.search(
        r'<form method="post" action="[^"]*publicaciones/[^"]*".*?</form>', html, re.S
    )
    # [005] AC-5.4: el botón dice a cuántos sorteos se aplica.
    assert formulario and re.search(
        r"Publicar (los \d+ sorteos|el sorteo) filtrados?", formulario.group(0)
    )
    assert 'name="anio" value="2024"' in formulario.group(0)
    assert 'name="revision" value="listo"' in formulario.group(0)


def test_preparar_no_escribe_en_resultados(cliente_admin, escenario):
    antes = _volcado_resultados()
    _preparar(cliente_admin, anio="2024")
    assert _volcado_resultados() == antes


def test_alcanza_a_todos_los_sorteos_filtrados_no_solo_la_pagina(cliente_admin, escenario):
    lote = _preparar(cliente_admin)  # sin filtros: 70 sorteos, más que una página de 50
    sorteos = set(lote.bloques.values_list("concurso__numero", flat=True))
    pendientes = {
        n
        for n in escenario.todos
        if VersionNumeros.objects.filter(
            modalidad_concurso__concurso__numero=n, estado__in=("BORRADOR", "OBSERVADO")
        ).exists()
        or VersionPremios.objects.filter(
            modalidad_concurso__concurso__numero=n, estado__in=("BORRADOR", "OBSERVADO")
        ).exists()
    }
    assert sorteos == pendientes and len(sorteos) > 30


def test_confirmacion_con_conteos_fuera_y_advertencias(cliente_admin, escenario):
    """AC-8.2, AC-8.3, RN-23 a y b."""
    lote = _preparar(cliente_admin, anio="2024")
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "Todavía no se publicó nada." in html
    assert "Observado: Observación de prueba" in html
    assert "Error bloqueante: Falta registrar" in html
    assert "Perdería un dato publicado: publíquelo desde el sorteo" in html
    assert "Los seis números son iguales" in html and ">Sin corroborar<" in html
    assert "Confirmo las advertencias listadas" in html
    assert "Confirmo que cotejé la información con la fuente" in html
    assert "Bloques que se publican por modalidad" in html
    fuera = lote.bloques.filter(clase=BloqueLote.Clase.FUERA)
    assert set(fuera.values_list("concurso__numero", flat=True)) == {
        escenario["observado"],
        escenario["sin_fuente"],
        escenario["perdida"],
    }
    assert re.search(r"Publicar \d+ bloques", html)


def test_sin_filtros_aviso_destacado(cliente_admin, escenario):
    lote = _preparar(cliente_admin)
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "No hay filtros aplicados: se publican los bloques listos de todos los sorteos (" in html


def test_nada_para_publicar_sin_boton(cliente_admin, escenario):
    """AC-8.8."""
    numero = str(escenario["publicado"])  # sin bloques pendientes
    lote = _preparar(cliente_admin, numero_desde=numero, numero_hasta=numero)
    html = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert "Ningún bloque de los sorteos filtrados se puede publicar." in html
    assert "confirmar/" not in html


def test_sin_cotejo_no_confirma(cliente_admin, escenario):
    """AC-8.4: el mismo texto que la publicación individual, junto a la casilla."""
    lote = _preparar(cliente_admin, anio="2024")
    respuesta = _confirmar(cliente_admin, lote, cotejo=False)
    assert respuesta.status_code == 200
    html = respuesta.content.decode()
    assert 'id="lote-cotejo_error"' in html and "se cotejó" in html  # [005] § 9
    lote.refresh_from_db()
    assert lote.estado == PublicacionLote.Estado.PREPARADA


def test_sin_confirmar_advertencias_quedan_fuera(cliente_admin, escenario):
    """AC-8.3, RN-23 b."""
    lote = _preparar(cliente_admin, anio="2024")
    con_advertencias = lote.bloques.filter(clase=BloqueLote.Clase.CON_ADVERTENCIAS).count()
    assert con_advertencias
    assert _confirmar(cliente_admin, lote, advertencias=False).status_code == 302
    lote.refresh_from_db()
    assert lote.estado == PublicacionLote.Estado.EN_CURSO and not lote.advertencias_confirmadas
    fuera = lote.bloques.filter(motivo_resultado="Advertencias sin confirmar")
    assert fuera.count() == con_advertencias


def test_confirmar_dos_veces_no_cambia_nada(cliente_admin, escenario):
    """AC-8.9, RN-23 f: reenviar (misma clave o lote ya confirmado) no publica dos veces."""
    lote = _preparar(cliente_admin, anio="2024")
    datos = {"clave_idempotencia": "clave-lote-1"}
    assert _confirmar(cliente_admin, lote, **datos).status_code in (302, 303)
    _trabajar()
    publicados = RegistroCambio.objects.filter(origen__publicacion_lote=lote.pk).count()
    assert publicados
    assert _confirmar(cliente_admin, lote, **datos).status_code in (302, 303)
    assert _confirmar(cliente_admin, lote).status_code in (302, 303)
    _trabajar()
    assert RegistroCambio.objects.filter(origen__publicacion_lote=lote.pk).count() == publicados


def test_vencido_y_de_otra_sesion(cliente_admin, escenario, admin, client):
    lote = _preparar(cliente_admin, anio="2024")
    otro = client
    otro.force_login(admin)
    assert otro.get(f"{PREPARAR}{lote.pk}/").status_code == 404  # otra sesión
    PublicacionLote.objects.filter(pk=lote.pk).update(
        vence_en=timezone.now() - timedelta(seconds=1)
    )
    assert cliente_admin.get(f"{PREPARAR}{lote.pk}/").status_code == 404
    respuesta = _confirmar(cliente_admin, lote)
    assert respuesta.status_code == 302 and respuesta["Location"] == URL
    _trabajar()  # el trabajador elimina los vencidos
    assert not PublicacionLote.objects.filter(pk=lote.pk).exists()


def test_filtros_invalidos_al_preparar_vuelven_al_listado(cliente_admin, escenario):
    respuesta = cliente_admin.post(PREPARAR, {"numero_desde": "x"})
    assert respuesta.status_code == 302 and "numero_desde=x" in respuesta["Location"]
    assert not PublicacionLote.objects.exists()


# --- Procesar (T171) -----------------------------------------------------------------------


def test_publica_lo_listo_y_deja_fuera_lo_bloqueado(cliente_admin, escenario):
    """AC-8.5, AC-8.6, FR-036, SC-012."""
    lote = _preparar(cliente_admin, anio="2024")
    _confirmar(cliente_admin, lote)
    salida = _trabajar()
    lote.refresh_from_db()
    assert lote.estado == PublicacionLote.Estado.TERMINADA and lote.finalizada_en
    assert f"Publicación {lote.pk}: " in salida
    # Los bloques bloqueados nunca se publican; los demás bloques del mismo sorteo, sí (RN-23).
    for caso, modelo in (("observado", VersionNumeros), ("sin_fuente", VersionNumeros)):
        assert modelo.objects.filter(
            modalidad_concurso__concurso__numero=escenario[caso],
            modalidad_concurso__modalidad="PRIMER_SORTEO",
            estado__in=("BORRADOR", "OBSERVADO"),
        ).exists(), caso
    assert VersionPremios.objects.filter(
        modalidad_concurso__concurso__numero=escenario["perdida"],
        modalidad_concurso__modalidad="PRIMER_SORTEO",
        es_correccion=True,
        estado="BORRADOR",
    ).exists()
    publicado = Concurso.objects.get(numero=escenario["listo"])
    assert not VersionNumeros.objects.filter(
        modalidad_concurso__concurso=publicado, estado=EstadoVersion.BORRADOR
    ).exists()
    respuesta = cliente_admin.get(f"/resultados/{publicado.numero}/")
    assert respuesta.status_code == 200


def test_registro_e_historial_de_la_publicacion_en_lote(cliente_admin, escenario):
    """AC-8.11: mismo registro que la publicación individual, con la indicación del lote."""
    lote = _preparar(
        cliente_admin, numero_desde=str(escenario["listo"]), numero_hasta=str(escenario["listo"])
    )
    _confirmar(cliente_admin, lote)
    _trabajar()
    registros = RegistroCambio.objects.filter(origen__publicacion_lote=lote.pk)
    assert registros.count() == 8 and {r.accion for r in registros} == {"PUBLICAR"}
    html = cliente_admin.get(f"{URL}{escenario['listo']}/historial/").content.decode()
    assert "Publicación de sorteos filtrados" in html


def test_un_bloque_que_cambio_despues_de_confirmar_queda_fuera(cliente_admin, escenario, admin):
    """AC-8.7, RN-23 d."""
    lote = _preparar(
        cliente_admin, numero_desde=str(escenario["listo"]), numero_hasta=str(escenario["listo"])
    )
    _confirmar(cliente_admin, lote)
    version = lote.bloques.first().version
    type(version).objects.filter(pk=version.pk).update(actualizada_en=timezone.now())
    _trabajar()
    bloque = lote.bloques.get(pk=lote.bloques.first().pk)
    assert bloque.resultado == BloqueLote.Resultado.FUERA
    assert bloque.motivo_resultado == "Cambió después de la confirmación"


def test_perdida_del_permiso_deja_fuera_el_resto(cliente_admin, escenario, admin):
    lote = _preparar(cliente_admin, anio="2024")
    _confirmar(cliente_admin, lote)
    admin.es_administrador = False
    admin.save()
    _trabajar()
    assert not lote.bloques.filter(resultado=BloqueLote.Resultado.PUBLICADO).exists()
    assert (
        lote.bloques.filter(motivo_resultado__startswith="No se procesó: la cuenta").count()
        == lote.bloques.exclude(clase=BloqueLote.Clase.FUERA).count()
        - lote.bloques.filter(motivo_resultado="Advertencias sin confirmar").count()
    )


def test_reanuda_desde_el_primer_pendiente(cliente_admin, escenario):
    from resultados import lotes

    lote = _preparar(cliente_admin, anio="2024")
    _confirmar(cliente_admin, lote)
    lote.refresh_from_db()
    assert lotes.procesar_bloques_lote(lote, maximo=3) == 3
    lote.refresh_from_db()
    assert lote.estado == PublicacionLote.Estado.EN_CURSO
    _trabajar()
    lote.refresh_from_db()
    assert lote.estado == PublicacionLote.Estado.TERMINADA
    assert not lote.bloques.filter(resultado=BloqueLote.Resultado.PENDIENTE).exists()


def test_avance_en_curso_y_aviso_de_terminado_una_sola_vez(cliente_admin, escenario):
    """AC-8.10 (U1)."""
    lote = _preparar(cliente_admin, anio="2024")
    _confirmar(cliente_admin, lote)
    html = cliente_admin.get(URL).content.decode()
    assert "Hay una publicación de sorteos filtrados en curso" in html and "Ver el avance" in html
    pagina = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    assert 'hx-trigger="every 3s"' in pagina
    _trabajar()
    html = cliente_admin.get(URL).content.decode()
    assert "data-lote-terminado" in html and f"publicaciones/{lote.pk}/" in html
    assert "data-lote-terminado" not in cliente_admin.get(URL).content.decode()
    resumen = cliente_admin.get(f"{PREPARAR}{lote.pk}/").content.decode()
    # [005] T111: "Volver" está en el encabezado, con el nombre del listado (§ 7).
    assert "Publicados" in resumen and "Administrar sorteos" in resumen
