from django.urls import path

from simulaciones import views

urlpatterns = [
    path("simulacion/", views.index, name="simulacion"),  # [006] R-08
]
