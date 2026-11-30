r"""Reentrena solo el experimento afectado, sin tocar los modelos de las fichas.

.venv\Scripts\python.exe -m aprendizaje.corregir_india
La reserva anterior no se vuelve a evaluar. No accede a SQLite.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path

from threadpoolctl import threadpool_limits

from .datos import huella
from .fuentes import BASE, india_corregida
from .reentrenar import ROOT, PROTOCOLO, ajustar_cohorte, escribir_resumen, guardar_json


def ejecutar(base=BASE, destino=ROOT / "modelos_ia", reanudar=None):
    destino = Path(destino)
    summary = json.loads((destino / "experimentos.json").read_text(encoding="utf-8"))
    previous = next(c for c in summary["cohortes"] if c["id"] == "india")
    if previous["cohorte"].get("perfil") == "india-completa-v3":
        print("La corrección ya está aplicada. Para reproducir todo use aprendizaje.reentrenar.")
        return summary
    web_hash = huella(destino / "manifiesto.json")
    cohort = india_corregida(base)
    if cohort.auditoria["sha256"] != previous["cohorte"]["sha256"]:
        raise ValueError("La fuente no corresponde al experimento afectado; revisar antes de sustituir resultados")
    now = datetime.now(timezone.utc)
    run = Path(reanudar) if reanudar else ROOT / "experimentos_ia" / f"correccion-india-v3-{now.strftime('%Y%m%d%H%M%S')}"
    frozen = {"fase": "Corrección posterior al hallazgo de atajo por ausencia; evaluación interna exploratoria.",
        "protocolo": deepcopy(PROTOCOLO), "perfil": cohort.auditoria["control_ausencias"],
        "fuente_sha256": cohort.auditoria["sha256"],
        "reserva_apartada_sha256": sha256(cohort.reserva_consultada.tobytes()).hexdigest(),
        "codigo": {p: huella(Path(__file__).parent / p) for p in ("corregir_india.py", "fuentes.py", "transformaciones.py", "reentrenar.py")},
        "dependencias": {p: importlib.metadata.version(p) for p in ("scikit-learn", "numpy", "scipy", "joblib")},
        "antecedente_sha256": sha256(json.dumps(previous, sort_keys=True, ensure_ascii=False).encode()).hexdigest()}
    digest = sha256(json.dumps(frozen, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    run.mkdir(parents=True, exist_ok=reanudar is not None)
    if reanudar:
        if json.loads((run / "protocolo_congelado.json").read_text(encoding="utf-8")) != frozen:
            raise ValueError("No coinciden protocolo, fuente o antecedente para reanudar")
    else:
        guardar_json(run / "protocolo_congelado.json", frozen)
        guardar_json(run / "antecedente_india_retirado.json", previous)
    print(f"Corrección congelada: {digest}\nEjecución: {run}", flush=True)
    print(f"Siete entradas completas; {int((~cohort.reserva_consultada).sum())} filas de desarrollo; {int(cohort.reserva_consultada.sum())} de reserva apartadas sin reevaluar", flush=True)
    with threadpool_limits(limits=1):
        corrected = ajustar_cohorte(cohort, run / "india", digest)
    corrected["ejecucion"] = run.name
    corrected["ubicacion_artefactos"] = str(Path("experimentos_ia") / run.name / "india")
    corrected["control_calidad"] = {
        "estado": "atajo_ausencias_eliminado_del_perfil",
        "explicacion": "Se excluyen por contrato IMC, HDL y sistólica; no se imputa ni se añaden máscaras. Se rechazan faltantes en las siete entradas incluidas.",
        "alcance": "No demuestra que el conjunto carezca de otros sesgos; requiere evaluación en otra cohorte independiente."}
    guardar_json(run / "resultados.json", corrected)
    for i, old in enumerate(summary["cohortes"]):
        if old["id"] == "india":
            summary["cohortes"][i] = corrected
    summary.setdefault("revisiones", []).append({"id": "india-completa-v3", "realizada_en": now.isoformat(),
        "ejecucion": run.name, "protocolo_sha256": digest, "sustituye_sha256": frozen["antecedente_sha256"],
        "motivo": "Atajo por ausencia en perfil anterior; métricas casi perfectas retiradas de la comparación vigente."})
    if huella(destino / "manifiesto.json") != web_hash:
        raise ValueError("Los modelos web cambiaron durante la corrección; no se publica una mezcla")
    # Publica solo métricas agregadas. Los cuatro joblib activos de Londres y
    # las fichas no se modifican; el antecedente permanece archivado localmente.
    escribir_resumen(summary, destino / "INFORME.md")
    guardar_json(destino / "experimentos.json", summary)
    print("Corrección publicada. Modelos web de Londres conservados.", flush=True)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fuentes", type=Path, default=BASE)
    parser.add_argument("--destino", type=Path, default=ROOT / "modelos_ia")
    parser.add_argument("--reanudar", type=Path)
    args = parser.parse_args()
    ejecutar(args.fuentes, args.destino, args.reanudar)
