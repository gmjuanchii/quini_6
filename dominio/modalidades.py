"""Modalidades elegidas en una jugada ([001] RN-05, enmienda del 22/12/2026). Funciones puras."""

from __future__ import annotations

from collections.abc import Collection

from dominio.tipos import MODALIDADES_PREMIO_EXTRA, ORDEN_MODALIDADES, Modalidad


def error_modalidades(
    elegidas: Collection[Modalidad], aplicables: Collection[Modalidad] | None
) -> tuple[str, dict[str, str]] | None:
    """Clave del catálogo y sus variables, o ``None`` si la elección es válida.

    ``aplicables`` son las del concurso (RN-13); ``None`` si todavía no hay un concurso válido.
    """
    if not elegidas:
        return "jugada.falta_modalidad", {}
    if aplicables is not None:
        for modalidad in ORDEN_MODALIDADES:
            if modalidad in elegidas and modalidad not in aplicables:
                return "jugada.modalidad_no_aplicable", {"modalidad": modalidad.nombre}
    if Modalidad.PREMIO_EXTRA in elegidas and not set(MODALIDADES_PREMIO_EXTRA) <= set(elegidas):
        return "admin.premio_extra_requiere", {}
    return None
