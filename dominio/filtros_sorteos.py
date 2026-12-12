"""[004] RN-21, FR-031, FR-032, R-21: filtros del listado "Administrar sorteos" (funciones puras).

Los filtros viajan en la dirección (``?anio=&numero_desde=&numero_hasta=&fecha_desde=&fecha_hasta=
&estado=&revision=&pagina=``). ``leer_filtros`` los valida y normaliza; con un solo filtro inválido
devuelve ``ErroresFiltros`` (errores como valores, con las claves del catálogo) y no se aplica
ninguno. Los filtros solo cambian lo que se muestra: no modifican datos.

D-24: sin ``estado`` en la dirección se aplica "No publicados" (``NO_PUBLICADO``); ``estado=todos``
muestra todos los sorteos (``TODOS``, que no cuenta como filtro aplicado).
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date

from dominio.extraccion.periodo import parsear_fecha
from dominio.revision_sorteo import SituacionRevision

CAMPOS = (
    "anio",
    "numero_desde",
    "numero_hasta",
    "fecha_desde",
    "fecha_hasta",
    "estado",
    "revision",
)

#: Completitud de [001] RN-19: valor en la dirección → código de ``resultados.consultas``.
ESTADOS = {"sin_resultados": "SIN_RESULTADOS", "incompleto": "INCOMPLETO", "completo": "COMPLETO"}

#: [004] D-24: el filtro "Estado" por defecto (sin ``estado`` en la dirección): algún bloque sin
#: publicar o con trabajo pendiente. ``TODOS`` (``estado=todos``) lo quita.
NO_PUBLICADO = "NO_PUBLICADO"
TODOS = "TODOS"
ESTADO_TODOS = "todos"

_ENTERO = re.compile(r"^\d{1,9}$")


@dataclass(frozen=True)
class FiltrosSorteos:
    """Filtros válidos y normalizados (data-model § 9). ``None`` = filtro no aplicado."""

    anio: int | None = None
    numero_desde: int | None = None
    numero_hasta: int | None = None
    fecha_desde: date | None = None
    fecha_hasta: date | None = None
    #: "SIN_RESULTADOS" · "INCOMPLETO" · "COMPLETO" · ``NO_PUBLICADO`` (por defecto) · ``TODOS``
    estado: str = NO_PUBLICADO
    revision: SituacionRevision | None = None

    @property
    def aplicados(self) -> int:
        return sum(1 for c in CAMPOS if getattr(self, c) not in (None, TODOS))

    @property
    def vacio(self) -> bool:
        return self.aplicados == 0

    def a_parametros(self) -> dict[str, str]:
        """``{campo: texto}`` de los filtros aplicados, para enlaces y campos ocultos."""
        parametros: dict[str, str] = {}
        for campo in CAMPOS:
            valor = getattr(self, campo)
            if valor is None:
                continue
            if isinstance(valor, date):
                parametros[campo] = valor.isoformat()
            elif isinstance(valor, SituacionRevision):
                parametros[campo] = valor.value
            elif campo == "estado":
                if valor == NO_PUBLICADO:
                    continue  # D-24: el valor por defecto no va en la dirección
                parametros[campo] = (
                    ESTADO_TODOS
                    if valor == TODOS
                    else next(k for k, v in ESTADOS.items() if v == valor)
                )
            else:
                parametros[campo] = str(valor)
        return parametros

    def resumen(self) -> list[tuple[str, dict]]:
        """Partes del resumen de AC-6.6 como ``(clave, valores)``; las fechas quedan como
        ``date`` para que quien lo muestra las formatee (dd/mm/aaaa)."""
        partes: list[tuple[str, dict]] = []
        if self.anio is not None:
            partes.append(("listado.resumen_anio", {"anio": self.anio}))
        if self.numero_desde is not None or self.numero_hasta is not None:
            partes.append(
                ("listado.resumen_numero", {"desde": self.numero_desde, "hasta": self.numero_hasta})
            )
        if self.fecha_desde is not None or self.fecha_hasta is not None:
            partes.append(
                ("listado.resumen_fecha", {"desde": self.fecha_desde, "hasta": self.fecha_hasta})
            )
        if self.estado != TODOS:
            partes.append(("listado.resumen_estado", {"estado": self.estado}))
        if self.revision is not None:
            partes.append(("listado.resumen_revision", {"revision": self.revision}))
        return partes


@dataclass(frozen=True)
class ErroresFiltros:
    """``por_campo``: campo → clave del catálogo; ``valores``: lo que escribió el usuario."""

    por_campo: dict[str, str]
    valores: dict[str, str] = field(default_factory=dict)


def _texto(parametros: Mapping[str, object], campo: str) -> str:
    valor = parametros.get(campo)
    if isinstance(valor, list | tuple):
        valor = valor[-1] if valor else ""
    return str(valor or "").strip()


def leer_filtros(
    parametros: Mapping[str, object], anios_disponibles: Iterable[int] = ()
) -> FiltrosSorteos | ErroresFiltros:
    """RN-21 y AC-6.8: valida cada filtro; desde > hasta es un error del campo "desde"."""
    textos = {c: _texto(parametros, c) for c in CAMPOS}
    errores: dict[str, str] = {}
    valores: dict[str, object] = {}

    if textos["anio"]:
        anios = {int(a) for a in anios_disponibles}
        if not _ENTERO.match(textos["anio"]) or int(textos["anio"]) not in anios:
            errores["anio"] = "listado.anio_invalido"
        else:
            valores["anio"] = int(textos["anio"])
    for campo in ("numero_desde", "numero_hasta"):
        if textos[campo]:
            if _ENTERO.match(textos[campo]) and int(textos[campo]) > 0:
                valores[campo] = int(textos[campo])
            else:
                errores[campo] = "listado.numero_invalido"
    for campo in ("fecha_desde", "fecha_hasta"):
        if textos[campo]:
            fecha = parsear_fecha(textos[campo])
            if fecha is None:
                errores[campo] = "listado.fecha_invalida"
            else:
                valores[campo] = fecha
    if textos["estado"]:
        if textos["estado"] == ESTADO_TODOS:
            valores["estado"] = TODOS
        elif textos["estado"] in ESTADOS:
            valores["estado"] = ESTADOS[textos["estado"]]
        else:
            errores["estado"] = "listado.opcion_invalida"
    if textos["revision"]:
        situacion = SituacionRevision.desde_valor(textos["revision"])
        if situacion is None:
            errores["revision"] = "listado.opcion_invalida"
        else:
            valores["revision"] = situacion

    desde, hasta = valores.get("numero_desde"), valores.get("numero_hasta")
    if desde is not None and hasta is not None and desde > hasta:
        errores["numero_desde"] = "listado.numero_rango"
    desde, hasta = valores.get("fecha_desde"), valores.get("fecha_hasta")
    if desde is not None and hasta is not None and desde > hasta:
        errores["fecha_desde"] = "listado.fecha_rango"

    if errores:
        return ErroresFiltros(errores, {c: t for c, t in textos.items() if t})
    return FiltrosSorteos(**valores)
