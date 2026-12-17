"""[006] Simulación pública de una combinación contra el histórico (R-07, R-08). Sin sesión y sin
escrituras (RN-09): carga lo publicado → llama a ``dominio/simulacion.py`` → dibuja."""

from urllib.parse import urlencode

from django.shortcuts import render

from dominio.mensajes import mensaje, mensaje_cantidad
from dominio.numeros import formatear
from dominio.simulacion import (
    CAMPOS,
    CAMPOS_NUMEROS,
    ConsultaSimulacion,
    ErroresConsulta,
    Simulacion,
    leer_consulta,
    simular,
)
from quini6.fechas import valor_iso
from quini6.tablas import Pagina, paginar, parametros_de
from quini6.templatetags.formato_ar import cantidad_ar, fecha_ar
from resultados.consultas import datos_publicados

TAMANO_PAGINA = 20  # [006] FR-009, AC-5.1

ROTULOS = {
    **{campo: mensaje("sim.numero_n", n=k) for k, campo in enumerate(CAMPOS_NUMEROS, start=1)},
    "desde": mensaje("listado.fecha_desde"),
    "hasta": mensaje("listado.fecha_hasta"),
}


def _campo(campo: str, valores: dict, errores: dict) -> dict:
    clave, datos = errores.get(campo, ("", {}))
    error = mensaje(clave, **datos) if clave else ""
    return {
        "nombre": campo,
        "rotulo": ROTULOS[campo],
        "valor": valores.get(campo, ""),
        "error": error,
        "linea": mensaje("sim.error_campo", campo=ROTULOS[campo], mensaje=error) if error else "",
    }


def simular_consulta(consulta: ConsultaSimulacion) -> tuple[Simulacion, Pagina]:
    """La simulación de una consulta válida y su página de premios (data-model §§ 4 a 6); la misma
    para la vista y la API (R-09)."""
    simulacion = simular(
        consulta.combinacion,
        datos_publicados(consulta.desde, consulta.hasta),
        consulta.desde,
        consulta.hasta,
    )
    return simulacion, paginar(simulacion.premios, consulta.pagina, tamano=TAMANO_PAGINA)


def _resultado(consulta: ConsultaSimulacion) -> dict:
    """Resumen y página pedida, con los textos resueltos para la plantilla."""
    simulacion, pagina = simular_consulta(consulta)
    combinacion = [formatear(n) for n in simulacion.combinacion_ordenada]
    desde, hasta = simulacion.periodo_desde, simulacion.periodo_hasta
    if simulacion.sin_informacion:
        vacio = mensaje("sim.sin_informacion")
    elif simulacion.sin_premios:
        n = simulacion.sorteos_considerados  # la gemela _uno depende del número, no del texto
        vacio = mensaje_cantidad("sim.sin_premios", n, n=cantidad_ar(n))
    else:
        vacio = ""
    return {
        "simulacion": simulacion,
        "combinacion": combinacion,
        "combinacion_texto": ", ".join(combinacion),
        "periodo_texto": (
            mensaje("sim.periodo_del_al", desde=fecha_ar(desde), hasta=fecha_ar(hasta))
            if desde and hasta
            else ""
        ),
        "premios_por_modalidad": [
            {
                "modalidad": m.value,
                "nombre": m.nombre,
                "cantidad": n,
                "texto": mensaje("sim.premios_modalidad", modalidad=m.nombre, n=n),
            }
            for m, n in simulacion.premios_por_modalidad
        ],
        "mensaje_vacio": vacio,
        "pagina": pagina,
    }


def index(request):
    """[006] HU-01, R-05, R-08, AC-1.1, AC-1.10, AC-3.6: ``GET /simulacion/?n1=…&n6=&desde=&hasta=
    &pagina=``. Sin consulta → solo el formulario; con errores → el formulario con los errores y lo
    ingresado, sin resultado; válida → resumen y página de premios.

    Contexto de ``simulaciones/index.html`` (textos ya resueltos del catálogo):

    - ``hay_consulta``: la dirección trae alguno de ``n1``…``n6`` (válida o con errores; para el
      ``noindex`` de R-08).
    - ``campos_numeros``: seis ``{nombre, rotulo, valor, error, linea}`` (``n1``…``n6``, "Número
      1"…, lo ingresado o, con una consulta válida, en dos dígitos; ``error`` "" sin error;
      ``linea``: ``sim.error_campo``, "Número 5: El 07 ya está en la combinación", la línea
      debajo de la rejilla de ui/patrones.md § 5.6, "" sin error).
    - ``campo_desde`` / ``campo_hasta``: lo mismo para las fechas (``valor`` en ``AAAA-MM-DD`` con
      una consulta válida; con errores, lo ingresado, en ``AAAA-MM-DD`` si es una fecha válida).
    - ``errores``: los campos con error, en el orden del formulario (para el resumen de arriba).
    - ``simulacion``: ``dominio.simulacion.Simulacion`` o ``None`` sin resultado. Con resultado:
      ``sorteos_considerados``, ``total_premios``, ``pendientes_determinacion``, ``sin_premios``,
      ``sin_informacion``.
    - ``combinacion``: la combinación ordenada en dos dígitos (``["03", "07", …]``);
      ``combinacion_texto``: "03, 07, 11, 15, 28, 42" (texto accesible).
    - ``periodo_texto``: "del 01/01/2020 al 31/12/2021" ("" sin sorteos ni período pedido).
    - ``premios_por_modalidad``: ``{modalidad, nombre, cantidad, texto}`` ("REVANCHA: 2"), solo las
      modalidades con premios, en orden.
    - ``mensaje_vacio``: ``sim.sin_premios`` / ``_uno`` o ``sim.sin_informacion``; "" con premios.
    - ``pagina``: ``quini6.tablas.Pagina`` de ``PremioSimulado`` (``concurso``, ``fecha``,
      ``modalidad`` con ``.nombre``, ``aciertos``, ``categoria``, ``importe`` ``Decimal`` o
      ``None``, ``importe_pendiente``, ``en_revision``), con ``desde``/``hasta``/``total``/
      ``paginas``.
    - ``parametros``: la consulta normalizada para los enlaces de página (``ui/_paginacion.html``).
    - ``volver_detalle``: ``volver=…`` de los enlaces al sorteo (16/12/2026): esta consulta y su
      página, para que el detalle muestre la combinación y vuelva aquí
      (``quini6.navegacion.volver_a_simulacion``).
    """
    consulta = leer_consulta(request.GET)
    contexto = {"hay_consulta": consulta is not None, "simulacion": None}
    if isinstance(consulta, ErroresConsulta):
        # <input type="date"> descarta lo que no sea AAAA-MM-DD (AC-3.6, FR-003, RN-08)
        valores, errores = dict(consulta.valores), consulta.por_campo
        for fecha in ("desde", "hasta"):
            valores[fecha] = valor_iso(valores.get(fecha))
    elif consulta is None:
        valores, errores = {}, {}
    else:
        valores = dict(zip(CAMPOS_NUMEROS, map(formatear, consulta.numeros), strict=True))
        valores |= {
            "desde": consulta.desde.isoformat() if consulta.desde else "",
            "hasta": consulta.hasta.isoformat() if consulta.hasta else "",
        }
        errores = {}
        parametros = parametros_de(valores)
        contexto |= _resultado(consulta) | {"parametros": parametros}
        pagina = contexto["pagina"].pagina
        actual = parametros | ({"pagina": str(pagina)} if pagina > 1 else {})
        contexto["volver_detalle"] = urlencode({"volver": f"/simulacion/?{urlencode(actual)}"})
    campos = {campo: _campo(campo, valores, errores) for campo in CAMPOS}
    contexto |= {
        "campos_numeros": [campos[c] for c in CAMPOS_NUMEROS],
        "campo_desde": campos["desde"],
        "campo_hasta": campos["hasta"],
        "errores": [campos[c] for c in CAMPOS if c in errores],
    }
    return render(request, "simulaciones/index.html", contexto)
