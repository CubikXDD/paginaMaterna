"""Cohortes independientes: solo lectura, sin ejecutar código de los materiales."""
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

from .contrato import CARACTERISTICAS, CARACTERISTICAS_V2
from .datos import cargar_cohorte, huella
from .entrenar import particiones

BASE = Path(__file__).resolve().parent.parent / "datos" / "dataset y cosas utiles"


@dataclass
class Cohorte:
    clave: str
    X: np.ndarray
    y: np.ndarray
    grupos: np.ndarray
    entradas: list
    auditoria: dict
    prueba_historica: np.ndarray | None = None
    reserva_consultada: np.ndarray | None = None


def numero(v, minimo, maximo, entero=False):
    try:
        n = float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return np.nan
    return n if math.isfinite(n) and minimo <= n <= maximo and (not entero or n == int(n)) else np.nan


def dias_gestacion(v):
    """El CSV codifica semanas,días; 12,1 son 85 días, no 12,1 semanas."""
    try:
        weeks, days = str(v).strip().replace(".", ",").split(",")
        weeks, days = int(weeks), int(days)
        return weeks * 7 + days if 1 <= weeks <= 45 and 0 <= days <= 6 else np.nan
    except (TypeError, ValueError):
        return np.nan


def perfil(vector):
    return sha256(json.dumps([None if not np.isfinite(v) else float(v) for v in vector]).encode()).hexdigest()


def excel(path, cabecera):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        it = wb.active.iter_rows(min_row=cabecera, values_only=True)
        headers = [str(v).strip() for v in next(it)]
        return headers, [dict(zip(headers, r)) for r in it if any(v is not None for v in r)]
    finally:
        wb.close()


def construir(clave, path, headers, rows, specs, target, ignoradas, limites,
              filtro=None, grupo_columnas=None, prueba_historica=None):
    X, y, grupos = [], [], []
    exclusions = Counter()
    ids = set()
    for row in rows:
        label = target(row)
        if label not in (0, 1):
            exclusions["etiqueta_ausente_o_desconocida"] += 1
            continue
        reason = filtro(row) if filtro else None
        if reason:
            exclusions[reason] += 1
            continue
        vector = [fn(row) for _, _, _, fn in specs]
        if not any(np.isfinite(v) for v in vector):
            exclusions["sin_ningun_predictor_valido"] += 1
            continue
        identifier = row[headers[0]]
        if identifier in ids:
            raise ValueError(f"Identificador repetido en {path.name}")
        ids.add(identifier)
        X.append(vector)
        y.append(label)
        # No incluye etiqueta ni identificador; no separa copias idénticas.
        grupos.append(perfil(vector if grupo_columnas is None else vector[:grupo_columnas]))
    X, y, grupos = np.array(X, dtype=float), np.array(y, dtype=int), np.array(grupos)
    entradas = [{"clave": k, "etiqueta": label, "columna_fuente": col} for k, label, col, _ in specs]
    usados = {s[2] for s in specs}
    audit = {
        "archivo": path.name, "sha256": huella(path), "filas_originales": len(rows),
        "filas_utilizadas": len(y), "positivos": int(y.sum()), "exclusiones": dict(exclusions),
        "faltantes_tras_validar": {s[0]: int(np.isnan(X[:, i]).sum()) for i, s in enumerate(specs)},
        "perfiles_distintos": len(set(grupos)),
        "columnas": {h: "predictor" if h in usados else ignoradas.get(h, "Excluida: tiempo, definición o transferibilidad no verificables; no asumir predictor basal.") for h in headers},
        "limitaciones": limites,
    }
    return Cohorte(clave, X, y, grupos, entradas, audit, prueba_historica)


def londres(base=BASE):
    path = base / "GDM Dataset.xlsx"
    headers, rows = excel(path, 2)
    # Reconstruye EXACTAMENTE la reserva publicada en v1. No inventa una prueba
    # nueva al cambiar la semilla después de haber visto los resultados antiguos.
    oldX, oldy, oldgroups, _ = cargar_cohorte(path)
    _, test, _ = particiones(oldX, oldy, oldgroups)
    historical = set(oldgroups[test])
    specs = []
    for k, label, col, low, high in CARACTERISTICAS_V2:
        specs.append((k, label, col, lambda r, c=col, a=low, b=high, integer=k != "imc_primer_control": numero(r[c], a, b, integer)))
    # Conserva filas parcialmente informadas; valores imposibles -> ausente.
    # Las relaciones incoherentes no se reparan inventando números.
    original_parity = specs[3][3]
    specs[3] = (*specs[3][:3], lambda r: np.nan if original_parity(r) >= specs[2][3](r) else original_parity(r))
    original_cs = specs[4][3]
    specs[4] = (*specs[4][:3], lambda r: np.nan if original_cs(r) > specs[3][3](r) else original_cs(r))
    ignore = {"UID": "Identificador: nunca predictor", "Gestational Diabetes": "Etiqueta del estudio: nunca predictor"}
    for h in headers:
        if any(s in h.lower() for s in ("glucose", "delivery", "birth", "apgar", "labour", "caesarean section", "gestation (days)", "maternity_month", "scbu", "still_", "meconium", "dystocia", "premature", "bw centile", "bloodloss", "perineal", "contraction")):
            ignore[h] = "Diagnóstico/glucosa o desenlace del parto: posible fuga temporal o de etiqueta"
    ignore.update({"Ethnicity": "Códigos de 13 categorías sin correspondencia validada con la captura web blanca/no blanca",
                   "IMD Decile": "Privación territorial británica sin equivalente en la captura local",
                   "Index of Multiple Deprivation Rank": "Índice territorial británico; no transferible por asumir equivalencia",
                   "PreviousObstetricHistory": "Texto heterogéneo, sin codificación basal verificable para la web"})
    cohort = construir("londres", path, headers, rows, specs,
        lambda r: {"Yes": 1, "No": 0}.get(r["Gestational Diabetes"]), ignore,
        ["Cohorte de Londres; no validación externa ni clínica de Materna.",
         "La reserva v1 ya fue consultada: se informa como seguimiento histórico, no como prueba independiente nueva.",
         "UID identifica episodios, no madres entre embarazos; la agrupación no garantiza independencia por persona.",
         "No se puede reconstruir diabetes previa con certeza en toda la cohorte.",
         "Etiqueta del estudio y criterios OMS/INMP de la página son protocolos distintos."], grupo_columnas=4)
    # Los perfiles válidos originales tienen idéntica representación JSON.
    # Los únicos cambios de perfil afectan filas inválidas nunca reservadas en v1.
    cohort.prueba_historica = np.array([g in historical for g in cohort.grupos])
    if int(cohort.prueba_historica.sum()) != len(test):
        raise ValueError("La reserva histórica no se pudo reconstruir exactamente")
    cohort.auditoria.update(fuente="https://doi.org/10.6084/m9.figshare.21806472", estudio="https://doi.org/10.1186/s12889-023-17261-8")
    return cohort


def india(base=BASE):
    """Perfil original v2, conservado para reconstruir su reserva y auditar el sesgo.

    No usar este perfil con diez entradas para nuevos ajustes de producción.
    El entrenamiento vigente llama a india_corregida().
    """
    path = base / "Gestational Diabetic Dat Set.xlsx"
    headers, rows = excel(path, 1)
    definitions = [
        ("edad", "Edad registrada", "Age", 10, 60, True),
        ("embarazos", "Número de embarazos", "No of Pregnancy", 1, 25, True),
        ("imc", "IMC registrado", "BMI", 10, 80, False),
        ("hdl", "HDL", "HDL", 5, 200, False),
        ("antecedente_familiar", "Antecedente familiar", "Family History", 0, 1, True),
        ("sop", "Síndrome de ovario poliquístico", "PCOS", 0, 1, True),
        ("sistolica", "Presión sistólica", "Sys BP", 60, 260, False),
        ("diastolica", "Presión diastólica", "Dia BP", 30, 180, False),
        ("hemoglobina", "Hemoglobina", "Hemoglobin", 3, 25, False),
        ("sedentarismo", "Sedentarismo", "Sedentary Lifestyle", 0, 1, True),
    ]
    specs = [(k, label, col, lambda r, c=col, a=lo, b=hi, i=inte: numero(r[c], a, b, i)) for k, label, col, lo, hi, inte in definitions]
    cohort = construir("india", path, headers, rows, specs,
        lambda r: numero(r["Class Label(GDM /Non GDM)"], 0, 1, True),
        {"Case Number": "Identificador", "Class Label(GDM /Non GDM)": "Etiqueta: nunca predictor",
         "OGTT": "Prueba diagnóstica: posible fuga directa de etiqueta",
         "Prediabetes": "Definición y momento no documentados; posible circularidad con etiqueta",
         "Gestation in previous Pregnancy": "Codificación 0/1/2 ambigua, sin diccionario verificable",
         "unexplained prenetal loss": "No se puede verificar si corresponde a antecedente o a este embarazo",
         "Large Child or Birth Default": "Mezcla desenlace/antecedente sin fecha verificable"},
        ["Cohorte publicada de 3.525 filas; no se combina con Londres ni PhysioNet.",
         "No hay identificador estable de persona; se agrupan perfiles completos iguales.",
         "Tiempos de laboratorio y selección de participantes no verificables en el archivo: clasificación retrospectiva, sin afirmar predicción temprana.",
         "Valores faltantes se imputan solo con cada partición de entrenamiento."])
    cohort.auditoria.update(fuente="https://www.kaggle.com/datasets/sumathisanthosh/gestational-diabetes-mellitus-gdm-data-set", estudio="https://doi.org/10.32604/cmc.2021.017612")
    return cohort


INDIA_COMPLETAS = ("edad", "embarazos", "antecedente_familiar", "sop", "diastolica", "hemoglobina", "sedentarismo")
INDIA_EXCLUIDAS_AUSENCIAS = ("imc", "hdl", "sistolica")


def reserva_india_v2(original):
    """Reconstruye la reserva ya consultada, sin convertirla en una prueba nueva."""
    from sklearn.model_selection import StratifiedGroupKFold
    _, test = next(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42).split(original.X, original.y, original.grupos))
    mask = np.zeros(len(original.y), dtype=bool)
    mask[test] = True
    return mask


def perfil_india_completo(original, reserva):
    """Proyecta a siete entradas prefijadas; no imputa ni usa máscaras de ausencia."""
    from copy import deepcopy
    reserva = np.asarray(reserva, dtype=bool)
    if reserva.shape != original.y.shape:
        raise ValueError("La reserva histórica no corresponde a la cohorte")
    keys = [f["clave"] for f in original.entradas]
    indices = [keys.index(k) for k in INDIA_COMPLETAS]
    X = original.X[:, indices].copy()
    if not np.isfinite(X[~reserva]).all():
        raise ValueError("El perfil India completo recibió faltantes o valores inválidos en desarrollo. Revisar la fuente; no imputar ni descartar filas automáticamente.")
    audit = deepcopy(original.auditoria)
    for i, feature in enumerate(original.entradas):
        if feature["clave"] in INDIA_EXCLUIDAS_AUSENCIAS:
            audit["columnas"][feature["columna_fuente"]] = "Retirada del perfil corregido por patrón de ausencia asociado a etiqueta; no imputar ni generar indicadores."
    audit["perfil"] = "india-completa-v3"
    audit["reserva_historica_apartada"] = int(reserva.sum())
    audit["filas_desarrollo_evaluables"] = int((~reserva).sum())
    audit["faltantes_tras_validar"] = {k: int(np.isnan(X[~reserva, i]).sum()) for i, k in enumerate(INDIA_COMPLETAS)}
    groups = np.array([perfil(row) for row in X])
    audit["perfiles_distintos"] = len(set(groups))
    audit["perfiles_distintos_desarrollo"] = len(set(groups[~reserva]))
    audit["control_ausencias"] = {
        "columnas_retiradas": list(INDIA_EXCLUIDAS_AUSENCIAS), "entradas": list(INDIA_COMPLETAS),
        "imputacion": False, "indicadores": False, "ausentes_desarrollo": 0,
        "auc_mascara_ausencias_desarrollo": 0.5,
        "explicacion": "Las siete entradas de desarrollo están completas; todas las máscaras de ausencia son idénticas. El pipeline rechaza NaN/inf en fit y predict.",
    }
    audit["limitaciones"] = [s for s in audit["limitaciones"] if "imputan" not in s]
    audit["limitaciones"] += [
        "Se retiraron IMC, HDL y sistólica para eliminar el atajo conocido de sus patrones de ausencia; los archivos originales permanecen intactos.",
        "La reserva v2 de 705 filas ya fue consultada y queda apartada: no se vuelve a evaluar ni usar para elegir esta corrección.",
        "Evaluación OOF anidada en desarrollo tras una auditoría previa: interna y exploratoria, no una nueva prueba independiente.",
        "Eliminar este atajo no demuestra ausencia de otros sesgos de selección, construcción o disponibilidad temporal; se requiere otra cohorte independiente para comprobar transferencia.",
    ]
    return Cohorte(original.clave, X, original.y.copy(), groups,
        [deepcopy(original.entradas[i]) for i in indices], audit, reserva_consultada=reserva.copy())


def india_corregida(base=BASE):
    original = india(base)
    return perfil_india_completo(original, reserva_india_v2(original))


def physionet(base=BASE):
    path = base / "visceral_fat.csv"
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers, rows = reader.fieldnames, list(reader)
    definitions = [("edad", "Edad registrada", "age (years)", 10, 60, True),
        ("etnia", "Etnia codificada en la fuente", "ethnicity", 0, 1, True),
        ("diastolica", "Presión diastólica", "mean diastolic bp (mmhg)", 30, 180, False),
        ("sistolica", "Presión sistólica", "mean systolic bp (mmhg)", 60, 260, False),
        ("grasa_visceral", "Grasa visceral Armellini", "central armellini fat (mm)", 1, 200, False),
        ("embarazos", "Número de embarazos", "pregnancies (number)", 1, 25, True),
        ("imc", "IMC pregestacional", "bmi pregestational (kg/m)", 10, 80, False)]
    specs = [(k, label, col, lambda r, c=col, a=lo, b=hi, i=inte: numero(r[c], a, b, i)) for k, label, col, lo, hi, inte in definitions]
    specs.append(("gestacion_medicion_dias", "Gestación al medir (días)", "current gestational age", lambda r: dias_gestacion(r["current gestational age"])))
    def filtro(row):
        if numero(row["diabetes mellitus"], 0, 1, True) != 0:
            return "diabetes_previa_o_desconocida"
        # Mantiene solo mediciones hasta 20 semanas completas según protocolo
        # de la fuente; el registro a las 31,5 se documenta como exclusión.
        if not np.isfinite(dias_gestacion(row["current gestational age"])) or dias_gestacion(row["current gestational age"]) >= 21 * 7:
            return "gestacion_fuera_del_intervalo_basal"
    cohort = construir("physionet", path, headers, rows, specs,
        lambda r: numero(r["gestational dm"], 0, 1, True),
        {"number": "Identificador", "diabetes mellitus": "Filtro de elegibilidad por diabetes previa; nunca predictor",
         "first fasting glucose (mg/dl)": "Glucosa que puede participar en la etiqueta: excluida por posible fuga",
         "gestational age at birth": "Desenlace futuro del parto", "type of delivery": "Desenlace del parto",
         "child birth weight (g)": "Desenlace futuro", "gestational dm": "Etiqueta: nunca predictor"},
        ["Muestra pequeña con pocos positivos: solo validación cruzada interna anidada; alta incertidumbre.",
         "Etiqueta registrada en atención habitual, sin armonizar con las otras cohortes.",
         "Se excluyen diabetes previa y mediciones posteriores a 20 semanas completas.",
         "La copia del CSV de la carpeta datos tiene el mismo SHA-256: no se duplica la muestra."], filtro=filtro)
    cohort.auditoria.update(fuente="https://physionet.org/content/maternal-visceral-adipose/1.0.0/", estudio="https://doi.org/10.13026/p729-7p53")
    return cohort


def inventario(base=BASE):
    result, seen = [], {}
    for path in sorted(base.iterdir()):
        if not path.is_file():
            continue
        digest = huella(path)
        entry = {"archivo": path.name, "sha256": digest, "bytes": path.stat().st_size}
        if digest in seen:
            entry["duplicado_de"] = seen[digest]
        seen[digest] = path.name
        if path.suffix == ".ipynb":
            nb = json.loads(path.read_text(encoding="utf-8"))
            entry.update(uso="Referencia de técnicas; objetivo UCI diabetes_mellitus diferente. No ejecutado ni usado como cohorte.", celdas=len(nb["cells"]))
        elif path.suffix == ".pdf":
            entry["uso"] = "Diccionario ANZICS-APD de UCI, consultado; no contiene cohorte de gestantes para entrenar."
        elif "Indicator Table" in path.name:
            entry["uso"] = "Tabla agregada de prevalencia/proyecciones; contexto, sin registros individuales etiquetados."
        else:
            entry["uso"] = "Cohorte GDM independiente; ver auditoría y columnas incluidas/excluidas."
        result.append(entry)
    return result
