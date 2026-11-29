"""[004] data-model § 4: tipos del dominio de la carga de archivos CSV (T011).

Valores inmutables, sin Django ([004] R-01). Los errores son valores (``ArchivoIlegible``,
``ErrorFila``, ``AvisoCarga``), nunca excepciones. Se reutilizan ``Dato``, ``Valor`` y los estados
``NO_DISPONIBLE``, ``NO_CORRESPONDE`` y ``SIN_DETERMINAR`` de [002] sin modificarlos: un dato
desconocido nunca se convierte en ``0`` ni en vacante ([004] NFR-006).

``RevisionArchivo`` y ``ResultadoArchivo`` se guardan en ``ArchivoCargado.revision`` y
``.detalle`` como JSON: ``a_json`` y ``revision_desde_json`` los llevan y los traen.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from dominio.extraccion.tipos import (
    NO_CORRESPONDE,
    NO_DISPONIBLE,
    SIN_DETERMINAR,
    Dato,
    EstadoDato,
    Valor,
)
from dominio.tipos import Modalidad

__all__ = [
    "NO_CORRESPONDE",
    "NO_DISPONIBLE",
    "SIN_DETERMINAR",
    "Dato",
    "EstadoDato",
    "Valor",
]


class VersionContrato(Enum):
    """Versiones del contrato CSV de [002] que acepta la carga ([004] FR-008, R-02)."""

    V1_0 = "1.0"
    V2_0 = "2.0"
    V3_0 = "3.0"


# --- Lectura (RN-14, RN-15) ------------------------------------------------------------------


@dataclass(frozen=True)
class ArchivoIlegible:
    """[004] RN-15: el archivo no se puede cargar. ``codigo`` ∈ ``NO_CSV``, ``TAMANO``,
    ``CODIFICACION``, ``FIN_DE_LINEA``, ``VACIO``, ``ENCABEZADO``, ``VERSION``,
    ``SIN_FILAS_VALIDAS``; ``texto`` sale del catálogo."""

    codigo: str
    texto: str
    version: VersionContrato | None = None
    total_filas: int | None = None
    errores: tuple[ErrorFila, ...] = ()


@dataclass(frozen=True)
class ErrorFila:
    """[004] RN-14: ``codigo`` ∈ ``COLUMNAS``, ``VACIA``, ``VALOR``, ``VERSION``, ``REPETIDA``,
    ``FORMULA``, ``CATEGORIA``, ``DATOS_SORTEO``, ``NUMEROS``. ``fila`` cuenta el encabezado
    como fila 1."""

    fila: int
    columna: str | None
    codigo: str
    texto: str


@dataclass(frozen=True)
class AvisoCarga:
    """Advertencia de la revisión o de la carga, con el sorteo y la fila si corresponde."""

    codigo: str
    texto: str
    sorteo: int | None = None
    fila: int | None = None


@dataclass(frozen=True)
class Tramo:
    """Una fuente (o un cálculo) que respalda un dato ([002] csv.md, gramática de
    ``procedencia``). Un tramo ``Calculado`` no tiene fuente."""

    fuente: str | None
    direccion: str = ""
    consultado_en: datetime | None = None
    calculo: str | None = None


@dataclass(frozen=True)
class FilaNormalizada:
    """Una fila de cualquier versión del contrato, llevada a una forma única ([004] R-02).

    ``numeros`` es ``Valor(tuple[int, ...])`` en el orden del archivo (la interpretación verifica
    que sean seis, distintos y ascendentes) o el estado del dato. ``categoria`` es el código de
    [001] (``PRIMER`` … ``GANADORA``), ``ACIERTOS_{n}`` o ``None`` (``No disponible``).
    """

    fila: int
    version: VersionContrato
    sorteo_numero: int
    sorteo_fecha: Dato
    sorteo_estado: str
    combina_fuentes: bool
    sin_corroborar: bool
    motivos: tuple[str, ...]
    modalidad: Modalidad | None
    numeros: Dato
    categoria: str | None
    aciertos: Dato
    ganadores: Dato
    estado_pozo: str
    pozo_destinado: Dato
    importe_individual: Dato
    datos_sin_corroborar: frozenset[str] = frozenset()
    #: Por nombre de dato del contrato (``numeros``, ``ganadores``…): sus tramos.
    procedencia: dict[str, tuple[Tramo, ...]] = field(default_factory=dict)
    #: Por nombre de dato: el tramo tal como lo trae el archivo (se conserva sin interpretar).
    procedencia_texto: dict[str, str] = field(default_factory=dict)
    procedencia_no_reconocida: tuple[str, ...] = ()
    discrepancias: dict[str, str] = field(default_factory=dict)
    observaciones: tuple[str, ...] = ()
    numeros_pozo_extra: Dato = NO_CORRESPONDE

    def datos_del_sorteo(self) -> tuple:
        """Lo que debe coincidir en todas las filas del sorteo (casos límite)."""
        return (
            self.sorteo_fecha,
            self.sorteo_estado,
            self.combina_fuentes,
            self.sin_corroborar,
            self.motivos,
        )


@dataclass(frozen=True)
class ArchivoLeido:
    version: VersionContrato
    filas: tuple[FilaNormalizada, ...]
    errores: tuple[ErrorFila, ...]
    total_filas: int


# --- Interpretación (RN-01 a RN-13) ----------------------------------------------------------


@dataclass(frozen=True)
class DatoArchivo:
    """Un dato del modelo de [001] tal como lo trae el archivo, con sus metadatos ([004] R-10).

    ``dato`` es ``Valor`` con el valor a escribir o el estado (``NO_DISPONIBLE`` y
    ``NO_CORRESPONDE`` → "no disponible"; ``SIN_DETERMINAR`` → "no disponible" y Observado).
    ``observado`` es el detalle que deja el bloque Observado (RN-12), ``None`` si no.
    """

    dato: Dato
    valor_archivo: str = "No disponible"
    procedencia: tuple[str, ...] = ()
    fuentes: tuple[Tramo, ...] = ()
    discrepancia: str | None = None
    observaciones: tuple[str, ...] = ()
    sin_corroborar: bool = False
    calculo: str | None = None
    observado: str | None = None

    @property
    def valor(self):
        return self.dato.v if isinstance(self.dato, Valor) else None

    @property
    def cargable(self) -> bool:
        """Un dato con valor o ``Sin determinar`` hace que el bloque se cargue (RN-11)."""
        return isinstance(self.dato, Valor) or self.dato is SIN_DETERMINAR

    @property
    def conservable(self) -> bool:
        """Solo un dato ``No disponible`` conserva el valor publicado (RN-11)."""
        return self.dato is NO_DISPONIBLE


DATO_NO_DISPONIBLE = DatoArchivo(NO_DISPONIBLE)


@dataclass(frozen=True)
class CategoriaArchivo:
    ganadores: DatoArchivo = DATO_NO_DISPONIBLE
    importe_categoria: DatoArchivo = DATO_NO_DISPONIBLE
    importe_individual: DatoArchivo = DATO_NO_DISPONIBLE
    fila: int | None = None


@dataclass(frozen=True)
class ModalidadArchivo:
    """Datos de una modalidad en el archivo. ``numeros`` es ``None`` si el bloque de números no se
    carga (no disponibles, sin determinar, distintos entre filas o inválidos, RN-03)."""

    modalidad: Modalidad
    informada: bool
    fila: int
    numeros: DatoArchivo | None = None
    categorias: dict[str, CategoriaArchivo] = field(default_factory=dict)
    aciertos_categoria_ganadora: DatoArchivo = DATO_NO_DISPONIBLE
    sin_ganadores: DatoArchivo = DATO_NO_DISPONIBLE
    numeros_pozo_extra: Dato = NO_DISPONIBLE


@dataclass(frozen=True)
class SorteoArchivo:
    numero: int
    fecha: Dato
    estado: str
    motivos: tuple[str, ...] = ()
    combina_fuentes: bool = False
    sin_corroborar: bool = False
    filas: tuple[int, ...] = ()
    modalidades: dict[Modalidad, ModalidadArchivo] = field(default_factory=dict)
    advertencias: tuple[AvisoCarga, ...] = ()
    errores: tuple[ErrorFila, ...] = ()
    #: Motivo por el que el sorteo no se carga (RN-13, datos distintos entre filas), o ``None``.
    no_cargar: str | None = None

    def metadatos(self) -> dict:
        """``OrigenVersion.sorteo`` (RN-10)."""
        return {
            "estado": self.estado,
            "motivos": list(self.motivos),
            "combina_fuentes": self.combina_fuentes,
            "sin_corroborar": self.sin_corroborar,
        }


# --- Planificación (RN-09, RN-11, RN-12, RN-16) ----------------------------------------------


class ResultadoSorteo(Enum):
    CREAR = "CREAR"
    REEMPLAZAR = "REEMPLAZAR"
    SIN_CAMBIOS = "SIN_CAMBIOS"
    NO_CARGAR = "NO_CARGAR"


class AccionBloque(Enum):
    SIN_CAMBIOS = "SIN_CAMBIOS"
    CREAR = "CREAR"
    REEMPLAZAR_EN_TRABAJO = "REEMPLAZAR_EN_TRABAJO"
    CREAR_CORRECCION = "CREAR_CORRECCION"
    NO_CARGAR = "NO_CARGAR"


class EstadoCarga(Enum):
    """Estado en que queda una versión cargada desde un archivo (nunca se publica sola)."""

    BORRADOR = "BORRADOR"
    OBSERVADO = "OBSERVADO"


NUMEROS = "numeros"
PREMIOS = "premios"

#: Valores de un bloque: ``{"numeros": frozenset}`` o, en premios, ``aciertos_categoria_ganadora``,
#: ``sin_ganadores`` y ``{CATEGORIA}.{campo}`` (R-10) con ``int``, ``Decimal``, ``bool`` o ``None``.
Valores = dict[str, object]


@dataclass(frozen=True)
class EstadoBloqueActual:
    """Versión en trabajo y publicada vigente de un bloque, leídas de la base."""

    en_trabajo: Valores | None = None
    estado_trabajo: str | None = None
    publicada: Valores | None = None
    en_revision: bool = False


@dataclass(frozen=True)
class EstadoSorteoActual:
    """Instantánea de un sorteo existente ([004] R-05), armada por ``cargas/consultas.py``."""

    fecha: date
    modalidades: frozenset[Modalidad]
    bloques: dict[tuple[Modalidad, str], EstadoBloqueActual] = field(default_factory=dict)

    def bloque(self, modalidad: Modalidad, bloque: str) -> EstadoBloqueActual:
        return self.bloques.get((modalidad, bloque), EstadoBloqueActual())


@dataclass(frozen=True)
class PlanBloque:
    modalidad: Modalidad
    bloque: str
    accion: AccionBloque
    estado: EstadoCarga = EstadoCarga.BORRADOR
    motivo_observacion: str = ""
    valores: Valores = field(default_factory=dict)
    conservados: frozenset[str] = frozenset()
    #: (descripción, fecha de consulta) de RN-09; ``None`` sin procedencia.
    fuente: tuple[str, date | None] | None = None
    #: ``OrigenVersion.datos`` (R-10), listo para guardar como JSON.
    metadatos: dict = field(default_factory=dict)

    @property
    def escribe(self) -> bool:
        return self.accion in (
            AccionBloque.CREAR,
            AccionBloque.REEMPLAZAR_EN_TRABAJO,
            AccionBloque.CREAR_CORRECCION,
        )


@dataclass(frozen=True)
class PlanSorteo:
    numero: int
    resultado: ResultadoSorteo
    motivo: str | None = None
    fecha: date | None = None
    modalidades_a_crear: tuple[Modalidad, ...] = ()
    bloques: tuple[PlanBloque, ...] = ()
    advertencias: tuple[AvisoCarga, ...] = ()
    #: ``OrigenVersion.sorteo`` (RN-10).
    metadatos_sorteo: dict = field(default_factory=dict)


# --- Revisión y resultado (RN-17, contracts/carga.md § 3.6) ----------------------------------


class ResultadoArchivoCarga(Enum):
    CARGADO = "CARGADO"
    CARGADO_CON_ADVERTENCIAS = "CARGADO_CON_ADVERTENCIAS"
    NO_SE_PUDO_CARGAR = "NO_SE_PUDO_CARGAR"


@dataclass(frozen=True)
class SorteoDetalle:
    numero: int
    resultado: ResultadoSorteo
    motivo: str | None = None


@dataclass(frozen=True)
class RevisionArchivo:
    """Revisión previa de un archivo (AC-1.2), sin escribir en resultados. ``ResultadoArchivo``
    tiene la misma forma, con lo que realmente ocurrió al confirmar."""

    nombre: str
    version: str = ""
    filas: int | None = None
    sorteos: int | None = None
    crear: int = 0
    reemplazar: int = 0
    sin_cambios: int = 0
    no_cargar: int = 0
    errores: tuple[ErrorFila, ...] = ()
    advertencias: tuple[AvisoCarga, ...] = ()
    sorteos_detalle: tuple[SorteoDetalle, ...] = ()
    resultado: ResultadoArchivoCarga = ResultadoArchivoCarga.CARGADO
    motivo_codigo: str = ""
    motivo_texto: str = ""

    @property
    def legible(self) -> bool:
        return self.resultado is not ResultadoArchivoCarga.NO_SE_PUDO_CARGAR

    @property
    def numeros_sorteo(self) -> tuple[int, ...]:
        return tuple(s.numero for s in self.sorteos_detalle)


ResultadoArchivo = RevisionArchivo


# --- JSON (ArchivoCargado.revision y .detalle) ---------------------------------------------


def a_json(revision: RevisionArchivo) -> dict:
    return {
        "nombre": revision.nombre,
        "version": revision.version,
        "filas": revision.filas,
        "sorteos": revision.sorteos,
        "crear": revision.crear,
        "reemplazar": revision.reemplazar,
        "sin_cambios": revision.sin_cambios,
        "no_cargar": revision.no_cargar,
        "errores": [
            {"fila": e.fila, "columna": e.columna, "codigo": e.codigo, "texto": e.texto}
            for e in revision.errores
        ],
        "advertencias": [
            {"codigo": a.codigo, "texto": a.texto, "sorteo": a.sorteo, "fila": a.fila}
            for a in revision.advertencias
        ],
        "sorteos_detalle": [
            {"numero": s.numero, "resultado": s.resultado.value, "motivo": s.motivo}
            for s in revision.sorteos_detalle
        ],
        "resultado": revision.resultado.value,
        "motivo_codigo": revision.motivo_codigo,
        "motivo_texto": revision.motivo_texto,
    }


def revision_desde_json(datos: dict) -> RevisionArchivo:
    return RevisionArchivo(
        nombre=datos.get("nombre", ""),
        version=datos.get("version", ""),
        filas=datos.get("filas"),
        sorteos=datos.get("sorteos"),
        crear=datos.get("crear", 0),
        reemplazar=datos.get("reemplazar", 0),
        sin_cambios=datos.get("sin_cambios", 0),
        no_cargar=datos.get("no_cargar", 0),
        errores=tuple(ErrorFila(**e) for e in datos.get("errores", ())),
        advertencias=tuple(AvisoCarga(**a) for a in datos.get("advertencias", ())),
        sorteos_detalle=tuple(
            SorteoDetalle(s["numero"], ResultadoSorteo(s["resultado"]), s.get("motivo"))
            for s in datos.get("sorteos_detalle", ())
        ),
        resultado=ResultadoArchivoCarga(datos.get("resultado", "CARGADO")),
        motivo_codigo=datos.get("motivo_codigo", ""),
        motivo_texto=datos.get("motivo_texto", ""),
    )


def valor_json(valor):
    """Un valor de bloque en forma JSON estable (para guardar y para comparar, R-10)."""
    if isinstance(valor, frozenset | set):
        return sorted(valor)
    if isinstance(valor, Decimal):
        return f"{valor:.2f}"
    return valor
