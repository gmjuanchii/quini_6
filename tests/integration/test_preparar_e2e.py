"""[003] R-23, T032, T097: datos deterministas para los recorridos E2E."""

import io
import json

import pytest
from django.core.management import CommandError, call_command

from cuentas.models import Usuario
from extracciones.models import Extraccion
from quini6.management.commands import preparar_e2e
from resultados.models import Concurso


@pytest.fixture
def credenciales(tmp_path, monkeypatch):
    ruta = tmp_path / ".credenciales.json"
    monkeypatch.setattr(preparar_e2e, "CREDENCIALES", ruta)
    return ruta


@pytest.mark.django_db(transaction=True)
def test_se_niega_sin_debug_y_e2e(settings, credenciales):
    settings.DEBUG, settings.QUINI6_E2E = False, False
    with pytest.raises(CommandError):
        call_command("preparar_e2e")
    assert not credenciales.exists()


@pytest.mark.django_db(transaction=True)
def test_vacio_solo_crea_las_cuentas(settings, credenciales):
    """T097: ``--vacio`` deja la base sin sorteos, jugadas ni extracciones (HU-08)."""
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", "--vacio", stdout=io.StringIO())
    assert Concurso.objects.count() == 0
    assert Extraccion.objects.count() == 0
    datos = json.loads(credenciales.read_text(encoding="utf-8"))
    assert {"admin", "usuaria", "sinjugadas"} <= set(datos)
    assert Usuario.objects.filter(email=datos["admin"]["correo"], es_administrador=True).exists()


@pytest.mark.django_db(transaction=True)
def test_datos_de_la_carga_004(settings, credenciales, tmp_path, monkeypatch):
    """[004] T060: dos administradores, una cuenta común, el 3426 publicado a mano (números y
    premios, sin origen de archivo) y los archivos de muestra en e2e/datos/cargas/."""
    from resultados.models import EstadoVersion, OrigenVersion, VersionPremios

    monkeypatch.setattr(preparar_e2e, "DATOS_CARGAS", tmp_path / "cargas")
    monkeypatch.setattr(preparar_e2e, "TOTAL_EXTRACCIONES", 1)
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", stdout=io.StringIO())
    assert Usuario.objects.filter(es_administrador=True).count() == 2
    assert Usuario.objects.filter(es_administrador=False).exists()
    concurso = Concurso.objects.get(numero=preparar_e2e.SORTEO_PUBLICADO)
    publicados = VersionPremios.objects.filter(
        modalidad_concurso__concurso=concurso, estado=EstadoVersion.PUBLICADA
    )
    assert publicados.count() == 5
    assert not OrigenVersion.objects.filter(
        version_premios__modalidad_concurso__concurso=concurso
    ).exists()
    archivos = {p.name for p in (tmp_path / "cargas").iterdir()}
    assert {"valido-3.0.csv", "parcial-3.0.csv", "encabezado-roto.csv", "grande.csv"} <= archivos


@pytest.mark.django_db(transaction=True)
def test_datos_de_la_ampliacion_004(settings, credenciales, tmp_path, monkeypatch):
    """[004] T132: 120 sorteos de 2023 y 2024 con los casos de quickstart § 7; ninguno publica
    números (las estadísticas de los guiones de [003] no cambian)."""
    from resultados.models import VersionNumeros

    monkeypatch.setattr(preparar_e2e, "DATOS_CARGAS", tmp_path / "cargas")
    monkeypatch.setattr(preparar_e2e, "TOTAL_EXTRACCIONES", 1)
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", stdout=io.StringIO())
    primero = preparar_e2e.PRIMER_SORTEO_AMPLIACION
    sorteos = Concurso.objects.filter(numero__gte=primero, numero__lt=primero + 120)
    assert sorteos.count() == 120
    assert {d.year for d in sorteos.dates("fecha_sorteo", "year")} == {2023, 2024}
    assert not VersionNumeros.objects.filter(
        modalidad_concurso__concurso__in=sorteos, estado="PUBLICADA"
    ).exists()
