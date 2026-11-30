"""Contratos v2 y validación anidada con datos exclusivamente sintéticos."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from django.test import SimpleTestCase

from aprendizaje.contrato import CARACTERISTICAS_V2
from aprendizaje.fuentes import Cohorte, dias_gestacion, numero, perfil
from aprendizaje.reentrenar import ajustar_cohorte, candidatos, dividir, pliegues
from .ia import evaluar_modelos
from . import test_ia as anteriores


class InferenciaAmpliadaTests(anteriores.InferenciaIATests):
    def setUp(self):
        super().setUp()
        self.info = anteriores.crear_artefactos(self.tmp.name, ampliado=True)

    def datos(self, **kwargs):
        defaults = {"cesareas_previas": 0, "semanas_primer_control": 10, "semanas_actuales": 26}
        defaults.update(kwargs)
        return super().datos(**defaults)

    def test_nuevas_entradas_ausentes_incoherentes_y_fuera_del_soporte(self):
        for key in ("cesareas_previas", "semanas_primer_control"):
            self.assertEqual(evaluar_modelos(self.datos(**{key: None}))["estado"], "incompleto")
        for change in ({"cesareas_previas": 1}, {"semanas_primer_control": 27}, {"semanas_primer_control": 7}):
            self.assertEqual(evaluar_modelos(self.datos(**change))["estado"], "fuera_rango")


class FlujoAmpliadoTests(anteriores.FlujoIATests):
    def setUp(self):
        super().setUp()
        anteriores.crear_artefactos(self.tmp.name, ampliado=True)

    def payload(self, **changes):
        defaults = {"cesareas_previas": "0", "semanas_primer_control": "10"}
        defaults.update(changes)
        return super().payload(**defaults)

    def test_formulario_rechaza_nuevos_antecedentes_imposibles(self):
        for changes, field in (({"cesareas_previas": "1"}, "cesareas_previas"),
                               ({"semanas_primer_control": "27"}, "semanas_primer_control")):
            page = self.client.post("/registro/", self.payload(**changes))
            self.assertEqual(page.status_code, 200)
            self.assertIn(field, page.context["form"].errors)


class ProtocoloMultifuenteTests(SimpleTestCase):
    def cohorte(self):
        rng = np.random.default_rng(11)
        X = rng.normal(size=(120, 3))
        y = np.array([i % 3 == 0 for i in range(len(X))], dtype=int)
        # Copias exactas que deben permanecer juntas.
        X[60:] = X[:60]
        X[::7, 1] = np.nan
        groups = np.array([perfil(x) for x in X])
        return Cohorte("india", X, y, groups,
            [{"clave": str(i), "etiqueta": str(i), "columna_fuente": str(i)} for i in range(3)],
            {"filas_utilizadas": len(y)}, None)

    def test_semanas_dias_y_numeros_invalidos_sin_inventar_ceros(self):
        self.assertEqual(dias_gestacion("12,1"), 85)
        self.assertTrue(np.isnan(dias_gestacion("12,8")))
        self.assertTrue(np.isnan(numero("NULL", 0, 100)))
        self.assertTrue(np.isnan(numero(7015, 1, 25, True)))
        self.assertEqual(numero(0, 0, 24, True), 0)

    def test_reserva_y_pliegues_anidados_no_comparten_perfiles(self):
        c = self.cohorte()
        dev, test, _ = dividir(c)
        self.assertFalse(set(c.grupos[dev]) & set(c.grupos[test]))
        for a, b in pliegues(c.X[dev], c.y[dev], c.grupos[dev], 52):
            self.assertFalse(set(c.grupos[dev][a]) & set(c.grupos[dev][b]))
            for x, z in pliegues(c.X[dev][a], c.y[dev][a], c.grupos[dev][a], 73):
                self.assertFalse(set(c.grupos[dev][a][x]) & set(c.grupos[dev][a][z]))

    def test_busqueda_anidada_artefacto_sin_prueba_en_imputador(self):
        c = self.cohorte()
        dev, test, _ = dividir(c)
        # La prueba tiene una distribución extrema; la mediana de desarrollo
        # debe conservarse en el artefacto, sin incluir las filas reservadas.
        c.X[test, 0] = 10000
        with TemporaryDirectory() as tmp, \
                patch("aprendizaje.reentrenar.MODELOS", (("regresion_logistica", "Regresión logística"),)), \
                patch.dict("aprendizaje.reentrenar.PROTOCOLO", {"grillas": {"regresion_logistica": {"modelo__C": [1.]}}}), \
                patch("aprendizaje.reentrenar.intervalos", return_value={}):
            result = ajustar_cohorte(c, Path(tmp), "protocolo-sintetico")
            import joblib
            model = joblib.load(Path(tmp) / "regresion_logistica.joblib")
            np.testing.assert_allclose(model.named_steps["imputar"].statistics_, np.nanmedian(c.X[dev], axis=0))
            self.assertEqual(result["modelos"][0]["oof_desarrollo"]["n"], len(dev))
            self.assertEqual(result["modelos"][0]["prueba"]["n"], len(test))
            self.assertEqual(result["protocolo"]["solapamiento_perfiles"], 0)

    def test_cuatro_pipelines_aprenden_transformaciones_dentro_del_fit(self):
        for model in candidatos().values():
            self.assertIn("imputar", model.named_steps)
            self.assertIn("escalar", model.named_steps)
            self.assertFalse(hasattr(model.named_steps["imputar"], "statistics_"))
        self.assertEqual(len(CARACTERISTICAS_V2), 6)

    def test_auditoria_de_ausencias_solo_desarrollo_y_sin_modificar_modelos(self):
        from aprendizaje.auditar_calidad import auditar
        c = self.cohorte()
        c.entradas[1]["clave"] = "imc"
        c.auditoria["sha256"] = "fuente-ficticia"
        dev, test, _ = dividir(c)
        with TemporaryDirectory() as temp, patch("aprendizaje.auditar_calidad.ROOT", Path(temp)), \
                patch("aprendizaje.auditar_calidad.india", return_value=c):
            folder = Path(temp) / "modelos_ia"
            folder.mkdir()
            info = {"ejecucion": "ejemplo", "cohortes": [{"id": "india", "cohorte": {"sha256": "fuente-ficticia", "limitaciones": []}}]}
            (folder / "experimentos.json").write_text(json.dumps(info), encoding="utf-8")
            (folder / "INFORME.md").write_text("Resumen ficticio", encoding="utf-8")
            artifact = folder / "ejemplo.joblib"
            artifact.write_bytes(b"artefacto-sintetico-sin-ejecutar")
            with patch("builtins.print"):
                result = auditar()
            self.assertEqual(result["n_desarrollo"], len(dev))
            self.assertLess(result["n_desarrollo"], len(c.y))
            self.assertEqual(artifact.read_bytes(), b"artefacto-sintetico-sin-ejecutar")
            expected = np.isnan(c.X[dev][c.y[dev] == 0, 1]).mean()
            self.assertEqual(result["faltantes_por_clase"]["imc"]["0"], expected)
