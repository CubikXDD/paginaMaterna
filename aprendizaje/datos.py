"""Lectura explícita de fuentes sin importarlas en SQLite ni modificar originales."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path

from .contrato import CARACTERISTICAS, FUENTE_URL, ESTUDIO_URL


def huella(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def numero(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if math.isfinite(result) else None


def cargar_cohorte(path):
    """Un embarazo por fila; agrupa perfiles idénticos para evitar su cruce entre particiones.

    UID no identifica a la madre entre embarazos. La agrupación por perfil es una
    precaución adicional, no una garantía de independencia entre personas.
    """
    import numpy as np
    from openpyxl import load_workbook

    path = Path(path)
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        iterator = workbook.active.iter_rows(min_row=2, values_only=True)
        headers = [str(v).strip() for v in next(iterator)]
        required = [x[2] for x in CARACTERISTICAS] + ["Gestational Diabetes", "UID"]
        if not set(required).issubset(headers):
            raise ValueError("El Excel no coincide con el esquema GDM de Londres (cabecera en fila 2).")
        features, targets, groups = [], [], []
        reasons, raw_targets = Counter(), Counter()
        seen_ids = set()
        total = 0
        for values in iterator:
            if not any(v is not None for v in values):
                continue
            total += 1
            row = dict(zip(headers, values))
            raw_targets[str(row["Gestational Diabetes"])] += 1
            target = {"No": 0, "Yes": 1}.get(row["Gestational Diabetes"])
            if target is None:
                reasons["etiqueta_desconocida"] += 1
                continue
            uid = row["UID"]
            if uid in seen_ids or uid in (None, "", "NULL"):
                raise ValueError("UID ausente o repetido; revisar la unidad de observación antes de entrenar.")
            seen_ids.add(uid)
            vector = [numero(row[x[2]]) for x in CARACTERISTICAS]
            if any(v is None for v in vector):
                reasons["entrada_ausente_o_no_numerica"] += 1
                continue
            if any(not low <= v <= high for v, (_, _, _, low, high) in zip(vector, CARACTERISTICAS)):
                reasons["entrada_fuera_del_rango_de_captura"] += 1
                continue
            if any(vector[i] != int(vector[i]) for i in (0, 2, 3)) or vector[3] >= vector[2]:
                reasons["conteos_incoherentes"] += 1
                continue
            # No se usan glucosas/TTGO, diagnósticos como entrada, etnia, textos
            # clínicos de tiempo incierto ni desenlaces o mediciones del parto.
            features.append(vector)
            targets.append(target)
            groups.append(sha256(json.dumps(vector).encode("utf-8")).hexdigest())
    finally:
        workbook.close()
    if len(features) < 100 or min(Counter(targets).values(), default=0) < 20 or len(set(targets)) != 2:
        raise ValueError("La cohorte no tiene suficientes observaciones de ambas clases para este protocolo.")
    group_counts = Counter(groups)
    audit = {
        "archivo": path.name, "sha256": huella(path), "fuente": FUENTE_URL,
        "estudio": ESTUDIO_URL, "filas_originales": total,
        "etiquetas_originales": dict(raw_targets), "filas_utilizadas": len(features),
        "etiquetas_utilizadas": {str(k): v for k, v in sorted(Counter(targets).items())},
        "exclusiones": dict(reasons), "perfiles_distintos": len(group_counts),
        "perfiles_repetidos": sum(n > 1 for n in group_counts.values()),
        "limitaciones": [
            "Una cohorte hospitalaria de Londres; sin validación externa ni validación clínica de Materna.",
            "No hay identificador de madre entre embarazos; no se puede garantizar independencia por persona.",
            "El contexto de diabetes previa no puede reconstruirse con certeza para toda la cohorte.",
            "La etiqueta sigue el protocolo del estudio; no se recalcula con las reglas OMS/INMP de Materna.",
            "Se excluyen filas incoherentes sin corregir valores originales; posible sesgo de selección.",
            "La licencia específica del depósito no se pudo leer; no se redistribuyen filas originales.",
        ],
    }
    return np.asarray(features, dtype=float), np.asarray(targets, dtype=int), np.asarray(groups), audit
