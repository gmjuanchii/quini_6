"""Lectura de los catálogos de mensajes de las specs ([003] R-13, contracts/mensajes.md).

Regla (contracts/mensajes.md, "Formato verificable"): una clave por fila; el texto es la celda
"Ahora" (§ 2 y § 3 de [003]) o "Texto" (§ 4 de [003] y catálogos de [001] y [002]) hasta la primera
marca ✓, † o ‡, o la celda completa si no tiene marca.
"""

from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO_001 = RAIZ / "specs" / "001-quini6-mvp" / "contracts" / "mensajes.md"
CATALOGO_002 = RAIZ / "specs" / "002-extraccion-historica-csv" / "contracts" / "mensajes.md"
CATALOGO_003 = RAIZ / "specs" / "003-modernizacion-ui-ux" / "contracts" / "mensajes.md"
CATALOGO_004 = RAIZ / "specs" / "004-administracion-carga-csv" / "contracts" / "mensajes.md"
CATALOGO_005 = RAIZ / "specs" / "005-sistema-diseno-patrones" / "contracts" / "mensajes.md"
CATALOGO_006 = RAIZ / "specs" / "006-simulacion-historico" / "contracts" / "mensajes.md"

_MARCA = re.compile(r"\s*[✓†‡].*$")
_CLAVE = re.compile(r"^`([a-z0-9_]+(?:\.[a-z0-9_]+)+)`")
_SECCION = re.compile(r"^## (\d+)\.")
_ACLARACION_FINAL = re.compile(r"\s*\([^()]*\)\s*$")

RETIRADA = "*(se retira"
"""Prefijo del texto de una fila del catálogo [005] cuya clave deja de existir."""

SIN_CAMBIO = "sin cambio"
"""Texto de una fila del catálogo [005] que conserva el texto anterior de la clave."""


def _celdas(linea: str) -> list[str]:
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def _texto(celda: str) -> str:
    return _MARCA.sub("", celda).strip()


def leer_tabla(ruta: Path, columna: int | None = None) -> dict[str, str]:
    """Devuelve ``clave → texto`` de las tablas cuya primera celda es una clave entre comillas.

    ``columna`` fija el índice de la celda del texto; si es ``None`` se usa la última celda
    antes de "Origen" según el encabezado de cada tabla.
    """
    resultado: dict[str, str] = {}
    indice_texto = columna
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = _celdas(linea)
        if celdas and celdas[0] == "Clave":
            if columna is None:
                encabezados = [c.lower() for c in celdas]
                if "ahora" in encabezados:
                    indice_texto = encabezados.index("ahora")
                else:
                    indice_texto = 1
            continue
        coincidencia = _CLAVE.match(celdas[0]) if celdas else None
        if not coincidencia or indice_texto is None or len(celdas) <= indice_texto:
            continue
        clave = coincidencia.group(1)
        if clave not in resultado:  # las tablas de "heredados" repiten claves
            resultado[clave] = _texto(celdas[indice_texto])
    return resultado


def leer_seccion(ruta: Path, numero: int) -> dict[str, str]:
    """Devuelve ``clave → texto`` de las tablas de la sección ``## {numero}.`` ([005] T005).

    Misma regla que :func:`leer_tabla`: la celda "Ahora" (o "Texto"; "Texto / Ahora" en las
    tablas que mezclan las dos) hasta la primera marca ✓/†/‡. Una celda sin marca que termina en
    una aclaración entre paréntesis ("Cargando… (existente, sin cambios: …)") la pierde. Las filas
    de claves que se retiran conservan el texto ``*(se retira…)*`` para que la prueba lo verifique.
    """
    resultado: dict[str, str] = {}
    actual: int | None = None
    indice_texto: int | None = None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        seccion = _SECCION.match(linea)
        if seccion:
            actual = int(seccion.group(1))
            indice_texto = None
            continue
        if actual != numero or not linea.startswith("|"):
            continue
        celdas = _celdas(linea)
        if celdas and celdas[0] == "Clave":
            encabezados = [c.lower() for c in celdas]
            candidatos = [i for i, c in enumerate(encabezados) if "ahora" in c or c == "texto"]
            indice_texto = candidatos[-1] if candidatos else len(celdas) - 1
            continue
        coincidencia = _CLAVE.match(celdas[0]) if celdas else None
        if not coincidencia or indice_texto is None or len(celdas) <= indice_texto:
            continue
        celda = celdas[indice_texto]
        if celda.startswith(RETIRADA) or celda.startswith(SIN_CAMBIO):
            texto = celda
        elif _MARCA.search(celda):
            texto = _texto(celda)
        else:
            texto = _ACLARACION_FINAL.sub("", celda).strip()
        resultado.setdefault(coincidencia.group(1), texto)
    return resultado


def secciones_005(numeros) -> dict[str, str]:
    """Textos vigentes de las secciones ya implementadas del catálogo [005]: sin las claves que se
    retiran (``RETIRADA``) ni las que conservan su texto (``SIN_CAMBIO``)."""
    textos: dict[str, str] = {}
    for numero in numeros:
        for clave, texto in leer_seccion(CATALOGO_005, numero).items():
            if not texto.startswith((RETIRADA, SIN_CAMBIO)):
                textos[clave] = texto
    return textos


def retiradas_005(numeros) -> set[str]:
    """Claves que las secciones ya implementadas del catálogo [005] retiran."""
    return {
        clave
        for numero in numeros
        for clave, texto in leer_seccion(CATALOGO_005, numero).items()
        if texto.startswith(RETIRADA)
    }


#: [006] T009: las secciones con tablas del catálogo 006 (§§ 1 a 5).
SECCIONES_006 = range(1, 6)

REUTILIZADA = "="
"""Prefijo del texto de una fila del catálogo [006] cuya clave ya existe y no cambia."""


def secciones_006() -> dict[str, str]:
    """Textos nuevos del catálogo [006]: sin las claves que se reutilizan (``REUTILIZADA``)."""
    return {
        clave: texto
        for numero in SECCIONES_006
        for clave, texto in leer_seccion(CATALOGO_006, numero).items()
        if not texto.startswith(REUTILIZADA)
    }


def normalizar(texto: str) -> str:
    """[005] T134: el catálogo usa espacios sin corte (U+00A0) en "N.º 3319", "5 MB" y "Página 2 de
    6"; los contratos se escriben con espacios comunes, así que se comparan sin esa diferencia."""
    return texto.replace(" ", " ")


#: [005] T173: las secciones con tablas del catálogo 005 (§§ 2 a 16), todas aplicadas.
SECCIONES_005 = range(2, 17)


def catalogo_esperado() -> dict[str, str]:
    """Catálogo vigente: [001] y [002], con lo que [003], [004], [005] y [006] reescriben, agregan
    o retiran encima, en ese orden."""
    esperado: dict[str, str] = {}
    esperado.update(leer_tabla(CATALOGO_001))
    esperado.update(leer_tabla(CATALOGO_002))
    esperado.update(leer_tabla(CATALOGO_003))
    esperado.update(leer_tabla(CATALOGO_004))
    esperado.update(secciones_005(SECCIONES_005))
    for clave in retiradas_005(SECCIONES_005):
        esperado.pop(clave, None)
    esperado.update(secciones_006())
    return esperado
