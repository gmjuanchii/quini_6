"""[004] R-10: claves de dato de un bloque y sus rótulos visibles.

Claves (nombres internos de [001]): ``numeros``; en premios, ``aciertos_categoria_ganadora``,
``sin_ganadores`` y ``{CATEGORIA}.{campo}`` (``PRIMER.ganadores``, ``UNICO.importe_individual``…).
Los rótulos repiten los de los formularios de premios de [001] (``templates/resultados/admin/
premios.html``), para que el administrador reconozca el dato en el panel y en las advertencias.
"""

from __future__ import annotations

from dominio.tipos import Modalidad, nombre_categoria

CAMPOS_PREMIO = ("ganadores", "importe_categoria", "importe_individual", "pozo_vacante_acumulado")
ACIERTOS = "aciertos_categoria_ganadora"
SIN_GANADORES = "sin_ganadores"

#: Modalidades con categoría ganadora variable ([001] RN-26).
CON_CATEGORIA_GANADORA = (Modalidad.SIEMPRE_SALE, Modalidad.PREMIO_EXTRA)

_CAMPOS = {
    "numeros": "Números",
    "ganadores": "Ganadores",
    "importe_categoria": "Importe destinado a la categoría",
    "importe_individual": "Importe individual por ganador",
    "pozo_vacante_acumulado": "Pozo vacante o acumulado",
    ACIERTOS: "Aciertos de la categoría ganadora",
    SIN_GANADORES: "Sin ganadores",
}

#: Columnas del CSV de [002] → campo de [001] (``pozo_destinado`` → ``importe_categoria``).
COLUMNA_A_CAMPO = {
    "ganadores": "ganadores",
    "pozo_destinado": "importe_categoria",
    "importe_individual": "importe_individual",
}


def claves_premios(modalidad: Modalidad) -> list[str]:
    claves = [ACIERTOS, SIN_GANADORES] if modalidad in CON_CATEGORIA_GANADORA else []
    claves += [f"{c}.{campo}" for c in modalidad.categorias for campo in CAMPOS_PREMIO]
    return claves


def rotulo_dato(clave: str, modalidad: Modalidad | None = None) -> str:
    """ "Primer Premio: Ganadores" (y, con la modalidad, "… de Revancha") o "Números"."""
    codigo, _, campo = clave.partition(".")
    if campo:
        texto = (
            f"{nombre_categoria(modalidad or Modalidad.PRIMER_SORTEO, codigo)}: {_CAMPOS[campo]}"
        )
    else:
        texto = _CAMPOS[codigo]
    return f"{texto} ({modalidad.nombre})" if modalidad is not None else texto
