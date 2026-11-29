"""[004] RN-01, RN-02, RN-09, RN-11, RN-12, RN-16, R-05, R-12, data-model § 3 (T021)."""

from datetime import date
from decimal import Decimal

from dominio.carga.planificacion import fuente_de, iguales
from dominio.carga.tipos import (
    NUMEROS,
    PREMIOS,
    AccionBloque,
    DatoArchivo,
    EstadoBloqueActual,
    EstadoCarga,
    EstadoSorteoActual,
    ResultadoSorteo,
    Tramo,
    Valor,
)
from dominio.tipos import Modalidad
from tests import cargas_muestras as muestras
from tests.unit.carga.apoyo import armar, bloque_de, fila_de, filas_3_0, plan_de

M = Modalidad
FECHA = muestras.FECHA_BASE


def _actual(plan, como: str = "publicada", fecha: date = FECHA, en_revision=False, extra=None):
    """Estado actual con los valores del plan como versión publicada o en trabajo."""
    bloques = {}
    for b in plan.bloques:
        if como == "publicada":
            bloques[(b.modalidad, b.bloque)] = EstadoBloqueActual(
                publicada=b.valores, en_revision=en_revision
            )
        else:
            bloques[(b.modalidad, b.bloque)] = EstadoBloqueActual(
                en_trabajo=b.valores, estado_trabajo="BORRADOR"
            )
    bloques.update(extra or {})
    return EstadoSorteoActual(fecha=fecha, modalidades=frozenset(M), bloques=bloques)


def _valido():
    return muestras.a_bytes(muestras.csv_3_0(muestras.sorteo_recuperado(3420)))


# --- Tabla de data-model § 3 ----------------------------------------------------------------


def test_sorteo_nuevo_crea_todo_en_borrador():
    plan = plan_de(_valido())
    assert plan.resultado is ResultadoSorteo.CREAR
    assert plan.modalidades_a_crear == tuple(M)
    assert plan.fecha == FECHA
    assert {b.accion for b in plan.bloques} == {AccionBloque.CREAR}
    assert {b.estado for b in plan.bloques} == {EstadoCarga.BORRADOR}
    assert len(plan.bloques) == 9  # 4 de números + 5 de premios


def test_identico_a_la_version_mas_reciente_queda_sin_cambios():
    primero = plan_de(_valido())
    for como in ("publicada", "trabajo"):
        plan = plan_de(_valido(), _actual(primero, como))
        assert plan.resultado is ResultadoSorteo.SIN_CAMBIOS
        assert {b.accion for b in plan.bloques} == {AccionBloque.SIN_CAMBIOS}
        assert not any(b.escribe for b in plan.bloques)


def _con_otro_importe():
    filas = filas_3_0()
    fila_de(filas, "Revancha", "Premio Revancha")["pozo_destinado"] = "1500000000.00"
    return armar(filas)


def test_reemplaza_la_version_en_trabajo():
    actual = _actual(plan_de(_valido()), "trabajo")
    plan = plan_de(_con_otro_importe(), actual)
    assert plan.resultado is ResultadoSorteo.REEMPLAZAR
    premios = bloque_de(plan, M.REVANCHA, PREMIOS)
    assert premios.accion is AccionBloque.REEMPLAZAR_EN_TRABAJO
    assert any(a.texto == "Reemplaza un borrador en preparación" for a in plan.advertencias)
    assert bloque_de(plan, M.REVANCHA, NUMEROS).accion is AccionBloque.SIN_CAMBIOS


def test_correccion_sobre_publicada_o_en_revision():
    for en_revision in (False, True):
        actual = _actual(plan_de(_valido()), en_revision=en_revision)
        plan = plan_de(_con_otro_importe(), actual)
        premios = bloque_de(plan, M.REVANCHA, PREMIOS)
        assert premios.accion is AccionBloque.CREAR_CORRECCION
        assert premios.valores["UNICO.importe_categoria"] == Decimal("1500000000.00")


def test_bloque_todo_no_disponible_no_genera_version():
    plan = plan_de(muestras.parcial_3_0(), numero=3423)
    assert all(not (b.modalidad is M.SIEMPRE_SALE and b.bloque == PREMIOS) for b in plan.bloques)
    assert M.SIEMPRE_SALE in plan.modalidades_a_crear


# --- Conservación (RN-11) -------------------------------------------------------------------


def test_conserva_los_datos_publicados_que_el_archivo_no_trae():
    publicada = plan_de(_valido())
    premios = bloque_de(publicada, M.REVANCHA, PREMIOS)
    valores = {**premios.valores, "UNICO.pozo_vacante_acumulado": Decimal("10.00")}
    actual = _actual(
        publicada, extra={(M.REVANCHA, PREMIOS): EstadoBloqueActual(publicada=valores)}
    )
    filas = filas_3_0()
    fila_de(filas, "Revancha", "Premio Revancha")["ganadores"] = "No disponible"
    plan = plan_de(armar(filas), actual)
    nuevo = bloque_de(plan, M.REVANCHA, PREMIOS)
    assert nuevo.conservados == {"UNICO.ganadores", "UNICO.pozo_vacante_acumulado"}
    assert nuevo.valores["UNICO.ganadores"] == valores["UNICO.ganadores"]
    assert nuevo.valores["UNICO.pozo_vacante_acumulado"] == Decimal("10.00")
    assert nuevo.metadatos["UNICO.ganadores"]["conservado"] is True
    # La comparación se hace después de conservar: los valores coinciden con la publicada.
    assert nuevo.accion is AccionBloque.SIN_CAMBIOS


def test_sin_determinar_no_conserva_y_deja_observado():
    publicada = plan_de(_valido())
    filas = filas_3_0()
    fila_de(filas, "Revancha", "Premio Revancha")["ganadores"] = "Sin determinar"
    plan = plan_de(armar(filas), _actual(publicada))
    nuevo = bloque_de(plan, M.REVANCHA, PREMIOS)
    assert nuevo.valores["UNICO.ganadores"] is None
    assert "UNICO.ganadores" not in nuevo.conservados
    assert nuevo.estado is EstadoCarga.OBSERVADO
    assert nuevo.motivo_observacion.startswith(
        "Cargado desde el archivo a.csv con datos en conflicto:"
    )
    assert "sin determinar" in nuevo.motivo_observacion
    assert nuevo.accion is AccionBloque.CREAR_CORRECCION


def test_metadatos_y_estado_no_cuentan_para_comparar():
    a = {"numeros": frozenset({1, 2, 3, 4, 5, 6})}
    assert iguales(a, {"numeros": frozenset({6, 5, 4, 3, 2, 1})})
    assert iguales({"X.importe": Decimal("1.50")}, {"X.importe": Decimal("1.5")})
    assert not iguales({"X.ganadores": 0}, {"X.ganadores": None})


# --- Observado (RN-12) ----------------------------------------------------------------------


def test_observado_por_discrepancia_y_por_rn_22():
    plan = plan_de(muestras.estados_3_0(), numero=3424)
    segunda = bloque_de(plan, M.LA_SEGUNDA, PREMIOS)
    assert segunda.estado is EstadoCarga.OBSERVADO
    assert "Valor distinto — 5015.00" in segunda.motivo_observacion
    filas = filas_3_0()
    fila_de(filas, "Siempre Sale", "Categoría ganadora")["ganadores"] = "0"
    fila_de(filas, "Siempre Sale", "Categoría ganadora")["estado_pozo"] = "Vacante"
    siempre = bloque_de(plan_de(armar(filas)), M.SIEMPRE_SALE, PREMIOS)
    assert siempre.estado is EstadoCarga.OBSERVADO
    assert siempre.valores["GANADORA.ganadores"] is None
    assert "no puede tener 0 ganadores" in siempre.motivo_observacion


def test_premio_extra_con_aciertos_fuera_de_rn_22():
    filas = filas_3_0()
    fila_de(filas, "Pozo Extra", "Categoría ganadora")["aciertos"] = "3"
    extra = bloque_de(plan_de(armar(filas)), M.PREMIO_EXTRA, PREMIOS)
    assert extra.valores["aciertos_categoria_ganadora"] is None
    assert extra.estado is EstadoCarga.OBSERVADO


def test_sin_corroborar_queda_borrador_con_advertencia():
    plan = plan_de(muestras.estados_3_0(), numero=3424)
    revancha = bloque_de(plan, M.REVANCHA, PREMIOS)
    assert revancha.estado is EstadoCarga.BORRADOR
    assert revancha.metadatos["UNICO.ganadores"]["sin_corroborar"] is True


# --- Fuente (RN-09, R-12) -------------------------------------------------------------------


def test_fuente_en_el_orden_de_prioridad_con_la_consulta_mas_reciente():
    from datetime import UTC, datetime

    datos = [
        DatoArchivo(
            Valor(1),
            fuentes=(
                Tramo("quini-6-resultados.com.ar", "u", datetime(2026, 11, 20, 2, 0, tzinfo=UTC)),
                Tramo("quiniya.com.ar", "u", datetime(2026, 11, 18, 12, 0, tzinfo=UTC)),
            ),
        ),
        DatoArchivo(Valor(2), fuentes=(Tramo("numerosganadores.com.ar", "u", None),)),
        DatoArchivo(Valor(3), fuentes=(Tramo(None, calculo="sin ganadores"),)),
    ]
    descripcion, fecha = fuente_de(datos)
    assert descripcion == "numerosganadores.com.ar, quiniya.com.ar, quini-6-resultados.com.ar"
    assert fecha == date(2026, 11, 19)  # 02:00 UTC del 20 = 23:00 del 19 en Buenos Aires
    assert fuente_de([DatoArchivo(Valor(3), fuentes=(Tramo(None, calculo="x"),))]) is None
    assert fuente_de([]) is None


def test_bloque_sin_procedencia_queda_sin_fuente():
    filas = filas_3_0()
    for fila in filas:
        fila["procedencia"] = ""
    plan = plan_de(armar(filas))
    assert all(b.fuente is None for b in plan.bloques)


# --- Sorteo existente (RN-01, RN-02) --------------------------------------------------------


def test_fecha_distinta_no_se_carga():
    actual = _actual(plan_de(_valido()), fecha=date(2026, 1, 1))
    plan = plan_de(_valido(), actual)
    assert plan.resultado is ResultadoSorteo.NO_CARGAR
    assert plan.motivo == "La fecha del archivo no coincide con la registrada"


def test_sin_fecha_en_un_sorteo_nuevo_no_se_carga_y_en_uno_existente_se_conserva():
    filas = filas_3_0()
    for fila in filas:
        fila["sorteo_fecha"] = "No disponible"
    plan = plan_de(armar(filas))
    assert plan.resultado is ResultadoSorteo.NO_CARGAR
    assert plan.motivo == "Sin fecha: no se puede crear el sorteo"
    existente = plan_de(armar(filas), _actual(plan_de(_valido())))
    assert existente.fecha == FECHA
    assert any(a.codigo == "FECHA_CONSERVADA" for a in existente.advertencias)


def test_modalidad_no_aplicable():
    primero = plan_de(_valido())
    actual = EstadoSorteoActual(
        fecha=FECHA,
        modalidades=frozenset(m for m in M if m is not M.SIEMPRE_SALE),
        bloques=_actual(primero).bloques,
    )
    plan = plan_de(_valido(), actual)
    assert all(b.modalidad is not M.SIEMPRE_SALE for b in plan.bloques)
    aviso = next(a for a in plan.advertencias if a.codigo == "MODALIDAD_NO_APLICABLE")
    assert aviso.texto == "La modalidad Siempre Sale no es aplicable a este sorteo"


def test_premio_extra_sin_las_tres_bases_en_un_sorteo_nuevo():
    filas = [f for f in filas_3_0() if f["modalidad"] != "Revancha"]
    plan = plan_de(armar(filas))
    assert M.PREMIO_EXTRA not in plan.modalidades_a_crear
    aviso = next(a for a in plan.advertencias if a.codigo == "PREMIO_EXTRA_REQUIERE")
    assert aviso.texto == "Premio Extra requiere Primer Sorteo, La Segunda y Revancha"
    assert aviso.sorteo == 3420
    assert aviso.fila == next(i + 2 for i, f in enumerate(filas) if f["modalidad"] == "Pozo Extra")


def test_pozo_extra_distinto_se_advierte():
    filas = filas_3_0()
    fila_de(filas, "Pozo Extra", "Categoría ganadora")["numeros_pozo_extra"] = "00 01 02"
    plan = plan_de(armar(filas))
    assert any(a.codigo == "POZO_EXTRA_DISTINTO" for a in plan.advertencias)
    assert not any(a.codigo == "POZO_EXTRA_DISTINTO" for a in plan_de(_valido()).advertencias)


def test_no_recuperado_no_se_planifica():
    plan = plan_de(muestras.estados_3_0(), numero=3425)
    assert plan.resultado is ResultadoSorteo.NO_CARGAR and not plan.bloques
