"""[005] AC-2.7, R-16, T034: la barra del navegador (`theme-color`) toma el fondo de cada tema."""

import re
from pathlib import Path

from django.conf import settings
from django.template import Context, Template

from quini6.tema import COLOR_TEMA


def _fondos() -> list[str]:
    css = (Path(settings.BASE_DIR) / "ui" / "tokens.css").read_text(encoding="utf-8")
    return [v.upper() for v in re.findall(r"--q-background:\s*(#[0-9a-fA-F]{6})", css)]


def test_los_colores_son_los_fondos_de_tokens_css():
    claro, oscuro, oscuro_dispositivo = _fondos()
    assert COLOR_TEMA["claro"] == claro
    assert COLOR_TEMA["oscuro"] == oscuro == oscuro_dispositivo


def _metas(tema_actual: str) -> list[str]:
    html = Template('{% include "base.html" %}').render(
        Context({"tema_actual": tema_actual, "color_tema": COLOR_TEMA})
    )
    return re.findall(r'<meta name="theme-color"[^>]*>', html)


def test_un_meta_con_el_tema_elegido_y_dos_con_media_segun_el_dispositivo():
    (claro,) = _metas("claro")
    assert f'content="{COLOR_TEMA["claro"]}"' in claro and "media" not in claro
    (oscuro,) = _metas("oscuro")
    assert f'content="{COLOR_TEMA["oscuro"]}"' in oscuro
    luz, sombra = _metas("dispositivo")
    assert 'media="(prefers-color-scheme: light)"' in luz and COLOR_TEMA["claro"] in luz
    assert 'media="(prefers-color-scheme: dark)"' in sombra and COLOR_TEMA["oscuro"] in sombra
