"""[004] Cargas en la API v1 (contracts/api.md § 2 "Cargas" y § 3, T051, T114).

Operaciones delgadas con los mismos datos, permisos y textos que las vistas HTML de
``cargas/views.py``. Todas de nivel A. La descarga de un archivo no está en la API: es la ruta HTML
``/administracion/cargas/{id}/archivos/{orden}/``, que siempre atiende Django.
"""

from __future__ import annotations

from ninja import File, Router, Schema, Status, UploadedFile

from cargas import consultas, servicios
from cargas.models import ArchivoCargado, Carga
from cargas.views import _sesion, limites, titulo_carga
from dominio.mensajes import mensaje
from quini6 import idempotencia
from quini6.api_base import FechaHora, ProblemaAPI, error_de_campo, nivel

router = Router(tags=["Cargas"])

#: Campo ``archivos`` del multipart (repetido); opcional para responder ``carga.falta_archivo``.
ARCHIVOS = File(default=None)


# -- Esquemas (contracts/api.md § 3; nombres que no se repiten en otros módulos) -------------


class LimitesCarga(Schema):
    archivos: int
    bytes_archivo: int
    bytes_lote: int


class CargaArchivoResumen(Schema):
    orden: int
    nombre: str
    resultado: str
    resultado_texto: str
    motivo_texto: str | None


class CargaResumen(Schema):
    id: int
    estado: str
    estado_texto: str
    titulo: str
    creada_en: FechaHora
    creada_por: str
    archivos: list[CargaArchivoResumen]


class PaginaCargas(Schema):
    elementos: list[CargaResumen]
    pagina: int
    paginas: int
    total: int
    tiene_anterior: bool
    tiene_siguiente: bool
    limites: LimitesCarga
    # [005] contracts/api.md § 2.6 (T099): posición del primero y del último (0 sin elementos).
    desde: int = 0
    hasta: int = 0


class ErrorFilaDTO(Schema):
    fila: int
    columna: str | None
    codigo: str
    texto: str


class PaginaErroresFila(Schema):
    elementos: list[ErrorFilaDTO]
    pagina: int
    paginas: int
    total: int
    tiene_anterior: bool
    tiene_siguiente: bool


class AvisoCargaDTO(Schema):
    codigo: str
    texto: str
    sorteo: int | None
    fila: int | None


class SorteoCargaDTO(Schema):
    numero: int
    resultado: str
    resultado_texto: str
    motivo_texto: str | None


class ArchivoRevisionDTO(Schema):
    orden: int
    nombre: str
    tamano: int
    version_contrato: str
    filas: int | None
    sorteos: int | None
    crear: int
    reemplazar: int
    sin_cambios: int
    no_cargar: int
    legible: bool
    motivo_texto: str | None
    insignia_texto: str
    insignia_variante: str
    errores: PaginaErroresFila
    advertencias: list[AvisoCargaDTO]
    sorteos_detalle: list[SorteoCargaDTO]


class ArchivoResultadoDTO(ArchivoRevisionDTO):
    resultado: str
    resultado_texto: str
    descarga: str
    procesado_en: FechaHora


class AvanceCarga(Schema):
    procesados: int
    total: int


class CargaDetalle(CargaResumen):
    vence_en: FechaHora | None
    avance: AvanceCarga | None
    archivos: list[ArchivoResultadoDTO | ArchivoRevisionDTO]


# -- Conversión ------------------------------------------------------------------------------


def _resultado_texto(archivo: ArchivoCargado) -> str:
    if archivo.resultado == ArchivoCargado.Resultado.PENDIENTE:
        return mensaje("carga.estado_en_revision")
    return consultas.insignia(archivo.resultado)["texto"]


def _motivo_texto(archivo: ArchivoCargado) -> str | None:
    datos = archivo.detalle or archivo.revision or {}
    return datos.get("motivo_texto") or None


def resumen_dto(carga: Carga) -> dict:
    return {
        "id": carga.pk,
        "estado": carga.estado,
        "estado_texto": mensaje(consultas.TEXTOS_ESTADO[carga.estado]),
        "titulo": titulo_carga(carga),
        "creada_en": carga.creada_en,
        "creada_por": carga.creada_por.email,
        "archivos": [
            {
                "orden": a.orden,
                "nombre": a.nombre,
                "resultado": a.resultado,
                "resultado_texto": _resultado_texto(a),
                "motivo_texto": _motivo_texto(a),
            }
            for a in carga.archivos.order_by("orden")
        ],
    }


def _pagina(pagina) -> dict:
    return {
        "elementos": [
            {"fila": e.fila, "columna": e.columna, "codigo": e.codigo, "texto": e.texto}
            for e in pagina.elementos
        ],
        "pagina": pagina.pagina,
        "paginas": pagina.paginas,
        "total": pagina.total,
        "tiene_anterior": pagina.tiene_anterior,
        "tiene_siguiente": pagina.tiene_siguiente,
    }


def _archivo_dto(vista: consultas.ArchivoVista) -> dict:
    revision = vista.revision
    archivo = vista.archivo
    datos = {
        "orden": archivo.orden,
        "nombre": archivo.nombre,
        "tamano": archivo.tamano,
        "version_contrato": revision.version,
        "filas": revision.filas,
        "sorteos": revision.sorteos,
        "crear": revision.crear,
        "reemplazar": revision.reemplazar,
        "sin_cambios": revision.sin_cambios,
        "no_cargar": revision.no_cargar,
        "legible": revision.legible,
        "motivo_texto": revision.motivo_texto or None,
        "insignia_texto": vista.insignia["texto"],
        "insignia_variante": vista.insignia["variante"],
        "errores": _pagina(vista.errores),
        "advertencias": [
            {"codigo": a.codigo, "texto": a.texto, "sorteo": a.sorteo, "fila": a.fila}
            for a in revision.advertencias
        ],
        "sorteos_detalle": [
            {
                "numero": s.numero,
                "resultado": s.resultado.value,
                "resultado_texto": consultas.texto_sorteo(s.resultado, vista.procesado),
                "motivo_texto": s.motivo,
            }
            for s in revision.sorteos_detalle
        ],
    }
    if vista.procesado:
        datos.update(
            resultado=archivo.resultado,
            resultado_texto=vista.insignia["texto"],
            descarga=vista.descarga,
            procesado_en=archivo.procesado_en,
        )
    return datos


def detalle_dto(carga: Carga, archivo: str | None = None, pagina: str | None = None) -> dict:
    datos = consultas.detalle_carga(carga, archivo, pagina)
    return {
        **resumen_dto(carga),
        "vence_en": carga.vence_en if carga.estado == Carga.Estado.EN_REVISION else None,
        "avance": datos["avance"] if carga.estado == Carga.Estado.EN_CURSO else None,
        "archivos": [_archivo_dto(v) for v in datos["archivos"]],
    }


def _no_existe() -> ProblemaAPI:
    return ProblemaAPI(404, "carga.revision_vencida", tipo="no-encontrado")


def _obtener(request, id: int) -> Carga:
    carga = consultas.carga_de_sesion(id, _sesion(request))
    if carga is None:
        raise _no_existe()
    return carga


# -- Operaciones ---------------------------------------------------------------------------


@router.get("/admin/cargas/", response=PaginaCargas)
@nivel("A")
def listar(request, pagina: str = "1"):
    """[004] AC-5.4: cargas confirmadas, de la más reciente a la más antigua, y los límites."""
    servicios.descartar_vencidas()
    resultado = consultas.listar_cargas(pagina)
    return {
        "elementos": [resumen_dto(c) for c in resultado.elementos],
        "pagina": resultado.pagina,
        "paginas": resultado.paginas,
        "total": resultado.total,
        "desde": resultado.desde,
        "hasta": resultado.hasta,
        "tiene_anterior": resultado.tiene_anterior,
        "tiene_siguiente": resultado.tiene_siguiente,
        "limites": limites(),
    }


@router.post("/admin/cargas/", response={201: CargaDetalle})
@nivel("A")
def subir(request, archivos: list[UploadedFile] = ARCHIVOS):
    """[004] FR-006, FR-007, FR-016, AC-1.11: multipart con el campo ``archivos`` repetido →
    201 En revisión; 422 por campo ``archivos``. ⟳ ``Idempotency-Key``. El 413 por cuerpo
    excedido lo responde ``quini6.limite_cuerpo`` antes de leerlo."""
    clave, anterior = idempotencia.anterior_api(request, "carga.subir")
    if anterior is not None:
        carga = Carga.objects.filter(pk=int(anterior["resultado"])).first()
        if carga is not None:
            return Status(201, detalle_dto(carga))
    resultado = servicios.subir(request.user, _sesion(request), list(archivos or []))
    if not isinstance(resultado, Carga):
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo("archivos", resultado.clave, **resultado.valores)],
        )
    if clave is not None:
        idempotencia.registrar(request, clave, "carga.subir", str(resultado.pk))
    return Status(201, detalle_dto(resultado))


@router.get("/admin/cargas/{id}/", response=CargaDetalle)
@nivel("A")
def detalle(request, id: int, archivo: str = "", pagina: str = "1"):
    """[004] FR-007, FR-017: revisión previa, avance o resumen final. 404 si no existe, venció o
    es de otra sesión (R-06)."""
    return detalle_dto(_obtener(request, id), archivo or None, pagina)


@router.post("/admin/cargas/{id}/confirmar/", response={200: CargaDetalle, 202: CargaDetalle})
@nivel("A")
def confirmar(request, id: int):
    """[004] FR-009, FR-014, AC-1.10: 202 En curso; repetir → 200 el mismo ``CargaDetalle``;
    404 ``carga.revision_vencida`` (Next.js agrega el aviso con ``…/cargas/avisar/``). ⟳"""
    clave, anterior = idempotencia.anterior_api(request, "carga.confirmar")
    carga = consultas.carga_de_sesion(id, _sesion(request))
    if carga is None:
        raise _no_existe()
    if anterior is not None or carga.estado != Carga.Estado.EN_REVISION:
        return Status(200, detalle_dto(carga))
    resultado = servicios.confirmar(request.user, carga)
    if isinstance(resultado, servicios.ErrorCarga):
        raise _no_existe()
    if clave is not None:
        idempotencia.registrar(request, clave, "carga.confirmar", str(resultado.pk))
    return Status(202, detalle_dto(resultado))
