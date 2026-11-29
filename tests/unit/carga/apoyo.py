"""Ayudas de las pruebas del dominio de la carga ([004] T018 a T023): filas 3.0 armadas con
``generar_csv`` (tests/cargas_muestras.py) y modificadas celda a celda."""

from __future__ import annotations

import csv
import io

from dominio.carga.gramaticas import COLUMNAS_3_0
from dominio.carga.interpretacion import interpretar
from dominio.carga.lectura import leer_archivo
from dominio.carga.planificacion import planificar
from dominio.carga.tipos import ArchivoLeido
from tests import cargas_muestras as muestras


def filas_3_0(*sorteos) -> list[dict[str, str]]:
    texto = muestras.csv_3_0(*(sorteos or (muestras.sorteo_recuperado(3420),)))
    return list(csv.DictReader(io.StringIO(texto, newline="")))


def armar(filas: list[dict[str, str]], encabezados=COLUMNAS_3_0) -> bytes:
    salida = io.StringIO()
    escritor = csv.writer(salida, lineterminator="\r\n")
    escritor.writerow(encabezados)
    for fila in filas:
        escritor.writerow([fila.get(c, "") for c in encabezados])
    return salida.getvalue().encode("utf-8")


def fila_de(filas, modalidad: str, categoria: str, numero: int | None = None) -> dict[str, str]:
    return next(
        f
        for f in filas
        if f["modalidad"] == modalidad
        and f["categoria"] == categoria
        and (numero is None or f["sorteo_numero"] == str(numero))
    )


def leer(contenido: bytes, nombre: str = "prueba.csv") -> ArchivoLeido:
    leido = leer_archivo(nombre, contenido)
    assert isinstance(leido, ArchivoLeido), leido
    return leido


def sorteos_de(contenido: bytes):
    return interpretar(leer(contenido).filas)


def sorteo_de(contenido: bytes, numero: int | None = None):
    sorteos = sorteos_de(contenido)
    return sorteos[0] if numero is None else next(s for s in sorteos if s.numero == numero)


def plan_de(contenido: bytes, actual=None, numero: int | None = None, archivo: str = "a.csv"):
    return planificar(sorteo_de(contenido, numero), actual, archivo)


def bloque_de(plan, modalidad, bloque: str):
    return next(b for b in plan.bloques if b.modalidad is modalidad and b.bloque == bloque)
