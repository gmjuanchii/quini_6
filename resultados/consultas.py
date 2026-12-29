"""Lectura de resultados para el público, el dominio y las comparaciones.

Estados derivados de data-model.md (RN-16, RN-19, RN-20, RN-25, RN-07). La información
no publicada (Borrador u Observado) nunca sale de este módulo con sus valores (RN-17, SC-003).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date

from django.db.models import Prefetch, Q
from django.utils import timezone

from dominio.numeros import conjunto_premio_extra
from dominio.premios_periodo import CategoriaSorteo, PremiosSorteo
from dominio.tipos import (
    ACIERTOS_CATEGORIA,
    MODALIDADES_PREMIO_EXTRA,
    ORDEN_MODALIDADES,
    BloqueNumerosVista,
    BloquePremiosVista,
    CategoriaPublicada,
    DatosConcurso,
    EstadoBloque,
    Modalidad,
    nombre_categoria,
)
from quini6 import fechas
from resultados.models import (
    ESTADOS_EN_TRABAJO,
    Concurso,
    EstadoVersion,
    ModalidadConcurso,
    PremioCategoria,
    VersionNumeros,
    VersionPremios,
)

NUMEROS = "numeros"
PREMIOS = "premios"
BLOQUES = (NUMEROS, PREMIOS)

PREFETCH_CONCURSO = (
    "modalidades__versiones_numeros",
    Prefetch(
        "modalidades__versiones_premios",
        queryset=VersionPremios.objects.prefetch_related("categorias"),
    ),
)


def con_versiones(qs):
    """Precarga modalidades, versiones y categorías para no consultar por modalidad (NFR-004)."""
    return qs.prefetch_related(*PREFETCH_CONCURSO)


def cargar_concurso(numero: int) -> Concurso | None:
    return con_versiones(Concurso.objects.filter(numero=numero)).first()


def _versiones(mc: ModalidadConcurso, bloque: str) -> list:
    if bloque == NUMEROS:
        return list(mc.versiones_numeros.all())
    return list(mc.versiones_premios.all())


def _modalidades(concurso: Concurso) -> list[ModalidadConcurso]:
    orden = {m.value: i for i, m in enumerate(ORDEN_MODALIDADES)}
    return sorted(concurso.modalidades.all(), key=lambda mc: orden[mc.modalidad])


def _en_revision(mc: ModalidadConcurso, bloque: str) -> bool:
    return bool(getattr(mc, f"{bloque}_en_revision"))


def version_vigente(mc: ModalidadConcurso, bloque: str):
    """La versión ``PUBLICADA`` del bloque, o ``None``."""
    for version in _versiones(mc, bloque):
        if version.estado == EstadoVersion.PUBLICADA:
            return version
    return None


def version_en_trabajo(mc: ModalidadConcurso, bloque: str):
    """La versión en ``BORRADOR`` u ``OBSERVADO`` del bloque, o ``None``."""
    for version in _versiones(mc, bloque):
        if version.estado in ESTADOS_EN_TRABAJO:
            return version
    return None


def estado_bloque(mc: ModalidadConcurso, bloque: str) -> EstadoBloque:
    """Estado RN-16 visto por el administrador (data-model.md)."""
    if version_vigente(mc, bloque) is not None:
        return EstadoBloque.EN_REVISION if _en_revision(mc, bloque) else EstadoBloque.PUBLICADO
    trabajo = version_en_trabajo(mc, bloque)
    if trabajo is None:
        return EstadoBloque.SIN_CARGAR
    if trabajo.estado == EstadoVersion.OBSERVADO:
        return EstadoBloque.OBSERVADO
    return EstadoBloque.BORRADOR


def correccion_en_preparacion(mc: ModalidadConcurso, bloque: str) -> bool:
    return version_vigente(mc, bloque) is not None and version_en_trabajo(mc, bloque) is not None


def fecha_ultima_correccion(mc: ModalidadConcurso, bloque: str) -> date | None:
    """Fecha local de la última corrección que llegó a publicarse (RN-24, D-13 = A)."""
    fechas = [
        v.publicada_en
        for v in _versiones(mc, bloque)
        if v.es_correccion
        and v.publicada_en is not None
        and v.estado in (EstadoVersion.PUBLICADA, EstadoVersion.REEMPLAZADA)
    ]
    if not fechas:
        return None
    return timezone.localtime(max(fechas)).date()


def _elementos(concurso: Concurso) -> list[tuple[ModalidadConcurso, str]]:
    elementos = []
    for mc in _modalidades(concurso):
        if mc.modalidad_enum.tiene_extraccion_propia:
            elementos.append((mc, NUMEROS))
        elementos.append((mc, PREMIOS))
    return elementos


def completitud(concurso: Concurso) -> str:
    """RN-19: ``SIN_RESULTADOS``, ``INCOMPLETO`` o ``COMPLETO``."""
    elementos = _elementos(concurso)
    publicados = [version_vigente(mc, b) is not None for mc, b in elementos]
    if not elementos or not any(publicados):
        return "SIN_RESULTADOS"
    if all(publicados):
        return "COMPLETO"
    return "INCOMPLETO"


TEXTO_COMPLETITUD = {
    "SIN_RESULTADOS": "Resultados pendientes",
    "INCOMPLETO": "Incompleto",
    "COMPLETO": "Completo",
}
#: [005] RN-05, AC-6.6, ui/patrones.md § 4.5: la completitud es la misma insignia en todas las
#: pantallas (panel, detalle público, listados); igual que ``insigniaCompletitud`` de Next.js.
VARIANTE_COMPLETITUD = {
    "COMPLETO": ("success", "circle-check"),
    "INCOMPLETO": ("neutral", "circle-dashed"),
    "SIN_RESULTADOS": ("neutral", "circle-dashed"),
}


def insignia_completitud(codigo: str) -> dict:
    variante, icono = VARIANTE_COMPLETITUD[codigo]
    return {"texto": TEXTO_COMPLETITUD[codigo], "variante": variante, "icono": icono}


def tiene_publicaciones(concurso: Concurso) -> bool:
    return any(version_vigente(mc, b) is not None for mc, b in _elementos(concurso))


def admite_jugadas(concurso: Concurso) -> bool:
    """RN-08 (y parte de RN-07): ninguna ``VersionNumeros`` publicada o reemplazada."""
    cerradas = (EstadoVersion.PUBLICADA, EstadoVersion.REEMPLAZADA)
    for mc in concurso.modalidades.all():
        for version in mc.versiones_numeros.all():
            if version.estado in cerradas:
                return False
    return True


def admite_jugadas_nuevas(concurso: Concurso) -> bool:
    """RN-07 (enmienda del 22/12/2026): además, el sorteo es de hoy o posterior."""
    return concurso.fecha_sorteo >= fechas.hoy_buenos_aires() and admite_jugadas(concurso)


def _q_publicado() -> Q:
    return Q(modalidades__versiones_numeros__estado=EstadoVersion.PUBLICADA) | Q(
        modalidades__versiones_premios__estado=EstadoVersion.PUBLICADA
    )


def fecha_primer_sorteo_publicado() -> date | None:
    """Fecha del sorteo publicado más antiguo, para el atajo "Todo el historial" ([003] RN-04)."""
    return (
        Concurso.objects.filter(_q_publicado())
        .order_by("fecha_sorteo")
        .values_list("fecha_sorteo", flat=True)
        .first()
    )


def ultimos_resultados() -> tuple[Concurso | None, Concurso | None]:
    """RN-25: (concurso de "últimos resultados", concurso actual pendiente)."""
    orden = ("-fecha_sorteo", "-numero")
    ultimos = Concurso.objects.filter(_q_publicado()).distinct().order_by(*orden).first()
    mas_reciente = Concurso.objects.order_by(*orden).first()
    pendiente = None
    if mas_reciente is not None and (
        ultimos is None
        or (mas_reciente.fecha_sorteo, mas_reciente.numero) > (ultimos.fecha_sorteo, ultimos.numero)
    ):
        pendiente = mas_reciente
    if ultimos is not None:
        ultimos = cargar_concurso(ultimos.numero)
    if pendiente is not None:
        pendiente = cargar_concurso(pendiente.numero)
    return ultimos, pendiente


# --- Datos para el dominio -------------------------------------------------------------


def _vista_numeros(estado: EstadoBloque, version) -> BloqueNumerosVista:
    if estado.publicado and version is not None:
        return BloqueNumerosVista(estado, version.numeros)
    return BloqueNumerosVista(estado, None)


def _vista_premios(estado: EstadoBloque, version) -> BloquePremiosVista:
    if not (estado.publicado and version is not None):
        return BloquePremiosVista(estado)
    categorias = tuple(
        CategoriaPublicada(
            codigo=c.categoria,
            ganadores=c.ganadores,
            importe_categoria=c.importe_categoria,
            importe_individual=c.importe_individual,
            pozo_vacante_acumulado=c.pozo_vacante_acumulado,
        )
        for c in version.categorias.all()
    )
    return BloquePremiosVista(
        estado=estado,
        categorias=categorias,
        aciertos_categoria_ganadora=version.aciertos_categoria_ganadora,
        sin_ganadores=version.sin_ganadores,
    )


def datos_concurso(concurso: Concurso) -> DatosConcurso:
    """Solo valores publicados vigentes; ``numeros`` es ``None`` si no están publicados."""
    return _datos(concurso.fecha_sorteo, _modalidades(concurso))


def _datos(fecha_sorteo: date, mcs: Iterable[ModalidadConcurso]) -> DatosConcurso:
    numeros: dict[Modalidad, BloqueNumerosVista] = {}
    premios: dict[Modalidad, BloquePremiosVista] = {}
    modalidades = set()
    for mc in mcs:
        modalidad = mc.modalidad_enum
        modalidades.add(modalidad)
        if modalidad.tiene_extraccion_propia:
            numeros[modalidad] = _vista_numeros(
                estado_bloque(mc, NUMEROS), version_vigente(mc, NUMEROS)
            )
        premios[modalidad] = _vista_premios(
            estado_bloque(mc, PREMIOS), version_vigente(mc, PREMIOS)
        )
    return DatosConcurso(
        fecha_sorteo=fecha_sorteo,
        modalidades=frozenset(modalidades),
        numeros=numeros,
        premios=premios,
    )


@dataclass(frozen=True)
class SorteoPublico:
    """Un sorteo considerado por la simulación ([006] data-model § 2)."""

    numero: int
    fecha: date
    datos: DatosConcurso


def datos_publicados(desde: date | None, hasta: date | None) -> list[SorteoPublico]:
    """[006] R-03, RN-01, FR-004: concursos del período (extremos incluidos) con alguna
    ``VersionNumeros`` ``PUBLICADA``, del más reciente al más antiguo, con sus ``DatosConcurso``.

    Lee solo las versiones ``PUBLICADA``: lo que está en Borrador u Observado queda como
    "Sin cargar" (sin valores) y lo "En revisión" conserva sus valores publicados (los mismos
    ``DatosConcurso`` que ``datos_concurso``). Cuatro consultas sin importar cuántos sorteos:
    modalidades con su concurso, números, premios y categorías, como tuplas y no como
    instancias del ORM ([006] R-04, medida 1: la lectura era el 97 % del tiempo de simular)."""
    considerados = Concurso.objects.filter(
        modalidades__versiones_numeros__estado=EstadoVersion.PUBLICADA,
        **_filtro_periodo("", desde, hasta),
    )
    publicada = {
        "estado": EstadoVersion.PUBLICADA,
        "modalidad_concurso__concurso__in": considerados,
    }
    numeros = {
        mc_id: frozenset(seis)
        for mc_id, *seis in VersionNumeros.objects.filter(**publicada).values_list(
            "modalidad_concurso_id", "n1", "n2", "n3", "n4", "n5", "n6"
        )
    }
    versiones_premios = VersionPremios.objects.filter(**publicada).values_list(
        "id", "modalidad_concurso_id", "aciertos_categoria_ganadora", "sin_ganadores"
    )
    categorias: dict[int, list[CategoriaPublicada]] = {}
    for version_id, *valores in (
        PremioCategoria.objects.filter(**{f"version_premios__{k}": v for k, v in publicada.items()})
        .order_by("id")
        .values_list(
            "version_premios_id",
            "categoria",
            "ganadores",
            "importe_categoria",
            "importe_individual",
            "pozo_vacante_acumulado",
        )
    ):
        categorias.setdefault(version_id, []).append(CategoriaPublicada(*valores))
    premios = {
        mc_id: (tuple(categorias.get(version_id, ())), aciertos, sin_ganadores)
        for version_id, mc_id, aciertos, sin_ganadores in versiones_premios
    }

    por_concurso: dict[int, tuple[int, date, list]] = {}
    for mc_id, concurso_id, numero, fecha, modalidad, revision_n, revision_p in (
        ModalidadConcurso.objects.filter(concurso__in=considerados)
        .order_by("-concurso__fecha_sorteo", "-concurso__numero")
        .values_list(
            "id",
            "concurso_id",
            "concurso__numero",
            "concurso__fecha_sorteo",
            "modalidad",
            "numeros_en_revision",
            "premios_en_revision",
        )
    ):
        grupo = por_concurso.setdefault(concurso_id, (numero, fecha, []))
        grupo[2].append((mc_id, Modalidad(modalidad), revision_n, revision_p))

    sorteos = []
    for numero, fecha, grupo in por_concurso.values():
        datos = DatosConcurso(fecha_sorteo=fecha, modalidades=frozenset(m for _, m, _, _ in grupo))
        for mc_id, modalidad, revision_n, revision_p in grupo:
            if modalidad.tiene_extraccion_propia:
                seis = numeros.get(mc_id)
                datos.numeros[modalidad] = BloqueNumerosVista(_estado(seis, revision_n), seis)
            publicados = premios.get(mc_id, ())
            datos.premios[modalidad] = BloquePremiosVista(
                _estado(publicados or None, revision_p), *publicados
            )
        sorteos.append(SorteoPublico(numero, fecha, datos))
    return sorteos


def _estado(publicado, en_revision: bool) -> EstadoBloque:
    """``estado_bloque`` cuando solo se leyó lo publicado (Borrador u Observado → Sin cargar)."""
    if publicado is None:
        return EstadoBloque.SIN_CARGAR
    return EstadoBloque.EN_REVISION if en_revision else EstadoBloque.PUBLICADO


# --- Vista pública -----------------------------------------------------------------------


@dataclass
class CategoriaVista:
    codigo: str
    nombre: str
    condicion: str
    ganadores: int | None
    importe_categoria: object
    importe_individual: object
    pozo_vacante_acumulado: object


@dataclass
class ModalidadPublica:
    modalidad: Modalidad
    nombre: str
    estado_numeros: EstadoBloque
    numeros: list[int] | None = None
    fuente_numeros: tuple[str, date | None] | None = None
    revision_numeros: bool = False
    corregido_numeros: date | None = None
    conjunto: list[int] | None = None  # solo Premio Extra
    estado_premios: EstadoBloque = EstadoBloque.SIN_CARGAR
    categorias: list[CategoriaVista] = field(default_factory=list)
    aciertos_categoria_ganadora: int | None = None
    sin_ganadores: bool = False
    fuente_premios: tuple[str, date | None] | None = None
    revision_premios: bool = False
    corregido_premios: date | None = None

    @property
    def es_premio_extra(self) -> bool:
        return self.modalidad is Modalidad.PREMIO_EXTRA

    @property
    def numeros_publicados(self) -> bool:
        return self.estado_numeros.publicado

    @property
    def premios_publicados(self) -> bool:
        return self.estado_premios.publicado

    @property
    def con_pozo(self) -> bool:
        """[005] AC-6.5: la tabla de premios lleva la columna del pozo si alguna categoría
        lo tiene."""
        return any(c.pozo_vacante_acumulado is not None for c in self.categorias)

    @property
    def texto_estado_numeros(self) -> str:
        return texto_estado_publico(self.estado_numeros)


@dataclass
class VistaConcurso:
    concurso: Concurso
    completitud: str
    modalidades: list[ModalidadPublica]

    @property
    def fuente_unica(self) -> str:
        """La fuente de todos los bloques publicados, si es la misma; si no, cadena vacía."""
        fuentes = {
            f[0] for m in self.modalidades for f in (m.fuente_numeros, m.fuente_premios) if f
        }
        return fuentes.pop() if len(fuentes) == 1 else ""

    @property
    def texto_completitud(self) -> str:
        return TEXTO_COMPLETITUD[self.completitud]

    def modalidad(self, modalidad: Modalidad) -> ModalidadPublica | None:
        for m in self.modalidades:
            if m.modalidad is modalidad:
                return m
        return None


def texto_estado_publico(estado: EstadoBloque) -> str:
    """RN-20."""
    if estado is EstadoBloque.SIN_CARGAR:
        return "Resultado pendiente"
    if estado in (EstadoBloque.BORRADOR, EstadoBloque.OBSERVADO):
        return "Pendiente de validación"
    if estado is EstadoBloque.EN_REVISION:
        return "Información en revisión"
    return "Publicado"


def estado_premio_extra(estados: list[EstadoBloque]) -> EstadoBloque:
    """RN-20: estado del conjunto de Premio Extra a partir de sus tres extracciones."""
    if any(e is EstadoBloque.SIN_CARGAR for e in estados):
        return EstadoBloque.SIN_CARGAR
    if any(e in (EstadoBloque.BORRADOR, EstadoBloque.OBSERVADO) for e in estados):
        return EstadoBloque.BORRADOR
    if any(e is EstadoBloque.EN_REVISION for e in estados):
        return EstadoBloque.EN_REVISION
    return EstadoBloque.PUBLICADO


def _condicion(codigo: str, version) -> str:
    """Cantidad de aciertos o condición que define la categoría (AC-1.7)."""
    if codigo in ACIERTOS_CATEGORIA:
        return f"{ACIERTOS_CATEGORIA[codigo]} aciertos"
    if version.sin_ganadores:
        return "Sin ganadores"
    if version.aciertos_categoria_ganadora is not None:
        return f"{version.aciertos_categoria_ganadora} aciertos"
    return "Categoría ganadora no publicada"


def _fuente(version) -> tuple[str, date | None] | None:
    if version is None:
        return None
    return (version.fuente_descripcion, version.fuente_fecha_consulta)


def vista_publica_concurso(concurso: Concurso) -> VistaConcurso:
    por_modalidad = {mc.modalidad_enum: mc for mc in _modalidades(concurso)}
    resultado: list[ModalidadPublica] = []
    for modalidad in ORDEN_MODALIDADES:
        mc = por_modalidad.get(modalidad)
        if mc is None:
            continue
        vista = ModalidadPublica(
            modalidad=modalidad, nombre=modalidad.nombre, estado_numeros=EstadoBloque.SIN_CARGAR
        )
        if modalidad.tiene_extraccion_propia:
            vista.estado_numeros = estado_bloque(mc, NUMEROS)
            if vista.estado_numeros.publicado:
                version = version_vigente(mc, NUMEROS)
                vista.numeros = sorted(version.numeros)
                vista.fuente_numeros = _fuente(version)
                vista.revision_numeros = vista.estado_numeros is EstadoBloque.EN_REVISION
                vista.corregido_numeros = fecha_ultima_correccion(mc, NUMEROS)
        else:
            estados = []
            conjuntos = []
            for m in MODALIDADES_PREMIO_EXTRA:
                otro = por_modalidad.get(m)
                estado = estado_bloque(otro, NUMEROS) if otro else EstadoBloque.SIN_CARGAR
                estados.append(estado)
                if estado.publicado:
                    conjuntos.append(version_vigente(otro, NUMEROS).numeros)
            vista.estado_numeros = estado_premio_extra(estados)
            if vista.estado_numeros.publicado and len(conjuntos) == 3:
                vista.conjunto = sorted(conjunto_premio_extra(*conjuntos))
                vista.revision_numeros = vista.estado_numeros is EstadoBloque.EN_REVISION
                fechas = [
                    fecha_ultima_correccion(por_modalidad[m], NUMEROS)
                    for m in MODALIDADES_PREMIO_EXTRA
                ]
                fechas = [f for f in fechas if f]
                vista.corregido_numeros = max(fechas) if fechas else None

        vista.estado_premios = estado_bloque(mc, PREMIOS)
        if vista.estado_premios.publicado:
            version = version_vigente(mc, PREMIOS)
            vista.fuente_premios = _fuente(version)
            vista.revision_premios = vista.estado_premios is EstadoBloque.EN_REVISION
            vista.corregido_premios = fecha_ultima_correccion(mc, PREMIOS)
            vista.aciertos_categoria_ganadora = version.aciertos_categoria_ganadora
            vista.sin_ganadores = version.sin_ganadores
            orden_cat = {c: i for i, c in enumerate(modalidad.categorias)}
            for cat in sorted(version.categorias.all(), key=lambda c: orden_cat[c.categoria]):
                vista.categorias.append(
                    CategoriaVista(
                        codigo=cat.categoria,
                        nombre=nombre_categoria(
                            modalidad, cat.categoria, version.aciertos_categoria_ganadora
                        ),
                        condicion=_condicion(cat.categoria, version),
                        ganadores=cat.ganadores,
                        importe_categoria=cat.importe_categoria,
                        importe_individual=cat.importe_individual,
                        pozo_vacante_acumulado=cat.pozo_vacante_acumulado,
                    )
                )
        resultado.append(vista)
    return VistaConcurso(
        concurso=concurso, completitud=completitud(concurso), modalidades=resultado
    )


def modalidad_concurso(concurso: Concurso, modalidad: Modalidad) -> ModalidadConcurso | None:
    for mc in concurso.modalidades.all():
        if mc.modalidad == modalidad.value:
            return mc
    return None


# --- Historial (US7) ---------------------------------------------------------------------


def historial_cambios(concurso: Concurso):
    """Entradas de ``RegistroCambio`` de un concurso, de la más reciente a la más antigua."""
    from resultados.models import RegistroCambio

    return list(
        RegistroCambio.objects.filter(concurso=concurso)
        .select_related("autor")
        .order_by("-fecha_hora", "-id")
    )


def _vigente_en(versiones: list, momento, inclusive: bool):
    """La versión que estaba publicada en ``momento`` (justo antes si no es ``inclusive``)."""
    for v in versiones:
        if v.publicada_en is None:
            continue
        publicada = v.publicada_en <= momento if inclusive else v.publicada_en < momento
        if v.reemplazada_en is None:
            vigente = True
        else:
            vigente = v.reemplazada_en > momento if inclusive else v.reemplazada_en >= momento
        if publicada and vigente:
            return v
    return None


def _datos_en(concurso: Concurso, momento, inclusive: bool) -> DatosConcurso:
    numeros: dict[Modalidad, BloqueNumerosVista] = {}
    premios: dict[Modalidad, BloquePremiosVista] = {}
    modalidades = set()
    for mc in _modalidades(concurso):
        modalidad = mc.modalidad_enum
        modalidades.add(modalidad)
        if modalidad.tiene_extraccion_propia:
            v = _vigente_en(_versiones(mc, NUMEROS), momento, inclusive)
            numeros[modalidad] = _vista_numeros(
                EstadoBloque.PUBLICADO if v else EstadoBloque.SIN_CARGAR, v
            )
        v = _vigente_en(_versiones(mc, PREMIOS), momento, inclusive)
        premios[modalidad] = _vista_premios(
            EstadoBloque.PUBLICADO if v else EstadoBloque.SIN_CARGAR, v
        )
    return DatosConcurso(concurso.fecha_sorteo, frozenset(modalidades), numeros, premios)


def historial_versiones(concurso: Concurso) -> list[tuple[date, DatosConcurso, DatosConcurso]]:
    """Datos publicados vigentes justo antes y justo después de cada corrección publicada,
    en orden cronológico (insumo de ``dominio.comparacion.cambio_por_correccion``, P-03)."""
    momentos = set()
    for mc in _modalidades(concurso):
        for bloque in BLOQUES:
            for v in _versiones(mc, bloque):
                if (
                    v.es_correccion
                    and v.publicada_en is not None
                    and v.estado in (EstadoVersion.PUBLICADA, EstadoVersion.REEMPLAZADA)
                ):
                    momentos.add(v.publicada_en)
    return [
        (
            timezone.localtime(m).date(),
            _datos_en(concurso, m, inclusive=False),
            _datos_en(concurso, m, inclusive=True),
        )
        for m in sorted(momentos)
    ]


# --- [004] Solo administración: valores, origen y comparación de un bloque (R-10, R-11) ------
#
# Ninguna consulta pública lee lo que sigue (tests/unit/carga/test_estructura_004.py): solo el
# panel del sorteo y la revisión para publicar, que son de nivel Admin.


def claves_bloque(modalidad: Modalidad, bloque: str) -> list[str]:
    from dominio.carga.rotulos import claves_premios

    return ["numeros"] if bloque == NUMEROS else claves_premios(modalidad)


def valores_de_version(version) -> dict:
    """Valores de una versión por clave de dato ([004] R-10): ``numeros`` o, en premios,
    ``aciertos_categoria_ganadora``, ``sin_ganadores`` y ``{CATEGORIA}.{campo}``."""
    if isinstance(version, VersionNumeros):
        return {"numeros": version.numeros}
    valores = {
        "aciertos_categoria_ganadora": version.aciertos_categoria_ganadora,
        "sin_ganadores": version.sin_ganadores,
    }
    for c in version.categorias.all():
        for campo in (
            "ganadores",
            "importe_categoria",
            "importe_individual",
            "pozo_vacante_acumulado",
        ):
            valores[f"{c.categoria}.{campo}"] = getattr(c, campo)
    return valores


def texto_valor(clave: str, valor) -> str:
    """El valor formateado es-AR ([003] contracts/formatos.md) o "No disponible"."""
    from dominio.mensajes import mensaje
    from quini6.templatetags.formato_ar import cantidad_ar, dos_digitos, pesos

    if valor is None:
        return mensaje("dato.no_disponible")
    if clave == "numeros":
        return " ".join(dos_digitos(n) for n in sorted(valor))
    if clave == "sin_ganadores":
        from dominio.extraccion.tipos import SIN_GANADORES

        return SIN_GANADORES if valor else "—"
    if clave.endswith(".ganadores") or clave == "aciertos_categoria_ganadora":
        return cantidad_ar(valor)
    return pesos(valor)


def _datos_origen(origen, actuales: dict, modalidad: Modalidad, bloque: str) -> list[dict]:
    """[004] R-10, P-02: los metadatos por dato, solo de los datos que conservan el valor que
    escribió la carga (un dato cambiado a mano se muestra sin la procedencia del archivo)."""
    from dominio.carga.rotulos import rotulo_dato
    from dominio.carga.tipos import valor_json
    from dominio.mensajes import mensaje

    datos = []
    for clave in claves_bloque(modalidad, bloque):
        meta = (origen.datos or {}).get(clave)
        if not meta or valor_json(actuales.get(clave)) != meta.get("valor"):
            continue
        marcas = []
        if meta.get("sin_corroborar"):
            marcas.append(mensaje("carga.marca_sin_corroborar"))
        if meta.get("calculo"):
            marcas.append(mensaje("carga.marca_calculado", calculo=meta["calculo"]))
        if meta.get("conservado"):
            marcas.append(mensaje("carga.marca_conservado"))
        procedencia = list(meta.get("procedencia") or [])
        observaciones = list(meta.get("observaciones") or [])
        if not (procedencia or marcas or meta.get("discrepancia") or observaciones):
            continue
        datos.append(
            {
                "clave": clave,
                "rotulo": rotulo_dato(clave),
                "procedencia": procedencia,
                "discrepancia": meta.get("discrepancia"),
                "observaciones": observaciones,
                "marcas": marcas,
            }
        )
    return datos


def origen_de_bloque(version) -> dict | None:
    """[004] FR-018, AC-2.2, AC-5.3: de qué archivo y carga vienen los valores de la versión, la
    fuente registrada, el estado del sorteo en el archivo y los metadatos por dato. ``None`` si la
    versión no se cargó desde un archivo."""
    from resultados.models import OrigenVersion

    if version is None:
        return None
    campo = "version_numeros" if isinstance(version, VersionNumeros) else "version_premios"
    origen = (
        OrigenVersion.objects.select_related("archivo", "cargado_por")
        .filter(**{campo: version})
        .first()
    )
    if origen is None:
        return None
    modalidad = version.modalidad_concurso.modalidad_enum
    bloque = NUMEROS if isinstance(version, VersionNumeros) else PREMIOS
    archivo = origen.archivo
    sorteo = origen.sorteo or {}
    fuente = version.fuente_descripcion or ""
    if version.fuente_fecha_consulta:
        from quini6.templatetags.formato_ar import fecha_ar

        fuente = f"{fuente} ({fecha_ar(version.fuente_fecha_consulta)})" if fuente else ""
    return {
        "archivo": archivo.nombre,
        "carga": archivo.carga_id,
        "descarga": f"/administracion/cargas/{archivo.carga_id}/archivos/{archivo.orden}/",
        "cargado_en": origen.cargado_en,
        "cargado_por": origen.cargado_por.email,
        "version_contrato": archivo.version_contrato,
        "fuente_texto": fuente,
        "sorteo": {
            "estado_texto": sorteo.get("estado", ""),
            "motivos": list(sorteo.get("motivos") or []),
            "combina_fuentes": bool(sorteo.get("combina_fuentes")),
            "sin_corroborar": bool(sorteo.get("sin_corroborar")),
        },
        "datos": _datos_origen(origen, valores_de_version(version), modalidad, bloque),
    }


def comparacion_de_bloque(version) -> list[dict] | None:
    """[004] FR-019, AC-2.3, R-11: "Publicado vigente | Nuevo" por dato, para una versión en
    trabajo con origen de archivo sobre un bloque con versión publicada vigente; ``None`` si no
    corresponde. ``cambia`` señala por texto los datos que cambian."""
    from dominio.carga.rotulos import rotulo_dato
    from dominio.carga.tipos import valor_json
    from resultados.models import OrigenVersion

    if version is None or not version.en_trabajo:
        return None
    campo = "version_numeros" if isinstance(version, VersionNumeros) else "version_premios"
    if not OrigenVersion.objects.filter(**{campo: version}).exists():
        return None
    mc = version.modalidad_concurso
    vigente = (
        type(version).objects.filter(modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA).first()
    )
    if vigente is None:
        return None
    bloque = NUMEROS if isinstance(version, VersionNumeros) else PREMIOS
    nuevos, publicados = valores_de_version(version), valores_de_version(vigente)
    filas = []
    for clave in claves_bloque(mc.modalidad_enum, bloque):
        antes, ahora = publicados.get(clave), nuevos.get(clave)
        filas.append(
            {
                "clave": clave,
                "rotulo": rotulo_dato(clave),
                "publicado": texto_valor(clave, antes),
                "nuevo": texto_valor(clave, ahora),
                "cambia": valor_json(antes) != valor_json(ahora),
            }
        )
    return filas


# --- [004] Ampliación: contexto de revisión y resumen del listado (R-22, R-23) --------------
#
# Solo administración (como la sección anterior): la situación de revisión y los bloques
# pendientes nunca llegan a una consulta pública.


def clave_version(version) -> tuple[str, int]:
    """Clave estable de una versión de números o de premios (los ``pk`` se repiten entre tablas)."""
    return (NUMEROS if isinstance(version, VersionNumeros) else PREMIOS, version.pk)


@dataclass(frozen=True)
class ContextoRevision:
    """Lo que ``revisar_para_publicar`` necesita, además de la versión (R-23).

    ``otras_numeros``: números actuales (en trabajo o, si no, publicados) de las otras modalidades
    con extracción propia del sorteo, para [001] RN-22. ``vigente``: la versión publicada del
    bloque cuando la versión tiene ``OrigenVersion`` (para la pérdida de dato de [004] RN-11).
    ``sin_corroborar``: algún dato con la marca "Sin corroborar" de la carga que conserva el valor
    del archivo, o el sorteo entero sin corroborar (RN-12)."""

    otras_numeros: dict = field(default_factory=dict)
    tiene_origen: bool = False
    vigente: object = None
    sin_corroborar: bool = False


def _sin_corroborar(origen, version) -> bool:
    from dominio.carga.tipos import valor_json

    if origen is None:
        return False
    if (origen.sorteo or {}).get("sin_corroborar"):
        return True
    actuales = valores_de_version(version)
    return any(
        meta.get("sin_corroborar") and valor_json(actuales.get(clave)) == meta.get("valor")
        for clave, meta in (origen.datos or {}).items()
        if isinstance(meta, dict)
    )


def contextos_revision(versiones) -> dict[tuple[str, int], ContextoRevision]:
    """Contexto de muchas versiones con un número fijo de consultas, sin consultas por bloque
    (R-22, NFR-009). Las versiones deben traer ``modalidad_concurso`` (``select_related``)."""
    from django.db.models import prefetch_related_objects

    from resultados.models import OrigenVersion

    versiones = list(versiones)
    if not versiones:
        return {}
    numeros_v = [v for v in versiones if isinstance(v, VersionNumeros)]
    premios_v = [v for v in versiones if isinstance(v, VersionPremios)]
    prefetch_related_objects(premios_v, "categorias")

    # Números actuales por sorteo y modalidad: en trabajo primero, si no, el publicado.
    actuales: dict[int, dict[str, tuple[int, frozenset]]] = {}
    concursos = {v.modalidad_concurso.concurso_id for v in numeros_v}
    if concursos:
        filas = VersionNumeros.objects.filter(
            modalidad_concurso__concurso_id__in=concursos,
            estado__in=(*ESTADOS_EN_TRABAJO, EstadoVersion.PUBLICADA),
        ).values_list(
            "modalidad_concurso_id",
            "modalidad_concurso__concurso_id",
            "modalidad_concurso__modalidad",
            "estado",
            "n1",
            "n2",
            "n3",
            "n4",
            "n5",
            "n6",
        )
        for mc_id, concurso_id, modalidad, estado, *ns in filas:
            por_modalidad = actuales.setdefault(concurso_id, {})
            if estado == EstadoVersion.PUBLICADA and modalidad in por_modalidad:
                continue
            por_modalidad[modalidad] = (mc_id, frozenset(ns))

    # Orígenes de las versiones (una consulta por tabla de versiones).
    origenes: dict[tuple[str, int], object] = {}
    if numeros_v:
        for o in OrigenVersion.objects.filter(version_numeros__in=numeros_v):
            origenes[(NUMEROS, o.version_numeros_id)] = o
    if premios_v:
        for o in OrigenVersion.objects.filter(version_premios__in=premios_v):
            origenes[(PREMIOS, o.version_premios_id)] = o

    # Publicadas vigentes de los bloques con origen (para la pérdida de dato).
    vigentes: dict[tuple[str, int], object] = {}
    for modelo, bloque, lista in (
        (VersionNumeros, NUMEROS, numeros_v),
        (VersionPremios, PREMIOS, premios_v),
    ):
        mcs = {v.modalidad_concurso_id for v in lista if (bloque, v.pk) in origenes}
        if not mcs:
            continue
        qs = modelo.objects.filter(modalidad_concurso_id__in=mcs, estado=EstadoVersion.PUBLICADA)
        if modelo is VersionPremios:
            qs = qs.prefetch_related("categorias")
        for vigente in qs:
            vigentes[(bloque, vigente.modalidad_concurso_id)] = vigente

    contextos = {}
    for version in versiones:
        clave = clave_version(version)
        bloque, mc = clave[0], version.modalidad_concurso
        otras = {}
        if bloque == NUMEROS:
            for modalidad, (mc_id, numeros) in actuales.get(mc.concurso_id, {}).items():
                enum = Modalidad(modalidad)
                if mc_id != mc.pk and enum.tiene_extraccion_propia and numeros:
                    otras[enum] = numeros
        origen = origenes.get(clave)
        vigente = vigentes.get((bloque, mc.pk)) if origen is not None else None
        if vigente is not None and vigente.pk == version.pk:
            vigente = None
        contextos[clave] = ContextoRevision(
            otras_numeros=otras,
            tiene_origen=origen is not None,
            vigente=vigente,
            sin_corroborar=_sin_corroborar(origen, version),
        )
    return contextos


def contexto_revision(version) -> ContextoRevision:
    """El contexto de una sola versión (publicación individual)."""
    if not hasattr(version, "modalidad_concurso"):
        raise ValueError("La versión debe tener su modalidad.")
    return contextos_revision([version])[clave_version(version)]


@dataclass(frozen=True)
class BloqueResumen:
    """Estado de un bloque para el listado, sin precargar categorías (R-22)."""

    bloque: str
    estado: EstadoBloque
    correccion_en_preparacion: bool = False


@dataclass
class ResumenSorteo:
    """Resumen de un sorteo para el listado: modalidades y bloques con su estado (RN-16), la
    completitud (RN-19) y si tiene bloques pendientes (RN-22)."""

    concurso_id: int
    modalidades: list[tuple[Modalidad, list[BloqueResumen]]] = field(default_factory=list)

    @property
    def bloques(self) -> list[BloqueResumen]:
        return [b for _, bloques in self.modalidades for b in bloques]

    @property
    def resumen_modalidades(self):
        """[005] AC-5.5, R-04: el resumen de una línea de la columna "Modalidad"."""
        from dominio.resumen_modalidades import resumir

        return resumir((b.estado, b.correccion_en_preparacion) for b in self.bloques)

    @property
    def completitud(self) -> str:
        publicados = [b.estado.publicado for b in self.bloques]
        if not publicados or not any(publicados):
            return "SIN_RESULTADOS"
        return "COMPLETO" if all(publicados) else "INCOMPLETO"

    @property
    def tiene_pendientes(self) -> bool:
        return any(
            b.estado in (EstadoBloque.BORRADOR, EstadoBloque.OBSERVADO)
            or b.correccion_en_preparacion
            for b in self.bloques
        )


def resumen_por_bloque(concurso_ids) -> dict[int, ResumenSorteo]:
    """[004] R-22: estado de cada bloque de muchos sorteos con tres consultas planas
    (``values()`` sobre modalidades y versiones), sin precargar categorías."""
    concurso_ids = list(concurso_ids)
    if not concurso_ids:
        return {}
    estados: dict[tuple[str, int], set[str]] = {}
    for bloque, modelo in ((NUMEROS, VersionNumeros), (PREMIOS, VersionPremios)):
        filas = modelo.objects.filter(
            modalidad_concurso__concurso_id__in=concurso_ids,
            estado__in=(*ESTADOS_EN_TRABAJO, EstadoVersion.PUBLICADA),
        ).values_list("modalidad_concurso_id", "estado")
        for mc_id, estado in filas:
            estados.setdefault((bloque, mc_id), set()).add(estado)
    orden = {m.value: i for i, m in enumerate(ORDEN_MODALIDADES)}
    resumenes = {cid: ResumenSorteo(cid) for cid in concurso_ids}
    filas_mc = sorted(
        ModalidadConcurso.objects.filter(concurso_id__in=concurso_ids).values_list(
            "id", "concurso_id", "modalidad", "numeros_en_revision", "premios_en_revision"
        ),
        key=lambda f: orden[f[2]],
    )
    for mc_id, concurso_id, modalidad, rev_numeros, rev_premios in filas_mc:
        enum = Modalidad(modalidad)
        bloques = []
        for bloque, en_revision in ((NUMEROS, rev_numeros), (PREMIOS, rev_premios)):
            if bloque == NUMEROS and not enum.tiene_extraccion_propia:
                continue
            presentes = estados.get((bloque, mc_id), set())
            trabajo = presentes & set(ESTADOS_EN_TRABAJO)
            if EstadoVersion.PUBLICADA in presentes:
                estado = EstadoBloque.EN_REVISION if en_revision else EstadoBloque.PUBLICADO
            elif EstadoVersion.OBSERVADO in trabajo:
                estado = EstadoBloque.OBSERVADO
            elif trabajo:
                estado = EstadoBloque.BORRADOR
            else:
                estado = EstadoBloque.SIN_CARGAR
            bloques.append(
                BloqueResumen(
                    bloque,
                    estado,
                    correccion_en_preparacion=EstadoVersion.PUBLICADA in presentes
                    and bool(trabajo),
                )
            )
        resumenes[concurso_id].modalidades.append((enum, bloques))
    return resumenes


def versiones_pendientes(concurso_ids) -> list:
    """Versiones en Borrador u Observado de los sorteos, con su modalidad y su sorteo."""
    concurso_ids = list(concurso_ids)
    if not concurso_ids:
        return []
    filtro = {"estado__in": ESTADOS_EN_TRABAJO, "modalidad_concurso__concurso_id__in": concurso_ids}
    return [
        *VersionNumeros.objects.filter(**filtro).select_related("modalidad_concurso__concurso"),
        *VersionPremios.objects.filter(**filtro).select_related("modalidad_concurso__concurso"),
    ]


#: [004] RN-21: 50 sorteos por página en "Administrar sorteos".
TAMANO_PAGINA_SORTEOS = 50

#: [004] AC-7.1, contracts/componentes.md § 4.1: variante e icono de cada situación de revisión
#: (iconos de la lista cerrada de [003] componentes.md § 2; siempre con texto).
PRESENTACION_REVISION = {
    "con_errores": ("revision-error", "circle-x"),
    "individual": ("revision-individual", "triangle-alert"),
    "con_advertencias": ("revision-advertencia", "triangle-alert"),  # [005] § 4.5
    "listo": ("revision-listo", "circle-check"),
    "sin_pendientes": ("revision-sin-pendientes", "circle-dashed"),
}


def vista_revision(revision) -> dict:
    """[004] AC-7.1, AC-7.2: texto ("Con errores bloqueantes: 2 bloques"), variante e icono de
    una ``RevisionSorteo`` (lo usan la plantilla ``_insignia_revision.html`` y la API)."""
    from dominio.mensajes import MENSAJES, mensaje

    situacion = revision.situacion
    nombre = MENSAJES[situacion.clave]
    if revision.bloques_afectados > 1:
        texto = mensaje("revision.bloques", situacion=nombre, n=revision.bloques_afectados)
    elif revision.bloques_afectados == 1:
        texto = mensaje("revision.un_bloque", situacion=nombre)
    else:
        texto = nombre
    clase, icono = PRESENTACION_REVISION[situacion.value]
    return {
        "situacion": situacion.name,
        "valor": situacion.value,
        "nombre": nombre,
        "texto": texto,
        "bloques": revision.bloques_afectados,
        "clase": clase,
        "icono": icono,
    }


def texto_resumen_filtros(filtros) -> str:
    """[004] AC-6.6: "Filtros: año 2024 · revisión: con errores bloqueantes"; vacío sin filtros."""
    from dominio.mensajes import MENSAJES, mensaje
    from quini6.templatetags.formato_ar import fecha_ar

    def _o_puntos(valor, formato=str):
        return "…" if valor is None else formato(valor)

    partes = []
    for clave, valores in filtros.resumen():
        if clave == "listado.resumen_fecha":
            valores = {k: _o_puntos(v, fecha_ar) for k, v in valores.items()}
        elif clave == "listado.resumen_numero":
            valores = {k: _o_puntos(v) for k, v in valores.items()}
        elif clave == "listado.resumen_estado":
            valores = {"estado": texto_filtro_estado(valores["estado"]).lower()}
        elif clave == "listado.resumen_revision":
            valores = {"revision": MENSAJES[valores["revision"].clave].lower()}
        partes.append(mensaje(clave, **valores))
    return mensaje("listado.resumen", filtros=" · ".join(partes)) if partes else ""


#: [005] R-05: rótulo de cada filtro de "Administrar sorteos", en el orden del formulario.
ROTULOS_FILTROS = {
    "anio": "listado.anio",
    "numero_desde": "listado.numero_desde",
    "numero_hasta": "listado.numero_hasta",
    "fecha_desde": "listado.fecha_desde",
    "fecha_hasta": "listado.fecha_hasta",
    "estado": "listado.estado",
    "revision": "listado.revision",
}


def texto_filtro_estado(codigo: str) -> str:
    """Texto de un valor del filtro "Estado": la completitud o, [004] D-24, "No publicados"."""
    from dominio.filtros_sorteos import NO_PUBLICADO
    from dominio.mensajes import MENSAJES

    if codigo == NO_PUBLICADO:
        return MENSAJES["listado.no_publicados"]
    return TEXTO_COMPLETITUD[codigo]


def filtros_aplicados_sorteos(leidos, parametros, anios: Iterable[int]) -> list:
    """[005] HU-05, RN-04, R-05: los filtros válidos aplicados, cada uno con su enlace para
    quitarlo (``quini6.tablas.filtros_aplicados``). La usan la vista y la API, así las dos
    interfaces muestran lo mismo. Con un filtro inválido ([004] AC-6.8) quedan solo los válidos:
    los demás se vuelven a leer sin los campos con error."""
    from dominio.filtros_sorteos import (
        ESTADO_TODOS,
        TODOS,
        ErroresFiltros,
        FiltrosSorteos,
        leer_filtros,
    )
    from dominio.mensajes import MENSAJES
    from quini6.tablas import filtros_aplicados
    from quini6.templatetags.formato_ar import fecha_ar

    if isinstance(leidos, ErroresFiltros):
        validos = {k: v for k, v in leidos.valores.items() if k not in leidos.por_campo}
        leidos = leer_filtros(validos, anios)
        if not isinstance(leidos, FiltrosSorteos):
            return []
    valores: dict[str, str] = {}
    for campo in ROTULOS_FILTROS:
        valor = getattr(leidos, campo)
        if valor is None or valor == TODOS:
            continue
        if campo in ("fecha_desde", "fecha_hasta"):
            valores[campo] = fecha_ar(valor)
        elif campo == "estado":
            valores[campo] = texto_filtro_estado(valor)
        elif campo == "revision":
            valores[campo] = MENSAJES[valor.clave]
        else:
            valores[campo] = str(valor)
    rotulos = {campo: MENSAJES[clave] for campo, clave in ROTULOS_FILTROS.items()}
    # D-24: quitar "Estado" muestra todos los sorteos (sin él volvería "No publicados").
    return filtros_aplicados(parametros, rotulos, valores, al_quitar={"estado": ESTADO_TODOS})


def opciones_estado() -> list[tuple[str, str]]:
    """Valores del filtro "Estado": "Todos" ([004] D-24) y los de [001] RN-19, con el texto de la
    columna "Estado". La opción vacía del formulario es "No publicados" (el valor por defecto)."""
    from dominio.filtros_sorteos import ESTADO_TODOS, ESTADOS
    from dominio.mensajes import MENSAJES

    return [(ESTADO_TODOS, MENSAJES["listado.todos"])] + [
        (valor, TEXTO_COMPLETITUD[codigo]) for valor, codigo in ESTADOS.items()
    ]


def es_no_publicado(resumen) -> bool:
    """[004] D-24: algún bloque sin publicar o con trabajo pendiente (borrador, observado o una
    corrección en preparación). Incluye toda situación de revisión salvo "Sin pendientes" de un
    sorteo completo, así los conteos de la entrada coinciden con el listado (AC-11.2)."""
    return resumen.completitud != "COMPLETO" or resumen.tiene_pendientes


def opciones_revision() -> list[tuple[str, str]]:
    """Valores del filtro "Revisión": los cinco de RN-22, en su orden de prioridad."""
    from dominio.mensajes import MENSAJES
    from dominio.revision_sorteo import SituacionRevision

    return [(s.value, MENSAJES[s.clave]) for s in SituacionRevision]


def anios_con_sorteos() -> list[int]:
    """Años con sorteos cargados, del más reciente al más antiguo (AC-6.2)."""
    return sorted({d.year for d in Concurso.objects.dates("fecha_sorteo", "year")}, reverse=True)


def _sorteos_filtrados(filtros):
    qs = Concurso.objects.order_by("-fecha_sorteo", "-numero")
    if filtros.anio is not None:
        qs = qs.filter(fecha_sorteo__year=filtros.anio)
    if filtros.numero_desde is not None:
        qs = qs.filter(numero__gte=filtros.numero_desde)
    if filtros.numero_hasta is not None:
        qs = qs.filter(numero__lte=filtros.numero_hasta)
    if filtros.fecha_desde is not None:
        qs = qs.filter(fecha_sorteo__gte=filtros.fecha_desde)
    if filtros.fecha_hasta is not None:
        qs = qs.filter(fecha_sorteo__lte=filtros.fecha_hasta)
    return qs


@dataclass
class SorteoListado:
    """Una fila del listado: el sorteo, sus bloques, su completitud y su situación de revisión."""

    concurso: Concurso
    resumen: ResumenSorteo
    revision: object  # dominio.revision_sorteo.RevisionSorteo

    @property
    def completitud(self) -> str:
        return self.resumen.completitud

    @property
    def texto_completitud(self) -> str:
        return TEXTO_COMPLETITUD[self.resumen.completitud]


def ids_filtrados(filtros, hoy: date | None = None) -> tuple[list[int], dict, dict]:
    """[004] R-21, R-22: ids de los sorteos que cumplen los filtros, en el orden del listado.

    Año, número y fecha van a la base. "Estado" usa ``resumen_por_bloque``; "Revisión" evalúa
    solo los sorteos con bloques pendientes. Devuelve también los resúmenes y las revisiones ya
    calculados (para no repetirlos al armar la página)."""

    ids = list(_sorteos_filtrados(filtros).values_list("id", flat=True))
    resumenes: dict = {}
    revisiones: dict = {}
    from dominio.filtros_sorteos import NO_PUBLICADO, TODOS

    if filtros.estado != TODOS or filtros.revision is not None:
        resumenes = resumen_por_bloque(ids)
        if filtros.estado == NO_PUBLICADO:
            ids = [i for i in ids if es_no_publicado(resumenes[i])]
        elif filtros.estado != TODOS:
            ids = [i for i in ids if resumenes[i].completitud == filtros.estado]
        if filtros.revision is not None:
            situaciones, revisiones = _situaciones_revision(ids, resumenes, hoy)
            ids = [i for i in ids if situaciones[i] is filtros.revision]
    return ids, resumenes, revisiones


def _situaciones_revision(ids, resumenes, hoy) -> tuple[dict, dict]:
    """[004] RN-22, [005] R-09: la situación de revisión de cada sorteo; solo se evalúan los que
    tienen bloques pendientes. La usan el filtro "Revisión" y el conteo de la entrada (HU-11)."""
    from dominio.revision_sorteo import SIN_PENDIENTES
    from resultados.servicios import revision_de_sorteos

    pendientes = [i for i in ids if resumenes[i].tiene_pendientes]
    revisiones = revision_de_sorteos(pendientes, hoy)
    return {i: revisiones.get(i, SIN_PENDIENTES).situacion for i in ids}, revisiones


def conteo_revision(hoy: date | None = None) -> Counter:
    """[005] HU-11, R-09, T150: cuántos sorteos hay en cada situación de revisión, con la **misma**
    evaluación que el filtro "Revisión" del listado (AC-11.2: el total coincide por construcción).
    Se calcula en cada consulta; nada se guarda (NFR-006)."""
    ids = list(Concurso.objects.values_list("id", flat=True))
    situaciones, _ = _situaciones_revision(ids, resumen_por_bloque(ids), hoy)
    return Counter(situaciones.values())


def listado_admin(filtros, pagina, hoy: date | None = None):
    """[004] FR-030, FR-031, FR-033: la página ``pagina`` (50 sorteos) del listado filtrado, con
    los bloques, la completitud y la situación de revisión de cada sorteo. Una página fuera de
    rango muestra la última (AC-6.10)."""
    from dominio.revision_sorteo import SIN_PENDIENTES
    from quini6.tablas import paginar
    from resultados.servicios import revision_de_sorteos

    ids, resumenes, revisiones = ids_filtrados(filtros, hoy)
    pagina = paginar(ids, pagina, tamano=TAMANO_PAGINA_SORTEOS)
    visibles = pagina.elementos
    faltan = [i for i in visibles if i not in resumenes]
    resumenes = {**resumenes, **resumen_por_bloque(faltan)}
    faltan = [i for i in visibles if i not in revisiones and resumenes[i].tiene_pendientes]
    revisiones = {**revisiones, **revision_de_sorteos(faltan, hoy)}
    concursos = Concurso.objects.in_bulk(visibles)
    elementos = [
        SorteoListado(concursos[i], resumenes[i], revisiones.get(i, SIN_PENDIENTES))
        for i in visibles
    ]
    from dataclasses import replace

    return replace(pagina, elementos=elementos, filtro=filtros)


# --- Estadísticas (US6) ------------------------------------------------------------------


def _filtro_periodo(prefijo: str, desde: date | None, hasta: date | None) -> dict:
    filtro = {}
    if desde is not None:
        filtro[f"{prefijo}fecha_sorteo__gte"] = desde
    if hasta is not None:
        filtro[f"{prefijo}fecha_sorteo__lte"] = hasta
    return filtro


def _numeros_premio_extra(desde: date | None, hasta: date | None) -> dict[int, tuple[date, set]]:
    """Concursos con Premio Extra y sus tres extracciones publicadas → (fecha, conjunto RN-31)."""
    con_premio_extra = ModalidadConcurso.objects.filter(
        modalidad=Modalidad.PREMIO_EXTRA.value, **_filtro_periodo("concurso__", desde, hasta)
    ).values_list("concurso_id", flat=True)
    versiones = VersionNumeros.objects.filter(
        estado=EstadoVersion.PUBLICADA,
        modalidad_concurso__modalidad__in=[m.value for m in MODALIDADES_PREMIO_EXTRA],
        modalidad_concurso__concurso_id__in=con_premio_extra,
    ).select_related("modalidad_concurso__concurso")
    por_concurso: dict[int, dict] = {}
    claves = MODALIDADES_PREMIO_EXTRA
    for v in versiones:
        concurso = v.modalidad_concurso.concurso
        datos = por_concurso.setdefault(concurso.id, {"fecha": concurso.fecha_sorteo, "ext": {}})
        datos["ext"][v.modalidad_concurso.modalidad] = v.numeros
    return {
        cid: (d["fecha"], conjunto_premio_extra(*(d["ext"][m.value] for m in claves)))
        for cid, d in por_concurso.items()
        if len(d["ext"]) == len(MODALIDADES_PREMIO_EXTRA)
    }


def sorteos_publicados(modalidad: Modalidad, desde: date | None, hasta: date | None):
    """RN-41: solo números ``PUBLICADA`` vigentes (incluidos los que están en revisión) de
    concursos donde la modalidad es aplicable. Nunca Borrador ni Observado.

    POZO EXTRA (rediseño 08/12/2026): su conjunto de números distintos de TRADICIONAL, LA SEGUNDA y
    REVANCHA (RN-31, AC-1.14), solo si las tres extracciones están publicadas."""
    if modalidad is Modalidad.PREMIO_EXTRA:
        return list(_numeros_premio_extra(desde, hasta).values())
    versiones = VersionNumeros.objects.filter(
        estado=EstadoVersion.PUBLICADA,
        modalidad_concurso__modalidad=modalidad.value,
        **_filtro_periodo("modalidad_concurso__concurso__", desde, hasta),
    ).select_related("modalidad_concurso__concurso")
    return [(v.modalidad_concurso.concurso.fecha_sorteo, v.numeros) for v in versiones]


def concursos_sin_informacion(modalidad: Modalidad, desde: date | None, hasta: date | None) -> int:
    """RN-45: concursos del período con la modalidad aplicable y sin números publicados (en POZO
    EXTRA, sin alguna de sus tres extracciones publicada)."""
    if modalidad is Modalidad.PREMIO_EXTRA:
        total = ModalidadConcurso.objects.filter(
            modalidad=modalidad.value, **_filtro_periodo("concurso__", desde, hasta)
        ).count()
        return total - len(_numeros_premio_extra(desde, hasta))
    return (
        ModalidadConcurso.objects.filter(
            modalidad=modalidad.value, **_filtro_periodo("concurso__", desde, hasta)
        )
        .exclude(versiones_numeros__estado=EstadoVersion.PUBLICADA)
        .count()
    )


def premios_publicados(desde: date | None, hasta: date | None) -> list[PremiosSorteo]:
    """Premios ``PUBLICADA`` vigentes de todas las modalidades en el período (rediseño de
    Estadísticas, 08/12/2026). Nunca Borrador ni Observado (RN-17)."""
    versiones = (
        VersionPremios.objects.filter(
            estado=EstadoVersion.PUBLICADA,
            **_filtro_periodo("modalidad_concurso__concurso__", desde, hasta),
        )
        .select_related("modalidad_concurso__concurso")
        .prefetch_related("categorias")
    )
    return [
        PremiosSorteo(
            concurso=v.modalidad_concurso.concurso.numero,
            fecha=v.modalidad_concurso.concurso.fecha_sorteo,
            modalidad=Modalidad(v.modalidad_concurso.modalidad),
            categorias=tuple(
                CategoriaSorteo(
                    codigo=c.categoria,
                    ganadores=c.ganadores,
                    importe_categoria=c.importe_categoria,
                    importe_individual=c.importe_individual,
                )
                for c in v.categorias.all()
            ),
            sin_ganadores=v.sin_ganadores,
            aciertos_ganadora=v.aciertos_categoria_ganadora,
        )
        for v in versiones
    ]
