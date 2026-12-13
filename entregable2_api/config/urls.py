"""Rutas del proyecto."""

from django.urls import include, path

from romanos import views

handler404 = "romanos.views.recurso_no_encontrado"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("api/v1/", include("romanos.urls")),
]
