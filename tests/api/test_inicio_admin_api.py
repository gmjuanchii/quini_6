"""[004] HU-03, FR-001, AC-3.1: ``GET /api/v1/admin/inicio/`` (T077)."""

import pytest

pytestmark = pytest.mark.django_db

RUTA = "/api/v1/admin/inicio/"


def test_dos_opciones_con_titulo_descripcion_y_destino(administrador):
    r = administrador.get(RUTA)
    assert r.status_code == 200 and r["Cache-Control"] == "no-store"
    # [005] contracts/api.md § 2.4: agregado compatible ``estado`` (se verifica aparte).
    assert [{k: v for k, v in o.items() if k != "estado"} for o in r.json()["opciones"]] == [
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


# -- [005] HU-11 (T148): dato de estado de cada opción (contracts/api.md § 2.4) --------------------


def test_005_dato_de_estado_coincide_con_el_listado(administrador):
    from tests.fabricas import crear_escenario_listado

    crear_escenario_listado(cantidad=12)
    sorteos, permisos = administrador.get(RUTA).json()["opciones"]
    partes = {p["href"]: p for p in sorteos["estado"]["partes"]}
    for revision in ("listo", "con_errores"):
        listado = administrador.get(f"/api/v1/admin/sorteos/listado/?revision={revision}").json()
        parte = partes.get(f"/administracion/concursos/?revision={revision}")
        total = listado["pagina"]["total"]
        assert (parte["cantidad"] if parte else 0) == total, revision  # AC-11.2
    assert sorteos["estado"]["sin_pendientes"] is False
    assert permisos["estado"]["partes"][0]["href"] is None
    assert permisos["estado"]["partes"][0]["texto"].endswith("administradora") or permisos[
        "estado"
    ]["partes"][0]["texto"].endswith("administradoras")


def test_005_sin_pendientes(administrador):
    sorteos = administrador.get(RUTA).json()["opciones"][0]
    assert sorteos["estado"] == {
        "sin_pendientes": True,
        "texto_sin_pendientes": "Sin pendientes",
        "partes": [],
    }
