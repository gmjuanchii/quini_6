"""[004] R-06, R-08, FR-015, casos límite: vencimiento, sesión y permiso (T027)."""

from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from cargas import servicios
from cargas.models import ArchivoCargado, Carga
from resultados.models import Concurso
from tests.fabricas import crear_usuario
from tests.integration.carga_apoyo import INICIO, confirmar, procesar, subir, ultima_carga
from tests.paginas import es_ingreso_con_pendiente

pytestmark = pytest.mark.django_db

VENCIDA = "La revisión previa venció: elija los archivos de nuevo."


def _adelantar(carga: Carga, minutos: int = 61):
    Carga.objects.filter(pk=carga.pk).update(
        creada_en=carga.creada_en - timedelta(minutes=minutos),
        vence_en=carga.vence_en - timedelta(minutes=minutos),
    )


def test_revision_vencida_se_elimina_al_listar(cliente_admin):
    subir(cliente_admin, "valido-3.0.csv")
    carga = ultima_carga()
    _adelantar(carga)
    assert cliente_admin.get(f"{INICIO}{carga.pk}/").status_code == 404
    cliente_admin.get(INICIO)
    assert not Carga.objects.filter(pk=carga.pk).exists()
    assert not ArchivoCargado.objects.filter(carga_id=carga.pk).exists()


def test_revision_vencida_se_elimina_al_subir_y_en_el_trabajador(cliente_admin):
    subir(cliente_admin, "valido-3.0.csv")
    primera = ultima_carga()
    _adelantar(primera)
    subir(cliente_admin, "valido-3.0.csv")
    assert not Carga.objects.filter(pk=primera.pk).exists()
    segunda = ultima_carga()
    _adelantar(segunda)
    procesar()
    assert not Carga.objects.filter(pk=segunda.pk).exists()


def test_confirmar_una_revision_vencida(cliente_admin):
    subir(cliente_admin, "valido-3.0.csv")
    carga = ultima_carga()
    _adelantar(carga)
    r = confirmar(cliente_admin, carga)
    assert r.status_code == 303 and r["Location"] == INICIO
    assert VENCIDA in cliente_admin.get(INICIO).content.decode()
    assert not Concurso.objects.exists()


def test_vencimiento_directo_en_el_servicio(admin):
    carga = Carga.objects.create(
        creada_por=admin, creada_en=timezone.now(), vence_en=timezone.now() - timedelta(seconds=1)
    )
    resultado = servicios.confirmar(admin, carga)
    assert isinstance(resultado, servicios.ErrorCarga)
    assert resultado.clave == "carga.revision_vencida"


def test_otra_sesion_de_la_misma_cuenta_no_la_ve(admin, cliente_admin):
    subir(cliente_admin, "valido-3.0.csv")
    carga = ultima_carga()
    otra = Client()
    otra.force_login(admin)
    assert otra.get(f"{INICIO}{carga.pk}/").status_code == 404
    assert otra.post(f"{INICIO}{carga.pk}/confirmar/")["Location"] == INICIO
    carga.refresh_from_db()
    assert carga.estado == Carga.Estado.EN_REVISION


def test_sesion_vencida_al_subir_vuelve_al_formulario_sin_archivos():
    r = subir(Client(), "valido-3.0.csv")
    assert es_ingreso_con_pendiente(r)
    from quini6 import formulario_pendiente

    token = r.content.decode().split('name="pendiente" value="', 1)[1].split('"', 1)[0]
    ruta, campos = formulario_pendiente.contenido(token.replace("&#x27;", "'"))
    assert ruta == INICIO and "archivos" not in campos
    assert not Carga.objects.exists()


def test_la_cuenta_pierde_el_permiso_entre_archivos(cliente_admin, admin, monkeypatch):
    subir(cliente_admin, "valido-3.0.csv", "valido-2.0.csv", "valido-1.0.csv")
    carga = ultima_carga()
    confirmar(cliente_admin, carga)
    original = servicios._procesar

    def quitar_despues_del_primero(archivo):
        resultado = original(archivo)
        if archivo.orden == 1:
            type(admin).objects.filter(pk=admin.pk).update(es_administrador=False)
        return resultado

    monkeypatch.setattr(servicios, "_procesar", quitar_despues_del_primero)
    procesar()
    archivos = {a.orden: a for a in carga.archivos.all()}
    assert archivos[1].resultado == ArchivoCargado.Resultado.CARGADO
    for orden in (2, 3):
        assert archivos[orden].resultado == ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR
        assert archivos[orden].motivo == "SIN_PERMISO"
        assert archivos[orden].detalle["motivo_texto"] == (
            "No se procesó: la cuenta que confirmó la carga ya no tiene permiso de administrador"
        )
    assert set(Concurso.objects.values_list("numero", flat=True)) == {3420, 3421, 3422}
    carga.refresh_from_db()
    assert carga.estado == Carga.Estado.TERMINADA
    assert cliente_admin.get(f"{INICIO}{carga.pk}/").status_code == 403


def test_otro_administrador_ve_una_carga_confirmada(cliente_admin):
    subir(cliente_admin, "valido-3.0.csv")
    carga = ultima_carga()
    confirmar(cliente_admin, carga)
    otro = Client()
    otro.force_login(crear_usuario("otro@prueba.local", admin=True))
    assert otro.get(f"{INICIO}{carga.pk}/").status_code == 200
