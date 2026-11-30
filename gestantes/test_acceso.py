from datetime import date
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .cuentas_prueba import CLAVE_PRUEBA, CUENTAS_PRUEBA
from .models import RegistroGestante


class CuentasPruebaTests(TestCase):
    def test_creacion_idempotente_con_hash_y_sin_privilegios_administrativos(self):
        for _ in range(2):
            call_command("crear_cuentas_prueba", stdout=StringIO())
        User = get_user_model()
        self.assertEqual(User.objects.count(), 2)
        for cuenta in CUENTAS_PRUEBA:
            user = User.objects.get(username=cuenta["usuario"])
            self.assertTrue(user.check_password(CLAVE_PRUEBA))
            self.assertNotEqual(user.password, CLAVE_PRUEBA)
            self.assertTrue(user.is_active)
            self.assertFalse(user.is_staff)
            self.assertFalse(user.is_superuser)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_reiniciar_no_restablece_clave_ni_reactiva_cuentas_existentes(self):
        user = get_user_model().objects.create_user(username="investigador", password="OtraClaveDePrueba!", is_active=False)
        previous = user.password
        call_command("crear_cuentas_prueba", stdout=StringIO())
        user.refresh_from_db()
        self.assertEqual(user.password, previous)
        self.assertFalse(user.is_active)


class AccesoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("crear_cuentas_prueba", stdout=StringIO())
        cls.registro = RegistroGestante.objects.create(fecha_nacimiento=date(2000, 1, 1), semanas_actuales=26)

    def test_visitante_debe_autenticarse_para_todas_las_pantallas(self):
        for path in ("/", "/registro/", "/registros/?q=MAT-0001", "/modelos/",
                     f"/registros/{self.registro.pk}/", f"/registros/{self.registro.pk}/editar/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(reverse("login") + "?next="))
                self.assertNotContains(response, "Un registro, toda la información", status_code=302)
        response = self.client.post(reverse("registro"), {"fecha_nacimiento": "2000-01-01", "semanas_actuales": "26"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(RegistroGestante.objects.count(), 1)

    def test_login_publico_ofrece_cuenta_propia_y_conserva_cuentas_de_prueba(self):
        page = self.client.get(reverse("login"))
        self.assertContains(page, "Iniciar sesión")
        self.assertContains(page, "investigador")
        self.assertContains(page, "revisor")
        self.assertContains(page, CLAVE_PRUEBA)
        self.assertContains(page, "Crear cuenta")
        self.assertNotContains(page, "Cerrar sesión")

    def test_ambas_cuentas_entran_y_recuperan_destino_local(self):
        for cuenta in CUENTAS_PRUEBA:
            self.client.logout()
            response = self.client.post(reverse("login"), {
                "username": cuenta["usuario"], "password": CLAVE_PRUEBA,
                "next": reverse("listado") + "?q=MAT-0001",
            })
            self.assertRedirects(response, reverse("listado") + "?q=MAT-0001")
            self.assertContains(self.client.get(reverse("inicio")), "Cerrar sesión")
            self.assertRedirects(self.client.get(reverse("login")), reverse("inicio"))

    def test_clave_incorrecta_no_inicia_sesion_ni_se_devuelve_en_html(self):
        page = self.client.post(reverse("login"), {"username": "investigador", "password": "ClaveIncorrectaABC"})
        self.assertContains(page, "El usuario o la contraseña no son correctos")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertNotContains(page, "ClaveIncorrectaABC")

    def test_next_externo_no_redirige_fuera_de_materna(self):
        for destination in ("https://example.org/externo", "//example.org/externo"):
            self.client.logout()
            response = self.client.post(reverse("login"), {
                "username": "revisor", "password": CLAVE_PRUEBA, "next": destination,
            })
            self.assertRedirects(response, reverse("inicio"))

    def test_logout_solo_post_e_invalida_el_acceso(self):
        self.client.login(username="investigador", password=CLAVE_PRUEBA)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.get(reverse("listado")).status_code, 302)

    def test_csrf_protege_inicio_y_cierre_de_sesion(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("login"), {"username": "investigador", "password": CLAVE_PRUEBA}).status_code, 403)
        client.force_login(get_user_model().objects.get(username="investigador"))
        self.assertEqual(client.post(reverse("logout")).status_code, 403)

    def test_cuenta_de_prueba_no_accede_a_administracion(self):
        self.client.login(username="revisor", password=CLAVE_PRUEBA)
        page = self.client.get("/admin/", follow=True)
        self.assertContains(page, "administración")
        self.assertNotContains(page, "Administración del sitio")


@override_settings(MATERNA_ACCESO_LOCAL=False, AUTHENTICATION_BACKENDS=["gestantes.acceso.AccesoWebBackend"])
class AccesoWebTests(TestCase):
    def test_web_solo_admite_cuentas_con_clave_individual(self):
        User = get_user_model()
        user = User.objects.create_user(username="equipo", password="ClaveIndividual20!")
        User.objects.create_user(username="revisor", password=CLAVE_PRUEBA)
        page = self.client.get(reverse("login"))
        self.assertNotContains(page, CLAVE_PRUEBA)
        self.assertNotContains(page, "Crear cuenta")
        for method in (self.client.get, self.client.post):
            self.assertEqual(method(reverse("crear_cuenta")).status_code, 404)
        with self.assertRaises(CommandError):
            call_command("crear_cuentas_prueba", stdout=StringIO())
        self.assertFalse(self.client.login(username="revisor", password=CLAVE_PRUEBA))
        response = self.client.post(reverse("login"), {"username": user.username, "password": "ClaveIndividual20!"})
        self.assertRedirects(response, reverse("inicio"))
