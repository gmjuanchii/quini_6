"""[004] HU-09 (T189): eliminar un sorteo completo, sin registro (RN-24 a RN-26, FR-038 a FR-040).

AC-9.1 a AC-9.9, SC-014. Formularios comunes: funciona sin scripts.
"""

import re
from datetime import date
from urllib.parse import quote

import pytest
from django.db import connection

from cargas.models import ArchivoCargado, Carga
from jugadas.models import Jugada
from resultados import servicios
from resultados.models import Concurso, RegistroCambio
from tests.fabricas import (
    crear_archivo_cargado,
    crear_bloque_lote,
    crear_carga,
    crear_escenario_listado,
    crear_lote,
)

pytestmark = pytest.mark.django_db
URL = "/administracion/concursos/"


@pytest.fixture
def escenario(admin):
    return crear_escenario_listado(cantidad=12)


def _url(numero, volver=None):
    url = f"{URL}{numero}/eliminar/"
    return url + (f"?volver={quote(volver)}" if volver else "")


def _filas_del_sorteo(concurso_id: int) -> dict:
    """Filas que dependen del sorteo en cada tabla de resultados y jugadas."""
    consultas = {
        "resultados_concurso": "SELECT COUNT(*) FROM resultados_concurso WHERE id = %s",
        "resultados_modalidadconcurso": (
            "SELECT COUNT(*) FROM resultados_modalidadconcurso WHERE concurso_id = %s"
        ),
        "resultados_registrocambio": (
            "SELECT COUNT(*) FROM resultados_registrocambio WHERE concurso_id = %s"
        ),
        "jugadas_jugada": "SELECT COUNT(*) FROM jugadas_jugada WHERE concurso_id = %s",
        "resultados_bloquelote": (
            "SELECT COUNT(*) FROM resultados_bloquelote WHERE concurso_id = %s"
        ),
    }
    with connection.cursor() as cursor:
        return {t: cursor.execute(q, [concurso_id]).fetchone()[0] for t, q in consultas.items()}


def test_el_menu_ofrece_eliminar(cliente_admin, escenario):
    """AC-9.1."""
    html = cliente_admin.get(URL).content.decode()
    numero = escenario["listo"]
    assert re.search(
        rf'href="{URL}{numero}/eliminar/\?volver=[^"]+"[^>]*>.*?Eliminar sorteo', html, re.S
    )


def test_borrador_sin_jugadas_confirmacion_simple(cliente_admin, escenario):
    """AC-9.2, AC-9.4: sin campo de número; vuelve a ``volver`` con el aviso."""
    numero = escenario["borrador_sin_jugadas"]
    html = cliente_admin.get(_url(numero)).content.decode()
    assert f"¿Eliminar el sorteo N.º {numero}?" in html
    assert "No tiene jugadas de usuarios." in html
    assert "Esta acción no se puede deshacer." in html
    assert 'name="numero_confirmado"' not in html
    volver = f"{URL}?anio=2024&pagina=1"
    respuesta = cliente_admin.post(_url(numero), {"volver": volver})
    assert respuesta.status_code == 302 and respuesta["Location"] == volver
    assert not Concurso.objects.filter(numero=numero).exists()
    listado = cliente_admin.get(URL, follow=True).content.decode()
    assert f"Se eliminó el sorteo N.º {numero}." in listado


def test_publicado_con_jugadas_exige_el_numero(cliente_admin, escenario):
    """AC-9.2, AC-9.3: informa la cantidad de jugadas (sin datos de cuentas)."""
    numero = escenario["con_jugadas"]
    html = cliente_admin.get(_url(numero)).content.decode()
    assert "Se eliminan 3 jugadas de usuarios" in html
    assert "Este sorteo está publicado: desaparecerá" in html
    assert 'name="numero_confirmado"' in html
    assert escenario.comun.email not in html
    respuesta = cliente_admin.post(_url(numero), {"numero_confirmado": str(numero + 1)})
    assert respuesta.status_code == 200
    assert "El número no coincide con el del sorteo." in respuesta.content.decode()
    assert Concurso.objects.filter(numero=numero).exists()
    respuesta = cliente_admin.post(_url(numero), {"numero_confirmado": str(numero)})
    assert respuesta.status_code == 302
    assert not Concurso.objects.filter(numero=numero).exists()


def test_no_queda_rastro(cliente_admin, escenario):
    """AC-9.6, RN-25, SC-014: ninguna fila del sorteo y ninguna fila nueva en ninguna tabla."""
    concurso = Concurso.objects.get(numero=escenario["perdida"])
    crear_bloque_lote(
        crear_lote(concurso.creado_por), concurso.modalidades.first().versiones_premios.first()
    )
    assert any(_filas_del_sorteo(concurso.id).values())
    with connection.cursor() as cursor:
        tablas = connection.introspection.table_names()
        antes = {t: cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tablas}
    respuesta = cliente_admin.post(
        _url(concurso.numero), {"numero_confirmado": str(concurso.numero)}
    )
    assert respuesta.status_code == 302
    assert not any(_filas_del_sorteo(concurso.id).values())
    with connection.cursor() as cursor:
        despues = {t: cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tablas}
    crecieron = {t for t in tablas if despues[t] > antes[t] and not t.startswith("django_session")}
    assert crecieron <= {"django_session"} or crecieron == set()
    assert not RegistroCambio.objects.filter(concurso_id=concurso.id).exists()


def test_la_carga_se_conserva(cliente_admin, escenario, admin):
    """RN-24: la carga y su archivo no se eliminan ni se modifican."""
    numero = escenario["perdida"]
    from resultados.models import OrigenVersion

    origen = OrigenVersion.objects.get(
        version_premios__modalidad_concurso__concurso__numero=numero
    )  # la corrección cargada desde un archivo
    archivo = origen.archivo
    contenido, revision = bytes(archivo.contenido), archivo.revision
    cliente_admin.post(_url(numero), {"numero_confirmado": str(numero)})
    archivo.refresh_from_db()
    assert bytes(archivo.contenido) == contenido and archivo.revision == revision
    assert Carga.objects.filter(pk=archivo.carga_id).exists()


def test_publico_y_jugadas_en_la_consulta_siguiente(cliente_admin, escenario, client):
    """AC-9.5: el sorteo no figura; su dirección responde como inexistente; las jugadas no están."""
    numero = escenario["con_jugadas"]
    jugada = Jugada.objects.filter(concurso__numero=numero).first()
    assert client.get(f"/resultados/{numero}/").status_code == 200
    cliente_admin.post(_url(numero), {"numero_confirmado": str(numero)})
    assert client.get(f"/resultados/{numero}/").status_code == 404
    client.force_login(escenario.comun)
    assert numero not in [j.concurso_id for j in Jugada.objects.filter(usuario=escenario.comun)]
    assert client.get(f"/mis-jugadas/{jugada.pk}/").status_code == 404


def test_en_uso_por_una_carga_o_un_lote(cliente_admin, escenario, admin):
    """AC-9.7."""
    numero = escenario["listo"]
    carga = crear_carga(admin, estado=Carga.Estado.EN_CURSO)
    crear_archivo_cargado(carga, revision={"sorteos_detalle": [{"numero": numero}]})
    respuesta = cliente_admin.post(_url(numero))
    assert respuesta.status_code == 302 and respuesta["Location"].startswith(_url(numero))
    assert Concurso.objects.filter(numero=numero).exists()
    html = cliente_admin.get(respuesta["Location"]).content.decode()
    assert "El sorteo se está usando en una carga o en una publicación en curso." in html
    from django.utils import timezone

    Carga.objects.filter(pk=carga.pk).update(
        estado=Carga.Estado.TERMINADA, finalizada_en=timezone.now()
    )
    ArchivoCargado.objects.filter(carga=carga).update(
        resultado="CARGADO", procesado_en=timezone.now()
    )

    concurso = Concurso.objects.get(numero=numero)
    lote = crear_lote(admin, estado="EN_CURSO")
    crear_bloque_lote(lote, concurso.modalidades.first().versiones_numeros.first())
    assert cliente_admin.post(_url(numero)).status_code == 302
    assert Concurso.objects.filter(numero=numero).exists()


def test_un_lote_preparado_pierde_sus_bloques_del_sorteo(cliente_admin, escenario, admin):
    numero = escenario["listo"]
    concurso = Concurso.objects.get(numero=numero)
    lote = crear_lote(admin)
    crear_bloque_lote(lote, concurso.modalidades.first().versiones_numeros.first())
    cliente_admin.post(_url(numero))
    assert not lote.bloques.exists()


def test_inexistente_y_otra_pestana(cliente_admin, escenario):
    """AC-9.9, T195: cualquier acción posterior responde "El sorteo ya no existe."."""
    numero = escenario["borrador_sin_jugadas"]
    cliente_admin.post(_url(numero))
    for ruta in ("", "historial/", "modificar/", "primer-sorteo/numeros/", "eliminar/"):
        respuesta = cliente_admin.get(f"{URL}{numero}/{ruta}")
        assert respuesta.status_code == 404, ruta
        assert "El sorteo ya no existe." in respuesta.content.decode(), ruta
    respuesta = cliente_admin.post(f"{URL}{numero}/primer-sorteo/numeros/observar/")
    assert respuesta.status_code == 404


def test_el_numero_queda_libre(escenario, admin):
    """AC-9.8: se puede volver a crear el mismo número, sin el historial anterior."""
    numero = escenario["borrador_sin_jugadas"]
    concurso = Concurso.objects.get(numero=numero)
    assert isinstance(
        servicios.eliminar_concurso(admin, concurso, None), servicios.ResumenEliminacion
    )
    from dominio.tipos import Modalidad

    nuevo = servicios.crear_concurso(admin, numero, date(2024, 5, 5), [Modalidad.PRIMER_SORTEO])
    assert RegistroCambio.objects.filter(concurso=nuevo).count() == 1


def test_el_registro_sigue_siendo_de_solo_agregado():
    with pytest.raises(PermissionError):
        RegistroCambio.objects.all().delete()
    with pytest.raises(PermissionError):
        RegistroCambio.objects.all().update(motivo="x")


def test_cuenta_comun_no_puede(client, usuario_a, escenario):
    client.force_login(usuario_a)
    assert client.get(_url(escenario["listo"])).status_code == 403
    assert client.post(_url(escenario["listo"])).status_code == 403
    assert Concurso.objects.filter(numero=escenario["listo"]).exists()
