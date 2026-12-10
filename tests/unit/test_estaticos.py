"""Estáticos en local: scripts y estilos con versión en la dirección; fuentes sin ella."""

import os

from django.contrib.staticfiles import finders

from quini6.estaticos import EstaticosConVersion


def test_script_lleva_la_fecha_de_modificacion():
    version = os.stat(finders.find("js/ui.js")).st_mtime_ns
    assert EstaticosConVersion().url("js/ui.js").endswith(f"/js/ui.js?v={version}")


def test_fuente_sin_version_para_coincidir_con_el_preload():
    url = EstaticosConVersion().url("fuentes/archivo-latin.woff2")
    assert url.endswith("/fuentes/archivo-latin.woff2")


def test_archivo_inexistente_sin_version():
    assert "?v=" not in EstaticosConVersion().url("js/no-existe.js")
