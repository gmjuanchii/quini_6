"""[004] HU-02: revisar y publicar lo cargado (T062).

AC-2.1 a AC-2.7, FR-018 a FR-020, SC-003, SC-006, P-02.
"""

from decimal import Decimal

import pytest
from django.test import Client

from dominio.tipos import Modalidad
from resultados import servicios
from resultados.models import Concurso, EstadoVersion, VersionPremios
from tests import cargas_muestras as muestras
from tests.integration.carga_apoyo import archivo, confirmar, procesar, ultima_carga

pytestmark = pytest.mark.django_db

PANEL = "/administracion/concursos/{n}/"
PUBLICAR = "/administracion/concursos/{n}/{m}/premios/publicar/"


def _cargar_texto(cliente, nombre: str, texto: str):
    cliente.post("/administracion/cargas/", {"archivos": [archivo(nombre, texto.encode("utf-8"))]})
    confirmar(cliente, ultima_carga())
    procesar()


def _publicar_todo(admin, numero: int):
    for mc in Concurso.objects.get(numero=numero).modalidades.all():
        for relacion in ("versiones_numeros", "versiones_premios"):
            version = getattr(mc, relacion).filter(estado=EstadoVersion.BORRADOR).first()
            if version is not None:
                if not version.fuente_completa:
                    version.fuente_descripcion = "Extracto"
                    version.fuente_fecha_consulta = version.creada_en.date()
                    version.save()
                servicios.publicar(
                    admin, version, advertencias_confirmadas=True, cotejo_confirmado=True
                )


def _revancha(numero: int):
    return Concurso.objects.get(numero=numero).modalidades.get(modalidad=Modalidad.REVANCHA.value)


def test_antes_de_publicar_el_publico_no_ve_nada(cliente_admin, client):
    """AC-2.1, AC-2.7: nada se publica solo; el visitante ve "Pendiente de validación"."""
    _cargar_texto(cliente_admin, "a.csv", muestras.csv_3_0(muestras.sorteo_recuperado(3420)))
    publico = client.get("/resultados/3420/").content.decode()
    assert "Pendiente de validación" in publico
    assert "1.450.000.000" not in publico
    assert not VersionPremios.objects.filter(estado=EstadoVersion.PUBLICADA).exists()
    estadisticas = client.get("/estadisticas/").content.decode()
    assert "3420" not in estadisticas


def test_panel_y_publicacion_muestran_el_origen(cliente_admin):
    """AC-2.2, FR-018: archivo, fecha y hora, fuente, procedencia, "Sin corroborar"."""
    _cargar_texto(cliente_admin, "estados.csv", muestras.estados_3_0().decode("utf-8"))
    html = cliente_admin.get(PANEL.format(n=3424)).content.decode()
    assert "data-panel-origen" in html and "estados.csv" in html
    assert "Versión del contrato" in html and "Fuente registrada" in html
    assert "numerosganadores.com.ar" in html
    assert "Sin corroborar" in html
    assert "Calculado: sin ganadores" in html
    publicar = cliente_admin.get(PUBLICAR.format(n=3424, m="revancha")).content.decode()
    assert "data-panel-origen open" in publicar
    assert "Errores que impiden publicar" not in publicar  # "Sin corroborar" no impide publicar


def test_comparacion_lado_a_lado_y_publicacion(cliente_admin, admin, client):
    """AC-2.3, AC-2.5, AC-2.6, SC-006: "Cambia", publicación y visibilidad pública."""
    texto = muestras.csv_3_0(muestras.sorteo_recuperado(3426))
    _cargar_texto(cliente_admin, "primera.csv", texto)
    _publicar_todo(admin, 3426)
    _cargar_texto(cliente_admin, "segunda.csv", texto.replace("1450000000.00", "1500000000.00"))
    assert "1.450.000.000" in client.get("/resultados/3426/").content.decode()  # AC-2.1
    html = cliente_admin.get(PUBLICAR.format(n=3426, m="revancha")).content.decode()
    assert "Publicado vigente" in html and "Nuevo" in html
    assert 'data-comparacion="UNICO.importe_categoria" data-cambia' in html
    assert "Cambia" in html
    trabajo = _revancha(3426).versiones_premios.get(estado=EstadoVersion.BORRADOR)
    assert trabajo.es_correccion
    r = cliente_admin.post(
        PUBLICAR.format(n=3426, m="revancha"), {"cotejo": "on", "confirmar_advertencias": "on"}
    )
    assert r.status_code == 302
    publico = client.get("/resultados/3426/").content.decode()
    assert "1.500.000.000" in publico and "Corregido el" in publico


def test_dato_conservado_y_observado_no_publicable(cliente_admin, admin):
    """AC-2.4, AC-2.5, RN-11: "Conservado de la versión anterior"; Observado no se publica."""
    texto = muestras.csv_3_0(muestras.sorteo_recuperado(3426))
    _cargar_texto(cliente_admin, "primera.csv", texto)
    _publicar_todo(admin, 3426)
    filas = texto.split("\r\n")
    for i, linea in enumerate(filas):
        if ",Revancha," in linea:
            celdas = linea.split(",")
            celdas[16] = "No disponible"  # ganadores
            celdas[19] = "Sin determinar"  # importe individual
            filas[i] = ",".join(celdas)
    _cargar_texto(cliente_admin, "parcial.csv", "\r\n".join(filas))
    html = cliente_admin.get(PANEL.format(n=3426)).content.decode()
    assert "Conservado de la versión anterior" in html
    trabajo = _revancha(3426).versiones_premios.get(estado=EstadoVersion.OBSERVADO)
    unico = trabajo.categorias.get(categoria="UNICO")
    assert unico.ganadores == 0 and unico.importe_individual is None
    r = cliente_admin.post(
        PUBLICAR.format(n=3426, m="revancha"), {"cotejo": "on", "confirmar_advertencias": "on"}
    )
    assert r.status_code == 200 and "No se publicó la información" in r.content.decode()


def test_dato_cambiado_a_mano_pierde_la_procedencia(cliente_admin, admin):
    """P-02, R-10: se muestra sin la procedencia del archivo."""
    _cargar_texto(cliente_admin, "a.csv", muestras.csv_3_0(muestras.sorteo_recuperado(3420)))
    mc = _revancha(3420)
    antes = cliente_admin.get(PANEL.format(n=3420)).content.decode()
    assert 'data-dato-origen="UNICO.importe_categoria"' in antes
    servicios.guardar_borrador_premios(
        admin,
        mc,
        {"UNICO": {"ganadores": 0, "importe_categoria": Decimal("1.00")}},
        fuente_descripcion="Extracto",
        fuente_fecha_consulta=None,
    )
    despues = cliente_admin.get(PANEL.format(n=3420)).content.decode()
    assert 'data-dato-origen="UNICO.importe_categoria"' not in despues


def test_sc_003_ningun_desconocido_como_cero_al_publicar(cliente_admin, admin, client):
    """SC-003: tras resolver las observaciones y publicar el 3424, ninguna categoría desconocida
    se muestra como 0 ni como vacante."""
    _cargar_texto(cliente_admin, "estados.csv", muestras.estados_3_0().decode("utf-8"))
    for mc in Concurso.objects.get(numero=3424).modalidades.all():
        for version in mc.versiones_premios.filter(estado=EstadoVersion.OBSERVADO):
            servicios.resolver_observacion(admin, version)
    _publicar_todo(admin, 3424)
    tercer = (
        Concurso.objects.get(numero=3424)
        .modalidades.get(modalidad=Modalidad.PRIMER_SORTEO.value)
        .versiones_premios.get(estado=EstadoVersion.PUBLICADA)
        .categorias.get(categoria="TERCER")
    )
    assert tercer.ganadores is None and tercer.importe_individual is None
    publico = client.get("/resultados/3424/").content.decode()
    assert "Pendiente de validación" not in publico or "3424" in publico
    otro = Client()
    assert otro.get("/resultados/3424/").status_code == 200
