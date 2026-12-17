"""[006] R-03, RN-01, FR-004: ``resultados.consultas.datos_publicados`` lee solo lo publicado.

Un sorteo se considera si tiene números publicados en alguna modalidad aplicable; en ``datos``
nunca aparece un valor de Borrador u Observado (AC-2.6) y lo "En revisión" se ve con sus valores
publicados (AC-2.7). La cantidad de consultas no crece con la cantidad de sorteos.

T017: la vista ``/simulacion/`` sin sesión (AC-1.1), sin consulta (AC-1.10), sin premios (AC-1.5),
sin sorteos (AC-1.9), con la leyenda siempre (AC-1.6) y sin totales (AC-1.4).
"""

import re
from datetime import date, timedelta
from html.parser import HTMLParser
from urllib.parse import urlencode

import pytest

from dominio.extraccion.periodo import parsear_fecha
from dominio.mensajes import mensaje, mensaje_cantidad
from dominio.simulacion import CAMPOS_NUMEROS
from dominio.tipos import EstadoBloque, Modalidad
from quini6.management.commands.preparar_e2e import (
    COMBINACION_CON_PREMIOS,
    COMBINACION_SIN_PREMIOS,
)
from resultados.consultas import SorteoPublico, datos_publicados
from simulaciones.views import ROTULOS
from tests.contrato_mensajes import normalizar
from tests.fabricas import cargar_numeros, cargar_premios, crear_concurso, marcar_en_revision

pytestmark = pytest.mark.django_db

PS = Modalidad.PRIMER_SORTEO
LS = Modalidad.LA_SEGUNDA
RV = Modalidad.REVANCHA
SS = Modalidad.SIEMPRE_SALE
PE = Modalidad.PREMIO_EXTRA
NUMEROS = frozenset({1, 2, 3, 4, 5, 6})
OTROS = frozenset({7, 8, 9, 10, 11, 12})
FECHA = date(2025, 3, 2)


def _por_numero(desde=None, hasta=None) -> dict[int, SorteoPublico]:
    return {s.numero: s for s in datos_publicados(desde, hasta)}


def test_considera_solo_concursos_con_numeros_publicados():
    """[006] FR-004, data-model § 2: con solo premios publicados o solo números en Borrador,
    el concurso no se considera."""
    con_numeros = crear_concurso(1, FECHA)
    cargar_numeros(con_numeros, LS, NUMEROS)
    solo_premios = crear_concurso(2, FECHA)
    cargar_premios(solo_premios, PS, {"PRIMER": {"ganadores": 1}})
    solo_borrador = crear_concurso(3, FECHA)
    cargar_numeros(solo_borrador, PS, NUMEROS, estado="BORRADOR")
    crear_concurso(4, FECHA)

    sorteos = datos_publicados(None, None)

    assert [s.numero for s in sorteos] == [1]
    assert sorteos[0] == SorteoPublico(numero=1, fecha=FECHA, datos=sorteos[0].datos)
    assert sorteos[0].datos.modalidades == frozenset({PS, LS, RV, SS, PE})


def test_periodo_incluye_ambos_extremos():
    """[006] AC-4.5: ``desde`` y ``hasta`` incluyen ambos extremos; sin período, todo."""
    desde, hasta = date(2025, 3, 2), date(2025, 3, 9)
    fechas = {10: desde - timedelta(days=1), 11: desde, 12: hasta, 13: hasta + timedelta(days=1)}
    for numero, fecha in fechas.items():
        cargar_numeros(crear_concurso(numero, fecha), PS, NUMEROS)

    assert set(_por_numero(desde, hasta)) == {11, 12}
    assert set(_por_numero(desde, None)) == {11, 12, 13}
    assert set(_por_numero(None, hasta)) == {10, 11, 12}
    assert set(_por_numero()) == {10, 11, 12, 13}
    assert _por_numero()[11].fecha == desde


def test_borrador_y_observado_sin_valores():
    """[006] AC-2.6, RN-01: los bloques en Borrador u Observado salen sin números ni categorías."""
    concurso = crear_concurso(20, FECHA)
    cargar_numeros(concurso, PS, NUMEROS)
    cargar_numeros(concurso, LS, OTROS, estado="BORRADOR")
    cargar_numeros(concurso, RV, OTROS, estado="OBSERVADO")
    cargar_premios(concurso, PS, {"PRIMER": {"ganadores": 2}}, estado="BORRADOR")
    cargar_premios(concurso, LS, {"PRIMER": {"ganadores": 2}}, estado="OBSERVADO")

    datos = _por_numero()[20].datos

    assert datos.numeros[PS].numeros == NUMEROS
    assert datos.numeros[LS].numeros is None
    assert datos.numeros[RV].numeros is None
    assert not datos.numeros[LS].estado.publicado
    assert datos.premios[PS].categorias is None
    assert datos.premios[LS].categorias is None


def test_en_revision_con_valores_publicados():
    """[006] AC-2.7: lo "En revisión" se ve con sus valores publicados y su estado."""
    concurso = crear_concurso(30, FECHA)
    cargar_numeros(concurso, PS, NUMEROS)
    cargar_premios(concurso, PS, {"PRIMER": {"ganadores": 1, "importe_individual": "1000.00"}})
    marcar_en_revision(concurso, PS, "numeros", "Diferencia con el extracto")
    marcar_en_revision(concurso, PS, "premios", "Diferencia con el extracto")

    datos = _por_numero()[30].datos

    assert datos.numeros[PS].estado is EstadoBloque.EN_REVISION
    assert datos.numeros[PS].numeros == NUMEROS
    assert datos.premios[PS].estado is EstadoBloque.EN_REVISION
    assert datos.premios[PS].categoria("PRIMER").ganadores == 1


def test_correccion_en_borrador_deja_ver_lo_publicado():
    """[006] RN-01: una corrección en Borrador no reemplaza los valores publicados vigentes."""
    concurso = crear_concurso(40, FECHA)
    cargar_numeros(concurso, PS, NUMEROS)
    cargar_numeros(concurso, PS, OTROS, estado="BORRADOR", es_correccion=True)
    cargar_premios(concurso, PS, {"PRIMER": {"ganadores": 1}})
    cargar_premios(concurso, PS, {"PRIMER": {"ganadores": 9}}, estado="BORRADOR")

    datos = _por_numero()[40].datos

    assert datos.numeros[PS].estado is EstadoBloque.PUBLICADO
    assert datos.numeros[PS].numeros == NUMEROS
    assert datos.premios[PS].categoria("PRIMER").ganadores == 1


def _sorteos_completos(cantidad: int) -> None:
    for i in range(cantidad):
        concurso = crear_concurso(100 + i, FECHA + timedelta(days=3 * i))
        for modalidad in (PS, LS, RV, SS):
            cargar_numeros(concurso, modalidad, NUMEROS)
            cargar_premios(concurso, modalidad, {"PRIMER": {"ganadores": 0}})
        cargar_premios(concurso, PE, {"GANADORA": {"ganadores": 3}})


@pytest.mark.parametrize("cantidad", [3, 30])
def test_consultas_no_crecen_con_los_sorteos(cantidad, django_assert_max_num_queries):
    """[006] R-03, R-04: a lo sumo 4 consultas, sin importar cuántos sorteos haya."""
    _sorteos_completos(cantidad)

    with django_assert_max_num_queries(4):
        sorteos = datos_publicados(None, None)
        for sorteo in sorteos:
            assert sorteo.datos.premios[PE].categoria("GANADORA").ganadores == 3

    assert len(sorteos) == cantidad


# --- [006] T017: la vista /simulacion/ para HU-01 ------------------------------------------------
# Dibuja ``templates/simulaciones/index.html`` (T022) según ``ui/patrones.md`` § 5.6.

VISTA = "/simulacion/"
C = frozenset(COMBINACION_CON_PREMIOS)
SIN = COMBINACION_SIN_PREMIOS


def _direccion(combinacion) -> dict[str, str]:
    return {f"n{k}": f"{n:02d}" for k, n in enumerate(combinacion, start=1)}


def _principal(respuesta) -> str:
    """Texto visible de ``<main>`` (sin etiquetas ni espacios repetidos)."""
    html = respuesta.content.decode()
    main = re.search(r"<main\b.*?</main>", html, re.S)
    assert main, "no está el contenido principal"
    # html.parser y no una regex: las clases de Tailwind llevan ">" ("[&>:last-child]:mb-0").
    lector = HTMLParser()
    textos: list[str] = []
    lector.handle_data = textos.append
    lector.feed(main.group(0))
    lector.close()
    return normalizar(re.sub(r"\s+", " ", " ".join(textos)))


@pytest.fixture
def dos_sorteos(db):
    """Dos sorteos de 2025 en los que ``C`` tiene premio en Revancha y en el Primer Sorteo."""
    s1 = crear_concurso(3200, date(2025, 10, 12), modalidades=[PS, RV])
    cargar_numeros(s1, PS, {3, 7, 11, 15, 1, 2})
    cargar_premios(s1, PS, {"TERCER": {"ganadores": 9, "importe_individual": "1000.00"}})
    cargar_numeros(s1, RV, C)
    cargar_premios(s1, RV, {"UNICO": {"ganadores": 1, "importe_individual": "2000.00"}})
    s2 = crear_concurso(3100, date(2025, 3, 2), modalidades=[PS])
    cargar_numeros(s2, PS, {40, 41, 43, 44, 1, 2})


def test_vista_sin_sesion_responde_sin_pedir_ingresar(client, dos_sorteos):
    """[006] AC-1.1, Const. III: 200 sin redirigir a "Ingresar"."""
    respuesta = client.get(VISTA, _direccion(C))
    assert respuesta.status_code == 200
    texto = _principal(respuesta)
    assert mensaje("sim.resumen") in texto
    assert mensaje("sim.titulo_premios") in texto
    assert "N.º 3200" in texto


def test_vista_sin_consulta_solo_formulario_y_leyenda(client, dos_sorteos):
    """[006] AC-1.10: formulario y leyenda, sin resumen, listado ni errores."""
    respuesta = client.get(VISTA, {"desde": "2025-01-01"})
    assert respuesta.status_code == 200
    html = respuesta.content.decode()
    texto = _principal(respuesta)
    for k in range(1, 7):
        assert f'name="n{k}"' in html
        assert mensaje("sim.numero_n", n=k) in texto
    assert mensaje("sim.simular") in texto
    assert mensaje("sim.leyenda") in texto
    assert 'id="premios"' not in html
    assert mensaje("sim.dato_sorteos") not in texto
    assert mensaje("sim.errores_resumen") not in texto
    assert 'aria-invalid="true"' not in html


@pytest.mark.parametrize(
    ("parametros", "con_consulta"),
    [({}, False), ({"desde": "2025-01-01"}, False), ({"n1": "77"}, True), (None, True)],
)
def test_vista_otra_combinacion_y_foco_inicial(client, dos_sorteos, parametros, con_consulta):
    """16/12/2026 (ui/patrones.md § 5.6): con una consulta (válida o con errores), el enlace
    secundario "Simular otra combinación" a ``/simulacion/`` vacía, antes de "Simular"; sin
    consulta, no está y el formulario lleva ``data-foco-inicial`` (para ``simulacion.js``)."""
    html = client.get(VISTA, _direccion(C) if parametros is None else parametros).content.decode()
    enlace = re.search(r'<a href="/simulacion/" data-variante="secundario"[^>]*><span>([^<]*)',
                       html)
    assert (enlace is not None) == con_consulta
    assert ("data-foco-inicial" in html) != con_consulta
    assert "js/simulacion.js" in html
    if enlace:
        assert enlace.group(1) == mensaje("sim.otra_combinacion")
        simular = html.index(mensaje("sim.simular") + "</span></button>")
        assert html.index(enlace.group(0)) < simular


@pytest.mark.parametrize("periodo", [{"desde": "01/01/2020"}, {"hasta": "2021-12-31"}])
def test_vista_sin_consulta_fechas_vacias(client, dos_sorteos, periodo):
    """[006] AC-1.10: sin ``n1``…``n6`` no hay consulta y "Fecha desde"/"Fecha hasta" quedan
    vacías aunque la dirección traiga ``desde``/``hasta``."""
    entradas = _Formulario(client.get(VISTA, periodo).content.decode()).entradas
    assert entradas["desde"][1].get("value", "") == ""
    assert entradas["hasta"][1].get("value", "") == ""


def test_vista_combinacion_sin_premios(client, dos_sorteos):
    """[006] AC-1.5: mensaje con la cantidad de sorteos considerados, sin listado."""
    texto = _principal(client.get(VISTA, _direccion(SIN)))
    assert mensaje_cantidad("sim.sin_premios", 2) in texto
    assert mensaje("sim.col_categoria") not in texto


def test_vista_sin_sorteos_publicados(client, db):
    """[006] AC-1.9: mensaje de ausencia de información, sin listado."""
    texto = _principal(client.get(VISTA, _direccion(C)))
    assert mensaje("sim.sin_informacion") in texto
    assert mensaje("sim.col_categoria") not in texto


@pytest.mark.parametrize(
    "parametros", [{}, _direccion(C), _direccion(SIN), {**_direccion(C), "n2": "99"}]
)
def test_vista_leyenda_siempre(client, dos_sorteos, parametros):
    """[006] AC-1.6, RN-10: la leyenda sin consulta, con premios, sin premios y con errores."""
    assert mensaje("sim.leyenda") in _principal(client.get(VISTA, parametros))


def test_vista_sin_total_ni_suma_de_importes(client, dos_sorteos):
    """[006] AC-1.4, RN-04: los importes individuales sí; ningún total ni suma."""
    texto = _principal(client.get(VISTA, _direccion(C)))
    assert "$ 1.000,00" in texto and "$ 2.000,00" in texto
    assert "$ 3.000,00" not in texto
    assert "total" not in texto.lower() and "suma" not in texto.lower()


def test_vista_navegacion_marca_simulacion(client, db):
    """[006] R-08, T023: "Simulación" es la sección activa."""
    html = client.get(VISTA).content.decode()
    nav = re.search(r'<nav\b[^>]*id="nav-principal".*?</nav>', html, re.S)
    assert nav, "no está la navegación principal"
    activos = re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*aria-current="page"', nav.group(0))
    assert activos == [VISTA]


# --- [006] T029: la vista con las reglas de HU-02 y el escenario de T014 (quickstart § 3.B) ------


@pytest.fixture
def escenario_006(db):
    """Los sorteos de ``preparar_e2e._sorteos_006`` (T014), uno por regla de HU-02."""
    from quini6.management.commands import preparar_e2e
    from tests.fabricas import crear_usuario

    preparar_e2e.Command()._sorteos_006(crear_usuario("usuaria@e2e.local"))
    return preparar_e2e.SORTEOS_006


def _vista_caso(client, escenario, clave: str) -> str:
    """Texto de ``<main>`` al simular el caso con el período acotado al día de su sorteo."""
    from resultados.models import Concurso

    numero, combinacion = escenario[clave]
    dia = Concurso.objects.get(numero=numero).fecha_sorteo.isoformat()
    respuesta = client.get(VISTA, {**_direccion(combinacion), "desde": dia, "hasta": dia})
    assert respuesta.status_code == 200
    return _principal(respuesta)


def _pendientes_en(texto: str) -> bool:
    return any(mensaje_cantidad("sim.pendientes", n) in texto for n in (1, 2, 3))


def test_vista_hu02_un_renglon_por_modalidad(client, escenario_006):
    """[006] AC-2.4: un renglón por modalidad con premio; sin pendientes, sin la línea."""
    texto = _vista_caso(client, escenario_006, "dos_modalidades")
    assert texto.count("N.º 3242") == 2
    assert "Tercer Premio" in texto and "Segundo Premio" in texto
    assert "$ 9.500,00" in texto and "$ 1.250.000,00" in texto
    assert not _pendientes_en(texto)
    assert mensaje("rot.en_revision") not in texto


@pytest.mark.parametrize("clave", ["borrador", "extra_incompleto", "vacante"])
def test_vista_hu02_no_aportan(client, escenario_006, clave):
    """[006] AC-2.6, AC-2.8, AC-2.14: Borrador, Premio Extra incompleto y categoría vacante no
    dan renglón: "sin premios" en el único sorteo considerado."""
    texto = _vista_caso(client, escenario_006, clave)
    assert mensaje_cantidad("sim.sin_premios", 1) in texto
    assert mensaje("sim.col_categoria") not in texto
    assert not _pendientes_en(texto)


def test_vista_hu02_importe_pendiente(client, escenario_006):
    """[006] AC-2.5, [001] RN-27: el texto en lugar del importe, sin ningún importe estimado."""
    texto = _vista_caso(client, escenario_006, "importe_pendiente")
    assert texto.count(mensaje("rot.premios_pendientes")) == 2
    assert "$" not in texto


def test_vista_hu02_en_revision(client, escenario_006):
    """[006] AC-2.7, RN-05, FR-013: la insignia "Información en revisión" en el renglón (T033)."""
    texto = _vista_caso(client, escenario_006, "en_revision")
    assert "Primer Premio" in texto and "$ 250.000.000,00" in texto
    assert mensaje("rot.en_revision") in texto


def test_vista_hu02_linea_de_pendientes(client, escenario_006):
    """[006] AC-2.12, RN-13, FR-007: la línea ``sim.pendientes`` al pie del resumen (T033)."""
    texto = _vista_caso(client, escenario_006, "siempre_sale_sin_ganadora")
    assert mensaje_cantidad("sim.pendientes", 1) in texto
    assert mensaje_cantidad("sim.sin_premios", 1) in texto


@pytest.mark.parametrize(("sorteos", "texto"), [(1312, "1.312"), (1, None)])
def test_sin_premios_cantidad_con_separador_de_miles(monkeypatch, sorteos, texto):
    """[006] AC-1.5, NFR-005: la cantidad de ``sim.sin_premios`` en es-AR ("1.312"), como
    "Sorteos considerados"; con 1 sorteo, la gemela ``_uno`` (elegida por el número)."""
    from dominio.simulacion import Simulacion
    from quini6.tablas import paginar
    from simulaciones import views

    simulacion = Simulacion((3, 7, 11, 15, 28, 42), None, None, sorteos, (), ())
    monkeypatch.setattr(
        views, "simular_consulta", lambda _c: (simulacion, paginar([], "1", tamano=20))
    )
    vacio = views._resultado(None)["mensaje_vacio"]
    if texto:
        assert vacio == mensaje("sim.sin_premios", n=texto)
    else:
        assert vacio == mensaje("sim.sin_premios_uno")


# --- [006] T036: la vista con los errores de HU-03 (ui/patrones.md § 5.6, § 3.3) -----------------
# Dibuja ``templates/simulaciones/index.html`` (T038); "Fecha desde" y "Fecha hasta" son de T043.

_VACIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "wbr"}
_CIRCLE_X = {"m15 9-6 6", "m9 9 6 6"}  # trazos de templates/ui/iconos/circle-x.svg


class _Formulario(HTMLParser):
    """De ``<main>``: cada ``<input>`` por ``name`` (posición y atributos) y, por cada elemento con
    ``id`` o ``role="alert"``, su posición, su texto, sus enlaces y los trazos SVG que contiene."""

    def __init__(self, html: str):
        super().__init__()
        self.entradas: dict[str, tuple[int, dict]] = {}
        self.por_id: dict[str, dict] = {}
        self.alertas: list[dict] = []
        self._abiertos: list[tuple[str, list[dict]]] = []
        main = re.search(r"<main\b.*?</main>", html, re.S)
        assert main, "no está el contenido principal"
        self.main = main.group(0)
        self.feed(self.main)
        self.close()

    def _registros(self):
        return [r for _, registros in self._abiertos for r in registros]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        posicion = self.getpos()
        if tag == "input" and "name" in a:
            self.entradas[a["name"]] = (posicion, a)
        for r in self._registros():
            if tag == "a":
                r["enlaces"].append(a.get("href"))
            if tag == "path":
                r["trazos"].add(a.get("d"))
        nuevos = []
        if "id" in a:
            nuevos.append(self.por_id.setdefault(a["id"], self._registro(posicion)))
        if a.get("role") == "alert":
            self.alertas.append(self._registro(posicion))
            nuevos.append(self.alertas[-1])
        if tag not in _VACIOS:
            self._abiertos.append((tag, nuevos))

    def handle_endtag(self, tag):
        etiquetas = [t for t, _ in self._abiertos]
        if tag in etiquetas:
            del self._abiertos[len(etiquetas) - 1 - etiquetas[::-1].index(tag) :]

    def handle_data(self, data):
        for r in self._registros():
            r["texto"].append(data)

    @staticmethod
    def _registro(posicion) -> dict:
        return {"posicion": posicion, "texto": [], "enlaces": [], "trazos": set()}

    @staticmethod
    def texto(registro: dict) -> str:
        return normalizar(re.sub(r"\s+", " ", "".join(registro["texto"])).strip())

    def mensaje_de(self, nombre: str) -> dict | None:
        """El elemento de ``aria-describedby`` del campo que muestra un error (con circle-x)."""
        _, a = self.entradas[nombre]
        for id_ in a.get("aria-describedby", "").split():
            if _CIRCLE_X <= self.por_id.get(id_, {}).get("trazos", set()):
                return self.por_id[id_]
        return None


FORMULARIO = {"n1": "42", "n2": "07", "n3": "15", "n4": "3", "n5": "28", "n6": "11"}
FORMULARIO |= {"desde": "", "hasta": ""}  # el formulario envía siempre los ocho campos

#: Cada caso: los cambios sobre ``FORMULARIO`` y los errores esperados (campo, clave, valores).
CASOS_ERROR = {
    "falta": ({"n3": ""}, [("n3", "sim.falta_numero", {"n": 3})]),  # AC-3.1
    "repetido": ({"n5": "7"}, [("n5", "sim.repetido", {"nn": "07"})]),  # AC-3.2
    "fuera_de_rango": ({"n4": "50"}, [("n4", "jugada.fuera_de_rango", {})]),  # AC-3.3
    "no_entero": ({"n4": "x"}, [("n4", "jugada.fuera_de_rango", {})]),  # AC-3.3
    "invertidas": (  # AC-3.4, RN-07
        {"desde": "2022-01-01", "hasta": "2021-12-31"},
        [("hasta", "sim.periodo_invertido", {})],
    ),
    "inexistente": (  # AC-3.5
        {"desde": "31/02/2020"},
        [("desde", "fecha.inexistente", {"fecha": "31/02/2020"})],
    ),
    "fechas_dd_mm": (  # AC-3.6, FR-003, RN-08: el período válido se conserva en AAAA-MM-DD
        {"n1": "", "desde": "01/01/2020", "hasta": "31/12/2021"},
        [("n1", "sim.falta_numero", {"n": 1})],
    ),
    "invertidas_dd_mm": (  # AC-3.4, AC-3.6, RN-08
        {"desde": "01/01/2022", "hasta": "31/12/2021"},
        [("hasta", "sim.periodo_invertido", {})],
    ),
    "varios": (  # contracts/api.md § 3
        {"n1": "07", "n2": "7", "n3": "", "n4": "50", "n5": "28", "n6": "42"}
        | {"desde": "2022-01-01", "hasta": "2021-12-31"},
        [
            ("n2", "sim.repetido", {"nn": "07"}),
            ("n3", "sim.falta_numero", {"n": 3}),
            ("n4", "jugada.fuera_de_rango", {}),
            ("hasta", "sim.periodo_invertido", {}),
        ],
    ),
}


def _verificar_errores(respuesta, parametros: dict, esperados: list) -> None:
    """[006] FR-003, AC-3.1 a AC-3.7, ui/patrones.md § 5.6: lo común a toda vista con errores."""
    assert respuesta.status_code == 200
    html = respuesta.content.decode()
    pagina = _Formulario(html)
    con_error = [campo for campo, _, _ in esperados]

    # Resumen arriba (role="alert") con sim.errores_resumen y un enlace por campo, en orden.
    resumenes = [r for r in pagina.alertas if mensaje("sim.errores_resumen") in pagina.texto(r)]
    assert len(resumenes) == 1, 'un resumen role="alert" con sim.errores_resumen'
    resumen = resumenes[0]
    ids = [pagina.entradas[campo][1].get("id") for campo in con_error]
    assert all(ids), "cada campo con error lleva su id para el enlace"
    assert resumen["enlaces"] == [f"#{i}" for i in ids]
    assert resumen["posicion"] < pagina.entradas["n1"][0]

    # Cada campo: aria-invalid y aria-describedby hacia su mensaje con circle-x; lo ingresado.
    # Las fechas sin error solo se miran si ya están (el fieldset "Período" es de T043).
    for campo in (*CAMPOS_NUMEROS, *({"desde", "hasta"} & pagina.entradas.keys())):
        posicion, atributos = pagina.entradas[campo]
        esperado = parametros.get(campo, "")
        if campo in ("desde", "hasta") and (fecha := parsear_fecha(esperado)):
            esperado = fecha.isoformat()  # <input type="date"> solo acepta AAAA-MM-DD (RN-08)
        assert atributos.get("value", "") == esperado, campo  # AC-3.6
        if campo not in con_error:
            assert atributos.get("aria-invalid") != "true", campo
    for campo, clave, valores in esperados:
        posicion, atributos = pagina.entradas[campo]
        assert atributos.get("aria-invalid") == "true", campo
        error = pagina.mensaje_de(campo)
        assert error, f"{campo}: sin mensaje con circle-x en aria-describedby"
        texto = pagina.texto(error)
        if campo in CAMPOS_NUMEROS:
            # Debajo de la rejilla (después de "Número 6"), una línea que empieza por el rótulo.
            assert pagina.entradas["n6"][0] < error["posicion"], campo
            if "desde" in pagina.entradas:
                assert error["posicion"] < pagina.entradas["desde"][0], campo
            error_campo = mensaje(clave, **valores)
            linea = mensaje("sim.error_campo", campo=ROTULOS[campo], mensaje=error_campo)
            assert texto == normalizar(linea)
        else:
            # Junto a su fecha: después de su campo y antes del siguiente.
            assert posicion < error["posicion"], campo
            if campo == "desde":
                assert error["posicion"] < pagina.entradas["hasta"][0]
            assert normalizar(mensaje(clave, **valores)) in texto, campo

    # Sin resultado (FR-003): ni resumen ni listado.
    assert 'id="resumen"' not in html and 'id="premios"' not in html
    assert mensaje("sim.dato_sorteos") not in _principal(respuesta)


@pytest.mark.parametrize("caso", list(CASOS_ERROR))
def test_vista_con_errores_desde_el_formulario(client, dos_sorteos, caso):
    """[006] AC-3.1 a AC-3.5, AC-3.7, FR-003: lo que envía el formulario (los ocho campos)."""
    cambios, esperados = CASOS_ERROR[caso]
    parametros = FORMULARIO | cambios
    _verificar_errores(client.get(VISTA, parametros), parametros, esperados)


def test_vista_repetido_con_el_texto_del_criterio(client, dos_sorteos):
    """[006] AC-3.2: "07" en "Número 2" y "7" en "Número 5" → la línea literal del criterio."""
    pagina = _Formulario(client.get(VISTA, FORMULARIO | {"n5": "7"}).content.decode())
    error = pagina.mensaje_de("n5")
    assert error and pagina.texto(error) == "Número 5: El 07 ya está en la combinación"
    assert pagina.entradas["n5"][1]["value"] == "7"


def test_vista_errores_conservan_el_periodo_dd_mm_en_iso(client, dos_sorteos):
    """[006] AC-3.6, FR-003, RN-08: con un error en la combinación, el período escrito en
    ``dd/mm/aaaa`` vuelve en ``AAAA-MM-DD`` (el ``<input type="date">`` descarta otra forma)."""
    html = client.get(
        VISTA + "?n1=&n2=07&n3=11&n4=15&n5=28&n6=42&desde=01/01/2020&hasta=31/12/2021"
    ).content.decode()
    entradas = _Formulario(html).entradas
    assert entradas["desde"][1].get("value") == "2020-01-01"
    assert entradas["hasta"][1].get("value") == "2021-12-31"


def test_vista_errores_escritos_a_mano_en_la_direccion(client, dos_sorteos):
    """[006] AC-3.6, RN-08, R-05: la dirección recortada (sin ``n3``), desordenada, con ``n2``
    repetido (vale el primero), ``n7`` y parámetros desconocidos da la misma salida que el
    formulario con los mismos errores."""
    cambios, esperados = CASOS_ERROR["varios"]
    formulario = client.get(VISTA, FORMULARIO | cambios)
    a_mano = client.get(
        VISTA + "?hasta=2021-12-31&n4=50&n2=7&n2=99&n1=07&n6=42&n7=3&x=1&n5=28&desde=2022-01-01"
    )
    _verificar_errores(a_mano, FORMULARIO | cambios, esperados)
    principal = [_Formulario(r.content.decode()).main for r in (a_mano, formulario)]
    assert principal[0] == principal[1]


# --- [006] T041: la vista con período de HU-04 (quickstart § 3.D) -------------------------------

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
        cargar_numeros(crear_concurso(numero, fecha, modalidades=[PS]), PS, C)


def _vista_periodo(client, **periodo) -> tuple[str, str]:
    respuesta = client.get(VISTA, {**_direccion(C), **periodo})
    assert respuesta.status_code == 200
    return _principal(respuesta), respuesta.content.decode()


def _sorteos_en(texto: str) -> list[int]:
    return [n for n in FECHAS_PERIODO if f"N.º {n}" in texto]


@pytest.mark.parametrize(
    ("desde", "hasta"), [("2020-01-01", "2021-12-31"), ("01/01/2020", "31/12/2021")]
)
def test_vista_periodo_con_ambas_fechas(client, sorteos_periodo, desde, hasta):
    """[006] AC-4.1, AC-4.5, RN-07: "del 01/01/2020 al 31/12/2021", 3 sorteos considerados y
    solo sus premios (los dos extremos incluidos); las fechas en ``AAAA-MM-DD`` o ``dd/mm/aaaa``."""
    texto, _ = _vista_periodo(client, desde=desde, hasta=hasta)
    assert "del 01/01/2020 al 31/12/2021" in texto
    assert f"{mensaje('sim.dato_sorteos')} 3 " in texto
    assert _sorteos_en(texto) == [3003, 3004, 3005]


@pytest.mark.parametrize(
    ("periodo", "texto_periodo", "sorteos"),
    [
        ({"desde": "01/01/2020"}, "del 01/01/2020 al 02/03/2025", [3003, 3004, 3005, 3006, 3007]),
        ({"hasta": "2021-12-31"}, "del 01/06/2015 al 31/12/2021", [3001, 3002, 3003, 3004, 3005]),
    ],
)
def test_vista_periodo_con_una_sola_fecha(client, sorteos_periodo, periodo, texto_periodo, sorteos):
    """[006] AC-4.2: solo "Fecha desde" → hasta el más reciente; solo "Fecha hasta" → desde el
    más antiguo."""
    texto, _ = _vista_periodo(client, **periodo)
    assert texto_periodo in texto
    assert f"{mensaje('sim.dato_sorteos')} 5 " in texto
    assert _sorteos_en(texto) == sorteos


def test_vista_periodo_sin_sorteos(client, sorteos_periodo):
    """[006] AC-4.4: el mensaje de ausencia de información, 0 sorteos considerados y sin
    listado."""
    texto, _ = _vista_periodo(client, desde="2023-01-01", hasta="2023-12-31")
    assert mensaje("sim.sin_informacion") in texto
    assert f"{mensaje('sim.dato_sorteos')} 0 " in texto
    assert mensaje("sim.col_categoria") not in texto
    assert _sorteos_en(texto) == []


@pytest.mark.parametrize("periodo", [{"desde": "01/01/2020"}, {"hasta": "2021-12-31"}, {}])
def test_vista_periodo_en_los_campos(client, sorteos_periodo, periodo):
    """[006] AC-4.1, AC-4.2, ui/patrones.md § 5.6 (T043): "Fecha desde" y "Fecha hasta" con
    ``<input type="date">`` y lo pedido en ``AAAA-MM-DD`` (vacías sin período)."""
    _, html = _vista_periodo(client, **periodo)
    entradas = _Formulario(html).entradas
    esperado = {"desde": "2020-01-01" if "desde" in periodo else ""}
    esperado["hasta"] = "2021-12-31" if "hasta" in periodo else ""
    for campo in ("desde", "hasta"):
        assert campo in entradas, f'falta el campo name="{campo}"'
        atributos = entradas[campo][1]
        assert atributos.get("type") == "date", campo
        assert atributos.get("value", "") == esperado[campo], campo


# --- [006] T045: páginas del listado de HU-05 (quickstart § 3.E) --------------------------------
# BarraResultados, Pagination y noindex los dibuja T047 (templates/ui/_paginacion.html).

#: Desordenada y con "7" sin cero: el resultado es el de ``C`` (AC-5.6).
DESORDENADA = {"n1": "42", "n2": "7", "n3": "15", "n4": "03", "n5": "28", "n6": "11"}
#: Lo que deben llevar los enlaces de página: la consulta normalizada (R-08).
CONSULTA_NORMALIZADA = {**DESORDENADA, "n2": "07", "desde": "2020-01-01", "hasta": "2025-12-31"}


@pytest.fixture
def cuarenta_y_cinco(db):
    """45 sorteos de 2021 (N.º 4000 a 4044) con un premio de ``C`` cada uno: páginas de 20, 20
    y 5, del más reciente al más antiguo."""
    for i in range(45):
        concurso = crear_concurso(4000 + i, date(2021, 1, 1) + timedelta(days=3 * i), [PS])
        cargar_numeros(concurso, PS, C)


def _listados(html: str) -> list[int]:
    """Los sorteos del listado de premios, en orden (el primer dato enlaza al detalle, con
    ``?volver=`` de la consulta desde el 16/12/2026)."""
    main = re.search(r"<main\b.*?</main>", html, re.S).group(0)
    return [int(n) for n in re.findall(r'href="/resultados/(\d+)/\?volver=', main)]


def _enlaces_de_pagina(html: str) -> list[str]:
    nav = re.search(rf'<nav\b[^>]*aria-label="{mensaje("pag.nav")}".*?</nav>', html, re.S)
    assert nav, "no está la paginación"
    enlaces: list[str] = []
    lector = HTMLParser()
    lector.handle_starttag = lambda tag, attrs: (
        enlaces.append(dict(attrs)["href"]) if tag == "a" and dict(attrs).get("href") else None
    )
    lector.feed(nav.group(0))
    return enlaces


def _pagina(client, pagina=None, **consulta):
    parametros = {**DESORDENADA, "desde": "01/01/2020", "hasta": "2025-12-31", **consulta}
    if pagina is not None:
        parametros["pagina"] = pagina
    respuesta = client.get(VISTA, parametros)
    assert respuesta.status_code == 200  # nunca redirige (AC-5.4)
    return respuesta


@pytest.mark.parametrize(
    ("pagina", "desde", "hasta"), [(None, 1, 20), ("2", 21, 40), ("3", 41, 45)]
)
def test_vista_barra_de_resultados_y_paginacion(client, cuarenta_y_cinco, pagina, desde, hasta):
    """[006] AC-5.1, FR-009, [005] RN-04, RN-10: "Premios 1 a 20 de 45" (``sim.barra_premios``)
    y la paginación común con la página actual señalada."""
    respuesta = _pagina(client, pagina)
    html = respuesta.content.decode()
    assert mensaje("sim.barra_premios", desde=desde, hasta=hasta, total=45) in _principal(respuesta)
    assert len(_listados(html)) == hasta - desde + 1
    assert normalizar(mensaje("pag.pagina", n=(desde // 20) + 1, m=3)) in _principal(respuesta)


def test_vista_enlaces_de_pagina_conservan_la_consulta(client, cuarenta_y_cinco):
    """[006] AC-5.1, AC-5.2, AC-5.5, R-08: cada enlace de página lleva ``n1``…``n6`` (en el
    orden ingresado, en dos dígitos), ``desde`` y ``hasta`` en ``AAAA-MM-DD``, su ``pagina`` y
    ``#premios``."""
    from urllib.parse import parse_qs, urlsplit

    enlaces = _enlaces_de_pagina(_pagina(client, "2").content.decode())
    assert enlaces
    for enlace in enlaces:
        partes = urlsplit(enlace)
        assert partes.fragment == "premios", enlace
        consulta = {k: v[0] for k, v in parse_qs(partes.query, keep_blank_values=True).items()}
        assert consulta.pop("pagina") in {"1", "2", "3"}, enlace
        assert consulta == CONSULTA_NORMALIZADA, enlace


@pytest.mark.parametrize(
    ("pagina", "esperados"),
    [
        ("99", list(range(4004, 3999, -1))),
        ("0", list(range(4044, 4024, -1))),
        ("abc", list(range(4044, 4024, -1))),
    ],
)
def test_vista_pagina_fuera_de_rango_sin_redirigir(client, cuarenta_y_cinco, pagina, esperados):
    """[006] AC-5.4, [005] AC-10.3: 99 → la última página; 0 o texto → la primera; 200 sin
    redirigir."""
    assert _listados(_pagina(client, pagina).content.decode()) == esperados


def test_vista_combinacion_desordenada(client, cuarenta_y_cinco):
    """[006] AC-5.6: desordenada da el mismo resultado que ordenada; el resumen muestra la
    combinación ordenada en dos dígitos y los campos conservan el orden ingresado."""
    desordenada = _pagina(client)
    ordenada = _pagina(client, **_direccion(C))
    assert _principal(desordenada) == _principal(ordenada)
    assert "03, 07, 11, 15, 28, 42" in _principal(desordenada)
    entradas = _Formulario(desordenada.content.decode()).entradas
    valores = [entradas[c][1].get("value") for c in CAMPOS_NUMEROS]
    assert valores == ["42", "07", "15", "03", "28", "11"]


NOINDEX = re.compile(r'<meta\s+name="robots"\s+content="noindex"\s*/?>')


@pytest.mark.parametrize(
    ("parametros", "con_noindex"),
    [
        (_direccion(C), True),  # consulta válida
        ({**_direccion(C), "n2": "99"}, True),  # consulta con errores: también está en la dirección
        ({}, False),  # sin consulta: indexable
        ({"desde": "2025-01-01", "pagina": "2"}, False),  # sin n1…n6 no hay consulta (AC-1.10)
    ],
)
def test_vista_noindex_solo_con_consulta(client, dos_sorteos, parametros, con_noindex):
    """[006] R-08: con una consulta en la dirección, ``<meta name="robots" content="noindex">``;
    ``/simulacion/`` sin consulta queda indexable."""
    html = client.get(VISTA, parametros).content.decode()
    assert len(NOINDEX.findall(html)) == (1 if con_noindex else 0)


# 16/12/2026 (a pedido del responsable): del sorteo de la tabla de premios al detalle y de vuelta.
DIRECCION_C = "/simulacion/?n1=03&n2=07&n3=11&n4=15&n5=28&n6=42"


def test_enlace_al_sorteo_lleva_la_consulta_y_su_pagina(client, cuarenta_y_cinco):
    """El primer dato de cada premio abre el detalle con ``?volver=`` de esta consulta, con el
    período y la página (sin ``pagina`` en la primera)."""
    for extra in ({"desde": "2020-01-01"}, {"pagina": "2"}):
        consulta = _direccion(C) | extra
        html = client.get(VISTA, consulta).content.decode()
        volver = urlencode({"volver": f"/simulacion/?{urlencode(consulta)}"})
        assert f'href="/resultados/{_listados(html)[0]}/?{volver}"' in html


def _boleta(html: str) -> list[str]:
    """Los valores de "Mis 6 números" (vacía si no está la boleta)."""
    boleta = re.search(r'<form class="banda boleta[^"]*" id="boleta".*?</form>', html, re.S)
    return re.findall(r'value="(\d\d)" class="sale"', boleta.group(0)) if boleta else []


def _pintados(html: str) -> list[str]:
    return re.findall(r'<li data-n="(\d\d)" class="sale">', html)


def test_detalle_desde_la_simulacion(client, dos_sorteos):
    """La combinación en "Mis 6 números" (en el orden ingresado), sus números pintados en cada
    modalidad (Primer Sorteo: 4; Revancha: 6), "← Simulación" de vuelta a la consulta en
    ``#premios`` y ``noindex``."""
    respuesta = client.get("/resultados/3200/", {"volver": DIRECCION_C})
    html = respuesta.content.decode()
    assert _boleta(html) == ["03", "07", "11", "15", "28", "42"]
    assert "data-simulada" in html
    primer_sorteo, revancha = ["03", "07", "11", "15"], ["03", "07", "11", "15", "28", "42"]
    assert sorted(_pintados(html)) == sorted(primer_sorteo + revancha)
    volver = re.search(r'<a data-volver href="([^"]+)".*?<span>([^<]+)</span>', html, re.S)
    assert volver.group(1) == f"{DIRECCION_C}#premios".replace("&", "&amp;")
    assert volver.group(2) == mensaje("nav.simulacion")
    assert '<meta name="robots" content="noindex">' in html
    assert "js/resultados.js" in html


@pytest.mark.parametrize(
    "parametros",
    [{}, {"volver": "/simulacion/?n1=03"}, {"volver": "https://otro.sitio" + DIRECCION_C}],
)
def test_detalle_sin_simulacion_valida_como_siempre(client, dos_sorteos, parametros):
    """Sin ``?volver=`` de una consulta válida: sin boleta ni números pintados, "← Resultados" e
    indexable."""
    html = client.get("/resultados/3200/", parametros).content.decode()
    assert _boleta(html) == [] and 'id="boleta"' not in html
    assert _pintados(html) == []
    volver = re.search(r'<a data-volver href="([^"]+)".*?<span>([^<]+)</span>', html, re.S)
    assert (volver.group(1), volver.group(2)) == ("/resultados/", mensaje("nav.resultados"))
    assert "noindex" not in html
