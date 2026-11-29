"""[004] R-05, R-12, contracts/carga.md § 3.5: decisión por bloque contra el estado actual (T036).

``planificar`` es la **única** función que decide qué hace la carga con cada sorteo: la usa la
revisión previa (sin escribir) y la carga al confirmar (con el estado de ese momento), así la
revisión y el resultado no pueden divergir por código distinto. Aplica RN-01 y RN-02 (fecha y
modalidades del sorteo existente), RN-11 (reemplazo y conservación de datos publicados), RN-12
(Observado), RN-16 (idempotencia por valores) y RN-09 (fuente).
"""

from __future__ import annotations

from datetime import date
from zoneinfo import ZoneInfo

from dominio.carga.rotulos import (
    ACIERTOS,
    CAMPOS_PREMIO,
    CON_CATEGORIA_GANADORA,
    SIN_GANADORES,
    claves_premios,
)
from dominio.carga.tipos import (
    DATO_NO_DISPONIBLE,
    NUMEROS,
    PREMIOS,
    AccionBloque,
    AvisoCarga,
    DatoArchivo,
    EstadoBloqueActual,
    EstadoCarga,
    EstadoSorteoActual,
    ModalidadArchivo,
    PlanBloque,
    PlanSorteo,
    ResultadoSorteo,
    SorteoArchivo,
    Valor,
    Valores,
    valor_json,
)
from dominio.consistencia import revisar_premios
from dominio.extraccion.tipos import ORDEN_FUENTES
from dominio.mensajes import mensaje
from dominio.tipos import (
    MODALIDADES_PREMIO_EXTRA,
    ORDEN_MODALIDADES,
    CategoriaPublicada,
    Modalidad,
)

ZONA = ZoneInfo("America/Argentina/Buenos_Aires")
_ORDEN_SITIOS = [f.nombre for f in ORDEN_FUENTES]
#: Fuente ficticia para ``revisar_premios``: la falta de fuente no es un rechazo de RN-22.
_CON_FUENTE = ("—", date(2000, 1, 1))


def fuente_de(datos) -> tuple[str, date | None] | None:
    """[004] RN-09, R-12: sitios de la procedencia en el orden de ``ORDEN_FUENTES`` separados por
    ", " y la fecha (en Buenos Aires) de la consulta más reciente. Los tramos ``Calculado`` no
    aportan fuente; sin tramos con fuente, ``None``."""
    sitios: list[str] = []
    momentos = []
    for dato in datos:
        for tramo in dato.fuentes:
            if tramo.fuente and tramo.fuente not in sitios:
                sitios.append(tramo.fuente)
            if tramo.consultado_en is not None:
                momentos.append(tramo.consultado_en)
    if not sitios:
        return None
    ordenados = sorted(
        sitios,
        key=lambda s: (_ORDEN_SITIOS.index(s) if s in _ORDEN_SITIOS else len(_ORDEN_SITIOS),
                       sitios.index(s)),
    )  # fmt: skip
    fecha = max(momentos).astimezone(ZONA).date() if momentos else None
    return ", ".join(ordenados), fecha


def iguales(a: Valores, b: Valores) -> bool:
    """RN-16: se comparan solo los valores (los metadatos y el estado no cuentan)."""
    claves = set(a) | set(b)
    return all(valor_json(a.get(c)) == valor_json(b.get(c)) for c in claves)


def datos_premios(mod: ModalidadArchivo) -> dict[str, DatoArchivo]:
    """Los datos de premios de la modalidad por clave (R-10); una categoría que el archivo no
    trae queda "no disponible" (RN-04) y ``pozo_vacante_acumulado`` nunca viene (RN-07)."""
    datos: dict[str, DatoArchivo] = {}
    if mod.modalidad in CON_CATEGORIA_GANADORA:
        datos[ACIERTOS] = mod.aciertos_categoria_ganadora
        datos[SIN_GANADORES] = mod.sin_ganadores
    for codigo in mod.modalidad.categorias:
        categoria = mod.categorias.get(codigo)
        for campo in CAMPOS_PREMIO:
            dato = getattr(categoria, campo, DATO_NO_DISPONIBLE) if categoria else None
            datos[f"{codigo}.{campo}"] = dato or DATO_NO_DISPONIBLE
    return datos


def _metadato(dato: DatoArchivo, valor, conservado: bool) -> dict:
    return {
        "valor_archivo": dato.valor_archivo,
        "valor": valor_json(valor),
        "procedencia": list(dato.procedencia),
        "discrepancia": dato.discrepancia,
        "observaciones": list(dato.observaciones),
        "sin_corroborar": dato.sin_corroborar,
        "calculo": dato.calculo,
        "conservado": conservado,
    }


def _categorias(modalidad: Modalidad, valores: Valores) -> list[CategoriaPublicada]:
    return [
        CategoriaPublicada(
            codigo=codigo, **{campo: valores.get(f"{codigo}.{campo}") for campo in CAMPOS_PREMIO}
        )
        for codigo in modalidad.categorias
    ]


#: Rechazos de [001] RN-22 que dejan "no disponible" un dato concreto (RN-05, RN-12).
_RECHAZOS = {
    "CATEGORIA_GANADORA_INVALIDA": ACIERTOS,
    "CATEGORIA_SIN_GANADORES": "GANADORA.ganadores",
    "SIN_GANADORES_CON_CATEGORIA": ACIERTOS,
}


class _Planificador:
    def __init__(self, sorteo: SorteoArchivo, actual: EstadoSorteoActual | None, archivo: str):
        self.sorteo = sorteo
        self.actual = actual
        self.archivo = archivo
        self.avisos: list[AvisoCarga] = []

    def avisar(self, codigo: str, texto: str, fila: int | None = None) -> None:
        self.avisos.append(AvisoCarga(codigo, texto, self.sorteo.numero, fila))

    def no_cargar(self, motivo: str) -> PlanSorteo:
        return PlanSorteo(self.sorteo.numero, ResultadoSorteo.NO_CARGAR, motivo=motivo)

    def estado(self, modalidad: Modalidad, bloque: str) -> EstadoBloqueActual:
        return self.actual.bloque(modalidad, bloque) if self.actual else EstadoBloqueActual()

    # --- un bloque ----------------------------------------------------------------------

    def decidir(
        self,
        modalidad: Modalidad,
        bloque: str,
        valores: Valores,
        observados: list[str],
        conservados: frozenset[str],
        fuente,
        metadatos: dict,
        fila: int,
    ) -> PlanBloque:
        actual = self.estado(modalidad, bloque)
        referencia = actual.en_trabajo if actual.en_trabajo is not None else actual.publicada
        if referencia is not None and iguales(valores, referencia):
            accion = AccionBloque.SIN_CAMBIOS
        elif actual.en_trabajo is not None:
            accion = AccionBloque.REEMPLAZAR_EN_TRABAJO
            self.avisar("REEMPLAZA_BORRADOR", mensaje("carga.reemplaza_borrador"), fila)
        elif actual.publicada is not None:
            accion = AccionBloque.CREAR_CORRECCION
        else:
            accion = AccionBloque.CREAR
        detalle = list(dict.fromkeys(observados))
        motivo = (
            mensaje("carga.motivo_observado", nombre=self.archivo, detalle="; ".join(detalle))
            if detalle
            else ""
        )
        return PlanBloque(
            modalidad=modalidad,
            bloque=bloque,
            accion=accion,
            estado=EstadoCarga.OBSERVADO if detalle else EstadoCarga.BORRADOR,
            motivo_observacion=motivo,
            valores=valores,
            conservados=conservados,
            fuente=fuente,
            metadatos=metadatos,
        )

    def numeros(self, mod: ModalidadArchivo) -> PlanBloque:
        dato = mod.numeros
        valores = {"numeros": dato.valor}
        observados = [dato.observado] if dato.observado else []  # RN-03, RN-12
        return self.decidir(
            mod.modalidad,
            NUMEROS,
            valores,
            observados,
            frozenset(),
            fuente_de([dato]),
            {"numeros": _metadato(dato, dato.valor, False)},
            mod.fila,
        )

    def premios(self, mod: ModalidadArchivo) -> PlanBloque | None:
        modalidad = mod.modalidad
        datos = datos_premios(mod)
        if not any(d.cargable for d in datos.values()):
            return None  # RN-11: todos "No disponible" → no genera versión
        publicada = self.estado(modalidad, PREMIOS).publicada or {}
        valores: Valores = {}
        conservados: set[str] = set()
        for clave in claves_premios(modalidad):
            dato = datos[clave]
            valor = dato.valor
            anterior = publicada.get(clave)
            con_valor = anterior is not None and not (clave == SIN_GANADORES and not anterior)
            if dato.conservable and con_valor:  # RN-11: datos que el archivo no trae
                valor = anterior
                conservados.add(clave)
            valores[clave] = valor
        if modalidad in CON_CATEGORIA_GANADORA:
            valores[SIN_GANADORES] = bool(valores.get(SIN_GANADORES))
        else:
            valores[ACIERTOS] = None
            valores[SIN_GANADORES] = False
        observados = [d.observado for d in datos.values() if d.observado]
        bloqueantes, _ = revisar_premios(
            modalidad,
            _categorias(modalidad, valores),
            valores[ACIERTOS],
            valores[SIN_GANADORES],
            _CON_FUENTE,
        )
        for bloqueante in bloqueantes:  # [001] RN-22: el dato queda "no disponible", Observado
            clave = _RECHAZOS.get(bloqueante.codigo)
            if clave:
                valores[clave] = None
                conservados.discard(clave)
            observados.append(bloqueante.texto)
        metadatos = {
            clave: _metadato(datos[clave], valores.get(clave), clave in conservados)
            for clave in claves_premios(modalidad)
            if datos[clave] is not DATO_NO_DISPONIBLE or clave in conservados
        }
        fuente = fuente_de(
            d for c, d in datos.items() if isinstance(d.dato, Valor) and c not in conservados
        )
        fila = next((c.fila for c in mod.categorias.values() if c.fila), mod.fila)
        return self.decidir(
            modalidad,
            PREMIOS,
            valores,
            observados,
            frozenset(conservados),
            fuente,
            metadatos,
            fila,
        )

    # --- el sorteo ------------------------------------------------------------------------

    def modalidades(self) -> list[Modalidad] | PlanSorteo:
        informadas = [
            m
            for m in ORDEN_MODALIDADES
            if m in self.sorteo.modalidades and self.sorteo.modalidades[m].informada
        ]
        if self.actual is None:
            if Modalidad.PREMIO_EXTRA in informadas and not all(
                m in informadas for m in MODALIDADES_PREMIO_EXTRA
            ):  # [001] RN-13
                informadas.remove(Modalidad.PREMIO_EXTRA)
                fila = self.sorteo.modalidades[Modalidad.PREMIO_EXTRA].fila
                self.avisar("PREMIO_EXTRA_REQUIERE", mensaje("admin.premio_extra_requiere"), fila)
            if not informadas:
                return self.no_cargar(mensaje("admin.falta_modalidad"))
            return informadas
        aplicables = []
        for modalidad in informadas:  # RN-02: un sorteo existente no cambia sus modalidades
            if modalidad in self.actual.modalidades:
                aplicables.append(modalidad)
            else:
                self.avisar(
                    "MODALIDAD_NO_APLICABLE",
                    mensaje("carga.modalidad_no_aplicable", nombre=modalidad.nombre),
                    self.sorteo.modalidades[modalidad].fila,
                )
        return aplicables

    def pozo_extra(self, bloques: list[PlanBloque]) -> None:
        """RN-03: ``numeros_pozo_extra`` no se carga; se advierte si no coincide con la unión de
        los números que quedan cargados de las tres modalidades."""
        mod = self.sorteo.modalidades.get(Modalidad.PREMIO_EXTRA)
        if mod is None or not isinstance(mod.numeros_pozo_extra, Valor):
            return
        union: set[int] = set()
        for modalidad in MODALIDADES_PREMIO_EXTRA:
            plan = next(
                (b for b in bloques if b.modalidad is modalidad and b.bloque == NUMEROS), None
            )
            if plan is not None:
                numeros = plan.valores["numeros"]
            else:
                estado = self.estado(modalidad, NUMEROS)
                actuales = estado.en_trabajo or estado.publicada
                numeros = actuales.get("numeros") if actuales else None
            if not numeros:
                return
            union |= set(numeros)
        if union != set(mod.numeros_pozo_extra.v):
            self.avisar("POZO_EXTRA_DISTINTO", mensaje("carga.pozo_extra_distinto"), mod.fila)

    def planificar(self) -> PlanSorteo:
        sorteo = self.sorteo
        if sorteo.no_cargar:
            return self.no_cargar(sorteo.no_cargar)
        if self.actual is None:  # RN-01
            if not isinstance(sorteo.fecha, Valor):
                return self.no_cargar(mensaje("carga.sin_fecha"))
            fecha = sorteo.fecha.v
        else:
            if isinstance(sorteo.fecha, Valor) and sorteo.fecha.v != self.actual.fecha:
                return self.no_cargar(mensaje("carga.fecha_distinta"))
            if not isinstance(sorteo.fecha, Valor):
                self.avisar("FECHA_CONSERVADA", mensaje("carga.fecha_conservada"))
            fecha = self.actual.fecha
        modalidades = self.modalidades()
        if isinstance(modalidades, PlanSorteo):
            return modalidades
        bloques: list[PlanBloque] = []
        for modalidad in modalidades:
            mod = sorteo.modalidades[modalidad]
            if modalidad.tiene_extraccion_propia and mod.numeros is not None:
                bloques.append(self.numeros(mod))
            premios = self.premios(mod)
            if premios is not None:
                bloques.append(premios)
        self.pozo_extra(bloques)
        if self.actual is None:
            resultado = ResultadoSorteo.CREAR
        elif any(b.escribe for b in bloques):
            resultado = ResultadoSorteo.REEMPLAZAR
        else:
            resultado = ResultadoSorteo.SIN_CAMBIOS
        return PlanSorteo(
            numero=sorteo.numero,
            resultado=resultado,
            fecha=fecha,
            modalidades_a_crear=tuple(modalidades) if self.actual is None else (),
            bloques=tuple(bloques),
            advertencias=tuple(self.avisos),
            metadatos_sorteo=sorteo.metadatos(),
        )


def planificar(
    sorteo: SorteoArchivo, actual: EstadoSorteoActual | None, archivo: str
) -> PlanSorteo:
    """[004] R-05: el plan de un sorteo del archivo ``archivo`` contra su estado actual
    (``None`` si el sorteo no existe)."""
    return _Planificador(sorteo, actual, archivo).planificar()
