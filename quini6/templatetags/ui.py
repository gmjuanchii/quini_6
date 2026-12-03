"""Filtros de plantilla de la interfaz ([003] R-04, R-05, R-11, R-13).

- ``{% msg "clave" var=valor %}``: texto del catálogo único (dominio/mensajes.py).
- ``{% clases "componente" variante="…" tamano="…" extra="…" %}``: clases de ui/variantes.json.
- ``{% icono "nombre" clase="size-5" %}``: SVG de la lista cerrada (contracts/componentes.md § 2).
- ``{% marca "logotipo" clase="…" %}``: logotipo o isotipo de ui/marca, en línea (RN-08).
- ``{{ texto|sin_flecha }}``: quita la "← " inicial (la flecha la pone el icono de BackLink).
- ``{% campo_idempotencia %}``: campo oculto ``clave_idempotencia`` (FR-031).
- ``{% accion_formulario %}`` / ``{% accion_formulario "/ruta/" %}``: ``action`` de un formulario
  POST con la marca ``?_interfaz=django`` (el enrutador lo entrega a Django, R-20, FR-044).
- ``{{ campo|reglas }}``: ``data-validar`` de un campo de Django (validación previa, FR-033).
- ``{% campo_fecha campo %}`` / ``{% campo_fecha nombre=… id=… etiqueta=… %}``: DateField (FR-010).
- ``{% periodo desde hasta atajos=… %}``: DateRangePicker con atajos (FR-011, RN-04).
- ``{% ruta_navegacion niveles %}`` / ``{% ruta_navegacion "clave" "/ruta/" … "clave" %}``:
  RutaNavegacion ([004] FR-005).
"""

from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path

from django import template
from django.conf import settings
from django.forms import Textarea
from django.http import QueryDict
from django.utils.html import format_html
from django.utils.module_loading import import_string
from django.utils.safestring import mark_safe

from dominio.mensajes import MENSAJES, mensaje, mensaje_cantidad
from quini6.enrutamiento import MARCA_DJANGO, VALOR_MARCA_DJANGO
from quini6.fechas import regla_fecha, valor_iso
from quini6.idempotencia import nueva_clave
from quini6.tablas import con_parametros

register = template.Library()

_RUTA_ICONOS = Path(settings.BASE_DIR) / "templates" / "ui" / "iconos"


@register.simple_tag
def msg(clave: str, **valores) -> str:
    """Texto visible por su clave; Django escapa el resultado (autoescape)."""
    return mensaje(clave, **valores)


@register.simple_tag
def msg_cantidad(clave_del_mensaje: str, cantidad_que_decide: int, **valores) -> str:
    """[005] R-03: ``{% msg_cantidad "clave" n … %}``, singular si la cantidad vale 1 (los nombres
    de los parámetros no coinciden con ninguna variable de los textos, como ``{cantidad}``)."""
    return mensaje_cantidad(clave_del_mensaje, int(cantidad_que_decide or 0), **valores)


@cache
def _variantes() -> dict:
    ruta = Path(settings.BASE_DIR) / "ui" / "variantes.json"
    return json.loads(ruta.read_text(encoding="utf-8"))


@register.simple_tag
def clases(componente: str, variante: str = "", tamano: str = "", extra: str = "") -> str:
    """Clases de un componente: base + variante + tamaño + extra (sin duplicados)."""
    try:
        definicion = _variantes()[componente]
    except KeyError as error:
        raise template.TemplateSyntaxError(f"Componente desconocido: {componente}") from error
    partes = [definicion["base"]]
    if variante:
        if variante not in definicion["variantes"]:
            raise template.TemplateSyntaxError(f"Variante desconocida de {componente}: {variante}")
        partes.append(definicion["variantes"][variante])
    tamanos = definicion.get("tamanos") or {}
    if tamanos:
        elegido = tamano or "md"
        if elegido not in tamanos:
            raise template.TemplateSyntaxError(f"Tamaño desconocido de {componente}: {elegido}")
        partes.append(tamanos[elegido])
    if extra:
        partes.append(extra)
    vistas: list[str] = []
    for clase in " ".join(partes).split():
        if clase not in vistas:
            vistas.append(clase)
    return " ".join(vistas)


@cache
def _svg(nombre: str) -> str:
    ruta = _RUTA_ICONOS / f"{nombre}.svg"
    if not re.fullmatch(r"[a-z0-9-]+", nombre) or not ruta.is_file():
        raise template.TemplateSyntaxError(f"Icono fuera de la lista cerrada: {nombre}")
    return ruta.read_text(encoding="utf-8").strip()


@register.simple_tag
def icono(nombre: str, clase: str = "size-5 shrink-0") -> str:
    """SVG decorativo: siempre ``aria-hidden`` y ``focusable="false"`` (AC-13.5)."""
    svg = _svg(nombre)
    atributos = format_html(' class="{}" aria-hidden="true" focusable="false"', clase)
    return mark_safe(svg.replace("<svg", "<svg" + atributos, 1))  # noqa: S308 (SVG propio)


@cache
def _svg_marca(nombre: str) -> str:
    ruta = Path(settings.BASE_DIR) / "ui" / "marca" / f"{nombre}.svg"
    if nombre not in {"logotipo", "isotipo"}:
        raise template.TemplateSyntaxError(f"Marca desconocida: {nombre}")
    svg = ruta.read_text(encoding="utf-8").strip()
    # El nombre accesible lo agrega {% marca %} (nombre_accesible) o la marca queda decorativa.
    return re.sub(r'\s(role|aria-label)="[^"]*"', "", svg)


@register.simple_tag
def marca(nombre: str, clase: str = "", nombre_accesible: str = "") -> str:
    """Logotipo o isotipo en línea, con ``currentColor`` del tema (RN-08, AC-12.4).

    [005] AC-1.9: con ``nombre_accesible`` es una imagen con ese nombre (el del texto visible,
    "QUINI_6"); el enlace que la contiene toma su nombre de ella. Sin él, es decorativa."""
    if nombre_accesible:
        atributos = format_html(
            ' class="{}" role="img" aria-label="{}" focusable="false"', clase, nombre_accesible
        )
    else:
        atributos = format_html(' class="{}" aria-hidden="true" focusable="false"', clase)
    return mark_safe(_svg_marca(nombre).replace("<svg", "<svg" + atributos, 1))  # noqa: S308


# [005] RN-05, R-10, T108, T117 (ui/patrones.md § 4.5): la clase de estado que entregan las vistas y
# la API (``clase``: "estado--success", y los sinónimos de [003]) → variante e icono de la insignia
# común. Lo mismo que ``insigniaDeClase`` de frontend/src/components/status-badge.tsx.
INSIGNIA_DE_CLASE = {
    "estado--neutral": ("neutral", "circle-dashed"),
    "estado--sin-premio": ("neutral", "circle-dashed"),
    "estado--determinacion": ("neutral", "loader-circle"),
    "estado--success": ("success", "circle-check"),
    "estado--con-premio": ("success", "circle-check"),
    "estado--warning": ("warning", "triangle-alert"),
    "estado--pendiente": ("warning", "triangle-alert"),
    "estado--danger": ("danger", "circle-x"),
    "estado--revision": ("danger", "circle-x"),
    "estado--info": ("info", "info"),
    "estado--corregido": ("info", "info"),
}


@register.filter
def insignia(texto, clase: str) -> dict:
    """``{% include "ui/_insignia.html" with i=texto|insignia:clase %}``: datos de la insignia."""
    variante, icono = INSIGNIA_DE_CLASE.get(clase, ("neutral", "circle-dashed"))
    return {"texto": texto, "variante": variante, "icono": icono}


@register.filter
def sin_flecha(texto: str) -> str:
    return str(texto).removeprefix("← ")


@register.filter
def pregunta_y_accion(texto: str) -> tuple[str, str]:
    """ "¿Todavía sin cuenta? Crear cuenta" → ("¿Todavía sin cuenta?", "Crear cuenta") (AC-6.7)."""
    pregunta, _, accion = str(texto).partition("? ")
    return (f"{pregunta}?", accion) if accion else ("", pregunta)


#: [003] RN-09: nivel de un mensaje de Django → variante del Callout, rol y tipo de Toast.
_AVISOS = {
    "success": {"variante": "success", "rol": "status", "tipo": "success"},
    "info": {"variante": "info", "rol": "status", "tipo": "info"},
    "warning": {"variante": "warning", "rol": "status", "tipo": "warning"},
    "error": {"variante": "danger", "rol": "alert", "tipo": "error"},
}


@register.filter
def aviso_de(mensaje_django) -> dict:
    """Cómo se presenta un mensaje de Django (``messages``) según su nivel ([003] AC-10.3)."""
    return _AVISOS.get(getattr(mensaje_django, "level_tag", ""), _AVISOS["info"])


@register.simple_tag
def url_con(parametros, **cambios) -> str:
    """``{% url_con request.GET pagina=2 %}``: la consulta actual con un parámetro reemplazado
    (``None`` o vacío lo quita), conservando filtro y orden ([003] RN-07, AC-9.2)."""
    if hasattr(parametros, "GET"):
        parametros = parametros.GET
    return con_parametros(parametros, **cambios)


@register.filter
def paginas_visibles(pagina) -> list[dict | None]:
    """[005] RN-10, R-07: números de página para ``Pagination``: la primera, la última y la actual
    ± 1; ``None`` marca un salto ("…"). ``vecina`` marca las de ± 1, que por debajo de 768 px se
    ocultan (quedan la primera, la actual y la última; "Anterior" y "Siguiente" cubren las vecinas).
    Misma regla que ``paginasVisibles`` de frontend/src/lib/tablas.ts."""
    total, actual = pagina.paginas, pagina.pagina
    visibles = sorted({1, total, *range(max(1, actual - 1), min(total, actual + 1) + 1)})
    resultado: list[dict | None] = []
    anterior = 0
    for numero in visibles:
        if resultado and numero - anterior > 1:
            resultado.append(None)
        vecina = abs(numero - actual) == 1 and numero not in (1, total)
        resultado.append({"n": numero, "vecina": vecina})
        anterior = numero
    return resultado


@register.simple_tag(takes_context=True)
def accion_formulario(context, *partes) -> str:
    """Dirección de envío de un formulario POST de Django con ``?_interfaz=django`` ([003] R-20).

    ``partes`` se concatenan (``{% accion_formulario "/a/" pk "/eliminar/" %}``); sin partes, la
    dirección actual con sus parámetros (como ``action=""``). Así, un formulario abierto antes de
    conmutar su pantalla a Next.js, o después de una reversa, se envía igual a Django.
    """
    ruta = "".join(str(p) for p in partes)
    if ruta:
        base, _, consulta = ruta.partition("?")
        parametros = QueryDict(consulta, mutable=True)
    else:
        request = context.get("request")
        base = request.path if request is not None else ""
        parametros = request.GET.copy() if request is not None else QueryDict(mutable=True)
    parametros[MARCA_DJANGO] = VALOR_MARCA_DJANGO
    return f"{base}?{parametros.urlencode()}"


@register.simple_tag
def campo_idempotencia() -> str:
    """Campo oculto con una clave nueva por formulario mostrado ([003] R-11)."""
    return format_html('<input type="hidden" name="clave_idempotencia" value="{}">', nueva_clave())


#: Controles de una sola entrada a los que se les agrega "requerido" con el texto del formulario.
#: [005] AC-4.2: también el ``<textarea>`` (el motivo de Observado, En revisión y Corregir).
_ENTRADAS_SIMPLES = {"text", "date", "email", "password", "number", "textarea"}


def _reglas(campo) -> list[dict]:
    """Reglas previas de un campo: las que declara el formulario (``campo.field.reglas_previas``),
    el formato de fecha si el control es de fecha y "requerido" con el mismo texto que usa el
    servidor ([003] FR-033, R-13). Ninguna regla existe solo en el navegador."""
    lista = [dict(r) for r in getattr(campo.field, "reglas_previas", None) or []]
    nombres = {r["regla"] for r in lista}
    widget = campo.field.widget
    tipo = getattr(widget, "input_type", "") or ("textarea" if isinstance(widget, Textarea) else "")
    if tipo == "date" and "fecha" not in nombres:
        lista.append(regla_fecha())
    texto_requerido = campo.field.error_messages.get("required")
    if campo.field.required and tipo in _ENTRADAS_SIMPLES and "requerido" not in nombres:
        if texto_requerido:
            lista.insert(0, {"regla": "requerido", "texto": str(texto_requerido)})
    return lista


@register.simple_tag
def reglas_de(formulario: str, nombre: str) -> str:
    """``data-validar`` de un campo de un formulario de Django por su ruta, para los campos escritos
    a mano en una plantilla (p. ej. ``resultados.forms.MotivoForm`` y ``motivo``): las mismas reglas
    y textos que valida el servidor ([003] FR-033)."""
    return reglas(import_string(formulario)()[nombre])


@register.filter
def reglas(campo) -> str:
    """``data-validar`` (JSON) de un campo de formulario de Django; vacío si no tiene reglas."""
    lista = _reglas(campo)
    return json.dumps(lista, ensure_ascii=False) if lista else ""


def _datos_fecha(campo=None, **opciones) -> dict:
    """Datos de un DateField desde un campo de Django o desde valores sueltos (formularios
    escritos a mano, como Estadísticas o la búsqueda de resultados)."""
    if campo is not None:
        atributos = campo.field.widget.attrs
        datos = {
            "nombre": campo.html_name,
            "id": campo.auto_id,
            "etiqueta": campo.label,
            "valor": valor_iso(campo.value()),
            "min": atributos.get("min", ""),
            "max": atributos.get("max", ""),
            "ayuda": campo.help_text,
            "error": " ".join(str(e) for e in campo.errors),
            "reglas": _reglas(campo),
        }
    else:
        datos = {"nombre": "", "id": "", "etiqueta": "", "valor": "", "min": "", "max": ""}
        datos.update({"ayuda": "", "error": "", "reglas": [regla_fecha()]})
    datos.update(opciones)
    datos["valor"] = valor_iso(datos.get("valor"))
    if not isinstance(datos.get("reglas"), str):
        datos["reglas"] = json.dumps(datos["reglas"], ensure_ascii=False) if datos["reglas"] else ""
    return datos


@register.inclusion_tag("ui/_campo_fecha.html")
def campo_fecha(campo=None, **opciones) -> dict:
    """DateField ([003] contracts/componentes.md, AC-4.1, AC-4.2, AC-4.6, AC-4.7, FR-010)."""
    return {"f": _datos_fecha(campo, **opciones)}


@register.inclusion_tag("ui/_periodo.html")
def periodo(desde, hasta, atajos=(), parametros="", leyenda="") -> dict:
    """DateRangePicker: dos DateField, un calendario de rango y los atajos de RN-04 como enlaces
    ``?atajo=<clave>`` (más ``parametros`` de la dirección, p. ej. ``&modalidad=…``)."""
    campos = []
    for campo in (desde, hasta):
        datos = dict(campo) if isinstance(campo, dict) else _datos_fecha(campo)
        campos.append({**_datos_fecha(**datos), "en_periodo": True})
    return {
        "desde": campos[0],
        "hasta": campos[1],
        "atajos": atajos,
        "parametros": parametros,
        "leyenda": leyenda or mensaje("fecha.periodo"),
        "min": campos[0]["min"] or campos[1]["min"],
        "max": campos[1]["max"] or campos[0]["max"],
    }


def _texto_nivel(texto) -> str:
    """Un nivel es una clave del catálogo o un texto ya armado (p. ej. "Carga del …")."""
    texto = str(texto)
    return mensaje(texto) if texto in MENSAJES else texto


@register.inclusion_tag("ui/_ruta_navegacion.html")
def ruta_navegacion(*partes) -> dict:
    """RutaNavegacion ([004] FR-005, AC-3.5, contracts/componentes.md § 1).

    ``partes`` es una lista de ``(clave_o_texto, href | None)`` o, para escribirla en una
    plantilla, los pares sueltos ``texto, href, texto, href, …, texto`` (el último sin dirección:
    es la página actual).
    """
    if len(partes) == 1 and isinstance(partes[0], list | tuple):
        pares = [tuple(p) if isinstance(p, list | tuple) else (p, None) for p in partes[0]]
    else:
        pares = [
            (partes[i], partes[i + 1] if i + 1 < len(partes) else None)
            for i in range(0, len(partes), 2)
        ]
    niveles = [{"texto": _texto_nivel(texto), "href": href or ""} for texto, href in pares]
    return {"niveles": niveles}


def _niveles(partes) -> list[dict]:
    """Niveles ``{texto, href}`` desde una lista de pares o desde pares sueltos (como la ruta)."""
    return ruta_navegacion(*partes)["niveles"]


@register.inclusion_tag("ui/_encabezado_pagina.html")
def encabezado_pagina(
    *partes,
    insignia=None,
    datos=None,
    acciones=None,
    con_ruta: bool = True,
    con_titulo: bool = True,
    volver: str = "",
) -> dict:
    """PageHeader ([005] RN-08, R-20, R-21, contracts/componentes.md § 1).

    ``partes``: los niveles, como en ``{% ruta_navegacion %}`` (lista de pares o pares sueltos
    ``"clave_o_texto" "/ruta/" … "último"``); el último es el ``h1`` y el penúltimo, el destino de
    "Volver": la ruta y "Volver" salen de la **misma** lista y no pueden discrepar. ``con_ruta``
    muestra la ruta (Administración); sin ella, las pantallas públicas conservan "Volver".
    ``volver`` (opcional) reemplaza la dirección del penúltimo nivel (por ejemplo, el listado con
    sus filtros, ``?volver=``). ``insignia``: ``{texto, variante, icono}``; ``datos``: lista de
    ``{rotulo, valor}`` (``ListaDatos`` en línea); ``acciones``: lista de
    ``{texto, href, variante, icono}``. ``con_titulo=False`` (las confirmaciones, ui/patrones.md
    § 3.5) dibuja solo la ruta y "Volver": el ``h1`` es la pregunta de ``Confirmacion``.
    """
    niveles = _niveles(partes)
    anterior = niveles[-2] if len(niveles) > 1 else None
    if anterior and volver:
        anterior = {**anterior, "href": volver}
        niveles[-2] = anterior
    return {
        "niveles": niveles,
        "titulo": niveles[-1]["texto"] if niveles else "",
        "anterior": anterior,
        "insignia": insignia,
        "datos": datos or [],
        "acciones": acciones or [],
        "con_ruta": con_ruta,
        "con_titulo": con_titulo,
    }


class _ComponenteNode(template.Node):
    def __init__(self, plantilla, argumentos, nodelist):
        self.plantilla = plantilla
        self.argumentos = argumentos
        self.nodelist = nodelist

    def render(self, context):
        contenido = mark_safe(self.nodelist.render(context))  # noqa: S308 (ya escapado)
        valores = {k: v.resolve(context) for k, v in self.argumentos.items()}
        nombre = self.plantilla.resolve(context)
        # Los parámetros opcionales de un componente no se heredan de la página: una sección no
        # debe tomar las ``acciones`` del encabezado ni su ``nivel`` ([005] T109).
        opcionales = dict.fromkeys(("acciones", "ancla", "sin_traducir", "nivel"))
        with context.push({**opcionales, **valores, "contenido": contenido}):
            return context.template.engine.get_template(nombre).render(context)


@register.tag("componente")
def componente(parser, token):
    """``{% componente "ui/_seccion.html" titulo=… %}…{% endcomponente %}`` ([005] R-12).

    Dibuja la plantilla del componente con el cuerpo ya dibujado en ``contenido`` (el equivalente
    de ``children`` en React): así una sección o una confirmación envuelve su contenido con el
    mismo marcado que su componente de Next.js.
    """
    partes = token.split_contents()
    if len(partes) < 2:
        raise template.TemplateSyntaxError("componente necesita la plantilla del componente")
    plantilla = parser.compile_filter(partes[1])
    argumentos = {}
    for parte in partes[2:]:
        clave, _, valor = parte.partition("=")
        if not valor:
            raise template.TemplateSyntaxError(f"componente: argumento sin valor: {parte}")
        argumentos[clave] = parser.compile_filter(valor)
    nodelist = parser.parse(("endcomponente",))
    parser.delete_first_token()
    return _ComponenteNode(plantilla, argumentos, nodelist)
