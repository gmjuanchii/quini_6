"""[004] HU-10, contracts/api.md § 6: eliminar los sorteos seleccionados o filtrados (API v1)."""

import json
import uuid
from io import StringIO

import pytest
from django.core.management import call_command
from django.test import Client

from resultados.models import Concurso
from tests.api.conftest import token_csrf
from tests.fabricas import crear_escenario_listado, crear_usuario

pytestmark = pytest.mark.django_db
API = "/api/v1/admin/sorteos/eliminaciones/"


@pytest.fixture
def cliente(db):
    cliente = Client(enforce_csrf_checks=True)
    cliente.force_login(crear_usuario("admin@eliminacion.local", admin=True))
    return cliente


@pytest.fixture
def escenario(cliente):
    return crear_escenario_listado(cantidad=12, anios=(2024,), con_pendientes=1)


def _post(cliente, ruta, cuerpo, clave=None):
    extra = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)}
    if clave:
        extra["HTTP_IDEMPOTENCY_KEY"] = clave
    return cliente.post(ruta, data=json.dumps(cuerpo), content_type="application/json", **extra)


def test_preparar_ver_confirmar_y_procesar(cliente, escenario):
    """AC-10.2 a AC-10.6."""
    numeros = [escenario["listo"], escenario["publicado"]]
    clave = str(uuid.uuid4())
    respuesta = _post(cliente, API, {"filtros": {"estado": "todos"}, "numeros": numeros}, clave)
    assert respuesta.status_code == 201
    lote = respuesta.json()
    assert lote["estado"] == "PREPARADA" and lote["seleccion"]
    assert lote["conteos"] == {"eliminar": 1, "fuera": 1}
    filas = {s["numero"]: s for s in lote["sorteos"]["elementos"]}
    assert filas[escenario["listo"]]["se_elimina"]
    assert not filas[escenario["publicado"]]["se_elimina"]
    assert filas[escenario["publicado"]]["motivo"].startswith("Está publicado")
    assert lote["volver"] == "/administracion/concursos/?estado=todos"
    assert "no-store" in respuesta["Cache-Control"]
    repetido = _post(cliente, API, {"filtros": {}, "numeros": [1]}, clave)
    assert repetido.json()["id"] == lote["id"]

    confirmar = f"{API}{lote['id']}/confirmar/"
    clave = str(uuid.uuid4())
    confirmada = _post(cliente, confirmar, {}, clave)
    assert confirmada.status_code == 202 and confirmada.json()["estado"] == "EN_CURSO"
    assert _post(cliente, confirmar, {}, clave).status_code == 200

    call_command("procesar_cargas", "--una-vez", stdout=StringIO())
    terminada = cliente.get(f"{API}{lote['id']}/").json()
    assert terminada["estado"] == "TERMINADA"
    assert terminada["resultado"] == {"eliminados": 1, "fuera": 1}
    assert [s["numero"] for s in terminada["sorteos"]["elementos"]] == [escenario["publicado"]]
    assert not Concurso.objects.filter(numero=escenario["listo"]).exists()


def test_seleccion_vacia_y_filtros_invalidos(cliente, escenario):
    vacia = _post(cliente, API, {"filtros": {}, "numeros": []})
    assert vacia.status_code == 422
    error = vacia.json()["errores"][0]
    assert error["campo"] == "numeros" and error["codigo"] == "elim_lote.ninguno_seleccionado"
    invalidos = _post(cliente, API, {"filtros": {"anio": "1900"}})
    assert invalidos.status_code == 422


def test_ninguno_eliminable_y_otra_sesion(cliente, escenario):
    """AC-10.8; una eliminación sin confirmar es de la sesión que la preparó."""
    lote = _post(cliente, API, {"numeros": [escenario["con_jugadas"]]}).json()
    respuesta = _post(cliente, f"{API}{lote['id']}/confirmar/", {})
    assert respuesta.status_code == 422
    assert respuesta.json()["errores"][0]["codigo"] == "elim_lote.ninguno"
    otro = Client()
    otro.force_login(crear_usuario("otro@eliminacion.local", admin=True))
    assert otro.get(f"{API}{lote['id']}/").status_code == 404
