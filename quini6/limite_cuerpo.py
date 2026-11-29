"""[004] R-13, FR-016, AC-1.11: rechaza un lote excedido **sin leer el cuerpo** (T046).

La vista no puede hacerlo: ``CsrfViewMiddleware`` lee ``request.POST`` (todo el cuerpo multipart)
antes de llamarla, y Django Ninja lee los ``File(...)`` antes de la operación. Este middleware va
al final de ``MIDDLEWARE``: su entrada corre antes de todos los ``process_view`` (también el de
CSRF), con la sesión y la cuenta ya disponibles. Solo mira ``CONTENT_LENGTH`` de
``POST /administracion/cargas/`` y ``POST /api/v1/admin/cargas/``; nunca toca el cuerpo.
"""

from dominio.carga.limites import MARGEN_FORMULARIO, MAX_BYTES_LOTE
from dominio.mensajes import mensaje

RUTA_HTML = "/administracion/cargas/"
RUTA_API = "/api/v1/admin/cargas/"
LIMITE = MAX_BYTES_LOTE + MARGEN_FORMULARIO


def excede(request) -> bool:
    if request.method != "POST" or request.path not in (RUTA_HTML, RUTA_API):
        return False
    try:
        largo = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return False
    return largo > LIMITE


class LimiteCuerpo:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if excede(request):
            if request.path == RUTA_API:
                from quini6.api_base import problema

                return problema(
                    413,
                    "lote_excedido",
                    mensaje("api.titulo_validacion"),
                    mensaje("carga.lote_excedido"),
                    codigo="carga.lote_excedido",
                )
            from cargas.views import lote_excedido

            return lote_excedido(request)
        return self.get_response(request)
