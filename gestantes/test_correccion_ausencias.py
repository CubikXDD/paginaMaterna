"""Regresiones del atajo de ausencias; solo matrices sintéticas."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import joblib
import numpy as np
from django.test import SimpleTestCase

from aprendizaje.fuentes import Cohorte, INDIA_COMPLETAS, perfil, perfil_india_completo
from aprendizaje.reentrenar import ajustar_cohorte, candidatos, dividir, pliegues


def original_sintetico():
    rng = np.random.default_rng(12)
    X = rng.normal(size=(180, 10))
    y = np.arange(len(X)) % 2
    X[::2, 2] = np.nan
    X[1::2, 3] = np.nan
    X[::3, 6] = np.nan
    keys = ("edad", "embarazos", "imc", "hdl", "antecedente_familiar", "sop", "sistolica", "diastolica", "hemoglobina", "sedentarismo")
    entradas = [{"clave": k, "etiqueta": k, "columna_fuente": k} for k in keys]
    audit = {"columnas": {k: "predictor" for k in keys}, "limitaciones": [], "filas_originales": len(y),
        "filas_utilizadas": len(y), "positivos": int(y.sum()), "sha256": "fuente-sintetica"}
    return Cohorte("india", X, y, np.array([perfil(x) for x in X]), entradas, audit)


class CorreccionAusenciasTests(SimpleTestCase):
    def perfil(self):
        source = original_sintetico()
        reserva = np.arange(len(source.y)) >= 150
        return source, reserva, perfil_india_completo(source, reserva)

    def test_alterar_columnas_retiradas_no_cambia_entradas_ni_grupos(self):
        source, reserva, corrected = self.perfil()
        source.X[:, [2, 3, 6]] = 123456
        again = perfil_india_completo(source, reserva)
        np.testing.assert_equal(corrected.X, again.X)
        np.testing.assert_equal(corrected.grupos, again.grupos)
        np.testing.assert_equal(corrected.reserva_consultada, again.reserva_consultada)
        self.assertEqual([f["clave"] for f in corrected.entradas], list(INDIA_COMPLETAS))

    def test_agrupa_perfiles_iguales_tras_retirar_variables(self):
        source, reserva, _ = self.perfil()
        # Solo difieren en las tres columnas descartadas.
        source.X[1] = source.X[0]
        source.X[1, [2, 3, 6]] = [18, 50, 120]
        corrected = perfil_india_completo(source, reserva)
        self.assertEqual(corrected.grupos[0], corrected.grupos[1])
        d, t, _ = dividir(corrected)
        self.assertEqual(len(t), 0)
        self.assertEqual(len(d), 150)
        for a, b in pliegues(corrected.X[d], corrected.y[d], corrected.grupos[d], 52):
            self.assertFalse(set(corrected.grupos[d][a]) & set(corrected.grupos[d][b]))

    def test_fuente_incompleta_en_variables_incluidas_bloquea_entrenamiento(self):
        source, reserva, _ = self.perfil()
        source.X[0, 7] = np.nan
        with self.assertRaisesRegex(ValueError, "no imputar"):
            perfil_india_completo(source, reserva)

    def test_cuatro_modelos_rechazan_ausentes_en_fit_y_predict(self):
        _, _, c = self.perfil()
        X, y = c.X[:120], c.y[:120]
        for key, model in candidatos(sin_faltantes=True).items():
            if key == "random_forest":
                model.set_params(modelo__n_estimators=3)
            self.assertNotIn("imputar", model.named_steps)
            bad = X.copy()
            bad[0, 0] = np.nan
            with self.assertRaises(ValueError):
                model.fit(bad, y)
            model.fit(X, y)
            for invalid in (bad[:1], np.full((1, 7), np.inf), np.zeros((1, 10))):
                with self.assertRaises(ValueError):
                    model.predict(invalid)

    def test_reserva_historica_no_se_ajusta_ni_se_predice(self):
        _, reserva, c = self.perfil()
        # Si el entrenamiento o evaluación toca estas entradas, el validador
        # estricto falla. Solo debe evaluarse OOF de las otras 150 filas.
        c.X[reserva] = np.nan
        with TemporaryDirectory() as temp, \
                patch("aprendizaje.reentrenar.MODELOS", (("regresion_logistica", "Regresión logística"),)), \
                patch.dict("aprendizaje.reentrenar.PROTOCOLO", {"grillas": {"regresion_logistica": {"modelo__C": [1.]}}}), \
                patch("aprendizaje.reentrenar.intervalos", return_value={}):
            result = ajustar_cohorte(c, Path(temp), "protocolo-sintetico")
            model = joblib.load(Path(temp) / "regresion_logistica.joblib")
            np.testing.assert_allclose(model.named_steps["escalar"].mean_, c.X[~reserva].mean(axis=0))
            self.assertEqual(result["protocolo"]["reserva_historica_apartada"], 30)
            self.assertEqual(result["protocolo"]["prueba_reservada"], 0)
            self.assertEqual(result["modelos"][0]["prueba"]["n"], 150)
