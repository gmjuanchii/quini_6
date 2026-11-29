"""[004] Operaciones de la carga de archivos (T041 a T043).

- ``subir``: guarda la carga En revisión con cada archivo tal como llegó y su revisión previa,
  calculada con ``dominio.carga`` contra una instantánea del estado. **Nada se escribe en
  ``resultados``** (FR-007, R-06).
- ``confirmar``: transición idempotente En revisión → En curso (AC-1.10, RN-16).
- ``procesar_carga`` / ``procesar_archivo``: lo que hace el trabajador ``procesar_cargas``: un
  archivo por transacción, decidido con el estado de ese momento (R-07, R-08). Las escrituras
  sobre resultados pasan solo por ``resultados.servicios`` (R-01).
- ``descartar_vencidas``: elimina las revisiones de más de 60 minutos (FR-015).

Los errores se devuelven como valores (``ErrorCarga``, ``ErrorLimite``).
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from datetime import datetime

from django.db import transaction
from django.utils import timezone

from cargas import consultas
from cargas.models import VIGENCIA_REVISION, ArchivoCargado, Carga
from cuentas.models import Usuario
from dominio.carga.limites import ErrorLimite, verificar_lote
from dominio.carga.planificacion import planificar
from dominio.carga.revision import leer_e_interpretar, revisar, revisar_archivo, revisar_lote
from dominio.carga.tipos import (
    ArchivoIlegible,
    PlanSorteo,
    ResultadoArchivoCarga,
    ResultadoSorteo,
    SorteoArchivo,
    a_json,
)
from dominio.mensajes import mensaje
from dominio.tipos import Modalidad
from resultados import servicios as resultados
from resultados.models import ModalidadConcurso

registro = logging.getLogger(__name__)

#: Motivo de un archivo que falló por un error inesperado (se registra y se sigue, FR-009).
ERROR_INESPERADO = "ERROR_INESPERADO"


@dataclass(frozen=True)
class ErrorCarga:
    clave: str
    texto: str


def resumen_sesion(session_key: str | None) -> str:
    """[004] R-06: SHA-256 de la clave de sesión (nunca se guarda la clave)."""
    return hashlib.sha256((session_key or "").encode("utf-8")).hexdigest()


def nombre_seguro(nombre: str) -> str:
    """[004] R-14: sin componentes de ruta (``/`` y ``\\``), recortado a 255 caracteres."""
    base = (nombre or "").replace("\\", "/").rsplit("/", 1)[-1].strip()
    return (base or "archivo")[:255]


def descartar_vencidas(ahora: datetime | None = None) -> int:
    """FR-015, R-06: las revisiones sin confirmar de más de 60 minutos se eliminan con sus
    archivos. Una carga confirmada nunca vence."""
    ahora = ahora or timezone.now()
    borradas, _ = Carga.objects.filter(
        estado=Carga.Estado.EN_REVISION, vence_en__lte=ahora
    ).delete()
    return borradas


def subir(usuario, sesion: str, archivos) -> Carga | ErrorLimite:
    """[004] FR-006, FR-007, FR-016, R-06, R-13, R-14. ``archivos``: los ``UploadedFile`` en el
    orden de selección. Con un límite excedido no se guarda nada (AC-1.11)."""
    descartar_vencidas()
    nombres = [nombre_seguro(a.name) for a in archivos]
    error = verificar_lote([(n, a.size) for n, a in zip(nombres, archivos, strict=True)])
    if error is not None:
        return error
    contenidos = [b"".join(a.chunks()) for a in archivos]
    lecturas = [leer_e_interpretar(n, c) for n, c in zip(nombres, contenidos, strict=True)]
    numeros = {s.numero for _, sorteos in lecturas for s in sorteos}
    actuales = consultas.instantanea(numeros)
    revisiones = revisar_lote(
        [
            revisar(n, leido, sorteos, actuales)[0]
            for n, (leido, sorteos) in zip(nombres, lecturas, strict=True)
        ]
    )
    ahora = timezone.now()
    with transaction.atomic():
        carga = Carga.objects.create(
            creada_por=usuario,
            creada_en=ahora,
            vence_en=ahora + VIGENCIA_REVISION,
            sesion=sesion,
        )
        for orden, (nombre, contenido, revision) in enumerate(
            zip(nombres, contenidos, revisiones, strict=True), start=1
        ):
            ArchivoCargado.objects.create(
                carga=carga,
                orden=orden,
                nombre=nombre,
                tamano=len(contenido),
                contenido=contenido,
                version_contrato=revision.version,
                filas=revision.filas,
                sorteos=revision.sorteos,
                revision=a_json(revision),
            )
    return carga


def confirmar(usuario, carga: Carga) -> Carga | ErrorCarga:
    """[004] FR-009, FR-014, AC-1.10: En revisión → En curso. Repetir no cambia nada; una revisión
    vencida se elimina y responde ``carga.revision_vencida``."""
    with transaction.atomic():
        carga = Carga.objects.select_for_update().filter(pk=carga.pk).first()
        if carga is None:
            return ErrorCarga("carga.revision_vencida", mensaje("carga.revision_vencida"))
        if carga.estado != Carga.Estado.EN_REVISION:
            return carga
        ahora = timezone.now()
        if carga.vence_en <= ahora:
            carga.delete()
            return ErrorCarga("carga.revision_vencida", mensaje("carga.revision_vencida"))
        carga.estado = Carga.Estado.EN_CURSO
        carga.confirmada_por = usuario
        carga.confirmada_en = ahora
        carga.sesion = ""
        carga.save(update_fields=["estado", "confirmada_por", "confirmada_en", "sesion"])
    return carga


# --- Procesamiento (trabajador procesar_cargas) ----------------------------------------------


def _modalidades(numero: int, bloquear: bool) -> dict[Modalidad, ModalidadConcurso]:
    consulta = ModalidadConcurso.objects.filter(concurso__numero=numero).select_related("concurso")
    if bloquear:
        consulta = consulta.select_for_update()
    return {Modalidad(mc.modalidad): mc for mc in consulta}


def _escribir(autor, archivo: ArchivoCargado, plan: PlanSorteo, existe: bool) -> None:
    if plan.resultado in (ResultadoSorteo.NO_CARGAR, ResultadoSorteo.SIN_CAMBIOS):
        return
    if not existe:
        resultados.crear_concurso_desde_archivo(
            autor,
            plan.numero,
            plan.fecha,
            plan.modalidades_a_crear,
            resultados.origen_de_archivo(archivo),
        )
    modalidades = _modalidades(plan.numero, bloquear=False)
    for bloque in plan.bloques:
        if bloque.escribe:
            resultados.cargar_bloque_desde_archivo(
                autor,
                modalidades[bloque.modalidad],
                bloque.bloque,
                bloque,
                archivo,
                plan.metadatos_sorteo,
            )


def _aplicar_sorteo(autor, archivo: ArchivoCargado, sorteo: SorteoArchivo) -> PlanSorteo:
    """[004] R-08: el sorteo existente se bloquea (``select_for_update`` sobre sus modalidades) y
    se planifica con el estado de ese momento; un sorteo nuevo que otra operación creó en el medio
    se vuelve a planificar como existente dentro del ``savepoint``."""
    _modalidades(sorteo.numero, bloquear=True)
    actual = consultas.instantanea({sorteo.numero}).get(sorteo.numero)
    plan = planificar(sorteo, actual, archivo.nombre)
    try:
        with transaction.atomic():
            _escribir(autor, archivo, plan, existe=actual is not None)
    except resultados.ConcursoDuplicado:
        _modalidades(sorteo.numero, bloquear=True)
        actual = consultas.instantanea({sorteo.numero}).get(sorteo.numero)
        plan = planificar(sorteo, actual, archivo.nombre)
        with transaction.atomic():
            _escribir(autor, archivo, plan, existe=actual is not None)
    return plan


def _marcar(archivo: ArchivoCargado, resultado: str, motivo: str, detalle: dict) -> None:
    archivo.resultado = resultado
    archivo.motivo = motivo
    archivo.detalle = detalle
    archivo.procesado_en = timezone.now()
    archivo.save(
        update_fields=[
            "resultado",
            "motivo",
            "detalle",
            "version_contrato",
            "filas",
            "sorteos",
            "procesado_en",
        ]
    )


def _sin_permiso(carga: Carga, desde: int) -> None:
    """[004] R-08, P-03: ese archivo y los siguientes "No se pudo cargar"."""
    texto = mensaje("carga.motivo_sin_permiso")
    for archivo in carga.archivos.filter(
        resultado=ArchivoCargado.Resultado.PENDIENTE, orden__gte=desde
    ).order_by("orden"):
        detalle = {
            **(archivo.revision or {}),
            "resultado": ResultadoArchivoCarga.NO_SE_PUDO_CARGAR.value,
            "motivo_codigo": "SIN_PERMISO",
            "motivo_texto": texto,
            "advertencias": [],
            "errores": [],
            "sorteos_detalle": [],
            "crear": 0,
            "reemplazar": 0,
            "sin_cambios": 0,
            "no_cargar": 0,
        }
        _marcar(archivo, ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR, "SIN_PERMISO", detalle)


def _procesar(archivo: ArchivoCargado) -> bool:
    """Una transacción: o se aplica el archivo entero o nada. ``False`` si la cuenta que confirmó
    ya no es administradora (la carga termina)."""
    carga = archivo.carga
    with transaction.atomic():
        autor = Usuario.objects.select_for_update().get(pk=carga.confirmada_por_id)
        if not autor.es_administrador:
            _sin_permiso(carga, archivo.orden)
            return False
        leido, sorteos = leer_e_interpretar(archivo.nombre, bytes(archivo.contenido))
        if isinstance(leido, ArchivoIlegible):
            revision = revisar_archivo(archivo.nombre, leido, [], [])
        else:
            planes = [_aplicar_sorteo(autor, archivo, s) for s in sorteos]
            revision = revisar_archivo(archivo.nombre, leido, sorteos, planes)
        archivo.version_contrato = revision.version
        archivo.filas = revision.filas
        archivo.sorteos = revision.sorteos
        _marcar(archivo, revision.resultado.value, revision.motivo_codigo, a_json(revision))
    return True


def procesar_archivo(archivo: ArchivoCargado) -> bool:
    """[004] R-07, R-08, FR-009: procesa un archivo; un fallo inesperado no deja nada escrito
    (se deshace su transacción), se registra en el archivo y se sigue con el siguiente."""
    try:
        return _procesar(archivo)
    except Exception:
        registro.exception(
            "Carga %s, archivo %s: error inesperado", archivo.carga_id, archivo.orden
        )
        archivo.refresh_from_db()
        texto = mensaje("motivo.error_inesperado")
        detalle = {
            **(archivo.revision or {}),
            "resultado": ResultadoArchivoCarga.NO_SE_PUDO_CARGAR.value,
            "motivo_codigo": ERROR_INESPERADO,
            "motivo_texto": texto,
        }
        _marcar(archivo, ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR, ERROR_INESPERADO, detalle)
        return True


def procesar_carga(carga: Carga, informar=None) -> Carga:
    """[004] R-07, RN-17: los archivos pendientes por ``orden``; al terminar el último, la carga
    pasa a Terminada. ``informar(archivo)`` se llama con cada archivo procesado."""
    while True:
        archivo = (
            carga.archivos.filter(resultado=ArchivoCargado.Resultado.PENDIENTE)
            .order_by("orden")
            .first()
        )
        if archivo is None:
            break
        antes = set(carga.archivos.filter(procesado_en__isnull=False).values_list("pk", flat=True))
        sigue = procesar_archivo(archivo)
        if informar is not None:
            nuevos = carga.archivos.filter(procesado_en__isnull=False).exclude(pk__in=antes)
            for procesado in nuevos.order_by("orden"):
                informar(procesado)
        if not sigue:
            break
    Carga.objects.filter(pk=carga.pk, estado=Carga.Estado.EN_CURSO).update(
        estado=Carga.Estado.TERMINADA, finalizada_en=timezone.now()
    )
    carga.refresh_from_db()
    return carga


def cargas_pendientes():
    """[004] contracts/comandos.md: las cargas En curso por orden de confirmación."""
    return Carga.objects.filter(estado=Carga.Estado.EN_CURSO).order_by("confirmada_en", "id")
