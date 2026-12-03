"""[005] HU-11 (T146): la entrada de Administración muestra qué necesita atención (§ 5.4).

AC-11.1 a AC-11.5 en Django: los conteos coinciden con el total del listado filtrado (la misma
evaluación, R-09); se recalculan en cada consulta; sin pendientes, "Sin pendientes" sin enlace; sin
color de estado; si el cálculo falla, la opción se muestra sin el dato y se registra (FR-027).
"""

import logging
import re

import pytest

from dominio.mensajes import MENSAJES, mensaje
from tests.fabricas import crear_escenario_listado

pytestmark = pytest.mark.django_db
URL = "/administracion/"


def _dato(contenido: str, clave: str) -> str:
    m = re.search(rf'<p [^>]*data-dato-estado="{clave}">(.*?)</p>', contenido, re.S)
    assert m, f"sin dato de {clave}"
    return m.group(1)


def _total(cliente, revision: str) -> int:
    html = cliente.get(f"/administracion/concursos/?revision={revision}").content.decode()
    m = re.search(r"Sorteos \d+ a \d+ de (\d+)|(1) sorteo\b", html)
    return int(next(g for g in m.groups() if g)) if m else 0


def test_conteos_iguales_al_listado_filtrado(cliente_admin):
    crear_escenario_listado(cantidad=12)
    dato = _dato(cliente_admin.get(URL).content.decode(), "sorteos")
    for revision, clave in (("listo", "listos"), ("con_errores", "errores")):
        total = _total(cliente_admin, revision)
        texto = mensaje(f"adm.estado_{clave}" + ("_uno" if total == 1 else ""), n=total)
        assert texto in dato, revision
        if total:
            assert f'href="/administracion/concursos/?revision={revision}"' in dato
    assert 'aria-hidden="true">·<' in dato  # el "·" no se lee
    assert "warning" not in dato and "success" not in dato  # sin color de estado


def test_se_recalcula_en_cada_consulta(cliente_admin):
    assert MENSAJES["adm.estado_sin_pendientes"] in _dato(
        cliente_admin.get(URL).content.decode(), "sorteos"
    )
    crear_escenario_listado(cantidad=12)
    assert MENSAJES["adm.estado_sin_pendientes"] not in _dato(
        cliente_admin.get(URL).content.decode(), "sorteos"
    )


def test_sin_pendientes_sin_enlace(cliente_admin):
    dato = _dato(cliente_admin.get(URL).content.decode(), "sorteos")
    assert dato.strip() == MENSAJES["adm.estado_sin_pendientes"]
    assert "<a " not in dato


def test_cuentas_administradoras(cliente_admin):
    dato = _dato(cliente_admin.get(URL).content.decode(), "permisos")
    assert "<a " not in dato and "administradora" in dato


def test_si_falla_el_calculo_la_opcion_se_muestra_sin_el_dato(cliente_admin, monkeypatch, caplog):
    def falla(*_a, **_k):
        raise RuntimeError("sin base")

    monkeypatch.setattr("resultados.consultas.conteo_revision", falla)
    with caplog.at_level(logging.ERROR, logger="quini6.vistas_admin"):
        contenido = cliente_admin.get(URL).content.decode()
    assert 'data-tarjeta-opcion="sorteos"' in contenido
    assert 'data-dato-estado="sorteos"' not in contenido
    assert 'data-dato-estado="permisos"' in contenido
    assert any("sorteos" in r.getMessage() for r in caplog.records)
