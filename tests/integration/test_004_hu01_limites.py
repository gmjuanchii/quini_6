"""[004] AC-1.11, FR-016, R-13: límites de tamaño y cantidad (T025)."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client

from cargas import views
from cargas.models import Carga
from dominio.carga.limites import MARGEN_FORMULARIO, MAX_BYTES_ARCHIVO, MAX_BYTES_LOTE
from tests import cargas_muestras as muestras
from tests.integration.carga_apoyo import INICIO, archivo

pytestmark = pytest.mark.django_db

LOTE = "El lote supera el máximo de 20 archivos o 50 MB"


def _texto(r) -> str:
    return r.content.decode()


def test_mas_de_20_archivos(cliente_admin):
    archivos = [archivo(f"a{i}.csv", muestras.valido_3_0()) for i in range(21)]
    r = cliente_admin.post(INICIO, {"archivos": archivos})
    assert r.status_code == 200 and LOTE in _texto(r)
    assert not Carga.objects.exists()


def test_archivo_de_mas_de_5_mb(cliente_admin):
    grande = SimpleUploadedFile("grande.csv", b"x" * (MAX_BYTES_ARCHIVO + 1))
    r = cliente_admin.post(INICIO, {"archivos": [archivo("valido-3.0.csv"), grande]})
    assert r.status_code == 200
    assert "El archivo grande.csv supera el tamaño máximo de 5 MB" in _texto(r)
    assert 'aria-invalid="true"' in _texto(r)
    assert not Carga.objects.exists()


def test_sin_archivos(cliente_admin):
    r = cliente_admin.post(INICIO, {})
    assert r.status_code == 200 and "Falta elegir al menos un archivo" in _texto(r)
    assert not Carga.objects.exists()


def test_mas_de_100_archivos_los_rechaza_django(cliente_admin):
    archivos = [SimpleUploadedFile(f"a{i}.csv", b"x") for i in range(101)]
    assert cliente_admin.post(INICIO, {"archivos": archivos}).status_code == 400
    assert not Carga.objects.exists()


def _excedido(cliente, ruta: str):
    """Un POST con ``Content-Length`` mayor que el límite y un cuerpo que no se lee."""
    return cliente.generic(
        "POST",
        ruta,
        b"",
        content_type="multipart/form-data; boundary=x",
        CONTENT_LENGTH=str(MAX_BYTES_LOTE + MARGEN_FORMULARIO + 1),
    )


def _sin_llamar(monkeypatch):
    def falla(*args, **kwargs):  # pragma: no cover - no debe ejecutarse
        raise AssertionError("La vista no debe ejecutarse con el cuerpo excedido")

    monkeypatch.setattr(views, "inicio", falla)
    from cargas import api

    monkeypatch.setattr(api, "subir", falla, raising=False)


def test_cuerpo_excedido_responde_sin_leerlo(cliente_admin, monkeypatch):
    _sin_llamar(monkeypatch)
    r = _excedido(cliente_admin, INICIO)
    assert r.status_code == 200 and LOTE in _texto(r)
    assert r["Cache-Control"] == "no-store"
    assert not Carga.objects.exists()


def test_cuerpo_excedido_en_la_api(cliente_admin, monkeypatch):
    _sin_llamar(monkeypatch)
    r = _excedido(cliente_admin, "/api/v1/admin/cargas/")
    assert r.status_code == 413
    assert r.json()["codigo"] == "carga.lote_excedido"
    assert not Carga.objects.exists()


def test_cuerpo_excedido_sin_sesion_no_firma_el_post(monkeypatch):
    _sin_llamar(monkeypatch)
    r = _excedido(Client(), INICIO)
    assert r.status_code == 302 and r["Location"].startswith("/ingresar/")


def test_lote_de_exactamente_50_mib_se_acepta(cliente_admin):
    base = muestras.valido_3_0()
    relleno = MAX_BYTES_ARCHIVO
    archivos = [
        SimpleUploadedFile(f"a{i}.csv", base + b" " * (relleno - len(base))) for i in range(10)
    ]
    assert sum(a.size for a in archivos) == MAX_BYTES_LOTE
    r = cliente_admin.post(INICIO, {"archivos": archivos})
    assert r.status_code == 303
    assert Carga.objects.get().archivos.count() == 10
