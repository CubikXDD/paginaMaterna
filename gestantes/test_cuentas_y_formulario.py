from datetime import date
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .forms import RegistroForm
from .models import RegistroGestante


class CuentasDelEquipoTests(TestCase):
    def payload(self, **changes):
        data = {"username": "colega_nuevo", "first_name": "Ana", "password1": "ClavePruebaSolida!528", "password2": "ClavePruebaSolida!528"}
        data.update(changes)
        return data

    def test_registro_publico_crea_cuenta_normal_hash_y_sesion(self):
        self.assertContains(self.client.get(reverse("crear_cuenta")), "Crear cuenta")
        response = self.client.post(reverse("crear_cuenta"), self.payload(is_staff="1", is_superuser="1", is_active="0"))
        self.assertRedirects(response, reverse("inicio"))
        user = get_user_model().objects.get(username="colega_nuevo")
        self.assertEqual(user.first_name, "Ana")
        self.assertTrue(user.check_password(self.payload()["password1"]))
        self.assertNotEqual(user.password, self.payload()["password1"])
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.is_active)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)
        self.assertFalse(RegistroGestante.objects.exists())
        self.assertContains(self.client.get(reverse("registro")), "Guardar y ver resultado")

    def test_usuarios_duplicados_claves_debiles_y_confirmacion_rechazados(self):
        original = get_user_model().objects.create_user(username="COLEGA_NUEVO", password="ClaveAnterior!538")
        for changes, field in (({}, "username"),
                ({"username": "otro", "password2": "distinta"}, "password2"),
                ({"username": "otro", "password1": "12345678", "password2": "12345678"}, "password2")):
            response = self.client.post(reverse("crear_cuenta"), self.payload(**changes))
            self.assertEqual(response.status_code, 200)
            self.assertIn(field, response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)
        original.refresh_from_db()
        self.assertTrue(original.check_password("ClaveAnterior!538"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_registro_y_cuenta_con_csrf_y_cuenta_protegida(self):
        secure = Client(enforce_csrf_checks=True)
        self.assertEqual(secure.post(reverse("crear_cuenta"), self.payload()).status_code, 403)
        for path in ("cuenta", "cambiar_clave"):
            self.assertEqual(self.client.get(reverse(path)).status_code, 302)
        user = get_user_model().objects.create_user(username="colega")
        secure.force_login(user)
        self.assertEqual(secure.post(reverse("cuenta"), {"first_name": "Otra"}).status_code, 403)
        self.assertEqual(secure.post(reverse("cambiar_clave"), {}).status_code, 403)

    def test_mi_cuenta_solo_edita_nombre_del_usuario_actual(self):
        a = get_user_model().objects.create_user(username="ana", first_name="Ana", password="UnaClave!491")
        b = get_user_model().objects.create_user(username="bea", first_name="Bea", password="OtraClave!491")
        previous = a.password
        self.client.force_login(a)
        self.assertRedirects(self.client.get(reverse("crear_cuenta")), reverse("inicio"))
        response = self.client.post(reverse("cuenta"), {"first_name": "Ana Nueva", "id": b.pk, "username": "invasor", "is_superuser": "1", "password": "texto"})
        self.assertRedirects(response, reverse("cuenta"))
        a.refresh_from_db(); b.refresh_from_db()
        self.assertEqual(a.first_name, "Ana Nueva")
        self.assertEqual(a.username, "ana")
        self.assertEqual(a.password, previous)
        self.assertFalse(a.is_superuser)
        self.assertEqual(b.first_name, "Bea")

    def test_cambio_clave_exige_actual_y_mantiene_sesion(self):
        old, new = "ClaveInicial!697", "ClaveActualizada!538"
        user = get_user_model().objects.create_user(username="colega", password=old)
        self.client.force_login(user)
        bad = self.client.post(reverse("cambiar_clave"), {"old_password": "incorrecta", "new_password1": new, "new_password2": new})
        self.assertIn("old_password", bad.context["form"].errors)
        response = self.client.post(reverse("cambiar_clave"), {"old_password": old, "new_password1": new, "new_password2": new})
        self.assertRedirects(response, reverse("cuenta"))
        self.assertContains(self.client.get(reverse("registro")), "Guardar y ver resultado")
        self.client.post(reverse("logout"))
        self.assertFalse(self.client.login(username="colega", password=old))
        self.assertTrue(self.client.login(username="colega", password=new))


class FormularioSimplificadoTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="prueba"))

    def test_formulario_solo_pide_datos_utilizados_y_diagnostico_opcional(self):
        response = self.client.get(reverse("registro"))
        for name in ("etnia", "presion_sistolica", "presion_diastolica", "grasa_visceral", "imc_pregestacional", "hemoglobina", "hemoglobina_glicosilada", "semanas_nacimiento", "dias_nacimiento", "tipo_parto", "peso_recien_nacido"):
            self.assertNotIn(name, RegistroForm().fields)
            self.assertNotContains(response, f'name="{name}"')
        self.assertNotContains(response, "Mediciones generales")
        self.assertNotContains(response, "Seguimiento y datos del parto")
        self.assertContains(response, "Antecedentes y primer control")
        self.assertContains(response, "Diagnóstico médico conocido")

    def test_editar_conserva_campos_anteriores_y_no_acepta_reescritura(self):
        previous = RegistroGestante.objects.create(fecha_nacimiento=date(2000, 1, 1), semanas_actuales=26,
            etnia="no_blanca", hemoglobina=Decimal("12.30"), presion_sistolica=Decimal("115"),
            grasa_visceral=Decimal("40"), semanas_nacimiento=39, dias_nacimiento=2,
            tipo_parto="vaginal", peso_recien_nacido=3200, diabetes_gestacional_confirmada=True)
        response = self.client.post(reverse("editar", args=[previous.pk]), {
            "fecha_nacimiento": "2000-01-01", "semanas_actuales": "26", "dias_actuales": "0",
            "diabetes_gestacional_confirmada": "1", "etnia": "blanca", "hemoglobina": "19",
            "presion_sistolica": "140", "grasa_visceral": "70", "semanas_nacimiento": "40",
            "dias_nacimiento": "5", "tipo_parto": "cesarea", "peso_recien_nacido": "4500"})
        self.assertEqual(response.status_code, 302)
        previous.refresh_from_db()
        self.assertEqual(previous.etnia, "no_blanca")
        self.assertEqual(previous.hemoglobina, Decimal("12.30"))
        self.assertEqual(previous.presion_sistolica, Decimal("115"))
        self.assertEqual(previous.grasa_visceral, Decimal("40"))
        self.assertEqual(previous.semanas_nacimiento, 39)
        self.assertEqual(previous.dias_nacimiento, 2)
        self.assertEqual(previous.tipo_parto, "vaginal")
        self.assertEqual(previous.peso_recien_nacido, 3200)
        self.assertTrue(previous.diabetes_gestacional_confirmada)
        page = self.client.get(reverse("ficha", args=[previous.pk]))
        self.assertContains(page, "Información conservada de versiones anteriores")
        self.assertContains(page, "12.30 g/dL")
