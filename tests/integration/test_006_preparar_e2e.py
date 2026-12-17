"""[006] T014: el escenario de la simulación que deja ``preparar_e2e`` (quickstart § 3.B).

Cada combinación de ``SORTEOS_006`` se compara con ``comparar_jugada`` sobre los datos publicados
del sorteo (``datos_concurso``), como lo hará la simulación (RN-02), y debe dar lo que documenta
``e2e/apoyo/datos.ts``. El descarte de la categoría vacante (RN-12) es de la simulación: aquí
solo se comprueba que la categoría alcanzada quedó vacante.
"""

import io
import re
from decimal import Decimal
from pathlib import Path

import pytest
from django.conf import settings as django_settings
from django.core.management import call_command

from dominio.comparacion import (
    AVISO_EN_REVISION,
    Elegibilidad,
    ResultadoPremio,
    comparar_jugada,
)
from dominio.tipos import ORDEN_MODALIDADES
from quini6.management.commands import preparar_e2e
from resultados.consultas import datos_concurso
from resultados.models import Concurso

PS, LS, RV, SS, PE = ORDEN_MODALIDADES
CON = ResultadoPremio.CON_PREMIO
SIN = ResultadoPremio.SIN_PREMIO


def _comparar(numero: int, combinacion) -> dict:
    datos = datos_concurso(Concurso.objects.get(numero=numero))
    return {r.modalidad: r for r in comparar_jugada(frozenset(combinacion), datos)}


def _caso(clave: str) -> dict:
    return _comparar(*preparar_e2e.SORTEOS_006[clave])


def _con_premio(resultados: dict) -> set:
    return {m for m, r in resultados.items() if r.resultado_premio is CON}


@pytest.fixture
def escenario(settings, tmp_path, monkeypatch):
    monkeypatch.setattr(preparar_e2e, "CREDENCIALES", tmp_path / ".credenciales.json")
    monkeypatch.setattr(preparar_e2e, "DATOS_CARGAS", tmp_path / "cargas")
    monkeypatch.setattr(preparar_e2e, "TOTAL_EXTRACCIONES", 1)
    settings.DEBUG, settings.QUINI6_E2E = True, True
    call_command("preparar_e2e", stdout=io.StringIO())


@pytest.mark.django_db(transaction=True)
def test_reglas_de_hu02_en_los_sorteos_de_2025(escenario):
    """AC-2.2 a AC-2.12 y AC-2.14 con la combinación de cada caso."""
    r = _caso("revancha_cinco")  # AC-2.2
    assert (r[RV].aciertos, r[RV].resultado_premio) == (5, SIN)
    assert not _con_premio(r)

    r = _caso("tres_mas_tres")  # AC-2.3
    assert (r[PS].aciertos, r[LS].aciertos) == (3, 3)
    assert not _con_premio(r)

    r = _caso("dos_modalidades")  # AC-2.4
    assert _con_premio(r) == {PS, LS}
    assert (r[PS].codigo_categoria, r[PS].importe) == ("TERCER", Decimal("9500.00"))
    assert (r[LS].codigo_categoria, r[LS].importe) == ("SEGUNDO", Decimal("1250000.00"))

    r = _caso("importe_pendiente")  # AC-2.5
    assert _con_premio(r) == {PS, LS}
    assert all(r[m].importe is None and r[m].importe_pendiente for m in (PS, LS))
    assert (r[PS].codigo_categoria, r[LS].codigo_categoria) == ("PRIMER", "TERCER")

    r = _caso("borrador")  # AC-2.6: La Segunda y Revancha en Borrador no aportan
    assert not _con_premio(r)
    assert r[LS].resultado_premio is None and r[RV].resultado_premio is None
    assert not r[LS].publicado and not r[RV].publicado

    r = _caso("en_revision")  # AC-2.7
    assert _con_premio(r) == {PS}
    assert AVISO_EN_REVISION in r[PS].avisos
    assert r[PS].importe == Decimal("250000000.00")

    r = _caso("extra_incompleto")  # AC-2.8: sin La Segunda, Premio Extra no se evalúa
    assert not _con_premio(r)
    assert r[PE].resultado_premio is None and not r[PE].publicado
    # Con solo Primer Sorteo y Revancha, la combinación ya está entera en el conjunto.
    combinacion = frozenset(preparar_e2e.SORTEOS_006["extra_incompleto"][1])
    assert combinacion <= r[PS].numeros_oficiales | r[RV].numeros_oficiales

    r = _caso("extra_repartido")  # AC-2.9
    assert _con_premio(r) == {PE}
    assert (r[PE].aciertos, r[PE].importe) == (6, Decimal("4500000.00"))
    assert max(r[m].aciertos for m in (PS, LS, RV)) < 4

    r = _caso("revancha_con_extra")  # AC-2.10
    assert _con_premio(r) == {RV}
    assert r[RV].importe == Decimal("80000000.00")
    assert r[PE].elegibilidad is Elegibilidad.EXCLUIDA

    r = _caso("siempre_sale_cinco")  # AC-2.11, ganadora de 5
    assert _con_premio(r) == {SS}
    assert (r[SS].aciertos, r[SS].importe) == (5, Decimal("4500000.00"))
    r = _caso("siempre_sale_ganadora_seis")  # AC-2.11, ganadora de 6
    assert (r[SS].aciertos, r[SS].resultado_premio) == (5, SIN)
    assert not _con_premio(r)

    r = _caso("siempre_sale_sin_ganadora")  # AC-2.12
    assert r[SS].resultado_premio is ResultadoPremio.PENDIENTE_DETERMINACION
    assert not _con_premio(r)

    r = _caso("vacante")  # AC-2.14: la simulación lo descarta por la categoría vacante
    assert _con_premio(r) == {PS}
    numero = preparar_e2e.SORTEOS_006["vacante"][0]
    primer = (
        datos_concurso(Concurso.objects.get(numero=numero)).bloque_premios(PS).categoria("PRIMER")
    )
    assert (primer.ganadores, primer.importe_individual) == (0, Decimal("0.00"))


@pytest.mark.django_db(transaction=True)
def test_combinaciones_serie_jugada_2015_y_conteos(escenario):
    """AC-1.5, AC-5.1, AC-2.15 (precondición) y que nada cambie las cantidades de [005] HU-11."""
    from dominio.filtros_sorteos import FiltrosSorteos
    from dominio.revision_sorteo import SituacionRevision
    from jugadas.models import Jugada
    from resultados.consultas import ids_filtrados
    from resultados.models import VersionNumeros

    # AC-1.5: sin premio en ningún sorteo publicado.
    for concurso in Concurso.objects.all():
        r = _comparar(concurso.numero, preparar_e2e.COMBINACION_SIN_PREMIOS)
        assert not _con_premio(r), concurso.numero

    # AC-5.1: 24 premios en el período de la serie, todos con importe y sin pendientes.
    desde, hasta = preparar_e2e.PERIODO_SERIE
    resultados = [
        resultado
        for concurso in Concurso.objects.filter(fecha_sorteo__range=(desde, hasta))
        for resultado in _comparar(concurso.numero, preparar_e2e.COMBINACION_CON_PREMIOS).values()
    ]
    premios = [r for r in resultados if r.resultado_premio is CON]
    assert len(premios) == 24
    assert all(r.codigo_categoria == "TERCER" and r.importe > 0 for r in premios)
    assert not any(
        r.resultado_premio is not CON and r.resultado_premio is not SIN for r in resultados
    )

    # AC-2.15: la jugada de 2015 se registró antes de publicar los números del sorteo.
    numero, combinacion = preparar_e2e.SORTEOS_006["primer_premio_2015"]
    jugada = Jugada.objects.get(concurso__numero=numero, usuario__email="usuaria@e2e.local")
    assert jugada.numeros == frozenset(combinacion)
    publicada = VersionNumeros.objects.get(
        modalidad_concurso__concurso__numero=numero,
        modalidad_concurso__modalidad=PS.value,
        estado="PUBLICADA",
    ).publicada_en
    assert jugada.creada_en < publicada

    # [005] HU-11: el Borrador de AC-2.6 queda "Con advertencias", no "Listo" ni "Con errores".
    ids = ids_filtrados(FiltrosSorteos(revision=SituacionRevision.CON_ADVERTENCIAS))[0]
    numeros = set(Concurso.objects.filter(id__in=ids).values_list("numero", flat=True))
    assert preparar_e2e.SORTEOS_006["borrador"][0] in numeros


def test_datos_ts_tiene_las_mismas_combinaciones():
    """e2e/apoyo/datos.ts repite los sorteos y combinaciones de preparar_e2e."""
    texto = (Path(django_settings.BASE_DIR) / "e2e" / "apoyo" / "datos.ts").read_text("utf-8")

    def lista(numeros) -> str:
        return "[" + ", ".join(str(n) for n in numeros) + "]"

    for clave, (numero, combinacion) in preparar_e2e.SORTEOS_006.items():
        camello = re.sub(r"_(\w)", lambda m: m.group(1).upper(), clave)
        linea = f"{camello}: {{ sorteo: {numero}, combinacion: {lista(combinacion)} }}"
        assert linea in texto, linea
    con, sin = preparar_e2e.COMBINACION_CON_PREMIOS, preparar_e2e.COMBINACION_SIN_PREMIOS
    assert f"COMBINACION_CON_PREMIOS = {lista(con)} as const" in texto
    assert f"COMBINACION_SIN_PREMIOS = {lista(sin)} as const" in texto
    desde, hasta = preparar_e2e.PERIODO_SERIE
    assert f'serie: {{ desde: "{desde}", hasta: "{hasta}", premios: 24 }}' in texto
    numero = preparar_e2e.SORTEOS_006["primer_premio_2015"][0]
    assert f'jugada2015: {{ perfil: "usuaria", sorteo: {numero} }}' in texto


@pytest.mark.django_db
def test_reglas_en_2015_y_jugada_registrada():
    """AC-2.1 y AC-2.15: el sorteo de 2015 se evalúa con [001] RN-49 a RN-54 (RN-11), en la
    simulación y en la comparación de la jugada de "usuaria"."""
    from jugadas.models import Jugada
    from tests.fabricas import crear_usuario

    usuaria = crear_usuario("usuaria@e2e.local")
    preparar_e2e.Command()._sorteos_006(usuaria)
    numero, combinacion = preparar_e2e.SORTEOS_006["primer_premio_2015"]
    jugada = Jugada.objects.get(concurso__numero=numero)
    for numeros in (combinacion, jugada.numeros):
        r = _comparar(numero, numeros)
        assert _con_premio(r) == {PS}
        assert (r[PS].codigo_categoria, r[PS].importe) == ("PRIMER", Decimal("250000000.00"))
