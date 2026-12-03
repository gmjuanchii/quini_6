"""[004] HU-03, FR-001, AC-3.1: pantalla de entrada de Administración (T079).

Dos opciones de igual apariencia: "Administrar sorteos" y "Administrar permisos". Nivel Admin en
cada pedido (``administrador_requerido`` con ``no-store``).

[005] HU-11, FR-027, T152 (data-model.md § 2, ui/patrones.md § 5.4): cada opción lleva su dato de
estado, calculado en cada consulta con la misma evaluación que el filtro "Revisión" (R-09). Si no
se puede calcular, la opción se muestra sin él y el error queda registrado.
"""

import logging
from dataclasses import dataclass, field

from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from cuentas.decoradores import administrador_requerido
from dominio.mensajes import MENSAJES, mensaje, mensaje_cantidad

registro = logging.getLogger(__name__)

#: [004] contracts/api.md § 2 "Entrada": las mismas opciones que ``GET /api/v1/admin/inicio/``.
OPCIONES = (
    ("sorteos", "adm.opcion_sorteos", "adm.opcion_sorteos_ayuda", "/administracion/concursos/"),
    ("permisos", "adm.opcion_permisos", "adm.opcion_permisos_ayuda", "/administracion/permisos/"),
)
LISTADO = "/administracion/concursos/"


@dataclass(frozen=True)
class ParteDato:
    """Una cantidad del dato de estado ("3 listos para publicar"); enlace solo si lleva a algo."""

    cantidad: int
    texto: str
    href: str | None = None
    nombre_accesible: str | None = None


@dataclass(frozen=True)
class DatoEstado:
    partes: list[ParteDato] = field(default_factory=list)
    sin_pendientes: bool = False

    @property
    def texto_sin_pendientes(self) -> str | None:
        return MENSAJES["adm.estado_sin_pendientes"] if self.sin_pendientes else None


def _parte_sorteos(cantidad: int, clave: str, revision: str) -> ParteDato:
    if cantidad <= 0:
        return ParteDato(cantidad, mensaje_cantidad(f"adm.estado_{clave}", cantidad, n=cantidad))
    return ParteDato(
        cantidad,
        mensaje_cantidad(f"adm.estado_{clave}", cantidad, n=cantidad),
        f"{LISTADO}?revision={revision}",
        mensaje_cantidad(f"adm.estado_ver_{clave}", cantidad, n=cantidad),
    )


def dato_sorteos(listos: int, con_errores: int) -> DatoEstado:
    """[005] AC-11.1, AC-11.4, AC-11.5 (función pura): "3 listos para publicar · 2 con errores
    bloqueantes", cada cantidad mayor que cero con su enlace al listado filtrado; sin ninguna de
    las dos, "Sin pendientes" sin enlace."""
    if listos == 0 and con_errores == 0:
        return DatoEstado(sin_pendientes=True)
    return DatoEstado(
        [
            _parte_sorteos(listos, "listos", "listo"),
            _parte_sorteos(con_errores, "errores", "con_errores"),
        ]
    )


def dato_permisos(administradores: int) -> DatoEstado:
    """[005] AC-11.1 (función pura): "2 cuentas administradoras", sin enlace."""
    texto = mensaje_cantidad("adm.estado_admins", administradores, n=administradores)
    return DatoEstado([ParteDato(administradores, texto)])


def _dato_de(clave: str) -> DatoEstado | None:
    from cuentas.consultas import cantidad_administradores
    from dominio.revision_sorteo import SituacionRevision
    from resultados.consultas import conteo_revision

    try:
        if clave == "sorteos":
            conteo = conteo_revision()
            return dato_sorteos(
                conteo[SituacionRevision.LISTO], conteo[SituacionRevision.CON_ERRORES]
            )
        return dato_permisos(cantidad_administradores())
    except Exception:  # FR-027: la opción se muestra sin el dato; el error queda registrado.
        registro.exception("No se pudo calcular el dato de estado de %s", clave)
        return None


def opciones() -> list[dict]:
    return [
        {
            "clave": clave,
            "titulo": mensaje(titulo),
            "descripcion": mensaje(ayuda),
            "href": href,
            "estado": _dato_de(clave),
        }
        for clave, titulo, ayuda, href in OPCIONES
    ]


@administrador_requerido
@require_http_methods(["GET"])
def inicio(request):
    return render(request, "administracion/inicio.html", {"opciones": opciones()})
