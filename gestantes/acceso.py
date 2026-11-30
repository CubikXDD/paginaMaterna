from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import FormView, UpdateView

from .cuentas_prueba import CLAVE_PRUEBA, CUENTAS_PRUEBA


class FormularioAcceso(AuthenticationForm):
    username = forms.CharField(label="Usuario", max_length=150, widget=forms.TextInput(attrs={
        "class": "form-control", "autocomplete": "username", "autofocus": True,
        "placeholder": "Tu usuario", "autocapitalize": "none", "spellcheck": "false",
    }))
    password = forms.CharField(label="Contraseña", strip=False, widget=forms.PasswordInput(attrs={
        "class": "form-control", "autocomplete": "current-password", "placeholder": "Tu contraseña",
    }))
    error_messages = {
        "invalid_login": "El usuario o la contraseña no son correctos. Revisa los datos e inténtalo otra vez.",
        "inactive": "Esta cuenta no está activa.",
    }


class AccesoView(LoginView):
    template_name = "registration/login.html"
    authentication_form = FormularioAcceso
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if settings.MATERNA_ACCESO_LOCAL:
            context.update(cuentas_prueba=CUENTAS_PRUEBA, clave_prueba=CLAVE_PRUEBA)
        return context


class AccesoWebBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if password == CLAVE_PRUEBA:
            return None
        return super().authenticate(request, username=username, password=password, **kwargs)


def estilizar(form):
    for name, field in form.fields.items():
        field.widget.attrs["class"] = "form-control"
        field.widget.attrs["aria-describedby"] = f"id_{name}_help"
        if name == "username":
            field.widget.attrs.update(autocomplete="username", autocapitalize="none", spellcheck="false")
        if isinstance(field.widget, forms.PasswordInput):
            field.widget.attrs["autocomplete"] = "current-password" if name == "old_password" else "new-password"


class FormularioNuevaCuenta(UserCreationForm):
    first_name = forms.CharField(label="Nombre para mostrar", max_length=150)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "first_name")
        labels = {"username": "Usuario"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        estilizar(self)


@method_decorator(login_not_required, name="dispatch")
class CrearCuentaView(FormView):
    template_name = "registration/crear_cuenta.html"
    form_class = FormularioNuevaCuenta
    success_url = reverse_lazy("inicio")

    def dispatch(self, request, *args, **kwargs):
        if not settings.MATERNA_ACCESO_LOCAL:
            raise Http404
        if request.user.is_authenticated:
            return redirect("inicio")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        with transaction.atomic():
            user = form.save()
        login(self.request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(self.request, "Tu cuenta está lista. Ya puedes trabajar con las fichas del equipo.")
        return super().form_valid(form)


class FormularioCuenta(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("first_name",)
        labels = {"first_name": "Nombre para mostrar"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        estilizar(self)


class CuentaView(UpdateView):
    template_name = "registration/cuenta.html"
    form_class = FormularioCuenta
    success_url = reverse_lazy("cuenta")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Nombre actualizado.")
        return super().form_valid(form)


class FormularioCambiarClave(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        estilizar(self)


class CambiarClaveView(PasswordChangeView):
    template_name = "registration/cambiar_clave.html"
    form_class = FormularioCambiarClave
    success_url = reverse_lazy("cuenta")

    def form_valid(self, form):
        messages.success(self.request, "Contraseña actualizada.")
        return super().form_valid(form)
