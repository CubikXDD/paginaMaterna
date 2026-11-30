"""Pruebas con ejemplos sintéticos: nunca leen las cohortes reales del proyecto."""
from datetime import date
from decimal import Decimal
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import joblib
import numpy as np
from django.test import SimpleTestCase, TestCase, override_settings
from django.contrib.auth import get_user_model
from django.urls import reverse
from openpyxl import Workbook
from sklearn.dummy import DummyClassifier

from aprendizaje.contrato import CARACTERISTICAS, CARACTERISTICAS_V2, ESQUEMA, ESQUEMA_V2, MODELOS
from aprendizaje.datos import cargar_cohorte
from aprendizaje.entrenar import candidatos, entrenar, metricas, particiones
from .ia import ModelosNoDisponibles, _cargar, evaluar_modelos, leer_manifiesto, ruta_modelo
from .models import RegistroGestante


def matriz_sintetica(n=180):
    X = np.asarray([[14 + i % 40, 18 + (i % 100) / 5, 1 + i % 4, min(i % 2, i % 4)] for i in range(n)], dtype=float)
    y = np.asarray([int(row[0] > 40) for row in X], dtype=int)
    return X, y


def crear_artefactos(root, ampliado=False):
    root = Path(root)
    schema = ESQUEMA_V2 if ampliado else ESQUEMA
    features = CARACTERISTICAS_V2 if ampliado else CARACTERISTICAS
    version = f"{schema}-1234abcd-s42"
    folder = root / f"{version}-20261107120000"
    folder.mkdir()
    X, y = matriz_sintetica()
    if ampliado:
        X = np.column_stack([X, np.zeros(len(y)), 8 + np.arange(len(y)) % 10])
    info = {
        "esquema": schema, "version": version, "entrenado_en": "2026-11-07T12:00:00+00:00",
        "aviso": "Resultado demostrativo sin validación clínica",
        "dependencias": {p: importlib.metadata.version(p) for p in ("scikit-learn", "numpy", "scipy", "joblib")},
        "caracteristicas": [{"clave": x[0], "etiqueta": x[1], "minimo": float(X[:, i].min()),
                             "maximo": float(X[:, i].max())} for i, x in enumerate(features)],
        "cohorte": {"fuente": "https://example.org/datos-sinteticos", "estudio": "https://example.org/estudio",
                    "filas_utilizadas": len(y), "filas_originales": len(y), "limitaciones": ["Datos ficticios de prueba"]},
        "protocolo": {"prueba_reservada": 20, "positivos_prueba": 10, "desarrollo": 160}, "modelos": [],
    }
    modelos = candidatos()
    modelos["random_forest"].set_params(randomforestclassifier__n_estimators=5)
    for key, label in MODELOS:
        model = modelos[key].fit(X, y)
        path = folder / f"{key}.joblib"
        joblib.dump(model, path)
        metrics = metricas(model, X, y)
        info["modelos"].append({"id": key, "nombre": label,
                                "archivo": f"{folder.name}/{path.name}",
                                "sha256": sha256(path.read_bytes()).hexdigest(), "prueba": metrics,
                                "validacion_cruzada": {"roc_auc": {"media": 0.5, "desviacion": 0.0}}})
    info["referencia"] = info["modelos"][0]
    (root / "manifiesto.json").write_text(json.dumps(info), encoding="utf-8")
    return info


class InferenciaIATests(SimpleTestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.settings = override_settings(MATERNA_MODELOS_DIR=Path(self.tmp.name))
        self.settings.enable()
        self.addCleanup(self.settings.disable)
        self.addCleanup(_cargar.cache_clear)
        self.info = crear_artefactos(self.tmp.name)

    def datos(self, **kwargs):
        data = {"edad_inicio_embarazo": 26, "imc_primer_control": Decimal("24"),
                "numero_embarazos": 2, "partos_previos": 0, "diabetes_previa": False}
        data.update(kwargs)
        return SimpleNamespace(**data)

    def test_carga_cuatro_clasificaciones_y_puntajes_sin_probabilidad_personal(self):
        result = evaluar_modelos(self.datos())
        self.assertEqual(result["estado"], "evaluado")
        self.assertEqual([m["id"] for m in result["modelos"]], [m[0] for m in MODELOS])
        self.assertTrue(all("probabilidad" not in m for m in result["modelos"]))
        self.assertEqual(result["version"], self.info["version"])
        muestra = [[result["entradas"][f["clave"]] for f in self.info["caracteristicas"]]]
        for salida, item in zip(result["modelos"], self.info["modelos"]):
            model = joblib.load(Path(self.tmp.name) / item["archivo"])
            self.assertEqual(salida["clase"], model.predict(muestra)[0])
            if hasattr(model, "decision_function"):
                expected = model.decision_function(muestra)[0]
            else:
                sin_gdm, con_gdm = model.predict_proba(muestra)[0]
                expected = con_gdm - sin_gdm
            self.assertAlmostEqual(salida["puntaje"], expected)

    def test_cero_partos_es_valido_y_faltantes_no_son_negativos(self):
        self.assertEqual(evaluar_modelos(self.datos(partos_previos=0))["estado"], "evaluado")
        for key, *_ in CARACTERISTICAS:
            result = evaluar_modelos(self.datos(**{key: None}))
            self.assertEqual(result["estado"], "incompleto")
            self.assertFalse(result["modelos"])
        self.assertEqual(evaluar_modelos(self.datos(diabetes_previa=None))["estado"], "incompleto")
        self.assertEqual(evaluar_modelos(self.datos(diabetes_previa=True))["estado"], "revision")

    def test_fuera_de_rango_no_extrapola_ni_acepta_no_finitos(self):
        for value in (13, 61, float("nan"), float("inf")):
            self.assertEqual(evaluar_modelos(self.datos(edad_inicio_embarazo=value))["estado"], "fuera_rango")
        self.assertEqual(evaluar_modelos(self.datos(partos_previos=2))["estado"], "fuera_rango")

    def test_no_usa_identificador_glucosas_diagnostico_ni_parto(self):
        first = evaluar_modelos(self.datos())
        other = self.datos(pk=100, evaluacion_estado="positivo", resultado_simulado="negativo",
                           diabetes_gestacional_confirmada=True, peso_recien_nacido=4500,
                           glucosa_ayunas=200, glucosa_1h=300, glucosa_2h=400, hemoglobina_glicosilada=10)
        self.assertEqual(first, evaluar_modelos(other))

    def test_artefacto_ausente_o_alterado_no_da_clasificacion(self):
        path = Path(self.tmp.name) / self.info["modelos"][0]["archivo"]
        path.write_bytes(b"archivo alterado de prueba")
        self.assertEqual(evaluar_modelos(self.datos())["estado"], "no_disponible")
        path.unlink()
        self.assertEqual(evaluar_modelos(self.datos())["estado"], "no_disponible")

    def test_rechaza_rutas_externas_y_esquema_distinto(self):
        with self.assertRaises(ModelosNoDisponibles):
            ruta_modelo({**self.info["modelos"][0], "archivo": "../externo.joblib"}, self.info)
        self.info["caracteristicas"][0]["clave"] = "diagnostico_clinico"
        (Path(self.tmp.name) / "manifiesto.json").write_text(json.dumps(self.info), encoding="utf-8")
        with self.assertRaises(ModelosNoDisponibles):
            leer_manifiesto()


class FlujoIATests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(username="prueba_ia"))
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.settings = override_settings(MATERNA_MODELOS_DIR=Path(self.tmp.name))
        self.settings.enable()
        self.addCleanup(self.settings.disable)
        self.addCleanup(_cargar.cache_clear)
        crear_artefactos(self.tmp.name)

    def payload(self, **changes):
        data = {"fecha_nacimiento": "2000-01-01", "semanas_actuales": "26", "dias_actuales": "0",
                "diabetes_previa": "0", "numero_embarazos": "2", "partos_previos": "0",
                "edad_inicio_embarazo": "26", "imc_primer_control": "24"}
        data.update(changes)
        return data

    def test_post_persiste_y_edicion_recalcula_sin_tocar_diagnostico(self):
        response = self.client.post(reverse("registro"), self.payload(diabetes_gestacional_confirmada="1",
                                    ia_detalle='{"estado":"invasor"}'))
        self.assertEqual(response.status_code, 302)
        record = RegistroGestante.objects.get()
        self.assertEqual(record.ia_detalle["estado"], "evaluado")
        self.assertEqual(len(record.ia_detalle["modelos"]), 4)
        self.assertTrue(record.diabetes_gestacional_confirmada)
        self.assertEqual(record.evaluacion_estado, "incompleto")
        previous_time = record.ia_evaluada_en
        snapshot = record.ia_detalle.copy()
        with patch("gestantes.ia.cargar", side_effect=AssertionError("La consulta no carga modelos")):
            page = self.client.get(reverse("ficha", args=[record.pk]))
        self.assertContains(page, "Clasificación experimental")
        self.assertContains(page, 'class="ia-score"', count=4)
        self.assertContains(page, "Entradas utilizadas y huellas de los modelos")
        record.refresh_from_db()
        self.assertEqual(record.ia_detalle, snapshot)
        self.assertEqual(record.ia_evaluada_en, previous_time)
        response = self.client.post(reverse("editar", args=[record.pk]), self.payload(
            imc_primer_control="", diabetes_gestacional_confirmada="1"))
        self.assertEqual(response.status_code, 302)
        record.refresh_from_db()
        self.assertEqual(record.ia_detalle["estado"], "incompleto")
        self.assertFalse(record.ia_detalle["modelos"])
        self.assertTrue(record.diabetes_gestacional_confirmada)

    def test_clases_guardadas_antes_del_cambio_se_muestran_sin_puntajes(self):
        response = self.client.post(reverse("registro"), self.payload())
        record = RegistroGestante.objects.get()
        for modelo in record.ia_detalle["modelos"]:
            modelo.pop("puntaje")
        record.save(update_fields=["ia_detalle"])
        page = self.client.get(response["Location"])
        self.assertContains(page, "Esta evaluación guardó solo la clase.", count=4)
        self.assertNotContains(page, 'class="ia-score"')
        saved = RegistroGestante.objects.get(pk=record.pk)
        self.assertEqual(saved.ia_detalle, record.ia_detalle)
        self.assertEqual(saved.ia_evaluada_en, record.ia_evaluada_en)

    def test_ficha_historica_no_se_recalcula_al_consultarla(self):
        record = RegistroGestante.objects.create(fecha_nacimiento=date(2000, 1, 1), semanas_actuales=26,
                                                 resultado_simulado="positivo", diabetes_gestacional_confirmada=True)
        self.assertContains(self.client.get(reverse("ficha", args=[record.pk])), "todavía no tiene clasificaciones")
        record.refresh_from_db()
        self.assertEqual(record.ia_detalle, {})
        self.assertIsNone(record.ia_evaluada_en)
        self.assertEqual(record.resultado_simulado, "positivo")
        self.assertTrue(record.diabetes_gestacional_confirmada)

    def test_conteos_y_edad_incoherentes_rechazados(self):
        for changes, field in (({"partos_previos": "2"}, "partos_previos"),
                               ({"edad_inicio_embarazo": "50"}, "edad_inicio_embarazo")):
            page = self.client.post(reverse("registro"), self.payload(**changes))
            self.assertIn(field, page.context["form"].errors)
        self.assertFalse(RegistroGestante.objects.exists())

    def test_fallo_inesperado_revierte_ficha_y_ambos_resultados(self):
        with patch("gestantes.views.actualizar_ia", side_effect=RuntimeError("Fallo sintético")):
            with self.assertRaises(RuntimeError):
                self.client.post(reverse("registro"), self.payload())
        self.assertFalse(RegistroGestante.objects.exists())

    def test_informe_web_y_ausencia_de_modelos(self):
        self.assertContains(self.client.get(reverse("modelos_ia")), "Evaluación con registros reservados")
        self.assertContains(self.client.get(reverse("modelos_ia")), "Random Forest")
        (Path(self.tmp.name) / "manifiesto.json").unlink()
        self.assertContains(self.client.get(reverse("modelos_ia")), "Modelos no disponibles")
        self.assertEqual(self.client.post(reverse("registro"), self.payload()).status_code, 302)
        self.assertEqual(RegistroGestante.objects.get().ia_detalle["estado"], "no_disponible")


class EntrenamientoIATests(SimpleTestCase):
    def test_protocolo_reproducible_agrupa_perfiles_y_evalua_referencia(self):
        X, y = matriz_sintetica(240)
        groups = np.asarray([str(list(row)) for row in X])
        a, b, folds = particiones(X, y, groups)
        a2, b2, _ = particiones(X, y, groups)
        np.testing.assert_array_equal(a, a2)
        np.testing.assert_array_equal(b, b2)
        self.assertFalse(set(groups[a]) & set(groups[b]))
        for train, test in folds:
            self.assertFalse(set(groups[a][train]) & set(groups[a][test]))
        result = metricas(DummyClassifier(strategy="most_frequent").fit(X[a], y[a]), X[b], y[b])
        self.assertEqual(result["sensibilidad"], 0)
        self.assertEqual(result["roc_auc"], 0.5)

    def test_entrenamiento_desde_excel_sintetico_no_modifica_fuente(self):
        with TemporaryDirectory() as temp:
            source = Path(temp) / "sintetico.xlsx"
            workbook = Workbook()
            sheet = workbook.active
            sheet.append(["Table 1"])
            sheet.append([x[2] for x in CARACTERISTICAS] + ["UID", "Gestational Diabetes"])
            X, y = matriz_sintetica(180)
            for i, (row, target) in enumerate(zip(X, y)):
                sheet.append(list(row) + [i + 1, "Yes" if target else "No"])
            sheet.append([90, 24, 2, 0, 1000, "No"])
            workbook.save(source)
            before = source.read_bytes()
            clean_X, clean_y, _, audit = cargar_cohorte(source)
            self.assertEqual(len(clean_y), 180)
            self.assertEqual(sum(audit["exclusiones"].values()), 1)
            fast = candidatos()
            fast["random_forest"].set_params(randomforestclassifier__n_estimators=3)
            with patch("aprendizaje.entrenar.candidatos", return_value=fast):
                report = entrenar(source, Path(temp) / "modelos")
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(len(report["modelos"]), 4)
            self.assertEqual(report["protocolo"]["desarrollo"] + report["protocolo"]["prueba_reservada"], 180)
            for model in report["modelos"]:
                path = Path(temp) / "modelos" / model["archivo"]
                self.assertEqual(sha256(path.read_bytes()).hexdigest(), model["sha256"])
