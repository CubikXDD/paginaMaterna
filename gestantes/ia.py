"""Inferencia de artefactos locales generados por aprendizaje.entrenar.

Nunca carga notebooks, rutas recibidas por HTTP ni modelos aportados por usuarios.
"""
from functools import lru_cache
from hashlib import sha256
import importlib.metadata
import json
import logging
import math
from pathlib import Path
import pickle
import re

from django.conf import settings
from django.utils import timezone

from aprendizaje.contrato import CARACTERISTICAS, CARACTERISTICAS_V2, ESQUEMA, ESQUEMA_V2, LIMITACION, MODELOS

logger = logging.getLogger(__name__)


class ModelosNoDisponibles(Exception):
    pass


def directorio():
    return Path(getattr(settings, "MATERNA_MODELOS_DIR", settings.BASE_DIR / "modelos_ia"))


def leer_manifiesto():
    try:
        info = json.loads((directorio() / "manifiesto.json").read_text(encoding="utf-8"))
        features = {ESQUEMA: CARACTERISTICAS, ESQUEMA_V2: CARACTERISTICAS_V2}.get(info["esquema"])
        if features is None or [x["clave"] for x in info["caracteristicas"]] != [x[0] for x in features]:
            raise ValueError("Contrato de entradas distinto")
        if [(m["id"], m["nombre"]) for m in info["modelos"]] != list(MODELOS):
            raise ValueError("Lista de modelos distinta")
        if not re.fullmatch(re.escape(info["esquema"]) + r"-[a-f0-9]{8}-s42", info["version"]):
            raise ValueError("Versión no admitida")
        return info
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ModelosNoDisponibles("No se pudo leer el conjunto de modelos de Materna.") from error


def ruta_modelo(item, info):
    relative = Path(item["archivo"])
    root = directorio().resolve()
    path = (root / relative).resolve()
    if (relative.is_absolute() or len(relative.parts) != 2 or not path.is_relative_to(root)
            or relative.name != f"{item['id']}.joblib"
            or not re.fullmatch(re.escape(info["version"]) + r"-\d{14}", relative.parts[0])
            or not re.fullmatch(r"[a-f0-9]{64}", item["sha256"])):
        raise ModelosNoDisponibles("El artefacto no pertenece al conjunto local admitido.")
    return path


@lru_cache(maxsize=8)
def _cargar(path, expected_hash, mtime, size):
    import joblib
    content = path.read_bytes()
    if sha256(content).hexdigest() != expected_hash:
        raise ModelosNoDisponibles("La huella del modelo no coincide con su manifiesto.")
    # Solo se deserializan archivos del entrenamiento local, después de comprobar
    # ubicación y huella. Un joblib de terceros no es un formato de intercambio seguro.
    return joblib.load(path)


def cargar(item, info):
    try:
        for package in ("scikit-learn", "numpy", "scipy", "joblib"):
            if importlib.metadata.version(package) != info["dependencias"][package]:
                raise ModelosNoDisponibles("Configura las versiones de bibliotecas usadas para entrenar.")
        path = ruta_modelo(item, info)
        stat = path.stat()
        model = _cargar(path, item["sha256"], stat.st_mtime_ns, stat.st_size)
        if getattr(model, "n_features_in_", None) != len(info["caracteristicas"]):
            raise ModelosNoDisponibles("El modelo no corresponde a las entradas declaradas.")
        return model
    except (OSError, KeyError, ValueError, ImportError, EOFError, pickle.UnpicklingError, AttributeError) as error:
        raise ModelosNoDisponibles("No se pudo cargar un modelo local compatible.") from error


def _puntaje_decision(modelo, identificador, muestra):
    """Margen con corte cero en la escala propia de cada estimador binario."""
    try:
        if list(modelo.classes_) != [0, 1]:
            raise ValueError("Clases de modelo distintas de las esperadas.")
        if identificador in ("regresion_logistica", "svm"):
            puntaje = float(modelo.decision_function(muestra)[0])
        else:
            sin_gdm, con_gdm = modelo.predict_proba(muestra)[0]
            puntaje = float(con_gdm - sin_gdm)
        if not math.isfinite(puntaje):
            raise ValueError("Puntaje de decisión no finito.")
        return puntaje
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        raise ModelosNoDisponibles("No se pudo leer el puntaje de decisión del modelo.") from error


def evaluar_modelos(registro):
    resultado = {"estado": "incompleto", "aviso": LIMITACION, "modelos": [], "faltantes": []}
    if registro.diabetes_previa is True:
        return dict(resultado, estado="revision", explicacion="El antecedente de diabetes previa requiere revisión. Estos modelos no se aplican a esta ficha.")
    if registro.diabetes_previa is None:
        resultado["faltantes"].append("Antecedente de diabetes previa")
    try:
        info = leer_manifiesto()
    except ModelosNoDisponibles:
        return dict(resultado, estado="no_disponible", explicacion="Los modelos no están disponibles en esta instalación. Revisa la configuración local.")
    features = CARACTERISTICAS_V2 if info["esquema"] == ESQUEMA_V2 else CARACTERISTICAS
    vector = []
    for key, label, _, low, high in features:
        value = getattr(registro, key, None)
        if value is None:
            resultado["faltantes"].append(label)
            vector.append(None)
        else:
            try:
                value = float(value)
            except (TypeError, ValueError):
                value = math.nan
            if not math.isfinite(value) or not low <= value <= high or (key != "imc_primer_control" and value != int(value)):
                return dict(resultado, estado="fuera_rango", explicacion=f"Revisa {label.lower()}: el valor está fuera del rango de captura de los modelos.")
            vector.append(value)
    if resultado["faltantes"]:
        return dict(resultado, explicacion="Completa los datos del primer control para consultar los cuatro modelos. Los faltantes no se interpretan como una clase negativa.")
    if vector[3] >= vector[2]:
        return dict(resultado, estado="fuera_rango", explicacion="Los partos previos deben ser menos que el número total de embarazos, incluido el actual.")
    if len(vector) == 6:
        if vector[4] > vector[3]:
            return dict(resultado, estado="fuera_rango", explicacion="Las cesáreas previas no pueden superar los partos previos.")
        actual = getattr(registro, "semanas_actuales", None)
        if actual is not None and vector[5] > actual:
            return dict(resultado, estado="fuera_rango", explicacion="El primer control no puede ser posterior a la gestación actual.")
    try:
        for value, feature in zip(vector, info["caracteristicas"]):
            if not feature["minimo"] <= value <= feature["maximo"]:
                return dict(resultado, estado="fuera_rango", explicacion=f"{feature['etiqueta']}: valor fuera de lo observado en el entrenamiento. No se genera clasificación.")
        predictions = []
        muestra = [vector]
        for item in info["modelos"]:
            model = cargar(item, info)
            label = int(model.predict(muestra)[0])
            if label not in (0, 1):
                raise ModelosNoDisponibles("Salida de modelo no admitida.")
            predictions.append({
                "id": item["id"], "nombre": item["nombre"], "clase": label,
                "etiqueta": "Etiqueta GDM del estudio" if label else "Etiqueta sin GDM del estudio",
                "puntaje": _puntaje_decision(model, item["id"], muestra),
                "sha256": item["sha256"],
            })
        return dict(resultado, estado="evaluado", version=info["version"],
                    entrenado_en=info["entrenado_en"], fuente=info["cohorte"]["fuente"],
                    explicacion="Clasificaciones experimentales de cuatro modelos. Pueden diferir entre sí y de la comparación de laboratorio.",
                    entradas=dict(zip([x[0] for x in features], vector)), modelos=predictions)
    except ModelosNoDisponibles as error:
        logger.warning("Modelos IA no disponibles: %s", error)
        return dict(resultado, estado="no_disponible", explicacion="Los modelos no están disponibles en esta instalación. La comparación de laboratorio se conserva; revisa la configuración local.")


def actualizar_ia(registro):
    registro.ia_detalle = evaluar_modelos(registro)
    registro.ia_evaluada_en = timezone.now()
    registro.save(update_fields=["ia_detalle", "ia_evaluada_en"])


def informe_para_web():
    try:
        info = leer_manifiesto()
        # Verifica el conjunto que se anuncia como disponible, sin inferir ni entrenar.
        for item in info["modelos"]:
            cargar(item, info)
        context = {"disponible": True, "informe": info}
        try:
            experiments = json.loads((directorio() / "experimentos.json").read_text(encoding="utf-8"))
            if experiments["protocolo_sha256"] == info["protocolo"]["sha256"]:
                context["experimentos"] = experiments
        except (OSError, ValueError, KeyError, TypeError):
            pass
        return context
    except ModelosNoDisponibles:
        return {"disponible": False}
