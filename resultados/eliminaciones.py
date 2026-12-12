"""[004] HU-10, RN-27, D-25: eliminación de varios sorteos (los seleccionados o los filtrados).

Mismo patrón que la publicación en lote (``resultados/lotes.py``): **preparar** (instantánea de
cada sorteo, sin modificar nada) → **confirmar** → el trabajador ``procesar_cargas`` elimina
sorteo por sorteo, cada uno en su transacción y siempre con ``servicios.eliminar_concurso`` (única
vía de borrado, [004] D-05). Solo se eliminan en lote los sorteos que no piden escribir su número
(RN-24: sin bloques publicados ni en revisión y sin jugadas); los demás quedan fuera con su
motivo y se eliminan uno por uno. Nunca se elimina un sorteo que cambió después de la
confirmación (RN-27 c). Errores como valores (``lotes.ErrorLote``).
"""

from __future__ import annotations

import hashlib
from datetime import date

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from dominio.mensajes import MENSAJES
from resultados import consultas, servicios
from resultados.lotes import ErrorLote, hash_sesion
from resultados.models import (
    Concurso,
    EliminacionLote,
    SorteoEliminacion,
    VersionNumeros,
    VersionPremios,
)

#: Sorteos por vuelta del trabajador (alterna con las cargas y las publicaciones).
SORTEOS_POR_VUELTA = 50
#: Sorteos por página en la confirmación y el resumen.
SORTEOS_POR_PAGINA = 50


def firma(concurso) -> str:
    """Lo que, si cambia, deja el sorteo fuera (RN-27 c): sus versiones (estado y última
    actualización), sus modalidades y la cantidad de jugadas."""
    from jugadas.models import Jugada

    partes = []
    for modelo in (VersionNumeros, VersionPremios):
        filas = (
            modelo.objects.filter(modalidad_concurso__concurso=concurso)
            .order_by("pk")
            .values_list("pk", "estado", "actualizada_en")
        )
        partes += [f"{modelo.__name__}:{pk}:{e}:{hora.isoformat()}" for pk, e, hora in filas]
    modalidades = sorted(m.modalidad for m in concurso.modalidades.all())
    partes.append("modalidades:" + ",".join(modalidades))
    partes.append(f"jugadas:{Jugada.objects.filter(concurso=concurso).count()}")
    return hashlib.sha256("|".join(partes).encode("utf-8")).hexdigest()


def _clasificar(concurso) -> tuple[str, str]:
    """RN-27 a: ``ELIMINAR`` o ``FUERA`` con su motivo."""
    datos = servicios.datos_eliminacion(concurso)
    if datos["requiere_numero"]:
        return SorteoEliminacion.Clase.FUERA, MENSAJES["elim_lote.fuera_publicado"]
    if datos["en_uso"]:
        return SorteoEliminacion.Clase.FUERA, MENSAJES["eliminar.en_uso"]
    return SorteoEliminacion.Clase.ELIMINAR, ""


def preparar(autor, clave_sesion, filtros, numeros=None, hoy: date | None = None):
    """[004] FR-042, FR-043: crea la eliminación ``PREPARADA`` con un ``SorteoEliminacion`` por
    sorteo: los de ``numeros`` (casillas) o, sin ``numeros``, **todos** los que cumplen los
    filtros (no solo la página visible). No modifica ningún sorteo."""
    if numeros is None:
        ids, _, _ = consultas.ids_filtrados(filtros, hoy)
    else:
        ids = list(
            Concurso.objects.filter(numero__in=numeros)
            .order_by("-fecha_sorteo", "-numero")
            .values_list("pk", flat=True)
        )
    posicion = {cid: i for i, cid in enumerate(ids)}
    concursos = sorted(
        Concurso.objects.filter(pk__in=ids).prefetch_related("modalidades"),
        key=lambda c: posicion[c.pk],
    )
    ahora = timezone.now()
    filas = []
    for orden, concurso in enumerate(concursos):
        clase, motivo = _clasificar(concurso)
        fuera = clase == SorteoEliminacion.Clase.FUERA
        filas.append(
            SorteoEliminacion(
                concurso=concurso,
                firma=firma(concurso),
                clase=clase,
                motivo=motivo,
                resultado=SorteoEliminacion.Resultado.FUERA
                if fuera
                else SorteoEliminacion.Resultado.PENDIENTE,
                motivo_resultado=motivo,
                procesado_en=ahora if fuera else None,
                orden=orden,
            )
        )
    with transaction.atomic():
        lote = EliminacionLote.objects.create(
            creada_por=autor,
            creada_en=ahora,
            sesion=hash_sesion(clave_sesion),
            filtros=filtros.a_parametros(),
            seleccion=numeros is not None,
        )
        for fila in filas:
            fila.lote = lote
        SorteoEliminacion.objects.bulk_create(filas)
    return lote


def descartar_vencidas(ahora=None) -> int:
    """Una eliminación ``PREPARADA`` vence a los 60 minutos, como la publicación en lote."""
    ahora = ahora or timezone.now()
    vencidas = EliminacionLote.objects.filter(
        estado=EliminacionLote.Estado.PREPARADA, vence_en__lte=ahora
    )
    cantidad = vencidas.count()
    if cantidad:
        vencidas.delete()
    return cantidad


def de_sesion(lote_id: int, clave_sesion, ahora=None):
    """La eliminación, o ``None`` si no existe, venció o (mientras está ``PREPARADA``) es de otra
    sesión (``404 lote.vencido``). Confirmada, la ve cualquier administrador."""
    ahora = ahora or timezone.now()
    lote = EliminacionLote.objects.select_related("creada_por").filter(pk=lote_id).first()
    if lote is None:
        return None
    if lote.estado == EliminacionLote.Estado.PREPARADA:
        if lote.vence_en <= ahora or lote.sesion != hash_sesion(clave_sesion):
            return None
    return lote


def _a_eliminar(lote):
    return lote.sorteos.filter(
        clase=SorteoEliminacion.Clase.ELIMINAR, resultado=SorteoEliminacion.Resultado.PENDIENTE
    )


def confirmar(usuario, lote, ahora=None):
    """[004] AC-10.4, AC-10.7: ``PREPARADA → EN_CURSO``. Idempotente: una eliminación ya
    confirmada no cambia."""
    ahora = ahora or timezone.now()
    with transaction.atomic():
        lote = EliminacionLote.objects.select_for_update().get(pk=lote.pk)
        if lote.estado != EliminacionLote.Estado.PREPARADA:
            return lote
        if lote.vence_en <= ahora:
            return ErrorLote("lote.vencido", MENSAJES["lote.vencido"])
        total = _a_eliminar(lote).count()
        if total == 0:
            return ErrorLote("elim_lote.ninguno", MENSAJES["elim_lote.ninguno"])
        lote.estado = EliminacionLote.Estado.EN_CURSO
        lote.total = total
        lote.confirmada_en = ahora
        lote.sesion = ""
        lote.save(update_fields=["estado", "total", "confirmada_en", "sesion"])
    return lote


def _fuera(fila, motivo: str, ahora) -> None:
    fila.resultado = SorteoEliminacion.Resultado.FUERA
    fila.motivo_resultado = motivo
    fila.procesado_en = ahora
    fila.save(update_fields=["resultado", "motivo_resultado", "procesado_en"])


def _procesar_sorteo(lote, fila) -> bool:
    """RN-27 c y d: un sorteo en una transacción. ``False`` si la cuenta perdió el permiso (el
    resto queda fuera y la eliminación termina)."""
    from cuentas.models import Usuario

    with transaction.atomic():
        ahora = timezone.now()
        autor = Usuario.objects.select_for_update().get(pk=lote.creada_por_id)
        if not autor.es_administrador:
            _a_eliminar(lote).update(
                resultado=SorteoEliminacion.Resultado.FUERA,
                motivo_resultado=MENSAJES["carga.motivo_sin_permiso"],
                procesado_en=ahora,
            )
            return False
        concurso = (
            Concurso.objects.select_for_update()
            .prefetch_related("modalidades")
            .filter(pk=fila.concurso_id)
            .first()
        )
        if concurso is None:  # otro administrador lo eliminó: la fila ya no existe
            return True
        if firma(concurso) != fila.firma:
            _fuera(fila, MENSAJES["lote.fuera_cambio"], ahora)
            return True
        resultado = servicios.eliminar_concurso(autor, concurso, None)
        if isinstance(resultado, servicios.ErrorResultados):
            _fuera(fila, resultado.mensajes[0], ahora)
            return True
        # La fila se eliminó con el sorteo (RN-25): solo queda la cantidad.
        EliminacionLote.objects.filter(pk=lote.pk).update(eliminados=F("eliminados") + 1)
    return True


def procesar(lote, maximo: int = SORTEOS_POR_VUELTA) -> int:
    """[004] FR-044: elimina hasta ``maximo`` sorteos pendientes, en orden; al terminar el último,
    la eliminación pasa a ``TERMINADA``. Reanuda desde el primer pendiente."""
    pendientes = list(_a_eliminar(lote).order_by("orden", "id")[:maximo])
    for fila in pendientes:
        if not _procesar_sorteo(lote, fila):
            break
    if not _a_eliminar(lote).exists():
        EliminacionLote.objects.filter(pk=lote.pk, estado=EliminacionLote.Estado.EN_CURSO).update(
            estado=EliminacionLote.Estado.TERMINADA, finalizada_en=timezone.now()
        )
    return len(pendientes)


def siguiente():
    """La eliminación ``EN_CURSO`` más antigua (cola del trabajador)."""
    return (
        EliminacionLote.objects.filter(estado=EliminacionLote.Estado.EN_CURSO)
        .order_by("confirmada_en", "id")
        .first()
    )


def vuelta() -> tuple[bool, dict | None]:
    """Hasta ``SORTEOS_POR_VUELTA`` sorteos de la eliminación más antigua. Devuelve si había una
    y, si terminó en esta vuelta, ``{id, eliminados, fuera}`` para informarlo."""
    lote = siguiente()
    if lote is None:
        return False, None
    procesar(lote)
    lote.refresh_from_db()
    if lote.estado != EliminacionLote.Estado.TERMINADA:
        return True, None
    return True, {"id": lote.pk, **resultado(lote)}


def avance(lote) -> dict:
    """Sorteos procesados (eliminados o que quedaron fuera al procesar) sobre los confirmados."""
    if lote.estado == EliminacionLote.Estado.PREPARADA:
        return {"procesados": 0, "total": _a_eliminar(lote).count()}
    fuera_al_procesar = lote.sorteos.filter(
        clase=SorteoEliminacion.Clase.ELIMINAR, resultado=SorteoEliminacion.Resultado.FUERA
    ).count()
    return {"procesados": lote.eliminados + fuera_al_procesar, "total": lote.total}


def resultado(lote) -> dict:
    """AC-10.6: cuántos se eliminaron y cuántos quedaron fuera (nunca cuáles se eliminaron)."""
    return {
        "eliminados": lote.eliminados,
        "fuera": lote.sorteos.filter(resultado=SorteoEliminacion.Resultado.FUERA).count(),
    }


def detalle(lote, pagina=1) -> dict:
    """[004] AC-10.3, AC-10.6: conteos y los sorteos, paginados, con lo que pasa con cada uno.
    Terminada, solo quedan los que quedaron fuera (los eliminados no dejan rastro, RN-25)."""
    from quini6.tablas import paginar

    filas = list(lote.sorteos.select_related("concurso").order_by("orden", "id"))
    preparada = lote.estado == EliminacionLote.Estado.PREPARADA
    sorteos = [
        {
            "numero": f.concurso.numero,
            "fecha": f.concurso.fecha_sorteo,
            "se_elimina": f.resultado == SorteoEliminacion.Resultado.PENDIENTE,
            "motivo": f.motivo_resultado,
        }
        for f in filas
    ]
    conteos = {
        "eliminar": sum(1 for s in sorteos if s["se_elimina"]),
        "fuera": sum(1 for s in sorteos if not s["se_elimina"]),
    }
    terminada = lote.estado == EliminacionLote.Estado.TERMINADA
    return {
        "lote": lote,
        "preparada": preparada,
        "conteos": conteos,
        "sorteos": paginar(sorteos, pagina, tamano=SORTEOS_POR_PAGINA),
        "avance": avance(lote),
        "resultado": resultado(lote) if terminada else None,
    }
