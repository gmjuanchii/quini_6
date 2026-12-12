"""Operaciones administrativas sobre resultados (US2, US7).

Transiciones de data-model.md: borrador → observado → borrador → publicado → en revisión →
corrección. Cada operación corre en una transacción y deja su entrada en ``RegistroCambio``
(NFR-006). Las reglas de consistencia viven en ``dominio.consistencia``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date

from django.db import IntegrityError, transaction
from django.utils import timezone

from dominio.consistencia import Observacion, revisar_numeros, revisar_premios
from dominio.mensajes import MENSAJES, mensaje
from dominio.numeros import mensaje_error_extraccion, validar_extraccion
from dominio.tipos import MODALIDADES_PREMIO_EXTRA, ORDEN_MODALIDADES, CategoriaPublicada, Modalidad
from resultados import consultas
from resultados.models import (
    ESTADOS_EN_TRABAJO,
    Accion,
    Bloque,
    Concurso,
    EstadoVersion,
    ModalidadConcurso,
    OrigenVersion,
    PremioCategoria,
    RegistroCambio,
    VersionNumeros,
    VersionPremios,
)

NUMEROS = consultas.NUMEROS
PREMIOS = consultas.PREMIOS
CAMPOS_PREMIO = ("ganadores", "importe_categoria", "importe_individual", "pozo_vacante_acumulado")
PREMIO_EXTRA_REQUIERE = "POZO EXTRA requiere TRADICIONAL, LA SEGUNDA y REVANCHA"
COTEJO_FALTANTE = MENSAJES["admin.falta_cotejo"]  # [004] AC-8.4: catalogado sin cambiar el texto


class ErrorResultados(Exception):
    def __init__(self, mensajes: str | list[str]):
        self.mensajes = [mensajes] if isinstance(mensajes, str) else list(mensajes)
        super().__init__("; ".join(self.mensajes))


class ConcursoDuplicado(ErrorResultados):
    def __init__(self, numero: int):
        self.numero = numero
        super().__init__(mensaje("admin.concurso_duplicado", N=numero))


# --- Utilidades ------------------------------------------------------------------------


def _texto_fuente(descripcion: str, fecha: date | None) -> str:
    partes = [descripcion.strip()] if descripcion and descripcion.strip() else []
    if fecha:
        partes.append(f"consultada el {fecha.strftime('%d/%m/%Y')}")
    return ", ".join(partes)


def _registrar(
    autor,
    concurso: Concurso,
    accion: str,
    bloque: str,
    modalidad: Modalidad | None = None,
    valor_anterior=None,
    valor_nuevo=None,
    motivo: str = "",
    fuente: str = "",
    origen: dict | None = None,
) -> RegistroCambio:
    return RegistroCambio.objects.create(
        concurso=concurso,
        modalidad=modalidad.value if modalidad else None,
        bloque=bloque,
        accion=accion,
        valor_anterior=valor_anterior,
        valor_nuevo=valor_nuevo,
        autor=autor,
        motivo=motivo,
        fuente=fuente,
        origen=origen,
    )


def _bloque_registro(bloque: str) -> str:
    return Bloque.NUMEROS if bloque == NUMEROS else Bloque.PREMIOS


def _modelo(bloque: str):
    return VersionNumeros if bloque == NUMEROS else VersionPremios


def _bloque_de(version) -> str:
    return NUMEROS if isinstance(version, VersionNumeros) else PREMIOS


def _bloquear_mc(mc: ModalidadConcurso) -> ModalidadConcurso:
    return ModalidadConcurso.objects.select_for_update().select_related("concurso").get(pk=mc.pk)


def _validar_modalidades(modalidades: Iterable[Modalidad]) -> list[Modalidad]:
    elegidas = [m for m in ORDEN_MODALIDADES if m in set(modalidades)]
    if not elegidas:
        raise ErrorResultados(MENSAJES["admin.falta_modalidad"])
    if Modalidad.PREMIO_EXTRA in elegidas and not all(
        m in elegidas for m in MODALIDADES_PREMIO_EXTRA
    ):
        raise ErrorResultados(PREMIO_EXTRA_REQUIERE)
    return elegidas


def _valor_concurso(concurso: Concurso, modalidades: list[str]) -> dict:
    return {
        "numero": concurso.numero,
        "fecha_sorteo": concurso.fecha_sorteo.isoformat(),
        "modalidades": modalidades,
    }


def _modalidades_actuales(concurso: Concurso) -> list[str]:
    actuales = {mc.modalidad for mc in concurso.modalidades.all()}
    return [m.value for m in ORDEN_MODALIDADES if m.value in actuales]


# --- Concursos -------------------------------------------------------------------------


def crear_concurso(autor, numero: int, fecha_sorteo: date, modalidades) -> Concurso:
    elegidas = _validar_modalidades(modalidades)
    if Concurso.objects.filter(numero=numero).exists():
        raise ConcursoDuplicado(numero)
    try:
        with transaction.atomic():
            concurso = Concurso.objects.create(
                numero=numero, fecha_sorteo=fecha_sorteo, creado_por=autor
            )
            for modalidad in elegidas:
                ModalidadConcurso.objects.create(concurso=concurso, modalidad=modalidad.value)
            _registrar(
                autor,
                concurso,
                Accion.CREAR_CONCURSO,
                Bloque.CONCURSO,
                valor_nuevo=_valor_concurso(concurso, [m.value for m in elegidas]),
            )
    except IntegrityError as error:
        raise ConcursoDuplicado(numero) from error
    return concurso


def modificar_concurso(autor, concurso: Concurso, fecha_sorteo: date, modalidades) -> Concurso:
    """P-05 (AC-2.14): agregar modalidades siempre; quitar solo sin información cargada;
    cambiar la fecha solo mientras ninguna extracción esté publicada."""
    elegidas = _validar_modalidades(modalidades)
    with transaction.atomic():
        concurso = Concurso.objects.select_for_update().get(pk=concurso.pk)
        anteriores = _modalidades_actuales(concurso)
        valor_anterior = _valor_concurso(concurso, anteriores)
        nuevas = [m.value for m in elegidas]
        errores = []
        quitar = [mc for mc in concurso.modalidades.all() if mc.modalidad not in nuevas]
        for mc in quitar:
            if mc.versiones_numeros.exists() or mc.versiones_premios.exists():
                errores.append(
                    f"No se puede quitar {mc.modalidad_enum.nombre} porque tiene información "
                    "cargada."
                )
        if fecha_sorteo != concurso.fecha_sorteo and not consultas.admite_jugadas(concurso):
            errores.append(
                "No se puede cambiar la fecha del sorteo porque ya tiene números publicados."
            )
        if errores:
            raise ErrorResultados(errores)
        if fecha_sorteo == concurso.fecha_sorteo and nuevas == anteriores:
            return concurso
        for mc in quitar:
            mc.delete()
        for valor in nuevas:
            if valor not in anteriores:
                ModalidadConcurso.objects.create(concurso=concurso, modalidad=valor)
        concurso.fecha_sorteo = fecha_sorteo
        concurso.save(update_fields=["fecha_sorteo"])
        _registrar(
            autor,
            concurso,
            Accion.MODIFICAR_CONCURSO,
            Bloque.CONCURSO,
            valor_anterior=valor_anterior,
            valor_nuevo=_valor_concurso(concurso, nuevas),
        )
    return concurso


# --- Borradores ------------------------------------------------------------------------


def _version_para_editar(mc: ModalidadConcurso, bloque: str, autor):
    modelo = _modelo(bloque)
    trabajo = modelo.objects.filter(modalidad_concurso=mc, estado__in=ESTADOS_EN_TRABAJO).first()
    if trabajo is not None:
        return trabajo, False
    if modelo.objects.filter(modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA).exists():
        raise ErrorResultados(MENSAJES["admin.bloque_publicado"])
    return modelo(modalidad_concurso=mc, estado=EstadoVersion.BORRADOR, creada_por=autor), True


def _validar_correccion(version, motivo_correccion: str, descripcion: str, fecha) -> None:
    if not version.es_correccion:
        return
    errores = []
    if not (motivo_correccion or "").strip():
        errores.append("Falta el motivo de la corrección.")
    if not (descripcion or "").strip() or fecha is None:
        errores.append("Falta la fuente de la corrección (descripción y fecha de consulta).")
    if errores:
        raise ErrorResultados(errores)


def guardar_borrador_numeros(
    autor,
    mc: ModalidadConcurso,
    numeros,
    fuente_descripcion: str = "",
    fuente_fecha_consulta: date | None = None,
    motivo_correccion: str = "",
) -> VersionNumeros:
    if not mc.modalidad_enum.tiene_extraccion_propia:
        raise ErrorResultados("POZO EXTRA no tiene números propios.")
    resultado = validar_extraccion(list(numeros))
    if isinstance(resultado, list):
        mensajes = []
        for error in resultado:
            texto = mensaje_error_extraccion(error)
            if texto not in mensajes:
                mensajes.append(texto)
        raise ErrorResultados(mensajes)
    with transaction.atomic():
        mc = _bloquear_mc(mc)
        version, _nueva = _version_para_editar(mc, NUMEROS, autor)
        _validar_correccion(version, motivo_correccion, fuente_descripcion, fuente_fecha_consulta)
        version.asignar_numeros(resultado)
        version.fuente_descripcion = (fuente_descripcion or "").strip()
        version.fuente_fecha_consulta = fuente_fecha_consulta
        if version.es_correccion:
            version.motivo_correccion = motivo_correccion.strip()
        version.actualizada_por = autor
        version.actualizada_en = timezone.now()
        version.save()
        _registrar(
            autor,
            mc.concurso,
            Accion.GUARDAR_BORRADOR,
            Bloque.NUMEROS,
            mc.modalidad_enum,
            valor_nuevo=version.valor_json(),
            motivo=version.motivo_correccion,
            fuente=_texto_fuente(version.fuente_descripcion, version.fuente_fecha_consulta),
        )
    return version


def _categorias_dominio(datos: Mapping[str, Mapping], modalidad: Modalidad):
    return [
        CategoriaPublicada(
            codigo=codigo,
            ganadores=(datos.get(codigo) or {}).get("ganadores"),
            importe_categoria=(datos.get(codigo) or {}).get("importe_categoria"),
            importe_individual=(datos.get(codigo) or {}).get("importe_individual"),
            pozo_vacante_acumulado=(datos.get(codigo) or {}).get("pozo_vacante_acumulado"),
        )
        for codigo in modalidad.categorias
    ]


#: Errores que no se pueden guardar ni siquiera como borrador (la base los rechaza).
_NO_GUARDABLES = {
    "GANADORES_NEGATIVO",
    "IMPORTE_NEGATIVO",
    "SIN_GANADORES_CON_CATEGORIA",
    "SIN_GANADORES_NO_APLICA",
}


def guardar_borrador_premios(
    autor,
    mc: ModalidadConcurso,
    datos_por_categoria: Mapping[str, Mapping],
    aciertos_categoria_ganadora: int | None = None,
    sin_ganadores: bool = False,
    fuente_descripcion: str = "",
    fuente_fecha_consulta: date | None = None,
    motivo_correccion: str = "",
) -> VersionPremios:
    """Una fila por categoría predefinida; ``None`` = "no disponible" (AC-2.13)."""
    modalidad = mc.modalidad_enum
    categorias = _categorias_dominio(datos_por_categoria, modalidad)
    bloqueantes, _ = revisar_premios(
        modalidad, categorias, aciertos_categoria_ganadora, sin_ganadores, None
    )
    no_guardables = [b.texto for b in bloqueantes if b.codigo in _NO_GUARDABLES]
    if no_guardables:
        raise ErrorResultados(no_guardables)
    with transaction.atomic():
        mc = _bloquear_mc(mc)
        version, _nueva = _version_para_editar(mc, PREMIOS, autor)
        _validar_correccion(version, motivo_correccion, fuente_descripcion, fuente_fecha_consulta)
        version.aciertos_categoria_ganadora = aciertos_categoria_ganadora
        version.sin_ganadores = bool(sin_ganadores)
        version.fuente_descripcion = (fuente_descripcion or "").strip()
        version.fuente_fecha_consulta = fuente_fecha_consulta
        if version.es_correccion:
            version.motivo_correccion = motivo_correccion.strip()
        version.actualizada_por = autor
        version.actualizada_en = timezone.now()
        version.save()
        for cat in categorias:
            PremioCategoria.objects.update_or_create(
                version_premios=version,
                categoria=cat.codigo,
                defaults={campo: getattr(cat, campo) for campo in CAMPOS_PREMIO},
            )
        _registrar(
            autor,
            mc.concurso,
            Accion.GUARDAR_BORRADOR,
            Bloque.PREMIOS,
            modalidad,
            valor_nuevo=version.valor_json(),
            motivo=version.motivo_correccion,
            fuente=_texto_fuente(version.fuente_descripcion, version.fuente_fecha_consulta),
        )
    return version


# --- Observación y publicación ---------------------------------------------------------


def _recargar(version):
    return type(version).objects.select_for_update().get(pk=version.pk)


def observar(autor, version, motivo: str):
    if not (motivo or "").strip():
        raise ErrorResultados("Falta el motivo de la observación.")
    with transaction.atomic():
        mc = _bloquear_mc(version.modalidad_concurso)
        version = _recargar(version)
        if version.estado != EstadoVersion.BORRADOR:
            raise ErrorResultados("Solo se puede observar información en Borrador.")
        version.estado = EstadoVersion.OBSERVADO
        version.motivo_observacion = motivo.strip()
        version.save(update_fields=["estado", "motivo_observacion"])
        _registrar(
            autor,
            mc.concurso,
            Accion.OBSERVAR,
            _bloque_registro(_bloque_de(version)),
            mc.modalidad_enum,
            motivo=version.motivo_observacion,
        )
    return version


def resolver_observacion(autor, version):
    with transaction.atomic():
        mc = _bloquear_mc(version.modalidad_concurso)
        version = _recargar(version)
        if version.estado != EstadoVersion.OBSERVADO:
            raise ErrorResultados("La información no está Observada.")
        version.estado = EstadoVersion.BORRADOR
        version.save(update_fields=["estado"])
        _registrar(
            autor,
            mc.concurso,
            Accion.RESOLVER_OBSERVACION,
            _bloque_registro(_bloque_de(version)),
            mc.modalidad_enum,
            motivo=version.motivo_observacion,
        )
    return version


def _datos_perdidos(version, contexto: consultas.ContextoRevision) -> list[Observacion]:
    """[004] RN-11, AC-2.4, R-11: una versión cargada desde un archivo que deja "no disponible" un
    dato que la publicada vigente tiene exige confirmar "Se pierde un dato publicado: <dato>" (con
    el control de advertencias de [001] RN-17). Las versiones sin origen no cambian."""
    from dominio.carga.rotulos import rotulo_dato

    vigente = contexto.vigente
    if not contexto.tiene_origen or vigente is None:
        return []
    nuevos = consultas.valores_de_version(version)
    publicados = consultas.valores_de_version(vigente)
    bloque = _bloque_de(version)
    return [
        Observacion("PERDIDA_DATO", mensaje("carga.perdida_dato", dato=rotulo_dato(clave)))
        for clave in consultas.claves_bloque(version.modalidad_concurso.modalidad_enum, bloque)
        if nuevos.get(clave) is None and publicados.get(clave) is not None
    ]


def revisar_para_publicar(
    version, hoy: date | None = None, contexto: consultas.ContextoRevision | None = None
) -> tuple[list, list]:
    """RN-17 (a) a (c) y RN-22: lo que impide publicar y lo que exige confirmación.

    [004] R-23: el ``contexto`` (otras modalidades, origen y publicada vigente) se arma en bloque
    para el listado y el lote (``evaluar_versiones``) o, si falta, para esta sola versión. Los
    controles son siempre los de ``dominio.consistencia``: el listado, el lote y la publicación
    individual nunca discrepan (SC-013)."""
    hoy = hoy or timezone.localdate()
    if contexto is None:
        contexto = consultas.contexto_revision(version)
    mc = version.modalidad_concurso
    fuente = (version.fuente_descripcion, version.fuente_fecha_consulta)
    if isinstance(version, VersionNumeros):
        bloqueantes, advertencias = revisar_numeros(
            sorted(version.numeros),
            contexto.otras_numeros,
            mc.concurso.fecha_sorteo,
            hoy,
            fuente,
        )
    else:
        categorias = [
            CategoriaPublicada(
                codigo=c.categoria,
                ganadores=c.ganadores,
                importe_categoria=c.importe_categoria,
                importe_individual=c.importe_individual,
                pozo_vacante_acumulado=c.pozo_vacante_acumulado,
            )
            for c in version.categorias.all()
        ]
        bloqueantes, advertencias = revisar_premios(
            mc.modalidad_enum,
            categorias,
            version.aciertos_categoria_ganadora,
            version.sin_ganadores,
            fuente,
        )
    advertencias = [*advertencias, *_datos_perdidos(version, contexto)]
    if version.estado == EstadoVersion.OBSERVADO:
        bloqueantes = [
            Observacion(
                "OBSERVADO",
                "La información está Observada: resolvé la observación antes de publicar.",
            ),
            *bloqueantes,
        ]
    elif version.estado != EstadoVersion.BORRADOR:
        bloqueantes = [
            Observacion("NO_BORRADOR", "Solo se puede publicar información en Borrador."),
            *bloqueantes,
        ]
    return bloqueantes, advertencias


clave_version = consultas.clave_version


def evaluar_versiones(versiones, hoy: date | None = None) -> dict:
    """[004] R-23: ``clave_version → EvaluacionBloque`` de muchas versiones pendientes con el
    contexto precargado en bloque (listado, columna "Revisión" y lote), con los mismos controles
    que la publicación individual."""
    from dominio.revision_sorteo import evaluar_bloque

    versiones = list(versiones)
    hoy = hoy or timezone.localdate()
    contextos = consultas.contextos_revision(versiones)
    evaluaciones = {}
    for version in versiones:
        clave = clave_version(version)
        contexto = contextos[clave]
        bloqueantes, advertencias = revisar_para_publicar(version, hoy, contexto)
        evaluaciones[clave] = evaluar_bloque(
            version.estado, bloqueantes, advertencias, contexto.sin_corroborar
        )
    return evaluaciones


def revision_de_sorteos(concurso_ids, hoy: date | None = None) -> dict:
    """[004] RN-22, R-22: ``concurso_id → RevisionSorteo`` evaluando solo las versiones pendientes
    (los sorteos sin pendientes son "Sin pendientes" sin evaluarlos)."""
    from collections import defaultdict

    from dominio.revision_sorteo import SIN_PENDIENTES, situacion

    concurso_ids = list(concurso_ids)
    versiones = consultas.versiones_pendientes(concurso_ids)
    evaluaciones = evaluar_versiones(versiones, hoy)
    por_sorteo = defaultdict(list)
    for version in versiones:
        por_sorteo[version.modalidad_concurso.concurso_id].append(
            evaluaciones[clave_version(version)]
        )
    return {
        cid: situacion(por_sorteo[cid]) if cid in por_sorteo else SIN_PENDIENTES
        for cid in concurso_ids
    }


def publicar(
    autor,
    version,
    advertencias_confirmadas: bool,
    cotejo_confirmado: bool,
    hoy: date | None = None,
    origen_lote=None,
):
    """RN-17 (a) a (e). Si es una corrección, la publicada anterior pasa a ``REEMPLAZADA``,
    la marca de revisión se quita y se registra ``PUBLICAR_CORRECCION`` (RN-23, P-01).

    [004] RN-23 e, AC-8.11: ``origen_lote`` (la publicación de los sorteos filtrados) agrega
    ``{"publicacion_lote": id}`` al origen del registro; las reglas no cambian."""
    bloque = _bloque_de(version)
    with transaction.atomic():
        mc = _bloquear_mc(version.modalidad_concurso)
        version = _recargar(version)
        bloqueantes, advertencias = revisar_para_publicar(version, hoy)
        if bloqueantes:
            raise ErrorResultados([b.texto for b in bloqueantes])
        if advertencias and not advertencias_confirmadas:
            raise ErrorResultados(MENSAJES["admin.confirmar_advertencias"])  # [005] § 9
        if not cotejo_confirmado:
            raise ErrorResultados(COTEJO_FALTANTE)
        ahora = timezone.now()
        modelo = _modelo(bloque)
        anterior = modelo.objects.filter(
            modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA
        ).first()
        valor_anterior = anterior.valor_json() if anterior else None
        if anterior is not None:
            if not version.es_correccion:
                raise ErrorResultados("El bloque ya tiene una versión publicada.")
            anterior.estado = EstadoVersion.REEMPLAZADA
            anterior.reemplazada_en = ahora
            anterior.save(update_fields=["estado", "reemplazada_en"])
        version.estado = EstadoVersion.PUBLICADA
        version.publicada_por = autor
        version.publicada_en = ahora
        version.save(update_fields=["estado", "publicada_por", "publicada_en"])
        if version.es_correccion:
            setattr(mc, f"{bloque}_en_revision", False)
            setattr(mc, f"{bloque}_motivo_revision", "")
            mc.save(update_fields=[f"{bloque}_en_revision", f"{bloque}_motivo_revision"])
        # [004] R-09, AC-5.2: desde qué archivo viene la versión que sustituye a la anterior.
        campo = "version_numeros" if bloque == NUMEROS else "version_premios"
        cargada = OrigenVersion.objects.select_related("archivo").filter(**{campo: version}).first()
        _registrar(
            autor,
            mc.concurso,
            Accion.PUBLICAR_CORRECCION if version.es_correccion else Accion.PUBLICAR,
            _bloque_registro(bloque),
            mc.modalidad_enum,
            valor_anterior=valor_anterior,
            valor_nuevo=version.valor_json(),
            motivo=version.motivo_correccion if version.es_correccion else "",
            fuente=_texto_fuente(version.fuente_descripcion, version.fuente_fecha_consulta),
            origen=_origen_publicacion(cargada, origen_lote),
        )
    return version


def _origen_publicacion(cargada, origen_lote) -> dict | None:
    origen = origen_de_archivo(cargada.archivo) if cargada else {}
    if origen_lote is not None:
        origen["publicacion_lote"] = origen_lote.pk
    return origen or None


# --- Revisión y corrección (US7) -------------------------------------------------------


def marcar_revision(autor, mc: ModalidadConcurso, bloque: str, motivo: str) -> ModalidadConcurso:
    """RN-16 y AC-7.1: solo sobre un bloque con versión publicada, con motivo."""
    if not (motivo or "").strip():
        raise ErrorResultados("Falta el motivo de la revisión.")
    with transaction.atomic():
        mc = _bloquear_mc(mc)
        vigente = (
            _modelo(bloque)
            .objects.filter(modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA)
            .first()
        )
        if vigente is None:
            raise ErrorResultados("Solo se puede marcar en revisión un bloque publicado.")
        if getattr(mc, f"{bloque}_en_revision"):
            raise ErrorResultados("El bloque ya está en revisión.")
        setattr(mc, f"{bloque}_en_revision", True)
        setattr(mc, f"{bloque}_motivo_revision", motivo.strip())
        mc.save(update_fields=[f"{bloque}_en_revision", f"{bloque}_motivo_revision"])
        _registrar(
            autor,
            mc.concurso,
            Accion.MARCAR_REVISION,
            _bloque_registro(bloque),
            mc.modalidad_enum,
            motivo=motivo.strip(),
            fuente=_texto_fuente(vigente.fuente_descripcion, vigente.fuente_fecha_consulta),
        )
    return mc


def quitar_revision(autor, mc: ModalidadConcurso, bloque: str, motivo: str) -> ModalidadConcurso:
    """P-01 (b): quita la marca con un motivo, sin cambiar valores."""
    if not (motivo or "").strip():
        raise ErrorResultados("Falta el motivo para quitar la revisión.")
    with transaction.atomic():
        mc = _bloquear_mc(mc)
        if not getattr(mc, f"{bloque}_en_revision"):
            raise ErrorResultados("El bloque no está en revisión.")
        setattr(mc, f"{bloque}_en_revision", False)
        setattr(mc, f"{bloque}_motivo_revision", "")
        mc.save(update_fields=[f"{bloque}_en_revision", f"{bloque}_motivo_revision"])
        _registrar(
            autor,
            mc.concurso,
            Accion.QUITAR_REVISION,
            _bloque_registro(bloque),
            mc.modalidad_enum,
            motivo=motivo.strip(),
        )
    return mc


def iniciar_correccion(
    autor,
    mc: ModalidadConcurso,
    bloque: str,
    motivo: str,
    fuente_descripcion: str,
    fuente_fecha_consulta: date | None,
):
    """RN-23 y AC-7.2: crea una versión en trabajo con los valores de la publicada."""
    errores = []
    if not (motivo or "").strip():
        errores.append("Falta el motivo de la corrección.")
    if not (fuente_descripcion or "").strip() or fuente_fecha_consulta is None:
        errores.append("Falta la fuente de la corrección (descripción y fecha de consulta).")
    if errores:
        raise ErrorResultados(errores)
    modelo = _modelo(bloque)
    with transaction.atomic():
        mc = _bloquear_mc(mc)
        vigente = modelo.objects.filter(
            modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA
        ).first()
        if vigente is None:
            raise ErrorResultados("Solo se puede corregir un bloque publicado.")
        if modelo.objects.filter(modalidad_concurso=mc, estado__in=ESTADOS_EN_TRABAJO).exists():
            raise ErrorResultados("Ya hay una corrección en preparación para este bloque.")
        ahora = timezone.now()
        nueva = modelo(
            modalidad_concurso=mc,
            estado=EstadoVersion.BORRADOR,
            es_correccion=True,
            motivo_correccion=motivo.strip(),
            fuente_descripcion=fuente_descripcion.strip(),
            fuente_fecha_consulta=fuente_fecha_consulta,
            creada_por=autor,
            creada_en=ahora,
            actualizada_por=autor,
            actualizada_en=ahora,
        )
        if bloque == NUMEROS:
            nueva.asignar_numeros(vigente.numeros)
        else:
            nueva.aciertos_categoria_ganadora = vigente.aciertos_categoria_ganadora
            nueva.sin_ganadores = vigente.sin_ganadores
        nueva.save()
        if bloque == PREMIOS:
            for cat in vigente.categorias.all():
                PremioCategoria.objects.create(
                    version_premios=nueva,
                    categoria=cat.categoria,
                    **{campo: getattr(cat, campo) for campo in CAMPOS_PREMIO},
                )
        _registrar(
            autor,
            mc.concurso,
            Accion.INICIAR_CORRECCION,
            _bloque_registro(bloque),
            mc.modalidad_enum,
            valor_anterior=vigente.valor_json(),
            motivo=motivo.strip(),
            fuente=_texto_fuente(nueva.fuente_descripcion, nueva.fuente_fecha_consulta),
        )
    return nueva


# --- [004] Carga desde un archivo CSV (R-09, R-10, RN-11, RN-12) ---------------------------
#
# Las únicas escrituras de la carga sobre resultados: aplican las mismas transiciones de versión
# de [001] y nunca publican. ``cargas`` decide con ``dominio.carga.planificacion`` y llama aquí.


def origen_de_archivo(archivo) -> dict:
    """``RegistroCambio.origen`` de una carga ([004] R-09)."""
    return {
        "carga": archivo.carga_id,
        "archivo": archivo.nombre,
        "version_contrato": archivo.version_contrato,
    }


def crear_concurso_desde_archivo(autor, numero: int, fecha_sorteo: date, modalidades, origen):
    """[004] R-09, RN-01, RN-02: como ``crear_concurso`` (incluida [001] RN-13), con el origen del
    archivo en el registro de cambios. ``IntegrityError`` → ``ConcursoDuplicado`` (otra operación
    lo creó en el medio, R-08)."""
    elegidas = _validar_modalidades(modalidades)
    if Concurso.objects.filter(numero=numero).exists():
        raise ConcursoDuplicado(numero)
    try:
        with transaction.atomic():
            concurso = Concurso.objects.create(
                numero=numero, fecha_sorteo=fecha_sorteo, creado_por=autor
            )
            for modalidad in elegidas:
                ModalidadConcurso.objects.create(concurso=concurso, modalidad=modalidad.value)
            _registrar(
                autor,
                concurso,
                Accion.CREAR_CONCURSO,
                Bloque.CONCURSO,
                valor_nuevo=_valor_concurso(concurso, [m.value for m in elegidas]),
                origen=origen,
            )
    except IntegrityError as error:
        raise ConcursoDuplicado(numero) from error
    return concurso


def _asignar_valores(version, bloque: str, valores: Mapping) -> None:
    if bloque == NUMEROS:
        version.asignar_numeros(valores["numeros"])
        return
    version.aciertos_categoria_ganadora = valores.get("aciertos_categoria_ganadora")
    version.sin_ganadores = bool(valores.get("sin_ganadores"))


def _guardar_categorias(version, modalidad: Modalidad, valores: Mapping) -> None:
    for codigo in modalidad.categorias:
        PremioCategoria.objects.update_or_create(
            version_premios=version,
            categoria=codigo,
            defaults={campo: valores.get(f"{codigo}.{campo}") for campo in CAMPOS_PREMIO},
        )


def cargar_bloque_desde_archivo(autor, mc: ModalidadConcurso, bloque: str, plan, archivo, sorteo):
    """[004] R-09, RN-11, RN-12: aplica un ``PlanBloque`` de ``dominio.carga`` sobre el bloque.

    Con el bloque bloqueado (``_bloquear_mc``): si hay una versión en trabajo, se reemplazan sus
    valores (RN-11 b); si solo hay una publicada, se crea una corrección con el motivo "Carga desde
    el archivo <nombre>" (RN-11 c, [001] RN-23); si no hay ninguna, se crea en Borrador. Queda en
    Borrador u Observado (nunca se publica), con la fuente del plan (RN-09) y su ``OrigenVersion``
    (RN-10, R-10). ``sorteo`` son los metadatos del sorteo en el archivo. Un plan "Sin cambios" no
    escribe nada (RN-16). Devuelve la versión escrita o ``None``.
    """
    if not plan.escribe:
        return None
    modelo = _modelo(bloque)
    modalidad = mc.modalidad_enum
    with transaction.atomic():
        mc = _bloquear_mc(mc)
        trabajo = modelo.objects.filter(
            modalidad_concurso=mc, estado__in=ESTADOS_EN_TRABAJO
        ).first()
        vigente = modelo.objects.filter(
            modalidad_concurso=mc, estado=EstadoVersion.PUBLICADA
        ).first()
        anterior = trabajo or vigente
        valor_anterior = anterior.valor_json() if anterior is not None else None
        ahora = timezone.now()
        if trabajo is not None:
            version = trabajo
        else:
            version = modelo(modalidad_concurso=mc, creada_por=autor, creada_en=ahora)
            if vigente is not None:
                version.es_correccion = True
                version.motivo_correccion = mensaje(
                    "carga.motivo_correccion", nombre=archivo.nombre
                )
        _asignar_valores(version, bloque, plan.valores)
        version.estado = plan.estado.value
        version.motivo_observacion = plan.motivo_observacion
        if plan.fuente is not None:
            version.fuente_descripcion = plan.fuente[0][:300]
            version.fuente_fecha_consulta = plan.fuente[1]
        version.actualizada_por = autor
        version.actualizada_en = ahora
        version.save()
        if bloque == PREMIOS:
            _guardar_categorias(version, modalidad, plan.valores)
        campo = "version_numeros" if bloque == NUMEROS else "version_premios"
        OrigenVersion.objects.update_or_create(
            **{campo: version},
            defaults={
                "archivo": archivo,
                "cargado_por": autor,
                "cargado_en": ahora,
                "sorteo": sorteo,
                "datos": plan.metadatos,
            },
        )
        _registrar(
            autor,
            mc.concurso,
            Accion.CARGAR_DESDE_ARCHIVO,
            _bloque_registro(bloque),
            modalidad,
            valor_anterior=valor_anterior,
            valor_nuevo=version.valor_json(),
            motivo=version.motivo_correccion if version.es_correccion else "",
            fuente=_texto_fuente(version.fuente_descripcion, version.fuente_fecha_consulta),
            origen=origen_de_archivo(archivo),
        )
    return version


# --- [004] Publicación en lote para el trabajador (P-05, R-24) ------------------------------
#
# ``cargas`` solo usa ``resultados.servicios`` (prueba estructural de [004] R-20): el trabajador
# ``procesar_cargas`` publica los lotes por estas dos funciones, que delegan en
# ``resultados.lotes``.


def descartar_lotes_vencidos() -> int:
    from resultados import lotes

    return lotes.descartar_lotes_vencidos()


def vuelta_de_lotes() -> tuple[bool, dict | None]:
    """Hasta 200 bloques del lote ``EN_CURSO`` más antiguo. Devuelve si había un lote y, si
    terminó en esta vuelta, ``{id, publicados, fuera}`` para informarlo."""
    from resultados import lotes

    lote = lotes.siguiente_lote()
    if lote is None:
        return False, None
    lotes.procesar_bloques_lote(lote)
    lote.refresh_from_db()
    if lote.estado != lote.Estado.TERMINADA:
        return True, None
    return True, {"id": lote.pk, **lotes.resultado_lote(lote)}


def descartar_eliminaciones_vencidas() -> int:
    """[004] HU-10: las eliminaciones en lote ``PREPARADA`` vencidas (60 minutos)."""
    from resultados import eliminaciones

    return eliminaciones.descartar_vencidas()


def vuelta_de_eliminaciones() -> tuple[bool, dict | None]:
    """[004] HU-10, RN-27: hasta 50 sorteos de la eliminación en lote ``EN_CURSO`` más antigua.
    Devuelve si había una y, si terminó en esta vuelta, ``{id, eliminados, fuera}``."""
    from resultados import eliminaciones

    return eliminaciones.vuelta()


# --- [004] HU-09: eliminar un sorteo completo (RN-24 a RN-26, R-25) -------------------------
#
# Única vía de borrado de un sorteo, de su registro de cambios y de sus jugadas (pruebas
# estructurales). No deja registro ni copia (RN-25; excepciones de la Constitución v1.3.0 en los
# Principios III, IV y IX). Las cargas y sus archivos se conservan (RN-24).


class ResumenEliminacion:
    """Solo para el aviso ``eliminar.hecho``; no se guarda."""

    def __init__(self, numero: int, jugadas: int, publicado: bool):
        self.numero = numero
        self.jugadas = jugadas
        self.publicado = publicado


def _publicado_o_en_revision(concurso) -> bool:
    return (
        VersionNumeros.objects.filter(
            modalidad_concurso__concurso=concurso, estado=EstadoVersion.PUBLICADA
        ).exists()
        or VersionPremios.objects.filter(
            modalidad_concurso__concurso=concurso, estado=EstadoVersion.PUBLICADA
        ).exists()
    )


def sorteo_en_uso(concurso) -> bool:
    """AC-9.7: forma parte de una carga en curso (archivo pendiente) o de un lote en curso."""
    from cargas.consultas import numeros_en_cargas_en_curso
    from resultados.models import BloqueLote, PublicacionLote

    if concurso.numero in numeros_en_cargas_en_curso():
        return True
    return BloqueLote.objects.filter(
        concurso=concurso,
        lote__estado=PublicacionLote.Estado.EN_CURSO,
        resultado=BloqueLote.Resultado.PENDIENTE,
    ).exists()


def datos_eliminacion(concurso) -> dict:
    """[004] AC-9.2, AC-9.3: lo que informa la confirmación (cantidades, nunca cuentas)."""
    from jugadas.models import Jugada

    publicado = _publicado_o_en_revision(concurso)
    jugadas = Jugada.objects.filter(concurso=concurso).count()
    versiones = (
        VersionNumeros.objects.filter(modalidad_concurso__concurso=concurso).count()
        + VersionPremios.objects.filter(modalidad_concurso__concurso=concurso).count()
    )
    return {
        "publicado": publicado,
        "jugadas": jugadas,
        "versiones": versiones,
        "requiere_numero": publicado or jugadas > 0,
        "en_uso": sorteo_en_uso(concurso),
    }


def eliminar_concurso(autor, concurso, numero_confirmado):
    """[004] FR-039, FR-040, RN-24, RN-25, R-25: elimina el sorteo con todo lo que depende de él
    en **una** transacción, o nada. Errores como valores (``ErrorResultados`` devuelto, no
    lanzado): ``eliminar.no_existe``, ``eliminar.en_uso``, ``eliminar.numero_no_coincide``."""
    from jugadas.servicios import eliminar_jugadas_de_concurso
    from resultados.models import BloqueLote

    with transaction.atomic():
        concurso = Concurso.objects.select_for_update().filter(pk=concurso.pk).first()
        if concurso is None:
            return ErrorResultados(MENSAJES["eliminar.no_existe"])
        list(ModalidadConcurso.objects.select_for_update().filter(concurso=concurso))
        if sorteo_en_uso(concurso):
            return ErrorResultados(MENSAJES["eliminar.en_uso"])
        datos = datos_eliminacion(concurso)
        if datos["requiere_numero"]:
            try:
                coincide = int(str(numero_confirmado).strip()) == concurso.numero
            except (TypeError, ValueError):
                coincide = False
            if not coincide:
                return ErrorResultados(MENSAJES["eliminar.numero_no_coincide"])
        jugadas = eliminar_jugadas_de_concurso(concurso)
        BloqueLote.objects.filter(concurso=concurso).delete()
        OrigenVersion.objects.filter(
            version_numeros__modalidad_concurso__concurso=concurso
        ).delete()
        OrigenVersion.objects.filter(
            version_premios__modalidad_concurso__concurso=concurso
        ).delete()
        VersionNumeros.objects.filter(modalidad_concurso__concurso=concurso).delete()
        VersionPremios.objects.filter(modalidad_concurso__concurso=concurso).delete()
        RegistroCambio.objects.eliminar_de_concurso(concurso)
        ModalidadConcurso.objects.filter(concurso=concurso).delete()
        numero = concurso.numero
        concurso.delete()
    return ResumenEliminacion(numero, jugadas, datos["publicado"])
