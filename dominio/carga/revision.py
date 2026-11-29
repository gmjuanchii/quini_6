"""[004] AC-1.2, RN-17, contracts/carga.md § 3.6 y § 3.7: revisión de un archivo y del lote (T037).

``revisar_archivo`` arma la ``RevisionArchivo`` (conteos, errores, advertencias y el resultado por
sorteo) a partir de la lectura, la interpretación y los planes; la misma forma sirve de
``ResultadoArchivo`` al procesar el archivo. ``revisar_lote`` agrega la advertencia "El sorteo N
figura también en <archivo>" en cada archivo involucrado.
"""

from __future__ import annotations

from dataclasses import replace

from dominio.carga.interpretacion import interpretar
from dominio.carga.lectura import leer_archivo
from dominio.carga.planificacion import planificar
from dominio.carga.tipos import (
    ArchivoIlegible,
    ArchivoLeido,
    AvisoCarga,
    EstadoSorteoActual,
    PlanSorteo,
    ResultadoArchivoCarga,
    ResultadoSorteo,
    RevisionArchivo,
    SorteoArchivo,
    SorteoDetalle,
)
from dominio.mensajes import mensaje

#: La advertencia del lote es de la revisión previa: no cambia el resultado del archivo, que se
#: procesa solo (RN-17).
AVISO_LOTE = "SORTEO_EN_OTRO_ARCHIVO"


def resultado_de(revision: RevisionArchivo) -> ResultadoArchivoCarga:
    """§ 3.6: "Cargado con advertencias" si hay errores de fila, advertencias o sorteos que no se
    cargan; "Cargado" en todo lo demás, incluido un archivo con todos sus sorteos "Sin cambios"."""
    if revision.motivo_codigo:
        return ResultadoArchivoCarga.NO_SE_PUDO_CARGAR
    advertencias = [a for a in revision.advertencias if a.codigo != AVISO_LOTE]
    if revision.errores or advertencias or revision.no_cargar:
        return ResultadoArchivoCarga.CARGADO_CON_ADVERTENCIAS
    return ResultadoArchivoCarga.CARGADO


def ilegible(nombre: str, leido: ArchivoIlegible) -> RevisionArchivo:
    return RevisionArchivo(
        nombre=nombre,
        version=leido.version.value if leido.version else "",
        filas=leido.total_filas,
        errores=leido.errores,
        resultado=ResultadoArchivoCarga.NO_SE_PUDO_CARGAR,
        motivo_codigo=leido.codigo,
        motivo_texto=leido.texto,
    )


def revisar_archivo(
    nombre: str,
    leido: ArchivoLeido | ArchivoIlegible,
    sorteos: list[SorteoArchivo],
    planes: list[PlanSorteo],
) -> RevisionArchivo:
    if isinstance(leido, ArchivoIlegible):
        return ilegible(nombre, leido)
    conteo = {r: 0 for r in ResultadoSorteo}
    for plan in planes:
        conteo[plan.resultado] += 1
    errores = sorted(
        [*leido.errores, *(e for s in sorteos for e in s.errores)], key=lambda e: e.fila
    )
    advertencias: list[AvisoCarga] = []
    for sorteo, plan in zip(sorteos, planes, strict=True):
        for aviso in (*sorteo.advertencias, *plan.advertencias):
            if aviso not in advertencias:
                advertencias.append(aviso)
    revision = RevisionArchivo(
        nombre=nombre,
        version=leido.version.value,
        filas=leido.total_filas,
        sorteos=len(sorteos),
        crear=conteo[ResultadoSorteo.CREAR],
        reemplazar=conteo[ResultadoSorteo.REEMPLAZAR],
        sin_cambios=conteo[ResultadoSorteo.SIN_CAMBIOS],
        no_cargar=conteo[ResultadoSorteo.NO_CARGAR],
        errores=tuple(errores),
        advertencias=tuple(advertencias),
        sorteos_detalle=tuple(SorteoDetalle(p.numero, p.resultado, p.motivo) for p in planes),
    )
    return replace(revision, resultado=resultado_de(revision))


def revisar_lote(revisiones: list[RevisionArchivo]) -> list[RevisionArchivo]:
    """RN-17: en cada archivo, "El sorteo N figura también en <archivo>" por cada otro archivo
    del lote que trae el mismo sorteo."""
    resultado = []
    for i, revision in enumerate(revisiones):
        avisos = list(revision.advertencias)
        for numero in revision.numeros_sorteo:
            for j, otra in enumerate(revisiones):
                if j != i and numero in otra.numeros_sorteo:
                    avisos.append(
                        AvisoCarga(
                            AVISO_LOTE,
                            mensaje("carga.sorteo_en_otro_archivo", n=numero, archivo=otra.nombre),
                            numero,
                        )
                    )
        resultado.append(replace(revision, advertencias=tuple(avisos)))
    return resultado


def leer_e_interpretar(
    nombre: str, contenido: bytes
) -> tuple[ArchivoLeido | ArchivoIlegible, list[SorteoArchivo]]:
    leido = leer_archivo(nombre, contenido)
    if isinstance(leido, ArchivoIlegible):
        return leido, []
    return leido, interpretar(leido.filas)


def revisar(
    nombre: str,
    leido: ArchivoLeido | ArchivoIlegible,
    sorteos: list[SorteoArchivo],
    actuales: dict[int, EstadoSorteoActual],
) -> tuple[RevisionArchivo, list[PlanSorteo]]:
    """Lectura ya hecha → planes contra la instantánea ``actuales`` → revisión del archivo."""
    planes = [planificar(s, actuales.get(s.numero), nombre) for s in sorteos]
    return revisar_archivo(nombre, leido, sorteos, planes), planes
