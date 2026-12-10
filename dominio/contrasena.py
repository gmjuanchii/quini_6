"""Requisitos de la contraseña de una cuenta nueva (rediseño de Crear cuenta, 09/12/2026; [001]
NFR-005 enmendado).

Función pura, sin Django. Las mismas reglas están en el navegador (``static/js/ui.js`` y
``frontend/src/lib/contrasena.ts``) solo para marcar la lista mientras se escribe; el servidor
siempre las repite. Las clases se miden por categoría Unicode, igual que ``\\p{…}`` en JavaScript,
así una "Ñ" cuenta como mayúscula en los tres lugares. Solo se aplican al crear la cuenta: las
cuentas existentes ingresan con la contraseña que ya tienen.
"""

import unicodedata

#: Largo mínimo en caracteres (puntos de código, como ``Array.from(texto).length``).
LARGO_MINIMO = 10

#: Orden de la lista y clave del catálogo de cada requisito.
REQUISITOS: tuple[tuple[str, str], ...] = (
    ("largo", "cuenta.requisito_largo"),
    ("mayuscula", "cuenta.requisito_mayuscula"),
    ("minuscula", "cuenta.requisito_minuscula"),
    ("numero", "cuenta.requisito_numero"),
    ("simbolo", "cuenta.requisito_simbolo"),
)


def _hay(texto: str, prefijos: tuple[str, ...]) -> bool:
    return any(unicodedata.category(c).startswith(prefijos) for c in texto)


def evaluar(texto: str) -> dict[str, bool]:
    """Cada requisito de ``REQUISITOS`` → si ``texto`` lo cumple."""
    return {
        "largo": len(texto) >= LARGO_MINIMO,
        "mayuscula": _hay(texto, ("Lu",)),
        "minuscula": _hay(texto, ("Ll",)),
        "numero": _hay(texto, ("Nd",)),
        "simbolo": _hay(texto, ("P", "S")),
    }


def es_segura(texto: str) -> bool:
    return all(evaluar(texto).values())
