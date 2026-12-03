"""Archivos CSV de muestra de la carga ([004] quickstart.md § 1, research.md R-02, T005).

- Los archivos 3.0 se generan con ``dominio.extraccion.archivo_csv.generar_csv``: si [002] cambia
  el contrato sin subir la versión, las pruebas de la carga se rompen (R-02).
- Los 1.0 y 2.0 se arman "a mano" a partir de filas 3.0, aplicando la tabla de R-02 y
  contracts/carga.md § 1 (columnas 21 y 22, nombres de modalidad de la 1.0, ``No corresponde`` en
  el importe individual de una vacante, sin tramos ``Calculado``).
- Uno por cada motivo de [004] RN-15.

``python -m tests.cargas_muestras <carpeta>`` escribe todos en disco.
"""

from __future__ import annotations

import csv
import io
import random
import sys
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

from dominio.extraccion.archivo_csv import ENCABEZADOS as ENCABEZADOS_3_0
from dominio.extraccion.archivo_csv import generar_csv
from dominio.extraccion.tipos import (
    CALCULO_POZO,
    CALCULO_POZO_EXTRA,
    CALCULO_VACANTE,
    NO_DISPONIBLE,
    SIN_DETERMINAR,
    SIN_GANADORES,
    CategoriaConsolidada,
    DatoConsolidado,
    Discrepancia,
    EstadoPozo,
    EstadoSorteo,
    Fuente,
    ModalidadConsolidada,
    Observacion,
    SorteoConsolidado,
    TipoDiscrepancia,
    Valor,
)
from dominio.tipos import Modalidad

M = Modalidad
F1, F2, F3 = Fuente.F1, Fuente.F2, Fuente.F3
MOMENTO = datetime(2026, 11, 19, 13, 15, 2, tzinfo=UTC)  # 10:15:02 en Buenos Aires
FECHA_BASE = date(2026, 10, 1)
NUMERO_BASE = 3420

# --- Armado de sorteos consolidados --------------------------------------------------------


def _v(valor, *fuentes, **extra) -> DatoConsolidado:
    return DatoConsolidado(Valor(valor), fuentes=fuentes or (F2, F3), **extra)


def _sin(estado=NO_DISPONIBLE, **extra) -> DatoConsolidado:
    return DatoConsolidado(estado, **extra)


def _cat(aciertos, ganadores: int, importe: str, pozo: str | None = None) -> CategoriaConsolidada:
    """Categoría con ganadores (pozo calculado si no se da) o vacante (importe ``0.00``)."""
    if ganadores == 0:
        return CategoriaConsolidada(
            aciertos=_v(aciertos),
            ganadores=_v(0),
            pozo_destinado=_v(Decimal(pozo or "1100000000.00")),
            importe_individual=DatoConsolidado(Valor(Decimal("0.00")), calculo=CALCULO_VACANTE),
            estado_pozo=EstadoPozo.VACANTE,
        )
    individual = Decimal(importe)
    destinado = (
        _v(Decimal(pozo))
        if pozo
        else DatoConsolidado(Valor(individual * ganadores), calculo=CALCULO_POZO)
    )
    return CategoriaConsolidada(
        aciertos=_v(aciertos),
        ganadores=_v(ganadores),
        pozo_destinado=destinado,
        importe_individual=_v(individual),
        estado_pozo=EstadoPozo.CON_GANADORES,
    )


def _numeros(semilla: int, cantidad: int = 4) -> list[frozenset[int]]:
    azar = random.Random(semilla)
    return [frozenset(azar.sample(range(46), 6)) for _ in range(cantidad)]


def sorteo_recuperado(numero: int, fecha: date | None = None) -> SorteoConsolidado:
    """Sorteo "Recuperado" con las cinco modalidades y nueve categorías, determinista."""
    fecha = fecha or FECHA_BASE + timedelta(days=(numero - NUMERO_BASE) * 3)
    primer, segunda, revancha, siempre = _numeros(numero)
    azar = random.Random(numero * 7)

    def tradicional() -> dict[str, CategoriaConsolidada]:
        return {
            "PRIMER": _cat(6, 0, "0", pozo="1100000000.00"),
            "SEGUNDO": _cat(5, azar.randint(1, 9), f"{azar.randint(100000, 900000)}.50"),
            "TERCER": _cat(4, azar.randint(50, 300), f"{azar.randint(5000, 20000)}.25"),
        }

    union = primer | segunda | revancha
    modalidades = {
        M.PRIMER_SORTEO: ModalidadConsolidada(True, _v(primer), tradicional()),
        M.LA_SEGUNDA: ModalidadConsolidada(True, _v(segunda), tradicional()),
        M.REVANCHA: ModalidadConsolidada(
            True, _v(revancha), {"UNICO": _cat(6, 0, "0", pozo="1450000000.00")}
        ),
        M.SIEMPRE_SALE: ModalidadConsolidada(
            True,
            _v(siempre),
            {"GANADORA": _cat(5, azar.randint(1, 40), f"{azar.randint(1000000, 9000000)}.00")},
        ),
        M.PREMIO_EXTRA: ModalidadConsolidada(
            True,
            DatoConsolidado(Valor(union), calculo=CALCULO_POZO_EXTRA),
            {"GANADORA": _cat(6, 2, "60000000.00", pozo="120000000.00")},
        ),
    }
    return SorteoConsolidado(
        numero=numero,
        fecha=_v(fecha),
        modalidades=modalidades,
        estado=EstadoSorteo.RECUPERADO,
        combina_fuentes=False,
    )


def sorteo_parcial(numero: int = 3423) -> SorteoConsolidado:
    """AC-1.6: "Recuperado parcialmente", Siempre Sale sin premios (``No disponible``)."""
    base = sorteo_recuperado(numero)
    vacia = CategoriaConsolidada(
        aciertos=_sin(),
        ganadores=_sin(),
        pozo_destinado=_sin(),
        importe_individual=_sin(),
        estado_pozo=EstadoPozo.SIN_DETERMINAR,
    )
    siempre = base.modalidades[M.SIEMPRE_SALE]
    return replace(
        base,
        estado=EstadoSorteo.PARCIAL,
        motivos=("Faltan los premios de Siempre Sale",),
        modalidades={
            **base.modalidades,
            M.SIEMPRE_SALE: replace(siempre, categorias={"GANADORA": vacia}),
        },
    )


def sorteo_con_estados(numero: int = 3424) -> SorteoConsolidado:
    """Cada estado ([004] quickstart § 1 ``estados-3.0.csv``, SC-003)."""
    base = sorteo_recuperado(numero)
    primer = base.modalidades[M.PRIMER_SORTEO]
    segunda = base.modalidades[M.LA_SEGUNDA]
    discrepancia = Discrepancia(
        TipoDiscrepancia.VALOR_DISTINTO,
        ((F2, Decimal("5015.00")), (F3, Decimal("5547.85"))),
    )
    categorias_primer = {
        "PRIMER": primer.categorias["PRIMER"],  # vacante: 0.00 calculado
        "SEGUNDO": primer.categorias["SEGUNDO"],  # pozo destinado calculado
        "TERCER": CategoriaConsolidada(  # todo No disponible
            aciertos=_v(4),
            ganadores=_sin(),
            pozo_destinado=_sin(),
            importe_individual=_sin(),
            estado_pozo=EstadoPozo.SIN_DETERMINAR,
        ),
        "ACIERTOS_5": _cat(5, 3, "1000.00"),  # "Categoría de 5 aciertos" (RN-04)
    }
    categorias_segunda = {
        **segunda.categorias,
        "TERCER": CategoriaConsolidada(  # discrepancia de importes → Sin determinar (Observado)
            aciertos=_v(4),
            ganadores=_v(120),
            pozo_destinado=_sin(SIN_DETERMINAR),
            importe_individual=_sin(SIN_DETERMINAR, discrepancia=discrepancia),
            estado_pozo=EstadoPozo.CON_GANADORES,
        ),
    }
    revancha = CategoriaConsolidada(  # ganadores sin corroborar: Borrador con la marca
        aciertos=_v(6),
        ganadores=_v(1, F2, sin_corroborar=True),
        pozo_destinado=_v(Decimal("1450000000.00"), F2),
        importe_individual=_v(Decimal("1450000000.00"), F2),
        estado_pozo=EstadoPozo.CON_GANADORES,
    )
    pozo_extra = CategoriaConsolidada(  # Sin ganadores
        aciertos=_v(SIN_GANADORES),
        ganadores=_v(0),
        pozo_destinado=_sin(),
        importe_individual=_sin(),
        estado_pozo=EstadoPozo.VACANTE,
    )
    modalidades = {
        **base.modalidades,
        M.PRIMER_SORTEO: replace(primer, categorias=categorias_primer),
        M.LA_SEGUNDA: replace(segunda, categorias=categorias_segunda),
        M.REVANCHA: replace(base.modalidades[M.REVANCHA], categorias={"UNICO": revancha}),
        M.PREMIO_EXTRA: replace(
            base.modalidades[M.PREMIO_EXTRA], categorias={"GANADORA": pozo_extra}
        ),
    }
    return replace(
        base,
        modalidades=modalidades,
        estado=EstadoSorteo.CON_INCONSISTENCIAS,
        combina_fuentes=True,
        sin_corroborar=True,
        motivos=("Las fuentes informan importes distintos",),
        observaciones=(Observacion("OBS", "Dato de prueba", fuente=F2),),
    )


def sorteo_no_recuperado(numero: int = 3425) -> SorteoConsolidado:
    vacia = ModalidadConsolidada(False, _sin(), {})
    return SorteoConsolidado(
        numero=numero,
        fecha=_sin(),
        modalidades=dict.fromkeys(M, vacia),
        estado=EstadoSorteo.NO_RECUPERADO,
        motivos=("Ninguna fuente informa este número de sorteo",),
    )


def procedencia(*sorteos: SorteoConsolidado):
    return {
        s.numero: {
            F2: (f"https://numerosganadores.com.ar/sorteos/{s.numero}", MOMENTO),
            F3: (f"https://quiniya.com.ar/sorteos/{s.numero}", MOMENTO),
            F1: (f"https://www.quini-6-resultados.com.ar/quini6/sorteo-{s.numero}.htm", MOMENTO),
        }
        for s in sorteos
    }


def csv_3_0(*sorteos: SorteoConsolidado) -> str:
    return generar_csv(sorteos, procedencia(*sorteos))


def a_bytes(texto: str) -> bytes:
    return texto.encode("utf-8")


# --- Versiones 1.0 y 2.0 (R-02) -----------------------------------------------------------

ENCABEZADOS_2_0 = (
    *ENCABEZADOS_3_0[:20],
    "se_acumula_segun_fuente",
    "importe_trasladado",
    *ENCABEZADOS_3_0[20:],
)
ENCABEZADOS_1_0 = ENCABEZADOS_2_0[:-1]

_MODALIDAD_1_0 = {
    "Tradicional": "Tradicional – Primer Sorteo",
    "La Segunda": "Tradicional – La Segunda",
    "Pozo Extra": "Premio Extra",
}


def _filas(texto: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(texto, newline="")))


def _escribir(encabezados, filas) -> str:
    salida = io.StringIO()
    escritor = csv.writer(salida, lineterminator="\r\n")
    escritor.writerow(encabezados)
    for fila in filas:
        escritor.writerow([fila[c] for c in encabezados])
    return salida.getvalue()


def _quitar_calculados(procedencia: str) -> str:
    return " | ".join(t for t in procedencia.split(" | ") if t and ": Calculado: " not in t)


def a_2_0(texto_3_0: str) -> str:
    """Fila 3.0 → 2.0: mismas columnas más ``se_acumula_segun_fuente`` e ``importe_trasladado``."""
    filas = []
    for fila in _filas(texto_3_0):
        filas.append(
            {
                **fila,
                "version_contrato": "2.0",
                "se_acumula_segun_fuente": "No disponible",
                "importe_trasladado": "No disponible",
            }
        )
    return _escribir(ENCABEZADOS_2_0, filas)


def a_1_0(texto_3_0: str) -> str:
    """Fila 3.0 → 1.0 (R-02): nombres de [001], vacante ``No corresponde``, pozo calculado
    ``No disponible``, sin tramos ``Calculado`` ni ``numeros_pozo_extra``."""
    filas = []
    for fila in _filas(texto_3_0):
        nueva = {
            **fila,
            "version_contrato": "1.0",
            "modalidad": _MODALIDAD_1_0.get(fila["modalidad"], fila["modalidad"]),
            "se_acumula_segun_fuente": "No"
            if fila["estado_pozo"] == "Vacante"
            else "No disponible",
            "importe_trasladado": "No disponible",
        }
        tramos = fila["procedencia"]
        if "importe_individual: Calculado: " in tramos:
            nueva["importe_individual"] = "No corresponde"
        if "pozo_destinado: Calculado: " in tramos:
            nueva["pozo_destinado"] = "No disponible"
        nueva["procedencia"] = _quitar_calculados(tramos)
        filas.append(nueva)
    return _escribir(ENCABEZADOS_1_0, filas)


# --- Archivos de quickstart § 1 ----------------------------------------------------------


def valido_3_0() -> bytes:
    """3420 a 3422, nuevos y "Recuperado"."""
    return a_bytes(csv_3_0(*(sorteo_recuperado(n) for n in (3420, 3421, 3422))))


def parcial_3_0() -> bytes:
    """El 3422 (igual que en ``valido-3.0.csv``, RN-17) y el 3423 "Recuperado parcialmente";
    la fila 12 (Segundo Premio de Tradicional del 3423) con ``47`` en ``numero_3`` (AC-1.8)."""
    texto = csv_3_0(sorteo_recuperado(3422), sorteo_parcial(3423))
    lineas = texto.split("\r\n")
    celdas = next(csv.reader([lineas[11]]))
    assert celdas[1] == "3423" and celdas[14] == "Segundo Premio"
    celdas[ENCABEZADOS_3_0.index("numero_3")] = "47"
    salida = io.StringIO()
    csv.writer(salida, lineterminator="").writerow(celdas)
    lineas[11] = salida.getvalue()
    return a_bytes("\r\n".join(lineas))


def estados_3_0() -> bytes:
    return a_bytes(csv_3_0(sorteo_con_estados(3424), sorteo_no_recuperado(3425)))


def valido_1_0() -> bytes:
    return a_bytes(a_1_0(csv_3_0(sorteo_recuperado(3410))))


def valido_2_0() -> bytes:
    return a_bytes(a_2_0(csv_3_0(sorteo_recuperado(3411))))


def encabezado_roto() -> bytes:
    texto = csv_3_0(sorteo_recuperado(3426))
    return a_bytes(texto.replace("sorteo_numero", "numero_sorteo", 1))


def anual_3_0(cantidad: int = 114) -> bytes:
    """Archivo anual habitual: ≈ 110 sorteos, ≈ 1,1 MB (SC-008)."""
    return a_bytes(csv_3_0(*(sorteo_recuperado(3000 + i) for i in range(cantidad))))


def grande() -> bytes:
    """Más de 5 MiB (AC-1.11)."""
    contenido = anual_3_0(560)
    assert len(contenido) > 5 * 1024 * 1024
    return contenido


# --- Uno por cada motivo de RN-15 --------------------------------------------------------


def motivo_no_csv() -> tuple[str, bytes]:
    return "resultados.txt", valido_3_0()


def motivo_latin1() -> bytes:
    return csv_3_0(sorteo_recuperado(3427)).encode("latin-1", errors="replace")


def motivo_bom() -> bytes:
    return b"\xef\xbb\xbf" + valido_3_0()


def motivo_fin_de_linea() -> bytes:
    return valido_3_0().replace(b"\r\n", b"\n")


def motivo_vacio() -> bytes:
    return b""


def motivo_solo_encabezado() -> bytes:
    return a_bytes(",".join(ENCABEZADOS_3_0) + "\r\n")


def motivo_version_4() -> bytes:
    texto = csv_3_0(sorteo_recuperado(3428))
    return a_bytes(texto.replace("\r\n3.0,", "\r\n4.0,"))


def motivo_sin_filas_validas() -> bytes:
    """Todas las filas tienen menos columnas que el encabezado."""
    lineas = csv_3_0(sorteo_recuperado(3429)).split("\r\n")
    cortas = [lineas[0], *(",".join(linea.split(",")[:10]) for linea in lineas[1:] if linea)]
    return a_bytes("\r\n".join(cortas) + "\r\n")


#: Archivos chicos versionados en tests/fixtures/cargas/ (T006).
VERSIONADOS = {
    "valido-3.0.csv": valido_3_0,
    "parcial-3.0.csv": parcial_3_0,
    "estados-3.0.csv": estados_3_0,
    "encabezado-roto.csv": encabezado_roto,
    "valido-1.0.csv": valido_1_0,
    "valido-2.0.csv": valido_2_0,
}

#: Archivos que se generan en memoria y no se versionan.
GENERADOS = {"grande.csv": grande, "anual-3.0.csv": anual_3_0}

MOTIVOS = {
    "latin1.csv": motivo_latin1,
    "con-bom.csv": motivo_bom,
    "fin-de-linea.csv": motivo_fin_de_linea,
    "vacio.csv": motivo_vacio,
    "solo-encabezado.csv": motivo_solo_encabezado,
    "version-4.0.csv": motivo_version_4,
    "sin-filas-validas.csv": motivo_sin_filas_validas,
}


def escribir_todos(carpeta: Path, incluir_generados: bool = True) -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    escritos = []
    archivos = {**VERSIONADOS, **MOTIVOS, **(GENERADOS if incluir_generados else {})}
    for nombre, funcion in archivos.items():
        ruta = carpeta / nombre
        ruta.write_bytes(funcion())
        escritos.append(ruta)
    nombre, contenido = motivo_no_csv()
    (carpeta / nombre).write_bytes(contenido)
    escritos.append(carpeta / nombre)
    return escritos


if __name__ == "__main__":
    destino = Path(sys.argv[1] if len(sys.argv) > 1 else "tests/fixtures/cargas")
    for ruta in escribir_todos(destino):
        print(ruta, ruta.stat().st_size)
