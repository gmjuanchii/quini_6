"""[004] HU-01: recorrido de la carga en Django (T024).

AC-1.2 a AC-1.8, AC-1.12, AC-1.13, AC-2.7, FR-007, FR-011, FR-012. Todo con formularios comunes
(sin scripts): POST → 303 → GET.
"""

import pytest
from django.test import Client

from cargas.models import ArchivoCargado, Carga
from dominio.tipos import Modalidad
from resultados.models import Concurso, EstadoVersion, OrigenVersion, VersionNumeros, VersionPremios
from tests.integration.carga_apoyo import (
    INICIO,
    confirmar,
    procesar,
    subir,
    ultima_carga,
    volcado_resultados,
)

pytestmark = pytest.mark.django_db

LOTE = ("valido-3.0.csv", "parcial-3.0.csv", "encabezado-roto.csv")


def test_inicio_con_formulario_y_carga_manual(cliente_admin):
    r = cliente_admin.get(INICIO)
    assert r.status_code == 200 and r["Cache-Control"] == "no-store"
    html = r.content.decode()
    assert 'type="file"' in html and 'name="archivos"' in html and "multiple" in html
    assert 'accept=".csv,text/csv"' in html
    assert 'enctype="multipart/form-data"' in html
    assert 'href="/administracion/concursos/nuevo/"' in html and "Cargar a mano" in html
    assert "Revisar archivos" in html and "Revisando…" in html
    assert 'aria-label="Ruta de navegación"' in html
    assert "Todavía no hay cargas de archivos." in html


def test_revision_previa_sin_escribir_en_resultados(cliente_admin, client):
    antes = volcado_resultados()
    r = subir(cliente_admin, *LOTE)
    assert r.status_code == 303
    carga = ultima_carga()
    assert r["Location"] == f"{INICIO}{carga.pk}/"
    assert carga.estado == Carga.Estado.EN_REVISION
    pagina = cliente_admin.get(r["Location"])
    assert pagina.status_code == 200 and pagina["Cache-Control"] == "no-store"
    html = pagina.content.decode()
    for nombre in LOTE:
        assert nombre in html  # AC-1.13: sin scripts, la revisión lista cada nombre
    for rotulo in ("Versión del contrato", "Filas", "Sorteos", "Se crean", "Reemplazan valores"):
        assert rotulo in html
    assert "Sin cambios" in html and "No se cargan" in html
    assert "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45" in html
    assert "El encabezado no corresponde a ninguna versión del contrato" in html
    assert "El sorteo 3422 figura también en parcial-3.0.csv" in html
    assert "Todavía no se guardó nada." in html
    assert "Cargar archivos" in html and "Cargando…" in html
    assert volcado_resultados() == antes
    assert "3420" not in client.get("/resultados/").content.decode()
    assert client.get("/resultados/3420/").status_code == 404
    assert cliente_admin.get("/administracion/concursos/").content.count(b"N.\xc2\xba 342") == 0


def test_confirmar_procesar_y_resumen_final(cliente_admin, client):
    subir(cliente_admin, *LOTE)
    carga = ultima_carga()
    r = confirmar(cliente_admin, carga)
    assert r.status_code == 303 and r["Location"] == f"{INICIO}{carga.pk}/"
    carga.refresh_from_db()
    assert carga.estado == Carga.Estado.EN_CURSO and carga.confirmada_por is not None
    en_curso = cliente_admin.get(f"{INICIO}{carga.pk}/").content.decode()
    assert "0 de 3 archivos procesados" in en_curso and 'hx-trigger="every 3s"' in en_curso
    salida = procesar()
    assert f"Carga {carga.pk}, archivo 1: Cargado" in salida
    assert f"Carga {carga.pk}, archivo 2: Cargado con advertencias" in salida
    assert f"Carga {carga.pk}, archivo 3: No se pudo cargar" in salida
    carga.refresh_from_db()
    assert carga.estado == Carga.Estado.TERMINADA and carga.finalizada_en
    resultados = dict(carga.archivos.values_list("nombre", "resultado"))
    assert resultados == {
        "valido-3.0.csv": ArchivoCargado.Resultado.CARGADO,
        "parcial-3.0.csv": ArchivoCargado.Resultado.CARGADO_CON_ADVERTENCIAS,
        "encabezado-roto.csv": ArchivoCargado.Resultado.NO_SE_PUDO_CARGAR,
    }
    html = cliente_admin.get(f"{INICIO}{carga.pk}/").content.decode()
    assert "3 de 3 archivos procesados" in html and "hx-trigger" not in html
    assert "El encabezado no corresponde a ninguna versión del contrato" in html
    assert "Creado" in html
    # AC-1.5: los sorteos nuevos, con número, fecha y modalidades, en Borrador (nunca publicados).
    assert sorted(Concurso.objects.values_list("numero", flat=True)) == [3420, 3421, 3422, 3423]
    assert not VersionNumeros.objects.filter(estado=EstadoVersion.PUBLICADA).exists()
    assert not VersionPremios.objects.filter(estado=EstadoVersion.PUBLICADA).exists()
    assert Concurso.objects.get(numero=3420).modalidades.count() == 5
    assert OrigenVersion.objects.filter(archivo__nombre="valido-3.0.csv").exists()
    publico = client.get("/resultados/3420/").content.decode()
    assert "Pendiente de validación" in publico


def test_siempre_sale_parcial_queda_no_disponible(cliente_admin):
    """AC-1.6: categorías sin dato "no disponible", nunca 0 ni vacante."""
    subir(cliente_admin, "parcial-3.0.csv")
    confirmar(cliente_admin, ultima_carga())
    procesar()
    concurso = Concurso.objects.get(numero=3423)
    siempre = concurso.modalidades.get(modalidad=Modalidad.SIEMPRE_SALE.value)
    assert not siempre.versiones_premios.exists()
    assert siempre.versiones_numeros.filter(estado=EstadoVersion.BORRADOR).exists()
    tradicional = concurso.modalidades.get(modalidad=Modalidad.PRIMER_SORTEO.value)
    segundo = tradicional.versiones_premios.get().categorias.get(categoria="SEGUNDO")
    assert segundo.ganadores is None and segundo.importe_individual is None  # fila 12 descartada


def test_no_recuperado_y_observados(cliente_admin):
    """AC-1.7, RN-12, RN-13."""
    subir(cliente_admin, "estados-3.0.csv")
    carga = ultima_carga()
    html = cliente_admin.get(f"{INICIO}{carga.pk}/").content.decode()
    assert "No recuperado: no se carga" in html
    assert "Categoría de 5 aciertos: no tiene lugar en las categorías de premios" in html
    confirmar(cliente_admin, carga)
    procesar()
    assert not Concurso.objects.filter(numero=3425).exists()
    segunda = Concurso.objects.get(numero=3424).modalidades.get(
        modalidad=Modalidad.LA_SEGUNDA.value
    )
    premios = segunda.versiones_premios.get()
    assert premios.estado == EstadoVersion.OBSERVADO
    assert premios.motivo_observacion.startswith("Cargado desde el archivo estados-3.0.csv")


def test_las_tres_versiones_se_cargan(cliente_admin):
    """FR-008: 1.0 y 2.0 "Cargado"; los valores coinciden con el archivo."""
    subir(cliente_admin, "valido-1.0.csv", "valido-2.0.csv")
    carga = ultima_carga()
    confirmar(cliente_admin, carga)
    procesar()
    assert set(carga.archivos.values_list("resultado", flat=True)) == {
        ArchivoCargado.Resultado.CARGADO
    }
    vacante_1_0 = (
        Concurso.objects.get(numero=3410)
        .modalidades.get(modalidad=Modalidad.PRIMER_SORTEO.value)
        .versiones_premios.get()
        .categorias.get(categoria="PRIMER")
    )
    assert vacante_1_0.ganadores == 0 and vacante_1_0.importe_individual is None


def test_sin_sesion_y_cuenta_comun(cliente_a):
    assert Client().get(INICIO).status_code == 302
    assert cliente_a.get(INICIO).status_code == 403
