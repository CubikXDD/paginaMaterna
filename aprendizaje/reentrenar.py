r"""Reentrenamiento multifuente reproducible, sin acceso a la base de fichas.

.venv\Scripts\python.exe -m aprendizaje.reentrenar
Se publican los cuatro modelos de Londres compatibles con seis entradas web;
los otros ocho artefactos quedan como experimentos separados, visibles en métricas.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
import time

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
    confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from .contrato import CARACTERISTICAS_V2, ESQUEMA_V2, LIMITACION, MODELOS, SEMILLA
from .datos import huella
from .fuentes import BASE, india_corregida, inventario, londres, physionet
from .transformaciones import ExigirEntradasCompletas

ROOT = Path(__file__).resolve().parent.parent
PROTOCOLO = {
    "version": "multifuente-v3", "semilla": SEMILLA,
    "seleccion": "Average precision en validación interna de desarrollo; mismo protocolo para los cuatro algoritmos.",
    "validacion": "3 particiones externas y 3 internas StratifiedGroupKFold: validación cruzada anidada.",
    "agrupacion": "Londres: perfil de las cuatro entradas originales, conservando reserva v1; otras cohortes: perfil de todos los predictores, sin etiqueta ni ID.",
    "preprocesado": "Londres/PhysioNet: imputación mediana con indicador y escalado dentro de fit. India: siete entradas completas, validador estricto sin imputación ni indicadores; escalado dentro de fit.",
    "umbrales": "Predicción por umbral predeterminado del estimador; no se optimiza con prueba ni OOF externo.",
    "desbalance": "Pesos balanced para regresión, árbol y SVM; balanced_subsample para bosque. Sin SMOTE.",
    "londres": "Reserva histórica v1 reconstruida y excluida de todo ajuste; seguimiento no independiente. CV anidada solo en desarrollo.",
    "india": "Reserva v2 ya consultada (~20%) apartada sin reevaluar. Perfil corregido de siete entradas completas y agrupación por esas entradas. Solo OOF anidado en desarrollo; evaluación exploratoria posterior a auditoría.",
    "physionet": "Sin reserva pequeña adicional; CV anidada OOF. Artefactos finales ajustados con toda la cohorte elegible, sin presentar su resustitución como validación.",
    "intervalos": "Percentiles 2.5/97.5 de 300 bootstrap por grupos de predicciones de evaluación; condicionales a partición/ajuste, sin validación externa.",
    "recursos": "Un proceso, un hilo científico, n_jobs=1; sin servidor web ni entrenamiento en peticiones.",
    "grillas": {
        "regresion_logistica": {"modelo__C": [0.1, 1.0, 10.0]},
        "arbol_decision": {"modelo__max_depth": [3, 6], "modelo__min_samples_leaf": [10, 30]},
        "svm": {"modelo__C": [0.1, 1.0, 10.0]},
        "random_forest": {"modelo__max_depth": [6, None], "modelo__min_samples_leaf": [5, 20]},
    },
}


def guardar_json(path, value):
    path = Path(path)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temp.replace(path)


def candidatos(sin_faltantes=False):
    models = {
        "regresion_logistica": LogisticRegression(max_iter=4000, class_weight="balanced", random_state=SEMILLA),
        "arbol_decision": DecisionTreeClassifier(class_weight="balanced", random_state=SEMILLA),
        "svm": SVC(kernel="rbf", gamma="scale", class_weight="balanced", cache_size=192, random_state=SEMILLA),
        "random_forest": RandomForestClassifier(n_estimators=200, max_features="sqrt", class_weight="balanced_subsample", n_jobs=1, random_state=SEMILLA),
    }
    first = ("validar", ExigirEntradasCompletas()) if sin_faltantes else ("imputar", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True))
    return {key: Pipeline([clone_step(first),
                           ("escalar", StandardScaler()), ("modelo", model)]) for key, model in models.items()}


def clone_step(step):
    return step[0], clone(step[1])


def pliegues(X, y, grupos, seed):
    splits = list(StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=seed).split(X, y, grupos))
    for a, b in splits:
        if set(grupos[a]) & set(grupos[b]) or len(set(y[a])) != 2 or len(set(y[b])) != 2:
            raise ValueError("Partición inválida: grupos cruzados o clase ausente")
    return splits


def medir(y, pred, score):
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {"exactitud": float(accuracy_score(y, pred)),
            "exactitud_balanceada": float(balanced_accuracy_score(y, pred)),
            "sensibilidad": float(recall_score(y, pred, zero_division=0)),
            "especificidad": float(tn / (tn + fp)) if tn + fp else 0,
            "precision": float(precision_score(y, pred, zero_division=0)),
            "f1": float(f1_score(y, pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y, score)),
            "pr_auc_ap": float(average_precision_score(y, score)),
            "matriz_confusion": [[int(tn), int(fp)], [int(fn), int(tp)]],
            "n": len(y), "positivos": int(y.sum())}


def puntuar(model, X):
    return model.decision_function(X) if hasattr(model, "decision_function") else model.predict_proba(X)[:, 1]


def intervalos(y, pred, score, grupos, repeticiones=300):
    rng = np.random.default_rng(SEMILLA)
    groups, inverse = np.unique(grupos, return_inverse=True)
    indices = [np.flatnonzero(inverse == i) for i in range(len(groups))]
    samples = {"roc_auc": [], "pr_auc_ap": [], "sensibilidad": [], "especificidad": []}
    for _ in range(repeticiones):
        ix = np.concatenate([indices[i] for i in rng.integers(len(groups), size=len(groups))])
        if len(set(y[ix])) != 2:
            continue
        yy, pp, ss = y[ix], pred[ix], score[ix]
        samples["roc_auc"].append(float(roc_auc_score(yy, ss)))
        samples["pr_auc_ap"].append(float(average_precision_score(yy, ss)))
        samples["sensibilidad"].append(float(np.mean(pp[yy == 1] == 1)))
        samples["especificidad"].append(float(np.mean(pp[yy == 0] == 0)))
    return {k: np.quantile(v, [.025, .975]).tolist() for k, v in samples.items()}


def dividir(cohort):
    n = len(cohort.y)
    if cohort.prueba_historica is not None:
        test = np.flatnonzero(cohort.prueba_historica)
        dev = np.flatnonzero(~cohort.prueba_historica)
        tipo = "Seguimiento de reserva histórica v1 (ya consultada)"
    elif cohort.reserva_consultada is not None:
        dev, test = np.flatnonzero(~cohort.reserva_consultada), np.array([], dtype=int)
        tipo = "Validación cruzada anidada OOF en desarrollo; reserva histórica apartada sin reevaluar"
    elif cohort.clave == "india":
        dev, test = next(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMILLA).split(cohort.X, cohort.y, cohort.grupos))
        tipo = "Prueba nueva reservada por grupos"
    else:
        dev, test = np.arange(n), np.array([], dtype=int)
        tipo = "Validación cruzada anidada OOF (sin prueba separada)"
    if set(cohort.grupos[dev]) & set(cohort.grupos[test]):
        raise ValueError("Solapamiento desarrollo/prueba")
    return dev, test, tipo


def ajustar_cohorte(cohort, folder, protocol_hash):
    folder.mkdir(exist_ok=True)
    dev, test, tipo = dividir(cohort)
    X, y, groups = cohort.X[dev], cohort.y[dev], cohort.grupos[dev]
    outer = pliegues(X, y, groups, SEMILLA + 10)
    final_cv = pliegues(X, y, groups, SEMILLA + 20)
    report = {"id": cohort.clave, "cohorte": cohort.auditoria,
        "protocolo": {**PROTOCOLO, "sha256": protocol_hash, "desarrollo": len(dev), "prueba_reservada": len(test),
            "positivos_desarrollo": int(y.sum()), "positivos_prueba": int(cohort.y[test].sum()),
            "tipo_evaluacion": tipo, "solapamiento_perfiles": 0,
            "reserva_historica_apartada": int(cohort.reserva_consultada.sum()) if cohort.reserva_consultada is not None else 0,
            "huella_particion": sha256(json.dumps({"dev": dev.tolist(), "test": test.tolist(), "outer": [(a.tolist(), b.tolist()) for a, b in outer]}).encode()).hexdigest()},
        "caracteristicas": [{**f, "minimo": float(np.nanmin(X[:, i])), "maximo": float(np.nanmax(X[:, i]))} for i, f in enumerate(cohort.entradas)],
        "modelos": []}
    if cohort.auditoria.get("perfil") == "india-completa-v3":
        report["control_calidad"] = {
            "estado": "atajo_ausencias_eliminado_del_perfil",
            "explicacion": "Se excluyen por contrato IMC, HDL y sistólica; no se imputa ni se añaden máscaras. Se rechazan faltantes en las siete entradas incluidas.",
            "alcance": "No demuestra que el conjunto carezca de otros sesgos; requiere evaluación en otra cohorte independiente."}
    guardar_json(folder / "datos_y_particiones.json", {k: v for k, v in report.items() if k != "modelos"})
    models = candidatos(sin_faltantes=cohort.auditoria.get("perfil") == "india-completa-v3")
    for key, label in MODELOS:
        checkpoint = folder / f"{key}.json"
        if checkpoint.exists():
            result = json.loads(checkpoint.read_text(encoding="utf-8"))
            if result["protocolo_sha256"] != protocol_hash or huella(folder / f"{key}.joblib") != result["sha256"]:
                raise ValueError("Checkpoint distinto; no mezclar ejecuciones")
            report["modelos"].append(result)
            print(f"{cohort.clave}/{key}: recuperado checkpoint completo", flush=True)
            continue
        start = time.monotonic()
        pred, scores = np.zeros(len(y), dtype=int), np.zeros(len(y))
        fold_metrics, fold_params = [], []
        for fold, (a, b) in enumerate(outer, 1):
            print(f"{cohort.clave}/{key}: validación externa {fold}/3; búsqueda interna 3 pliegues", flush=True)
            inner = pliegues(X[a], y[a], groups[a], SEMILLA + 30 + fold)
            search = GridSearchCV(clone(models[key]), PROTOCOLO["grillas"][key], scoring="average_precision", cv=inner, n_jobs=1, error_score="raise", refit=True)
            search.fit(X[a], y[a])
            pred[b], scores[b] = search.predict(X[b]), puntuar(search.best_estimator_, X[b])
            fold_metrics.append(medir(y[b], pred[b], scores[b]))
            fold_params.append(search.best_params_)
        oof = medir(y, pred, scores)
        print(f"{cohort.clave}/{key}: búsqueda final solo en desarrollo", flush=True)
        search = GridSearchCV(clone(models[key]), PROTOCOLO["grillas"][key], scoring="average_precision", cv=final_cv, n_jobs=1, error_score="raise", refit=True)
        search.fit(X, y)
        model = search.best_estimator_
        if len(test):
            ey, ex, eg = cohort.y[test], cohort.X[test], cohort.grupos[test]
            ep, es = model.predict(ex), puntuar(model, ex)
            metrics = medir(ey, ep, es)
        else:
            ey, ep, es, eg, metrics = y, pred, scores, groups, oof
        filename = f"{key}.joblib"
        joblib.dump(model, folder / filename, compress=3)
        result = {"id": key, "nombre": label, "archivo": filename, "sha256": huella(folder / filename),
            "protocolo_sha256": protocol_hash, "parametros": search.best_params_, "parametros_pliegues": fold_params,
            "seleccion_ap_interna": float(search.best_score_),
            "grilla_final": [{"parametros": p, "media_ap": float(m), "desviacion_ap": float(s)} for p, m, s in zip(search.cv_results_["params"], search.cv_results_["mean_test_score"], search.cv_results_["std_test_score"])],
            "validacion_cruzada": {k: {"media": float(np.mean([f[k] for f in fold_metrics])), "desviacion": float(np.std([f[k] for f in fold_metrics]))} for k in oof if k not in ("n", "positivos", "matriz_confusion")},
            "particiones": fold_metrics, "oof_desarrollo": oof, "prueba": metrics,
            "intervalos_95": intervalos(ey, ep, es, eg), "segundos": round(time.monotonic() - start, 2)}
        guardar_json(checkpoint, result)
        report["modelos"].append(result)
        print(f"{cohort.clave}/{key}: terminado {result['segundos']} s; AUC={metrics['roc_auc']:.3f}; AP={metrics['pr_auc_ap']:.3f}", flush=True)
    ey = cohort.y[test] if len(test) else y
    baseline = medir(ey, np.zeros(len(ey), dtype=int), np.zeros(len(ey)))
    report["referencia"] = {"id": "referencia", "nombre": "Referencia mayoritaria", "prueba": baseline}
    guardar_json(folder / "resultados.json", report)
    return report


def escribir_resumen(info, path):
    lines = ["# Reentrenamiento multifuente · continuidad técnica", "", f"Ejecución: `{info['ejecucion']}`. {info['entrenado_en']}.", "",
        "Se entrenaron los mismos cuatro algoritmos en tres cohortes independientes: 12 artefactos. "
        "Se publican para las fichas los cuatro de Londres con seis entradas. Las otras cohortes se muestran "
        "en Modelos de IA como experimentos separados; sus columnas y etiquetas no se tratan como equivalentes.", "",
        "## Fuentes revisadas", "", "| Archivo | Uso |", "| --- | --- |"]
    for s in info["fuentes"]:
        lines.append(f"| {s['archivo']} | {s['uso']}" + (f" Duplicado de {s['duplicado_de']}." if "duplicado_de" in s else "") + " |")
    lines += ["", "## Procedimiento", "", "Se congelaron protocolo, grillas y SHA-256 de fuentes antes del primer ajuste. "
        "Validación anidada 3×3 por grupos; búsqueda por average precision. Londres/PhysioNet: imputación mediana con indicadores; India corregida: siete entradas completas sin imputación ni indicadores. "
        "Escalado dentro del pipeline de cada partición. Pesos de clase; umbrales predeterminados, sin elegir "
        "por la prueba. Ningún identificador, diagnóstico, TTGO ni desenlace del parto se usa como predictor.", "",
        "Londres mantiene la reserva v1 ya consultada: seguimiento histórico, no una prueba nueva independiente. "
        "India corregida aparta la reserva v2 ya consultada y usa OOF anidado solo en desarrollo. PhysioNet usa evaluación OOF anidada por su muestra pequeña. "
        "Los intervalos bootstrap por grupos son incertidumbre interna condicional, no validación externa.", ""]
    for cohort in info["cohortes"]:
        a, p = cohort["cohorte"], cohort["protocolo"]
        lines += [f"## {cohort['id']}", "", f"{a['filas_utilizadas']} de {a['filas_originales']} filas elegibles; "
            f"{a['positivos']} positivas. Desarrollo {p['desarrollo']}; reserva {p['prueba_reservada']}. {p['tipo_evaluacion']}.", "",
            f"Exclusiones: `{a['exclusiones']}`. Ausentes/inválidos tras validar: `{a['faltantes_tras_validar']}`.", "",
            "Entradas: " + "; ".join(f["etiqueta"] for f in cohort["caracteristicas"]) + ".", "",
            "| Modelo | Sensibilidad | Especificidad | Precisión | F1 | AUC ROC (IC interno 95%) | AP |",
            "| --- | ---: | ---: | ---: | ---: | --- | ---: |"]
        for model in cohort["modelos"]:
            m, ci = model["prueba"], model["intervalos_95"]["roc_auc"]
            lines.append(f"| {model['nombre']} | {m['sensibilidad']:.3f} | {m['especificidad']:.3f} | {m['precision']:.3f} | {m['f1']:.3f} | {m['roc_auc']:.3f} ({ci[0]:.3f}–{ci[1]:.3f}) | {m['pr_auc_ap']:.3f} |")
        lines += ["", "La AP de la referencia mayoritaria es " + f"{cohort['referencia']['prueba']['pr_auc_ap']:.3f}.", ""]
        if p.get("reserva_historica_apartada"):
            lines += [f"Reserva histórica apartada sin reevaluar: {p['reserva_historica_apartada']} filas. Las métricas anteriores casi perfectas se retiran de la comparación vigente por el atajo de ausencia detectado. No comparar directamente aquellas cifras de reserva con este OOF de desarrollo.", ""]
        if "control_ausencias" in a:
            lines += ["Control del perfil corregido: " + a["control_ausencias"]["explicacion"] + " Con una máscara constante, AUC ROC = 0,500. Se elimina el atajo conocido, sin declarar resueltos otros posibles sesgos del conjunto.", ""]
        lines += [f"- {x}" for x in a["limitaciones"]] + ["", f"Fuente: {a['fuente']} · Estudio/datos: {a['estudio']}.", ""]
    lines += ["## Reproducir y continuar", "", "```powershell", ".\\.venv\\Scripts\\python.exe -m aprendizaje.reentrenar", "```", "",
        "Requiere las tres fuentes originales y dependencias fijadas. No cambia los originales ni lee/escribe SQLite. "
        "El protocolo y los resultados completos, razones de exclusión por columna, parámetros de cada pliegue, "
        "matrices y huellas están en `modelos_ia/experimentos.json`. Los otros ocho artefactos quedan en "
        "`experimentos_ia/<ejecución>/`; no se cargan por HTTP. Una interrupción puede retomarse con "
        "`--reanudar <carpeta>` si fuentes y protocolo coinciden. `aprendizaje.entrenar` conserva el experimento v1.", "",
        "La web solicita dos entradas nuevas: cesáreas previas y semanas del primer control. Las fichas previas "
        "no se reclasifican al consultar. Resultados demostrativos, sin probabilidades personales ni cambios "
        "al diagnóstico clínico. No se afirma aptitud clínica ni calidad de publicación a partir de estas métricas.", ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def ejecutar(base=BASE, destino=ROOT / "modelos_ia", reanudar=None):
    sources = inventario(base)
    frozen = {"protocolo": PROTOCOLO, "fuentes": sources,
              "codigo": {name: huella(Path(__file__).parent / name) for name in ("reentrenar.py", "fuentes.py", "transformaciones.py", "contrato.py", "datos.py", "entrenar.py")}}
    digest = sha256(json.dumps(frozen, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    now = datetime.now(timezone.utc)
    run = Path(reanudar) if reanudar else ROOT / "experimentos_ia" / f"multifuente-v3-{now.strftime('%Y%m%d%H%M%S')}"
    run.mkdir(parents=True, exist_ok=reanudar is not None)
    if reanudar:
        old = json.loads((run / "protocolo_congelado.json").read_text(encoding="utf-8"))
        if old != frozen:
            raise ValueError("Fuentes, código o protocolo cambiaron; reanudar no sería el mismo experimento")
    else:
        guardar_json(run / "protocolo_congelado.json", frozen)
    print(f"Protocolo congelado: {digest}\nEjecución: {run}", flush=True)
    reports = []
    with threadpool_limits(limits=1):
        for load in (londres, india_corregida, physionet):
            cohort = load(base)
            print(f"{cohort.clave}: {len(cohort.y)} filas, {int(cohort.y.sum())} positivas, {cohort.X.shape[1]} entradas", flush=True)
            reports.append(ajustar_cohorte(cohort, run / cohort.clave, digest))
    info = {"ejecucion": run.name, "entrenado_en": now.isoformat(), "protocolo_sha256": digest,
        "fuentes": sources, "cohortes": reports}
    guardar_json(run / "resultados.json", info)
    escribir_resumen(info, run / "RESULTADOS.md")
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    london = reports[0]
    version = f"{ESQUEMA_V2}-{london['cohorte']['sha256'][:8]}-s42"
    bundle_name = f"{version}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    bundle = destino / bundle_name
    bundle.mkdir()
    manifest = {**deepcopy(london), "esquema": ESQUEMA_V2, "version": version,
        "entrenado_en": now.isoformat(), "aviso": LIMITACION,
        "dependencias": {p: importlib.metadata.version(p) for p in ("scikit-learn", "numpy", "scipy", "joblib", "openpyxl", "threadpoolctl")}}
    for model in manifest["modelos"]:
        (bundle / f"{model['id']}.joblib").write_bytes((run / "londres" / model["archivo"]).read_bytes())
        model["archivo"] = f"{bundle_name}/{model['id']}.joblib"
    guardar_json(destino / "experimentos.json", info)
    escribir_resumen(info, destino / "INFORME.md")
    # Publicación atómica al terminar las tres cohortes y los cuatro artefactos web.
    guardar_json(destino / "manifiesto.json", manifest)
    print(f"Terminado: 12 artefactos; cuatro publicados para fichas. Resultados: {destino / 'INFORME.md'}", flush=True)
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fuentes", type=Path, default=BASE)
    parser.add_argument("--destino", type=Path, default=ROOT / "modelos_ia")
    parser.add_argument("--reanudar", type=Path)
    args = parser.parse_args()
    ejecutar(args.fuentes, args.destino, args.reanudar)
