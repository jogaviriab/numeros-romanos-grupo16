"""Rutas de la aplicación Números romanos."""

from django.urls import path

from . import views

app_name = "romanos"

urlpatterns = [
    path("salud/", views.salud, name="salud"),
    path("menu/", views.menu, name="menu"),
    path("simbolos/", views.simbolos, name="simbolos"),
    path("conversiones/entero-a-romano/", views.entero_a_romano, name="entero_a_romano"),
    path("conversiones/romano-a-entero/", views.romano_a_entero, name="romano_a_entero"),
    path("sesion/", views.sesion, name="sesion"),
    path("sesion/salir/", views.salir, name="salir"),
]
