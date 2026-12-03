"""[004] HU-04: lecturas de "Administrar permisos" (T100)."""

from cuentas.models import CambioPermiso, Usuario
from quini6.tablas import Pagina, paginar


def cantidad_administradores() -> int:
    """[005] HU-11, T151: cuántas cuentas tienen el permiso de administrador."""
    return Usuario.objects.filter(es_administrador=True).count()


def administradores() -> list[Usuario]:
    """[004] AC-4.1: las cuentas con permiso de administrador, por correo."""
    return list(Usuario.objects.filter(es_administrador=True).order_by("email"))


def historial_permisos(pagina) -> Pagina:
    """[004] AC-4.7, RN-19: del más reciente al más antiguo, paginado."""
    return paginar(CambioPermiso.objects.select_related("autor", "cuenta"), pagina)
