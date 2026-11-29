"""[004] HU-03, FR-001: entrada de Administración en la API v1 (contracts/api.md § 2, T085).

Next.js pide esta operación para presentar el 401/403 de Django (nunca decide permisos, R-17).
"""

from ninja import Router, Schema

from quini6.api_base import nivel
from quini6.vistas_admin import opciones

router = Router(tags=["Administración"])


class OpcionAdministracionDTO(Schema):
    clave: str
    titulo: str
    descripcion: str
    href: str


class InicioAdministracionDTO(Schema):
    opciones: list[OpcionAdministracionDTO]


@router.get("/admin/inicio/", response=InicioAdministracionDTO)
@nivel("A")
def inicio(request):
    """[004] AC-3.1: "Administrar sorteos" y "Administrar permisos" con su descripción."""
    return {"opciones": opciones()}
