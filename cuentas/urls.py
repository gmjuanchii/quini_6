from django.urls import path

from cuentas import views, views_permisos

urlpatterns = [
    path("registrarse/", views.registrarse, name="registrarse"),
    path("ingresar/", views.ingresar, name="ingresar"),
    path("salir/", views.salir, name="salir"),
    # [004] HU-04: Administrar permisos (contracts/rutas.md § 1)
    path("administracion/permisos/", views_permisos.permisos),
    path("administracion/permisos/<int:id>/quitar/", views_permisos.quitar),
]
