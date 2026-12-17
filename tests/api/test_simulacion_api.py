"""[006] contracts/api.md § 4: ``GET /api/v1/simulacion/`` para HU-01 (R-09).

Pública (nivel P), la misma respuesta con o sin sesión (AC-1.1, AC-1.8), sin escrituras (RN-09,
SC-008); importes como cadena decimal y fechas ``AAAA-MM-DD`` ([003] contracts/api.md § 1).
"""

from datetime import date, timedelta

import pytest

from dominio.mensajes import mensaje
from dominio.tipos import Modalidad
from jugadas.models import Jugada
from tests.fabricas import cargar_numeros, cargar_premios, crear_concurso

pytestmark = pytest.mark.django_db

API = "/api/v1/simulacion/"
PS, LS, RV = Modalidad.PRIMER_SORTEO, Modalidad.LA_SEGUNDA, Modalidad.REVANCHA
COMBINACION = {"n1": "42", "n2": "07", "n3": "15", "n4": "3", "n5": "28", "n6": "11"}
C = frozenset({3, 7, 11, 15, 28, 42})


@pytest.fixture
def sorteos(db):
    """Dos sorteos de 2025: 6 aciertos en Revancha con importe publicado (AC-1.2) y 4 aciertos en
    el Primer Sorteo sin premios publicados."""
    s3200 = crear_concurso(3200, date(2025, 10, 12), modalidades=[PS, LS, RV])
    cargar_numeros(s3200, PS, {1, 2, 4, 5, 6, 8})
    cargar_numeros(s3200, LS, {1, 2, 4, 5, 6, 8})
    cargar_numeros(s3200, RV, C)
    cargar_premios(s3200, RV, {"UNICO": {"ganadores": 1, "importe_individual": "1234.56"}})
    s3100 = crear_concurso(3100, date(2025, 3, 2), modalidades=[PS])
    cargar_numeros(s3100, PS, {3, 7, 11, 15, 1, 2})


def test_sin_combinacion_todo_en_null(visitante, sorteos):
    """[006] AC-1.10: sin n1…n6, ni consulta, ni resumen, ni premios (aunque haya período)."""
    for parametros in ({}, {"desde": "2025-01-01", "pagina": "2"}):
        respuesta = visitante.get(API, parametros)
        assert respuesta.status_code == 200
        assert respuesta.json() == {"consulta": None, "resumen": None, "premios": None}


def test_combinacion_valida_con_el_esquema_del_contrato(visitante, sorteos):
    """[006] AC-1.1, AC-1.2, AC-1.3, AC-4.3, contracts/api.md § 2."""
    respuesta = visitante.get(API, COMBINACION)
    assert respuesta.status_code == 200
    assert respuesta["Cache-Control"] == "no-cache"
    datos = respuesta.json()
    assert datos["consulta"] == {
        "numeros": [42, 7, 15, 3, 28, 11],
        "combinacion": [3, 7, 11, 15, 28, 42],
        "desde": None,
        "hasta": None,
    }
    assert datos["resumen"] == {
        "periodo_desde": "2025-03-02",
        "periodo_hasta": "2025-10-12",
        "sorteos_considerados": 2,
        "total_premios": 2,
        "premios_por_modalidad": [
            {"modalidad": "PRIMER_SORTEO", "modalidad_nombre": "TRADICIONAL", "cantidad": 1},
            {"modalidad": "REVANCHA", "modalidad_nombre": "REVANCHA", "cantidad": 1},
        ],
        "pendientes_determinacion": 0,
    }
    assert datos["premios"] == {
        "elementos": [
            {
                "concurso": 3200,
                "fecha": "2025-10-12",
                "modalidad": "REVANCHA",
                "modalidad_nombre": "REVANCHA",
                "aciertos": 6,
                "categoria": "Premio Revancha",
                "importe": "1234.56",
                "importe_pendiente": False,
                "en_revision": False,
            },
            {
                "concurso": 3100,
                "fecha": "2025-03-02",
                "modalidad": "PRIMER_SORTEO",
                "modalidad_nombre": "TRADICIONAL",
                "aciertos": 4,
                "categoria": "Tercer Premio",
                "importe": None,
                "importe_pendiente": True,
                "en_revision": False,
            },
        ],
        "pagina": 1,
        "paginas": 1,
        "total": 2,
        "desde": 1,
        "hasta": 2,
    }


def test_periodo_pedido(visitante, sorteos):
    """[006] AC-4.1, contracts/api.md § 2: ``consulta.desde``/``hasta`` en ``AAAA-MM-DD``."""
    datos = visitante.get(API, {**COMBINACION, "desde": "01/06/2025", "hasta": "2025-12-31"})
    datos = datos.json()
    assert (datos["consulta"]["desde"], datos["consulta"]["hasta"]) == ("2025-06-01", "2025-12-31")
    assert datos["resumen"]["periodo_desde"] == "2025-06-01"
    assert datos["resumen"]["sorteos_considerados"] == 1
    assert [p["concurso"] for p in datos["premios"]["elementos"]] == [3200]


def test_sin_sorteos_publicados(visitante):
    """[006] AC-1.9: 0 sorteos considerados, sin renglones."""
    datos = visitante.get(API, COMBINACION).json()
    assert datos["resumen"]["sorteos_considerados"] == 0
    assert (datos["resumen"]["periodo_desde"], datos["resumen"]["periodo_hasta"]) == (None, None)
    assert datos["premios"] == {
        "elementos": [],
        "pagina": 1,
        "paginas": 1,
        "total": 0,
        "desde": 0,
        "hasta": 0,
    }


def test_misma_respuesta_con_y_sin_sesion(visitante, usuario, administrador, sorteos):
    """[006] AC-1.1, AC-1.8, RN-01: visitante, usuario y administrador ven lo mismo."""
    respuestas = [c.get(API, COMBINACION) for c in (visitante, usuario, administrador)]
    assert {r.status_code for r in respuestas} == {200}
    assert respuestas[0].json() == respuestas[1].json() == respuestas[2].json()


def test_simular_con_sesion_no_crea_jugadas(usuario, sorteos):
    """[006] SC-008, RN-09: la simulación no guarda nada."""
    antes = Jugada.objects.count()
    assert usuario.get(API, COMBINACION).status_code == 200
    assert Jugada.objects.count() == antes


# --- [006] T029: reglas de HU-02 con el escenario de T014 (quickstart § 3.B) ---------------------


@pytest.fixture
def escenario_006(db):
    """Los sorteos de ``preparar_e2e._sorteos_006`` (T014), uno por regla de HU-02."""
    from quini6.management.commands import preparar_e2e
    from tests.fabricas import crear_usuario

    preparar_e2e.Command()._sorteos_006(crear_usuario("usuaria@e2e.local"))
    return preparar_e2e.SORTEOS_006


def _simular_caso(cliente, escenario, clave: str) -> dict:
    """Simula la combinación del caso con el período acotado al día de su sorteo."""
    from resultados.models import Concurso

    numero, combinacion = escenario[clave]
    dia = Concurso.objects.get(numero=numero).fecha_sorteo.isoformat()
    parametros = {f"n{k}": str(n) for k, n in enumerate(combinacion, start=1)}
    respuesta = cliente.get(API, {**parametros, "desde": dia, "hasta": dia})
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["resumen"]["sorteos_considerados"] == 1, clave
    assert {p["concurso"] for p in datos["premios"]["elementos"]} <= {numero}
    return datos


def _renglones(datos) -> list[tuple]:
    return [
        (p["modalidad"], p["aciertos"], p["categoria"], p["importe"], p["importe_pendiente"])
        for p in datos["premios"]["elementos"]
    ]


def test_hu02_primer_premio_en_2015(visitante, escenario_006):
    """[006] AC-2.1, RN-11: "Primer Premio" con su importe, no "pendiente de determinación"."""
    datos = _simular_caso(visitante, escenario_006, "primer_premio_2015")
    assert _renglones(datos) == [("PRIMER_SORTEO", 6, "Primer Premio", "250000000.00", False)]
    assert datos["resumen"]["pendientes_determinacion"] == 0


def test_hu02_un_renglon_por_modalidad_con_premio(visitante, escenario_006):
    """[006] AC-2.4, [001] RN-54."""
    datos = _simular_caso(visitante, escenario_006, "dos_modalidades")
    assert _renglones(datos) == [
        ("PRIMER_SORTEO", 4, "Tercer Premio", "9500.00", False),
        ("LA_SEGUNDA", 5, "Segundo Premio", "1250000.00", False),
    ]
    assert datos["resumen"]["total_premios"] == 2


@pytest.mark.parametrize(
    "clave",
    [
        "revancha_cinco",  # AC-2.2
        "tres_mas_tres",  # AC-2.3
        "borrador",  # AC-2.6, RN-01
        "extra_incompleto",  # AC-2.8, RN-06
        "siempre_sale_ganadora_seis",  # AC-2.11
        "vacante",  # AC-2.14, RN-12
    ],
)
def test_hu02_sin_renglon_ni_pendiente(visitante, escenario_006, clave):
    """[006] AC-2.2, AC-2.3, AC-2.6, AC-2.8, AC-2.11, AC-2.14: el sorteo no aporta renglones ni
    se cuenta en el resumen."""
    datos = _simular_caso(visitante, escenario_006, clave)
    assert datos["premios"]["elementos"] == []
    assert datos["resumen"]["total_premios"] == 0
    assert datos["resumen"]["premios_por_modalidad"] == []
    assert datos["resumen"]["pendientes_determinacion"] == 0


def test_hu02_importe_pendiente(visitante, escenario_006):
    """[006] AC-2.5, [001] RN-27: sin importe individual publicado, ningún importe estimado."""
    datos = _simular_caso(visitante, escenario_006, "importe_pendiente")
    assert _renglones(datos) == [
        ("PRIMER_SORTEO", 6, "Primer Premio", None, True),
        ("LA_SEGUNDA", 4, "Tercer Premio", None, True),
    ]


def test_hu02_en_revision(visitante, escenario_006):
    """[006] AC-2.7, RN-05: valores publicados con ``en_revision``."""
    (premio,) = _simular_caso(visitante, escenario_006, "en_revision")["premios"]["elementos"]
    assert (premio["categoria"], premio["importe"], premio["en_revision"]) == (
        "Primer Premio",
        "250000000.00",
        True,
    )


def test_hu02_premio_extra(visitante, escenario_006):
    """[006] AC-2.9 (seis repartidos en el conjunto) y AC-2.10 (excluido por 6 en Revancha)."""
    datos = _simular_caso(visitante, escenario_006, "extra_repartido")
    assert _renglones(datos) == [
        ("PREMIO_EXTRA", 6, "POZO EXTRA (6 aciertos)", "4500000.00", False)
    ]
    datos = _simular_caso(visitante, escenario_006, "revancha_con_extra")
    assert _renglones(datos) == [("REVANCHA", 6, "Premio Revancha", "80000000.00", False)]


def test_hu02_siempre_sale_ganadora_de_cinco(visitante, escenario_006):
    """[006] AC-2.11, [001] RN-52 b."""
    datos = _simular_caso(visitante, escenario_006, "siempre_sale_cinco")
    assert _renglones(datos) == [
        ("SIEMPRE_SALE", 5, "SIEMPRE SALE (5 aciertos)", "4500000.00", False)
    ]


def test_hu02_pendientes_de_determinacion(visitante, escenario_006):
    """[006] AC-2.12, RN-13: sin renglón y contado en ``pendientes_determinacion``."""
    datos = _simular_caso(visitante, escenario_006, "siempre_sale_sin_ganadora")
    assert datos["premios"]["elementos"] == []
    assert datos["resumen"]["pendientes_determinacion"] == 1


# --- [006] T035: errores de HU-03 (422) y página normalizada (contracts/api.md §§ 3–4) ----------


@pytest.mark.parametrize(
    ("cambios", "campo", "codigo", "valores"),
    [
        ({"n3": ""}, "n3", "sim.falta_numero", {"n": 3}),  # AC-3.1
        ({"n3": None}, "n3", "sim.falta_numero", {"n": 3}),  # AC-3.1, AC-3.6: dirección recortada
        ({"n5": "7"}, "n5", "sim.repetido", {"nn": "07"}),  # AC-3.2: "7" repite el "07" de n2
        ({"n4": "46"}, "n4", "jugada.fuera_de_rango", {}),  # AC-3.3
        ({"n4": "abc"}, "n4", "jugada.fuera_de_rango", {}),
        ({"n4": "1.5"}, "n4", "jugada.fuera_de_rango", {}),
        ({"n4": "-1"}, "n4", "jugada.fuera_de_rango", {}),
        (
            {"desde": "2022-01-01", "hasta": "2021-12-31"},
            "hasta",
            "sim.periodo_invertido",
            {},
        ),  # AC-3.4, RN-07
        ({"desde": "31/02/2020"}, "desde", "fecha.inexistente", {"fecha": "31/02/2020"}),  # AC-3.5
        ({"hasta": "2020-02-31"}, "hasta", "fecha.inexistente", {"fecha": "31/02/2020"}),
        ({"desde": "ayer"}, "desde", "gral.fecha_invalida", {}),
    ],
)
def test_cada_error_con_su_campo_y_su_codigo(visitante, cambios, campo, codigo, valores):
    """[006] AC-3.1 a AC-3.5, AC-3.6, SC-004, contracts/api.md § 4: ``422`` con un error, su
    ``campo``, su ``codigo`` y el texto del catálogo; ``None`` quita el parámetro."""
    parametros = {k: v for k, v in {**COMBINACION, **cambios}.items() if v is not None}
    respuesta = visitante.get(API, parametros)
    assert respuesta.status_code == 422
    assert respuesta.json()["errores"] == [
        {"campo": campo, "codigo": codigo, "mensaje": mensaje(codigo, **valores)}
    ]


def test_varios_errores_en_la_misma_respuesta(visitante, sorteos):
    """[006] AC-3.1 a AC-3.4, contracts/api.md § 3: el ejemplo del contrato, exacto."""
    respuesta = visitante.get(
        API + "?n1=07&n2=7&n3=&n4=50&n5=28&n6=42&desde=2022-01-01&hasta=2021-12-31"
    )
    assert respuesta.status_code == 422
    assert respuesta.json() == {
        "type": "https://quini6.local/problemas/validacion",
        "title": "Datos inválidos",
        "status": 422,
        "detail": "Hay campos con errores.",
        "errores": [
            {
                "campo": "n2",
                "codigo": "sim.repetido",
                "mensaje": "El 07 ya está en la combinación",
            },
            {"campo": "n3", "codigo": "sim.falta_numero", "mensaje": "Falta el número 3"},
            {
                "campo": "n4",
                "codigo": "jugada.fuera_de_rango",
                "mensaje": "El número debe estar entre 00 y 45",
            },
            {
                "campo": "hasta",
                "codigo": "sim.periodo_invertido",
                "mensaje": "La fecha hasta no puede ser anterior a la fecha desde",
            },
        ],
    }


@pytest.fixture
def dos_paginas(db):
    """21 sorteos con un premio cada uno (4 aciertos en el Primer Sorteo): 2 páginas de 20."""
    for i in range(21):
        concurso = crear_concurso(3000 + i, date(2024, 1, 1) + timedelta(days=3 * i), [PS])
        cargar_numeros(concurso, PS, {3, 7, 11, 15, 1, 2})


@pytest.mark.parametrize(("pagina", "esperada"), [("0", 1), ("abc", 1), ("99", 2)])
def test_pagina_invalida_nunca_da_422(visitante, dos_paginas, pagina, esperada):
    """[006] AC-5.4, [005] AC-10.3, contracts/api.md § 1: página 0 o texto → la primera; mayor
    que la última → la última; siempre ``200``."""
    respuesta = visitante.get(API, {**COMBINACION, "pagina": pagina})
    assert respuesta.status_code == 200
    premios = respuesta.json()["premios"]
    assert (premios["pagina"], premios["paginas"], premios["total"]) == (esperada, 2, 21)


def test_pagina_invalida_no_agrega_errores(visitante):
    """[006] AC-5.4: con la combinación incompleta, el ``422`` informa solo la combinación."""
    respuesta = visitante.get(API, {**COMBINACION, "n3": "", "pagina": "abc"})
    assert respuesta.status_code == 422
    assert [e["campo"] for e in respuesta.json()["errores"]] == ["n3"]


# --- [006] T041: período de HU-04 (quickstart § 3.D) ---------------------------------------------

#: Sorteos entre 2015 y 2025 en los que ``C`` sale entera; 01/01/2020 y 31/12/2021 son extremos.
FECHAS_PERIODO = {
    3001: date(2015, 6, 1),
    3002: date(2019, 12, 31),
    3003: date(2020, 1, 1),
    3004: date(2021, 6, 15),
    3005: date(2021, 12, 31),
    3006: date(2022, 1, 1),
    3007: date(2025, 3, 2),
}


@pytest.fixture
def sorteos_periodo(db):
    for numero, fecha in FECHAS_PERIODO.items():
        cargar_numeros(crear_concurso(numero, fecha, [PS]), PS, C)


def _periodo(cliente, desde=None, hasta=None) -> dict:
    periodo = {k: v for k, v in {"desde": desde, "hasta": hasta}.items() if v is not None}
    respuesta = cliente.get(API, {**COMBINACION, **periodo})
    assert respuesta.status_code == 200
    return respuesta.json()


def _resumen_y_concursos(datos) -> tuple:
    r = datos["resumen"]
    concursos = sorted(p["concurso"] for p in datos["premios"]["elementos"])
    return r["periodo_desde"], r["periodo_hasta"], r["sorteos_considerados"], concursos


@pytest.mark.parametrize(
    ("desde", "hasta"),
    [("2020-01-01", "2021-12-31"), ("01/01/2020", "31/12/2021"), ("01/01/2020", "2021-12-31")],
)
def test_periodo_con_ambas_fechas(visitante, sorteos_periodo, desde, hasta):
    """[006] AC-4.1, AC-4.5, RN-07: solo los sorteos del período, con los dos extremos; las
    fechas en ``AAAA-MM-DD`` o ``dd/mm/aaaa`` y ``consulta`` en ``AAAA-MM-DD``."""
    datos = _periodo(visitante, desde, hasta)
    assert (datos["consulta"]["desde"], datos["consulta"]["hasta"]) == ("2020-01-01", "2021-12-31")
    assert _resumen_y_concursos(datos) == ("2020-01-01", "2021-12-31", 3, [3003, 3004, 3005])


def test_periodo_solo_desde_o_solo_hasta(visitante, sorteos_periodo):
    """[006] AC-4.2: solo "desde" → hasta el sorteo más reciente; solo "hasta" → desde el más
    antiguo (extremos incluidos, AC-4.5)."""
    assert _resumen_y_concursos(_periodo(visitante, desde="01/01/2020")) == (
        "2020-01-01",
        "2025-03-02",
        5,
        [3003, 3004, 3005, 3006, 3007],
    )
    assert _resumen_y_concursos(_periodo(visitante, hasta="2021-12-31")) == (
        "2015-06-01",
        "2021-12-31",
        5,
        [3001, 3002, 3003, 3004, 3005],
    )


def test_periodo_sin_sorteos(visitante, sorteos_periodo):
    """[006] AC-4.4: 0 sorteos considerados, sin renglones, con el período pedido."""
    datos = _periodo(visitante, "2023-01-01", "2023-12-31")
    assert _resumen_y_concursos(datos) == ("2023-01-01", "2023-12-31", 0, [])
    assert datos["resumen"]["total_premios"] == 0
    assert datos["premios"]["total"] == 0


def test_esquema_exportado_sin_campos_de_suma_de_importes():
    """[006] contracts/api.md § 4, RN-04, SC-006: ningún esquema de la simulación en
    ``contratos/openapi.json`` tiene una propiedad de suma de importes;
    si falta un esquema, falla."""
    import json

    from django.conf import settings

    ruta = settings.BASE_DIR / "contratos" / "openapi.json"
    esquemas = json.loads(ruta.read_text(encoding="utf-8"))["components"]["schemas"]
    nombres = (
        "SimulacionResultado",
        "ConsultaSimulada",
        "ResumenSimulacion",
        "PremiosModalidadSimulada",
        "PaginaPremiosSimulados",
        "PremioSimulado",
    )
    for nombre in nombres:
        propiedades = esquemas[nombre]["properties"]
        assert propiedades, nombre
        prohibidas = [
            p for p in propiedades if any(t in p for t in ("total_importe", "suma", "ganado"))
        ]
        assert prohibidas == [], nombre
