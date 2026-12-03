"""[004] RN-22, R-23: situación de revisión de un sorteo (funciones puras, sin Django).

Una sola evaluación por bloque para la columna "Revisión" del listado, la confirmación de la
publicación en lote y la publicación individual (SC-013): ``evaluar_bloque`` clasifica lo que
devuelve ``resultados.servicios.revisar_para_publicar`` (los controles de ``dominio.consistencia``)
y ``situacion`` resume los bloques pendientes de un sorteo con la prioridad de RN-22. Nada de esto
se guarda: se calcula en cada consulta.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum

from dominio.consistencia import Observacion

#: Códigos de ``Observacion`` que llevan a "Requiere publicación individual" (RN-11, RN-23 a).
CODIGOS_PUBLICACION_INDIVIDUAL = frozenset({"PERDIDA_DATO"})


class SituacionRevision(Enum):
    """RN-22, en orden de prioridad (la primera que aplica gana)."""

    CON_ERRORES = "con_errores"
    PUBLICACION_INDIVIDUAL = "individual"
    CON_ADVERTENCIAS = "con_advertencias"
    LISTO = "listo"
    SIN_PENDIENTES = "sin_pendientes"

    @property
    def clave(self) -> str:
        """Clave del catálogo (contracts/mensajes.md § 7)."""
        return f"revision.{self.value}"

    @property
    def prioridad(self) -> int:
        return list(SituacionRevision).index(self)

    @classmethod
    def desde_valor(cls, valor: str) -> SituacionRevision | None:
        for situacion in cls:
            if situacion.value == valor:
                return situacion
        return None


@dataclass(frozen=True)
class EvaluacionBloque:
    """Resultado de evaluar un bloque pendiente (data-model § 9)."""

    situacion: SituacionRevision
    bloqueantes: tuple[Observacion, ...] = ()
    advertencias: tuple[Observacion, ...] = ()
    sin_corroborar: bool = False

    @property
    def listo_para_avanzar(self) -> bool:
        """[005] AC-6.2: el bloque se puede publicar ahora (también con advertencias, que se
        confirman al publicar); no con errores bloqueantes ni en Observado."""
        return self.situacion is not SituacionRevision.CON_ERRORES

    @property
    def advertencias_a_confirmar(self) -> tuple[Observacion, ...]:
        """Las advertencias que no dejan el bloque fuera del lote (sin la pérdida de dato)."""
        return tuple(a for a in self.advertencias if a.codigo not in CODIGOS_PUBLICACION_INDIVIDUAL)


@dataclass(frozen=True)
class RevisionSorteo:
    """Situación de un sorteo y la cantidad de bloques en esa situación (AC-7.2)."""

    situacion: SituacionRevision
    bloques_afectados: int = 0
    evaluaciones: tuple[EvaluacionBloque, ...] = ()


SIN_PENDIENTES = RevisionSorteo(SituacionRevision.SIN_PENDIENTES)


def evaluar_bloque(
    estado: str,
    bloqueantes: Iterable[Observacion],
    advertencias: Iterable[Observacion],
    sin_corroborar: bool = False,
) -> EvaluacionBloque:
    """RN-22 y R-23 para un bloque pendiente (versión en Borrador u Observado).

    ``estado`` es el de la versión (``BORRADOR``, ``OBSERVADO``…). ``bloqueantes`` ya incluye
    ``OBSERVADO`` y ``NO_BORRADOR`` cuando corresponde (``revisar_para_publicar``); el estado se
    vuelve a mirar por si la llamada no los agregó.
    """
    bloqueantes = tuple(bloqueantes)
    advertencias = tuple(advertencias)
    if bloqueantes or estado != "BORRADOR":
        situacion = SituacionRevision.CON_ERRORES
    elif any(a.codigo in CODIGOS_PUBLICACION_INDIVIDUAL for a in advertencias):
        situacion = SituacionRevision.PUBLICACION_INDIVIDUAL
    elif advertencias or sin_corroborar:
        situacion = SituacionRevision.CON_ADVERTENCIAS
    else:
        situacion = SituacionRevision.LISTO
    return EvaluacionBloque(situacion, bloqueantes, advertencias, sin_corroborar)


def situacion(evaluaciones: Iterable[EvaluacionBloque]) -> RevisionSorteo:
    """RN-22: la situación de mayor prioridad entre los bloques pendientes del sorteo, con la
    cantidad de bloques en esa situación. Sin bloques pendientes, "Sin pendientes"."""
    evaluaciones = tuple(evaluaciones)
    if not evaluaciones:
        return SIN_PENDIENTES
    ganadora = min((e.situacion for e in evaluaciones), key=lambda s: s.prioridad)
    afectados = sum(1 for e in evaluaciones if e.situacion is ganadora)
    return RevisionSorteo(ganadora, afectados, evaluaciones)
