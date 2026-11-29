"""[004] RN-11, AC-2.4, R-11: "Se pierde un dato publicado" al publicar (T063)."""

from datetime import date
from decimal import Decimal

import pytest

from dominio.tipos import Modalidad
from resultados import servicios
from resultados.models import EstadoVersion, VersionPremios
from tests.fabricas import cargar_premios, crear_concurso, crear_origen_version

pytestmark = pytest.mark.django_db

PUBLICADA = {"UNICO": {"ganadores": 1, "importe_categoria": Decimal("10.00")}}


def _bloque(admin, con_origen: bool):
    concurso = crear_concurso(3500, date(2026, 10, 1))
    vigente = cargar_premios(concurso, Modalidad.REVANCHA, PUBLICADA, estado="PUBLICADA")
    mc = vigente.modalidad_concurso
    nueva = VersionPremios.objects.create(
        modalidad_concurso=mc,
        estado=EstadoVersion.BORRADOR,
        es_correccion=True,
        motivo_correccion="Carga desde el archivo a.csv",
        fuente_descripcion="numerosganadores.com.ar",
        fuente_fecha_consulta=date(2026, 11, 19),
        creada_por=admin,
    )
    nueva.categorias.create(categoria="UNICO", ganadores=None, importe_categoria=Decimal("10.00"))
    if con_origen:
        crear_origen_version(nueva)
    return nueva


def _textos(observaciones):
    return [o.texto for o in observaciones]


def test_advertencia_con_origen(admin):
    nueva = _bloque(admin, con_origen=True)
    _, advertencias = servicios.revisar_para_publicar(nueva)
    assert "Se pierde un dato publicado: Premio Revancha: Ganadores" in _textos(advertencias)


def test_publicar_exige_confirmar_la_advertencia(admin):
    nueva = _bloque(admin, con_origen=True)
    with pytest.raises(servicios.ErrorResultados):
        servicios.publicar(admin, nueva, advertencias_confirmadas=False, cotejo_confirmado=True)
    servicios.publicar(admin, nueva, advertencias_confirmadas=True, cotejo_confirmado=True)
    nueva.refresh_from_db()
    assert nueva.estado == EstadoVersion.PUBLICADA


def test_sin_origen_no_cambia(admin):
    nueva = _bloque(admin, con_origen=False)
    _, advertencias = servicios.revisar_para_publicar(nueva)
    assert not any(t.startswith("Se pierde un dato publicado") for t in _textos(advertencias))
