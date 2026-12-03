"""[005] HU-05, AC-5.5, FR-015, R-04: resumen de una línea de los bloques de un sorteo.

Función pura sin Django (data-model.md § 1): la usan la vista de "Administrar sorteos" y la API
(``SorteoListadoDTO.resumen_modalidades``), así las dos interfaces muestran el mismo texto. Se
calcula en cada consulta; nada se guarda.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from dominio.mensajes import mensaje, mensaje_cantidad
from dominio.tipos import EstadoBloque

Tono = Literal["neutral", "warning"]


@dataclass(frozen=True)
class ResumenModalidades:
    total: int
    publicados: int
    sin_cargar: int
    en_borrador: int
    observados: int
    con_correccion: int

    @property
    def tono(self) -> Tono:
        """RN-05: ``warning`` si algo espera una acción (borrador, observado o corrección)."""
        pendientes = self.en_borrador + self.observados + self.con_correccion
        return "warning" if pendientes else "neutral"


def resumir(bloques: Iterable[tuple[EstadoBloque, bool]]) -> ResumenModalidades:
    """Cuenta los bloques ``(estado, corrección en preparación)`` de un sorteo."""
    lista = list(bloques)
    return ResumenModalidades(
        total=len(lista),
        publicados=sum(1 for e, _ in lista if e.publicado),
        sin_cargar=sum(1 for e, _ in lista if e is EstadoBloque.SIN_CARGAR),
        en_borrador=sum(1 for e, _ in lista if e is EstadoBloque.BORRADOR),
        observados=sum(1 for e, _ in lista if e is EstadoBloque.OBSERVADO),
        con_correccion=sum(1 for e, c in lista if e.publicado and c),
    )


def texto_resumen(resumen: ResumenModalidades) -> str:
    """ "‹p› de ‹t› bloques publicados" y las cantidades distintas de cero en orden fijo."""
    if resumen.total == 0:
        return mensaje("resumen.sin_modalidades")
    partes = [mensaje("resumen.bloques_publicados", n=resumen.publicados, m=resumen.total)]
    for clave, cantidad in (
        ("resumen.sin_cargar", resumen.sin_cargar),
        ("resumen.en_borrador", resumen.en_borrador),
        ("resumen.observados", resumen.observados),
        ("resumen.con_correccion", resumen.con_correccion),
    ):
        if cantidad:
            partes.append(mensaje_cantidad(clave, cantidad))
    return " · ".join(partes)
