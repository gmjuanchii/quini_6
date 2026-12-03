"""[004] HU-03, FR-001: entrada de Administración en la API v1 (contracts/api.md § 2, T085).

Next.js pide esta operación para presentar el 401/403 de Django (nunca decide permisos, R-17).
[005] HU-11, T153 (contracts/api.md § 2.4): cada opción suma su dato de estado (compatible).
"""

from ninja import Router, Schema

from quini6.api_base import nivel
from quini6.vistas_admin import opciones

router = Router(tags=["Administración"])


class ParteDatoDTO(Schema):
    cantidad: int
    texto: str
    href: str | None = None
    nombre_accesible: str | None = None


class DatoEstadoDTO(Schema):
    sin_pendientes: bool
    texto_sin_pendientes: str | None = None
    partes: list[ParteDatoDTO]


class OpcionAdministracionDTO(Schema):
    clave: str
    titulo: str
    descripcion: str
    href: str
    #: [005] FR-027: ausente si no se pudo calcular (la opción se muestra igual).
    estado: DatoEstadoDTO | None = None


class InicioAdministracionDTO(Schema):
    opciones: list[OpcionAdministracionDTO]


def _estado_dto(estado) -> dict | None:
    if estado is None:
        return None
    return {
        "sin_pendientes": estado.sin_pendientes,
        "texto_sin_pendientes": estado.texto_sin_pendientes,
        "partes": [vars(p) for p in estado.partes],
    }


@router.get("/admin/inicio/", response=InicioAdministracionDTO)
@nivel("A")
def inicio(request):
    """[004] AC-3.1: "Administrar sorteos" y "Administrar permisos" con su descripción; [005]
    AC-11.1: con el dato de estado de cada una, calculado en cada pedido."""
    return {"opciones": [{**o, "estado": _estado_dto(o["estado"])} for o in opciones()]}
