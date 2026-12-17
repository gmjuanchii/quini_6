"""Sección activa del encabezado ([003] FR-014, AC-5.1): la decide el servidor por la dirección."""

from django.http import QueryDict

from dominio.simulacion import ConsultaSimulacion, leer_consulta

#: Prefijo de la dirección → sección. Las rutas de administración (sorteos y extracción histórica)
#: pertenecen a "Administración"; la portada y la búsqueda, a "Resultados".
_SECCIONES = (
    ("/estadisticas/", "estadisticas"),
    ("/simulacion/", "simulacion"),  # [006] R-08
    ("/mis-jugadas/", "jugadas"),
    ("/administracion/", "administracion"),
    ("/resultados/", "resultados"),
)


def seccion_de(ruta: str) -> str | None:
    if ruta == "/":
        return "resultados"
    for prefijo, seccion in _SECCIONES:
        if ruta.startswith(prefijo):
            return seccion
    return None


#: [004] R-21, AC-6.7: destino por defecto de "Volver a sorteos".
LISTADO_SORTEOS = "/administracion/concursos/"
#: 16/12/2026: "← Simulación" desde el detalle de un sorteo abierto en la tabla de premios.
SIMULACION = "/simulacion/"


def ruta_volver(
    valor: str | None, por_defecto: str = LISTADO_SORTEOS, prefijo: str = LISTADO_SORTEOS
) -> str:
    """``valor`` si es una ruta relativa propia bajo ``prefijo`` (``/administracion/concursos/``:
    la dirección del listado con sus filtros); si no, ``por_defecto``. Así ``?volver=`` nunca sirve
    de redirección abierta: sin esquema, sin ``//``, sin ``\\`` y sin caracteres de control."""
    valor = (valor or "").strip()
    if (
        not valor.startswith(prefijo)
        or "//" in valor
        or "\\" in valor
        or any(ord(c) < 32 or ord(c) == 127 for c in valor)
        or ".." in valor.split("?", 1)[0]
    ):
        return por_defecto
    return valor


def navegacion(request) -> dict:
    """Procesador de contexto: ``seccion_activa`` para marcar el enlace con ``aria-current``."""
    return {"seccion_activa": seccion_de(request.path)}


def volver_a_simulacion(valor: str | None) -> tuple[str, tuple[int, ...]] | None:
    """16/12/2026: el ``?volver=`` del detalle de un sorteo abierto desde la Simulación. Devuelve la
    dirección de la simulación (con ``ruta_volver``) y su combinación, en el orden ingresado, solo
    si es una consulta válida (``leer_consulta``); si no, ``None`` (el detalle de siempre)."""
    ruta = ruta_volver(valor, "", prefijo=SIMULACION)
    consulta = leer_consulta(QueryDict(ruta.partition("?")[2])) if ruta else None
    return (ruta, consulta.numeros) if isinstance(consulta, ConsultaSimulacion) else None
