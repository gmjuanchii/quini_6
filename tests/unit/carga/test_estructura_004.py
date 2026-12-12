"""[004] R-20, NFR-007: pruebas estructurales de imports y de escrituras (T007).

- ``dominio/carga/`` no importa Django ni las apps del proyecto ([004] R-01).
- ``extracciones/`` sigue sin importar ``resultados``, ``jugadas`` ni ``cargas`` ([002] RN-41).
- ``cargas/`` no escribe modelos de ``resultados``: solo usa ``resultados.servicios`` ([004] R-01).
- Las consultas públicas no nombran ``OrigenVersion`` ([004] R-10, data-model § 1.3).
"""

import ast
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[3]
APPS = {"cuentas", "resultados", "jugadas", "estadisticas", "extracciones", "cargas", "quini6"}
ESCRITURAS = {
    "create",
    "save",
    "update",
    "delete",
    "bulk_create",
    "bulk_update",
    "get_or_create",
    "update_or_create",
}
#: Funciones de resultados/consultas.py de la sección de solo administración ([004] T066).
SOLO_ADMINISTRACION = {
    "origen_de_bloque",
    "comparacion_de_bloque",
    "_datos_origen",
    # [004] ampliación (R-23): contexto de revisión del listado y del lote, solo administración.
    "contextos_revision",
    "contexto_revision",
    "_sin_corroborar",
}


def modulos(*carpetas):
    for carpeta in carpetas:
        ruta = RAIZ / carpeta
        if ruta.is_file():
            yield ruta
        else:
            yield from sorted(p for p in ruta.rglob("*.py") if "migrations" not in p.parts)


def importados(ruta: Path) -> set[str]:
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    nombres = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            nombres.update(a.name.split(".")[0] for a in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module and nodo.level == 0:
            nombres.add(nodo.module.split(".")[0])
    return nombres


@pytest.mark.parametrize("ruta", list(modulos("dominio/carga")), ids=lambda p: p.name)
def test_dominio_carga_sin_django_ni_apps(ruta):
    assert not importados(ruta) & ({"django"} | APPS)


@pytest.mark.parametrize("ruta", list(modulos("extracciones")), ids=lambda p: p.name)
def test_extraccion_no_importa_resultados_jugadas_ni_cargas(ruta):
    assert not importados(ruta) & {"resultados", "jugadas", "cargas"}


def _modelos_de_resultados(arbol: ast.AST) -> set[str]:
    nombres = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.ImportFrom) and nodo.module == "resultados.models":
            nombres.update(a.asname or a.name for a in nodo.names)
    return nombres


def _raiz(nodo: ast.AST) -> str | None:
    while isinstance(nodo, ast.Attribute | ast.Call):
        nodo = nodo.value if isinstance(nodo, ast.Attribute) else nodo.func
    return nodo.id if isinstance(nodo, ast.Name) else None


@pytest.mark.parametrize("ruta", list(modulos("cargas")), ids=lambda p: p.name)
def test_cargas_no_escribe_modelos_de_resultados(ruta):
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    modelos = _modelos_de_resultados(arbol)
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.ImportFrom) and nodo.module == "resultados":
            # ``from resultados import models`` dejaría escribir sin que se note.
            assert all(a.name in {"servicios", "consultas"} for a in nodo.names), ruta
        if (
            isinstance(nodo, ast.Call)
            and isinstance(nodo.func, ast.Attribute)
            and nodo.func.attr in ESCRITURAS
        ):
            assert _raiz(nodo.func) not in modelos, f"{ruta.name}:{nodo.lineno}"


PUBLICAS = (
    "resultados/views_publicas.py",
    "resultados/api.py",
    "estadisticas",
    "jugadas",
)


@pytest.mark.parametrize("ruta", list(modulos(*PUBLICAS)), ids=lambda p: p.name)
def test_consultas_publicas_no_leen_el_origen(ruta):
    assert "OrigenVersion" not in ruta.read_text(encoding="utf-8")


@pytest.mark.parametrize("ruta", list(modulos(*PUBLICAS)), ids=lambda p: p.name)
def test_consultas_publicas_no_leen_los_lotes(ruta):
    """[004] R-30 (T137), HU-10: las publicaciones y eliminaciones en lote son solo de
    administración."""
    texto = ruta.read_text(encoding="utf-8")
    assert "PublicacionLote" not in texto and "BloqueLote" not in texto
    assert "EliminacionLote" not in texto and "SorteoEliminacion" not in texto


@pytest.mark.parametrize("modulo", ["dominio/filtros_sorteos.py", "dominio/revision_sorteo.py"])
def test_dominio_de_la_ampliacion_sin_django_ni_apps(modulo):
    """[004] R-21, R-23 (T137): funciones puras."""
    raices = {nombre.split(".")[0] for nombre in importados(RAIZ / modulo)}
    assert not raices & {"django", "resultados", "cargas", "jugadas", "cuentas", "quini6"}


def test_funciones_publicas_de_consultas_no_leen_el_origen():
    ruta = RAIZ / "resultados" / "consultas.py"
    texto = ruta.read_text(encoding="utf-8")
    for nodo in ast.parse(texto).body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name not in SOLO_ADMINISTRACION:
            segmento = ast.get_source_segment(texto, nodo) or ""
            assert "OrigenVersion" not in segmento, nodo.name
            assert "origen" not in segmento.lower(), nodo.name


def test_hay_modulos_para_revisar():
    assert len(list(modulos("dominio/carga"))) >= 7
    assert len(list(modulos("cargas"))) >= 6


# --- [004] HU-09 (T188, R-25): vías únicas de borrado ---------------------------------------

UNICAS = {"eliminar_de_concurso", "eliminar_jugadas_de_concurso"}
TODO_EL_CODIGO = (
    "cargas",
    "cuentas",
    "estadisticas",
    "extracciones",
    "jugadas",
    "quini6",
    "resultados",
)


def _funciones_que_llaman(nombre: str):
    for ruta in modulos(*TODO_EL_CODIGO):
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
        for funcion in ast.walk(arbol):
            if not isinstance(funcion, ast.FunctionDef):
                continue
            for nodo in ast.walk(funcion):
                if (
                    isinstance(nodo, ast.Call)
                    and isinstance(nodo.func, ast.Attribute | ast.Name)
                    and getattr(nodo.func, "attr", getattr(nodo.func, "id", "")) == nombre
                ):
                    yield f"{ruta.relative_to(RAIZ).as_posix()}::{funcion.name}"


@pytest.mark.parametrize("nombre", sorted(UNICAS))
def test_solo_eliminar_concurso_borra_el_registro_y_las_jugadas(nombre):
    """RN-25, R-25: el registro de cambios (solo agregado) y las jugadas de un sorteo solo se
    borran por ``resultados.servicios.eliminar_concurso``."""
    assert set(_funciones_que_llaman(nombre)) == {"resultados/servicios.py::eliminar_concurso"}


def test_solo_eliminar_concurso_borra_un_sorteo():
    """R-25: ninguna otra función borra un ``Concurso`` (las FK ``PROTECT`` son la red)."""
    llamadas = set()
    for ruta in modulos(*TODO_EL_CODIGO):
        texto = ruta.read_text(encoding="utf-8")
        for funcion in ast.walk(ast.parse(texto)):
            if isinstance(funcion, ast.FunctionDef):
                segmento = ast.get_source_segment(texto, funcion) or ""
                if (
                    "concurso.delete()" in segmento
                    or "Concurso.objects" in segmento
                    and ".delete()" in segmento
                    and "filter(numero" in segmento
                ):
                    llamadas.add(f"{ruta.relative_to(RAIZ).as_posix()}::{funcion.name}")
    assert llamadas == {"resultados/servicios.py::eliminar_concurso"}


def test_eliminar_concurso_no_crea_registros():
    """RN-25: la eliminación no deja registro ni copia (no llama a ``_registrar`` ni crea filas)."""
    texto = (RAIZ / "resultados" / "servicios.py").read_text(encoding="utf-8")
    funcion = next(
        n
        for n in ast.parse(texto).body
        if isinstance(n, ast.FunctionDef) and n.name == "eliminar_concurso"
    )
    segmento = ast.get_source_segment(texto, funcion) or ""
    assert "_registrar(" not in segmento and ".create(" not in segmento
