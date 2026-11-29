"""[004] HU-05: saber de dónde viene cada dato cargado (T108).

AC-5.1 a AC-5.4, FR-015, FR-025, FR-026, NFR-005.
"""

import pytest

from cargas.models import Carga
from resultados import servicios
from resultados.models import Accion, Concurso, EstadoVersion, RegistroCambio
from tests import cargas_muestras as muestras
from tests.integration.carga_apoyo import (
    INICIO,
    archivo,
    cargar,
    confirmar,
    procesar,
    subir,
    ultima_carga,
)

pytestmark = pytest.mark.django_db

HISTORIAL = "/administracion/concursos/{n}/historial/"


def _cargar_texto(cliente, nombre: str, texto: str) -> Carga:
    cliente.post(INICIO, {"archivos": [archivo(nombre, texto.encode("utf-8"))]})
    carga = ultima_carga()
    confirmar(cliente, carga)
    procesar()
    return carga


def _publicar_todo(admin, numero: int):
    for mc in Concurso.objects.get(numero=numero).modalidades.all():
        for relacion in ("versiones_numeros", "versiones_premios"):
            version = getattr(mc, relacion).filter(estado=EstadoVersion.BORRADOR).first()
            if version is not None:
                servicios.publicar(admin, version, True, True)


def test_historial_con_cargar_desde_archivo(cliente_admin):
    """AC-5.1: fecha y hora, administrador, archivo, versión del contrato, valores."""
    _cargar_texto(cliente_admin, "a.csv", muestras.csv_3_0(muestras.sorteo_recuperado(3420)))
    html = cliente_admin.get(HISTORIAL.format(n=3420)).content.decode()
    assert "Cargar desde archivo" in html
    assert "data-origen-cambio" in html and "a.csv" in html and "3.0" in html
    registro = RegistroCambio.objects.filter(accion=Accion.CARGAR_DESDE_ARCHIVO).first()
    assert registro.origen["archivo"] == "a.csv" and registro.valor_nuevo


def test_dos_cargas_sucesivas_y_que_version_sustituyo_a_cual(cliente_admin, admin):
    """AC-5.2: al publicar una versión con origen, el registro queda completo y la anterior
    sigue consultable."""
    texto = muestras.csv_3_0(muestras.sorteo_recuperado(3426))
    primera = _cargar_texto(cliente_admin, "primera.csv", texto)
    _publicar_todo(admin, 3426)
    segunda = _cargar_texto(
        cliente_admin, "segunda.csv", texto.replace("1450000000.00", "1500000000.00")
    )
    _publicar_todo(admin, 3426)
    publicaciones = RegistroCambio.objects.filter(
        concurso__numero=3426, accion__in=[Accion.PUBLICAR, Accion.PUBLICAR_CORRECCION]
    )
    archivos = {r.origen["archivo"] for r in publicaciones if r.origen}
    assert archivos == {"primera.csv", "segunda.csv"}
    correccion = publicaciones.filter(accion=Accion.PUBLICAR_CORRECCION).get()
    assert correccion.origen["carga"] == segunda.pk and correccion.valor_anterior
    assert primera.pk != segunda.pk
    html = cliente_admin.get(HISTORIAL.format(n=3426)).content.decode()
    assert "Publicar corrección" in html and "segunda.csv" in html
    revancha = Concurso.objects.get(numero=3426).modalidades.get(modalidad="REVANCHA")
    assert revancha.versiones_premios.filter(estado=EstadoVersion.REEMPLAZADA).exists()


def test_calculado_solo_para_el_administrador(cliente_admin, admin, client):
    """AC-5.3: "Calculado: …" para el administrador; el visitante ve el valor sin marca."""
    _cargar_texto(cliente_admin, "a.csv", muestras.csv_3_0(muestras.sorteo_recuperado(3420)))
    panel = cliente_admin.get("/administracion/concursos/3420/").content.decode()
    assert "Calculado: importe individual × ganadores" in panel
    _publicar_todo(admin, 3420)
    publico = client.get("/resultados/3420/").content.decode()
    assert "Calculado" not in publico


def test_cargas_anteriores(cliente_admin):
    """AC-5.4: lista con fecha y hora, administrador, archivos y resultado; vacía al comienzo."""
    assert "Todavía no hay cargas de archivos." in cliente_admin.get(INICIO).content.decode()
    carga = cargar(cliente_admin, "valido-3.0.csv", "encabezado-roto.csv")
    html = cliente_admin.get(INICIO).content.decode()
    assert f'href="/administracion/cargas/{carga.pk}/"' in html
    assert "valido-3.0.csv" in html and "encabezado-roto.csv" in html
    assert "Cargado" in html and "No se pudo cargar" in html
    assert carga.creada_por.email in html


def test_descarga_byte_a_byte(cliente_admin):
    """FR-015, AC-5.4, NFR-005: también un archivo latin-1 que no se pudo cargar."""
    latin1 = muestras.motivo_latin1()
    subir(
        cliente_admin,
        "valido-3.0.csv",
        "resultados ñandú.csv",
        contenidos={"resultados ñandú.csv": latin1},
    )
    carga = ultima_carga()
    ruta = f"{INICIO}{carga.pk}/archivos/2/"
    assert cliente_admin.get(ruta).status_code == 404  # En revisión: todavía no se descarga
    confirmar(cliente_admin, carga)
    procesar()
    r = cliente_admin.get(ruta)
    assert r.status_code == 200 and r.content == latin1
    assert r["Content-Type"] == "text/csv; charset=utf-8"
    disposicion = r["Content-Disposition"]
    assert disposicion.startswith('attachment; filename="resultados _and_.csv"')
    assert "filename*=UTF-8''resultados%20%C3%B1and%C3%BA.csv" in disposicion
    assert r["X-Content-Type-Options"] == "nosniff"
    assert r["Cache-Control"] == "no-store"
    html = cliente_admin.get(f"{INICIO}{carga.pk}/").content.decode()
    assert "Descargar resultados ñandú.csv" in html


def test_descarga_para_cuenta_comun(cliente_admin, cliente_a):
    carga = cargar(cliente_admin, "valido-3.0.csv")
    assert cliente_a.get(f"{INICIO}{carga.pk}/archivos/1/").status_code == 403
