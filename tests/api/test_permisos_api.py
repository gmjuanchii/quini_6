"""[004] contracts/api.md § 2 "Permisos" (T096)."""

import json

import pytest
from django.test import Client

from cuentas.models import CambioPermiso, Usuario
from tests.api.conftest import token_csrf
from tests.fabricas import crear_usuario

pytestmark = pytest.mark.django_db

BASE = "/api/v1/admin/permisos/"


@pytest.fixture
def admin1(db):
    cuenta = crear_usuario("admin1@api.local", admin=True)
    cliente = Client(enforce_csrf_checks=True)
    cliente.force_login(cuenta)
    cliente.cuenta = cuenta
    return cliente


def _post(cliente, ruta, cuerpo=None, clave=None, csrf=True):
    extra = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)} if csrf else {}
    if clave:
        extra["HTTP_IDEMPOTENCY_KEY"] = clave
    return cliente.post(ruta, json.dumps(cuerpo or {}), content_type="application/json", **extra)


def test_ver_permisos(admin1):
    crear_usuario("admin2@api.local", admin=True)
    r = admin1.get(BASE)
    assert r.status_code == 200 and r["Cache-Control"] == "no-store"
    datos = r.json()
    assert [(a["correo"], a["es_cuenta_actual"]) for a in datos["administradores"]] == [
        ("admin1@api.local", True),
        ("admin2@api.local", False),
    ]
    assert datos["historial"]["elementos"] == []


def test_otorgar_201_y_422(admin1):
    crear_usuario("comun@api.local")
    r = _post(admin1, BASE, {"correo": "comun@api.local"}, clave="k1")
    assert r.status_code == 201 and r.json()["correo"] == "comun@api.local"
    repetido = _post(admin1, BASE, {"correo": "comun@api.local"}, clave="k1")
    assert repetido.status_code == 201 and CambioPermiso.objects.count() == 1
    ya = _post(admin1, BASE, {"correo": "comun@api.local"})
    assert ya.status_code == 422
    assert ya.json()["errores"][0] == {
        "campo": "correo",
        "codigo": "permisos.ya_es_admin",
        "mensaje": "La cuenta ya tiene permiso de administrador.",
    }
    nadie = _post(admin1, BASE, {"correo": "nadie@api.local"})
    assert nadie.json()["errores"][0]["codigo"] == "permisos.no_existe"
    historial = admin1.get(BASE).json()["historial"]["elementos"]
    assert historial[0]["accion_texto"] == "Otorgó el permiso"
    assert historial[0]["autor"] == "admin1@api.local"


def test_datos_para_quitar_y_quitar(admin1):
    otra = crear_usuario("admin2@api.local", admin=True)
    comun = crear_usuario("comun@api.local")
    assert admin1.get(f"{BASE}{comun.pk}/quitar/").status_code == 404
    assert admin1.get(f"{BASE}{otra.pk}/quitar/").json()["correo"] == "admin2@api.local"
    r = _post(admin1, f"{BASE}{otra.pk}/quitar/")
    assert r.status_code == 200
    assert r.json() == {"correo": "admin2@api.local", "era_cuenta_actual": False}
    assert _post(admin1, f"{BASE}{otra.pk}/quitar/").status_code == 404


def test_quitar_al_ultimo_409(admin1):
    r = _post(admin1, f"{BASE}{admin1.cuenta.pk}/quitar/")
    assert r.status_code == 409
    assert r.json()["detail"].startswith("Debe quedar al menos un administrador.")
    assert Usuario.objects.get(pk=admin1.cuenta.pk).es_administrador


def test_quitarse_el_propio_permiso(admin1):
    crear_usuario("admin2@api.local", admin=True)
    r = _post(admin1, f"{BASE}{admin1.cuenta.pk}/quitar/", clave="propia")
    assert r.json() == {"correo": "admin1@api.local", "era_cuenta_actual": True}


def test_401_403_y_csrf(visitante, usuario, admin1):
    assert visitante.get(BASE).status_code == 401
    assert usuario.get(BASE).status_code == 403
    assert _post(admin1, BASE, {"correo": "x@api.local"}, csrf=False).status_code == 403


def test_005_historial_con_desde_y_hasta(admin1):
    """[005] contracts/api.md § 2.6 (T099): posición del primero y del último del historial."""
    from cuentas.servicios import otorgar_permiso
    from tests.fabricas import crear_usuario

    crear_usuario("nueva-005@prueba.local")
    otorgar_permiso(None, "nueva-005@prueba.local")
    historial = admin1.get("/api/v1/admin/permisos/").json()["historial"]
    assert historial["total"] >= 1
    assert (historial["desde"], historial["hasta"]) == (1, len(historial["elementos"]))