r"""Entrena cuatro modelos con protocolo fijo y prueba reservada. No accede a SQLite.

Ejecutar: .venv\Scripts\python.exe -m aprendizaje.entrenar
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
import tempfile

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
                             confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from .contrato import CARACTERISTICAS, ESQUEMA, LIMITACION, MODELOS, SEMILLA
from .datos import cargar_cohorte, huella
from .informe import escribir_informe

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "datos" / "dataset y cosas utiles" / "GDM Dataset.xlsx"


def candidatos():
    """Parámetros prefijados antes de consultar la prueba; sin búsqueda en el test."""
    return {
        "regresion_logistica": make_pipeline(StandardScaler(), LogisticRegression(
            C=1.0, class_weight="balanced", max_iter=2000, random_state=SEMILLA)),
        "arbol_decision": make_pipeline(DecisionTreeClassifier(
            max_depth=4, min_samples_leaf=30, class_weight="balanced", random_state=SEMILLA)),
        "svm": make_pipeline(StandardScaler(), SVC(
            C=1.0, kernel="rbf", gamma="scale", class_weight="balanced", cache_size=512,
            random_state=SEMILLA)),
        "random_forest": make_pipeline(RandomForestClassifier(
            n_estimators=200, max_depth=6, min_samples_leaf=15, max_features="sqrt",
            class_weight="balanced_subsample", bootstrap=True, n_jobs=1, random_state=SEMILLA)),
    }


def metricas(model, X, y):
    pred = model.predict(X)
    scores = model.decision_function(X) if hasattr(model, "decision_function") else model.predict_proba(X)[:, 1]
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {
        "exactitud": float(accuracy_score(y, pred)),
        "exactitud_balanceada": float(balanced_accuracy_score(y, pred)),
        "sensibilidad": float(recall_score(y, pred, zero_division=0)),
        "especificidad": float(tn / (tn + fp)) if tn + fp else 0.0,
        "precision": float(precision_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, scores)),
        "pr_auc_ap": float(average_precision_score(y, scores)),
        "matriz_confusion": [[int(tn), int(fp)], [int(fn), int(tp)]],
        "n": len(y), "positivos": int(y.sum()),
    }


def particiones(X, y, grupos):
    train, test = next(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMILLA).split(X, y, grupos))
    cv = list(StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=SEMILLA + 1).split(
        X[train], y[train], grupos[train]))
    assert not set(grupos[train]) & set(grupos[test])
    for a, b in cv:
        assert not set(grupos[train][a]) & set(grupos[train][b])
        if len(set(y[train][a])) != 2 or len(set(y[train][b])) != 2:
            raise ValueError("Una partición no contiene ambas clases.")
    if len(set(y[test])) != 2:
        raise ValueError("La prueba reservada no contiene ambas clases.")
    return train, test, cv


def entrenar(source=DEFAULT_SOURCE, destino=ROOT / "modelos_ia"):
    X, y, grupos, audit = cargar_cohorte(source)
    train, test, cv = particiones(X, y, grupos)
    momento = datetime.now(timezone.utc).isoformat()
    version = f"{ESQUEMA}-{audit['sha256'][:8]}-s{SEMILLA}"
    informe = {
        "esquema": ESQUEMA, "version": version, "entrenado_en": momento,
        "aviso": LIMITACION, "cohorte": audit,
        "dependencias": {p: importlib.metadata.version(p) for p in (
            "scikit-learn", "numpy", "scipy", "joblib", "openpyxl", "threadpoolctl")},
        "protocolo": {
            "semilla": SEMILLA, "agrupacion": "perfiles idénticos en las cuatro entradas",
            "desarrollo": len(train), "prueba_reservada": len(test),
            "positivos_desarrollo": int(y[train].sum()), "positivos_prueba": int(y[test].sum()),
            "validacion": "4 particiones StratifiedGroupKFold sobre desarrollo; prueba externa a estos ajustes",
            "ajuste": "Parámetros prefijados; sin optimización ni selección por la prueba reservada.",
            "artefactos": "Ajustados solo con desarrollo; los registros de prueba nunca se usan en fit.",
            "seleccion": "Se muestran los cuatro; no se elige ganador a partir de la prueba.",
            "huella_particion": sha256(json.dumps({"desarrollo": train.tolist(), "prueba": test.tolist()}).encode()).hexdigest(),
            "solapamiento_perfiles": 0,
        },
        "caracteristicas": [
            {"clave": key, "etiqueta": label, "columna_fuente": column,
             "minimo": float(X[train, i].min()), "maximo": float(X[train, i].max())}
            for i, (key, label, column, _, _) in enumerate(CARACTERISTICAS)
        ],
        "modelos": [],
    }
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    # Escribe primero en una carpeta temporal; un entrenamiento fallido no publica
    # un manifiesto que mezcle artefactos incompletos.
    with tempfile.TemporaryDirectory(dir=destino) as tmp, threadpool_limits(limits=1):
        tmp = Path(tmp)
        models = candidatos()
        for key, label in (*MODELOS, ("referencia", "Referencia: clase mayoritaria")):
            print(f"Entrenando {label}...", flush=True)
            estimator = models[key] if key in models else make_pipeline(DummyClassifier(strategy="most_frequent"))
            folds = []
            for a, b in cv:
                m = clone(estimator).fit(X[train][a], y[train][a])
                folds.append(metricas(m, X[train][b], y[train][b]))
            fitted = clone(estimator).fit(X[train], y[train])
            result = {
                "id": key, "nombre": label,
                "validacion_cruzada": {
                    k: {"media": float(np.mean([f[k] for f in folds])),
                        "desviacion": float(np.std([f[k] for f in folds]))}
                    for k in folds[0] if k not in ("matriz_confusion", "n", "positivos")
                },
                "particiones": folds, "prueba": metricas(fitted, X[test], y[test]),
                "parametros": {k: v for k, v in estimator.steps[-1][1].get_params().items()
                               if isinstance(v, (str, int, float, bool, type(None)))},
            }
            if key != "referencia":
                filename = f"{key}.joblib"
                joblib.dump(fitted, tmp / filename, compress=3)
                result.update(archivo=filename, sha256=huella(tmp / filename))
                informe["modelos"].append(result)
            else:
                informe["referencia"] = result
            print(f"  Prueba reservada: sensibilidad={result['prueba']['sensibilidad']:.3f}; "
                  f"ROC-AUC={result['prueba']['roc_auc']:.3f}; F1={result['prueba']['f1']:.3f}", flush=True)
        # Directorio por ejecución: el manifiesto se reemplaza solo cuando los cuatro
        # modelos de la nueva ejecución están listos. Una app abierta lee un conjunto coherente.
        bundle_name = f"{version}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        bundle = destino / bundle_name
        bundle.mkdir(exist_ok=False)
        for item in informe["modelos"]:
            (tmp / item["archivo"]).replace(bundle / item["archivo"])
            item["archivo"] = f"{bundle_name}/{item['archivo']}"
        output = tmp / "manifiesto.json"
        output.write_text(json.dumps(informe, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        output.replace(destino / "manifiesto.json")
        escribir_informe(informe, destino / "INFORME.md")
    print("Modelos y evaluación guardados en", destino, flush=True)
    return informe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fuente", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--destino", type=Path, default=ROOT / "modelos_ia")
    args = parser.parse_args()
    entrenar(args.fuente, args.destino)


if __name__ == "__main__":
    main()
