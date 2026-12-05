"""[004] FR-008, R-02, P-01, contracts/carga.md § 1: gramáticas de las versiones 1.0, 2.0 y 3.0
del CSV de [002] (T033).

Tablas declarativas por versión (columnas en orden, valores posibles, nombre de modalidad →
``Modalidad`` de [001]) y la función que lleva una fila de cualquier versión a
``FilaNormalizada``. Ninguna celda se evalúa: los valores se comparan con listas cerradas o se
convierten con ``int`` / ``Decimal`` sobre patrones estrictos ([004] R-03). Una versión nueva del
contrato exige agregar su gramática aquí.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from dominio.carga.tipos import (
    NO_CORRESPONDE,
    NO_DISPONIBLE,
    SIN_DETERMINAR,
    Dato,
    FilaNormalizada,
    Tramo,
    Valor,
    VersionContrato,
)
from dominio.extraccion.tipos import SIN_GANADORES
from dominio.mensajes import mensaje
from dominio.tipos import Modalidad

ZONA = ZoneInfo("America/Argentina/Buenos_Aires")

#: [002] csv.md, versión 3.0 (el contrato, escrito aquí para no seguir en silencio un cambio de
#: [002] que no suba la versión; tests/unit/carga/test_gramaticas.py lo compara con generar_csv).
COLUMNAS_3_0: tuple[str, ...] = (
    "version_contrato",
    "sorteo_numero",
    "sorteo_fecha",
    "sorteo_estado",
    "sorteo_combina_fuentes",
    "sorteo_sin_corroborar",
    "sorteo_motivos",
    "modalidad",
    "numero_1",
    "numero_2",
    "numero_3",
    "numero_4",
    "numero_5",
    "numero_6",
    "categoria",
    "aciertos",
    "ganadores",
    "estado_pozo",
    "pozo_destinado",
    "importe_individual",
    "datos_sin_corroborar",
    "procedencia",
    "discrepancias",
    "observaciones",
    "numeros_pozo_extra",
)
#: [004] R-02: la 2.0 tiene además las columnas 21 y 22 (se validan y se ignoran, D-22).
IGNORADAS = ("se_acumula_segun_fuente", "importe_trasladado")
COLUMNAS_2_0: tuple[str, ...] = (*COLUMNAS_3_0[:20], *IGNORADAS, *COLUMNAS_3_0[20:])
#: La 1.0 no tiene ``numeros_pozo_extra`` (columna 27 de la 2.0).
COLUMNAS_1_0: tuple[str, ...] = COLUMNAS_2_0[:-1]

#: Columnas de listas de texto: son las únicas que pueden estar vacías ([002] RN-36).
COLUMNAS_TEXTO = frozenset(
    {"sorteo_motivos", "datos_sin_corroborar", "procedencia", "discrepancias", "observaciones"}
)
COLUMNAS_NUMEROS = tuple(f"numero_{i}" for i in range(1, 7))

_MODALIDADES_2_0 = {
    "Tradicional": Modalidad.PRIMER_SORTEO,
    "La Segunda": Modalidad.LA_SEGUNDA,
    "Revancha": Modalidad.REVANCHA,
    "Siempre Sale": Modalidad.SIEMPRE_SALE,
    "Pozo Extra": Modalidad.PREMIO_EXTRA,
}
#: [004] R-02: la 1.0 usa los nombres de [001]. Son parte del contrato del archivo: no dependen de
#: ``Modalidad.nombre``, que es el nombre visible y puede cambiar.
_MODALIDADES_1_0 = {
    "Tradicional – Primer Sorteo": Modalidad.PRIMER_SORTEO,
    "Tradicional – La Segunda": Modalidad.LA_SEGUNDA,
    "Revancha": Modalidad.REVANCHA,
    "Siempre Sale": Modalidad.SIEMPRE_SALE,
    "Premio Extra": Modalidad.PREMIO_EXTRA,
}


@dataclass(frozen=True)
class Gramatica:
    version: VersionContrato
    columnas: tuple[str, ...]
    modalidades: dict[str, Modalidad]
    #: 1.0: el importe individual de una vacante es ``No corresponde`` (R-02).
    importe_no_corresponde: bool
    #: 2.0 y 3.0: tramos ``Calculado`` en ``procedencia``.
    admite_calculados: bool


GRAMATICAS: dict[VersionContrato, Gramatica] = {
    VersionContrato.V1_0: Gramatica(
        VersionContrato.V1_0, COLUMNAS_1_0, _MODALIDADES_1_0, True, False
    ),
    VersionContrato.V2_0: Gramatica(
        VersionContrato.V2_0, COLUMNAS_2_0, _MODALIDADES_2_0, False, True
    ),
    VersionContrato.V3_0: Gramatica(
        VersionContrato.V3_0, COLUMNAS_3_0, _MODALIDADES_2_0, False, True
    ),
}


def gramatica_por_encabezado(encabezado: list[str]) -> Gramatica | None:
    """[004] R-03 (6): la versión se identifica por el encabezado completo (nombres y orden)."""
    for gramatica in GRAMATICAS.values():
        if tuple(encabezado) == gramatica.columnas:
            return gramatica
    return None


# --- Valores posibles por columna (contracts/carga.md § 1, [002] csv.md) -------------------------

ESTADOS_SORTEO = ("Recuperado", "Recuperado parcialmente", "Con inconsistencias", "No recuperado")
SI_NO = {"Sí": True, "No": False}
ESTADOS_POZO = ("Con ganadores", "Vacante", "Pendiente", "Sin determinar", "No disponible")
CATEGORIAS = {
    "Primer Premio": "PRIMER",
    "Segundo Premio": "SEGUNDO",
    "Tercer Premio": "TERCER",
    "Premio Revancha": "UNICO",
    "Categoría ganadora": "GANADORA",
}
_CATEGORIA_N = re.compile(r"^Categoría de ([0-6]) aciertos$")
_ENTERO = re.compile(r"^\d+$")
_DOS_DIGITOS = re.compile(r"^\d{2}$")
_IMPORTE = re.compile(r"^\d+\.\d{2}$")
_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_LISTA_NUMEROS = re.compile(r"^\d{2}( \d{2})*$")
_ESTADOS = {
    "No disponible": NO_DISPONIBLE,
    "No corresponde": NO_CORRESPONDE,
    "Sin determinar": SIN_DETERMINAR,
}
#: [002] csv.md: nombres de dato de ``procedencia`` y ``discrepancias``.
DATOS_PROCEDENCIA = frozenset(
    {
        "sorteo_fecha",
        "numeros",
        "numeros_pozo_extra",
        "aciertos",
        "ganadores",
        "pozo_destinado",
        "importe_individual",
    }
)
PELIGROSOS = ("=", "+", "-", "@", "\t", "\r")
LARGO_VALOR_CITADO = 40


def recortar(valor: str) -> str:
    """[004] R-03: los textos de error citan el valor recortado a 40 caracteres."""
    return valor if len(valor) <= LARGO_VALOR_CITADO else valor[: LARGO_VALOR_CITADO - 1] + "…"


def nombre_categoria_archivo(codigo: str | None) -> str:
    if codigo is None:
        return "No disponible"
    if codigo.startswith("ACIERTOS_"):
        return f"Categoría de {codigo.removeprefix('ACIERTOS_')} aciertos"
    return next(n for n, c in CATEGORIAS.items() if c == codigo)


class _Invalido(Exception):
    """Uso interno: un valor fuera de los posibles (se convierte en ``ErrorFila``)."""

    def __init__(self, columna: str, valor: str, clave: str = "carga.fila_valor"):
        self.columna = columna
        self.valor = valor
        self.clave = clave


def _estado(texto: str, permitidos=(NO_DISPONIBLE, SIN_DETERMINAR)) -> Dato | None:
    estado = _ESTADOS.get(texto)
    return estado if estado in permitidos else None


def _entero(columna: str, texto: str, maximo: int | None = None) -> Dato:
    if _ENTERO.match(texto):
        valor = int(texto)
        if maximo is None or valor <= maximo:
            return Valor(valor)
    estado = _estado(texto)
    if estado is None:
        raise _Invalido(columna, texto)
    return estado


def _importe(columna: str, texto: str, no_corresponde: bool = False) -> Dato:
    if _IMPORTE.match(texto):
        return Valor(Decimal(texto))
    permitidos = (NO_DISPONIBLE, SIN_DETERMINAR, NO_CORRESPONDE) if no_corresponde else None
    estado = _estado(texto, permitidos) if permitidos else _estado(texto)
    if estado is None:
        raise _Invalido(columna, texto)
    return estado


def _fecha(texto: str) -> Dato:
    if _FECHA.match(texto):
        try:
            return Valor(date.fromisoformat(texto))
        except ValueError:
            pass
    estado = _estado(texto)
    if estado is None:
        raise _Invalido("sorteo_fecha", texto)
    return estado


def _si_no(columna: str, texto: str) -> bool:
    if texto not in SI_NO:
        raise _Invalido(columna, texto)
    return SI_NO[texto]


def _lista(texto: str, separador: str = " | ") -> tuple[str, ...]:
    return tuple(p for p in texto.split(separador) if p) if texto else ()


def _numeros(celdas: dict[str, str], modalidad: Modalidad | None) -> Dato:
    """Los seis números (RN-03). Pozo Extra: ``No corresponde`` es lo esperado (o un estado)."""
    textos = [celdas[c] for c in COLUMNAS_NUMEROS]
    if modalidad is Modalidad.PREMIO_EXTRA:
        for columna, texto in zip(COLUMNAS_NUMEROS, textos, strict=True):
            if _estado(texto, (NO_CORRESPONDE, NO_DISPONIBLE, SIN_DETERMINAR)) is None:
                raise _Invalido(columna, texto)
        estados = {_ESTADOS[t] for t in textos}
        return estados.pop() if len(estados) == 1 else NO_DISPONIBLE
    valores: list[int] = []
    estados: set = set()
    for columna, texto in zip(COLUMNAS_NUMEROS, textos, strict=True):
        if _DOS_DIGITOS.match(texto) and int(texto) <= 45:
            valores.append(int(texto))
            continue
        estado = _estado(texto)
        if estado is None:
            raise _Invalido(columna, texto, "carga.fila_numero")
        estados.add(estado)
    if SIN_DETERMINAR in estados:
        return SIN_DETERMINAR
    if estados:
        return NO_DISPONIBLE
    return Valor(tuple(valores))


def _numeros_pozo_extra(texto: str, modalidad: Modalidad | None) -> Dato:
    if _LISTA_NUMEROS.match(texto):
        if modalidad is not Modalidad.PREMIO_EXTRA:
            raise _Invalido("numeros_pozo_extra", texto)
        valores = [int(n) for n in texto.split(" ")]
        if any(n > 45 for n in valores):
            raise _Invalido("numeros_pozo_extra", texto)
        return Valor(frozenset(valores))
    estado = _estado(texto, (NO_CORRESPONDE, NO_DISPONIBLE, SIN_DETERMINAR))
    if estado is None or (estado is NO_CORRESPONDE and modalidad is Modalidad.PREMIO_EXTRA):
        raise _Invalido("numeros_pozo_extra", texto)
    return estado


def _categoria(texto: str, modalidad: Modalidad | None) -> str | None:
    if texto == "No disponible":
        return None
    if texto in CATEGORIAS:
        return CATEGORIAS[texto]
    coincidencia = _CATEGORIA_N.match(texto)
    if coincidencia:
        return f"ACIERTOS_{coincidencia.group(1)}"
    raise _Invalido("categoria", texto)


def _aciertos(texto: str, modalidad: Modalidad | None) -> Dato:
    if texto == SIN_GANADORES:
        if modalidad is not Modalidad.PREMIO_EXTRA:
            raise _Invalido("aciertos", texto)
        return Valor(SIN_GANADORES)
    return _entero("aciertos", texto, maximo=6)


# --- Procedencia y discrepancias (contracts/carga.md § 1.3) ---------------------------------

_FUENTE = re.compile(
    r"^(?P<fuente>\S+) (?P<direccion>\S*) "
    r"(?P<momento>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}|No disponible)$"
)


def _momento(texto: str) -> datetime | None:
    if texto == "No disponible":
        return None
    return datetime.strptime(texto, "%Y-%m-%d %H:%M:%S").replace(tzinfo=ZONA)


def analizar_procedencia(
    texto: str,
) -> tuple[dict[str, tuple[Tramo, ...]], dict[str, str], tuple[str, ...]]:
    """Tramos por dato, texto original por dato y tramos no reconocidos (se advierten, no
    invalidan la fila ni aportan fuente, RN-09)."""
    tramos: dict[str, tuple[Tramo, ...]] = {}
    textos: dict[str, str] = {}
    no_reconocidos: list[str] = []
    for parte in _lista(texto):
        dato, separador, resto = parte.partition(": ")
        if not separador or dato not in DATOS_PROCEDENCIA:
            no_reconocidos.append(parte)
            continue
        if resto.startswith("Calculado: ") and len(resto) > len("Calculado: "):
            tramos[dato] = (Tramo(fuente=None, calculo=resto.removeprefix("Calculado: ")),)
            textos[dato] = parte
            continue
        fuentes = []
        for item in resto.split("; "):
            coincidencia = _FUENTE.match(item)
            if not coincidencia:
                fuentes = None
                break
            try:
                momento = _momento(coincidencia["momento"])
            except ValueError:
                fuentes = None
                break
            fuentes.append(Tramo(coincidencia["fuente"], coincidencia["direccion"], momento))
        if not fuentes:
            no_reconocidos.append(parte)
            continue
        tramos[dato] = tuple(fuentes)
        textos[dato] = parte
    return tramos, textos, tuple(no_reconocidos)


def analizar_discrepancias(texto: str) -> dict[str, str]:
    """``<dato>: <tipo> — <valor> (<fuente>); …`` por dato, conservado como texto (RN-10)."""
    resultado: dict[str, str] = {}
    for parte in _lista(texto):
        dato, separador, _resto = parte.partition(": ")
        clave = dato if separador else ""
        resultado[clave] = f"{resultado[clave]} | {parte}" if clave in resultado else parte
    return resultado


# --- Normalización de una fila --------------------------------------------------------------


def _valor_de_version(gramatica: Gramatica, celdas: dict[str, str]) -> None:
    for columna in IGNORADAS:
        if columna not in celdas:
            continue
        permitidos = ("Sí", "No", "No disponible", "Sin determinar")
        if columna == "importe_trasladado":
            permitidos = ("No disponible", "Sin determinar")
        if celdas[columna] not in permitidos:  # P-01: se validan y se ignoran
            raise _Invalido(columna, celdas[columna])


def normalizar(
    gramatica: Gramatica, fila: int, celdas: dict[str, str]
) -> FilaNormalizada | tuple[str, str, str]:
    """Una fila con sus celdas ya sin el apóstrofo de protección. Devuelve la fila normalizada o
    ``(clave_del_catálogo, columna, valor)`` del primer valor fuera de los posibles (RN-14)."""
    try:
        return _normalizar(gramatica, fila, celdas)
    except _Invalido as error:
        return error.clave, error.columna, error.valor


def _normalizar(gramatica: Gramatica, fila: int, celdas: dict[str, str]) -> FilaNormalizada:
    texto_numero = celdas["sorteo_numero"]
    if not _ENTERO.match(texto_numero) or int(texto_numero) < 1:
        raise _Invalido("sorteo_numero", texto_numero)
    fecha = _fecha(celdas["sorteo_fecha"])
    if celdas["sorteo_estado"] not in ESTADOS_SORTEO:
        raise _Invalido("sorteo_estado", celdas["sorteo_estado"])
    combina = _si_no("sorteo_combina_fuentes", celdas["sorteo_combina_fuentes"])
    sin_corroborar = _si_no("sorteo_sin_corroborar", celdas["sorteo_sin_corroborar"])
    texto_modalidad = celdas["modalidad"]
    if texto_modalidad == "No disponible":
        modalidad = None
    elif texto_modalidad in gramatica.modalidades:
        modalidad = gramatica.modalidades[texto_modalidad]
    else:
        raise _Invalido("modalidad", texto_modalidad)
    numeros = _numeros(celdas, modalidad)
    categoria = _categoria(celdas["categoria"], modalidad)
    aciertos = _aciertos(celdas["aciertos"], modalidad)
    ganadores = _entero("ganadores", celdas["ganadores"])
    if celdas["estado_pozo"] not in ESTADOS_POZO:
        raise _Invalido("estado_pozo", celdas["estado_pozo"])
    pozo = _importe("pozo_destinado", celdas["pozo_destinado"])
    individual = _importe(
        "importe_individual", celdas["importe_individual"], gramatica.importe_no_corresponde
    )
    _valor_de_version(gramatica, celdas)
    if "numeros_pozo_extra" in celdas:
        pozo_extra = _numeros_pozo_extra(celdas["numeros_pozo_extra"], modalidad)
    else:
        pozo_extra = NO_DISPONIBLE if modalidad is Modalidad.PREMIO_EXTRA else NO_CORRESPONDE
    procedencia, procedencia_texto, no_reconocida = analizar_procedencia(celdas["procedencia"])
    return FilaNormalizada(
        fila=fila,
        version=gramatica.version,
        sorteo_numero=int(texto_numero),
        sorteo_fecha=fecha,
        sorteo_estado=celdas["sorteo_estado"],
        combina_fuentes=combina,
        sin_corroborar=sin_corroborar,
        motivos=_lista(celdas["sorteo_motivos"]),
        modalidad=modalidad,
        numeros=numeros,
        categoria=categoria,
        aciertos=aciertos,
        ganadores=ganadores,
        estado_pozo=celdas["estado_pozo"],
        pozo_destinado=pozo,
        importe_individual=individual,
        datos_sin_corroborar=frozenset(_lista(celdas["datos_sin_corroborar"], "; ")),
        procedencia=procedencia,
        procedencia_texto=procedencia_texto,
        procedencia_no_reconocida=no_reconocida,
        discrepancias=analizar_discrepancias(celdas["discrepancias"]),
        observaciones=_lista(celdas["observaciones"]),
        numeros_pozo_extra=pozo_extra,
    )


def texto_error(clave: str, fila: int, columna: str, valor: str) -> str:
    return mensaje(clave, fila=fila, columna=columna, valor=recortar(valor))
