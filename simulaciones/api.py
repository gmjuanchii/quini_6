"""[006] Simulación en la API v1 (R-09, contracts/api.md).

Delgada sobre ``dominio/simulacion.py``, con la misma lectura que la vista HTML (``leer_consulta``,
``datos_publicados``, ``simular``, ``paginar``): el formulario y la dirección dan los mismos
mensajes (RN-08, AC-3.6). Sin escrituras ni avisos de sesión (RN-09); ningún campo suma importes
(RN-04).
"""

from __future__ import annotations

from datetime import date

from ninja import Router, Schema

from dominio.simulacion import ErroresConsulta, leer_consulta
from quini6.api_base import ProblemaAPI, error_de_campo, nivel
from simulaciones.views import simular_consulta

router = Router(tags=["Simulación"])


class ConsultaSimulada(Schema):
    numeros: list[int]
    combinacion: list[int]
    desde: date | None
    hasta: date | None


class PremiosModalidadSimulada(Schema):
    modalidad: str
    modalidad_nombre: str
    cantidad: int


class ResumenSimulacion(Schema):
    periodo_desde: date | None
    periodo_hasta: date | None
    sorteos_considerados: int
    total_premios: int
    premios_por_modalidad: list[PremiosModalidadSimulada]
    pendientes_determinacion: int


class PremioSimulado(Schema):
    concurso: int
    fecha: date
    modalidad: str
    modalidad_nombre: str
    aciertos: int
    categoria: str
    importe: str | None
    importe_pendiente: bool
    en_revision: bool


class PaginaPremiosSimulados(Schema):
    elementos: list[PremioSimulado]
    pagina: int
    paginas: int
    total: int
    desde: int
    hasta: int


class SimulacionResultado(Schema):
    consulta: ConsultaSimulada | None
    resumen: ResumenSimulacion | None
    premios: PaginaPremiosSimulados | None


@router.get("/simulacion/", response=SimulacionResultado)
@nivel("P")
def simular_combinacion(
    request,
    n1: str | None = None,
    n2: str | None = None,
    n3: str | None = None,
    n4: str | None = None,
    n5: str | None = None,
    n6: str | None = None,
    desde: str | None = None,
    hasta: str | None = None,
    pagina: str | None = None,
):
    """[006] HU-01, R-05, R-09, AC-1.1, AC-1.8, AC-1.10, AC-3.6. Los parámetros se declaran para
    el contrato; se leen de ``request.GET`` porque la ausencia de ``n1``…``n6`` significa "sin
    consulta" y un parámetro repetido vale por el primero (R-05)."""
    consulta = leer_consulta(request.GET)
    if consulta is None:
        return {"consulta": None, "resumen": None, "premios": None}
    if isinstance(consulta, ErroresConsulta):
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[
                error_de_campo(campo, clave, **valores)
                for campo, (clave, valores) in consulta.por_campo.items()
            ],
        )
    simulacion, pagina_premios = simular_consulta(consulta)
    return {
        "consulta": {
            "numeros": list(consulta.numeros),
            "combinacion": list(simulacion.combinacion_ordenada),
            "desde": consulta.desde,
            "hasta": consulta.hasta,
        },
        "resumen": {
            "periodo_desde": simulacion.periodo_desde,
            "periodo_hasta": simulacion.periodo_hasta,
            "sorteos_considerados": simulacion.sorteos_considerados,
            "total_premios": simulacion.total_premios,
            "premios_por_modalidad": [
                {"modalidad": m.value, "modalidad_nombre": m.nombre, "cantidad": n}
                for m, n in simulacion.premios_por_modalidad
            ],
            "pendientes_determinacion": simulacion.pendientes_determinacion,
        },
        "premios": {
            "elementos": [
                {
                    "concurso": p.concurso,
                    "fecha": p.fecha,
                    "modalidad": p.modalidad.value,
                    "modalidad_nombre": p.modalidad.nombre,
                    "aciertos": p.aciertos,
                    "categoria": p.categoria,
                    "importe": None if p.importe is None else str(p.importe),
                    "importe_pendiente": p.importe_pendiente,
                    "en_revision": p.en_revision,
                }
                for p in pagina_premios.elementos
            ],
            "pagina": pagina_premios.pagina,
            "paginas": pagina_premios.paginas,
            "total": pagina_premios.total,
            "desde": pagina_premios.desde,
            "hasta": pagina_premios.hasta,
        },
    }
