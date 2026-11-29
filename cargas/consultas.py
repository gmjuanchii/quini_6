"""[004] R-05, R-06: lecturas de la carga (T040).

- ``instantanea``: el estado actual de los sorteos del lote para ``dominio.carga.planificar``, en
  **3 consultas** como máximo (SC-008): modalidades, versiones de números y versiones de premios con
  sus categorías (una fila por categoría, con unión externa).
- ``detalle_carga`` y ``listar_cargas``: lo que muestran las pantallas de la carga.

Solo lee ``resultados``; nunca escribe (tests/unit/carga/test_estructura_004.py).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from django.db.models import Count, Q
from django.utils import timezone

from cargas.models import ArchivoCargado, Carga
from dominio.carga.rotulos import ACIERTOS, CAMPOS_PREMIO, SIN_GANADORES
from dominio.carga.tipos import (
    NUMEROS,
    PREMIOS,
    EstadoBloqueActual,
    EstadoSorteoActual,
    ResultadoArchivoCarga,
    ResultadoSorteo,
    RevisionArchivo,
    revision_desde_json,
)
from dominio.mensajes import mensaje
from dominio.tipos import Modalidad
from quini6.tablas import Pagina, paginar
from resultados.models import (
    ESTADOS_EN_TRABAJO,
    EstadoVersion,
    ModalidadConcurso,
    VersionNumeros,
    VersionPremios,
)

TAMANO_ERRORES = 25  # [004] contracts/componentes.md § 1 (ResumenArchivo)
_ESTADOS = [*ESTADOS_EN_TRABAJO, EstadoVersion.PUBLICADA]


def _premios_por_version(numeros: set[int]) -> dict[int, tuple[int, str, dict]]:
    """Una consulta: cada versión de premios con sus categorías (unión externa)."""
    filas = VersionPremios.objects.filter(
        modalidad_concurso__concurso__numero__in=numeros, estado__in=_ESTADOS
    ).values(
        "id",
        "modalidad_concurso_id",
        "estado",
        "aciertos_categoria_ganadora",
        "sin_ganadores",
        "categorias__categoria",
        *(f"categorias__{campo}" for campo in CAMPOS_PREMIO),
    )
    versiones: dict[int, tuple[int, str, dict]] = {}
    for fila in filas:
        _, _, valores = versiones.setdefault(
            fila["id"],
            (
                fila["modalidad_concurso_id"],
                fila["estado"],
                {
                    ACIERTOS: fila["aciertos_categoria_ganadora"],
                    SIN_GANADORES: fila["sin_ganadores"],
                },
            ),
        )
        codigo = fila["categorias__categoria"]
        if codigo:
            for campo in CAMPOS_PREMIO:
                valores[f"{codigo}.{campo}"] = fila[f"categorias__{campo}"]
    return versiones


def instantanea(numeros: Iterable[int]) -> dict[int, EstadoSorteoActual]:
    """[004] R-05: fecha, modalidades aplicables y, por bloque, la versión en trabajo y la
    publicada vigente (con la marca "En revisión") de cada sorteo existente del lote."""
    numeros = set(numeros)
    if not numeros:
        return {}
    modalidades = list(
        ModalidadConcurso.objects.filter(concurso__numero__in=numeros).select_related("concurso")
    )
    por_mc = {mc.pk: mc for mc in modalidades}
    bloques: dict[int, dict] = {}  # mc.pk → {bloque: {"trabajo": …, "estado": …, "publicada": …}}
    for version in VersionNumeros.objects.filter(
        modalidad_concurso_id__in=por_mc, estado__in=_ESTADOS
    ).values("modalidad_concurso_id", "estado", "n1", "n2", "n3", "n4", "n5", "n6"):
        valores = {"numeros": frozenset(version[f"n{i}"] for i in range(1, 7))}
        _anotar(bloques, version["modalidad_concurso_id"], NUMEROS, version["estado"], valores)
    for mc_id, estado, valores in _premios_por_version(numeros).values():
        modalidad = Modalidad(por_mc[mc_id].modalidad)
        completos = {ACIERTOS: valores[ACIERTOS], SIN_GANADORES: valores[SIN_GANADORES]}
        for codigo in modalidad.categorias:
            for campo in CAMPOS_PREMIO:
                completos[f"{codigo}.{campo}"] = valores.get(f"{codigo}.{campo}")
        _anotar(bloques, mc_id, PREMIOS, estado, completos)
    resultado: dict[int, EstadoSorteoActual] = {}
    for mc in modalidades:
        concurso = mc.concurso
        actual = resultado.get(concurso.numero)
        if actual is None:
            actual = EstadoSorteoActual(fecha=concurso.fecha_sorteo, modalidades=frozenset())
            resultado[concurso.numero] = actual
        modalidad = Modalidad(mc.modalidad)
        nuevos = dict(actual.bloques)
        for bloque in (NUMEROS, PREMIOS):
            datos = bloques.get(mc.pk, {}).get(bloque, {})
            nuevos[(modalidad, bloque)] = EstadoBloqueActual(
                en_trabajo=datos.get("trabajo"),
                estado_trabajo=datos.get("estado"),
                publicada=datos.get("publicada"),
                en_revision=getattr(mc, f"{bloque}_en_revision"),
            )
        resultado[concurso.numero] = EstadoSorteoActual(
            fecha=actual.fecha, modalidades=actual.modalidades | {modalidad}, bloques=nuevos
        )
    return resultado


def _anotar(bloques: dict, mc_id: int, bloque: str, estado: str, valores: dict) -> None:
    datos = bloques.setdefault(mc_id, {}).setdefault(bloque, {})
    if estado == EstadoVersion.PUBLICADA:
        datos["publicada"] = valores
    else:
        datos["trabajo"] = valores
        datos["estado"] = estado


# --- Pantallas ---------------------------------------------------------------------------


#: [004] contracts/componentes.md § 1: insignia del resultado de cada archivo (texto + icono).
INSIGNIAS = {
    ResultadoArchivoCarga.CARGADO.value: ("success", "circle-check", "carga.archivo_cargado"),
    ResultadoArchivoCarga.CARGADO_CON_ADVERTENCIAS.value: (
        "warning",
        "triangle-alert",
        "carga.archivo_con_advertencias",
    ),
    ResultadoArchivoCarga.NO_SE_PUDO_CARGAR.value: (
        "danger",
        "circle-x",
        "carga.archivo_no_cargado",
    ),
    "EN_REVISION": ("neutral", "info", "carga.estado_en_revision"),
}
#: Texto del resultado por sorteo: en la revisión previa ("Se crea") y al terminar ("Creado").
TEXTOS_SORTEO = {
    ResultadoSorteo.CREAR: ("carga.sorteo_crear", "carga.sorteo_creado"),
    ResultadoSorteo.REEMPLAZAR: ("carga.sorteo_reemplazar", "carga.sorteo_reemplazado"),
    ResultadoSorteo.SIN_CAMBIOS: ("carga.sorteo_sin_cambios", "carga.sorteo_sin_cambios"),
    ResultadoSorteo.NO_CARGAR: ("carga.sorteo_no_cargar", "carga.sorteo_no_cargado"),
}
TEXTOS_ESTADO = {
    Carga.Estado.EN_REVISION: "carga.estado_en_revision",
    Carga.Estado.EN_CURSO: "carga.estado_en_curso",
    Carga.Estado.TERMINADA: "carga.estado_terminada",
}


def insignia(clave_resultado: str) -> dict:
    variante, icono, clave = INSIGNIAS[clave_resultado]
    return {"variante": variante, "icono": icono, "texto": mensaje(clave), "clave": clave}


def texto_sorteo(resultado: ResultadoSorteo, procesado: bool) -> str:
    return mensaje(TEXTOS_SORTEO[resultado][1 if procesado else 0])


@dataclass
class ArchivoVista:
    """Un archivo de la carga para el ``ResumenArchivo``: la revisión previa o el resultado."""

    archivo: ArchivoCargado
    revision: RevisionArchivo
    procesado: bool
    errores: Pagina
    insignia: dict
    sorteos: list = field(default_factory=list)
    advertencias: list = field(default_factory=list)

    @property
    def parametros(self) -> dict:
        """Los errores de este archivo se paginan con ``?archivo={orden}&pagina={n}``."""
        return {"archivo": str(self.archivo.orden)}

    @property
    def descarga(self) -> str:
        return f"/administracion/cargas/{self.archivo.carga_id}/archivos/{self.archivo.orden}/"


def _vista_archivo(archivo: ArchivoCargado, pagina_errores) -> ArchivoVista:
    procesado = archivo.resultado != ArchivoCargado.Resultado.PENDIENTE
    datos = archivo.detalle if procesado and archivo.detalle else archivo.revision
    revision = revision_desde_json(datos or {"nombre": archivo.nombre})
    if procesado:
        clave = archivo.resultado
    elif not revision.legible:
        clave = ResultadoArchivoCarga.NO_SE_PUDO_CARGAR.value
    else:
        clave = "EN_REVISION"
    sorteos = [
        {"numero": s.numero, "texto": texto_sorteo(s.resultado, procesado), "motivo": s.motivo}
        for s in revision.sorteos_detalle
    ]
    return ArchivoVista(
        archivo=archivo,
        revision=revision,
        procesado=procesado,
        errores=paginar(list(revision.errores), pagina_errores, tamano=TAMANO_ERRORES),
        insignia=insignia(clave),
        sorteos=sorteos,
        advertencias=list(revision.advertencias),
    )


def detalle_carga(carga: Carga, archivo: str | None = None, pagina: str | None = None) -> dict:
    """[004] AC-1.2, AC-1.3: un ``ArchivoVista`` por archivo en orden; ``?archivo=&pagina=``
    pagina los errores de un archivo (de a 25)."""
    archivos = list(carga.archivos.order_by("orden"))
    vistas = [
        _vista_archivo(a, pagina if archivo and str(a.orden) == str(archivo) else None)
        for a in archivos
    ]
    procesados = sum(1 for v in vistas if v.procesado)
    return {
        "carga": carga,
        "estado_texto": mensaje(TEXTOS_ESTADO[carga.estado]),
        "archivos": vistas,
        "avance": {"procesados": procesados, "total": len(vistas)},
    }


def listar_cargas(pagina) -> Pagina:
    """[004] AC-5.4: cargas confirmadas, de la más reciente a la más antigua."""
    cargas = (
        Carga.objects.exclude(estado=Carga.Estado.EN_REVISION)
        .select_related("creada_por")
        .prefetch_related("archivos")
        .annotate(cantidad=Count("archivos"))
        .order_by("-confirmada_en", "-id")
    )
    resultado = paginar(cargas, pagina)
    for carga in resultado.elementos:
        carga.estado_texto = mensaje(TEXTOS_ESTADO[carga.estado])
        carga.lista_archivos = [
            {
                "orden": a.orden,
                "nombre": a.nombre,
                "insignia": insignia(
                    a.resultado
                    if a.resultado != ArchivoCargado.Resultado.PENDIENTE
                    else "EN_REVISION"
                ),
            }
            for a in carga.archivos.all()
        ]
    return resultado


def carga_de_sesion(id: int, sesion: str) -> Carga | None:
    """[004] R-06, FR-015: una carga En revisión solo la ve la sesión que la subió y mientras no
    venció (si no, ``None`` → 404); una confirmada la ve cualquier administrador."""
    vigente = Q(sesion=sesion) & Q(vence_en__gt=timezone.now())
    return (
        Carga.objects.filter(pk=id)
        .filter(~Q(estado=Carga.Estado.EN_REVISION) | vigente)
        .select_related("creada_por", "confirmada_por")
        .first()
    )


def numeros_en_cargas_en_curso() -> set[int]:
    """[004] AC-9.7, R-25: números de sorteo de los archivos todavía pendientes de las cargas
    ``EN_CURSO`` (desde su revisión previa): esos sorteos no se pueden eliminar."""
    numeros: set[int] = set()
    revisiones = ArchivoCargado.objects.filter(
        carga__estado=Carga.Estado.EN_CURSO, resultado=ArchivoCargado.Resultado.PENDIENTE
    ).values_list("revision", flat=True)
    for revision in revisiones:
        for detalle in (revision or {}).get("sorteos_detalle") or []:
            if isinstance(detalle, dict) and isinstance(detalle.get("numero"), int):
                numeros.add(detalle["numero"])
    return numeros
