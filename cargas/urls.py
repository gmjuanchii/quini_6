"""[004] contracts/rutas.md § 1: rutas de la carga de archivos. Todas de nivel Admin."""

from django.urls import path

from cargas import views

urlpatterns = [
    path("administracion/cargas/", views.inicio),
    path("administracion/cargas/<int:id>/", views.carga),
    path("administracion/cargas/<int:id>/confirmar/", views.confirmar),
    path("administracion/cargas/<int:id>/archivos/<int:orden>/", views.descargar),
]
