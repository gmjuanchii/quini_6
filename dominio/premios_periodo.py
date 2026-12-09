"""Premios de un período (rediseño de Estadísticas, 08/12/2026).

Resumen descriptivo de los premios publicados de una modalidad en un período (sorteos, ganadores,
sorteos con el pozo mayor vacante, monto destinado, monto repartido entre ganadores y los premios
individuales más alto y más bajo) y la serie del monto destinado sorteo a sorteo.

Funciones puras sin Django: reciben los premios ya publicados y devuelven valores. Nada se guarda;
se calcula en cada consulta. Importes siempre ``Decimal``. Como el resto de las estadísticas, no
predice ni recomienda (RN-47).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from dominio.tipos import ORDEN_MODALIDADES, Modalidad, nombre_categoria

CERO = Decimal("0")


@dataclass(frozen=True)
class CategoriaSorteo:
    codigo: str
    ganadores: int | None = None
    importe_categoria: Decimal | None = None
    importe_individual: Decimal | None = None


@dataclass(frozen=True)
class PremiosSorteo:
    """Premios publicados de una modalidad en un sorteo."""

    concurso: int
    fecha: date
    modalidad: Modalidad
    categorias: tuple[CategoriaSorteo, ...]
    sin_ganadores: bool = False
    aciertos_ganadora: int | None = None

    @property
    def destinado(self) -> Decimal:
        """Suma del importe destinado de cada categoría (los no informados no suman)."""
        return sum((c.importe_categoria or CERO for c in self.categorias), CERO)

    @property
    def pozo_mayor_vacante(self) -> bool:
        """La primera categoría de la modalidad (la de más aciertos) quedó sin ganadores."""
        if self.sin_ganadores:
            return True
        mayor = self.modalidad.categorias[0]
        return any(c.codigo == mayor and c.ganadores == 0 for c in self.categorias)


@dataclass(frozen=True)
class PremioDestacado:
    importe: Decimal
    categoria: str  # nombre visible ("Segundo Premio", "SIEMPRE SALE (5 aciertos)")
    concurso: int
    fecha: date


@dataclass(frozen=True)
class SorteoVacante:
    concurso: int
    fecha: date
    vacante: bool


@dataclass(frozen=True)
class ResumenPremios:
    cantidad_sorteos: int
    primera_fecha: date
    ultima_fecha: date
    ganadores: int
    sorteos: tuple[SorteoVacante, ...]  # en orden de fecha
    destinado: Decimal
    repartido: Decimal
    maximo: PremioDestacado | None
    #: Premio individual promedio: lo repartido dividido por los ganadores con importe conocido.
    promedio: Decimal | None

    @property
    def sorteos_vacantes(self) -> int:
        return sum(1 for s in self.sorteos if s.vacante)


def _orden(s: PremiosSorteo) -> tuple[date, int]:
    return (s.fecha, s.concurso)


def resumir_premios(sorteos: Iterable[PremiosSorteo]) -> ResumenPremios | None:
    """Resumen de los premios de una modalidad; ``None`` si no hay sorteos con premios.

    - Ganadores: suma de los ganadores de todas las categorías.
    - Repartido: ganadores × importe individual de cada categoría con ganadores.
    - Premio más alto: importe individual de una categoría con ganadores (las vacantes no cuentan).
      En un empate gana el primer sorteo del período.
    - Premio promedio: repartido ÷ ganadores con importe individual conocido (dos decimales).
    """
    lista = sorted(sorteos, key=_orden)
    if not lista:
        return None
    ganadores = 0
    con_importe = 0
    repartido = CERO
    maximo: PremioDestacado | None = None
    for s in lista:
        for c in s.categorias:
            if not c.ganadores:
                continue
            ganadores += c.ganadores
            if c.importe_individual is None:
                continue
            repartido += c.importe_individual * c.ganadores
            con_importe += c.ganadores
            destacado = PremioDestacado(
                importe=c.importe_individual,
                categoria=nombre_categoria(s.modalidad, c.codigo, s.aciertos_ganadora),
                concurso=s.concurso,
                fecha=s.fecha,
            )
            if maximo is None or c.importe_individual > maximo.importe:
                maximo = destacado
    return ResumenPremios(
        cantidad_sorteos=len(lista),
        primera_fecha=lista[0].fecha,
        ultima_fecha=lista[-1].fecha,
        ganadores=ganadores,
        sorteos=tuple(SorteoVacante(s.concurso, s.fecha, s.pozo_mayor_vacante) for s in lista),
        destinado=sum((s.destinado for s in lista), CERO),
        repartido=repartido,
        maximo=maximo,
        promedio=(repartido / con_importe).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if con_importe
        else None,
    )


# --- Evolución del monto destinado -----------------------------------------------------------


@dataclass(frozen=True)
class PuntoDestinado:
    concurso: int
    fecha: date
    destinado: Decimal


@dataclass(frozen=True)
class SerieDestinado:
    modalidad: Modalidad
    puntos: tuple[PuntoDestinado, ...]  # en orden de fecha

    @property
    def inicio(self) -> Decimal:
        return self.puntos[0].destinado

    @property
    def fin(self) -> Decimal:
        return self.puntos[-1].destinado

    @property
    def variacion(self) -> Decimal | None:
        """Cambio porcentual del primer al último sorteo del período (dos decimales).

        ``None`` si el primero es cero (no hay base para comparar).
        """
        if self.inicio == 0:
            return None
        return ((self.fin - self.inicio) * 100 / self.inicio).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    @property
    def tendencia(self) -> str:
        """``sube``, ``baja`` o ``igual`` según el primer y el último sorteo del período (una
        variación que redondeada es 0,00 % vale ``igual``)."""
        if self.variacion == 0:
            return "igual"
        if self.fin > self.inicio:
            return "sube"
        if self.fin < self.inicio:
            return "baja"
        return "igual"


def series_destinado(sorteos: Iterable[PremiosSorteo]) -> tuple[SerieDestinado, ...]:
    """Una serie por modalidad con premios, en el orden de presentación de las modalidades."""
    por_modalidad: dict[Modalidad, list[PremiosSorteo]] = {}
    for s in sorteos:
        por_modalidad.setdefault(s.modalidad, []).append(s)
    return tuple(
        SerieDestinado(
            modalidad=m,
            puntos=tuple(
                PuntoDestinado(s.concurso, s.fecha, s.destinado)
                for s in sorted(por_modalidad[m], key=_orden)
            ),
        )
        for m in ORDEN_MODALIDADES
        if por_modalidad.get(m)
    )
