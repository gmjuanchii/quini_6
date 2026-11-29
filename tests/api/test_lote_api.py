"""[004] contracts/api.md § 5 (T174): publicación de los sorteos filtrados por la API v1."""

import json
import uuid
from io import StringIO

import pytest
from django.core.management import call_command
from django.test import Client

from resultados.models import PublicacionLote
from tests.api.conftest import token_csrf
from tests.fabricas import crear_escenario_listado, crear_usuario

pytestmark = pytest.mark.django_db
API = "/api/v1/admin/sorteos/publicaciones/"


@pytest.fixture
def cliente(db):
    cliente = Client(enforce_csrf_checks=True)
    cliente.force_login(crear_usuario("admin@lote.local", admin=True))
    return cliente


@pytest.fixture
def escenario(cliente):
    return crear_escenario_listado(cantidad=30)


def _post(cliente, ruta, cuerpo, clave=None, csrf=True):
    extra = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)} if csrf else {}
    if clave:
        extra["HTTP_IDEMPOTENCY_KEY"] = clave
    return cliente.post(ruta, data=json.dumps(cuerpo), content_type="application/json", **extra)


def test_preparar_ver_y_confirmar(cliente, escenario):
    respuesta = _post(cliente, API, {"filtros": {"anio": "2024"}}, clave=str(uuid.uuid4()))
    assert respuesta.status_code == 201
    lote = respuesta.json()
    assert lote["estado"] == "PREPARADA" and lote["estado_texto"] == "Por confirmar"
    assert lote["filtros"]["anio"] == 2024 and not lote["sin_filtros"]
    assert lote["conteos"]["bloques"] > 0 and lote["conteos"]["por_modalidad"]
    assert lote["fuera"]["elementos"] and lote["advertencias"]
    assert "no-store" in respuesta["Cache-Control"]

    visto = cliente.get(f"{API}{lote['id']}/").json()
    assert visto["id"] == lote["id"]

    sin_cotejo = _post(cliente, f"{API}{lote['id']}/confirmar/", {"advertencias": True})
    assert sin_cotejo.status_code == 422
    assert sin_cotejo.json()["errores"][0]["campo"] == "cotejo"

    clave = str(uuid.uuid4())
    confirmado = _post(
        cliente, f"{API}{lote['id']}/confirmar/", {"cotejo": True, "advertencias": True}, clave
    )
    assert confirmado.status_code == 202 and confirmado.json()["estado"] == "EN_CURSO"
    otra_vez = _post(cliente, f"{API}{lote['id']}/confirmar/", {"cotejo": True}, clave)
    assert otra_vez.status_code == 200 and otra_vez.json()["estado"] == "EN_CURSO"

    call_command("procesar_cargas", "--una-vez", stdout=StringIO())
    terminado = cliente.get(f"{API}{lote['id']}/").json()
    assert terminado["estado"] == "TERMINADA" and terminado["resultado"]["publicados"] > 0


def test_preparar_repetido_con_la_misma_clave_es_el_mismo_lote(cliente, escenario):
    clave = str(uuid.uuid4())
    primero = _post(cliente, API, {"filtros": {}}, clave).json()
    segundo = _post(cliente, API, {"filtros": {}}, clave).json()
    assert primero["id"] == segundo["id"] and PublicacionLote.objects.count() == 1
    assert primero["sin_filtros"]


def test_filtros_invalidos_422(cliente, escenario):
    respuesta = _post(cliente, API, {"filtros": {"numero_desde": "x"}})
    assert respuesta.status_code == 422
    assert respuesta.json()["errores"][0]["codigo"] == "listado.numero_invalido"


def test_nada_para_publicar_422(cliente, escenario):
    numero = str(escenario["publicado"])
    lote = _post(cliente, API, {"filtros": {"numero_desde": numero, "numero_hasta": numero}}).json()
    respuesta = _post(cliente, f"{API}{lote['id']}/confirmar/", {"cotejo": True})
    assert respuesta.status_code == 422
    assert respuesta.json()["errores"][0]["codigo"] == "lote.ninguno"


def test_lote_de_otra_sesion_404(cliente, escenario):
    lote = _post(cliente, API, {"filtros": {}}).json()
    otro = Client()
    otro.force_login(crear_usuario("admin2@lote.local", admin=True))
    respuesta = otro.get(f"{API}{lote['id']}/")
    assert respuesta.status_code == 404


def test_listado_informa_el_lote_en_curso(cliente, escenario):
    lote = _post(cliente, API, {"filtros": {}}).json()
    _post(cliente, f"{API}{lote['id']}/confirmar/", {"cotejo": True, "advertencias": True})
    listado = cliente.get("/api/v1/admin/sorteos/listado/").json()
    assert listado["lote_en_curso"]["id"] == lote["id"]
    call_command("procesar_cargas", "--una-vez", stdout=StringIO())
    listado = cliente.get("/api/v1/admin/sorteos/listado/").json()
    assert listado["lote_en_curso"] is None
    assert listado["lote_terminado"]["id"] == lote["id"]
    assert cliente.get("/api/v1/admin/sorteos/listado/").json()["lote_terminado"] is None


def test_csrf_y_acceso(cliente, escenario, client):
    assert _post(cliente, API, {"filtros": {}}, csrf=False).status_code == 403
    assert client.post(API, data="{}", content_type="application/json").status_code in (401, 403)
    client.force_login(crear_usuario("comun@lote.local"))
    assert client.get(f"{API}1/").status_code == 403
