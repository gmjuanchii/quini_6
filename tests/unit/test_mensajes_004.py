"""[004] R-19, FR-029: los textos de la spec 004 están en el catálogo único con su redacción."""

from dominio.mensajes import MENSAJES, mensaje
from tests.contrato_mensajes import (
    CATALOGO_004,
    SECCIONES_005,
    leer_tabla,
    normalizar,
    retiradas_005,
    secciones_005,
)


def _contrato_004_vigente() -> dict[str, str]:
    """El contrato [004] sin las claves que la spec 005 ya reescribió o retiró ([005] T005)."""
    reescritas = set(secciones_005(SECCIONES_005)) | retiradas_005(SECCIONES_005)
    return {k: v for k, v in leer_tabla(CATALOGO_004).items() if k not in reescritas}


def test_cada_clave_del_contrato_004_esta_en_el_catalogo_con_el_mismo_texto():
    contrato = _contrato_004_vigente()
    assert len(contrato) > 100
    faltan = sorted(k for k in contrato if k not in MENSAJES)
    distintos = {
        k: (MENSAJES[k], v) for k, v in contrato.items() if normalizar(MENSAJES.get(k, v)) != v
    }
    assert not faltan, faltan
    assert not distintos, distintos


def test_el_listado_se_llama_administrar_sorteos():
    """[004] AC-3.2, contracts/mensajes.md § 1."""
    assert MENSAJES["admin.titulo_listado"] == "Administrar sorteos"
    assert MENSAJES["admin.crear"] == "Cargar sorteo"


def test_textos_citados_por_la_spec():
    """[004] AC-1.4, AC-1.8, AC-1.11."""
    assert mensaje("carga.fila_numero", fila=12, valor="47", columna="numero_3") == (
        "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45"
    )
    assert MENSAJES["carga.motivo_encabezado"] == (
        "El encabezado no corresponde a ninguna versión del contrato"
    )
    assert mensaje("carga.archivo_excedido", nombre="grande.csv") == (
        "El archivo grande.csv supera el tamaño máximo de 5 MB"
    )
    assert MENSAJES["carga.lote_excedido"] == "El lote supera el máximo de 20 archivos o 50 MB"
    assert MENSAJES["carga.motivo_fin_de_linea"].endswith("\\r\\n, como exige el contrato")


def test_la_ampliacion_esta_en_el_contrato_y_en_el_catalogo():
    """[004] R-28, P-06: § 6 a § 9 de contracts/mensajes.md (HU-06 a HU-09)."""
    contrato = _contrato_004_vigente()
    for prefijo in ("listado.", "revision.", "lote.", "eliminar."):
        claves = [k for k in contrato if k.startswith(prefijo)]
        assert claves, prefijo
        assert all(contrato[k] == normalizar(MENSAJES[k]) for k in claves)
    assert "form.trabajando_preparar" in contrato
    assert "historial.publicacion_lote" in contrato


def test_textos_de_la_ampliacion_citados_por_la_spec():
    """[004] RN-22, AC-6.1, AC-7.2, AC-8.1, AC-9.2, AC-9.4."""
    assert MENSAJES["revision.con_errores"] == "Con errores bloqueantes"
    assert MENSAJES["revision.individual"] == "Requiere publicación individual"
    assert mensaje("listado.rango", desde=1, hasta=50, total=523) == "Sorteos 1 a 50 de 523"
    assert mensaje("revision.bloques", situacion="Con errores bloqueantes", n=2) == (
        "Con errores bloqueantes: 2 bloques"
    )
    assert mensaje("lote.sin_filtros", n=520) == (
        "No hay filtros aplicados: se publican los bloques listos de todos los sorteos (520)."
    )
    assert mensaje("eliminar.jugadas", n=3) == "Se eliminan 3 jugadas de usuarios"
    assert mensaje("eliminar.hecho", numero=3205) == "Se eliminó el sorteo N.º 3205."
    assert MENSAJES["lote.col_premios"] == "Premios"
