"""Administración de sorteos en la API v1 ([003] contracts/api.md § "Administración de sorteos",
pantalla 6, T207).

Una operación por cada vista de ``resultados/urls_admin.py``, todas de nivel A, con los mismos
formularios (``resultados/forms.py``), servicios (``resultados/servicios.py``) y avisos que las
vistas HTML (FR-043). Los formularios se describen campo por campo desde el propio formulario de
Django (``FormularioDTO``): la pantalla de Next.js muestra los mismos rótulos, opciones y valores, y
la validación la repite siempre Django (NFR-009).
"""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from django import forms
from django.contrib import messages
from django.http import QueryDict
from ninja import Router, Schema, Status

from dominio.mensajes import mensaje
from dominio.tipos import EstadoBloque, Modalidad, nombre_categoria
from quini6 import idempotencia
from quini6.api_base import (
    FechaHora,
    FiltroAplicadoDTO,
    ProblemaAPI,
    a_filtros_aplicados_dto,
    nivel,
)
from resultados import consultas, servicios
from resultados.forms import (
    ConcursoForm,
    CorreccionForm,
    MotivoForm,
    NumerosForm,
    PremiosForm,
    PublicarForm,
)
from resultados.models import Concurso
from resultados.templatetags.cambios import valor_cambio
from resultados.views_admin import (
    CLASE_ESTADO,
    NOMBRE_BLOQUE,
    TEXTO_ESTADO_ADMIN,
    _fuente_inicial,
)

router = Router(tags=["Administración de sorteos"])

NUMEROS, PREMIOS = consultas.NUMEROS, consultas.PREMIOS
BASE_HTML = "/administracion/concursos"


# -- DTO ----------------------------------------------------------------------------------------


class Opcion(Schema):
    valor: str
    texto: str


class CampoFormulario(Schema):
    nombre: str
    etiqueta: str
    tipo: str  # text | date | textarea | select | checkbox | checkbox-multiple
    valor: str | list[str] | bool | None
    opciones: list[Opcion] = []
    ayuda: str | None = None
    requerido: bool = False
    errores: list[str] = []


class FilaPremios(Schema):
    codigo: str
    nombre: str
    campos: list[str]


class FormularioDTO(Schema):
    campos: list[CampoFormulario]
    filas: list[FilaPremios] = []
    errores: list[str] = []


class EstadoAdmin(Schema):
    codigo: str
    texto: str
    clase: str


class VersionVigente(Schema):
    publicada_en: FechaHora | None
    fuente_descripcion: str
    numeros: list[int]


class VersionTrabajo(Schema):
    estado: str
    es_correccion: bool
    actualizada_en: FechaHora | None
    numeros: list[int]
    motivo_observacion: str


class SorteoEnArchivoDTO(Schema):
    """[004] RN-10: el estado del sorteo tal como lo informa el archivo."""

    estado_texto: str
    motivos: list[str]
    combina_fuentes: bool
    sin_corroborar: bool


class DatoOrigenDTO(Schema):
    """[004] R-10, P-02: se omite si el valor del dato cambió a mano después de la carga."""

    clave: str
    rotulo: str
    procedencia: list[str]
    discrepancia: str | None
    observaciones: list[str]
    marcas: list[str]


class OrigenBloqueDTO(Schema):
    """[004] FR-018, AC-2.2, AC-5.3 (contracts/api.md § 3)."""

    archivo: str
    carga: int
    descarga: str | None
    cargado_en: FechaHora
    cargado_por: str
    version_contrato: str
    fuente_texto: str
    sorteo: SorteoEnArchivoDTO
    datos: list[DatoOrigenDTO]


class ComparacionDatoDTO(Schema):
    """[004] FR-019, AC-2.3: "Publicado vigente | Nuevo" por dato (textos ya formateados)."""

    clave: str
    rotulo: str
    publicado: str
    nuevo: str
    cambia: bool


class BloqueAdmin(Schema):
    bloque: str
    nombre: str
    estado: EstadoAdmin
    en_revision: bool
    motivo_revision: str
    correccion_en_preparacion: bool
    vigente: VersionVigente | None
    trabajo: VersionTrabajo | None
    acciones: list[str]
    origen: OrigenBloqueDTO | None = None  # [004] FR-018
    comparacion: list[ComparacionDatoDTO] | None = None  # [004] FR-019
    # [005] AC-6.2, contracts/api.md § 2.5: la versión en trabajo se puede publicar ahora (la misma
    # evaluación por bloque que la publicación, [004] RN-22); falso en las filas del listado.
    listo_para_avanzar: bool = False


class ModalidadAdmin(Schema):
    slug: str
    nombre: str
    tiene_extraccion_propia: bool


class FilaAdmin(Schema):
    modalidad: ModalidadAdmin
    bloques: list[BloqueAdmin]


class Completitud(Schema):
    codigo: str
    texto: str


class SorteoAdmin(Schema):
    numero: int
    fecha: date
    completitud: Completitud
    filas: list[FilaAdmin]


class RevisionSorteoDTO(Schema):
    """[004] contracts/api.md § 5.2: situación de revisión (RN-22), nunca guardada."""

    situacion: (
        str  # CON_ERRORES · PUBLICACION_INDIVIDUAL · CON_ADVERTENCIAS · LISTO · SIN_PENDIENTES
    )
    texto: str
    bloques: int
    clase: str
    icono: str


class PanelSorteo(SorteoAdmin):
    admite_jugadas: bool
    tiene_publicaciones: bool
    revision: RevisionSorteoDTO | None = None  # [004] AC-7.5 (agregado compatible)


class FiltrosSorteosDTO(Schema):
    """[004] § 5.2: filtros aplicados (todos nulos si no se aplican)."""

    anio: int | None = None
    numero_desde: int | None = None
    numero_hasta: int | None = None
    fecha_desde: date | None = None
    fecha_hasta: date | None = None
    estado: str | None = None
    revision: str | None = None
    aplicados: int = 0
    resumen_texto: str = ""  # [005] se conserva por compatibilidad; las pantallas no lo dibujan
    aplicados_lista: list[FiltroAplicadoDTO] = []  # [005] contracts/api.md § 2.2


class OpcionesFiltrosDTO(Schema):
    anios: list[int]
    estados: list[Opcion]
    revisiones: list[Opcion]


class ResumenModalidadesDTO(Schema):
    """[005] contracts/api.md § 2.1: resumen de una línea de la columna "Modalidad"."""

    texto: str
    tono: Literal["neutral", "warning"]


class SorteoListadoDTO(SorteoAdmin):
    """[004] § 5.2: ``SorteoAdmin`` + situación de revisión y acciones del menú ⋮; [005] AC-5.5:
    + ``resumen_modalidades`` (``filas`` se sigue entregando por compatibilidad)."""

    revision: RevisionSorteoDTO
    acciones: list[str]
    resumen_modalidades: ResumenModalidadesDTO


class PaginaSorteosAdmin(Schema):
    elementos: list[SorteoListadoDTO]
    pagina: int
    paginas: int
    total: int
    desde: int
    hasta: int
    tiene_anterior: bool
    tiene_siguiente: bool


class AvanceLoteDTO(Schema):
    procesados: int
    total: int


class LoteEnCursoDTO(Schema):
    """[004] AC-8.10: la publicación en curso que ve cualquier administrador."""

    id: int
    creada_por: str
    avance: AvanceLoteDTO
    href: str


class LoteTerminadoDTO(Schema):
    """[004] AC-8.10 (U1): aviso de una sola vez para quien inició el lote."""

    id: int
    texto: str
    href: str


class ListadoSorteosAdminDTO(Schema):
    filtros: FiltrosSorteosDTO
    opciones: OpcionesFiltrosDTO
    pagina: PaginaSorteosAdmin
    lote_en_curso: LoteEnCursoDTO | None = None
    lote_terminado: LoteTerminadoDTO | None = None


class ConteoModalidadDTO(Schema):
    modalidad: str
    modalidad_texto: str
    numeros: int
    premios: int


class ConteosLoteDTO(Schema):
    sorteos: int
    bloques: int
    correcciones: int
    con_advertencias: int
    fuera: int
    por_modalidad: list[ConteoModalidadDTO]


class BloqueFueraDTO(Schema):
    modalidad_texto: str
    bloque_texto: str
    motivos: list[str]


class SorteoFueraDTO(Schema):
    numero: int
    bloques: list[BloqueFueraDTO]


class PaginaSorteosFuera(Schema):
    elementos: list[SorteoFueraDTO]
    pagina: int
    paginas: int
    total: int
    tiene_anterior: bool
    tiene_siguiente: bool


class AdvertenciaLoteDTO(Schema):
    numero: int
    modalidad_texto: str
    bloque_texto: str
    textos: list[str]


class ResultadoLoteDTO(Schema):
    publicados: int
    sorteos_publicados: int
    fuera: int


class PublicacionLoteDTO(Schema):
    """[004] contracts/api.md § 5.2."""

    id: int
    estado: str
    estado_texto: str
    creada_en: FechaHora
    creada_por: str
    vence_en: FechaHora | None
    filtros: FiltrosSorteosDTO
    sin_filtros: bool
    conteos: ConteosLoteDTO
    publicables_sin_advertencias: int
    fuera: PaginaSorteosFuera
    advertencias: list[AdvertenciaLoteDTO]
    avance: AvanceLoteDTO
    resultado: ResultadoLoteDTO | None
    publicados: list[SorteoFueraDTO]
    volver: str


class EliminacionSorteoDTO(Schema):
    """[004] contracts/api.md § 5.2: lo que informa la confirmación (cantidades, nunca cuentas)."""

    numero: int
    fecha: date
    completitud_texto: str
    revision: RevisionSorteoDTO
    publicado: bool
    versiones: int
    jugadas: int
    requiere_numero: bool
    en_uso: bool


class EliminarEntrada(Schema):
    numero_confirmado: int | str | None = None


class SorteoEliminadoDTO(Schema):
    numero: int
    jugadas: int


class PrepararLoteEntrada(Schema):
    filtros: dict[str, str] = {}


class ConfirmarLoteEntrada(Schema):
    cotejo: bool = False
    advertencias: bool = False


class PrepararEliminacionEntrada(Schema):
    """[004] HU-10: ``numeros`` = los sorteos marcados; sin ``numeros``, todos los filtrados."""

    filtros: dict[str, str] = {}
    numeros: list[int] | None = None


class SorteoEliminacionDTO(Schema):
    numero: int
    fecha: date
    se_elimina: bool
    motivo: str


class PaginaSorteosEliminacion(Schema):
    elementos: list[SorteoEliminacionDTO]
    pagina: int
    paginas: int
    total: int
    tiene_anterior: bool
    tiene_siguiente: bool


class ConteosEliminacionDTO(Schema):
    eliminar: int
    fuera: int


class ResultadoEliminacionDTO(Schema):
    eliminados: int
    fuera: int


class EliminacionLoteDTO(Schema):
    """[004] HU-10, contracts/api.md § 6."""

    id: int
    estado: str
    estado_texto: str
    creada_en: FechaHora
    creada_por: str
    vence_en: FechaHora | None
    filtros: FiltrosSorteosDTO
    seleccion: bool
    conteos: ConteosEliminacionDTO
    sorteos: PaginaSorteosEliminacion
    avance: AvanceLoteDTO
    resultado: ResultadoEliminacionDTO | None
    volver: str


class FormularioSorteo(Schema):
    numero: int | None
    formulario: FormularioDTO


class FormularioBloque(Schema):
    numero: int
    modalidad: ModalidadAdmin
    bloque: str
    es_correccion: bool
    formulario: FormularioDTO


class CategoriaRevision(Schema):
    nombre: str
    ganadores: int | None
    importe_categoria: str | None
    importe_individual: str | None
    pozo_vacante_acumulado: str | None


class RevisionPublicacion(Schema):
    numero: int
    modalidad: ModalidadAdmin
    bloque: str
    es_correccion: bool
    numeros: list[int]
    categorias: list[CategoriaRevision]
    sin_ganadores: bool
    aciertos_categoria_ganadora: int | None
    fuente_descripcion: str
    fuente_fecha_consulta: date | None
    motivo_correccion: str
    bloqueantes: list[str]
    advertencias: list[str]
    formulario: FormularioDTO
    origen: OrigenBloqueDTO | None = None  # [004] FR-018
    comparacion: list[ComparacionDatoDTO] | None = None  # [004] FR-019


class OrigenCambioDTO(Schema):
    """[004] R-09, AC-5.1, AC-5.2: de qué carga y archivo viene un cambio."""

    carga: int
    archivo: str
    version_contrato: str


class CambioRegistrado(Schema):
    momento: FechaHora
    accion: str
    modalidad_y_bloque: str
    valor_anterior: str
    valor_nuevo: str
    autor: str
    motivo: str
    fuente: str
    origen: OrigenCambioDTO | None = None  # [004] AC-5.1, AC-5.2


class DatosFormulario(Schema):
    """Lo enviado, con los nombres de los campos del formulario de Django."""

    campos: dict[str, str | list[str] | bool | None] = {}


# -- Formularios --------------------------------------------------------------------------------


def _tipo(campo: forms.Field) -> str:
    widget = campo.widget
    if isinstance(widget, forms.CheckboxSelectMultiple):
        return "checkbox-multiple"
    if isinstance(widget, forms.CheckboxInput):
        return "checkbox"
    if isinstance(widget, forms.Textarea):
        return "textarea"
    if isinstance(widget, forms.Select):
        return "select"
    if getattr(widget, "input_type", "") == "date" or isinstance(campo, forms.DateField):
        return "date"
    return "text"


def _valor(enlazado) -> Any:
    valor = enlazado.value()
    if isinstance(valor, date):
        return valor.isoformat()
    if isinstance(valor, list | tuple):
        return [str(v.value if hasattr(v, "value") else v) for v in valor]
    if isinstance(valor, bool):
        return valor
    return None if valor is None else str(valor)


def formulario_dto(form: forms.Form) -> dict:
    campos = []
    for enlazado in form:
        campo = enlazado.field
        opciones = [
            {"valor": str(v), "texto": str(t)} for v, t in getattr(campo, "choices", []) or []
        ]
        campos.append(
            {
                "nombre": enlazado.name,
                "etiqueta": str(enlazado.label),
                "tipo": _tipo(campo),
                "valor": _valor(enlazado),
                "opciones": opciones,
                "ayuda": str(campo.help_text) or None,
                "requerido": campo.required,
                "errores": [str(e) for e in enlazado.errors],
            }
        )
    filas = []
    if isinstance(form, PremiosForm):
        filas = [
            {"codigo": f["codigo"], "nombre": f["nombre"], "campos": [c.name for c in f["campos"]]}
            for f in form.filas_vista()
        ]
    return {
        "campos": campos,
        "filas": filas,
        "errores": [str(e) for e in form.non_field_errors()],
    }


def _datos(cuerpo: DatosFormulario) -> QueryDict:
    datos = QueryDict(mutable=True)
    for nombre, valor in cuerpo.campos.items():
        if isinstance(valor, list):
            datos.setlist(nombre, [str(v) for v in valor])
        elif isinstance(valor, bool):
            if valor:
                datos[nombre] = "on"
        elif valor is not None:
            datos[nombre] = str(valor)
    return datos


def _invalido(form: forms.Form, generales: list[str] | None = None, **extra) -> ProblemaAPI:
    errores = [
        {
            "campo": "" if campo == "__all__" else campo,
            "codigo": "api.dato_invalido",
            "mensaje": str(t),
        }
        for campo, lista in form.errors.items()
        for t in lista
    ]
    errores += [{"campo": "", "codigo": "api.dato_invalido", "mensaje": t} for t in generales or []]
    return ProblemaAPI(
        422,
        "api.detalle_validacion",
        tipo="validacion",
        errores=errores,
        formulario=formulario_dto(form),
        **extra,
    )


def _error_general(mensajes: list[str]) -> ProblemaAPI:
    return ProblemaAPI(
        422,
        "api.detalle_validacion",
        tipo="validacion",
        errores=[{"campo": "", "codigo": "api.dato_invalido", "mensaje": m} for m in mensajes],
    )


# -- Conversión ---------------------------------------------------------------------------------


def _modalidad(m: Modalidad) -> dict:
    return {
        "slug": m.slug,
        "nombre": m.nombre,
        "tiene_extraccion_propia": m.tiene_extraccion_propia,
    }


def _acciones(estado: EstadoBloque, trabajo, vigente) -> list[str]:
    """Las mismas acciones que ofrece `templates/resultados/admin/panel.html`."""
    acciones = []
    if trabajo is not None:
        acciones.append("editar")
    elif vigente is None:
        acciones.append("cargar")
    if trabajo is not None and trabajo.estado == "BORRADOR":
        acciones += ["publicar", "observar"]
    if trabajo is not None and trabajo.estado == "OBSERVADO":
        acciones.append("resolver")
    if vigente is not None and estado is not EstadoBloque.EN_REVISION:
        acciones.append("revision")
    if estado is EstadoBloque.EN_REVISION:
        acciones.append("quitar_revision")
    if vigente is not None and trabajo is None:
        acciones.append("corregir")
    return acciones


def _numeros_de(version) -> list[int]:
    return sorted(version.numeros) if version is not None and hasattr(version, "numeros") else []


def _bloque(mc, bloque: str) -> dict:
    estado = consultas.estado_bloque(mc, bloque)
    trabajo = consultas.version_en_trabajo(mc, bloque)
    vigente = consultas.version_vigente(mc, bloque)
    return {
        "bloque": bloque,
        "nombre": NOMBRE_BLOQUE[bloque],
        "estado": {
            "codigo": estado.value,
            "texto": TEXTO_ESTADO_ADMIN[estado],
            "clase": CLASE_ESTADO[estado],
        },
        "en_revision": estado is EstadoBloque.EN_REVISION,
        "motivo_revision": getattr(mc, f"{bloque}_motivo_revision") or "",
        "correccion_en_preparacion": vigente is not None and trabajo is not None,
        "vigente": None
        if vigente is None
        else {
            "publicada_en": vigente.publicada_en,
            "fuente_descripcion": vigente.fuente_descripcion or "",
            "numeros": _numeros_de(vigente),
        },
        "trabajo": None
        if trabajo is None
        else {
            "estado": trabajo.estado,
            "es_correccion": bool(trabajo.es_correccion),
            "actualizada_en": trabajo.actualizada_en,
            "numeros": _numeros_de(trabajo),
            "motivo_observacion": trabajo.motivo_observacion or "",
        },
        "acciones": _acciones(estado, trabajo, vigente),
        "origen": consultas.origen_de_bloque(trabajo or vigente),
        "comparacion": consultas.comparacion_de_bloque(trabajo),
    }


def _filas(concurso: Concurso) -> list[dict]:
    filas = []
    pendientes = []  # (bloque del DTO, versión en trabajo)
    for mc in consultas._modalidades(concurso):
        m = mc.modalidad_enum
        bloques = ([_bloque(mc, NUMEROS)] if m.tiene_extraccion_propia else []) + [
            _bloque(mc, PREMIOS)
        ]
        for b in bloques:
            trabajo = consultas.version_en_trabajo(mc, b["bloque"])
            if trabajo is not None:
                pendientes.append((b, trabajo))
        filas.append({"modalidad": _modalidad(m), "bloques": bloques})
    # [005] AC-6.2, T115 (contracts/api.md § 2.5): la misma evaluación por bloque que la vista HTML
    # del panel (views_admin._filas, T105), la publicación individual y el lote ([004] RN-22).
    evaluaciones = servicios.evaluar_versiones([t for _, t in pendientes])
    for b, trabajo in pendientes:
        b["listo_para_avanzar"] = evaluaciones[consultas.clave_version(trabajo)].listo_para_avanzar
    return filas


def sorteo_dto(concurso: Concurso) -> dict:
    codigo = consultas.completitud(concurso)
    return {
        "numero": concurso.numero,
        "fecha": concurso.fecha_sorteo,
        "completitud": {"codigo": codigo, "texto": consultas.TEXTO_COMPLETITUD[codigo]},
        "filas": _filas(concurso),
    }


def revision_dto(revision) -> dict:
    vista = consultas.vista_revision(revision)
    return {k: vista[k] for k in ("situacion", "texto", "bloques", "clase", "icono")}


def panel_dto(concurso: Concurso) -> dict:
    return {
        **sorteo_dto(concurso),
        "admite_jugadas": consultas.admite_jugadas_nuevas(concurso),
        "tiene_publicaciones": consultas.tiene_publicaciones(concurso),
        # [004] AC-7.5: la misma situación que la columna "Revisión".
        "revision": revision_dto(servicios.revision_de_sorteos([concurso.id])[concurso.id]),
    }


def _filas_listado(resumen) -> list[dict]:
    """Filas por modalidad desde el resumen plano del listado (R-22): sin versiones ni categorías;
    ``vigente`` y ``trabajo`` no se informan en el listado (sí en el panel)."""
    filas = []
    for modalidad, bloques in resumen.modalidades:
        filas.append(
            {
                "modalidad": _modalidad(modalidad),
                "bloques": [
                    {
                        "bloque": b.bloque,
                        "nombre": NOMBRE_BLOQUE[b.bloque],
                        "estado": {
                            "codigo": b.estado.value,
                            "texto": TEXTO_ESTADO_ADMIN[b.estado],
                            "clase": CLASE_ESTADO[b.estado],
                        },
                        "en_revision": b.estado is EstadoBloque.EN_REVISION,
                        "motivo_revision": "",
                        "correccion_en_preparacion": b.correccion_en_preparacion,
                        "vigente": None,
                        "trabajo": None,
                        "acciones": [],
                    }
                    for b in bloques
                ],
            }
        )
    return filas


def _filtros_dto(filtros, aplicados_lista: list | None = None) -> dict:
    parametros = filtros.a_parametros()
    return {
        "anio": filtros.anio,
        "numero_desde": filtros.numero_desde,
        "numero_hasta": filtros.numero_hasta,
        "fecha_desde": filtros.fecha_desde,
        "fecha_hasta": filtros.fecha_hasta,
        "estado": parametros.get("estado"),
        "revision": parametros.get("revision"),
        "aplicados": filtros.aplicados,
        "resumen_texto": consultas.texto_resumen_filtros(filtros),
        "aplicados_lista": a_filtros_aplicados_dto(
            aplicados_lista
            if aplicados_lista is not None
            else consultas.filtros_aplicados_sorteos(filtros, parametros, ())
        ),
    }


def _resumen_modalidades_dto(resumen) -> dict:
    from dominio.resumen_modalidades import texto_resumen

    datos = resumen.resumen_modalidades
    return {"texto": texto_resumen(datos), "tono": datos.tono}


def _opciones_filtros(anios: list[int]) -> dict:
    return {
        "anios": anios,
        "estados": [{"valor": v, "texto": t} for v, t in consultas.opciones_estado()],
        "revisiones": [{"valor": v, "texto": t} for v, t in consultas.opciones_revision()],
    }


# -- Búsqueda de lo pedido (404 como las vistas HTML) ----------------------------------------------


def _concurso(numero: int) -> Concurso:
    concurso = consultas.cargar_concurso(numero)
    if concurso is None:
        raise ProblemaAPI(404, "api.detalle_no_encontrado", tipo="no-encontrado")
    return concurso


def _contexto(numero: int, slug: str, bloque: str):
    try:
        modalidad = Modalidad.desde_slug(slug)
    except (KeyError, ValueError):
        raise ProblemaAPI(404, "api.detalle_no_encontrado", tipo="no-encontrado") from None
    if bloque not in (NUMEROS, PREMIOS) or (
        bloque == NUMEROS and not modalidad.tiene_extraccion_propia
    ):
        raise ProblemaAPI(404, "api.detalle_no_encontrado", tipo="no-encontrado")
    concurso = _concurso(numero)
    mc = consultas.modalidad_concurso(concurso, modalidad)
    if mc is None:
        raise ProblemaAPI(404, "api.detalle_no_encontrado", tipo="no-encontrado")
    return concurso, modalidad, mc


def _panel(request, numero: int) -> dict:
    return panel_dto(_concurso(numero))


# -- Operaciones: sorteos ---------------------------------------------------------------------


@router.get("/admin/sorteos/", response=list[SorteoAdmin])
@nivel("A")
def listar(request):
    concursos = consultas.con_versiones(Concurso.objects.order_by("-fecha_sorteo", "-numero"))
    return [sorteo_dto(c) for c in concursos]


@router.get("/admin/sorteos/listado/", response=ListadoSorteosAdminDTO)
@nivel("A")
def listado(
    request,
    anio: str = "",
    numero_desde: str = "",
    numero_hasta: str = "",
    fecha_desde: str = "",
    fecha_hasta: str = "",
    estado: str = "",
    revision: str = "",
    pagina: str = "",
):
    """[004] FR-030 a FR-033, contracts/api.md § 5.1: listado filtrado y paginado (50 por
    página). Operación nueva: ``GET /admin/sorteos/`` no cambia (R-26). Filtros inválidos →
    ``422`` por campo con las claves ``listado.*`` y las opciones del formulario (FR-032)."""
    from dominio.filtros_sorteos import ErroresFiltros, leer_filtros
    from quini6.api_base import error_de_campo

    anios = consultas.anios_con_sorteos()
    parametros = {
        "anio": anio,
        "numero_desde": numero_desde,
        "numero_hasta": numero_hasta,
        "fecha_desde": fecha_desde,
        "fecha_hasta": fecha_hasta,
        "estado": estado,
        "revision": revision,
    }
    filtros = leer_filtros(parametros, anios)
    # [005] RN-04: los filtros válidos con su enlace para quitarlos (también con un 422).
    vigentes = {c: v for c, v in parametros.items() if v}
    aplicados = consultas.filtros_aplicados_sorteos(filtros, vigentes, anios)
    if isinstance(filtros, ErroresFiltros):
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo(c, clave) for c, clave in filtros.por_campo.items()],
            opciones=_opciones_filtros(anios),
            aplicados_lista=a_filtros_aplicados_dto(aplicados),
        )
    resultado = consultas.listado_admin(filtros, pagina)
    desde = (resultado.pagina - 1) * consultas.TAMANO_PAGINA_SORTEOS + 1 if resultado.total else 0
    elementos = [
        {
            "numero": s.concurso.numero,
            "fecha": s.concurso.fecha_sorteo,
            "completitud": {"codigo": s.completitud, "texto": s.texto_completitud},
            "filas": _filas_listado(s.resumen),
            "revision": revision_dto(s.revision),
            "acciones": ["ver", "eliminar"],  # [004] AC-9.1
            "resumen_modalidades": _resumen_modalidades_dto(s.resumen),
        }
        for s in resultado.elementos
    ]
    from resultados import lotes
    from resultados.views_admin import aviso_lote_terminado

    en_curso = lotes.lote_en_curso()
    return {
        "filtros": _filtros_dto(filtros, aplicados),
        "opciones": _opciones_filtros(anios),
        "lote_en_curso": None
        if en_curso is None
        else {
            "id": en_curso["lote"].pk,
            "creada_por": en_curso["correo"],
            "avance": en_curso["avance"],
            "href": f"{BASE_HTML}/publicaciones/{en_curso['lote'].pk}/",
        },
        "lote_terminado": aviso_lote_terminado(request.user),
        "pagina": {
            "elementos": elementos,
            "pagina": resultado.pagina,
            "paginas": resultado.paginas,
            "total": resultado.total,
            "desde": desde,
            "hasta": desde + len(elementos) - 1 if elementos else 0,
            "tiene_anterior": resultado.tiene_anterior,
            "tiene_siguiente": resultado.tiene_siguiente,
        },
    }


def _lote_dto(request, lote, pagina=None) -> dict:
    from dominio.filtros_sorteos import ErroresFiltros, FiltrosSorteos, leer_filtros
    from resultados import lotes
    from resultados.views_admin import _volver_de_lote

    detalle = lotes.detalle_lote(lote, pagina)
    filtros = leer_filtros(lote.filtros or {}, consultas.anios_con_sorteos())
    if isinstance(filtros, ErroresFiltros):
        filtros = FiltrosSorteos()
    fuera = detalle["fuera"]
    return {
        "id": lote.pk,
        "estado": lote.estado,
        "estado_texto": mensaje(f"lote.estado_{lote.estado.lower()}"),
        "creada_en": lote.creada_en,
        "creada_por": lote.creada_por.email,
        "vence_en": lote.vence_en if lote.estado == lote.Estado.PREPARADA else None,
        "filtros": _filtros_dto(filtros),
        "sin_filtros": detalle["sin_filtros"],
        "conteos": detalle["conteos"],
        "publicables_sin_advertencias": detalle["publicables_sin_advertencias"],
        "fuera": {
            "elementos": fuera.elementos,
            "pagina": fuera.pagina,
            "paginas": fuera.paginas,
            "total": fuera.total,
            "tiene_anterior": fuera.tiene_anterior,
            "tiene_siguiente": fuera.tiene_siguiente,
        },
        "advertencias": detalle["advertencias"],
        "avance": detalle["avance"],
        "resultado": detalle["resultado"],
        "publicados": detalle["publicados"],
        "volver": _volver_de_lote(lote),
    }


def _lote_visible(request, id: int):
    from resultados import lotes

    lote = lotes.lote_de_sesion(id, request.session.session_key)
    if lote is None:
        raise ProblemaAPI(404, "lote.vencido", tipo="no-encontrado")
    return lote


@router.post("/admin/sorteos/publicaciones/", response={201: PublicacionLoteDTO})
@nivel("A", ruta_pendiente=f"{BASE_HTML}/")
def preparar_publicacion(request, datos: PrepararLoteEntrada):
    """[004] FR-034, FR-035, contracts/api.md § 5.1. ⟳ ``Idempotency-Key``. No escribe en
    resultados; filtros inválidos → ``422`` por campo."""
    from dominio.filtros_sorteos import ErroresFiltros, leer_filtros
    from quini6.api_base import error_de_campo
    from resultados import lotes

    clave, anterior = idempotencia.anterior_api(request, "lote.preparar")
    if anterior is not None:
        return Status(201, _lote_dto(request, _lote_visible(request, int(anterior["resultado"]))))
    filtros = leer_filtros(datos.filtros, consultas.anios_con_sorteos())
    if isinstance(filtros, ErroresFiltros):
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo(c, k) for c, k in filtros.por_campo.items()],
        )
    if not request.session.session_key:
        request.session.save()
    lote = lotes.preparar_lote(request.user, request.session.session_key, filtros)
    if clave is not None:
        idempotencia.registrar(request, clave, "lote.preparar", str(lote.pk))
    return Status(201, _lote_dto(request, lote))


@router.get("/admin/sorteos/publicaciones/{id}/", response=PublicacionLoteDTO)
@nivel("A")
def ver_publicacion(request, id: int, pagina: str = ""):
    """[004] AC-8.2, AC-8.5, AC-8.10: ``404 lote.vencido`` si venció o es de otra sesión."""
    from resultados.views_admin import aviso_lote_terminado

    lote = _lote_visible(request, id)
    if lote.estado == lote.Estado.TERMINADA and lote.creada_por_id == request.user.pk:
        aviso_lote_terminado(request.user, lote)
    return _lote_dto(request, lote, pagina)


@router.post(
    "/admin/sorteos/publicaciones/{id}/confirmar/",
    response={200: PublicacionLoteDTO, 202: PublicacionLoteDTO},
)
@nivel("A", ruta_pendiente=f"{BASE_HTML}/publicaciones/{{id}}/")
def confirmar_publicacion(request, id: int, datos: ConfirmarLoteEntrada):
    """[004] AC-8.3, AC-8.4, AC-8.9. ⟳ ``Idempotency-Key``: ``202`` al confirmar, ``200`` si ya
    estaba confirmado; ``422`` campo ``cotejo`` o ``lote.ninguno``; ``404 lote.vencido``."""
    from quini6.api_base import error_de_campo
    from resultados import lotes

    lote = _lote_visible(request, id)
    clave, anterior = idempotencia.anterior_api(request, "lote.confirmar")
    if anterior is not None or lote.estado != lote.Estado.PREPARADA:
        return Status(200, _lote_dto(request, lote))
    resultado = lotes.confirmar_lote(request.user, lote, datos.cotejo, datos.advertencias)
    if isinstance(resultado, lotes.ErrorLote):
        if resultado.clave == "lote.vencido":
            raise ProblemaAPI(404, "lote.vencido", tipo="no-encontrado")
        if resultado.campo:
            errores = [
                {"campo": resultado.campo, "codigo": resultado.clave, "mensaje": resultado.texto}
            ]
        else:
            errores = [error_de_campo("", resultado.clave)]
        raise ProblemaAPI(422, "api.detalle_validacion", tipo="validacion", errores=errores)
    if clave is not None:
        idempotencia.registrar(request, clave, "lote.confirmar", str(resultado.pk))
    return Status(202, _lote_dto(request, resultado))


def _eliminacion_dto(lote, pagina=None) -> dict:
    from dominio.filtros_sorteos import ErroresFiltros, FiltrosSorteos, leer_filtros
    from resultados import eliminaciones
    from resultados.views_admin import _direccion_listado

    detalle = eliminaciones.detalle(lote, pagina)
    filtros = leer_filtros(lote.filtros or {}, consultas.anios_con_sorteos())
    if isinstance(filtros, ErroresFiltros):
        filtros = FiltrosSorteos()
    sorteos = detalle["sorteos"]
    return {
        "id": lote.pk,
        "estado": lote.estado,
        "estado_texto": mensaje(f"lote.estado_{lote.estado.lower()}"),
        "creada_en": lote.creada_en,
        "creada_por": lote.creada_por.email,
        "vence_en": lote.vence_en if lote.estado == lote.Estado.PREPARADA else None,
        "filtros": _filtros_dto(filtros),
        "seleccion": lote.seleccion,
        "conteos": detalle["conteos"],
        "sorteos": {
            "elementos": sorteos.elementos,
            "pagina": sorteos.pagina,
            "paginas": sorteos.paginas,
            "total": sorteos.total,
            "tiene_anterior": sorteos.tiene_anterior,
            "tiene_siguiente": sorteos.tiene_siguiente,
        },
        "avance": detalle["avance"],
        "resultado": detalle["resultado"],
        "volver": _direccion_listado(dict(lote.filtros or {})),
    }


def _eliminacion_visible(request, id: int):
    from resultados import eliminaciones

    lote = eliminaciones.de_sesion(id, request.session.session_key)
    if lote is None:
        raise ProblemaAPI(404, "lote.vencido", tipo="no-encontrado")
    return lote


@router.post("/admin/sorteos/eliminaciones/", response={201: EliminacionLoteDTO})
@nivel("A", ruta_pendiente=f"{BASE_HTML}/")
def preparar_eliminacion(request, datos: PrepararEliminacionEntrada):
    """[004] FR-042, FR-043, contracts/api.md § 6. ⟳ ``Idempotency-Key``. No modifica ningún
    sorteo; filtros inválidos o ``numeros`` vacío → ``422`` por campo."""
    from dominio.filtros_sorteos import ErroresFiltros, leer_filtros
    from quini6.api_base import error_de_campo
    from resultados import eliminaciones
    from resultados.views_admin import numeros_elegidos

    clave, anterior = idempotencia.anterior_api(request, "elim_lote.preparar")
    if anterior is not None:
        lote = _eliminacion_visible(request, int(anterior["resultado"]))
        return Status(201, _eliminacion_dto(lote))
    filtros = leer_filtros(datos.filtros, consultas.anios_con_sorteos())
    if isinstance(filtros, ErroresFiltros):
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo(c, k) for c, k in filtros.por_campo.items()],
        )
    numeros = None if datos.numeros is None else numeros_elegidos(datos.numeros)
    if numeros == []:
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo("numeros", "elim_lote.ninguno_seleccionado")],
        )
    if not request.session.session_key:
        request.session.save()
    lote = eliminaciones.preparar(request.user, request.session.session_key, filtros, numeros)
    if clave is not None:
        idempotencia.registrar(request, clave, "elim_lote.preparar", str(lote.pk))
    return Status(201, _eliminacion_dto(lote))


@router.get("/admin/sorteos/eliminaciones/{id}/", response=EliminacionLoteDTO)
@nivel("A")
def ver_eliminacion(request, id: int, pagina: str = ""):
    """[004] AC-10.3, AC-10.5, AC-10.6: ``404 lote.vencido`` si venció o es de otra sesión."""
    return _eliminacion_dto(_eliminacion_visible(request, id), pagina)


@router.post(
    "/admin/sorteos/eliminaciones/{id}/confirmar/",
    response={200: EliminacionLoteDTO, 202: EliminacionLoteDTO},
)
@nivel("A", ruta_pendiente=f"{BASE_HTML}/eliminaciones/{{id}}/")
def confirmar_eliminacion(request, id: int):
    """[004] AC-10.4, AC-10.7. ⟳ ``Idempotency-Key``: ``202`` al confirmar, ``200`` si ya estaba
    confirmada; ``422 elim_lote.ninguno``; ``404 lote.vencido``."""
    from quini6.api_base import error_de_campo
    from resultados import eliminaciones, lotes

    lote = _eliminacion_visible(request, id)
    clave, anterior = idempotencia.anterior_api(request, "elim_lote.confirmar")
    if anterior is not None or lote.estado != lote.Estado.PREPARADA:
        return Status(200, _eliminacion_dto(lote))
    resultado = eliminaciones.confirmar(request.user, lote)
    if isinstance(resultado, lotes.ErrorLote):
        if resultado.clave == "lote.vencido":
            raise ProblemaAPI(404, "lote.vencido", tipo="no-encontrado")
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[error_de_campo("", resultado.clave)],
        )
    if clave is not None:
        idempotencia.registrar(request, clave, "elim_lote.confirmar", str(resultado.pk))
    return Status(202, _eliminacion_dto(resultado))


@router.get("/admin/sorteos/nuevo/", response=FormularioSorteo)
@nivel("A")
def formulario_nuevo(request):
    return {"numero": None, "formulario": formulario_dto(ConcursoForm())}


@router.post("/admin/sorteos/", response={201: PanelSorteo})
@nivel("A", ruta_pendiente=f"{BASE_HTML}/nuevo/")
def crear(request, datos: DatosFormulario):
    """[001] AC-2.1, AC-2.2. ⟳ ``Idempotency-Key``."""
    clave, anterior = idempotencia.anterior_api(request, "sorteo.crear")
    if anterior is not None:
        return Status(201, panel_dto(_concurso(int(anterior["resultado"]))))
    form = ConcursoForm(_datos(datos))
    if not form.is_valid():
        raise _invalido(form)
    try:
        concurso = servicios.crear_concurso(
            request.user,
            form.cleaned_data["numero"],
            form.cleaned_data["fecha_sorteo"],
            form.cleaned_data["modalidades"],
        )
    except servicios.ConcursoDuplicado as error:
        raise ProblemaAPI(
            422,
            "admin.concurso_duplicado",
            tipo="validacion",
            valores={"N": error.numero},
            existente={"id": error.numero, "url": f"{BASE_HTML}/{error.numero}/"},
        ) from None
    except servicios.ErrorResultados as error:
        for m in error.mensajes:
            form.add_error("modalidades", m)
        raise _invalido(form) from None
    messages.success(request, f"Se creó el sorteo N.º {concurso.numero}.")
    if clave is not None:
        idempotencia.registrar(request, clave, "sorteo.crear", str(concurso.numero))
    return Status(201, panel_dto(_concurso(concurso.numero)))


@router.get("/admin/sorteos/{numero}/", response=PanelSorteo)
@nivel("A")
def panel(request, numero: int):
    return _panel(request, numero)


@router.get("/admin/sorteos/{numero}/modificar/", response=FormularioSorteo)
@nivel("A")
def formulario_modificar(request, numero: int):
    concurso = _concurso(numero)
    inicial = {
        "fecha_sorteo": concurso.fecha_sorteo,
        "modalidades": [mc.modalidad for mc in concurso.modalidades.all()],
    }
    form = ConcursoForm(initial=inicial, modificar=True)
    return {"numero": numero, "formulario": formulario_dto(form)}


@router.put("/admin/sorteos/{numero}/", response=PanelSorteo)
@nivel("A", ruta_pendiente=f"{BASE_HTML}/{{numero}}/modificar/")
def modificar(request, numero: int, datos: DatosFormulario):
    """[001] AC-2.3, RN-14."""
    concurso = _concurso(numero)
    form = ConcursoForm(_datos(datos), modificar=True)
    if not form.is_valid():
        raise _invalido(form)
    try:
        servicios.modificar_concurso(
            request.user,
            concurso,
            form.cleaned_data["fecha_sorteo"],
            form.cleaned_data["modalidades"],
        )
    except servicios.ErrorResultados as error:
        raise _invalido(form, error.mensajes) from None
    messages.success(request, "Se guardaron los cambios del sorteo.")
    return _panel(request, numero)


def _sorteo_o_no_existe(numero: int) -> Concurso:
    concurso = Concurso.objects.filter(numero=numero).first()
    if concurso is None:
        raise ProblemaAPI(404, "eliminar.no_existe", tipo="no-encontrado")
    return concurso


@router.get("/admin/sorteos/{numero}/eliminar/", response=EliminacionSorteoDTO)
@nivel("A")
def datos_eliminar(request, numero: int):
    """[004] AC-9.2, AC-9.3: datos de la confirmación; no modifica nada (NFR-010)."""
    concurso = _sorteo_o_no_existe(numero)
    datos = servicios.datos_eliminacion(concurso)
    return {
        "numero": concurso.numero,
        "fecha": concurso.fecha_sorteo,
        "completitud_texto": consultas.TEXTO_COMPLETITUD[
            consultas.completitud(consultas.cargar_concurso(numero))
        ],
        "revision": revision_dto(servicios.revision_de_sorteos([concurso.id])[concurso.id]),
        **datos,
    }


@router.post("/admin/sorteos/{numero}/eliminar/", response=SorteoEliminadoDTO)
@nivel("A", ruta_pendiente=f"{BASE_HTML}/{{numero}}/eliminar/")
def eliminar(request, numero: int, datos: EliminarEntrada):
    """[004] AC-9.3, AC-9.4, AC-9.7, AC-9.9. ⟳ ``Idempotency-Key``. ``422`` campo
    ``numero_confirmado``; ``409 eliminar.en_uso``; ``404 eliminar.no_existe``."""
    from dominio.mensajes import MENSAJES

    clave, anterior = idempotencia.anterior_api(request, "sorteo.eliminar")
    if anterior is not None:
        numero_anterior, jugadas = anterior["resultado"].split(":")
        return {"numero": int(numero_anterior), "jugadas": int(jugadas)}
    concurso = _sorteo_o_no_existe(numero)
    resultado = servicios.eliminar_concurso(request.user, concurso, datos.numero_confirmado)
    if isinstance(resultado, servicios.ErrorResultados):
        texto = resultado.mensajes[0]
        if texto == MENSAJES["eliminar.no_existe"]:
            raise ProblemaAPI(404, "eliminar.no_existe", tipo="no-encontrado")
        if texto == MENSAJES["eliminar.en_uso"]:
            raise ProblemaAPI(409, "eliminar.en_uso", tipo="conflicto")
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[
                {
                    "campo": "numero_confirmado",
                    "codigo": "eliminar.numero_no_coincide",
                    "mensaje": texto,
                }
            ],
        )
    messages.success(request, mensaje("eliminar.hecho", numero=resultado.numero))
    if clave is not None:
        idempotencia.registrar(
            request, clave, "sorteo.eliminar", f"{resultado.numero}:{resultado.jugadas}"
        )
    return {"numero": resultado.numero, "jugadas": resultado.jugadas}


@router.get("/admin/sorteos/{numero}/historial/", response=list[CambioRegistrado])
@nivel("A")
def historial(request, numero: int):
    """[001] US7, AC-7.x: del más reciente al más antiguo."""
    return [
        {
            "momento": c.fecha_hora,
            "accion": c.get_accion_display(),
            "modalidad_y_bloque": (f"{c.get_modalidad_display()} · " if c.modalidad else "")
            + str(c.get_bloque_display()),
            "valor_anterior": valor_cambio(c.valor_anterior),
            "valor_nuevo": valor_cambio(c.valor_nuevo),
            "autor": c.autor.email,
            "motivo": c.motivo or "—",
            "fuente": c.fuente or "—",
            "origen": c.origen,
        }
        for c in consultas.historial_cambios(_concurso(numero))
    ]


# -- Operaciones: números y premios --------------------------------------------------------------


def _bloque_editable(mc, bloque: str):
    trabajo = consultas.version_en_trabajo(mc, bloque)
    if trabajo is None and consultas.version_vigente(mc, bloque) is not None:
        raise ProblemaAPI(409, "admin.bloque_publicado", tipo="conflicto")
    return trabajo


def _form_numeros(trabajo, datos=None) -> NumerosForm:
    inicial = _fuente_inicial(trabajo)
    if trabajo is not None:
        for i, n in enumerate(sorted(trabajo.numeros), start=1):
            inicial[f"n{i}"] = f"{n:02d}"
    es_correccion = bool(trabajo and trabajo.es_correccion)
    return NumerosForm(datos, initial=inicial, es_correccion=es_correccion)


def _form_premios(trabajo, modalidad, datos=None) -> PremiosForm:
    inicial = _fuente_inicial(trabajo)
    if trabajo is not None:
        if trabajo.sin_ganadores:
            inicial["aciertos_categoria_ganadora"] = "SIN"
        elif trabajo.aciertos_categoria_ganadora is not None:
            inicial["aciertos_categoria_ganadora"] = str(trabajo.aciertos_categoria_ganadora)
        for cat in trabajo.categorias.all():
            for campo in servicios.CAMPOS_PREMIO:
                valor = getattr(cat, campo)
                if valor is None:
                    continue
                texto = str(valor) if campo == "ganadores" else f"{valor:.2f}".replace(".", ",")
                inicial[f"{cat.categoria}_{campo}"] = texto
    es_correccion = bool(trabajo and trabajo.es_correccion)
    return PremiosForm(datos, initial=inicial, modalidad=modalidad, es_correccion=es_correccion)


def _formulario_bloque(numero, modalidad, bloque, trabajo, form) -> dict:
    return {
        "numero": numero,
        "modalidad": _modalidad(modalidad),
        "bloque": bloque,
        "es_correccion": bool(trabajo and trabajo.es_correccion),
        "formulario": formulario_dto(form),
    }


@router.get("/admin/sorteos/{numero}/{modalidad}/numeros/", response=FormularioBloque)
@nivel("A")
def formulario_numeros(request, numero: int, modalidad: str):
    _, m, mc = _contexto(numero, modalidad, NUMEROS)
    trabajo = _bloque_editable(mc, NUMEROS)
    return _formulario_bloque(numero, m, NUMEROS, trabajo, _form_numeros(trabajo))


@router.put("/admin/sorteos/{numero}/{modalidad}/numeros/", response=PanelSorteo)
@nivel("A", ruta_pendiente=f"{BASE_HTML}/{{numero}}/{{modalidad}}/numeros/")
def guardar_numeros(request, numero: int, modalidad: str, datos: DatosFormulario):
    """[001] AC-2.4 a AC-2.6."""
    _, m, mc = _contexto(numero, modalidad, NUMEROS)
    trabajo = _bloque_editable(mc, NUMEROS)
    form = _form_numeros(trabajo, _datos(datos))
    if not form.is_valid():
        raise _invalido(form)
    try:
        servicios.guardar_borrador_numeros(
            request.user,
            mc,
            form.cleaned_data["numeros"],
            form.cleaned_data.get("fuente_descripcion") or "",
            form.cleaned_data.get("fuente_fecha_consulta"),
            form.cleaned_data.get("motivo_correccion") or "",
        )
    except servicios.ErrorResultados as error:
        raise _invalido(form, error.mensajes) from None
    messages.success(request, f"Se guardó el borrador de números de {m.nombre}.")
    return _panel(request, numero)


@router.get("/admin/sorteos/{numero}/{modalidad}/premios/", response=FormularioBloque)
@nivel("A")
def formulario_premios(request, numero: int, modalidad: str):
    _, m, mc = _contexto(numero, modalidad, PREMIOS)
    trabajo = _bloque_editable(mc, PREMIOS)
    return _formulario_bloque(numero, m, PREMIOS, trabajo, _form_premios(trabajo, m))


@router.put("/admin/sorteos/{numero}/{modalidad}/premios/", response=PanelSorteo)
@nivel("A", ruta_pendiente=f"{BASE_HTML}/{{numero}}/{{modalidad}}/premios/")
def guardar_premios(request, numero: int, modalidad: str, datos: DatosFormulario):
    """[001] AC-2.7 a AC-2.9."""
    _, m, mc = _contexto(numero, modalidad, PREMIOS)
    trabajo = _bloque_editable(mc, PREMIOS)
    form = _form_premios(trabajo, m, _datos(datos))
    if not form.is_valid():
        raise _invalido(form)
    try:
        servicios.guardar_borrador_premios(
            request.user,
            mc,
            form.cleaned_data["datos_por_categoria"],
            form.cleaned_data["aciertos"],
            form.cleaned_data["sin_ganadores"],
            form.cleaned_data.get("fuente_descripcion") or "",
            form.cleaned_data.get("fuente_fecha_consulta"),
            form.cleaned_data.get("motivo_correccion") or "",
        )
    except servicios.ErrorResultados as error:
        raise _invalido(form, error.mensajes) from None
    messages.success(request, f"Se guardó el borrador de premios de {m.nombre}.")
    return _panel(request, numero)


# -- Operaciones: ciclo de publicación -----------------------------------------------------------


def _trabajo(mc, bloque: str):
    trabajo = consultas.version_en_trabajo(mc, bloque)
    if trabajo is None:
        raise _error_general(["No hay información en Borrador u Observado en este bloque."])
    return trabajo


def _motivo(datos: DatosFormulario, falta: str) -> str:
    form = MotivoForm(_datos(datos))
    if not form.is_valid():
        # [005] AC-4.2: el error va junto al campo del motivo (Problem Details por campo).
        raise ProblemaAPI(
            422,
            "api.detalle_validacion",
            tipo="validacion",
            errores=[{"campo": "motivo", "codigo": "api.dato_invalido", "mensaje": falta}],
        )
    return form.cleaned_data["motivo"]


@router.post("/admin/sorteos/{numero}/{modalidad}/{bloque}/observar/", response=PanelSorteo)
@nivel("A")
def observar(request, numero: int, modalidad: str, bloque: str, datos: DatosFormulario):
    _, _, mc = _contexto(numero, modalidad, bloque)
    trabajo = _trabajo(mc, bloque)
    motivo = _motivo(datos, "Falta el motivo de la observación.")
    try:
        servicios.observar(request.user, trabajo, motivo)
    except servicios.ErrorResultados as error:
        raise _error_general(error.mensajes) from None
    messages.success(request, "La información quedó Observada.")
    return _panel(request, numero)


@router.post("/admin/sorteos/{numero}/{modalidad}/{bloque}/resolver/", response=PanelSorteo)
@nivel("A")
def resolver(request, numero: int, modalidad: str, bloque: str):
    _, _, mc = _contexto(numero, modalidad, bloque)
    trabajo = _trabajo(mc, bloque)
    try:
        servicios.resolver_observacion(request.user, trabajo)
    except servicios.ErrorResultados as error:
        raise _error_general(error.mensajes) from None
    messages.success(request, "Se resolvió la observación: la información volvió a Borrador.")
    return _panel(request, numero)


def _revision(numero, m, bloque, trabajo, form) -> dict:
    bloqueantes, advertencias = servicios.revisar_para_publicar(trabajo)
    categorias = []
    if bloque == PREMIOS:
        for c in sorted(trabajo.categorias.all(), key=lambda c: m.categorias.index(c.categoria)):
            categorias.append(
                {
                    "nombre": nombre_categoria(m, c.categoria, trabajo.aciertos_categoria_ganadora),
                    "ganadores": c.ganadores,
                    "importe_categoria": None
                    if c.importe_categoria is None
                    else f"{c.importe_categoria:.2f}",
                    "importe_individual": None
                    if c.importe_individual is None
                    else f"{c.importe_individual:.2f}",
                    "pozo_vacante_acumulado": None
                    if c.pozo_vacante_acumulado is None
                    else f"{c.pozo_vacante_acumulado:.2f}",
                }
            )
    return {
        "numero": numero,
        "modalidad": _modalidad(m),
        "bloque": bloque,
        "es_correccion": bool(trabajo.es_correccion),
        "numeros": _numeros_de(trabajo) if bloque == NUMEROS else [],
        "categorias": categorias,
        "sin_ganadores": bool(getattr(trabajo, "sin_ganadores", False)),
        "aciertos_categoria_ganadora": getattr(trabajo, "aciertos_categoria_ganadora", None),
        "fuente_descripcion": trabajo.fuente_descripcion or "",
        "fuente_fecha_consulta": trabajo.fuente_fecha_consulta,
        "motivo_correccion": trabajo.motivo_correccion or "",
        "bloqueantes": [b.texto for b in bloqueantes],
        "advertencias": [a.texto for a in advertencias],
        "formulario": formulario_dto(form),
        "origen": consultas.origen_de_bloque(trabajo),
        "comparacion": consultas.comparacion_de_bloque(trabajo),
    }


@router.get("/admin/sorteos/{numero}/{modalidad}/{bloque}/publicar/", response=RevisionPublicacion)
@nivel("A")
def revisar(request, numero: int, modalidad: str, bloque: str):
    """[001] RN-17, RN-22: lo que impide publicar y lo que exige confirmación."""
    _, m, mc = _contexto(numero, modalidad, bloque)
    trabajo = _trabajo(mc, bloque)
    return _revision(numero, m, bloque, trabajo, PublicarForm())


@router.post("/admin/sorteos/{numero}/{modalidad}/{bloque}/publicar/", response=PanelSorteo)
@nivel("A")
def publicar(request, numero: int, modalidad: str, bloque: str, datos: DatosFormulario):
    """[001] AC-2.10 a AC-2.12."""
    _, m, mc = _contexto(numero, modalidad, bloque)
    trabajo = _trabajo(mc, bloque)
    form = PublicarForm(_datos(datos))
    form.is_valid()
    try:
        servicios.publicar(
            request.user,
            trabajo,
            advertencias_confirmadas=form.cleaned_data.get("confirmar_advertencias", False),
            cotejo_confirmado=form.cleaned_data.get("cotejo", False),
        )
    except servicios.ErrorResultados as error:
        raise _error_general(error.mensajes) from None
    texto = "Se publicó la corrección" if trabajo.es_correccion else "Se publicó"
    messages.success(request, f"{texto}: {NOMBRE_BLOQUE[bloque].lower()} de {m.nombre}.")
    return _panel(request, numero)


@router.post("/admin/sorteos/{numero}/{modalidad}/{bloque}/revision/", response=PanelSorteo)
@nivel("A")
def poner_en_revision(request, numero: int, modalidad: str, bloque: str, datos: DatosFormulario):
    _, _, mc = _contexto(numero, modalidad, bloque)
    motivo = _motivo(datos, "Falta el motivo.")
    try:
        servicios.marcar_revision(request.user, mc, bloque, motivo)
    except servicios.ErrorResultados as error:
        raise _error_general(error.mensajes) from None
    messages.success(request, "El bloque quedó En revisión.")
    return _panel(request, numero)


@router.post("/admin/sorteos/{numero}/{modalidad}/{bloque}/quitar-revision/", response=PanelSorteo)
@nivel("A")
def quitar_revision(request, numero: int, modalidad: str, bloque: str, datos: DatosFormulario):
    _, _, mc = _contexto(numero, modalidad, bloque)
    motivo = _motivo(datos, "Falta el motivo.")
    try:
        servicios.quitar_revision(request.user, mc, bloque, motivo)
    except servicios.ErrorResultados as error:
        raise _error_general(error.mensajes) from None
    messages.success(request, "Se quitó la marca de revisión.")
    return _panel(request, numero)


@router.post("/admin/sorteos/{numero}/{modalidad}/{bloque}/corregir/", response=PanelSorteo)
@nivel("A")
def corregir(request, numero: int, modalidad: str, bloque: str, datos: DatosFormulario):
    """[001] US7: inicia la corrección; el público sigue viendo lo publicado."""
    _, _, mc = _contexto(numero, modalidad, bloque)
    form = CorreccionForm(_datos(datos))
    if not form.is_valid():
        raise _error_general([e for errores in form.errors.values() for e in errores])
    try:
        servicios.iniciar_correccion(
            request.user,
            mc,
            bloque,
            form.cleaned_data["motivo"],
            form.cleaned_data["fuente_descripcion"],
            form.cleaned_data["fuente_fecha_consulta"],
        )
    except servicios.ErrorResultados as error:
        raise _error_general(error.mensajes) from None
    messages.success(
        request, "Se inició la corrección. El público sigue viendo los valores publicados."
    )
    return _panel(request, numero)
