"""[004] HU-04: Administrar permisos desde la pantalla (T092). AC-4.1 a AC-4.7, FR-021 a FR-024."""

import re

import pytest
from django.test import Client

from cuentas.models import CambioPermiso, Usuario
from tests.fabricas import crear_usuario

pytestmark = pytest.mark.django_db

INICIO = "/administracion/permisos/"


@pytest.fixture
def cuentas(db):
    admin1 = crear_usuario("admin1@ejemplo.com", admin=True)
    admin2 = crear_usuario("admin2@ejemplo.com", admin=True)
    comun = crear_usuario("comun@ejemplo.com")
    clientes = {}
    for nombre, cuenta in (("admin1", admin1), ("admin2", admin2), ("comun", comun)):
        clientes[nombre] = Client()
        clientes[nombre].force_login(cuenta)
    return {"admin1": admin1, "admin2": admin2, "comun": comun}, clientes


def _html(respuesta) -> str:
    return respuesta.content.decode()


def test_lista_por_correo_con_cuenta_actual(cuentas):
    _, clientes = cuentas
    html = _html(clientes["admin1"].get(INICIO))
    assert re.findall(r'data-administrador="([^"]+)"', html) == [
        "admin1@ejemplo.com",
        "admin2@ejemplo.com",
    ]
    fila = re.search(r'data-administrador="admin1@ejemplo.com".*?</tr>', html, re.S).group(0)
    assert "Cuenta actual" in fila
    assert "Quitar permiso" in html
    assert "Todavía no hay cambios de permisos." in html


def test_otorgar_y_efecto_inmediato(cuentas):
    datos, clientes = cuentas
    r = clientes["admin1"].post(INICIO, {"correo": "COMUN@ejemplo.com"})
    assert r.status_code == 303 and r["Location"] == INICIO
    pagina = _html(clientes["admin1"].get(INICIO))
    assert "Se otorgó el permiso de administrador a comun@ejemplo.com." in pagina
    # La cuenta ve "Administración" en su siguiente consulta, sin volver a ingresar.
    assert 'href="/administracion/"' in _html(clientes["comun"].get("/resultados/"))
    assert clientes["comun"].get(INICIO).status_code == 200


@pytest.mark.parametrize(
    ("correo", "texto"),
    [
        ("nadie@ejemplo.com", "No existe una cuenta con ese correo."),
        ("admin2@ejemplo.com", "La cuenta ya tiene permiso de administrador."),
    ],
)
def test_errores_junto_al_campo(cuentas, correo, texto):
    _, clientes = cuentas
    r = clientes["admin1"].post(INICIO, {"correo": correo})
    assert r.status_code == 200 and texto in _html(r)
    assert 'aria-invalid="true"' in _html(r)
    assert not CambioPermiso.objects.exists()


def test_quitar_con_confirmacion_y_perdida_inmediata(cuentas):
    datos, clientes = cuentas
    ruta = f"{INICIO}{datos['admin2'].pk}/quitar/"
    confirmacion = _html(clientes["admin1"].get(ruta))
    assert "¿Quitar el permiso de administrador a admin2@ejemplo.com?" in confirmacion
    assert "Cancelar" in confirmacion
    r = clientes["admin1"].post(ruta)
    assert r.status_code == 303 and r["Location"] == INICIO
    assert "Se quitó el permiso de administrador a admin2@ejemplo.com." in _html(
        clientes["admin1"].get(INICIO)
    )
    # La sesión de admin2 sigue abierta, pero en su siguiente consulta ya no accede.
    assert clientes["admin2"].get(INICIO).status_code == 403


def test_quitarse_el_propio_permiso(cuentas):
    datos, clientes = cuentas
    r = clientes["admin1"].post(f"{INICIO}{datos['admin1'].pk}/quitar/")
    assert r.status_code == 303 and r["Location"] == "/"
    datos["admin1"].refresh_from_db()
    assert not datos["admin1"].es_administrador
    destino = _html(clientes["admin1"].get("/", follow=True))
    assert "Se quitó el permiso de administrador a su cuenta." in destino


def test_ultimo_administrador(cuentas):
    datos, clientes = cuentas
    clientes["admin1"].post(f"{INICIO}{datos['admin2'].pk}/quitar/")
    r = clientes["admin1"].post(f"{INICIO}{datos['admin1'].pk}/quitar/")
    assert r.status_code == 303 and r["Location"] == INICIO
    assert "Debe quedar al menos un administrador." in _html(clientes["admin1"].get(INICIO))
    datos["admin1"].refresh_from_db()
    assert datos["admin1"].es_administrador


def test_quitar_a_una_cuenta_que_no_es_administradora(cuentas):
    datos, clientes = cuentas
    ruta = f"{INICIO}{datos['comun'].pk}/quitar/"
    assert clientes["admin1"].get(ruta).status_code == 404
    assert clientes["admin1"].post(ruta).status_code == 404


def test_historial_del_mas_reciente_al_mas_antiguo(cuentas):
    datos, clientes = cuentas
    clientes["admin1"].post(INICIO, {"correo": "comun@ejemplo.com"})
    clientes["admin1"].post(f"{INICIO}{datos['admin2'].pk}/quitar/")
    html = _html(clientes["admin1"].get(INICIO))
    historial = html.split("Historial de permisos", 1)[1]
    assert historial.index("Quitó el permiso") < historial.index("Otorgó el permiso")
    assert "admin1@ejemplo.com" in historial and "comun@ejemplo.com" in historial
    assert Usuario.objects.filter(es_administrador=True).count() == 2


def test_sin_sesion_y_cuenta_comun(cuentas):
    _, clientes = cuentas
    assert Client().get(INICIO)["Location"].startswith("/ingresar/")
    assert clientes["comun"].get(INICIO).status_code == 403
