"""[004] R-04, contracts/carga.md § 3.1 a § 3.4: interpretación de las filas por sorteo (T035).

``interpretar`` agrupa las filas normalizadas por ``sorteo_numero`` y aplica RN-01 a RN-08,
RN-10, RN-12 y RN-13 a cada modalidad y categoría. No mira la base: lo que depende del estado
actual (sorteo existente, modalidades aplicables, versiones) lo decide ``planificacion``.
Un dato desconocido nunca se convierte en ``0`` ni en vacante ([004] NFR-006).
"""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal

from dominio.carga.gramaticas import nombre_categoria_archivo
from dominio.carga.rotulos import ACIERTOS, rotulo_dato
from dominio.carga.tipos import (
    DATO_NO_DISPONIBLE,
    NO_CORRESPONDE,
    NO_DISPONIBLE,
    SIN_DETERMINAR,
    AvisoCarga,
    CategoriaArchivo,
    Dato,
    DatoArchivo,
    ErrorFila,
    EstadoDato,
    FilaNormalizada,
    ModalidadArchivo,
    SorteoArchivo,
    Tramo,
    Valor,
    VersionContrato,
)
from dominio.extraccion.tipos import ACIERTOS_FIJOS, CALCULO_POZO, CALCULO_VACANTE
from dominio.extraccion.tipos import SIN_GANADORES as TEXTO_SIN_GANADORES
from dominio.mensajes import mensaje
from dominio.numeros import formatear
from dominio.tipos import ORDEN_MODALIDADES, Modalidad

#: [004] RN-07, D-01: los únicos cálculos de [002] que se cargan como valores comunes.
CALCULOS_PREVISTOS = {"pozo_destinado": CALCULO_POZO, "importe_individual": CALCULO_VACANTE}


def texto_tecnico(dato: Dato) -> str:
    """El valor tal como lo escribe el contrato ([002] RN-38)."""
    if isinstance(dato, EstadoDato):
        return dato.texto
    valor = dato.v
    if isinstance(valor, Decimal):
        return f"{valor:.2f}"
    if isinstance(valor, tuple | frozenset):
        return " ".join(
            formatear(n) for n in (sorted(valor) if isinstance(valor, frozenset) else valor)
        )
    return str(valor)


def _textos_tramos(tramos: tuple[Tramo, ...]) -> tuple[str, ...]:
    textos = []
    for tramo in tramos:
        if tramo.calculo:
            textos.append(mensaje("carga.marca_calculado", calculo=tramo.calculo))
            continue
        momento = tramo.consultado_en.strftime("%Y-%m-%d %H:%M:%S") if tramo.consultado_en else ""
        textos.append(" ".join(p for p in (tramo.fuente, tramo.direccion, momento) if p))
    return tuple(textos)


class _Interprete:
    def __init__(self, numero: int, filas: list[FilaNormalizada]):
        self.numero = numero
        self.filas = filas
        self.avisos: list[AvisoCarga] = []
        self.errores: list[ErrorFila] = []

    def avisar(self, codigo: str, texto: str, fila: int | None = None) -> None:
        aviso = AvisoCarga(codigo, texto, self.numero, fila)
        if aviso not in self.avisos:
            self.avisos.append(aviso)

    # --- un dato con sus metadatos (R-10) ---------------------------------------------------

    def dato(
        self,
        fila: FilaNormalizada,
        columna: str,
        dato: Dato,
        rotulo: str,
        pendiente: bool = False,
    ) -> DatoArchivo:
        tramos = fila.procedencia.get(columna, ())
        calculo = next((t.calculo for t in tramos if t.calculo), None)
        discrepancia = fila.discrepancias.get(columna)
        meta = {
            "valor_archivo": texto_tecnico(dato),
            "procedencia": _textos_tramos(tramos),
            "fuentes": tuple(t for t in tramos if t.fuente),
            "discrepancia": discrepancia,
            "observaciones": fila.observaciones,
            "sin_corroborar": columna in fila.datos_sin_corroborar,
            "calculo": calculo,
        }
        if pendiente:  # RN-08: "Pendiente" deja los datos de la fila como "no disponible"
            return DatoArchivo(NO_DISPONIBLE, **meta)
        if isinstance(dato, Valor) and calculo is not None:
            previsto = CALCULOS_PREVISTOS.get(columna)
            if fila.version is VersionContrato.V1_0 or calculo != previsto:
                # RN-07: cualquier otro valor calculado queda "no disponible", sin Observado.
                self.avisar(
                    "CALCULO_NO_PREVISTO",
                    mensaje("carga.calculo_no_previsto", dato=rotulo),
                    fila.fila,
                )
                return DatoArchivo(NO_DISPONIBLE, **meta)
        observado = None
        if dato is SIN_DETERMINAR:
            observado = f"{rotulo}: {discrepancia}" if discrepancia else f"{rotulo}: sin determinar"
        elif isinstance(dato, Valor) and discrepancia:
            observado = f"{rotulo}: {discrepancia}"
        return DatoArchivo(dato, observado=observado, **meta)

    # --- números (RN-03) --------------------------------------------------------------------

    def numeros(self, modalidad: Modalidad, filas: list[FilaNormalizada]) -> DatoArchivo | None:
        primera = filas[0]
        if len({f.numeros for f in filas}) > 1:
            texto = mensaje("carga.numeros_distintos", modalidad=modalidad.nombre)
            self.errores.append(ErrorFila(primera.fila, None, "NUMEROS", texto))
            return None
        dato = primera.numeros
        if dato is NO_DISPONIBLE or dato is NO_CORRESPONDE:
            self.avisar(
                "NUMEROS_NO_DISPONIBLES", mensaje("carga.numeros_no_disponibles"), primera.fila
            )
            return None
        if dato is SIN_DETERMINAR:
            self.avisar(
                "NUMEROS_SIN_DETERMINAR", mensaje("carga.numeros_sin_determinar"), primera.fila
            )
            return None
        valores = dato.v
        if len(set(valores)) != 6 or list(valores) != sorted(valores):
            texto = mensaje(
                "carga.fila_valor",
                fila=primera.fila,
                valor=texto_tecnico(dato),
                columna="numero_1 … numero_6",
            )
            self.errores.append(ErrorFila(primera.fila, "numero_1", "VALOR", texto))
            return None
        archivo = self.dato(primera, "numeros", Valor(frozenset(valores)), rotulo_dato("numeros"))
        return archivo

    # --- premios (RN-04 a RN-08) -----------------------------------------------------------

    def categoria(self, modalidad: Modalidad, fila: FilaNormalizada) -> CategoriaArchivo:
        codigo = fila.categoria
        nombre = nombre_categoria_archivo(codigo)
        pendiente = fila.estado_pozo == "Pendiente"
        if not pendiente and isinstance(fila.ganadores, Valor):
            ganadores = fila.ganadores.v
            if (fila.estado_pozo == "Vacante" and ganadores != 0) or (
                fila.estado_pozo == "Con ganadores" and ganadores == 0
            ):
                self.avisar(
                    "ESTADO_POZO_INCOHERENTE",
                    mensaje(
                        "carga.estado_pozo_incoherente",
                        categoria=nombre,
                        modalidad=modalidad.nombre,
                        estado=fila.estado_pozo,
                    ),
                    fila.fila,
                )
        if codigo in ACIERTOS_FIJOS and isinstance(fila.aciertos, Valor):
            if fila.aciertos.v != ACIERTOS_FIJOS[codigo]:
                self.avisar(
                    "ACIERTOS_DISTINTOS",
                    mensaje(
                        "carga.aciertos_distintos",
                        categoria=nombre,
                        modalidad=modalidad.nombre,
                        valor=fila.aciertos.v,
                    ),
                    fila.fila,
                )

        def campo(columna: str, dato: Dato, campo_modelo: str) -> DatoArchivo:
            rotulo = rotulo_dato(f"{codigo}.{campo_modelo}", modalidad)
            return self.dato(fila, columna, dato, rotulo, pendiente)

        return CategoriaArchivo(
            ganadores=campo("ganadores", fila.ganadores, "ganadores"),
            importe_categoria=campo("pozo_destinado", fila.pozo_destinado, "importe_categoria"),
            importe_individual=campo(
                "importe_individual", fila.importe_individual, "importe_individual"
            ),
            fila=fila.fila,
        )

    def aciertos_ganadora(
        self, modalidad: Modalidad, fila: FilaNormalizada
    ) -> tuple[DatoArchivo, DatoArchivo]:
        """RN-05: (aciertos de la categoría ganadora, sin ganadores)."""
        pendiente = fila.estado_pozo == "Pendiente"
        rotulo = rotulo_dato(ACIERTOS, modalidad)
        dato = fila.aciertos
        if dato == Valor(TEXTO_SIN_GANADORES):  # solo Premio Extra (lo verifica la lectura)
            meta = {
                **_meta(self.dato(fila, "aciertos", NO_DISPONIBLE, rotulo)),
                "valor_archivo": dato.v,
            }
            if pendiente:
                return DatoArchivo(NO_DISPONIBLE, **meta), DatoArchivo(NO_DISPONIBLE, **meta)
            return DatoArchivo(NO_CORRESPONDE, **meta), DatoArchivo(Valor(True), **meta)
        aciertos = self.dato(fila, "aciertos", dato, rotulo, pendiente)
        if modalidad is not Modalidad.PREMIO_EXTRA:
            return aciertos, DatoArchivo(NO_CORRESPONDE)
        if isinstance(aciertos.dato, Valor):
            sin = DatoArchivo(Valor(False), **_meta(aciertos))
        else:
            sin = DatoArchivo(aciertos.dato, **_meta(aciertos))
        return aciertos, sin

    # --- sorteo (RN-01, RN-02, RN-12, RN-13) -----------------------------------------------

    def interpretar(self) -> SorteoArchivo:
        primera = self.filas[0]
        filas_numero = tuple(f.fila for f in self.filas)
        base = {
            "numero": self.numero,
            "fecha": primera.sorteo_fecha,
            "estado": primera.sorteo_estado,
            "motivos": primera.motivos,
            "combina_fuentes": primera.combina_fuentes,
            "sin_corroborar": primera.sin_corroborar,
            "filas": filas_numero,
        }
        if len({f.datos_del_sorteo() for f in self.filas}) > 1:
            errores = tuple(
                ErrorFila(
                    f.fila,
                    None,
                    "DATOS_SORTEO",
                    mensaje("carga.fila_datos_sorteo", fila=f.fila, sorteo=self.numero),
                )
                for f in self.filas
            )
            return SorteoArchivo(**base, errores=errores, no_cargar=errores[0].texto)
        if primera.sorteo_estado == "No recuperado":  # RN-13
            motivo = mensaje("carga.no_recuperado")
            if primera.motivos:
                motivo = f"{motivo} — {' | '.join(primera.motivos)}"
            return SorteoArchivo(**base, no_cargar=motivo)
        if primera.sorteo_estado == "Con inconsistencias":
            self.avisar("CON_INCONSISTENCIAS", mensaje("carga.con_inconsistencias"))
        for fila in self.filas:
            if fila.procedencia_no_reconocida:
                self.avisar(
                    "PROCEDENCIA_NO_RECONOCIDA",
                    mensaje("carga.procedencia_no_reconocida"),
                    fila.fila,
                )
        modalidades = {}
        for modalidad in ORDEN_MODALIDADES:
            filas = [f for f in self.filas if f.modalidad is modalidad]
            if filas:
                modalidades[modalidad] = self.modalidad(modalidad, filas)
        self.sin_corroborar()
        return SorteoArchivo(
            **base,
            modalidades=modalidades,
            advertencias=tuple(self.avisos),
            errores=tuple(self.errores),
        )

    def modalidad(self, modalidad: Modalidad, filas: list[FilaNormalizada]) -> ModalidadArchivo:
        primera = filas[0]
        con_categoria = [f for f in filas if f.categoria is not None]
        if not con_categoria:  # RN-02: "No informada por las fuentes"
            return ModalidadArchivo(modalidad, informada=False, fila=primera.fila)
        numeros = self.numeros(modalidad, filas) if modalidad.tiene_extraccion_propia else None
        categorias: dict[str, CategoriaArchivo] = {}
        aciertos, sin = DATO_NO_DISPONIBLE, DATO_NO_DISPONIBLE
        for fila in con_categoria:
            if fila.categoria.startswith("ACIERTOS_"):  # RN-04
                self.avisar(
                    "CATEGORIA_N_ACIERTOS",
                    mensaje(
                        "carga.categoria_n_aciertos",
                        categoria=nombre_categoria_archivo(fila.categoria),
                    ),
                    fila.fila,
                )
                continue
            categorias[fila.categoria] = self.categoria(modalidad, fila)
            if fila.categoria == "GANADORA":
                aciertos, sin = self.aciertos_ganadora(modalidad, fila)
        return ModalidadArchivo(
            modalidad,
            informada=True,
            fila=primera.fila,
            numeros=numeros,
            categorias=categorias,
            aciertos_categoria_ganadora=aciertos,
            sin_ganadores=sin,
            numeros_pozo_extra=primera.numeros_pozo_extra,
        )

    def sin_corroborar(self) -> None:
        """RN-12: un dato sin corroborar no deja el bloque Observado; se advierte."""
        datos: list[str] = []
        for fila in self.filas:
            for columna in sorted(fila.datos_sin_corroborar):
                if columna == "sorteo_fecha":
                    texto = "sorteo_fecha"
                elif fila.modalidad is None:
                    texto = columna
                elif columna in ("numeros", "numeros_pozo_extra"):
                    texto = f"{columna} ({fila.modalidad.nombre})"
                else:
                    categoria = nombre_categoria_archivo(fila.categoria)
                    texto = f"{columna} ({categoria}, {fila.modalidad.nombre})"
                if texto not in datos:
                    datos.append(texto)
        if datos:
            self.avisar("SIN_CORROBORAR", mensaje("carga.sin_corroborar", datos="; ".join(datos)))


def _meta(dato: DatoArchivo) -> dict:
    return {
        "valor_archivo": dato.valor_archivo,
        "procedencia": dato.procedencia,
        "fuentes": dato.fuentes,
        "discrepancia": dato.discrepancia,
        "observaciones": dato.observaciones,
        "sin_corroborar": dato.sin_corroborar,
        "calculo": dato.calculo,
    }


def interpretar(filas: Iterable[FilaNormalizada]) -> list[SorteoArchivo]:
    """Un ``SorteoArchivo`` por número de sorteo, en orden ascendente (R-04)."""
    grupos: dict[int, list[FilaNormalizada]] = {}
    for fila in filas:
        grupos.setdefault(fila.sorteo_numero, []).append(fila)
    return [_Interprete(numero, grupos[numero]).interpretar() for numero in sorted(grupos)]
