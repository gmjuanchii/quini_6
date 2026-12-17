from django.apps import AppConfig


class SimulacionesConfig(AppConfig):
    """[006] R-07: app sin modelos ni migraciones; nada se guarda (RN-09)."""

    name = "simulaciones"
    default_auto_field = "django.db.models.BigAutoField"
