"""[003] R-23, T032, T097: datos deterministas para los recorridos E2E."""

import io
import json
import re
from pathlib import Path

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
    """[004] T132, [005] T011: 111 sorteos de 2023 y 2024; los 105 comunes con todos sus bloques
    publicados (HU-10) y, al final, los casos especiales de quickstart § 7 (sin "observado")."""
    from resultados.consultas import resumen_por_bloque

    monkeypatch.setattr(preparar_e2e, "DATOS_CARGAS", tmp_path / "cargas")
    monkeypatch.setattr(preparar_e2e, "TOTAL_EXTRACCIONES", 1)
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", stdout=io.StringIO())
    primero = preparar_e2e.PRIMER_SORTEO_AMPLIACION
    sorteos = Concurso.objects.filter(numero__gte=primero, numero__lt=primero + 111)
    assert sorteos.count() == preparar_e2e.SORTEOS_AMPLIACION == 111
    assert {d.year for d in sorteos.dates("fecha_sorteo", "year")} == {2023, 2024}
    comunes = list(sorteos.filter(numero__lt=primero + 105).values_list("id", flat=True))
    resumenes = resumen_por_bloque(comunes)
    assert len(comunes) == 105
    assert not any(r.tiene_pendientes for r in resumenes.values())


def _situaciones(hoy=None):
    """Conteo de cada situación de revisión con la misma evaluación que el filtro "Revisión"."""
    from dominio.filtros_sorteos import FiltrosSorteos
    from dominio.revision_sorteo import SituacionRevision
    from resultados.consultas import ids_filtrados

    return {s: len(ids_filtrados(FiltrosSorteos(revision=s), hoy)[0]) for s in SituacionRevision}


@pytest.mark.django_db(transaction=True)
def test_datos_de_la_spec_005(settings, credenciales, tmp_path, monkeypatch):
    """[005] T011: exactamente 3 "Listo para publicar" y 2 "Con errores bloqueantes" en todo el
    conjunto (HU-11), 105 sorteos totalmente publicados (HU-10) y los casos de AC-1.3, AC-1.4,
    AC-1.6, AC-5.5 y AC-6.9."""
    from dominio.filtros_sorteos import FiltrosSorteos
    from dominio.revision_sorteo import SituacionRevision
    from dominio.tipos import Modalidad
    from jugadas.models import Jugada
    from resultados.consultas import concursos_sin_informacion, ids_filtrados, resumen_por_bloque
    from resultados.models import VersionNumeros

    monkeypatch.setattr(preparar_e2e, "DATOS_CARGAS", tmp_path / "cargas")
    monkeypatch.setattr(preparar_e2e, "TOTAL_EXTRACCIONES", 1)
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", stdout=io.StringIO())

    conteo = _situaciones()
    assert conteo[SituacionRevision.LISTO] == 3
    assert conteo[SituacionRevision.CON_ERRORES] == 2
    casos = preparar_e2e.SORTEOS_005
    con_errores = {casos["observado"], preparar_e2e.PRIMER_SORTEO_AMPLIACION + 105}  # sin_fuente
    filtros = FiltrosSorteos(revision=SituacionRevision.CON_ERRORES)
    numeros = Concurso.objects.filter(id__in=ids_filtrados(filtros)[0]).values_list("numero")
    assert {n for (n,) in numeros} == con_errores

    # AC-5.5: 9 bloques; 7 publicados y 2 sin cargar · 5 publicados, 3 sin cargar y 1 observado.
    por_numero = {c.numero: c.id for c in Concurso.objects.filter(numero__in=casos.values())}
    resumenes = resumen_por_bloque(list(por_numero.values()))
    assert not resumenes[por_numero[casos["parcial"]]].tiene_pendientes
    assert resumenes[por_numero[casos["correccion"]]].tiene_pendientes
    assert not Concurso.objects.get(numero=casos["sin_modalidades"]).modalidades.exists()

    # AC-1.3, AC-1.4: el 3319 con exactamente 1 jugada, con 1 acierto en Primer Sorteo.
    jugadas = Jugada.objects.filter(concurso__numero=preparar_e2e.SORTEO_UNA_JUGADA)
    assert jugadas.count() == 1
    sorteados = VersionNumeros.objects.get(
        modalidad_concurso__concurso__numero=preparar_e2e.SORTEO_UNA_JUGADA,
        modalidad_concurso__modalidad=Modalidad.PRIMER_SORTEO.value,
        estado="PUBLICADA",
    ).numeros
    assert len(set(jugadas.get().numeros) & set(sorteados)) == 1

    # AC-1.4: período de Siempre Sale con exactamente 1 sorteo sin información.
    desde, hasta = preparar_e2e.PERIODO_UN_HUECO
    assert concursos_sin_informacion(Modalidad.SIEMPRE_SALE, desde, hasta) == 1

    # e2e/apoyo/datos.ts: el total de "Todos los sorteos" (todos los sorteos) es el de DATOS_005.
    datos = (Path(settings.BASE_DIR) / "e2e" / "apoyo" / "datos.ts").read_text(encoding="utf-8")
    assert Concurso.objects.count() == int(re.search(r"totalPublico: (\d+)", datos).group(1))

    # Auditoría § 10: una jugada de usuaria en un sorteo sin resultados (editable y eliminable).
    assert Jugada.objects.filter(concurso__numero=3320, usuario__email="usuaria@e2e.local").exists()


@pytest.mark.django_db(transaction=True)
def test_opcion_sorteos_completa_sin_cambiar_los_conteos(
    settings, credenciales, tmp_path, monkeypatch
):
    """[005] NFR-007, quickstart 11.6: ``--sorteos N`` completa hasta N sorteos publicados."""
    from dominio.revision_sorteo import SituacionRevision

    monkeypatch.setattr(preparar_e2e, "DATOS_CARGAS", tmp_path / "cargas")
    monkeypatch.setattr(preparar_e2e, "TOTAL_EXTRACCIONES", 1)
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", "--sorteos", "400", stdout=io.StringIO())
    assert Concurso.objects.count() == 400
    conteo = _situaciones()
    assert conteo[SituacionRevision.LISTO] == 3
    assert conteo[SituacionRevision.CON_ERRORES] == 2
