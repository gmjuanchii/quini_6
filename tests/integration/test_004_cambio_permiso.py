"""[004] RN-19: el historial de permisos es de solo agregado (T094)."""

import pytest

from cuentas.models import CambioPermiso
from tests.fabricas import crear_usuario

pytestmark = pytest.mark.django_db


@pytest.fixture
def cambio(db):
    return CambioPermiso.objects.create(
        autor=None, cuenta=crear_usuario("ana@prueba.local"), accion="OTORGAR"
    )


def test_el_queryset_rechaza_update_y_delete(cambio):
    with pytest.raises(PermissionError):
        CambioPermiso.objects.update(accion="QUITAR")
    with pytest.raises(PermissionError):
        CambioPermiso.objects.all().delete()


def test_el_modelo_rechaza_guardar_una_fila_existente_y_borrarla(cambio):
    cambio.accion = "QUITAR"
    with pytest.raises(PermissionError):
        cambio.save()
    with pytest.raises(PermissionError):
        cambio.delete()
    assert CambioPermiso.objects.get().accion == "OTORGAR"
