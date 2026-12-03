"""[004] RN-14, RN-15, R-03, AC-1.8: lectura estricta de un archivo CSV (T034).

``leer_archivo`` comprueba, en el orden de R-03, los ocho motivos cerrados por los que un archivo
no se puede cargar y, si se puede leer, lleva cada fila a ``FilaNormalizada`` o la descarta con
su ``ErrorFila``. Ninguna celda se evalúa.
"""

from __future__ import annotations

import csv
import io

from dominio.carga.gramaticas import (
    COLUMNAS_TEXTO,
    PELIGROSOS,
    Gramatica,
    gramatica_por_encabezado,
    nombre_categoria_archivo,
    normalizar,
    recortar,
    texto_error,
)
from dominio.carga.limites import MAX_BYTES_ARCHIVO
from dominio.carga.tipos import (
    ArchivoIlegible,
    ArchivoLeido,
    ErrorFila,
    FilaNormalizada,
)
from dominio.mensajes import mensaje, mensaje_cantidad


def _ilegible(codigo: str, clave: str, **extra) -> ArchivoIlegible:
    return ArchivoIlegible(codigo, mensaje(clave, **extra.pop("valores", {})), **extra)


def _registros(texto: str) -> list[str] | None:
    """Parte el texto en registros por ``\\r\\n`` fuera de comillas; ``None`` si algún fin de
    línea fuera de comillas no es ``\\r\\n`` (RN-15 (4))."""
    registros: list[str] = []
    inicio = 0
    entre_comillas = False
    i = 0
    largo = len(texto)
    while i < largo:
        caracter = texto[i]
        if caracter == '"':
            entre_comillas = not entre_comillas
        elif not entre_comillas and caracter == "\r":
            if i + 1 >= largo or texto[i + 1] != "\n":
                return None
            registros.append(texto[inicio:i])
            i += 2
            inicio = i
            continue
        elif not entre_comillas and caracter == "\n":
            return None
        i += 1
    if inicio < largo:
        registros.append(texto[inicio:])
    return registros


def _celdas(registro: str) -> list[str] | None:
    try:
        filas = list(csv.reader(io.StringIO(registro, newline=""), strict=True))
    except csv.Error:
        return None
    if len(filas) != 1:
        return [] if not filas else None
    return filas[0]


def _sin_apostrofo(celda: str) -> str | None:
    """[004] RN-14: quita el apóstrofo de protección; ``None`` si la celda parece una fórmula."""
    if celda.startswith("'") and celda[1:2] and celda[1] in PELIGROSOS:
        return celda[1:]
    if celda.startswith(PELIGROSOS):
        return None
    return celda


def _revisar_fila(
    gramatica: Gramatica, fila: int, celdas: list[str]
) -> FilaNormalizada | ErrorFila:
    columnas = gramatica.columnas
    if len(celdas) != len(columnas):
        texto = mensaje_cantidad(
            "carga.fila_columnas",
            len(celdas),
            fila=fila,
            cantidad=len(celdas),
            esperadas=len(columnas),
        )
        return ErrorFila(fila, None, "COLUMNAS", texto)
    limpias: dict[str, str] = {}
    for columna, celda in zip(columnas, celdas, strict=True):
        limpia = _sin_apostrofo(celda)
        if limpia is None:
            return ErrorFila(
                fila, columna, "FORMULA", mensaje("carga.fila_formula", fila=fila, columna=columna)
            )
        if limpia == "" and columna not in COLUMNAS_TEXTO:
            return ErrorFila(
                fila, columna, "VACIA", mensaje("carga.fila_vacia", fila=fila, columna=columna)
            )
        limpias[columna] = limpia
    version = gramatica.version.value
    if limpias["version_contrato"] != version:
        texto = mensaje(
            "carga.fila_version",
            fila=fila,
            valor=recortar(limpias["version_contrato"]),
            version=version,
        )
        return ErrorFila(fila, "version_contrato", "VERSION", texto)
    normalizada = normalizar(gramatica, fila, limpias)
    if isinstance(normalizada, tuple):
        clave, columna, valor = normalizada
        return ErrorFila(fila, columna, "VALOR", texto_error(clave, fila, columna, valor))
    if (
        normalizada.modalidad is not None
        and normalizada.categoria is not None
        and not normalizada.categoria.startswith("ACIERTOS_")
        and normalizada.categoria not in normalizada.modalidad.categorias
    ):
        texto = mensaje(
            "carga.fila_categoria",
            fila=fila,
            categoria=nombre_categoria_archivo(normalizada.categoria),
            modalidad=normalizada.modalidad.nombre,
        )
        return ErrorFila(fila, "categoria", "CATEGORIA", texto)
    return normalizada


def _repetidas(filas: list[FilaNormalizada]) -> tuple[list[FilaNormalizada], list[ErrorFila]]:
    """[004] RN-14, casos límite: dos filas del mismo sorteo, modalidad y categoría se informan
    las dos y esa categoría no se carga."""
    por_clave: dict[tuple, list[FilaNormalizada]] = {}
    for fila in filas:
        clave = (fila.sorteo_numero, fila.modalidad, fila.categoria)
        por_clave.setdefault(clave, []).append(fila)
    errores: list[ErrorFila] = []
    descartadas: set[int] = set()
    for grupo in por_clave.values():
        if len(grupo) < 2:
            continue
        for fila in grupo:
            otra = next(f for f in grupo if f is not fila)
            modalidad = fila.modalidad.nombre if fila.modalidad else "No disponible"
            texto = mensaje(
                "carga.fila_repetida",
                fila=fila.fila,
                sorteo=fila.sorteo_numero,
                modalidad=modalidad,
                categoria=nombre_categoria_archivo(fila.categoria),
                otra=otra.fila,
            )
            errores.append(ErrorFila(fila.fila, None, "REPETIDA", texto))
            descartadas.add(fila.fila)
    return [f for f in filas if f.fila not in descartadas], errores


def leer_archivo(nombre: str, contenido: bytes) -> ArchivoLeido | ArchivoIlegible:
    """[004] R-03: motivos de RN-15 en orden (1) extensión, (2) tamaño, (3) UTF-8 sin BOM,
    (4) ``\\r\\n``, (5) filas después del encabezado, (6) encabezado, (7) versión de las filas,
    (8) al menos una fila interpretada."""
    if not nombre.lower().endswith(".csv"):
        return _ilegible("NO_CSV", "carga.motivo_no_csv")
    if len(contenido) > MAX_BYTES_ARCHIVO:
        return _ilegible("TAMANO", "carga.archivo_excedido", valores={"nombre": nombre})
    if contenido.startswith(b"\xef\xbb\xbf"):
        return _ilegible("CODIFICACION", "carga.motivo_codificacion")
    try:
        texto = contenido.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return _ilegible("CODIFICACION", "carga.motivo_codificacion")
    registros = _registros(texto)
    if registros is None:
        return _ilegible("FIN_DE_LINEA", "carga.motivo_fin_de_linea")
    if len(registros) < 2:
        return _ilegible("VACIO", "carga.motivo_vacio")
    encabezado = _celdas(registros[0])
    gramatica = gramatica_por_encabezado(encabezado or [])
    if gramatica is None:
        return _ilegible("ENCABEZADO", "carga.motivo_encabezado")
    datos = registros[1:]
    total = len(datos)
    celdas_por_fila = [_celdas(r) for r in datos]
    if all(
        not celdas or celdas[0].lstrip("'") != gramatica.version.value for celdas in celdas_por_fila
    ):
        return _ilegible(
            "VERSION", "carga.motivo_version", version=gramatica.version, total_filas=total
        )
    validas: list[FilaNormalizada] = []
    errores: list[ErrorFila] = []
    for indice, celdas in enumerate(celdas_por_fila):
        fila = indice + 2  # el encabezado es la fila 1 (R-03)
        if celdas is None:
            celdas = datos[indice].split(",")
        resultado = _revisar_fila(gramatica, fila, celdas)
        if isinstance(resultado, ErrorFila):
            errores.append(resultado)
        else:
            validas.append(resultado)
    validas, repetidas = _repetidas(validas)
    errores = sorted([*errores, *repetidas], key=lambda e: e.fila)
    if not validas:
        return _ilegible(
            "SIN_FILAS_VALIDAS",
            "carga.motivo_sin_filas",
            version=gramatica.version,
            total_filas=total,
            errores=tuple(errores),
        )
    return ArchivoLeido(gramatica.version, tuple(validas), tuple(errores), total)
