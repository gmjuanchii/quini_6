"""[004] R-13, AC-1.11, T059: infra/lote-excedido.html (413 del enrutador) usa los textos del
catálogo, enlaza a "Cargar sorteo" y no carga nada externo; Caddy limita el cuerpo en binario."""

import re
from pathlib import Path

from dominio.mensajes import mensaje

RAIZ = Path(__file__).resolve().parents[2]
PAGINA = RAIZ / "infra" / "lote-excedido.html"
CADDYFILE = RAIZ / "infra" / "Caddyfile"


def test_textos_del_catalogo_y_enlace():
    contenido = PAGINA.read_text(encoding="utf-8")
    assert mensaje("carga.lote_excedido") in contenido
    assert f'<a href="/administracion/cargas/">{mensaje("carga.titulo")}</a>' in contenido
    assert mensaje("pie.legal") in contenido
    assert 'lang="es-AR"' in contenido


def test_sin_recursos_externos():
    contenido = PAGINA.read_text(encoding="utf-8")
    assert not re.search(r"\b(?:src|href)=[\"'](?:https?:)?//", contenido)
    assert "<link" not in contenido and "<script" not in contenido


def test_caddyfile_limita_en_binario_y_sirve_la_pagina():
    contenido = CADDYFILE.read_text(encoding="utf-8")
    assert "max_size 53MiB" in contenido
    assert "@subida_cargas path /administracion/cargas/ /api/v1/admin/cargas/" in contenido
    assert "rewrite * /lote-excedido.html" in contenido
    assert "/administracion/cargas/*/archivos/*/" in contenido
