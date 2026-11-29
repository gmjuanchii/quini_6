"""[004] AC-4.8, RN-18, RN-19, contracts/comandos.md: otorgar_admin y quitar_admin (T093)."""

from io import StringIO

import pytest
from django.core.management import CommandError, call_command

from cuentas.models import CambioPermiso
from tests.fabricas import crear_usuario

pytestmark = pytest.mark.django_db


def _llamar(*argumentos) -> str:
    salida = StringIO()
    call_command(*argumentos, stdout=salida)
    return salida.getvalue()


def test_otorgar_registra_el_cambio_con_autor_consola():
    cuenta = crear_usuario("ana@prueba.local")
    assert "Se otorgó el permiso de administrador a ana@prueba.local." in _llamar(
        "otorgar_admin", "ANA@prueba.local"
    )
    cambio = CambioPermiso.objects.get()
    assert cambio.autor is None and cambio.cuenta == cuenta and cambio.accion == "OTORGAR"


def test_otorgar_a_una_administradora_no_registra_nada():
    crear_usuario("ana@prueba.local", admin=True)
    assert "La cuenta ya tiene permiso de administrador." in _llamar(
        "otorgar_admin", "ana@prueba.local"
    )
    assert not CambioPermiso.objects.exists()


@pytest.mark.parametrize("comando", ["otorgar_admin", "quitar_admin"])
def test_correo_inexistente(comando):
    with pytest.raises(CommandError) as error:
        call_command(comando, "nadie@prueba.local")
    assert str(error.value) == "No existe una cuenta con ese correo."
    assert error.value.returncode == 1


def test_quitar_con_otro_administrador():
    crear_usuario("otra@prueba.local", admin=True)
    cuenta = crear_usuario("ana@prueba.local", admin=True)
    assert "Se quitó el permiso de administrador a ana@prueba.local." in _llamar(
        "quitar_admin", "ana@prueba.local"
    )
    cuenta.refresh_from_db()
    assert not cuenta.es_administrador
    assert CambioPermiso.objects.get().accion == "QUITAR"


def test_quitar_al_ultimo_administrador_se_rechaza():
    cuenta = crear_usuario("ana@prueba.local", admin=True)
    with pytest.raises(CommandError) as error:
        call_command("quitar_admin", "ana@prueba.local")
    assert str(error.value).startswith("Debe quedar al menos un administrador.")
    assert error.value.returncode == 1
    cuenta.refresh_from_db()
    assert cuenta.es_administrador
