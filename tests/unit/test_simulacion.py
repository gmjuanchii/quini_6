"""[006] R-05, RN-07, RN-08, AC-1.10, AC-3.1 a AC-3.6, AC-5.6: lectura de la consulta; R-06,
RN-03, RN-04, FR-007, FR-009, AC-1.3 a AC-1.9, AC-4.2, AC-4.3: ``simular`` (HU-01)."""

from dataclasses import fields
from datetime import date
from decimal import Decimal

import pytest
from django.http import QueryDict

from dominio.simulacion import (
    ConsultaSimulacion,
    ErroresConsulta,
    PremioSimulado,
    Simulacion,
    leer_consulta,
    simular,
)
from dominio.tipos import (
    ORDEN_MODALIDADES,
    BloqueNumerosVista,
    BloquePremiosVista,
    CategoriaPublicada,
    DatosConcurso,
    EstadoBloque,
)
from resultados.consultas import SorteoPublico

SEIS = {"n1": "03", "n2": "07", "n3": "11", "n4": "15", "n5": "28", "n6": "42"}


def _errores(parametros) -> dict:
    resultado = leer_consulta(parametros)
    assert isinstance(resultado, ErroresConsulta)
    return resultado.por_campo


@pytest.mark.parametrize(
    "parametros",
    [{}, {"desde": "2020-01-01"}, {"hasta": "2021-12-31"}, {"pagina": "2"}, {"otro": "x"}],
)
def test_sin_numeros_no_hay_consulta(parametros):
    """[006] AC-1.10: sin ninguno de n1…n6, solo el formulario."""
    assert leer_consulta(parametros) is None


def test_seis_numeros_validos():
    desordenados = {"n1": "42", "n2": "7", "n3": "15", "n4": "03", "n5": "28", "n6": "11"}
    consulta = leer_consulta(desordenados)
    assert isinstance(consulta, ConsultaSimulacion)
    assert consulta.numeros == (42, 7, 15, 3, 28, 11)  # el orden de los campos (AC-5.6)
    assert consulta.combinacion == frozenset({3, 7, 11, 15, 28, 42})
    assert isinstance(consulta.combinacion, frozenset)
    assert consulta.desde is None and consulta.hasta is None


def test_con_y_sin_cero_inicial_valen_lo_mismo():
    """[006] AC-5.6: "7" y "07" son 7."""
    assert leer_consulta({**SEIS, "n2": "7"}).numeros == leer_consulta(SEIS).numeros


@pytest.mark.parametrize("vacio", ["", "  "])
def test_campo_vacio_falta_el_numero(vacio):
    """[006] AC-3.1."""
    assert _errores({**SEIS, "n3": vacio}) == {"n3": ("sim.falta_numero", {"n": 3})}


def test_campo_ausente_falta_el_numero():
    """[006] AC-3.1, AC-3.6: una dirección recortada."""
    parametros = {k: v for k, v in SEIS.items() if k != "n6"}
    assert _errores(parametros) == {"n6": ("sim.falta_numero", {"n": 6})}


@pytest.mark.parametrize("valor", ["ab", "4.5", "-1", "46", "100", " 007 ", "9" * 4301])
def test_no_entero_o_fuera_de_rango(valor):
    """[006] AC-3.3, [001] RN-01. Más de 2 caracteres (sin espacios) es error como valor, también
    con más de 4300 cifras, que ``int()`` rechazaría con una excepción."""
    assert _errores({**SEIS, "n4": valor}) == {"n4": ("jugada.fuera_de_rango", {})}


@pytest.mark.parametrize(("valor", "numero"), [("0", 0), ("00", 0), ("45", 45), (" 9 ", 9)])
def test_extremos_del_rango_validos(valor, numero):
    assert leer_consulta({**SEIS, "n1": valor}).numeros[0] == numero


def test_repetido_en_el_segundo_campo():
    """[006] AC-3.2: "07" en n2 y "7" en n5 → error en n5, no en n2."""
    assert _errores({**SEIS, "n2": "07", "n5": "7"}) == {"n5": ("sim.repetido", {"nn": "07"})}


def test_prioridad_vacio_fuera_de_rango_repetido_un_error_por_campo():
    """[006] data-model § 1: vacío → fuera de rango → repetido; un solo error por campo."""
    errores = _errores({"n1": "07", "n2": "7", "n3": "", "n4": "50", "n5": "07", "n6": "42"})
    assert errores == {
        "n2": ("sim.repetido", {"nn": "07"}),
        "n3": ("sim.falta_numero", {"n": 3}),
        "n4": ("jugada.fuera_de_rango", {}),
        "n5": ("sim.repetido", {"nn": "07"}),
    }


def test_un_valor_invalido_no_cuenta_como_repetido():
    errores = _errores({**SEIS, "n1": "", "n2": "46"})
    assert errores == {"n1": ("sim.falta_numero", {"n": 1}), "n2": ("jugada.fuera_de_rango", {})}


@pytest.mark.parametrize(
    ("desde", "hasta"),
    [("2020-01-01", "2021-12-31"), ("01/01/2020", "31/12/2021"), ("1/1/2020", "2021-12-31")],
)
def test_periodo_en_ambos_formatos(desde, hasta):
    """[006] RN-07, R-05: AAAA-MM-DD (selector de fecha) y dd/mm/aaaa."""
    consulta = leer_consulta({**SEIS, "desde": desde, "hasta": hasta})
    assert (consulta.desde, consulta.hasta) == (date(2020, 1, 1), date(2021, 12, 31))


def test_periodo_con_una_sola_fecha_y_mismo_dia():
    assert leer_consulta({**SEIS, "desde": "2020-01-01"}).desde == date(2020, 1, 1)
    assert leer_consulta({**SEIS, "hasta": "2020-01-01"}).hasta == date(2020, 1, 1)
    mismo_dia = leer_consulta({**SEIS, "desde": "2020-01-01", "hasta": "01/01/2020"})
    assert isinstance(mismo_dia, ConsultaSimulacion)


def test_fecha_inexistente():
    """[006] AC-3.5."""
    assert _errores({**SEIS, "desde": "2020-02-31"}) == {
        "desde": ("fecha.inexistente", {"fecha": "31/02/2020"})
    }


def test_fecha_mal_escrita():
    """[006] AC-3.5."""
    assert _errores({**SEIS, "hasta": "hoy"}) == {"hasta": ("gral.fecha_invalida", {})}


def test_periodo_invertido_en_hasta():
    """[006] AC-3.4, RN-07."""
    assert _errores({**SEIS, "desde": "2022-01-01", "hasta": "2021-12-31"}) == {
        "hasta": ("sim.periodo_invertido", {})
    }


def test_errores_de_numeros_y_de_fechas_juntos():
    """[006] contracts/api.md § 3: todos los errores a la vez."""
    errores = _errores({**SEIS, "n3": "", "desde": "2022-01-01", "hasta": "2021-12-31"})
    assert set(errores) == {"n3", "hasta"}


def test_errores_conservan_lo_ingresado():
    """[006] AC-3.6: los valores ingresados vuelven a los campos para corregirlos."""
    resultado = leer_consulta({**SEIS, "n5": "7", "n2": "07", "desde": "hoy", "otro": "x"})
    assert resultado.valores == {**SEIS, "n5": "7", "desde": "hoy", "hasta": ""}


def test_parametros_repetidos_toma_el_primero():
    """[006] R-05, RN-08: n1=03&n1=07 → 03."""
    direccion = "n1=03&n1=07&n2=08&n3=11&n4=15&n5=28&n6=42&desde=2020-01-01&desde=hoy"
    consulta = leer_consulta(QueryDict(direccion))
    assert consulta.numeros[0] == 3 and consulta.desde == date(2020, 1, 1)


def test_n7_y_desconocidos_se_ignoran():
    """[006] RN-08, casos límite: n7 no existe para el formulario."""
    consulta = leer_consulta({**SEIS, "n7": "44", "orden": "x"})
    assert consulta.numeros == (3, 7, 11, 15, 28, 42)


@pytest.mark.parametrize(("pagina", "esperada"), [("2", "2"), ("abc", "abc"), ("0", "0")])
def test_pagina_sin_validar(pagina, esperada):
    """[006] R-05, AC-5.4: la normaliza ``paginar``, nunca es un error."""
    assert leer_consulta({**SEIS, "pagina": pagina}).pagina == esperada


def test_sin_pagina():
    assert leer_consulta(SEIS).pagina == ""


# --- [006] T015: ``simular`` para HU-01 (R-06, data-model §§ 4 y 5) ------------------------------

PS, LS, RV, SS, PE = ORDEN_MODALIDADES
C = frozenset({3, 7, 11, 15, 28, 42})
SEIS_ACIERTOS = set(C)
CINCO_ACIERTOS = {3, 7, 11, 15, 28, 1}
CUATRO_ACIERTOS = {3, 7, 11, 15, 1, 2}
TRES_ACIERTOS = {3, 7, 11, 1, 2, 4}
NINGUNO = {0, 1, 2, 4, 5, 6}
ENERO_5, ENERO_12 = date(2025, 1, 5), date(2025, 1, 12)


def _sorteo(numero: int, fecha: date, numeros: dict, importes: dict | None = None):
    """Sorteo publicado con solo las modalidades de ``numeros``; ``importes``:
    ``{modalidad: {codigo: "1000.00"}}`` (premios publicados con un ganador)."""
    premios = {
        m: BloquePremiosVista(
            EstadoBloque.PUBLICADO,
            tuple(
                CategoriaPublicada(c, ganadores=1, importe_individual=Decimal(v))
                for c, v in categorias.items()
            ),
        )
        for m, categorias in (importes or {}).items()
    }
    datos = DatosConcurso(
        fecha_sorteo=fecha,
        modalidades=frozenset(numeros),
        numeros={
            m: BloqueNumerosVista(EstadoBloque.PUBLICADO, frozenset(v)) for m, v in numeros.items()
        },
        premios=premios,
    )
    return SorteoPublico(numero=numero, fecha=fecha, datos=datos)


def _varios():
    """Cinco premios en tres sorteos, entregados desordenados (AC-1.3)."""
    s100 = _sorteo(
        100, ENERO_5, {PS: CUATRO_ACIERTOS, RV: SEIS_ACIERTOS}, {RV: {"UNICO": "5000.00"}}
    )
    s101 = _sorteo(101, ENERO_12, {PS: SEIS_ACIERTOS}, {PS: {"PRIMER": "1000.00"}})
    s102 = _sorteo(102, ENERO_12, {LS: CINCO_ACIERTOS, PS: CINCO_ACIERTOS})
    return [s100, s101, s102]


def test_solo_los_con_premio_forman_el_listado():
    """[006] RN-03: 3 aciertos en La Segunda o 5 en Revancha no dan renglón."""
    sorteo = _sorteo(
        200,
        ENERO_5,
        {PS: CUATRO_ACIERTOS, LS: TRES_ACIERTOS, RV: CINCO_ACIERTOS},
        {PS: {"TERCER": "1500.50"}},
    )
    simulacion = simular(C, [sorteo])
    assert simulacion.premios == (
        PremioSimulado(
            concurso=200,
            fecha=ENERO_5,
            modalidad=PS,
            aciertos=4,
            categoria="Tercer Premio",
            importe=Decimal("1500.50"),
            importe_pendiente=False,
            en_revision=False,
        ),
    )
    assert simulacion.total_premios == 1


def test_orden_fecha_y_numero_descendentes_y_modalidad():
    """[006] AC-1.3, FR-009: más reciente primero; dentro del sorteo, ORDEN_MODALIDADES."""
    simulacion = simular(C, _varios())
    assert [(p.concurso, p.modalidad) for p in simulacion.premios] == [
        (102, PS),
        (102, LS),
        (101, PS),
        (100, PS),
        (100, RV),
    ]


def test_premios_por_modalidad_solo_con_premios_en_orden():
    """[006] FR-007: Siempre Sale y Premio Extra no figuran porque no tienen premios."""
    simulacion = simular(C, _varios())
    assert simulacion.premios_por_modalidad == ((PS, 3), (LS, 1), (RV, 1))
    assert simulacion.total_premios == 5


def test_sorteos_considerados_son_los_recibidos():
    """[006] AC-1.1, FR-004: un sorteo sin premios también se considera."""
    sin_premio = _sorteo(103, ENERO_12, {PS: NINGUNO})
    assert simular(C, [*_varios(), sin_premio]).sorteos_considerados == 4


@pytest.mark.parametrize(
    ("desde", "hasta", "periodo"),
    [
        (None, None, (ENERO_5, ENERO_12)),  # AC-4.3: del primero al último considerado
        (date(2020, 1, 1), date(2025, 12, 31), (date(2020, 1, 1), date(2025, 12, 31))),
        (date(2020, 1, 1), None, (date(2020, 1, 1), ENERO_12)),  # AC-4.2
        (None, date(2025, 12, 31), (ENERO_5, date(2025, 12, 31))),
    ],
)
def test_periodo_pedido_o_el_de_los_sorteos(desde, hasta, periodo):
    """[006] AC-4.2, AC-4.3, data-model § 4."""
    simulacion = simular(C, _varios(), desde, hasta)
    assert (simulacion.periodo_desde, simulacion.periodo_hasta) == periodo


def test_combinacion_ordenada():
    """[006] AC-5.6: de menor a mayor, cualquiera sea el orden de ingreso."""
    assert simular(frozenset({42, 7, 15, 3, 28, 11}), []).combinacion_ordenada == (
        3,
        7,
        11,
        15,
        28,
        42,
    )


def test_sin_premios_con_sorteos_considerados():
    """[006] AC-1.5."""
    simulacion = simular(C, [_sorteo(300, ENERO_5, {PS: NINGUNO, LS: TRES_ACIERTOS})])
    assert simulacion.sorteos_considerados == 1
    assert simulacion.premios == () and simulacion.premios_por_modalidad == ()
    assert simulacion.sin_premios and not simulacion.sin_informacion


def test_sin_sorteos():
    """[006] AC-1.9, AC-4.4: 0 sorteos considerados; sin período pedido, período ``None``."""
    simulacion = simular(C, [])
    assert simulacion.sorteos_considerados == 0
    assert (simulacion.periodo_desde, simulacion.periodo_hasta) == (None, None)
    assert simulacion.sin_informacion and not simulacion.sin_premios
    pedido = simular(C, [], date(2020, 1, 1), date(2020, 12, 31))
    assert (pedido.periodo_desde, pedido.periodo_hasta) == (date(2020, 1, 1), date(2020, 12, 31))


def test_importes_en_decimal_y_nunca_sumados():
    """[006] RN-04: importes individuales en ``Decimal``; ningún campo suma importes."""
    simulacion = simular(C, _varios())
    importes = {(p.concurso, p.modalidad): p.importe for p in simulacion.premios}
    assert importes[(101, PS)] == Decimal("1000.00")
    assert importes[(100, RV)] == Decimal("5000.00")
    assert all(isinstance(i, Decimal) for i in importes.values() if i is not None)
    # Sin premios publicados, el importe queda pendiente ([001] RN-27).
    assert importes[(102, PS)] is None
    assert next(p for p in simulacion.premios if p.concurso == 102).importe_pendiente
    nombres = {f.name for f in fields(Simulacion)} | {
        n for n in dir(Simulacion) if not n.startswith("_")
    }
    assert not {n for n in nombres if "importe" in n or "suma" in n or "monto" in n}


# --- [006] T028: reglas de HU-02 en ``simular`` (data-model § 5, R-06) ---------------------------

PUB, REV, BORR = EstadoBloque.PUBLICADO, EstadoBloque.EN_REVISION, EstadoBloque.BORRADOR
SIN_PUBLICAR = BloquePremiosVista(EstadoBloque.SIN_CARGAR)
# Extracciones fijas: cada combinación de abajo cae en una regla distinta.
N_PS, N_LS, N_RV, N_SS = (
    {1, 2, 3, 4, 5, 6},
    {7, 8, 9, 10, 11, 12},
    {13, 14, 15, 16, 17, 18},
    {19, 20, 21, 22, 23, 24},
)


def _cat(codigo, ganadores=1, importe="1000.00"):
    return CategoriaPublicada(
        codigo,
        ganadores=ganadores,
        importe_individual=None if importe is None else Decimal(importe),
    )


def _premios(*categorias, ganadora=None, estado=PUB, sin_ganadores=False):
    return BloquePremiosVista(estado, tuple(categorias), ganadora, sin_ganadores)


def _publicado(numero, fecha, numeros: dict, premios: dict | None = None):
    """Sorteo con bloques de números en el estado dado (``set`` = publicado) y premios tal cual."""
    datos = DatosConcurso(
        fecha_sorteo=fecha,
        modalidades=frozenset(numeros) | ({PE} if {PS, LS, RV} <= set(numeros) else set()),
        numeros={
            m: v if isinstance(v, BloqueNumerosVista) else BloqueNumerosVista(PUB, frozenset(v))
            for m, v in numeros.items()
        },
        premios=premios or {},
    )
    return SorteoPublico(numero=numero, fecha=fecha, datos=datos)


def _completos():
    return {PS: N_PS, LS: N_LS, RV: N_RV, SS: N_SS}


def _todos_los_premios(cambios: dict | None = None):
    """Premios publicados de las cinco modalidades, con un ganador y $ 1.000,00 por categoría."""
    premios = {
        PS: _premios(_cat("PRIMER"), _cat("SEGUNDO"), _cat("TERCER")),
        LS: _premios(_cat("PRIMER"), _cat("SEGUNDO"), _cat("TERCER")),
        RV: _premios(_cat("UNICO")),
        SS: _premios(_cat("GANADORA"), ganadora=5),
        PE: _premios(_cat("GANADORA"), ganadora=6),
    }
    return {**premios, **(cambios or {})}


@pytest.mark.parametrize(
    "categoria",
    [_cat("PRIMER", ganadores=0, importe="0"), _cat("PRIMER", ganadores=0, importe=None)],
)
def test_categoria_vacante_sin_renglon_ni_conteo(categoria):
    """[006] RN-12, AC-2.14: 6 aciertos en una categoría con 0 ganadores publicados."""
    sorteo = _publicado(1, ENERO_5, {PS: N_PS}, {PS: _premios(categoria)})
    simulacion = simular(frozenset(N_PS), [sorteo])
    assert simulacion.premios == () and simulacion.premios_por_modalidad == ()
    assert simulacion.pendientes_determinacion == 0 and simulacion.sin_premios


def test_importe_individual_cero_sin_renglon():
    """[006] RN-12, AC-2.14: importe individual publicado $ 0,00, aunque no diga ganadores."""
    sorteo = _publicado(1, ENERO_5, {RV: N_RV}, {RV: _premios(_cat("UNICO", None, "0.00"))})
    assert simular(frozenset(N_RV), [sorteo]).premios == ()


def test_vacante_no_oculta_el_premio_de_otra_modalidad():
    """[006] RN-12, AC-2.4: solo se descarta la categoría vacante."""
    premios = {PS: _premios(_cat("PRIMER", 0, "0")), SS: _premios(_cat("GANADORA"), ganadora=6)}
    sorteo = _publicado(1, ENERO_5, {PS: N_PS, SS: N_PS}, premios)
    simulacion = simular(frozenset(N_PS), [sorteo])
    assert [p.modalidad for p in simulacion.premios] == [SS]
    assert simulacion.premios_por_modalidad == ((SS, 1),)


def test_importe_no_disponible_con_premios_publicados():
    """[006] AC-2.5, [001] RN-27: ganadores "no disponible" e importe sin publicar → renglón
    con "Información de premios pendiente de publicación", sin importe."""
    sorteo = _publicado(1, ENERO_5, {PS: N_PS}, {PS: _premios(_cat("PRIMER", None, None))})
    (premio,) = simular(frozenset(N_PS), [sorteo]).premios
    assert (premio.importe, premio.importe_pendiente) == (None, True)


@pytest.mark.parametrize("premios", [{}, {PS: _premios(estado=BORR)}])
def test_premios_sin_publicar_renglon_pendiente(premios):
    """[006] AC-2.5: sin información de premios publicada no consta que sea vacante."""
    sorteo = _publicado(1, ENERO_5, {PS: N_PS}, premios)
    (premio,) = simular(frozenset(N_PS), [sorteo]).premios
    assert (premio.categoria, premio.importe, premio.importe_pendiente) == (
        "Primer Premio",
        None,
        True,
    )


def test_pendientes_de_determinacion_se_cuentan_sin_renglon():
    """[006] RN-13, AC-2.12: Siempre Sale sin categoría ganadora publicada y menos de 6
    aciertos, en dos sorteos → 2 pendientes, sin renglón."""
    sorteos = [
        _publicado(1, ENERO_5, {SS: N_SS}),
        _publicado(2, ENERO_12, {SS: N_SS}, {SS: _premios(_cat("GANADORA"))}),
    ]
    simulacion = simular(frozenset({19, 20, 21, 22, 23, 40}), sorteos)
    assert simulacion.premios == ()
    assert simulacion.pendientes_determinacion == 2


def test_pendiente_por_superar_la_categoria_ganadora():
    """[006] RN-13, AC-2.12, [001] RN-31 e: 6 aciertos en Premio Extra con ganadora de 5."""
    premios = {PE: _premios(_cat("GANADORA"), ganadora=5)}
    sorteo = _publicado(1, ENERO_5, {PS: N_PS, LS: N_LS, RV: N_RV}, premios)
    simulacion = simular(frozenset({1, 2, 7, 8, 13, 14}), [sorteo])
    assert simulacion.premios == () and simulacion.pendientes_determinacion == 1


def test_en_revision_lleva_el_aviso():
    """[006] RN-05, AC-2.7: modalidad publicada "En revisión" → renglón con el aviso."""
    numeros = {RV: BloqueNumerosVista(REV, frozenset(N_RV)), PS: N_PS}
    sorteo = _publicado(1, ENERO_5, numeros, {RV: _premios(_cat("UNICO"))})
    (premio,) = simular(frozenset(N_RV), [sorteo]).premios
    assert (premio.modalidad, premio.en_revision, premio.importe) == (RV, True, Decimal("1000"))


def test_premio_extra_excluido_se_ignora():
    """[006] AC-2.10, [001] RN-53: 6 aciertos en Revancha → solo el renglón de Revancha."""
    sorteo = _publicado(1, ENERO_5, _completos(), _todos_los_premios())
    simulacion = simular(frozenset(N_RV), [sorteo])
    assert [p.modalidad for p in simulacion.premios] == [RV]
    assert simulacion.pendientes_determinacion == 0


def test_premio_extra_sin_sus_tres_extracciones_no_aporta():
    """[006] AC-2.8, RN-06: La Segunda en Borrador → ni renglón ni pendiente de Premio Extra."""
    numeros = {**_completos(), LS: BloqueNumerosVista(BORR)}
    sorteo = _publicado(1, ENERO_5, numeros, _todos_los_premios())
    simulacion = simular(frozenset({1, 2, 3, 7, 8, 9}), [sorteo])
    assert simulacion.premios == () and simulacion.pendientes_determinacion == 0


# Prueba de coherencia SC-002: la simulación y la comparación de una jugada dicen lo mismo.

COMBINACIONES_SC002 = [
    frozenset(N_PS),  # AC-2.1, AC-2.10 (Premio Extra excluido)
    frozenset({13, 14, 15, 16, 17, 40}),  # AC-2.2: 5 en Revancha
    frozenset({1, 2, 3, 7, 8, 9}),  # AC-2.3 (3 + 3) y AC-2.9 (6 en el conjunto)
    frozenset({1, 2, 3, 4, 5, 30}),  # AC-2.4 con extracciones que comparten números
    frozenset(N_SS),  # AC-2.11 (6 en Siempre Sale)
    frozenset({19, 20, 21, 22, 23, 41}),  # AC-2.11 / AC-2.12 (5 en Siempre Sale)
    frozenset(N_RV),  # AC-2.10
    frozenset({1, 2, 3, 4, 41, 42}),  # Tercer Premio
    frozenset(N_LS),  # 6 en La Segunda
    frozenset({1, 2, 7, 8, 13, 14}),  # 6 en el conjunto del Premio Extra
    frozenset({40, 41, 42, 43, 44, 45}),  # nada
]


def _sorteos_sc002():
    anio_2015, anio_2025 = date(2015, 3, 1), date(2025, 3, 2)
    vacantes = _todos_los_premios()
    vacantes[PS] = _premios(_cat("PRIMER", 0, "0"), _cat("SEGUNDO", None, "0"), _cat("TERCER"))
    vacantes[RV] = _premios(_cat("UNICO", None, None))  # AC-2.5
    vacantes[LS] = _premios(_cat("PRIMER", 0, None), _cat("SEGUNDO"), _cat("TERCER"))
    return [
        _publicado(1, anio_2015, _completos(), _todos_los_premios()),  # AC-2.1
        _publicado(
            2, anio_2025, {**_completos(), LS: BloqueNumerosVista(BORR)}, _todos_los_premios()
        ),  # AC-2.6, AC-2.8
        _publicado(
            3,
            anio_2025,
            {**_completos(), RV: BloqueNumerosVista(REV, frozenset(N_RV))},
            _todos_los_premios(),
        ),  # AC-2.7
        _publicado(4, anio_2015, _completos()),  # AC-2.5, AC-2.12: premios sin publicar
        _publicado(5, anio_2025, _completos(), vacantes),  # AC-2.14
        _publicado(
            6, anio_2025, {**_completos(), LS: {1, 2, 3, 4, 5, 40}}, _todos_los_premios()
        ),  # AC-2.4
        _publicado(7, anio_2015, {PS: N_PS, LS: N_LS}, _todos_los_premios()),  # AC-2.13
        _publicado(
            8,
            anio_2025,
            _completos(),
            _todos_los_premios(
                {
                    SS: _premios(_cat("GANADORA"), ganadora=6),
                    PE: _premios(_cat("GANADORA"), sin_ganadores=True),
                }
            ),
        ),  # AC-2.11 (ganadora de 6), AC-2.12 (superada)
    ]


def _vacante(r, datos) -> bool:
    """data-model § 5: con premios publicados, 0 ganadores o importe individual $ 0,00."""
    premios = datos.bloque_premios(r.modalidad)
    cat = premios.categoria(r.codigo_categoria) if premios.estado.publicado else None
    return cat is not None and (cat.ganadores == 0 or cat.importe_individual == 0)


def test_coherencia_con_la_comparacion_de_una_jugada():
    """[006] SC-002, RN-02, AC-2.1 a AC-2.14: cada renglón coincide en modalidad, aciertos,
    categoría, importe e ``importe_pendiente`` con ``comparar_jugada``; todo ``CON_PREMIO`` no
    vacante tiene su renglón y todo ``PENDIENTE_DETERMINACION`` se cuenta."""
    from dominio.comparacion import ResultadoPremio, comparar_jugada

    pares = 0
    vistos = set()
    for combinacion in COMBINACIONES_SC002:
        for sorteo in _sorteos_sc002():
            pares += 1
            resultados = comparar_jugada(combinacion, sorteo.datos)
            simulacion = simular(combinacion, [sorteo])
            esperados = []
            for r in resultados:
                if r.resultado_premio is ResultadoPremio.CON_PREMIO:
                    vistos.add("vacante" if _vacante(r, sorteo.datos) else "premio")
                    if not _vacante(r, sorteo.datos):
                        esperados.append(r)
                        vistos.add("pendiente_importe" * r.importe_pendiente)
                elif r.excluida_por is not None:
                    vistos.add("excluida")
            assert [
                (p.modalidad, p.aciertos, p.categoria, p.importe, p.importe_pendiente)
                for p in simulacion.premios
            ] == [
                (r.modalidad, r.aciertos, r.categoria, r.importe, r.importe_pendiente)
                for r in esperados
            ], (sorted(combinacion), sorteo.numero)
            pendientes = sum(
                r.resultado_premio is ResultadoPremio.PENDIENTE_DETERMINACION for r in resultados
            )
            assert simulacion.pendientes_determinacion == pendientes
            vistos.add("pendiente" if pendientes else "")
            vistos |= {"revision" for p in simulacion.premios if p.en_revision}
    assert pares >= 30
    assert {"premio", "vacante", "pendiente_importe", "excluida", "pendiente", "revision"} <= vistos
