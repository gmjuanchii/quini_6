"""Rutas de administración de contracts/rutas.md."""

from django.urls import path, register_converter

from dominio.tipos import Modalidad
from resultados import views_admin as v


class ModalidadConverter:
    regex = "primer-sorteo|la-segunda|revancha|siempre-sale|premio-extra"

    def to_python(self, valor: str) -> Modalidad:
        return Modalidad.desde_slug(valor)

    def to_url(self, valor) -> str:
        return valor.slug if isinstance(valor, Modalidad) else str(valor)


class BloqueConverter:
    regex = "numeros|premios"

    def to_python(self, valor: str) -> str:
        return valor

    def to_url(self, valor: str) -> str:
        return valor


register_converter(ModalidadConverter, "modalidad")
register_converter(BloqueConverter, "bloque")

P = "administracion/concursos/"
B = P + "<int:numero>/<modalidad:modalidad>/<bloque:bloque>/"

urlpatterns = [
    path(P, v.listado, name="admin_listado"),
    path(P + "nuevo/", v.nuevo, name="admin_nuevo"),
    # [004] HU-08 (contracts/rutas.md § 5): publicar los sorteos filtrados.
    path(P + "publicaciones/", v.preparar_publicacion, name="admin_lote_preparar"),
    path(P + "publicaciones/<int:id>/", v.publicacion, name="admin_lote"),
    path(
        P + "publicaciones/<int:id>/confirmar/",
        v.confirmar_publicacion,
        name="admin_lote_confirmar",
    ),
    # [004] HU-10 (D-25): eliminar los sorteos seleccionados o filtrados.
    path(P + "eliminaciones/", v.preparar_eliminacion, name="admin_eliminacion_preparar"),
    path(P + "eliminaciones/<int:id>/", v.eliminacion, name="admin_eliminacion"),
    path(
        P + "eliminaciones/<int:id>/confirmar/",
        v.confirmar_eliminacion,
        name="admin_eliminacion_confirmar",
    ),
    path(P + "<int:numero>/", v.panel, name="admin_panel"),
    path(P + "<int:numero>/modificar/", v.modificar, name="admin_modificar"),
    path(P + "<int:numero>/historial/", v.historial, name="admin_historial"),
    path(P + "<int:numero>/eliminar/", v.eliminar, name="admin_eliminar"),  # [004] HU-09
    path(P + "<int:numero>/<modalidad:modalidad>/numeros/", v.numeros, name="admin_numeros"),
    path(P + "<int:numero>/<modalidad:modalidad>/premios/", v.premios, name="admin_premios"),
    path(B + "observar/", v.observar, name="admin_observar"),
    path(B + "resolver/", v.resolver, name="admin_resolver"),
    path(B + "publicar/", v.publicar, name="admin_publicar"),
    path(B + "revision/", v.revision, name="admin_revision"),
    path(B + "quitar-revision/", v.quitar_revision, name="admin_quitar_revision"),
    path(B + "corregir/", v.corregir, name="admin_corregir"),
]
