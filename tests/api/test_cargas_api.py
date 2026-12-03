"""[004] contracts/api.md §§ 2–4, [003] api.md § 4: operaciones de cargas (T031)."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client

from cargas.models import Carga
from dominio.carga.limites import MAX_BYTES_ARCHIVO
from tests import cargas_muestras as muestras
from tests.api.conftest import token_csrf
from tests.fabricas import crear_usuario
from tests.integration.carga_apoyo import procesar

pytestmark = pytest.mark.django_db

BASE = "/api/v1/admin/cargas/"


def _subir(cliente, *archivos, clave: str | None = None):
    cabeceras = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)}
    if clave:
        cabeceras["HTTP_IDEMPOTENCY_KEY"] = clave
    return cliente.post(BASE, {"archivos": list(archivos)}, **cabeceras)


def _archivo(nombre="valido-3.0.csv", contenido=None):
    return SimpleUploadedFile(nombre, contenido or muestras.valido_3_0(), content_type="text/csv")


def _post(cliente, ruta, clave: str | None = None):
    cabeceras = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)}
    if clave:
        cabeceras["HTTP_IDEMPOTENCY_KEY"] = clave
    return cliente.post(ruta, content_type="application/json", **cabeceras)


def test_listar_con_limites(administrador):
    r = administrador.get(BASE)
    assert r.status_code == 200 and r["Cache-Control"] == "no-store"
    datos = r.json()
    assert datos["limites"] == {
        "archivos": 20,
        "bytes_archivo": 5 * 1024 * 1024,
        "bytes_lote": 50 * 1024 * 1024,
    }
    assert datos["elementos"] == [] and datos["total"] == 0
    assert (datos["desde"], datos["hasta"]) == (0, 0)  # [005] contracts/api.md § 2.6


def test_subir_y_ver_la_revision(administrador):
    r = _subir(administrador, _archivo(), _archivo("roto.csv", muestras.encabezado_roto()))
    assert r.status_code == 201, r.content
    datos = r.json()
    assert datos["estado"] == "EN_REVISION" and datos["estado_texto"] == "En revisión"
    assert datos["vence_en"].endswith("-03:00")
    valido, roto = datos["archivos"]
    assert (valido["version_contrato"], valido["filas"], valido["sorteos"]) == ("3.0", 27, 3)
    assert valido["crear"] == 3 and valido["legible"] is True
    assert "resultado" not in valido or valido.get("resultado") is None
    assert roto["legible"] is False
    assert roto["motivo_texto"] == "El encabezado no corresponde a ninguna versión del contrato"
    otra = administrador.get(f"{BASE}{datos['id']}/")
    assert otra.status_code == 200 and otra.json()["id"] == datos["id"]


def test_subir_paginando_los_errores(administrador):
    r = _subir(administrador, _archivo("parcial-3.0.csv", muestras.parcial_3_0()))
    carga = r.json()["id"]
    detalle = administrador.get(f"{BASE}{carga}/?archivo=1&pagina=1").json()
    (archivo,) = detalle["archivos"]
    assert archivo["errores"]["total"] == 1
    assert archivo["errores"]["elementos"][0]["texto"] == (
        "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45"
    )


def test_422_por_limites_sin_crear_la_carga(administrador):
    muchos = [_archivo(f"a{i}.csv") for i in range(21)]
    r = _subir(administrador, *muchos)
    assert r.status_code == 422
    (error,) = r.json()["errores"]
    assert error["campo"] == "archivos" and error["codigo"] == "carga.lote_excedido"
    grande = _archivo("grande.csv", b"x" * (MAX_BYTES_ARCHIVO + 1))
    r = _subir(administrador, grande)
    (error,) = r.json()["errores"]
    assert error["codigo"] == "carga.archivo_excedido"
    assert error["mensaje"] == "El archivo grande.csv supera el tamaño máximo de 5 MB"
    r = _subir(administrador)
    assert r.json()["errores"][0]["codigo"] == "carga.falta_archivo"
    assert not Carga.objects.exists()


def test_idempotencia_de_la_subida(administrador):
    a = _subir(administrador, _archivo(), clave="k-subida")
    b = _subir(administrador, _archivo(), clave="k-subida")
    assert a.json()["id"] == b.json()["id"] and Carga.objects.count() == 1


def test_confirmar_202_y_repetir_200(administrador):
    carga = _subir(administrador, _archivo()).json()["id"]
    r = _post(administrador, f"{BASE}{carga}/confirmar/", clave="k-conf")
    assert r.status_code == 202 and r.json()["estado"] == "EN_CURSO"
    assert r.json()["avance"] == {"procesados": 0, "total": 1}
    assert _post(administrador, f"{BASE}{carga}/confirmar/", clave="k-conf").status_code == 200
    assert _post(administrador, f"{BASE}{carga}/confirmar/").status_code == 200
    procesar()
    final = administrador.get(f"{BASE}{carga}/").json()
    assert final["estado"] == "TERMINADA"
    (archivo,) = final["archivos"]
    assert archivo["resultado"] == "CARGADO" and archivo["resultado_texto"] == "Cargado"
    assert archivo["descarga"] == f"/administracion/cargas/{carga}/archivos/1/"
    listado = administrador.get(BASE).json()
    assert [c["id"] for c in listado["elementos"]] == [carga]


def test_404_si_no_existe_vencio_o_es_de_otra_sesion(administrador):
    assert administrador.get(f"{BASE}999/").status_code == 404
    carga = _subir(administrador, _archivo()).json()["id"]
    otra = Client(enforce_csrf_checks=True)
    otra.force_login(Carga.objects.get(pk=carga).creada_por)
    assert otra.get(f"{BASE}{carga}/").status_code == 404
    r = _post(otra, f"{BASE}{carga}/confirmar/")
    assert r.status_code == 404
    assert r.json()["detail"] == "La revisión previa venció: elija los archivos de nuevo."


def test_401_403_y_csrf(visitante, usuario, administrador):
    assert visitante.get(BASE).status_code == 401
    assert usuario.get(BASE).status_code == 403
    sin_csrf = administrador.post(BASE, {"archivos": [_archivo()]})
    assert sin_csrf.status_code == 403
    assert not Carga.objects.exists()


def test_otro_administrador_ve_la_carga_confirmada(administrador):
    carga = _subir(administrador, _archivo()).json()["id"]
    _post(administrador, f"{BASE}{carga}/confirmar/")
    otro = Client(enforce_csrf_checks=True)
    otro.force_login(crear_usuario("otro@api.local", admin=True))
    assert otro.get(f"{BASE}{carga}/").status_code == 200
