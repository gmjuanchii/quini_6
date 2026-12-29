"""Reglas de registro y gestión de jugadas (RN-04 a RN-10). Las validaciones de números e
modalidades viven en ``dominio/``; aquí solo se aplican sobre la base de datos."""

from __future__ import annotations

from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from dominio.mensajes import MENSAJES
from dominio.numeros import misma_combinacion
from jugadas.models import Jugada
from quini6 import fechas
from resultados import consultas
from resultados.models import Concurso, EstadoVersion

NO_DISPONIBLE = MENSAJES["jugada.concurso_no_disponible"]
CERRADO = MENSAJES["jugada.concurso_cerrado"]
PASADO = MENSAJES["jugada.concurso_pasado"]
FIJA = MENSAJES["jugada.fija"]


@dataclass(frozen=True)
class ErrorJugada:
    codigo: str  # NO_DISPONIBLE, CERRADO, PASADO, REQUIERE_CONFIRMACION, FIJA

    @property
    def mensaje(self) -> str:
        return {
            "NO_DISPONIBLE": NO_DISPONIBLE,
            "CERRADO": CERRADO,
            "PASADO": PASADO,
            "FIJA": FIJA,
            "REQUIERE_CONFIRMACION": MENSAJES["jugada.duplicada"],
        }[self.codigo]


def concursos_disponibles():
    """Concursos que admiten jugadas (RN-07): de hoy en adelante, sin extracciones publicadas."""
    cerrados = Concurso.objects.filter(
        modalidades__versiones_numeros__estado__in=[
            EstadoVersion.PUBLICADA,
            EstadoVersion.REEMPLAZADA,
        ]
    ).values("pk")
    return (
        Concurso.objects.filter(fecha_sorteo__gte=fechas.hoy_buenos_aires())
        .exclude(pk__in=cerrados)
        .order_by("fecha_sorteo", "numero")
        .prefetch_related("modalidades")
    )


def _verificar(concurso: Concurso | None, actual: Concurso | None) -> Concurso | ErrorJugada:
    """RN-07. ``actual`` es el concurso de la jugada que se edita: se conserva aunque su fecha ya
    haya pasado, mientras no tenga números publicados (RN-08)."""
    if concurso is None:
        return ErrorJugada("NO_DISPONIBLE")
    if not consultas.admite_jugadas(concurso):
        return ErrorJugada("CERRADO")
    es_actual = actual is not None and actual.pk == concurso.pk
    if not es_actual and not consultas.admite_jugadas_nuevas(concurso):
        return ErrorJugada("PASADO")
    return concurso


def resolver_concurso(numero, actual: Concurso | None = None) -> Concurso | ErrorJugada:
    try:
        numero = int(str(numero).strip())
    except (TypeError, ValueError):
        return ErrorJugada("NO_DISPONIBLE")
    return _verificar(consultas.cargar_concurso(numero), actual)


def hay_duplicado(usuario, concurso: Concurso, numeros, excluir_id=None) -> bool:
    """RN-06: otra jugada propia del mismo concurso con los mismos seis números."""
    otras = Jugada.objects.filter(usuario=usuario, concurso=concurso)
    if excluir_id is not None:
        otras = otras.exclude(pk=excluir_id)
    return any(misma_combinacion(j.numeros, numeros) for j in otras)


def es_modificable(jugada: Jugada) -> bool:
    """RN-08: el mismo corte que RN-07."""
    return consultas.admite_jugadas(jugada.concurso)


def _concurso_abierto(concurso: Concurso, actual: Concurso | None = None) -> Concurso | ErrorJugada:
    """Vuelve a verificar RN-07 con datos frescos y la fila del concurso bloqueada."""
    Concurso.objects.select_for_update().filter(pk=concurso.pk).exists()
    return _verificar(consultas.cargar_concurso(concurso.numero), actual)


def registrar_jugada(
    usuario, concurso: Concurso, numeros, modalidades, confirmar_duplicado: bool
) -> Jugada | ErrorJugada:
    with transaction.atomic():
        abierto = _concurso_abierto(concurso)
        if isinstance(abierto, ErrorJugada):
            return abierto
        if not confirmar_duplicado and hay_duplicado(usuario, abierto, numeros):
            return ErrorJugada("REQUIERE_CONFIRMACION")
        jugada = Jugada(usuario=usuario, concurso=abierto)
        jugada.asignar_modalidades(modalidades)
        jugada.asignar_numeros(numeros)
        jugada.save()
    return jugada


def editar_jugada(
    jugada: Jugada, concurso: Concurso, numeros, modalidades, confirmar_duplicado: bool
) -> Jugada | ErrorJugada:
    with transaction.atomic():
        jugada = Jugada.objects.select_for_update().select_related("concurso").get(pk=jugada.pk)
        if isinstance(_concurso_abierto(jugada.concurso, actual=jugada.concurso), ErrorJugada):
            return ErrorJugada("FIJA")
        abierto = _concurso_abierto(concurso, actual=jugada.concurso)
        if isinstance(abierto, ErrorJugada):
            return abierto
        if not confirmar_duplicado and hay_duplicado(
            jugada.usuario, abierto, numeros, excluir_id=jugada.pk
        ):
            return ErrorJugada("REQUIERE_CONFIRMACION")
        jugada.concurso = abierto
        jugada.asignar_numeros(numeros)
        jugada.asignar_modalidades(modalidades)
        jugada.modificada_en = timezone.now()
        jugada.save()
    return jugada


def eliminar_jugada(jugada: Jugada) -> ErrorJugada | None:
    with transaction.atomic():
        jugada = Jugada.objects.select_for_update().select_related("concurso").get(pk=jugada.pk)
        if isinstance(_concurso_abierto(jugada.concurso, actual=jugada.concurso), ErrorJugada):
            return ErrorJugada("FIJA")
        jugada.delete()
    return None


def eliminar_jugadas_de_concurso(concurso) -> int:
    """[004] RN-24, RN-26 a, D-05, R-25: elimina las jugadas de **todos** los usuarios de un
    sorteo, sin la regla de [001] RN-08 y sin aviso (excepción de la Constitución v1.3.0,
    Principios III y IV). Solo la llama ``resultados.servicios.eliminar_concurso`` (prueba
    estructural); devuelve la cantidad, nunca de qué cuentas."""
    cantidad, _ = Jugada.objects.filter(concurso=concurso).delete()
    return cantidad
