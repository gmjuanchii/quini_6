"""[004] HU-03, FR-001, AC-3.1: pantalla de entrada de Administración (T079).

Dos opciones de igual apariencia: "Administrar sorteos" y "Administrar permisos". Nivel Admin en
cada pedido (``administrador_requerido`` con ``no-store``).
"""

from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from cuentas.decoradores import administrador_requerido
from dominio.mensajes import mensaje

#: [004] contracts/api.md § 2 "Entrada": las mismas opciones que ``GET /api/v1/admin/inicio/``.
OPCIONES = (
    ("sorteos", "adm.opcion_sorteos", "adm.opcion_sorteos_ayuda", "/administracion/concursos/"),
    ("permisos", "adm.opcion_permisos", "adm.opcion_permisos_ayuda", "/administracion/permisos/"),
)


def opciones() -> list[dict]:
    return [
        {"clave": clave, "titulo": mensaje(titulo), "descripcion": mensaje(ayuda), "href": href}
        for clave, titulo, ayuda, href in OPCIONES
    ]


@administrador_requerido
@require_http_methods(["GET"])
def inicio(request):
    return render(request, "administracion/inicio.html", {"opciones": opciones()})
