"""Gráfico de líneas de la evolución del monto destinado (rediseño de Estadísticas, 08/12/2026).

SVG generado en el servidor, sin bibliotecas ni scripts (NFR-007, R-11): esta función arma la
geometría y ``templates/estadisticas/_evolucion.html`` la dibuja. Mismo cálculo que
``frontend/src/components/evolucion-chart.tsx :: calcularEvolucion``.

Dos tamaños, como el gráfico de frecuencias: ancho (720 × 260, rótulos de 12) desde 768 px y
angosto (360 × 240, rótulos de 14) por debajo, así los textos nunca quedan por debajo de 12 px.
Eje vertical desde cero (el alto de la línea es proporcional al importe) con 4 o 5 líneas guía en
millones; eje horizontal por fecha del sorteo.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_CEILING, Decimal

from dominio.importes import formatear_millones
from dominio.mensajes import mensaje
from dominio.premios_periodo import SerieDestinado
from dominio.tipos import Modalidad

TAMANIOS = {
    "ancho": {"ancho": 720, "alto": 260, "texto": 12, "marcas_x": 6},
    "angosto": {"ancho": 360, "alto": 240, "texto": 14, "marcas_x": 3},
}
#: Con más puntos por serie solo se marcan los picos y el último sorteo (09/12/2026).
MAXIMO_PUNTOS_VISIBLES = 40
MULTIPLOS = (Decimal(1), Decimal(2), Decimal("2.5"), Decimal(5), Decimal(10))


def millones(valor: Decimal, decimales: int = 1) -> str:
    """``$ 354,7 M`` (texto del catálogo)."""
    return mensaje("rot.est_millones", monto=formatear_millones(valor, decimales))


def paso_redondo(maximo: Decimal, divisiones: int = 4) -> Decimal:
    """El menor paso 1, 2, 2,5 o 5 × 10ⁿ con el que ``divisiones`` pasos cubren el máximo."""
    if maximo <= 0:
        return Decimal(1_000_000)
    crudo = maximo / divisiones
    potencia = Decimal(1).scaleb(crudo.adjusted())
    for m in MULTIPLOS:
        if m * potencia >= crudo:
            return m * potencia
    return 10 * potencia  # pragma: no cover


def picos(serie: SerieDestinado) -> list[int]:
    """Índices de los picos: un sorteo que supera al anterior y no es superado por el siguiente
    (el pozo acumulado justo antes de que alguien lo gane)."""
    v = [p.destinado for p in serie.puntos]
    return [i for i in range(1, len(v) - 1) if v[i - 1] < v[i] >= v[i + 1]]


def _r(valor: float) -> float:
    return round(valor, 1)


def _marcas_x(fechas: list[date], cantidad: int) -> list[date]:
    """Fechas rotuladas: con menos de 62 días, sorteos repartidos; si no, comienzos de mes."""
    primera, ultima = fechas[0], fechas[-1]
    if (ultima - primera).days <= 62:
        if len(fechas) <= cantidad:
            return fechas
        ultimo = len(fechas) - 1
        indices = sorted({round(i * ultimo / (cantidad - 1)) for i in range(cantidad)})
        return [fechas[i] for i in indices]
    meses = []
    anio, mes = primera.year, primera.month
    while True:
        mes += 1
        if mes > 12:
            anio, mes = anio + 1, 1
        inicio = date(anio, mes, 1)
        if inicio > ultima:
            break
        meses.append(inicio)
    salto = -(-len(meses) // cantidad)  # techo
    return meses[::salto]


def _texto_fecha(f: date, por_mes: bool) -> str:
    return f.strftime("%m/%Y") if por_mes else f.strftime("%d/%m")


def calcular_evolucion(
    series: tuple[SerieDestinado, ...], consultada: Modalidad, tamanio: str
) -> dict:
    """Geometría de las líneas para un tamaño (``ancho`` o ``angosto``)."""
    t = TAMANIOS[tamanio]
    ancho, alto, texto = t["ancho"], t["alto"], t["texto"]
    arriba = texto + 8  # el rótulo de la línea guía superior va encima de ella
    base = alto - texto - 12
    izquierda, derecha = 4, ancho - 4

    fechas = sorted({p.fecha for s in series for p in s.puntos})
    maximo = max((p.destinado for s in series for p in s.puntos), default=Decimal(0))
    paso = paso_redondo(maximo)
    divisiones = max(1, int((maximo / paso).to_integral_value(ROUND_CEILING))) if maximo else 4
    tope = paso * divisiones
    # Las líneas guía muestran su valor exacto: "$ 500 M", "$ 2,5 M", "$ 0,25 M".
    decimales = next(d for d in (0, 1, 2, 6) if (paso / 1_000_000) % Decimal(1).scaleb(-d) == 0)

    primera, ultima = fechas[0], fechas[-1]
    dias = (ultima - primera).days

    def x(f: date) -> float:
        if dias == 0:
            return _r((izquierda + derecha) / 2)
        return _r(izquierda + (derecha - izquierda) * (f - primera).days / dias)

    def y(valor: Decimal) -> float:
        return _r(base - (base - arriba) * float(valor / tope))

    cuadricula = [
        {
            "y": y(paso * i),
            "y_texto": _r(y(paso * i) - 5),
            # La línea del cero no lleva rótulo: el pie aclara que el eje empieza en cero.
            "texto": millones(paso * i, decimales) if i else "",
        }
        for i in range(divisiones + 1)
    ]
    por_mes = dias > 62
    marcas = []
    for f in _marcas_x(fechas, t["marcas_x"]):
        posicion = x(f)
        anclaje = "middle"
        if posicion < 30:
            anclaje = "start"
        elif posicion > ancho - 30:
            anclaje = "end"
        marcas.append({"x": posicion, "texto": _texto_fecha(f, por_mes), "anclaje": anclaje})

    sola = len(series) == 1
    trazos = []
    for s in series:
        coordenadas = [(x(p.fecha), y(p.destinado)) for p in s.puntos]
        puntos = " ".join(f"{a},{b}" for a, b in coordenadas)
        area = None
        if sola and len(coordenadas) > 1:
            linea = " L".join(f"{a},{b}" for a, b in coordenadas)
            area = f"M{coordenadas[0][0]},{base} L{linea} L{coordenadas[-1][0]},{base} Z"
        visibles = len(coordenadas) <= MAXIMO_PUNTOS_VISIBLES
        marcados = set(range(len(s.puntos))) if visibles else {len(s.puntos) - 1, *picos(s)}
        circulos = [
            {
                "x": a,
                "y": b,
                "titulo": mensaje(
                    "rot.est_evolucion_punto",
                    modalidad=s.modalidad.nombre,
                    sorteo=p.concurso,
                    fecha=p.fecha.strftime("%d/%m/%Y"),
                    monto=millones(p.destinado),
                ),
            }
            for i, ((a, b), p) in enumerate(zip(coordenadas, s.puntos, strict=True))
            if i in marcados
        ]
        trazos.append(
            {
                "slug": s.modalidad.slug,
                "nombre": s.modalidad.nombre,
                "consultada": s.modalidad is consultada,
                "puntos": puntos,
                "area": area,
                "circulos": circulos,
            }
        )
    # La consultada se dibuja última, encima de las demás.
    trazos.sort(key=lambda tr: tr["consultada"])
    return {
        # El pie del gráfico avisa cuando los puntos marcan solo los picos.
        "solo_picos": any(len(s.puntos) > MAXIMO_PUNTOS_VISIBLES for s in series),
        "ancho": ancho,
        "alto": alto,
        "texto": texto,
        "base": base,
        "izquierda": izquierda,
        "derecha": derecha,
        "cuadricula": cuadricula,
        "marcas_x": marcas,
        "y_marcas_x": alto - 4,
        "series": trazos,
    }
