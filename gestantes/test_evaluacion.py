from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import SimpleTestCase, TestCase, TransactionTestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .evaluacion import VERSION, evaluar_registro
from .models import RegistroGestante


class CriteriosDeLaboratorioTests(SimpleTestCase):
    def datos(self, **cambios):
        datos = dict(
            tipo_prueba_glucosa="ttgo_75", condiciones_prueba_confirmadas=True,
            semanas_prueba_glucosa=26, diabetes_previa=False,
            glucosa_ayunas=Decimal("85"), glucosa_1h=Decimal("140"), glucosa_2h=Decimal("120"),
        )
        datos.update(cambios)
        return SimpleNamespace(**datos)

    def test_limites_exactos_y_decimales(self):
        casos = [
            ({"glucosa_ayunas": "91.99", "glucosa_1h": "179.99", "glucosa_2h": "152.99"}, "negativo"),
            ({"glucosa_ayunas": "92"}, "positivo"),
            ({"glucosa_ayunas": "125.99"}, "positivo"),
            ({"glucosa_ayunas": "126"}, "revision"),
            ({"glucosa_1h": "180"}, "positivo"),
            ({"glucosa_2h": "153"}, "positivo"),
            ({"glucosa_2h": "199.99"}, "positivo"),
            ({"glucosa_2h": "200"}, "revision"),
        ]
        for cambios, esperado in casos:
            with self.subTest(cambios=cambios):
                estado, detalle = evaluar_registro(self.datos(**{k: Decimal(v) for k, v in cambios.items()}))
                self.assertEqual(estado, esperado)
                self.assertEqual(detalle["version"], VERSION)
                self.assertTrue(detalle["hallazgos"])

    def test_un_valor_alto_basta_y_una_prueba_incompleta_no_da_negativo(self):
        for field in ("glucosa_ayunas", "glucosa_1h", "glucosa_2h"):
            with self.subTest(faltante=field):
                estado, detalle = evaluar_registro(self.datos(**{field: None}))
                self.assertEqual(estado, "incompleto")
                self.assertTrue(detalle["faltantes"])
        self.assertEqual(evaluar_registro(self.datos(glucosa_ayunas=None, glucosa_1h=Decimal("180")))[0], "positivo")

    def test_no_aplica_umbrales_sin_contexto_de_laboratorio(self):
        for cambios in (
            {"tipo_prueba_glucosa": ""}, {"condiciones_prueba_confirmadas": None},
            {"condiciones_prueba_confirmadas": False}, {"semanas_prueba_glucosa": None},
        ):
            with self.subTest(cambios=cambios):
                self.assertEqual(evaluar_registro(self.datos(**cambios))[0], "incompleto")

    def test_no_confunde_diabetes_previa_ni_antecedente_desconocido(self):
        self.assertEqual(evaluar_registro(self.datos(diabetes_previa=True))[0], "revision")
        self.assertEqual(evaluar_registro(self.datos(diabetes_previa=None))[0], "incompleto")
        self.assertEqual(evaluar_registro(self.datos(diabetes_previa=None, glucosa_ayunas=Decimal("126")))[0], "revision")

    def test_ventana_de_ttgo_y_valores_elevados_fuera_de_ella(self):
        for semana in (24, 28):
            self.assertEqual(evaluar_registro(self.datos(semanas_prueba_glucosa=semana))[0], "negativo")
        for semana in (12, 23, 29, 40):
            self.assertEqual(evaluar_registro(self.datos(semanas_prueba_glucosa=semana))[0], "revision")
        self.assertEqual(evaluar_registro(self.datos(semanas_prueba_glucosa=12, glucosa_ayunas=Decimal("126")))[0], "revision")

    def test_ayunas_aislada_baja_o_ausente_no_descarta_y_no_usa_poscarga(self):
        for glucosa, esperado in ((None, "incompleto"), ("85", "incompleto"), ("92", "positivo"), ("126", "revision")):
            with self.subTest(glucosa=glucosa):
                datos = self.datos(tipo_prueba_glucosa="ayunas", semanas_prueba_glucosa=12,
                                   glucosa_ayunas=Decimal(glucosa) if glucosa else None,
                                   glucosa_1h=Decimal("250"), glucosa_2h=Decimal("250"))
                self.assertEqual(evaluar_registro(datos)[0], esperado)

    def test_no_usa_id_hba1c_etnia_imc_ni_resultados_del_parto(self):
        original = evaluar_registro(self.datos())
        for pk in (1, 2):
            datos = self.datos(pk=pk, hemoglobina_glicosilada=Decimal("8"), etnia="no_blanca",
                               imc_pregestacional=Decimal("40"), peso_recien_nacido=4500,
                               diabetes_gestacional_confirmada=True, resultado_simulado="positivo")
            self.assertEqual(evaluar_registro(datos), original)


class PersistenciaDeEvaluacionTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="prueba_persistencia"))

    def test_un_error_en_la_evaluacion_no_deja_una_ficha_incompleta(self):
        with patch("gestantes.views.actualizar_evaluacion", side_effect=RuntimeError("Fallo de prueba")):
            with self.assertRaises(RuntimeError):
                self.client.post(reverse("registro"), {
                    "fecha_nacimiento": "2000-01-01", "semanas_actuales": "26", "dias_actuales": "0",
                })
        self.assertFalse(RegistroGestante.objects.exists())


class MigracionDeEvaluacionTests(TransactionTestCase):
    def test_migracion_conserva_datos_sin_convertir_ejemplos_en_evaluaciones(self):
        anterior = [("gestantes", "0003_restaurar_resultados_demostrativos")]
        actual = [("gestantes", "0006_entradas_ia_ampliadas")]
        executor = MigrationExecutor(connection)
        executor.migrate(anterior)
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(actual))
        OldRegistro = executor.loader.project_state(anterior).apps.get_model("gestantes", "RegistroGestante")
        previo = OldRegistro.objects.create(
            fecha_nacimiento=date(2000, 1, 1), semanas_actuales=26, glucosa_ayunas=Decimal("95"),
            resultado_simulado="negativo", diabetes_gestacional_confirmada=True,
        )
        MigrationExecutor(connection).migrate(actual)
        record = RegistroGestante.objects.get(pk=previo.pk)
        self.assertEqual(record.resultado_simulado, "negativo")
        self.assertTrue(record.diabetes_gestacional_confirmada)
        self.assertEqual(record.glucosa_ayunas, Decimal("95"))
        self.assertEqual(record.creado_en, previo.creado_en)
        self.assertEqual(record.actualizado_en, previo.actualizado_en)
        self.assertEqual(record.evaluacion_estado, "")
        self.assertEqual(record.evaluacion_detalle, {})
        self.assertIsNone(record.evaluado_en)
        self.assertIsNone(record.condiciones_prueba_confirmadas)
