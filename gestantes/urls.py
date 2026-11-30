from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("registro/", views.registro, name="registro"),
    path("registros/", views.listado, name="listado"),
    path("modelos/", views.modelos_ia, name="modelos_ia"),
    path("registros/<int:pk>/", views.ficha, name="ficha"),
    path("registros/<int:pk>/editar/", views.registro, name="editar"),
]
