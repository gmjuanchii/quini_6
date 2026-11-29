"""[004] R-13, D-02, FR-016: límites de tamaño de la carga (T012).

1 MB = 1.048.576 bytes, como lo muestra el sistema operativo. ``MARGEN_FORMULARIO`` cubre los
campos y separadores del formulario multipart por encima del lote máximo (middleware
``quini6.limite_cuerpo``).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from dominio.mensajes import mensaje

MAX_BYTES_ARCHIVO = 5 * 1024 * 1024
MAX_ARCHIVOS = 20
MAX_BYTES_LOTE = 50 * 1024 * 1024
MARGEN_FORMULARIO = 1024 * 1024


@dataclass(frozen=True)
class ErrorLimite:
    clave: str
    texto: str
    valores: dict = field(default_factory=dict)


def verificar_lote(tamanos: list[tuple[str, int]]) -> ErrorLimite | None:
    """``None`` si el lote respeta los límites; si no, el error de AC-1.11 (con un archivo de
    más, ningún archivo del lote se procesa)."""
    if not tamanos:
        return ErrorLimite("carga.falta_archivo", mensaje("carga.falta_archivo"))
    if len(tamanos) > MAX_ARCHIVOS or sum(t for _, t in tamanos) > MAX_BYTES_LOTE:
        return ErrorLimite("carga.lote_excedido", mensaje("carga.lote_excedido"))
    for nombre, tamano in tamanos:
        if tamano > MAX_BYTES_ARCHIVO:
            return ErrorLimite(
                "carga.archivo_excedido",
                mensaje("carga.archivo_excedido", nombre=nombre),
                {"nombre": nombre},
            )
    return None
