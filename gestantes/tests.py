from datetime import date, timedelta
from decimal import Decimal
from django.test import Client, TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from .models import RegistroGestante


class FlujoDeRegistroTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(username="prueba_flujo")
        self.client.force_login(self.usuario)

    def payload(self, **changes):
        data = {
            "fecha_nacimiento": "2000-02-09",
            "diabetes_previa": "0", "semanas_actuales": "26", "dias_actuales": "2",
            "numero_embarazos": "2", "glucosa_ayunas": "80.00",
            "tipo_prueba_glucosa": "ttgo_75", "condiciones_prueba_confirmadas": "1",
            "semanas_prueba_glucosa": "26", "glucosa_1h": "140", "glucosa_2h": "120",
        }
        data.update(changes)
        return data

    def crear(self, **changes):
        response = self.client.post(reverse("registro"), self.payload(**changes))
        self.assertEqual(response.status_code, 302)
        return RegistroGestante.objects.latest("pk")

    def test_registro_guarda_y_muestra_resultado_demostrativo(self):
        record = self.crear()
        page = self.client.get(reverse("ficha", args=[record.pk]))
        self.assertEqual(record.resultado_simulado, "")
        self.assertEqual(record.evaluacion_estado, "negativo")
        self.assertIsNone(record.diabetes_gestacional_confirmada)
        self.assertEqual(record.glucosa_ayunas, Decimal("80.00"))
        self.assertFalse(record.diabetes_previa)
        self.assertContains(page, "Resultado demostrativo")
        self.assertContains(page, "Negativo en la prueba de 75 g ingresada")
        self.assertContains(page, "sin validación clínica")
        self.assertNotContains(page, "Evaluación pendiente")

    def test_resultado_depende_de_la_prueba_y_no_del_numero_de_ficha(self):
        primero, segundo = self.crear(), self.crear()
        self.assertEqual(primero.glucosa_ayunas, segundo.glucosa_ayunas)
        self.assertEqual(primero.hemoglobina_glicosilada, segundo.hemoglobina_glicosilada)
        self.assertNotEqual(primero.pk % 2, segundo.pk % 2)
        self.assertEqual(primero.evaluacion_estado, "negativo")
        self.assertEqual(segundo.evaluacion_estado, "negativo")
        for record in (primero, segundo):
            page = self.client.get(reverse("ficha", args=[record.pk]))
            self.assertContains(page, "Negativo en la prueba de 75 g ingresada")
            self.assertNotContains(page, "Evaluación pendiente")

    def test_resultado_falsificado_en_post_no_se_guarda(self):
        for scenario in ("positivo", "negativo"):
            record = self.crear(resultado_simulado=scenario, referencia_demo="invasor", evaluacion_estado=scenario, evaluacion_detalle='{"titulo": "invasor"}')
            self.assertEqual(record.resultado_simulado, "")
            self.assertEqual(record.evaluacion_estado, "negativo")
            self.assertNotEqual(record.evaluacion_detalle["titulo"], "invasor")
            self.assertIsNone(record.referencia_demo)

    def test_datos_desconocidos_son_nulos_y_no_cero(self):
        data = {"fecha_nacimiento": "2000-01-01", "semanas_actuales": "12", "dias_actuales": "0"}
        self.assertEqual(self.client.post(reverse("registro"), data).status_code, 302)
        record = RegistroGestante.objects.get()
        for name in ("glucosa_ayunas", "diabetes_previa", "hemoglobina", "numero_embarazos", "diabetes_gestacional_confirmada"):
            self.assertIsNone(getattr(record, name))
        self.assertEqual(record.evaluacion_estado, "incompleto")

    def test_fecha_futura_rechazada(self):
        data = self.payload(fecha_nacimiento=(timezone.localdate() + timedelta(days=1)).isoformat())
        page = self.client.post(reverse("registro"), data)
        self.assertEqual(page.status_code, 200)
        self.assertIn("fecha_nacimiento", page.context["form"].errors)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_dias_solo_de_cero_a_seis(self):
        page = self.client.post(reverse("registro"), self.payload(dias_actuales="7"))
        self.assertIn("dias_actuales", page.context["form"].errors)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_mediciones_retiradas_no_se_aceptan_por_post(self):
        record = self.crear(presion_sistolica="60", presion_diastolica="80", etnia="no_blanca", hemoglobina="13")
        self.assertIsNone(record.presion_sistolica)
        self.assertIsNone(record.presion_diastolica)
        self.assertIsNone(record.hemoglobina)
        self.assertEqual(record.etnia, "")

    def test_campo_obligatorio_rechazado(self):
        page = self.client.post(reverse("registro"), self.payload(semanas_actuales=""))
        self.assertIn("semanas_actuales", page.context["form"].errors)
        self.assertNotIn("resultado_simulado", page.context["form"].fields)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_datos_del_parto_retirados_no_se_aceptan_por_post(self):
        for changes in ({"dias_nacimiento": "2"}, {"semanas_nacimiento": "10", "dias_nacimiento": "0"}):
            record = self.crear(**changes)
            self.assertIsNone(record.semanas_nacimiento)
            self.assertIsNone(record.dias_nacimiento)

    def test_diagnostico_opcional_se_guarda_separado_sin_parto(self):
        record = self.crear( semanas_nacimiento="39", tipo_parto="cesarea", peso_recien_nacido="3200", diabetes_gestacional_confirmada="1")
        self.assertIsNone(record.dias_nacimiento)
        self.assertIsNone(record.peso_recien_nacido)
        self.assertTrue(record.diabetes_gestacional_confirmada)
        self.assertEqual(record.resultado_simulado, "")
        self.assertEqual(record.evaluacion_estado, "negativo")
        edit = self.client.get(reverse("editar", args=[record.pk]))
        self.assertTrue(edit.context["diagnostico_open"])

    def test_edicion_actualiza_misma_ficha_y_conserva_fecha_y_edad(self):
        record = self.crear()
        original_id, original_date, original_age = record.pk, record.creado_en, record.edad_al_registro
        edit_url = reverse("editar", args=[record.pk])
        page = self.client.get(edit_url)
        self.assertEqual(page.context["form"]["diabetes_previa"].value(), "0")
        changed = self.payload(fecha_nacimiento=record.fecha_nacimiento.isoformat(), glucosa_ayunas="95")
        self.assertEqual(self.client.post(edit_url, changed).status_code, 302)
        record.refresh_from_db()
        self.assertEqual(RegistroGestante.objects.count(), 1)
        self.assertEqual(record.pk, original_id)
        self.assertEqual(record.creado_en, original_date)
        self.assertEqual(record.edad_al_registro, original_age)
        self.assertEqual(record.glucosa_ayunas, Decimal("95"))
        self.assertFalse(record.diabetes_previa)

    def test_busqueda_y_filtro(self):
        a = self.crear()
        b = self.crear()
        page = self.client.get(reverse("listado"), {"q": a.numero_paciente})
        self.assertEqual(list(page.context["page_obj"]), [a])
        page = self.client.get(reverse("listado"), {"q": "<script>alert(1)</script>"})
        self.assertContains(page, "No encontramos esa ficha")
        self.assertNotContains(page, "<script>alert(1)</script>")

    def test_sin_controles_ni_precarga_por_url(self):
        for scenario in ("positivo", "negativo"):
            page = self.client.get(reverse("registro"), {"caso": scenario})
            self.assertNotIn("resultado_simulado", page.context["form"].fields)
            self.assertIsNone(page.context["form"]["fecha_nacimiento"].value())
            self.assertNotContains(page, "Caso de referencia")
            self.assertNotContains(page, 'name="resultado_simulado"')
        self.assertNotContains(self.client.get(reverse("inicio")), "Cargar caso")
        self.assertFalse(RegistroGestante.objects.exists())

    def test_resultado_previo_se_conserva_e_identifica_al_editar(self):
        for scenario in ("positivo", "negativo"):
            record = RegistroGestante.objects.create(fecha_nacimiento=date(2000, 2, 9), semanas_actuales=26, resultado_simulado=scenario)
            page = self.client.get(reverse("ficha", args=[record.pk]))
            self.assertContains(page, f"Ejemplo previo: {scenario}")
            self.assertContains(page, "sin validez clínica")
            edit_url = reverse("editar", args=[record.pk])
            self.client.post(edit_url, self.payload(hemoglobina="13.2", resultado_simulado=""))
            record.refresh_from_db()
            self.assertEqual(record.resultado_simulado, scenario)
            self.assertEqual(record.evaluacion_estado, "negativo")
            page = self.client.get(reverse("ficha", args=[record.pk]))
            self.assertContains(page, "Negativo en la prueba de 75 g ingresada")

    def test_editar_la_prueba_actualiza_la_comparacion_sin_cambiar_diagnostico(self):
        record = self.crear()
        self.client.post(reverse("editar", args=[record.pk]), self.payload(glucosa_ayunas="95"))
        record.refresh_from_db()
        self.assertEqual(record.evaluacion_estado, "positivo")
        self.assertIsNone(record.diabetes_gestacional_confirmada)
        self.assertEqual(RegistroGestante.objects.count(), 1)

    def test_rechaza_valores_postcarga_sin_prueba_75g_y_semanas_futuras(self):
        page = self.client.post(reverse("registro"), self.payload(tipo_prueba_glucosa="ayunas", semanas_prueba_glucosa="27"))
        for field in ("glucosa_1h", "glucosa_2h", "semanas_prueba_glucosa"):
            self.assertIn(field, page.context["form"].errors)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_csrf_obligatorio_para_escrituras(self):
        secure_client = Client(enforce_csrf_checks=True)
        secure_client.force_login(self.usuario)
        self.assertEqual(secure_client.post(reverse("registro"), self.payload()).status_code, 403)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_ficha_inexistente_devuelve_404(self):
        self.assertEqual(self.client.get(reverse("ficha", args=[99999])).status_code, 404)
