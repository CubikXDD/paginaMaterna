"""Diagnóstico posterior descriptivo, solo en desarrollo; no modifica modelos.

La asociación entre ausencia de datos y etiqueta puede describir el proceso de
registro. No demuestra por sí sola fabricación ni validación clínica.
"""
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from threadpoolctl import threadpool_limits

from .fuentes import india
from .reentrenar import ROOT, dividir, guardar_json, pliegues


def auditar():
    destination = ROOT / "modelos_ia"
    summary = json.loads((destination / "experimentos.json").read_text(encoding="utf-8"))
    report = next(c for c in summary["cohortes"] if c["id"] == "india")
    cohort = india()
    if cohort.auditoria["sha256"] != report["cohorte"]["sha256"]:
        raise ValueError("La fuente difiere de la utilizada en el entrenamiento")
    dev, _, _ = dividir(cohort)
    X, y, groups = cohort.X[dev], cohort.y[dev], cohort.grupos[dev]
    missing = np.isnan(X).astype(int)
    score = np.empty(len(y))
    model = LogisticRegression(C=1., class_weight="balanced", max_iter=4000, random_state=42)
    with threadpool_limits(limits=1):
        for a, b in pliegues(X, y, groups, 62):
            fitted = clone(model).fit(missing[a], y[a])
            score[b] = fitted.decision_function(missing[b])
    proportions = {f["clave"]: {str(k): float(missing[y == k, i].mean()) for k in (0, 1)} for i, f in enumerate(cohort.entradas)}
    result = {"fase": "Auditoría descriptiva posterior a los resultados; sin usar la reserva ni modificar selección, umbrales o artefactos.",
        "realizado_en": datetime.now(timezone.utc).isoformat(), "cohorte_sha256": cohort.auditoria["sha256"],
        "n_desarrollo": len(y), "positivos_desarrollo": int(y.sum()), "faltantes_por_clase": proportions,
        "clasificador_solo_ausencias": {"metodo": "Regresión logística prefijada; OOF 3 pliegues por los grupos originales de desarrollo; entradas solo indicadores de ausencia, sin valores clínicos.",
            "roc_auc": float(roc_auc_score(y, score)), "pr_auc_ap": float(average_precision_score(y, score))}}
    warning = (f"Auditoría posterior, solo en desarrollo: un clasificador que usa únicamente indicadores de datos ausentes alcanza AUC ROC {result['clasificador_solo_ausencias']['roc_auc']:.3f}. "
        f"Los faltantes están fuertemente asociados a la etiqueta (IMC ausente en {proportions['imc']['0']:.1%} de negativos y {proportions['imc']['1']:.1%} de positivos en desarrollo). "
        "Las métricas casi perfectas pueden reflejar el proceso de registro o construcción del conjunto; no demuestran desempeño clínico transferible.")
    if report["cohorte"].get("perfil") == "india-completa-v3":
        result["perfil_auditado"] = "histórico-v2-con-diez-entradas"
        result["correccion_vigente"] = report["cohorte"]["control_ausencias"]
        warning = (f"Auditoría posterior, perfil histórico retirado: solo sus indicadores de ausencia alcanzaban AUC ROC {result['clasificador_solo_ausencias']['roc_auc']:.3f} en desarrollo. "
            "El perfil vigente excluye IMC, HDL y sistólica, usa siete variables completas y rechaza faltantes, sin imputación ni indicadores. "
            "Sus máscaras son constantes (AUC 0,500); el atajo conocido queda eliminado de las entradas. Persisten límites de procedencia y otros sesgos posibles.")
    report["calidad_datos"] = result
    report["cohorte"]["limitaciones"] = [s for s in report["cohorte"]["limitaciones"] if not s.startswith("Auditoría posterior,")] + [warning]
    guardar_json(destination / "experimentos.json", summary)
    run = ROOT / "experimentos_ia" / report.get("ejecucion", summary["ejecucion"])
    if run.is_dir():
        guardar_json(run / "auditoria_calidad_india.json", result)
    marker = "\n## Auditoría posterior de calidad del segundo Excel\n"
    path = destination / "INFORME.md"
    text = path.read_text(encoding="utf-8").split(marker)[0]
    text += marker + "\n" + warning + "\n\n" + result["fase"] + "\n\nReproducir: `.\\.venv\\Scripts\\python.exe -m aprendizaje.auditar_calidad`. "
    text += "Detalle agregado en `experimentos.json`, campo `calidad_datos` de India. Esta auditoría no cambia artefactos ni métricas; la corrección se realiza por el comando independiente `aprendizaje.corregir_india`.\n"
    path.write_text(text, encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(warning)
    return result


if __name__ == "__main__":
    auditar()
