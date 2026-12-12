"""Tablas ordenables y paginadas ([003] AC-7.5, AC-9.1, AC-9.2, RN-07).

Los encabezados ordenables y la paginación son **enlaces** con parámetros en la dirección: sin
scripts funcionan igual (NFR-007) y el servidor decide el orden en cada pedido. Solo presentación:
ninguna función de este módulo cambia los datos ni las reglas de negocio (NFR-009).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from urllib.parse import urlencode

from django.core.paginator import Paginator

from dominio.mensajes import mensaje


def _pares(parametros) -> list[tuple[str, str]]:
    if hasattr(parametros, "lists"):  # QueryDict: conserva los valores repetidos
        return [(k, v) for k, valores in parametros.lists() for v in valores]
    return [(k, str(v)) for k, v in dict(parametros).items()]


def con_parametros(parametros, **cambios) -> str:
    """``?a=1&b=2`` con ``cambios`` aplicados; un cambio ``None`` o ``""`` quita el parámetro.

    Nunca conserva la marca ``_interfaz`` de los formularios POST ([003] R-20): los enlaces son GET.
    """
    pares = [
        (k, v) for k, v in _pares(parametros) if k not in cambios and k != "_interfaz" and v != ""
    ]
    pares += [(k, str(v)) for k, v in cambios.items() if v not in (None, "")]
    return "?" + urlencode(pares) if pares else "?"


def orden_valido(valor: str | None, columnas: Iterable[str], por_defecto: str) -> str:
    """``valor`` si es ``col`` o ``-col`` de una columna conocida; si no, ``por_defecto``."""
    valor = (valor or "").strip()
    return valor if valor.lstrip("-") in set(columnas) and valor.count("-") <= 1 else por_defecto


@dataclass(frozen=True)
class Encabezado:
    texto: str
    columna: str
    href: str | None = None
    sentido: str | None = None  # "ascending" | "descending" | None (no ordenada)
    alineacion: str = ""  # "derecha" para cifras

    @property
    def ordenable(self) -> bool:
        return self.href is not None


def encabezados(
    parametros,
    columnas: list[tuple[str, str] | tuple[str, str, str]],
    orden: str,
    ordenables: Iterable[str] | None = None,
) -> list[Encabezado]:
    """Encabezados de una tabla. ``columnas``: ``(columna, texto[, alineacion])``.

    La columna ordenada ofrece el sentido contrario; las demás empiezan en ascendente. Cambiar el
    orden vuelve a la primera página (``pagina`` se quita) y conserva los demás parámetros.
    """
    actual, descendente = orden.lstrip("-"), orden.startswith("-")
    permitidas = set(ordenables) if ordenables is not None else {c[0] for c in columnas}
    resultado = []
    for columna, texto, *resto in columnas:
        alineacion = resto[0] if resto else ""
        if columna not in permitidas:
            resultado.append(Encabezado(texto, columna, alineacion=alineacion))
            continue
        if columna == actual:
            sentido = "descending" if descendente else "ascending"
            siguiente = columna if descendente else f"-{columna}"
        else:
            sentido, siguiente = None, columna
        href = con_parametros(parametros, orden=siguiente, pagina=None)
        resultado.append(Encabezado(texto, columna, href, sentido, alineacion))
    return resultado


@dataclass(frozen=True)
class Pagina:
    """``data-model.md`` § 5: ``Pagina<T>`` (elementos, pagina, paginas, total, orden, filtro)."""

    elementos: list
    pagina: int
    paginas: int
    total: int
    orden: str = ""
    filtro: object = None
    tiene_anterior: bool = False
    tiene_siguiente: bool = False
    desde: int = 0  # [005] posición del primer elemento de la página (0 sin elementos)
    hasta: int = 0  # [005] posición del último


TAMANO_PAGINA = 20  # RN-07


def paginar(elementos, numero, orden: str = "", filtro=None, tamano: int = TAMANO_PAGINA) -> Pagina:
    """Página ``numero`` (1 si no es un entero; fuera de rango → la última con datos, AC-9.2)."""
    paginador = Paginator(elementos, tamano)
    try:
        pedido = int(numero)
    except (TypeError, ValueError):
        pedido = 1
    pagina = paginador.get_page(max(pedido, 1))
    return Pagina(
        elementos=list(pagina.object_list),
        pagina=pagina.number,
        paginas=paginador.num_pages,
        total=paginador.count,
        orden=orden,
        filtro=filtro,
        tiene_anterior=pagina.has_previous(),
        tiene_siguiente=pagina.has_next(),
        desde=pagina.start_index(),
        hasta=pagina.end_index() if paginador.count else 0,
    )


def parametros_de(valores: Mapping[str, object]) -> dict[str, str]:
    """Diccionario de parámetros sin los vacíos (para armar los enlaces de una consulta válida)."""
    return {k: str(v) for k, v in valores.items() if v not in (None, "")}


@dataclass(frozen=True)
class FiltroAplicado:
    """[005] RN-04, R-05, data-model.md § 3: un filtro aplicado que se quita con un enlace."""

    campo: str
    texto: str  # "‹Rótulo›: ‹valor visible›"
    quitar: str  # consulta sin ese filtro ni ``pagina``; "" si no queda ningún parámetro


def filtros_aplicados(
    parametros,
    rotulos: Mapping[str, str],
    valores_texto: Mapping[str, str],
    al_quitar: Mapping[str, str] | None = None,
) -> list[FiltroAplicado]:
    """Un ``FiltroAplicado`` por filtro **válido** con valor, en el orden de ``rotulos`` (el del
    formulario). ``valores_texto`` trae el valor visible (formato es-AR) solo de los filtros
    válidos: un filtro inválido no aparece (su error se ve junto al campo, [004] AC-6.8).
    ``al_quitar``: el valor que toma un campo al quitarlo, si no es quitarlo de la dirección (el
    de un filtro con valor por defecto, [004] D-24)."""
    resultado = []
    for campo, rotulo in rotulos.items():
        valor = valores_texto.get(campo)
        if valor in (None, ""):
            continue
        quitar = con_parametros(parametros, **{campo: (al_quitar or {}).get(campo), "pagina": None})
        resultado.append(
            FiltroAplicado(
                campo=campo,
                texto=mensaje("filtro.aplicado", rotulo=rotulo, valor=valor),
                quitar="" if quitar == "?" else quitar,
            )
        )
    return resultado
