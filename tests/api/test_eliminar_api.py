"""[004] contracts/api.md § 5 (T191): eliminar un sorteo por la API v1."""

import json
import uuid

import pytest
from django.test import Client

from resultados.models import Concurso
from tests.api.conftest import token_csrf
from tests.fabricas import crear_bloque_lote, crear_escenario_listado, crear_lote, crear_usuario

pytestmark = pytest.mark.django_db


@pytest.fixture
def cliente(db):
    cliente = Client(enforce_csrf_checks=True)
    cliente.force_login(crear_usuario("admin@eliminar.local", admin=True))
    return cliente


@pytest.fixture
def escenario(cliente):
    return crear_escenario_listado(cantidad=12)


def _api(numero):
    return f"/api/v1/admin/sorteos/{numero}/eliminar/"


def _post(cliente, numero, cuerpo, clave=None, csrf=True):
    extra = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)} if csrf else {}
    if clave:
        extra["HTTP_IDEMPOTENCY_KEY"] = clave
    return cliente.post(_api(numero), json.dumps(cuerpo), content_type="application/json", **extra)


def test_datos_de_la_confirmacion(cliente, escenario):
    datos = cliente.get(_api(escenario["con_jugadas"])).json()
    assert datos["publicado"] and datos["jugadas"] == 3 and datos["requiere_numero"]
    assert datos["versiones"] > 0 and not datos["en_uso"]
    assert datos["revision"]["situacion"] == "SIN_PENDIENTES"
    simple = cliente.get(_api(escenario["borrador_sin_jugadas"])).json()
    assert not simple["requiere_numero"] and simple["jugadas"] == 0


def test_eliminar_con_numero_e_idempotencia(cliente, escenario):
    numero = escenario["con_jugadas"]
    mal = _post(cliente, numero, {"numero_confirmado": numero + 1})
    assert mal.status_code == 422
    assert mal.json()["errores"][0]["campo"] == "numero_confirmado"
    clave = str(uuid.uuid4())
    bien = _post(cliente, numero, {"numero_confirmado": numero}, clave)
    assert bien.status_code == 200 and bien.json() == {"numero": numero, "jugadas": 3}
    assert not Concurso.objects.filter(numero=numero).exists()
    otra_vez = _post(cliente, numero, {"numero_confirmado": numero}, clave)
    assert otra_vez.status_code == 200 and otra_vez.json()["numero"] == numero
    sin_clave = _post(cliente, numero, {"numero_confirmado": numero})
    assert sin_clave.status_code == 404
    assert sin_clave.json()["detail"] == "El sorteo ya no existe."


def test_en_uso_409(cliente, escenario):
    numero = escenario["listo"]
    concurso = Concurso.objects.get(numero=numero)
    lote = crear_lote(concurso.creado_por, estado="EN_CURSO")
    crear_bloque_lote(lote, concurso.modalidades.first().versiones_numeros.first())
    respuesta = _post(cliente, numero, {})
    assert respuesta.status_code == 409
    assert Concurso.objects.filter(numero=numero).exists()


def test_el_listado_ofrece_eliminar(cliente, escenario):
    elementos = cliente.get("/api/v1/admin/sorteos/listado/").json()["pagina"]["elementos"]
    assert all(e["acciones"] == ["ver", "eliminar"] for e in elementos)


def test_csrf_y_acceso(cliente, escenario, client):
    assert _post(cliente, escenario["listo"], {}, csrf=False).status_code == 403
    client.force_login(crear_usuario("comun@eliminar.local"))
    assert client.get(_api(escenario["listo"])).status_code == 403
