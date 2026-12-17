"""[006] Pruebas estructurales de la simulación (T007; RN-09, RN-04, R-07).

- ``dominio/simulacion.py`` es puro: no importa Django ni las apps del proyecto.
- ``simulaciones`` no guarda nada (RN-09): sin ``models.py`` ni ``migrations/`` y sin importar
  ``jugadas.servicios``, ``resultados.servicios`` ni ``cargas``.
- RN-04: ningún tipo de ``dominio/simulacion.py`` tiene un campo de totales ni de "ganado".
"""

import ast
import importlib
import inspect
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DOMINIO = RAIZ / "dominio" / "simulacion.py"
APP = RAIZ / "simulaciones"
APPS = {
    "cuentas",
    "resultados",
    "jugadas",
    "estadisticas",
    "extracciones",
    "cargas",
    "simulaciones",
    "quini6",
}
PROHIBIDOS_EN_APP = ("jugadas.servicios", "resultados.servicios", "cargas")
CAMPOS_PROHIBIDOS = ("total_importe", "suma", "ganado")


def importados(ruta: Path) -> set[str]:
    """Módulos importados con su ruta completa: ``from resultados import servicios`` cuenta como
    ``resultados`` y ``resultados.servicios``."""
    nombres = set()
    for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            nombres.update(a.name for a in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module and nodo.level == 0:
            nombres.add(nodo.module)
            nombres.update(f"{nodo.module}.{a.name}" for a in nodo.names)
    return nombres


def test_dominio_simulacion_sin_django_ni_apps():
    """[006] R-07: la regla vive en el dominio, sin Django."""
    raices = {nombre.split(".")[0] for nombre in importados(DOMINIO)}
    assert not raices & ({"django"} | APPS)


def test_simulaciones_sin_modelos_ni_migraciones():
    """[006] RN-09, R-07: la app no tiene dónde guardar nada."""
    assert APP.is_dir()
    assert not (APP / "models.py").exists()
    assert not (APP / "migrations").exists()


def test_simulaciones_no_importa_servicios_que_escriben():
    """[006] RN-09: la app no llama a lo que escribe jugadas, resultados ni cargas."""
    usos = {
        f"{ruta.name}: {nombre}"
        for ruta in sorted(APP.rglob("*.py"))
        for nombre in importados(ruta)
        if any(nombre == p or nombre.startswith(f"{p}.") for p in PROHIBIDOS_EN_APP)
    }
    assert not usos


def test_tipos_de_simulacion_sin_totales_ni_ganado():
    """[006] RN-04: la simulación no suma importes ni dice cuánto "se habría ganado"."""
    modulo = importlib.import_module("dominio.simulacion")
    campos = {
        f"{nombre}.{campo}"
        for nombre, clase in inspect.getmembers(modulo, inspect.isclass)
        if clase.__module__ == modulo.__name__
        for campo in inspect.get_annotations(clase)
        if any(p in campo.lower() for p in CAMPOS_PROHIBIDOS)
    }
    assert not campos
