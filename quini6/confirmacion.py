"""Datos de una ``Confirmacion`` de Django ([005] RN-09, HU-03, R-11, ui/patrones.md § 3.5).

Cada vista arma con :func:`confirmacion` lo que dibuja ``templates/ui/_confirmacion.html`` (título
en forma de pregunta, datos de la entidad, aviso de consecuencias, acción y destino de "Cancelar"),
con los mismos textos del catálogo que su página de Next.js. Las plantillas solo lo pasan al
componente: ``{% componente "ui/_confirmacion.html" titulo=c.titulo … %}``.
"""

from __future__ import annotations

from dominio.mensajes import mensaje


def datos(*pares: tuple) -> list[dict]:
    """``("rot.clave", valor[, usuario]), …`` → ``[{rotulo, valor, usuario}]`` de ``ListaDatos``
    (``usuario``: contenido escrito por personas, que pasa de línea donde haga falta)."""
    return [
        {"rotulo": mensaje(par[0]), "valor": par[1], "usuario": len(par) > 2 and par[2]}
        for par in pares
    ]


def confirmacion(
    *,
    titulo: str,
    accion: str,
    cancelar: str,
    variante: str = "destructivo",
    icono: str = "trash-2",
    trabajando: str = "form.trabajando_eliminar",
    datos: list[dict] | None = None,
    consecuencia: str = "",
    severidad: str = "danger",
    detalle: str = "",
    lista: list[str] | None = None,
    accion_url: str = "",
) -> dict:
    """Confirmación lista para el componente.

    ``accion`` y ``trabajando`` son claves del catálogo; ``titulo``, ``consecuencia``, ``detalle`` y
    ``lista`` (lo que se pierde, dentro del mismo aviso), textos ya armados. Eliminar y quitar:
    ``destructivo`` con ``trash-2`` y aviso ``danger``
    (irreversible); publicar: ``principal`` sin icono y aviso ``info`` (AC-3.3).
    """
    return {
        "titulo": titulo,
        "datos": datos or [],
        "consecuencia": (
            {"variante": severidad, "texto": consecuencia, "detalle": detalle, "lista": lista}
            if consecuencia
            else None
        ),
        "accion": {
            "texto": mensaje(accion),
            "variante": variante,
            "icono": icono,
            "trabajando": mensaje(trabajando),
        },
        "cancelar": cancelar,
        "accion_url": accion_url,
    }
