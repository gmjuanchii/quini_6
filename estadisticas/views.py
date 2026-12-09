"""Estadísticas públicas de frecuencia (US6, FR-026 a FR-028). Sin sesión.

[003] HU-07: etiquetas breves, bloque "Consultar un número", validación previa del número y tabla
ordenable por enlaces (AC-7.1 a AC-7.6). El orden es solo presentación: los cálculos siguen en
``dominio/estadisticas.py`` sin cambios (NFR-009).
"""

import json
from urllib.parse import urlencode

from django.shortcuts import render

from dominio import periodos
from dominio.estadisticas import (
    PERIODO_INVALIDO,
    Frecuencias,
    calcular_frecuencias,
    mas_frecuentes,
)
from dominio.importes import formatear_porcentaje
from dominio.mensajes import mensaje
from dominio.premios_periodo import resumir_premios, series_destinado
from dominio.tipos import Modalidad
from estadisticas.forms import (
    COLUMNAS_ORDEN,
    EVOLUCION_TODAS,
    MODALIDADES,
    ORDEN_PREDETERMINADO,
    Consulta,
    EstadisticasForm,
    evolucion_valida,
)
from estadisticas.graficos import calcular_evolucion, millones
from quini6 import fechas, tablas
from resultados import consultas

#: RN-05: nombres únicos de columnas.
COLUMNAS = [
    ("numero", "Número"),
    ("frecuencia", "Frecuencia", "derecha"),
    ("porcentaje", "Porcentaje", "derecha"),  # mismo orden que Frecuencia: no se ofrece
]

ANCHO_BARRA = 10
ALTO_GRAFICO = 150
MARGEN_INFERIOR = 16
# [005] AC-7.5, R-15: barras horizontales para el teléfono (viewBox de 360 de ancho, rótulos ≥ 12).
# Rediseño (08/12/2026): cada barra en su casillero; rótulo a la izquierda (centrado en 17) y la
# frecuencia alineada a la derecha (358), así los valores forman una columna.
ANCHO_HORIZONTAL = 360
ALTO_FILA = 18
INICIO_BARRA = 34
LARGO_MAXIMO = 286


#: Ancla de la hoja de frecuencias: "Consultar" y las barras vuelven a ella (09/12/2026).
ANCLA_FRECUENCIAS = "#frecuencias"


def _href_numero(base: dict[str, str], numero: int) -> str:
    """Consulta del mismo período con ``numero``, que vuelve a la hoja de frecuencias."""
    return "?" + urlencode({**base, "numero": f"{numero:02d}"}) + ANCLA_FRECUENCIAS


def _grafico(frecuencias: Frecuencias, consultado: int | None, base: dict | None = None) -> dict:
    """Barras SVG calculadas en el servidor, con alto proporcional al máximo (R-11).

    Mismo cálculo que ``calcularGrafico`` de ``frontend/src/components/frequency-chart.tsx``.
    Rediseño (09/12/2026): cada barra es un enlace que consulta su número (``href``).
    """
    maximo = frecuencias.frecuencia_maxima or 1
    barras = []
    filas = []
    for i, f in enumerate(frecuencias.numeros):
        filas.append(
            {
                "numero": f.numero,
                "frecuencia": f.frecuencia,
                "y": i * ALTO_FILA + 4,
                "y_texto": i * ALTO_FILA + 14,
                "y_marca": i * ALTO_FILA + 0.5,
                "href": _href_numero(base or {}, f.numero),
                "largo": round(LARGO_MAXIMO * f.frecuencia / maximo, 1),
                "consultado": f.numero == consultado,
            }
        )
        alto = round(ALTO_GRAFICO * f.frecuencia / maximo, 2)
        barras.append(
            {
                "numero": f.numero,
                "frecuencia": f.frecuencia,
                "x": f.numero * ANCHO_BARRA + 1,
                "x_texto": f.numero * ANCHO_BARRA + ANCHO_BARRA / 2,
                "x_marca": f.numero * ANCHO_BARRA,
                "href": _href_numero(base or {}, f.numero),
                "y": round(ALTO_GRAFICO - alto, 2),
                "alto": alto,
                "ancho": ANCHO_BARRA - 2,
                "consultado": f.numero == consultado,
            }
        )
    return {
        "barras": barras,
        "ancho": len(barras) * ANCHO_BARRA,
        "alto": ALTO_GRAFICO + MARGEN_INFERIOR,
        "base": ALTO_GRAFICO,
        "y_texto": ALTO_GRAFICO + 12,
        # El resaltador cubre la columna entera del consultado, del borde superior a su rótulo.
        "y_marca": -4,
        "alto_marca": ALTO_GRAFICO + MARGEN_INFERIOR + 3,
        # [005] AC-7.5, T126: la misma información en barras horizontales (debajo de 768 px).
        "filas": filas,
        "ancho_horizontal": ANCHO_HORIZONTAL,
        "alto_horizontal": len(filas) * ALTO_FILA + 2,
        "inicio_barra": INICIO_BARRA,
        "largo_maximo": LARGO_MAXIMO,
        "alto_barra": 10,
    }


def _con_atajo(datos, atajos: list[periodos.Atajo]):
    """[003] AC-4.4: ``?atajo=<clave>`` (sin scripts) precarga el período y lo consulta."""
    atajo = periodos.buscar(atajos, datos.get("atajo"))
    if atajo is None or datos.get("desde") or datos.get("hasta"):
        return datos
    datos = datos.copy()
    datos["desde"] = atajo.desde.strftime("%d/%m/%Y")
    datos["hasta"] = atajo.hasta.strftime("%d/%m/%Y")
    return datos


def _campos_periodo(valores: dict, errores: dict) -> dict:
    """DateRangePicker de Estadísticas ([003] FR-010, FR-011, FR-022): etiquetas breves."""
    desde = {"nombre": "desde", "id": "est-desde", "etiqueta": "Desde"}
    hasta = {"nombre": "hasta", "id": "est-hasta", "etiqueta": "Hasta"}
    reglas_hasta = [
        fechas.regla_fecha(),
        fechas.regla("fin_no_anterior_a", "fecha.fin_anterior", campo="est-desde"),
    ]
    return {
        "desde": {
            **desde,
            "valor": valores["desde"],
            "error": errores.get("desde", ""),
            "reglas": [fechas.regla_fecha()],
        },
        "hasta": {
            **hasta,
            "valor": valores["hasta"],
            "error": errores.get("hasta", ""),
            "reglas": reglas_hasta,
        },
    }


def _ordenar(frecuencias: Frecuencias, orden: str) -> list:
    """Filas de la tabla en el orden pedido; los empates, por número ascendente (AC-7.5)."""
    filas = list(frecuencias.numeros)
    if orden.lstrip("-") == "frecuencia":
        filas.sort(key=lambda f: f.numero)
        filas.sort(key=lambda f: f.frecuencia, reverse=orden.startswith("-"))
    else:
        filas.sort(key=lambda f: f.numero, reverse=orden.startswith("-"))
    return filas


def _parametros(consulta: Consulta, evolucion: str = "") -> dict[str, str]:
    """La consulta mostrada (válida) para los enlaces de orden: nunca la entrada con errores."""
    return tablas.parametros_de(
        {
            "modalidad": consulta.modalidad.value,
            "desde": consulta.desde.strftime("%d/%m/%Y") if consulta.desde else "",
            "hasta": consulta.hasta.strftime("%d/%m/%Y") if consulta.hasta else "",
            "numero": f"{consulta.numero:02d}" if consulta.numero is not None else "",
            "evolucion": evolucion,
        }
    )


def _tendencia(serie) -> str:
    """ "Subió 215,90 %", "Bajó 12,00 %" o "Sin cambios" entre el primer y el último sorteo."""
    variacion = serie.variacion
    if serie.tendencia == "igual":
        return mensaje("est.tendencia_igual")
    if variacion is None:
        return mensaje("est.tendencia_sube_sin_base")
    clave = "est.tendencia_sube" if serie.tendencia == "sube" else "est.tendencia_baja"
    return mensaje(clave, porcentaje=formatear_porcentaje(abs(variacion)))


def _base(consulta: Consulta, evolucion: str, orden: str) -> dict[str, str]:
    """La consulta mostrada sin el número (para los enlaces que lo cambian)."""
    base = _parametros(consulta, evolucion)
    base.pop("numero", None)
    if orden != ORDEN_PREDETERMINADO:
        base["orden"] = orden
    return base


def _premios(consulta: Consulta, evolucion: str, orden: str) -> dict:
    """Rediseño (08/12/2026): resumen de premios de la modalidad y evolución del monto destinado.

    Una sola lectura de los premios publicados del período (todas las modalidades); el resumen usa
    la modalidad consultada y el gráfico, esa o todas (``?evolucion=todas``).
    """
    todos = consultas.premios_publicados(consulta.desde, consulta.hasta)
    propios = [s for s in todos if s.modalidad is consulta.modalidad]
    resumen = resumir_premios(propios)
    if resumen is None:
        return {"premios": None}
    series = series_destinado(todos if evolucion == EVOLUCION_TODAS else propios)
    base = _parametros(consulta)
    base.pop("evolucion", None)
    if orden != ORDEN_PREDETERMINADO:
        base["orden"] = orden
    return {
        "premios": resumen,
        "evolucion": {
            "todas": evolucion == EVOLUCION_TODAS,
            "href_modalidad": "?" + urlencode(base),
            "href_todas": "?" + urlencode({**base, "evolucion": EVOLUCION_TODAS}),
            "titulo": mensaje(
                "rot.est_evolucion_grafico",
                modalidades=", ".join(s.modalidad.nombre for s in series),
            ),
            "descripcion": mensaje(
                "rot.est_evolucion_desc",
                desde=resumen.primera_fecha.strftime("%d/%m/%Y"),
                hasta=resumen.ultima_fecha.strftime("%d/%m/%Y"),
            ),
            "ancho": calcular_evolucion(series, consulta.modalidad, "ancho"),
            "angosto": calcular_evolucion(series, consulta.modalidad, "angosto"),
            "leyenda": [
                {
                    "slug": s.modalidad.slug,
                    "nombre": s.modalidad.nombre,
                    "consultada": s.modalidad is consulta.modalidad,
                    "rango": mensaje(
                        "est.evolucion_rango", inicio=millones(s.inicio), fin=millones(s.fin)
                    ),
                    "tendencia": s.tendencia,
                    "texto_tendencia": _tendencia(s),
                }
                for s in series
            ],
        },
    }


def _campo_numero(valor: str, error: str) -> dict:
    """ "Número" con su ayuda y la regla previa del rango (AC-7.3, AC-7.6, FR-033)."""
    reglas = [fechas.regla("rango_00_45", "jugada.fuera_de_rango")]
    return {
        "valor": valor,
        "error": error,
        "reglas": json.dumps(reglas, ensure_ascii=False),
    }


def index(request):
    atajos = periodos.atajos(
        fechas.hoy_buenos_aires(), "estadisticas", consultas.fecha_primer_sorteo_publicado()
    )
    form = EstadisticasForm(_con_atajo(request.GET, atajos))
    consulta, errores = form.consulta_actual()
    mensajes_error = []
    if errores:
        mensajes_error = [PERIODO_INVALIDO if e == "PERIODO_INVALIDO" else e for e in errores]
        consulta = form.consulta_anterior()  # AC-6.8: se repite la consulta anterior

    resultado = calcular_frecuencias(
        consultas.sorteos_publicados(consulta.modalidad, consulta.desde, consulta.hasta),
        consultas.concursos_sin_informacion(consulta.modalidad, consulta.desde, consulta.hasta),
        consulta.desde,
        consulta.hasta,
    )
    frecuencias = resultado if isinstance(resultado, Frecuencias) else None
    contexto = {
        "consulta": consulta,
        "modalidades": MODALIDADES,
        "errores": mensajes_error,
        "avisos": form.avisos,
        "ocultos": consulta.valores_ocultos,
        "frecuencias": frecuencias,
        "sin_informacion": resultado.concursos_sin_informacion
        if hasattr(resultado, "concursos_sin_informacion")
        else 0,
        "valores": {
            "desde": consulta.desde.strftime("%d/%m/%Y") if consulta.desde else "",
            "hasta": consulta.hasta.strftime("%d/%m/%Y") if consulta.hasta else "",
            "numero": f"{consulta.numero:02d}" if consulta.numero is not None else "",
        },
    }
    contexto["periodo"] = _campos_periodo(contexto["valores"], form.errores_campo)
    numero_escrito = (request.GET.get("numero") or "").strip()
    error_numero = form.errores_campo.get("numero", "")
    contexto["numero"] = _campo_numero(
        numero_escrito if error_numero else contexto["valores"]["numero"], error_numero
    )
    contexto["atajos"] = atajos
    contexto["parametros_atajo"] = "&" + urlencode({"modalidad": consulta.modalidad.value})
    orden = tablas.orden_valido(request.GET.get("orden"), COLUMNAS_ORDEN, ORDEN_PREDETERMINADO)
    evolucion = evolucion_valida(request.GET.get("evolucion"))
    contexto["orden"] = orden
    contexto["ocultos"] = {**consulta.valores_ocultos, "orden": orden}
    if evolucion:
        contexto["ocultos"]["evolucion"] = evolucion
    contexto["es_premio_extra"] = consulta.modalidad is Modalidad.PREMIO_EXTRA
    contexto.update(_premios(consulta, evolucion, orden))
    if frecuencias is not None:
        contexto["filas"] = _ordenar(frecuencias, orden)
        contexto["encabezados"] = tablas.encabezados(
            _parametros(consulta, evolucion), COLUMNAS, orden, ordenables=COLUMNAS_ORDEN
        )
        base = _base(consulta, evolucion, orden)
        contexto["grafico"] = _grafico(frecuencias, consulta.numero, base)
        # Rediseño (09/12/2026): los 6 números con más apariciones, en el resumen.
        contexto["mas_frecuentes"] = [
            {"f": f, "href": _href_numero(base, f.numero)} for f in mas_frecuentes(frecuencias)
        ]
        if consulta.numero is not None:
            contexto["numero_consultado"] = frecuencias.numero(consulta.numero)
    return render(request, "estadisticas/index.html", contexto)
