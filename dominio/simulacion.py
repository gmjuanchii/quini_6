"""[006] Simulación de una combinación contra el histórico publicado (funciones puras, sin Django).

``leer_consulta`` valida la dirección (``?n1=…&n6=&desde=&hasta=&pagina=``) para la vista y la API
por igual ([006] R-05, RN-07, RN-08, AC-3.1 a AC-3.6). Los errores son valores con claves del
catálogo, nunca excepciones. La simulación no guarda nada (RN-09) ni suma importes (RN-04).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from dominio.comparacion import (
    AVISO_EN_REVISION,
    ResultadoModalidad,
    ResultadoPremio,
    comparar_jugada,
)
from dominio.extraccion.periodo import parsear_fecha
from dominio.numeros import ErrorNumero, formatear, parsear_numero
from dominio.periodos import error_de_fecha
from dominio.tipos import ORDEN_MODALIDADES, DatosConcurso, Modalidad, Numeros

CAMPOS_NUMEROS = ("n1", "n2", "n3", "n4", "n5", "n6")
CAMPOS = (*CAMPOS_NUMEROS, "desde", "hasta")


@dataclass(frozen=True)
class ConsultaSimulacion:
    """Consulta válida (data-model § 1): ``numeros`` en el orden de los campos (AC-5.6)."""

    numeros: tuple[int, ...]
    desde: date | None
    hasta: date | None
    pagina: str  # sin validar: la normaliza ``paginar`` ([005] AC-10.3, AC-5.4)

    @property
    def combinacion(self) -> Numeros:
        """Lo que recibe ``comparar_jugada``: el orden no influye (AC-5.6)."""
        return frozenset(self.numeros)


@dataclass(frozen=True)
class ErroresConsulta:
    """``por_campo``: campo → (clave del catálogo, valores), un error por campo (data-model § 1).
    ``valores``: lo escrito en ``n1``…``n6``, ``desde`` y ``hasta``, para conservarlo (AC-3.6)."""

    por_campo: dict[str, tuple[str, dict]]
    valores: dict[str, str]


@dataclass(frozen=True)
class PremioSimulado:
    """Un renglón del listado (data-model § 5, RN-03, RN-12)."""

    concurso: int
    fecha: date
    modalidad: Modalidad
    aciertos: int
    categoria: str
    importe: Decimal | None
    importe_pendiente: bool
    en_revision: bool


@dataclass(frozen=True)
class Simulacion:
    """Resultado de ``simular`` (data-model § 4). Sin ningún campo de suma de importes (RN-04)."""

    combinacion_ordenada: tuple[int, ...]
    periodo_desde: date | None
    periodo_hasta: date | None
    sorteos_considerados: int
    premios: tuple[PremioSimulado, ...]
    premios_por_modalidad: tuple[tuple[Modalidad, int], ...]
    pendientes_determinacion: int = 0

    @property
    def total_premios(self) -> int:
        return len(self.premios)

    @property
    def sin_premios(self) -> bool:
        """AC-1.5."""
        return self.sorteos_considerados > 0 and not self.premios

    @property
    def sin_informacion(self) -> bool:
        """AC-1.9, AC-4.4."""
        return self.sorteos_considerados == 0


def _primero(parametros: Mapping[str, object], campo: str) -> str:
    """Parámetro repetido → el primero (R-05); ``QueryDict.get`` daría el último."""
    getlist = getattr(parametros, "getlist", None)
    valor = getlist(campo) if getlist else parametros.get(campo)
    if isinstance(valor, list | tuple):
        valor = valor[0] if valor else None
    return "" if valor is None else str(valor)


def leer_consulta(
    parametros: Mapping[str, str],
) -> ConsultaSimulacion | ErroresConsulta | None:
    """[006] R-05, RN-07, RN-08, AC-3.1 a AC-3.6: la consulta de la dirección.

    Sin ninguno de ``n1``…``n6`` → ``None`` (AC-1.10). Cada número: vacío → ``sim.falta_numero``
    (AC-3.1); no entero o fuera de 00–45 → ``jugada.fuera_de_rango`` (AC-3.3); igual a uno
    anterior → ``sim.repetido`` en el segundo campo (AC-3.2). Fechas en ``AAAA-MM-DD`` o
    ``dd/mm/aaaa`` con ``error_de_fecha`` (AC-3.5); ``desde > hasta`` → ``sim.periodo_invertido``
    en ``hasta`` (AC-3.4). ``n7`` y los parámetros desconocidos se ignoran.
    """
    valores = {campo: _primero(parametros, campo) for campo in CAMPOS}
    if not any(campo in parametros for campo in CAMPOS_NUMEROS):
        return None

    errores: dict[str, tuple[str, dict]] = {}
    numeros: list[int] = []
    for k, campo in enumerate(CAMPOS_NUMEROS, start=1):
        texto = valores[campo].strip()
        # Más de 2 caracteres nunca está en 00–45; así ``int()`` no recibe textos enormes.
        numero = parsear_numero(texto) if len(texto) <= 2 else ErrorNumero("FUERA_DE_RANGO")
        if not texto:
            errores[campo] = ("sim.falta_numero", {"n": k})
        elif isinstance(numero, ErrorNumero):
            errores[campo] = ("jugada.fuera_de_rango", {})
        elif numero in numeros:
            errores[campo] = ("sim.repetido", {"nn": formatear(numero)})
        else:
            numeros.append(numero)

    for campo in ("desde", "hasta"):
        if error := error_de_fecha(valores[campo]):
            errores[campo] = error
    desde, hasta = parsear_fecha(valores["desde"]), parsear_fecha(valores["hasta"])
    if desde and hasta and desde > hasta:
        errores["hasta"] = ("sim.periodo_invertido", {})

    if errores:
        return ErroresConsulta(por_campo=errores, valores=valores)
    return ConsultaSimulacion(
        numeros=tuple(numeros), desde=desde, hasta=hasta, pagina=_primero(parametros, "pagina")
    )


def simular(
    combinacion: Numeros,
    sorteos: Iterable,
    desde: date | None = None,
    hasta: date | None = None,
) -> Simulacion:
    """[006] R-01, R-06, RN-03, RN-04, RN-05, RN-12, RN-13, FR-007, FR-009: la combinación
    contra cada sorteo.

    ``sorteos``: los considerados, con ``numero``, ``fecha`` y ``datos`` (``DatosConcurso``), como
    ``resultados.consultas.SorteoPublico``. Cada sorteo se evalúa con ``comparar_jugada`` (una
    sola evaluación, RN-02) y se aplica la regla de inclusión de data-model § 5: cada
    ``CON_PREMIO`` es un renglón, salvo el de una categoría vacante (RN-12, AC-2.14); cada
    ``PENDIENTE_DETERMINACION`` suma a ``pendientes_determinacion`` (RN-13, AC-2.12); el aviso
    de revisión marca ``en_revision`` (RN-05, AC-2.7); lo demás se ignora. Orden: fecha y número
    descendentes y, dentro del sorteo, ``ORDEN_MODALIDADES`` (AC-1.3). Período: el pedido o, sin
    él, la fecha del primer y del último sorteo considerado (AC-4.2, AC-4.3). Ningún importe se
    suma (RN-04).
    """
    sorteos = list(sorteos)
    premios = []
    pendientes = 0
    for sorteo in sorteos:
        for r in comparar_jugada(combinacion, sorteo.datos):
            if r.resultado_premio is ResultadoPremio.PENDIENTE_DETERMINACION:
                pendientes += 1
            elif r.resultado_premio is ResultadoPremio.CON_PREMIO and not _vacante(r, sorteo.datos):
                premios.append(
                    PremioSimulado(
                        concurso=sorteo.numero,
                        fecha=sorteo.fecha,
                        modalidad=r.modalidad,
                        aciertos=r.aciertos,
                        categoria=r.categoria,
                        importe=r.importe,
                        importe_pendiente=r.importe_pendiente,
                        en_revision=AVISO_EN_REVISION in r.avisos,
                    )
                )
    premios.sort(key=lambda p: ORDEN_MODALIDADES.index(p.modalidad))
    premios.sort(key=lambda p: (p.fecha, p.concurso), reverse=True)
    por_modalidad = tuple(
        (m, n) for m in ORDEN_MODALIDADES if (n := sum(p.modalidad is m for p in premios))
    )
    fechas = [s.fecha for s in sorteos]
    return Simulacion(
        combinacion_ordenada=tuple(sorted(combinacion)),
        periodo_desde=desde or min(fechas, default=None),
        periodo_hasta=hasta or max(fechas, default=None),
        sorteos_considerados=len(sorteos),
        premios=tuple(premios),
        premios_por_modalidad=por_modalidad,
        pendientes_determinacion=pendientes,
    )


def _vacante(r: ResultadoModalidad, datos: DatosConcurso) -> bool:
    """[006] RN-12, AC-2.14: con premios publicados, la categoría alcanzada tuvo 0 ganadores o
    importe individual $ 0,00. Sin premios publicados (o sin la categoría) no consta: no es
    vacante y el renglón va con ``importe_pendiente`` (AC-2.5)."""
    premios = datos.bloque_premios(r.modalidad)
    categoria = premios.categoria(r.codigo_categoria) if premios.estado.publicado else None
    return categoria is not None and (categoria.ganadores == 0 or categoria.importe_individual == 0)
