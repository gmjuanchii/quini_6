"""[004] HU-03, FR-001, AC-3.1: ``GET /api/v1/admin/inicio/`` (T077)."""

import pytest

pytestmark = pytest.mark.django_db

RUTA = "/api/v1/admin/inicio/"


def test_dos_opciones_con_titulo_descripcion_y_destino(administrador):
    r = administrador.get(RUTA)
    assert r.status_code == 200 and r["Cache-Control"] == "no-store"
    assert r.json()["opciones"] == [
        {
            "clave": "sorteos",
            "titulo": "Administrar sorteos",
            "descripcion": "Cargar, revisar y publicar sorteos, y extraerlos de las fuentes.",
            "href": "/administracion/concursos/",
        },
        {
            "clave": "permisos",
            "titulo": "Administrar permisos",
            "descripcion": "Otorgar y quitar el permiso de administrador a las cuentas.",
            "href": "/administracion/permisos/",
        },
    ]


def test_401_y_403(visitante, usuario):
    assert visitante.get(RUTA).status_code == 401
    assert usuario.get(RUTA).status_code == 403
