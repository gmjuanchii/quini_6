"""[005] Pruebas estructurales de los patrones de pantalla (R-12, research R-18).

``data-variante`` en cada botón hace medible RN-01 (como mucho un principal por pantalla): los
guiones E2E cuentan ``[data-variante="principal"]`` (``e2e/apoyo/patrones.ts``) en las dos
interfaces. Toda etiqueta que toma las clases de botón — ``{% clases 'boton' … %}`` en Django,
``boton({ … })`` o ``buttonVariants({ … })`` en Next.js — debe llevar el atributo.
"""

from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PLANTILLAS = RAIZ / "templates"
FRONTEND = RAIZ / "frontend" / "src"

CLASES_BOTON_DJANGO = re.compile(r"""\{%\s*clases\s+['"]boton['"]""")
CLASES_BOTON_REACT = re.compile(r"\b(boton|buttonVariants)\(")
#: Definen las clases (no las usan en una etiqueta) o son piezas internas de shadcn/ui.
EXCLUIDOS_REACT = {
    "components/ui/button.tsx",
    "components/ui/variantes.ts",
    "components/ui/calendar.tsx",
}


def etiquetas_de_apertura(texto: str):
    """Etiquetas de apertura (``<a …>``, ``<Link …>``) con llaves equilibradas: el ``>`` de una
    expresión de JSX (``=>``) o de una etiqueta de Django no cierra la etiqueta."""
    for inicio in re.finditer(r"<[A-Za-z]", texto):
        profundidad = 0
        for i in range(inicio.start() + 1, len(texto)):
            c = texto[i]
            if c == "{":
                profundidad += 1
            elif c == "}":
                profundidad -= 1
            elif c == ">" and profundidad <= 0:
                yield inicio.start(), texto[inicio.start() : i + 1]
                break
            elif c == "<" and profundidad <= 0:
                break  # no era una etiqueta (por ejemplo, un tipo genérico)


def sin_data_variante(raiz: Path, patron_archivos: str, clases: re.Pattern, excluidos=()):
    faltan = []
    for archivo in sorted(raiz.rglob(patron_archivos)):
        relativo = archivo.relative_to(raiz).as_posix()
        if relativo in excluidos or archivo.name.endswith((".test.tsx", ".stories.tsx")):
            continue
        texto = archivo.read_text(encoding="utf-8")
        for posicion, etiqueta in etiquetas_de_apertura(texto):
            if clases.search(etiqueta) and "data-variante" not in etiqueta:
                linea = texto.count("\n", 0, posicion) + 1
                faltan.append(f"{relativo}:{linea}")
    return faltan


def test_botones_con_data_variante():
    """[005] R-12: cada uso de las clases de botón en las plantillas lleva ``data-variante``."""
    faltan = sin_data_variante(PLANTILLAS, "*.html", CLASES_BOTON_DJANGO)
    assert not faltan, faltan


def test_botones_con_data_variante_en_next():
    """[005] R-12, NFR-001: lo mismo en los componentes y páginas de Next.js."""
    faltan = sin_data_variante(FRONTEND, "*.tsx", CLASES_BOTON_REACT, EXCLUIDOS_REACT)
    assert not faltan, faltan


def test_el_detector_de_etiquetas_respeta_las_llaves():
    jsx = '<Link className={boton({ variante: "x" })} onClick={() => a > b} href="/">texto</Link>'
    assert [e for _, e in etiquetas_de_apertura(jsx)][0].endswith('href="/">')
    django = "<a class=\"{% clases 'boton' variante='secundario' %}\" href=\"/\">"
    assert [e for _, e in etiquetas_de_apertura(django)] == [django]


def test_confirm_dialog_no_importa_confirmacion():
    """[005] AC-3.5, FR-012, CHK027: el diálogo (de cliente) recibe la ``Confirmacion`` ya dibujada
    en el servidor como ``children``; importarla la mandaría al navegador como código de cliente."""
    texto = (FRONTEND / "components" / "confirm-dialog.tsx").read_text(encoding="utf-8")
    assert not re.search(r"""from\s+["'][^"']*confirmacion["']""", texto)


#: [005] T073: plantillas que todavía llevan ``style="…"`` y se corrigen en su historia; la lista se
#: vacía al cerrar US8 y desde ahí la regla vale para todas (UX-SIS-03).
PENDIENTES_SIN_ESTILO: set[str] = set()  # [005] T130: vacía al cerrar US8


def test_sin_estilos_en_linea():
    """[005] UX-SIS-03, T073: ninguna plantilla usa ``style="…"`` (solo tokens y variantes)."""
    con_estilo = sorted(
        a.relative_to(PLANTILLAS).as_posix()
        for a in PLANTILLAS.rglob("*.html")
        if 'style="' in a.read_text(encoding="utf-8")
    )
    assert [a for a in con_estilo if a not in PENDIENTES_SIN_ESTILO] == []


ALIAS_ESTADO = re.compile(
    # Sin contar accesos a un atributo dentro de la clase ("{% if carga.estado == … %}").
    r"""(?:class(?:Name)?=["'{][^"'}]*|cn\([^)]*["'])(?<![.\w])estado(?:--[\w-]+)?\b"""
)


def test_sin_alias_estado():
    """[005] FR-018, R-10: ninguna plantilla ni componente usa la clase ``estado``/``estado--*`` y
    ``ui/dominio.css`` ya no la define: todo estado se dibuja con ``StatusBadge`` (§ 4.5)."""
    usos = []
    for raiz, patron in ((PLANTILLAS, "*.html"), (FRONTEND, "*.tsx")):
        for archivo in raiz.rglob(patron):
            texto = archivo.read_text(encoding="utf-8")
            if ALIAS_ESTADO.search(texto):
                usos.append(archivo.relative_to(RAIZ).as_posix())
    css = (RAIZ / "ui" / "dominio.css").read_text(encoding="utf-8")
    if re.search(r"^\s*\.estado\b", css, re.M):
        usos.append("ui/dominio.css")
    assert usos == []
