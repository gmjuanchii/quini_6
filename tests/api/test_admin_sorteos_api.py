"""[003] T206: administración de sorteos en la API v1 (contracts/api.md § "Administración de
sorteos").

Los casos de tests/integration/test_us2_admin.py y test_us7_correccion.py por la API: mismos
resultados y mensajes (NFR-009), solo administración, CSRF e idempotencia al crear.
"""

import json
import uuid
from datetime import date

import pytest
from django.test import Client

from dominio.mensajes import MENSAJES, mensaje
from dominio.tipos import EstadoBloque, Modalidad
from resultados import consultas
from resultados.models import Concurso, ModalidadConcurso, VersionPremios
from tests.api.conftest import token_csrf
from tests.fabricas import cargar_numeros, crear_concurso, crear_usuario

pytestmark = pytest.mark.django_db

API = "/api/v1/admin/sorteos/"
FECHA = date(2025, 3, 2)


@pytest.fixture
def admin(db):
    cliente = Client(enforce_csrf_checks=True)
    cliente.force_login(crear_usuario("admin@sorteos.local", admin=True))
    return cliente


def _enviar(cliente, metodo, ruta, campos=None, clave=None, csrf=True):
    extra = {"HTTP_X_CSRFTOKEN": token_csrf(cliente)} if csrf else {}
    if clave:
        extra["HTTP_IDEMPOTENCY_KEY"] = clave
    cuerpo = json.dumps({"campos": campos or {}})
    return cliente.generic(metodo, ruta, data=cuerpo, content_type="application/json", **extra)


def _numeros(valores=("03", "08", "14", "21", "32", "40"), fuente="Extracto oficial N.º 3215"):
    campos = {f"n{i}": v for i, v in enumerate(valores, start=1)}
    campos.update({"fuente_descripcion": fuente, "fuente_fecha_consulta": "03/03/2025"})
    return campos


def _mc(numero, modalidad):
    return ModalidadConcurso.objects.get(concurso__numero=numero, modalidad=modalidad.value)


def test_crear_201_aviso_e_idempotencia(admin):
    clave = str(uuid.uuid4())
    campos = {
        "numero": "3215",
        "fecha_sorteo": "02/03/2025",
        "modalidades": ["PRIMER_SORTEO", "REVANCHA"],
    }
    respuesta = _enviar(admin, "POST", API, campos, clave)
    assert respuesta.status_code == 201
    panel = respuesta.json()
    assert panel["numero"] == 3215 and panel["fecha"] == "2025-03-02"
    assert [f["modalidad"]["slug"] for f in panel["filas"]] == ["primer-sorteo", "revancha"]
    assert panel["filas"][0]["bloques"][0]["acciones"] == ["cargar"]
    assert _enviar(admin, "POST", API, campos, clave).status_code == 201
    assert Concurso.objects.count() == 1
    assert admin.get("/api/v1/avisos/").json() == [
        {"tipo": "exito", "texto": "Se creó el sorteo N.º 3215."}
    ]


def test_crear_duplicado_y_errores(admin):
    crear_concurso(3215, FECHA)
    duplicado = _enviar(
        admin,
        "POST",
        API,
        {"numero": "3215", "fecha_sorteo": "02/03/2025", "modalidades": ["PRIMER_SORTEO"]},
    )
    assert duplicado.status_code == 422
    assert duplicado.json()["detail"] == mensaje("admin.concurso_duplicado", N=3215)
    assert duplicado.json()["existente"]["url"] == "/administracion/concursos/3215/"
    vacio = _enviar(admin, "POST", API, {})
    textos = {(e["campo"], e["mensaje"]) for e in vacio.json()["errores"]}
    assert ("numero", MENSAJES["admin.falta_numero_sorteo"]) in textos
    assert ("modalidades", MENSAJES["admin.falta_modalidad"]) in textos
    assert vacio.json()["formulario"]["campos"][0]["nombre"] == "numero"


def test_formularios_describen_los_campos_de_django(admin):
    nuevo = admin.get(f"{API}nuevo/").json()["formulario"]["campos"]
    assert [c["nombre"] for c in nuevo] == ["numero", "fecha_sorteo", "modalidades"]
    assert nuevo[2]["tipo"] == "checkbox-multiple" and len(nuevo[2]["opciones"]) == 5
    crear_concurso(1, FECHA)
    premios = admin.get(f"{API}1/primer-sorteo/premios/").json()["formulario"]
    assert [f["nombre"] for f in premios["filas"]] == [
        "Primer Premio",
        "Segundo Premio",
        "Tercer Premio",
    ]
    numeros = admin.get(f"{API}1/primer-sorteo/numeros/").json()["formulario"]
    assert [c["nombre"] for c in numeros["campos"]][:6] == ["n1", "n2", "n3", "n4", "n5", "n6"]


def test_numeros_borrador_publicar_y_bloque_publicado(admin):
    crear_concurso(1, FECHA)
    respuesta = _enviar(admin, "PUT", f"{API}1/primer-sorteo/numeros/", _numeros())
    assert respuesta.status_code == 200
    bloque = respuesta.json()["filas"][0]["bloques"][0]
    assert bloque["estado"]["codigo"] == "BORRADOR"
    assert bloque["trabajo"]["numeros"] == [3, 8, 14, 21, 32, 40]
    assert set(bloque["acciones"]) >= {"editar", "publicar", "observar"}
    revision = admin.get(f"{API}1/primer-sorteo/numeros/publicar/").json()
    assert revision["numeros"] == [3, 8, 14, 21, 32, 40] and revision["bloqueantes"] == []
    publicado = _enviar(admin, "POST", f"{API}1/primer-sorteo/numeros/publicar/", {"cotejo": True})
    assert publicado.status_code == 200
    assert (
        consultas.estado_bloque(_mc(1, Modalidad.PRIMER_SORTEO), "numeros")
        is EstadoBloque.PUBLICADO
    )
    otra = admin.get(f"{API}1/primer-sorteo/numeros/")
    assert otra.status_code == 409 and otra.json()["detail"] == MENSAJES["admin.bloque_publicado"]


def test_numeros_invalidos_422(admin):
    crear_concurso(1, FECHA)
    respuesta = _enviar(
        admin,
        "PUT",
        f"{API}1/primer-sorteo/numeros/",
        _numeros(("01", "01", "02", "03", "04", "46")),
    )
    assert respuesta.status_code == 422
    assert respuesta.json()["errores"]


def test_publicar_sin_cotejo_no_publica(admin):
    crear_concurso(1, FECHA)
    _enviar(admin, "PUT", f"{API}1/primer-sorteo/numeros/", _numeros())
    respuesta = _enviar(admin, "POST", f"{API}1/primer-sorteo/numeros/publicar/", {})
    assert respuesta.status_code == 422
    assert (
        consultas.estado_bloque(_mc(1, Modalidad.PRIMER_SORTEO), "numeros") is EstadoBloque.BORRADOR
    )


def test_observar_resolver(admin):
    crear_concurso(1, FECHA)
    _enviar(admin, "PUT", f"{API}1/primer-sorteo/numeros/", _numeros())
    sin_motivo = _enviar(admin, "POST", f"{API}1/primer-sorteo/numeros/observar/", {"motivo": ""})
    assert sin_motivo.status_code == 422
    observado = _enviar(
        admin, "POST", f"{API}1/primer-sorteo/numeros/observar/", {"motivo": "Revisar"}
    )
    assert observado.json()["filas"][0]["bloques"][0]["acciones"] == ["editar", "resolver"]
    resuelto = _enviar(admin, "POST", f"{API}1/primer-sorteo/numeros/resolver/")
    assert resuelto.json()["filas"][0]["bloques"][0]["estado"]["codigo"] == "BORRADOR"


def test_premios_con_no_disponible(admin):
    crear_concurso(1, FECHA)
    campos = {
        "PRIMER_ganadores": "0",
        "PRIMER_pozo_vacante_acumulado": "1.000.000,00",
        "SEGUNDO_ganadores": "3",
        "SEGUNDO_importe_individual": "1.500,50",
        "fuente_descripcion": "Extracto",
        "fuente_fecha_consulta": "03/03/2025",
    }
    assert _enviar(admin, "PUT", f"{API}1/primer-sorteo/premios/", campos).status_code == 200
    version = VersionPremios.objects.get()
    assert version.categorias.get(categoria="TERCER").ganadores is None


def test_revision_correccion_e_historial(admin):
    concurso = crear_concurso(1, FECHA)
    cargar_numeros(concurso, Modalidad.PRIMER_SORTEO, frozenset({1, 2, 3, 4, 5, 6}))
    revision = _enviar(
        admin, "POST", f"{API}1/primer-sorteo/numeros/revision/", {"motivo": "Dudas"}
    )
    bloque = revision.json()["filas"][0]["bloques"][0]
    assert bloque["en_revision"] is True and "quitar_revision" in bloque["acciones"]
    _enviar(admin, "POST", f"{API}1/primer-sorteo/numeros/quitar-revision/", {"motivo": "Listo"})
    correccion = _enviar(
        admin,
        "POST",
        f"{API}1/primer-sorteo/numeros/corregir/",
        {
            "motivo": "Error",
            "fuente_descripcion": "Extracto",
            "fuente_fecha_consulta": "04/03/2025",
        },
    )
    assert correccion.json()["filas"][0]["bloques"][0]["correccion_en_preparacion"] is True
    historial = admin.get(f"{API}1/historial/").json()
    assert historial and {"momento", "accion", "autor"} <= historial[0].keys()


def test_premio_extra_sin_numeros_404(admin):
    crear_concurso(1, FECHA)
    assert admin.get(f"{API}1/premio-extra/numeros/").status_code == 404
    assert admin.get(f"{API}999/").status_code == 404


def test_solo_administracion_y_csrf(usuario, visitante, admin):
    crear_concurso(1, FECHA)
    assert usuario.get(API).status_code == 403
    assert visitante.get(f"{API}1/").status_code == 401
    assert _enviar(admin, "POST", API, {"numero": "2"}, csrf=False).status_code == 403


# --- [004] T064, T109: origen, comparación, pérdida de datos e historial con origen ------------


def _cargar_por_archivo(texto: str, nombre: str = "a.csv"):
    """Carga ``texto`` como lo hace el trabajador (sin pasar por las pantallas)."""
    from cargas import servicios as cargas
    from cargas.models import Carga
    from tests.fabricas import crear_archivo_cargado, crear_carga

    autor = crear_usuario(f"carga-{uuid.uuid4().hex[:6]}@sorteos.local", admin=True)
    carga = crear_carga(autor, estado=Carga.Estado.EN_CURSO)
    crear_archivo_cargado(carga, nombre=nombre, contenido=texto.encode("utf-8"))
    cargas.procesar_carga(carga)
    return carga


def _publicar_todo(numero: int):
    from resultados import servicios
    from resultados.models import EstadoVersion

    autor = crear_usuario(f"pub-{uuid.uuid4().hex[:6]}@sorteos.local", admin=True)
    for mc in Concurso.objects.get(numero=numero).modalidades.all():
        for relacion in ("versiones_numeros", "versiones_premios"):
            version = getattr(mc, relacion).filter(estado=EstadoVersion.BORRADOR).first()
            if version is not None:
                servicios.publicar(autor, version, True, True)


def _bloque_api(panel: dict, slug: str, bloque: str) -> dict:
    fila = next(f for f in panel["filas"] if f["modalidad"]["slug"] == slug)
    return next(b for b in fila["bloques"] if b["bloque"] == bloque)


def test_panel_con_origen_y_comparacion_en_un_bloque_cargado(admin):
    from tests import cargas_muestras as muestras

    texto = muestras.csv_3_0(muestras.sorteo_recuperado(3426))
    _cargar_por_archivo(texto, "primera.csv")
    _publicar_todo(3426)
    _cargar_por_archivo(texto.replace("1450000000.00", "1500000000.00"), "segunda.csv")
    panel = admin.get(f"{API}3426/").json()
    revancha = _bloque_api(panel, "revancha", "premios")
    assert revancha["origen"]["archivo"] == "segunda.csv"
    assert revancha["origen"]["version_contrato"] == "3.0"
    assert revancha["origen"]["cargado_en"].endswith("-03:00")
    assert revancha["origen"]["descarga"].startswith("/administracion/cargas/")
    cambia = [c for c in revancha["comparacion"] if c["cambia"]]
    assert [c["clave"] for c in cambia] == ["UNICO.importe_categoria"]
    assert cambia[0]["publicado"] == "$ 1.450.000.000,00"
    revision = admin.get(f"{API}3426/revancha/premios/publicar/").json()
    assert revision["origen"]["archivo"] == "segunda.csv" and revision["comparacion"]


def test_panel_sin_origen_en_un_bloque_cargado_a_mano(admin):
    concurso = crear_concurso(3300, FECHA)
    cargar_numeros(concurso, Modalidad.PRIMER_SORTEO, {1, 2, 3, 4, 5, 6}, estado="BORRADOR")
    panel = admin.get(f"{API}3300/").json()
    bloque = _bloque_api(panel, "primer-sorteo", "numeros")
    assert bloque["origen"] is None and bloque["comparacion"] is None


def test_revision_con_advertencia_de_perdida_y_dato_cambiado_a_mano(admin):
    from tests import cargas_muestras as muestras

    texto = muestras.csv_3_0(muestras.sorteo_recuperado(3426))
    _cargar_por_archivo(texto, "primera.csv")
    _publicar_todo(3426)
    filas = texto.split("\r\n")
    for i, linea in enumerate(filas):
        if ",Revancha," in linea:
            celdas = linea.split(",")
            celdas[19] = "Sin determinar"
            filas[i] = ",".join(celdas)
    _cargar_por_archivo("\r\n".join(filas), "segunda.csv")
    revision = admin.get(f"{API}3426/revancha/premios/publicar/").json()
    assert any(a.startswith("Se pierde un dato publicado:") for a in revision["advertencias"])
    claves = [d["clave"] for d in revision["origen"]["datos"]]
    assert "UNICO.importe_categoria" in claves


def test_historial_con_la_accion_y_el_origen(admin):
    from tests import cargas_muestras as muestras

    carga = _cargar_por_archivo(muestras.csv_3_0(muestras.sorteo_recuperado(3420)), "a.csv")
    cambios = admin.get(f"{API}3420/historial/").json()
    del_archivo = [c for c in cambios if c["accion"] == "Cargar desde archivo"]
    assert del_archivo
    assert del_archivo[0]["origen"] == {
        "carga": carga.pk,
        "archivo": "a.csv",
        "version_contrato": "3.0",
    }


# -- [005] HU-05 (T087): resumen de modalidades y filtros aplicados (contracts/api.md § 2.1, 2.2) --


def _por_numero(respuesta) -> dict:
    return {s["numero"]: s for s in respuesta.json()["pagina"]["elementos"]}


def test_005_resumen_modalidades_en_el_listado(admin):
    PS = Modalidad.PRIMER_SORTEO
    neutral = crear_concurso(3401, date(2026, 3, 1), modalidades=[PS])
    cargar_numeros(neutral, PS, [1, 2, 3, 4, 5, 6])
    observado = crear_concurso(3402, date(2026, 3, 4), modalidades=[PS])
    cargar_numeros(observado, PS, [1, 2, 3, 4, 5, 6], estado="OBSERVADO")
    crear_concurso(3403, date(2026, 3, 8), modalidades=[])
    filas = _por_numero(admin.get(f"{API}listado/"))
    assert filas[3401]["resumen_modalidades"] == {
        "texto": "1 de 2 bloques publicados · 1 sin cargar",
        "tono": "neutral",
    }
    assert filas[3402]["resumen_modalidades"] == {
        "texto": "0 de 2 bloques publicados · 1 sin cargar · 1 observado",
        "tono": "warning",
    }
    assert filas[3403]["resumen_modalidades"] == {
        "texto": mensaje("resumen.sin_modalidades"),
        "tono": "neutral",
    }
    assert "filas" in filas[3401]  # compatibilidad


def test_005_filtros_aplicados_con_su_enlace_para_quitarlos(admin):
    crear_concurso(3401, date(2026, 3, 1))
    datos = admin.get(f"{API}listado/?revision=listo&anio=2026&pagina=2").json()
    filtros = datos["filtros"]
    assert filtros["aplicados_lista"] == [
        {"campo": "anio", "texto": "Año: 2026", "quitar": "?revision=listo"},
        {  # [004] D-24: el estado por defecto se quita hacia "Todos"
            "campo": "estado",
            "texto": "Estado: No publicados",
            "quitar": "?anio=2026&revision=listo&estado=todos",
        },
        {
            "campo": "revision",
            "texto": f"Revisión: {MENSAJES['revision.listo']}",
            "quitar": "?anio=2026",
        },
    ]
    assert filtros["resumen_texto"]  # se conserva por compatibilidad
    solo = admin.get(f"{API}listado/?fecha_desde=2026-03-01").json()["filtros"]
    assert solo["aplicados_lista"] == [
        {"campo": "fecha_desde", "texto": "Fecha desde: 01/03/2026", "quitar": ""},
        {
            "campo": "estado",
            "texto": "Estado: No publicados",
            "quitar": "?fecha_desde=2026-03-01&estado=todos",
        },
    ]


def test_005_con_un_filtro_invalido_solo_los_validos(admin):
    crear_concurso(3401, date(2026, 3, 1))
    respuesta = admin.get(f"{API}listado/?anio=1990&revision=listo")
    assert respuesta.status_code == 422
    assert [f["campo"] for f in respuesta.json()["aplicados_lista"]] == ["estado", "revision"]


# -- [005] HU-06 (T115): listo_para_avanzar en BloqueAdmin (contracts/api.md § 2.5) ---------------


@pytest.mark.parametrize(
    ("caso", "alguno_listo", "alguno_no_listo"),
    [
        ("listo", True, False),
        ("mismos_numeros", True, False),  # con advertencias: se publica confirmándolas
        ("sin_fuente", True, True),  # Primer Sorteo con errores bloqueantes
        ("observado", True, True),  # Primer Sorteo en Observado
        ("publicado", False, False),  # sin trabajo
    ],
)
def test_005_listo_para_avanzar(admin, caso, alguno_listo, alguno_no_listo):
    from tests.fabricas import crear_escenario_listado

    escenario = crear_escenario_listado(cantidad=12)
    panel = admin.get(f"{API}{escenario[caso]}/").json()
    bloques = [b for f in panel["filas"] for b in f["bloques"]]
    listos = [b["listo_para_avanzar"] for b in bloques if b["trabajo"] is not None]
    assert any(listos) is alguno_listo
    assert (not all(listos)) is alguno_no_listo
    assert not any(b["listo_para_avanzar"] for b in bloques if b["trabajo"] is None)


def test_005_listo_para_avanzar_coincide_con_la_vista_html(admin):
    from resultados.views_admin import _filas
    from tests.fabricas import crear_escenario_listado

    escenario = crear_escenario_listado(cantidad=12)
    for caso in ("listo", "mismos_numeros", "sin_fuente", "observado", "publicado"):
        numero = escenario[caso]
        panel = admin.get(f"{API}{numero}/").json()
        api = [(b["bloque"], b["listo_para_avanzar"]) for f in panel["filas"] for b in f["bloques"]]
        html = [
            (b["bloque"], b["listo_para_avanzar"])
            for f in _filas(Concurso.objects.get(numero=numero))
            for b in f["bloques"]
        ]
        assert api == html, caso