from django.apps import AppConfig


class CargasConfig(AppConfig):
    """[004] R-01: la carga de archivos CSV y su trabajador (``procesar_cargas``)."""

    name = "cargas"
    verbose_name = "Cargas de archivos"
