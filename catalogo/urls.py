from django.urls import path
from . import views

urlpatterns = [
    path("", views.lista, name="lista"),
    path("diseno/<int:pk>/", views.detalle, name="detalle"),
    path("seleccion/", views.seleccion, name="seleccion"),
    path("seleccion/alternar/<int:pk>/", views.alternar, name="alternar"),
    path("seleccion/vaciar/", views.vaciar, name="vaciar"),
    path("panel/subir/", views.subida_multiple, name="subida_multiple"),
]
