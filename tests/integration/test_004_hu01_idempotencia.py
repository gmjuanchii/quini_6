"""[004] AC-1.9, AC-1.10, RN-16, RN-17, FR-014, SC-004, SC-005 (T026)."""

import pytest

from cargas.models import ArchivoCargado, Carga
from dominio.tipos import Modalidad
from resultados.models import Concurso, RegistroCambio, VersionNumeros, VersionPremios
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


def _conteos():
    return (
        VersionNumeros.objects.count(),
        VersionPremios.objects.count(),
        RegistroCambio.objects.count(),
    )


def test_cargar_dos_veces_el_mismo_archivo_no_crea_nada(cliente_admin):
    cargar(cliente_admin, "valido-3.0.csv")
    antes = _conteos()
    segunda = cargar(cliente_admin, "valido-3.0.csv")
    (detalle,) = [a.detalle for a in segunda.archivos.all()]
    assert detalle["sin_cambios"] == 3 and detalle["crear"] == 0
    assert {s["resultado"] for s in detalle["sorteos_detalle"]} == {"SIN_CAMBIOS"}
    assert segunda.archivos.get().resultado == ArchivoCargado.Resultado.CARGADO
    assert _conteos() == antes


def test_reenviar_la_subida_con_la_misma_clave(cliente_admin):
    primera = subir(cliente_admin, "valido-3.0.csv", clave="clave-subida")
    segunda = subir(cliente_admin, "valido-3.0.csv", clave="clave-subida")
    assert primera["Location"] == segunda["Location"]
    assert Carga.objects.count() == 1


def test_reenviar_la_confirmacion(cliente_admin):
    subir(cliente_admin, "valido-3.0.csv")
    carga = ultima_carga()
    r1 = confirmar(cliente_admin, carga, clave="clave-confirmar")
    r2 = confirmar(cliente_admin, carga, clave="clave-confirmar")
    r3 = confirmar(cliente_admin, carga)  # otra clave: la transición es idempotente
    assert r1["Location"] == r2["Location"] == r3["Location"] == f"{INICIO}{carga.pk}/"
    procesar()
    antes = _conteos()
    confirmar(cliente_admin, carga)
    procesar()
    assert _conteos() == antes
    carga.refresh_from_db()
    assert carga.estado == Carga.Estado.TERMINADA


def test_mismo_sorteo_en_dos_archivos_gana_el_ultimo(cliente_admin):
    """RN-17: el posterior reemplaza al anterior según RN-11."""
    otro = muestras.sorteo_recuperado(3420)
    texto = muestras.csv_3_0(otro).replace("1450000000.00", "1999999999.99")
    respuesta = cliente_admin.post(
        INICIO,
        {"archivos": [archivo("valido-3.0.csv"), archivo("otro.csv", texto.encode("utf-8"))]},
    )
    carga = Carga.objects.get(pk=int(respuesta["Location"].rstrip("/").rsplit("/", 1)[1]))
    confirmar(cliente_admin, carga)
    procesar()
    revancha = Concurso.objects.get(numero=3420).modalidades.get(modalidad=Modalidad.REVANCHA.value)
    version = revancha.versiones_premios.get()  # una sola versión en trabajo: reemplazada
    assert str(version.categorias.get(categoria="UNICO").importe_categoria) == "1999999999.99"


def test_lote_de_5_con_1_danado(cliente_admin):
    """SC-005: 4 cargados y el dañado nombrado con su motivo."""
    contenidos = {
        f"s{n}.csv": muestras.a_bytes(muestras.csv_3_0(muestras.sorteo_recuperado(n)))
        for n in (3430, 3431, 3432, 3433)
    }
    contenidos["roto.csv"] = muestras.encabezado_roto()
    nombres = ["s3430.csv", "s3431.csv", "roto.csv", "s3432.csv", "s3433.csv"]
    subir(cliente_admin, *nombres, contenidos=contenidos)
    carga = ultima_carga()
    confirmar(cliente_admin, carga)
    procesar()
    resultados = dict(carga.archivos.values_list("nombre", "resultado"))
    assert resultados.pop("roto.csv") == ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR
    assert set(resultados.values()) == {ArchivoCargado.Resultado.CARGADO}
    html = cliente_admin.get(f"{INICIO}{carga.pk}/").content.decode()
    assert "roto.csv" in html
    assert "El encabezado no corresponde a ninguna versión del contrato" in html
