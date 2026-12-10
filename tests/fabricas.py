"""Fábricas de datos de prueba. Escriben directamente con el ORM, sin pasar por los
servicios de US2, para que cada historia se pruebe sola. Nunca se cargan en producción
(contracts/comandos.md)."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from django.utils import timezone

from cargas.models import ArchivoCargado, Carga
from cuentas.models import Usuario
from dominio.tipos import ORDEN_MODALIDADES, Modalidad
from resultados.models import (
    Concurso,
    EstadoVersion,
    ModalidadConcurso,
    OrigenVersion,
    PremioCategoria,
    VersionNumeros,
    VersionPremios,
)

TODAS = ORDEN_MODALIDADES
CLAVE = "clave-segura-123"
#: Contraseña que cumple los requisitos de una cuenta nueva (dominio/contrasena.py).
CLAVE_NUEVA = "Quini-6-segura"
FUENTE = ("Extracto oficial de prueba", date(2025, 1, 10))


def crear_usuario(email: str, admin: bool = False, password: str = CLAVE) -> Usuario:
    return Usuario.objects.create_user(email=email, password=password, es_administrador=admin)


def _autor() -> Usuario:
    usuario = Usuario.objects.filter(es_administrador=True).order_by("id").first()
    return usuario or crear_usuario("fabrica-admin@prueba.local", admin=True)


def crear_concurso(numero: int, fecha: date, modalidades=TODAS) -> Concurso:
    concurso = Concurso.objects.create(numero=numero, fecha_sorteo=fecha, creado_por=_autor())
    for modalidad in modalidades:
        ModalidadConcurso.objects.create(concurso=concurso, modalidad=modalidad.value)
    return concurso


def _mc(concurso: Concurso, modalidad: Modalidad) -> ModalidadConcurso:
    return ModalidadConcurso.objects.get(concurso=concurso, modalidad=modalidad.value)


def _a_datetime(valor: date | datetime | None) -> datetime:
    if valor is None:
        return timezone.now()
    if isinstance(valor, datetime):
        return valor if timezone.is_aware(valor) else timezone.make_aware(valor)
    return timezone.make_aware(datetime(valor.year, valor.month, valor.day, 12, 0))


def _reemplazar_publicada(modelo, mc, momento):
    modelo.objects.filter(modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA).update(
        estado=EstadoVersion.REEMPLAZADA, reemplazada_en=momento
    )


def cargar_numeros(
    concurso: Concurso,
    modalidad: Modalidad,
    numeros,
    estado: str = "PUBLICADA",
    fuente=FUENTE,
    es_correccion: bool = False,
    publicada_en=None,
    motivo_correccion: str = "Corrección de prueba",
) -> VersionNumeros:
    mc = _mc(concurso, modalidad)
    autor = _autor()
    momento = _a_datetime(publicada_en)
    if estado == EstadoVersion.PUBLICADA:
        _reemplazar_publicada(VersionNumeros, mc, momento)
    version = VersionNumeros(
        modalidad_concurso=mc,
        estado=estado,
        fuente_descripcion=fuente[0] if fuente else "",
        fuente_fecha_consulta=fuente[1] if fuente else None,
        es_correccion=es_correccion,
        motivo_correccion=motivo_correccion if es_correccion else "",
        motivo_observacion="Observación de prueba" if estado == EstadoVersion.OBSERVADO else "",
        creada_por=autor,
        actualizada_por=autor,
    )
    version.asignar_numeros(numeros)
    if estado == EstadoVersion.PUBLICADA:
        version.publicada_por = autor
        version.publicada_en = momento
    version.save()
    return version


def cargar_premios(
    concurso: Concurso,
    modalidad: Modalidad,
    categorias: dict | None = None,
    aciertos_categoria_ganadora: int | None = None,
    sin_ganadores: bool = False,
    estado: str = "PUBLICADA",
    fuente=FUENTE,
    es_correccion: bool = False,
    publicada_en=None,
    motivo_correccion: str = "Corrección de prueba",
) -> VersionPremios:
    """``categorias``: ``{"PRIMER": {"ganadores": 1, "importe_individual": "1000.00"}, ...}``.
    Las categorías no indicadas se crean con todos sus datos "no disponibles"."""
    mc = _mc(concurso, modalidad)
    autor = _autor()
    momento = _a_datetime(publicada_en)
    if estado == EstadoVersion.PUBLICADA:
        _reemplazar_publicada(VersionPremios, mc, momento)
    version = VersionPremios.objects.create(
        modalidad_concurso=mc,
        estado=estado,
        aciertos_categoria_ganadora=aciertos_categoria_ganadora,
        sin_ganadores=sin_ganadores,
        fuente_descripcion=fuente[0] if fuente else "",
        fuente_fecha_consulta=fuente[1] if fuente else None,
        es_correccion=es_correccion,
        motivo_correccion=motivo_correccion if es_correccion else "",
        motivo_observacion="Observación de prueba" if estado == EstadoVersion.OBSERVADO else "",
        creada_por=autor,
        actualizada_por=autor,
        publicada_por=autor if estado == EstadoVersion.PUBLICADA else None,
        publicada_en=momento if estado == EstadoVersion.PUBLICADA else None,
    )
    categorias = categorias or {}
    for codigo in modalidad.categorias:
        datos = categorias.get(codigo, {})
        PremioCategoria.objects.create(
            version_premios=version,
            categoria=codigo,
            ganadores=datos.get("ganadores"),
            importe_categoria=_dec(datos.get("importe_categoria")),
            importe_individual=_dec(datos.get("importe_individual")),
            pozo_vacante_acumulado=_dec(datos.get("pozo_vacante_acumulado")),
        )
    return version


def _dec(valor):
    if valor is None:
        return None
    return Decimal(str(valor))


def marcar_en_revision(concurso: Concurso, modalidad: Modalidad, bloque: str, motivo: str):
    mc = _mc(concurso, modalidad)
    setattr(mc, f"{bloque}_en_revision", True)
    setattr(mc, f"{bloque}_motivo_revision", motivo)
    mc.save()
    return mc


PS, LS, RV, SS, PE = ORDEN_MODALIDADES

#: Los tres ejemplos de referencia de la spec (AC-5.33).
EJEMPLOS_REFERENCIA = {
    1: {
        "jugada": frozenset({3, 8, 14, 21, 32, 40}),
        "numeros": {
            PS: frozenset({3, 8, 14, 21, 32, 40}),
            LS: frozenset({3, 8, 14, 21, 32, 41}),
            RV: frozenset({3, 8, 14, 21, 33, 41}),
            SS: frozenset({3, 8, 14, 22, 33, 41}),
        },
    },
    2: {
        "jugada": frozenset({1, 7, 12, 19, 28, 44}),
        "numeros": {
            PS: frozenset({1, 7, 12, 19, 30, 45}),
            LS: frozenset({1, 7, 12, 20, 30, 45}),
            RV: frozenset({1, 7, 12, 19, 28, 44}),
            SS: frozenset({1, 7, 12, 19, 28, 40}),
        },
    },
    3: {
        "jugada": frozenset({2, 9, 16, 23, 31, 42}),
        "numeros": {
            PS: frozenset({2, 9, 16, 25, 34, 45}),
            LS: frozenset({2, 11, 16, 23, 35, 42}),
            RV: frozenset({5, 9, 18, 23, 31, 42}),
            SS: frozenset({2, 9, 16, 23, 31, 40}),
        },
    },
}


def crear_concurso_ejemplo(n: int, numero: int, fecha: date = date(2025, 3, 2)) -> Concurso:
    """Crea el concurso del ejemplo ``n`` con las cinco modalidades y publica sus números."""
    concurso = crear_concurso(numero, fecha)
    for modalidad, numeros in EJEMPLOS_REFERENCIA[n]["numeros"].items():
        cargar_numeros(concurso, modalidad, numeros)
    return concurso


# --- [004] Cargas de archivos (T015) ---------------------------------------------------------


def crear_carga(autor: Usuario, estado: str = Carga.Estado.EN_REVISION, **campos) -> Carga:
    """Carga con valores válidos para su estado (data-model § 1.1)."""
    ahora = timezone.now()
    valores = {"creada_por": autor, "estado": estado, "creada_en": ahora}
    if estado != Carga.Estado.EN_REVISION:
        valores.update(confirmada_por=autor, confirmada_en=ahora)
    if estado == Carga.Estado.TERMINADA:
        valores["finalizada_en"] = ahora
    valores.update(campos)
    return Carga.objects.create(**valores)


def crear_archivo_cargado(
    carga: Carga,
    orden: int = 1,
    nombre: str = "valido-3.0.csv",
    contenido: bytes = b"version_contrato\r\n",
    resultado: str = ArchivoCargado.Resultado.PENDIENTE,
    motivo: str = "",
    **campos,
) -> ArchivoCargado:
    valores = {
        "carga": carga,
        "orden": orden,
        "nombre": nombre,
        "tamano": len(contenido),
        "contenido": contenido,
        "version_contrato": "3.0",
        "resultado": resultado,
        "motivo": motivo,
        "procesado_en": None if resultado == ArchivoCargado.Resultado.PENDIENTE else timezone.now(),
    }
    valores.update(campos)
    return ArchivoCargado.objects.create(**valores)


def crear_origen_version(version, archivo: ArchivoCargado | None = None, datos=None, sorteo=None):
    """``OrigenVersion`` de una versión de números o de premios (data-model § 1.3)."""
    if archivo is None:
        autor = _autor()
        archivo = crear_archivo_cargado(crear_carga(autor, estado=Carga.Estado.TERMINADA))
    campo = "version_numeros" if isinstance(version, VersionNumeros) else "version_premios"
    return OrigenVersion.objects.create(
        **{campo: version},
        archivo=archivo,
        cargado_por=archivo.carga.confirmada_por or archivo.carga.creada_por,
        sorteo=sorteo
        or {
            "estado": "Recuperado",
            "motivos": [],
            "combina_fuentes": False,
            "sin_corroborar": False,
        },
        datos=datos or {},
    )


# --- [004] Ampliación HU-06 a HU-09 (T131) ---------------------------------------------------

#: Casos especiales de ``crear_escenario_listado``, en este orden, uno por sorteo (los más
#: recientes del escenario). quickstart.md § 7; RN-22 (situación de revisión de cada uno).
CASOS_LISTADO = (
    "observado",  # Con errores bloqueantes (un bloque Observado)
    "sin_fuente",  # Con errores bloqueantes (Borrador sin fuente registrada)
    "perdida",  # Requiere publicación individual (corrección que deja sin valor un importe)
    "mismos_numeros",  # Con advertencias (dos modalidades con los mismos seis números)
    "sin_corroborar",  # Con advertencias (dato "Sin corroborar" de una carga)
    "listo",  # Listo para publicar
    "publicado",  # Sin pendientes
    "en_revision",  # Sin pendientes (publicado "En revisión" sin corrección)
    "con_jugadas",  # Sin pendientes, publicado con 3 jugadas de una cuenta común
    "borrador_sin_jugadas",  # Listo para publicar, sin jugadas
)

MODALIDADES_LISTADO = (PS, LS, RV, SS)
_PUBLICADOS = ("publicado", "en_revision", "con_jugadas")


class EscenarioListado:
    """Resultado de ``crear_escenario_listado``: número de sorteo de cada caso especial."""

    def __init__(self, numeros: dict[str, int], todos: list[int], comun: Usuario):
        self.numeros = numeros
        self.todos = todos
        self.comun = comun

    def __getitem__(self, caso: str) -> int:
        return self.numeros[caso]


def _numeros_de(i: int, k: int) -> list[int]:
    inicio = (i + k * 3) % 40
    return list(range(inicio, inicio + 6))


def _fechas(cantidad: int, anios: tuple[int, ...]) -> list[date]:
    from datetime import timedelta

    inicio, fin = date(anios[0], 1, 3), date(anios[-1], 12, 30)
    paso = max(1, (fin - inicio).days // max(1, cantidad))
    return [min(fin, inicio + timedelta(days=paso * i)) for i in range(cantidad)]


def crear_escenario_listado(
    cantidad: int = 60,
    anios: tuple[int, ...] = (2023, 2024),
    con_pendientes: int | None = None,
    primer_numero: int = 3000,
    modalidades=MODALIDADES_LISTADO,
    especiales: bool | tuple[str, ...] = True,
) -> EscenarioListado:
    """[004] T131, R-30: ``cantidad`` sorteos deterministas repartidos en ``anios``, del más
    antiguo al más reciente, escritos con ``bulk_create`` (1.000 sorteos en pocos segundos).

    Si ``especiales`` (``True`` o una tupla de casos), los últimos sorteos son los casos
    especiales (``EscenarioListado[caso]``). De los demás, ``con_pendientes`` quedan "Listo
    para publicar" (todo en Borrador con fuente) y el resto publicados; por defecto, la mitad.
    Las categorías se crean "no disponibles", así que no generan advertencias de [001] RN-22.
    """
    from jugadas.models import Jugada

    autor = _autor()
    comun = Usuario.objects.filter(email="comun-escenario@prueba.local").first()
    comun = comun or crear_usuario("comun-escenario@prueba.local")
    if especiales is True:
        lista_especiales = list(CASOS_LISTADO)
    else:
        lista_especiales = [c for c in CASOS_LISTADO if c in (especiales or ())]
    lista_especiales = lista_especiales[:cantidad]
    comunes = cantidad - len(lista_especiales)
    pendientes = comunes // 2 if con_pendientes is None else min(comunes, con_pendientes)
    casos = ["listo" if i >= comunes - pendientes else "publicado" for i in range(comunes)]
    casos += lista_especiales
    numeros = [primer_numero + i for i in range(cantidad)]

    ahora = timezone.now()
    Concurso.objects.bulk_create(
        [
            Concurso(numero=n, fecha_sorteo=f, creado_por=autor)
            for n, f in zip(numeros, _fechas(cantidad, anios), strict=True)
        ]
    )
    concursos = list(Concurso.objects.filter(numero__in=numeros).order_by("numero"))
    ModalidadConcurso.objects.bulk_create(
        [
            ModalidadConcurso(
                concurso=c,
                modalidad=m.value,
                numeros_en_revision=casos[i] == "en_revision" and m is PS,
                numeros_motivo_revision=(
                    "Revisión de prueba" if casos[i] == "en_revision" and m is PS else ""
                ),
            )
            for i, c in enumerate(concursos)
            for m in modalidades
        ]
    )
    mcs = list(ModalidadConcurso.objects.filter(concurso__in=concursos).select_related("concurso"))
    indice = {n: i for i, n in enumerate(numeros)}
    versiones_n, versiones_p = [], []
    for mc in mcs:
        i = indice[mc.concurso.numero]
        caso, m = casos[i], mc.modalidad_enum
        k = list(modalidades).index(m)
        publicado = caso in _PUBLICADOS
        estado = EstadoVersion.PUBLICADA if publicado else EstadoVersion.BORRADOR
        if caso == "observado" and m is PS:
            estado = EstadoVersion.OBSERVADO
        sin_fuente = caso == "sin_fuente" and m is PS
        base = {
            "modalidad_concurso": mc,
            "estado": estado,
            "fuente_descripcion": "" if sin_fuente else FUENTE[0],
            "fuente_fecha_consulta": None if sin_fuente else FUENTE[1],
            "motivo_observacion": (
                "Observación de prueba" if estado == EstadoVersion.OBSERVADO else ""
            ),
            "creada_por": autor,
            "actualizada_por": autor,
            "publicada_por": autor if publicado else None,
            "publicada_en": ahora if publicado else None,
        }
        if m.tiene_extraccion_propia:
            v = VersionNumeros(**base)
            v.asignar_numeros(_numeros_de(i, 0 if caso == "mismos_numeros" and k == 1 else k))
            versiones_n.append(v)
        if caso == "perdida" and m is PS:
            base = {
                **base,
                "estado": EstadoVersion.PUBLICADA,
                "publicada_por": autor,
                "publicada_en": ahora,
            }
        versiones_p.append(VersionPremios(**base))
    VersionNumeros.objects.bulk_create(versiones_n)
    VersionPremios.objects.bulk_create(versiones_p)
    PremioCategoria.objects.bulk_create(
        [
            PremioCategoria(version_premios=v, categoria=codigo)
            for v in VersionPremios.objects.filter(modalidad_concurso__in=mcs).select_related(
                "modalidad_concurso"
            )
            for codigo in v.modalidad_concurso.modalidad_enum.categorias
        ]
    )

    por_caso = {caso: numeros[comunes + j] for j, caso in enumerate(lista_especiales)}
    if "perdida" in por_caso:
        # Premios de Primer Sorteo publicados con un importe y una corrección cargada desde un
        # archivo que lo deja "no disponible" (RN-11); los demás bloques quedan en Borrador.
        concurso = Concurso.objects.get(numero=por_caso["perdida"])
        PremioCategoria.objects.filter(
            version_premios__modalidad_concurso=_mc(concurso, PS),
            categoria=PS.categorias[0],
        ).update(ganadores=1, importe_individual=Decimal("1000.00"))
        crear_origen_version(cargar_premios(concurso, PS, estado="BORRADOR", es_correccion=True))
    if "sin_corroborar" in por_caso:
        concurso = Concurso.objects.get(numero=por_caso["sin_corroborar"])
        version = VersionNumeros.objects.get(modalidad_concurso=_mc(concurso, PS))
        crear_origen_version(
            version,
            datos={"numeros": {"valor": sorted(version.numeros), "sin_corroborar": True}},
        )
    if "con_jugadas" in por_caso:
        concurso = Concurso.objects.get(numero=por_caso["con_jugadas"])
        jugadas = []
        for j in range(3):
            jugada = Jugada(usuario=comun, concurso=concurso, costo=Decimal("1500.00"))
            jugada.asignar_numeros(range(j + 1, j + 7))
            jugadas.append(jugada)
        Jugada.objects.bulk_create(jugadas)
    return EscenarioListado(por_caso, numeros, comun)


def crear_lote(autor: Usuario, estado: str = "PREPARADA", **campos):
    """[004] T142: ``PublicacionLote`` con valores válidos para su estado (data-model § 6.1)."""
    from resultados.models import PublicacionLote

    ahora = timezone.now()
    valores = {"creada_por": autor, "estado": estado, "creada_en": ahora}
    if estado != PublicacionLote.Estado.PREPARADA:
        valores.update(confirmada_en=ahora, cotejo_confirmado=True)
    if estado == PublicacionLote.Estado.TERMINADA:
        valores["finalizada_en"] = ahora
    valores.update(campos)
    return PublicacionLote.objects.create(**valores)


def crear_bloque_lote(
    lote, version, clase: str = "PUBLICAR", resultado: str = "PENDIENTE", **campos
):
    """``BloqueLote`` de una versión de números o de premios, con su instantánea (§ 6.2)."""
    from resultados.models import Bloque, BloqueLote

    mc = version.modalidad_concurso
    es_numeros = isinstance(version, VersionNumeros)
    valores = {
        "lote": lote,
        "concurso": mc.concurso,
        "modalidad": mc.modalidad,
        "bloque": Bloque.NUMEROS if es_numeros else Bloque.PREMIOS,
        "version_numeros": version if es_numeros else None,
        "version_premios": None if es_numeros else version,
        "estado_visto": version.estado,
        "actualizada_en_vista": version.actualizada_en,
        "clase": clase,
        "es_correccion": version.es_correccion,
        "resultado": resultado,
        "procesado_en": None if resultado == "PENDIENTE" else timezone.now(),
    }
    valores.update(campos)
    return BloqueLote.objects.create(**valores)
