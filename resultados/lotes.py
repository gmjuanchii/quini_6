"""[004] HU-08, RN-23, R-24: publicación de los sorteos filtrados.

Mismo patrón que la carga de archivos: **preparar** (instantánea de cada bloque pendiente, sin
escribir en las tablas de [001]) → **confirmar** (cotejo una vez y "Confirmo las advertencias
listadas") → el trabajador ``procesar_cargas`` publica bloque por bloque, cada uno en su
transacción, con ``servicios.publicar`` y [001] RN-17 completo (P-05). Nunca se publica una versión
que no se vio en la confirmación (RN-23 d). Errores como valores (``ErrorLote``).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date

from django.db import transaction
from django.utils import timezone

from dominio.mensajes import MENSAJES, mensaje
from dominio.revision_sorteo import SituacionRevision
from dominio.tipos import ORDEN_MODALIDADES
from resultados import consultas, servicios
from resultados.models import (
    Bloque,
    BloqueLote,
    EstadoVersion,
    PublicacionLote,
    VersionNumeros,
)

#: [004] R-24, P-05: bloques por vuelta del trabajador (alterna con los archivos de las cargas).
BLOQUES_POR_VUELTA = 200


@dataclass(frozen=True)
class ErrorLote:
    """``clave``: del catálogo; ``campo``: el del formulario, si corresponde."""

    clave: str
    texto: str
    campo: str = ""


def hash_sesion(clave_sesion: str | None) -> str:
    return hashlib.sha256((clave_sesion or "").encode("utf-8")).hexdigest()


def _motivo(codigo: str, texto: str) -> dict:
    return {"codigo": codigo, "texto": texto}


def _clasificar(version, evaluacion) -> tuple[str, list[dict], list[dict]]:
    """RN-23 a y b: clase del bloque, motivos por los que queda fuera y advertencias a mostrar."""
    situacion = evaluacion.situacion
    if situacion is SituacionRevision.CON_ERRORES:
        if version.estado == EstadoVersion.OBSERVADO:
            motivos = [
                _motivo(
                    "OBSERVADO",
                    mensaje("lote.fuera_observado", motivo=version.motivo_observacion),
                )
            ]
        else:
            motivos = [
                _motivo(b.codigo, mensaje("lote.fuera_bloqueante", texto=b.texto))
                for b in evaluacion.bloqueantes
            ]
        return BloqueLote.Clase.FUERA, motivos, []
    if situacion is SituacionRevision.PUBLICACION_INDIVIDUAL:
        return BloqueLote.Clase.FUERA, [_motivo("PERDIDA_DATO", MENSAJES["lote.fuera_perdida"])], []
    if situacion is SituacionRevision.CON_ADVERTENCIAS:
        advertencias = [_motivo(a.codigo, a.texto) for a in evaluacion.advertencias_a_confirmar]
        if evaluacion.sin_corroborar:
            advertencias.append(_motivo("SIN_CORROBORAR", MENSAJES["carga.marca_sin_corroborar"]))
        return BloqueLote.Clase.CON_ADVERTENCIAS, [], advertencias
    return BloqueLote.Clase.PUBLICAR, [], []


def preparar_lote(autor, clave_sesion: str | None, filtros, hoy: date | None = None):
    """[004] FR-034, FR-035, RN-23: crea el lote ``PREPARADA`` con un ``BloqueLote`` por cada
    bloque pendiente de **todos** los sorteos que cumplen los filtros (no solo la página visible).
    No escribe en las tablas de [001]."""
    ids, _, _ = consultas.ids_filtrados(filtros, hoy)
    posicion = {cid: i for i, cid in enumerate(ids)}
    orden_modalidad = {m.value: i for i, m in enumerate(ORDEN_MODALIDADES)}
    versiones = sorted(
        consultas.versiones_pendientes(ids),
        key=lambda v: (
            posicion[v.modalidad_concurso.concurso_id],
            orden_modalidad[v.modalidad_concurso.modalidad],
            0 if isinstance(v, VersionNumeros) else 1,
        ),
    )
    evaluaciones = servicios.evaluar_versiones(versiones, hoy)
    ahora = timezone.now()
    with transaction.atomic():
        lote = PublicacionLote.objects.create(
            creada_por=autor,
            creada_en=ahora,
            sesion=hash_sesion(clave_sesion),
            filtros=filtros.a_parametros(),
        )
        bloques = []
        for orden, version in enumerate(versiones):
            clase, motivos, advertencias = _clasificar(
                version, evaluaciones[servicios.clave_version(version)]
            )
            mc = version.modalidad_concurso
            es_numeros = isinstance(version, VersionNumeros)
            fuera = clase == BloqueLote.Clase.FUERA
            bloques.append(
                BloqueLote(
                    lote=lote,
                    concurso_id=mc.concurso_id,
                    modalidad=mc.modalidad,
                    bloque=Bloque.NUMEROS if es_numeros else Bloque.PREMIOS,
                    version_numeros=version if es_numeros else None,
                    version_premios=None if es_numeros else version,
                    estado_visto=version.estado,
                    actualizada_en_vista=version.actualizada_en,
                    clase=clase,
                    motivos=motivos,
                    advertencias=advertencias,
                    es_correccion=version.es_correccion,
                    resultado=BloqueLote.Resultado.FUERA
                    if fuera
                    else BloqueLote.Resultado.PENDIENTE,
                    motivo_resultado=motivos[0]["texto"] if fuera and motivos else "",
                    procesado_en=ahora if fuera else None,
                    orden=orden,
                )
            )
        BloqueLote.objects.bulk_create(bloques)
    return lote


def descartar_lotes_vencidos(ahora=None) -> int:
    """R-24: un lote ``PREPARADA`` vence a los 60 minutos y se elimina con sus bloques."""
    ahora = ahora or timezone.now()
    vencidos = PublicacionLote.objects.filter(
        estado=PublicacionLote.Estado.PREPARADA, vence_en__lte=ahora
    )
    cantidad = vencidos.count()
    if cantidad:
        vencidos.delete()
    return cantidad


def lote_de_sesion(lote_id: int, clave_sesion: str | None, ahora=None):
    """El lote, o ``None`` si no existe, venció o (mientras está ``PREPARADA``) es de otra sesión
    (``404 lote.vencido``). Un lote confirmado lo ve cualquier administrador (AC-8.10)."""
    ahora = ahora or timezone.now()
    lote = PublicacionLote.objects.select_related("creada_por").filter(pk=lote_id).first()
    if lote is None:
        return None
    if lote.estado == PublicacionLote.Estado.PREPARADA:
        if lote.vence_en <= ahora or lote.sesion != hash_sesion(clave_sesion):
            return None
    return lote


def publicables(lote, advertencias: bool) -> int:
    """Bloques que se publicarían con o sin "Confirmo las advertencias listadas" (AC-8.3)."""
    clases = [BloqueLote.Clase.PUBLICAR]
    if advertencias:
        clases.append(BloqueLote.Clase.CON_ADVERTENCIAS)
    return lote.bloques.filter(clase__in=clases, resultado=BloqueLote.Resultado.PENDIENTE).count()


def confirmar_lote(usuario, lote, cotejo: bool, advertencias: bool, ahora=None):
    """[004] AC-8.3, AC-8.4, AC-8.9, RN-23 b, c y f: ``PREPARADA → EN_CURSO``. Idempotente: un
    lote ya confirmado no cambia. Sin "Confirmo las advertencias listadas", los bloques con
    advertencias quedan fuera ("Advertencias sin confirmar")."""
    ahora = ahora or timezone.now()
    with transaction.atomic():
        lote = PublicacionLote.objects.select_for_update().get(pk=lote.pk)
        if lote.estado != PublicacionLote.Estado.PREPARADA:
            return lote
        if lote.vence_en <= ahora:
            return ErrorLote("lote.vencido", MENSAJES["lote.vencido"])
        if not cotejo:
            return ErrorLote("api.dato_invalido", servicios.COTEJO_FALTANTE, campo="cotejo")
        if publicables(lote, advertencias) == 0:
            return ErrorLote("lote.ninguno", MENSAJES["lote.ninguno"])
        if not advertencias:
            lote.bloques.filter(
                clase=BloqueLote.Clase.CON_ADVERTENCIAS, resultado=BloqueLote.Resultado.PENDIENTE
            ).update(
                resultado=BloqueLote.Resultado.FUERA,
                motivo_resultado=MENSAJES["lote.fuera_sin_confirmar"],
                procesado_en=ahora,
            )
        lote.estado = PublicacionLote.Estado.EN_CURSO
        lote.cotejo_confirmado = True
        lote.advertencias_confirmadas = advertencias
        lote.confirmada_en = ahora
        lote.sesion = ""
        lote.save(
            update_fields=[
                "estado",
                "cotejo_confirmado",
                "advertencias_confirmadas",
                "confirmada_en",
                "sesion",
            ]
        )
    return lote


def _fuera(bloque, motivo: str, ahora) -> None:
    bloque.resultado = BloqueLote.Resultado.FUERA
    bloque.motivo_resultado = motivo
    bloque.procesado_en = ahora
    bloque.save(update_fields=["resultado", "motivo_resultado", "procesado_en"])


def _procesar_bloque(lote, bloque) -> bool:
    """RN-23 d y e: un bloque en una transacción. ``False`` si la cuenta perdió el permiso (el
    resto del lote queda fuera y se termina)."""
    from cuentas.models import Usuario

    with transaction.atomic():
        ahora = timezone.now()
        autor = Usuario.objects.select_for_update().get(pk=lote.creada_por_id)
        if not autor.es_administrador:
            lote.bloques.filter(resultado=BloqueLote.Resultado.PENDIENTE).update(
                resultado=BloqueLote.Resultado.FUERA,
                motivo_resultado=MENSAJES["carga.motivo_sin_permiso"],
                procesado_en=ahora,
            )
            return False
        modelo = type(bloque.version)
        version = (
            modelo.objects.select_related("modalidad_concurso__concurso")
            .filter(pk=bloque.version.pk)
            .first()
        )
        if version is None:
            _fuera(bloque, MENSAJES["lote.fuera_cambio"], ahora)
            return True
        servicios._bloquear_mc(version.modalidad_concurso)
        version = servicios._recargar(version)
        if (
            version.estado != bloque.estado_visto
            or version.actualizada_en != bloque.actualizada_en_vista
        ):
            _fuera(bloque, MENSAJES["lote.fuera_cambio"], ahora)
            return True
        _, advertencias = servicios.revisar_para_publicar(version)
        if any(a.codigo == "PERDIDA_DATO" for a in advertencias):
            _fuera(bloque, MENSAJES["lote.fuera_perdida"], ahora)
            return True
        # Solo los bloques con advertencias que se vieron y se confirmaron (RN-23 b): una
        # advertencia nueva en un bloque que se vio sin advertencias lo deja fuera.
        confirmadas = bool(
            lote.advertencias_confirmadas and bloque.clase == BloqueLote.Clase.CON_ADVERTENCIAS
        )
        try:
            servicios.publicar(
                autor,
                version,
                advertencias_confirmadas=confirmadas,
                cotejo_confirmado=lote.cotejo_confirmado,
                origen_lote=lote,
            )
        except servicios.ErrorResultados as error:
            _fuera(bloque, " ".join(error.mensajes), ahora)
            return True
        bloque.resultado = BloqueLote.Resultado.PUBLICADO
        bloque.procesado_en = ahora
        bloque.save(update_fields=["resultado", "procesado_en"])
    return True


def procesar_bloques_lote(lote, maximo: int = BLOQUES_POR_VUELTA) -> int:
    """[004] FR-036, R-24: publica hasta ``maximo`` bloques pendientes del lote, en orden; al
    terminar el último, el lote pasa a ``TERMINADA``. Reanuda desde el primer pendiente."""
    pendientes = list(
        lote.bloques.filter(resultado=BloqueLote.Resultado.PENDIENTE)
        .select_related("version_numeros", "version_premios")
        .order_by("orden", "id")[:maximo]
    )
    procesados = 0
    for bloque in pendientes:
        procesados += 1
        if not _procesar_bloque(lote, bloque):
            break
    if not lote.bloques.filter(resultado=BloqueLote.Resultado.PENDIENTE).exists():
        PublicacionLote.objects.filter(pk=lote.pk, estado=PublicacionLote.Estado.EN_CURSO).update(
            estado=PublicacionLote.Estado.TERMINADA, finalizada_en=timezone.now()
        )
    return procesados


def siguiente_lote():
    """El lote ``EN_CURSO`` más antiguo por ``confirmada_en`` (cola del trabajador)."""
    return (
        PublicacionLote.objects.filter(estado=PublicacionLote.Estado.EN_CURSO)
        .order_by("confirmada_en", "id")
        .first()
    )


def resultado_lote(lote) -> dict:
    """Conteos del resumen final (AC-8.5): bloques y sorteos publicados, y bloques fuera."""
    publicados = lote.bloques.filter(resultado=BloqueLote.Resultado.PUBLICADO)
    return {
        "publicados": publicados.count(),
        "sorteos_publicados": publicados.values("concurso_id").distinct().count(),
        "fuera": lote.bloques.filter(resultado=BloqueLote.Resultado.FUERA).count(),
    }


def tomar_aviso_terminado(usuario, lote=None):
    """[004] AC-8.10 (U1): el lote ``TERMINADA`` de ``usuario`` cuyo aviso todavía no vio, marcado
    como visto (``update`` condicional: dos solicitudes simultáneas no lo muestran dos veces)."""
    candidatos = PublicacionLote.objects.filter(
        creada_por=usuario, estado=PublicacionLote.Estado.TERMINADA, aviso_mostrado=False
    )
    if lote is not None:
        candidatos = candidatos.filter(pk=lote.pk)
    for candidato in candidatos.order_by("finalizada_en", "id"):
        if PublicacionLote.objects.filter(pk=candidato.pk, aviso_mostrado=False).update(
            aviso_mostrado=True
        ):
            return candidato
    return None


# --- Lecturas para las pantallas (solo administración) -------------------------------------

#: [004] contracts/componentes.md § 4.1: "Quedan fuera" paginado de a 50 sorteos.
SORTEOS_POR_PAGINA = 50


def lote_en_curso():
    """[004] AC-8.10: el lote ``EN_CURSO`` más antiguo, con su autor y su avance (o ``None``)."""
    lote = siguiente_lote()
    if lote is None:
        return None
    return {"lote": lote, "correo": lote.creada_por.email, "avance": avance(lote)}


def avance(lote) -> dict:
    """Bloques procesados sobre el total de los que se iban a publicar al confirmar."""
    a_publicar = lote.bloques.exclude(clase=BloqueLote.Clase.FUERA)
    total = a_publicar.count()
    procesados = a_publicar.exclude(resultado=BloqueLote.Resultado.PENDIENTE).count()
    return {"procesados": procesados, "total": total}


def _texto_bloque(bloque) -> tuple[str, str]:
    from dominio.tipos import Modalidad

    return Modalidad(bloque.modalidad).nombre, Bloque(bloque.bloque).label


def _agrupar(bloques, motivos) -> list[dict]:
    """Bloques agrupados por sorteo, en el orden del lote."""
    grupos: dict[int, dict] = {}
    for b in bloques:
        modalidad, nombre = _texto_bloque(b)
        grupo = grupos.setdefault(b.concurso_id, {"numero": b.concurso.numero, "bloques": []})
        grupo["bloques"].append(
            {"modalidad_texto": modalidad, "bloque_texto": nombre, "motivos": motivos(b)}
        )
    return list(grupos.values())


def detalle_lote(lote, pagina=1) -> dict:
    """[004] AC-8.2, AC-8.3, AC-8.5, AC-8.8: conteos (con el desglose por modalidad del hallazgo
    U2), lo que queda fuera agrupado por sorteo y paginado, las advertencias, el avance y el
    resultado."""
    from quini6.tablas import paginar

    bloques = list(lote.bloques.select_related("concurso").order_by("orden", "id"))
    a_publicar = [b for b in bloques if b.clase != BloqueLote.Clase.FUERA]
    terminada = lote.estado == PublicacionLote.Estado.TERMINADA
    preparada = lote.estado == PublicacionLote.Estado.PREPARADA
    orden = {m.value: i for i, m in enumerate(ORDEN_MODALIDADES)}
    por_modalidad: dict[str, dict] = {}
    for b in sorted(a_publicar, key=lambda b: orden[b.modalidad]):
        fila = por_modalidad.setdefault(
            b.modalidad,
            {
                "modalidad": b.modalidad,
                "modalidad_texto": _texto_bloque(b)[0],
                "numeros": 0,
                "premios": 0,
            },
        )
        fila["numeros" if b.bloque == Bloque.NUMEROS else "premios"] += 1
    conteos = {
        "sorteos": len({b.concurso_id for b in a_publicar}),
        "bloques": len(a_publicar),
        "correcciones": sum(1 for b in a_publicar if b.es_correccion),
        "con_advertencias": sum(
            1 for b in a_publicar if b.clase == BloqueLote.Clase.CON_ADVERTENCIAS
        ),
        "fuera": sum(1 for b in bloques if b.clase == BloqueLote.Clase.FUERA),
        "por_modalidad": list(por_modalidad.values()),
    }
    if terminada or not preparada:
        fuera = [b for b in bloques if b.resultado == BloqueLote.Resultado.FUERA]
        grupos_fuera = _agrupar(fuera, lambda b: [b.motivo_resultado] if b.motivo_resultado else [])
    else:
        fuera = [b for b in bloques if b.clase == BloqueLote.Clase.FUERA]
        grupos_fuera = _agrupar(fuera, lambda b: [m["texto"] for m in b.motivos])
    advertencias = [
        {
            "numero": b.concurso.numero,
            "modalidad_texto": _texto_bloque(b)[0],
            "bloque_texto": _texto_bloque(b)[1],
            "textos": [a["texto"] for a in b.advertencias],
        }
        for b in bloques
        if b.clase == BloqueLote.Clase.CON_ADVERTENCIAS
    ]
    publicados = _agrupar(
        [b for b in bloques if b.resultado == BloqueLote.Resultado.PUBLICADO], lambda b: []
    )
    return {
        "lote": lote,
        "conteos": conteos,
        "sin_filtros": not lote.filtros,
        "fuera": paginar(grupos_fuera, pagina, tamano=SORTEOS_POR_PAGINA),
        "advertencias": advertencias,
        "publicables_sin_advertencias": sum(
            1 for b in a_publicar if b.clase == BloqueLote.Clase.PUBLICAR
        ),
        "avance": avance(lote),
        "resultado": resultado_lote(lote) if terminada else None,
        "publicados": publicados,
    }
