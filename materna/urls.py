from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path
from gestantes.acceso import AccesoView, CrearCuentaView, CuentaView, CambiarClaveView

urlpatterns = [
    path("acceso/", AccesoView.as_view(), name="login"),
    path("crear-cuenta/", CrearCuentaView.as_view(), name="crear_cuenta"),
    path("cuenta/", CuentaView.as_view(), name="cuenta"),
    path("cuenta/contrasena/", CambiarClaveView.as_view(), name="cambiar_clave"),
    path("salir/", LogoutView.as_view(), name="logout"),
    path("admin/", admin.site.urls),
    path("", include("gestantes.urls")),
]
