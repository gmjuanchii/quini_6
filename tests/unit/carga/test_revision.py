"""[004] AC-1.2, RN-17, contracts/carga.md § 3.6 y § 3.7: revisión por archivo y lote (T022)."""

from dominio.carga.revision import AVISO_LOTE, leer_e_interpretar, revisar, revisar_lote
from dominio.carga.tipos import (
    EstadoBloqueActual,
    EstadoSorteoActual,
    ResultadoArchivoCarga,
    ResultadoSorteo,
    a_json,
    revision_desde_json,
)
from dominio.tipos import Modalidad
from tests import cargas_muestras as muestras

R = ResultadoArchivoCarga


def _revisar(nombre, contenido, actuales=None):
    leido, sorteos = leer_e_interpretar(nombre, contenido)
    revision, planes = revisar(nombre, leido, sorteos, actuales or {})
    return revision, planes


def test_conteos_por_archivo():
    revision, _ = _revisar("valido-3.0.csv", muestras.valido_3_0())
    assert (revision.version, revision.filas, revision.sorteos) == ("3.0", 27, 3)
    assert (revision.crear, revision.reemplazar, revision.sin_cambios, revision.no_cargar) == (
        3,
        0,
        0,
        0,
    )
    assert revision.resultado is R.CARGADO
    assert [s.numero for s in revision.sorteos_detalle] == [3420, 3421, 3422]


def test_todos_sin_cambios_sigue_siendo_cargado():
    _, planes = _revisar("valido-3.0.csv", muestras.valido_3_0())
    actuales = {
        p.numero: EstadoSorteoActual(
            fecha=p.fecha,
            modalidades=frozenset(Modalidad),
            bloques={
                (b.modalidad, b.bloque): EstadoBloqueActual(publicada=b.valores) for b in p.bloques
            },
        )
        for p in planes
    }
    revision, _ = _revisar("valido-3.0.csv", muestras.valido_3_0(), actuales)
    assert revision.sin_cambios == 3 and revision.crear == 0
    assert revision.resultado is R.CARGADO


def test_con_errores_advertencias_o_sorteos_sin_cargar():
    parcial, _ = _revisar("parcial-3.0.csv", muestras.parcial_3_0())
    assert parcial.resultado is R.CARGADO_CON_ADVERTENCIAS and parcial.errores
    estados, _ = _revisar("estados-3.0.csv", muestras.estados_3_0())
    assert estados.no_cargar == 1 and estados.resultado is R.CARGADO_CON_ADVERTENCIAS
    detalle = {s.numero: s for s in estados.sorteos_detalle}
    assert detalle[3425].resultado is ResultadoSorteo.NO_CARGAR
    assert detalle[3425].motivo.startswith("No recuperado: no se carga")


def test_no_se_pudo_cargar():
    roto, _ = _revisar("encabezado-roto.csv", muestras.encabezado_roto())
    assert roto.resultado is R.NO_SE_PUDO_CARGAR and not roto.legible
    assert roto.motivo_codigo == "ENCABEZADO"
    assert roto.motivo_texto == "El encabezado no corresponde a ninguna versión del contrato"


def test_sorteo_en_otro_archivo_se_advierte_en_cada_uno():
    a, _ = _revisar("valido-3.0.csv", muestras.valido_3_0())
    b, _ = _revisar("parcial-3.0.csv", muestras.parcial_3_0())
    c, _ = _revisar("encabezado-roto.csv", muestras.encabezado_roto())
    a, b, c = revisar_lote([a, b, c])
    avisos_a = [x.texto for x in a.advertencias if x.codigo == AVISO_LOTE]
    avisos_b = [x.texto for x in b.advertencias if x.codigo == AVISO_LOTE]
    assert avisos_a == ["El sorteo 3422 figura también en parcial-3.0.csv"]
    assert avisos_b == ["El sorteo 3422 figura también en valido-3.0.csv"]
    assert not c.advertencias
    # La advertencia del lote no cambia el resultado esperado del archivo (RN-17).
    from dominio.carga.revision import resultado_de

    assert resultado_de(a) is R.CARGADO


def test_ida_y_vuelta_por_json():
    revision, _ = _revisar("estados-3.0.csv", muestras.estados_3_0())
    assert revision_desde_json(a_json(revision)) == revision
