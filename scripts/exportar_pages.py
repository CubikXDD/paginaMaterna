"""Exporta la inferencia de Londres y las métricas agregadas de Materna para Pages."""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from django.conf import settings

from aprendizaje.contrato import CARACTERISTICAS_V2, ESQUEMA_V2
from gestantes.ia import cargar, leer_manifiesto


RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "github-pages" / "assets" / "datos-modelos.js"
METRICAS = (
    "n", "positivos", "roc_auc", "pr_auc_ap", "exactitud", "exactitud_balanceada",
    "sensibilidad", "especificidad", "precision", "f1", "matriz_confusion",
)
COHORTES = {"londres": "Londres", "india": "India corregida", "physionet": "PhysioNet"}


def arbol(estimador):
    estructura = estimador.tree_
    nodos = []
    for i, izquierdo in enumerate(estructura.children_left):
        if izquierdo == -1:
            negativa, positiva = estructura.value[i, 0]
            nodos.append([float((positiva - negativa) / (negativa + positiva))])
        else:
            nodos.append([int(estructura.feature[i]), float(estructura.threshold[i]),
                          int(izquierdo), int(estructura.children_right[i])])
    return nodos


def svm(estimador, escalador):
    if estimador.kernel != "rbf":
        raise ValueError("Solo se admite la SVM RBF del perfil activo.")
    n = len(CARACTERISTICAS_V2)
    soportes = estimador.support_vectors_
    gamma = estimador._gamma
    # Una ficha evaluable siempre llega completa. Los indicadores de ausencia
    # son constantes y su contribución al kernel se incorpora a los pesos.
    indicadores = -escalador.mean_[n:] / escalador.scale_[n:]
    factores = np.exp(-gamma * np.square(soportes[:, n:] - indicadores).sum(axis=1))
    pesos = defaultdict(float)
    for centro, peso in zip(soportes[:, :n], estimador.dual_coef_[0] * factores):
        pesos[tuple(centro)] += float(peso)
    return {"gamma": gamma, "sesgo": float(estimador.intercept_[0]),
            "centros": [[peso, *centro] for centro, peso in pesos.items() if peso != 0]}


def exportar_modelo(item, info):
    canal = cargar(item, info)
    if list(canal.named_steps) != ["imputar", "escalar", "modelo"] or list(canal.classes_) != [0, 1]:
        raise ValueError("El modelo tiene una estructura distinta del perfil activo.")
    escalador = canal.named_steps["escalar"]
    modelo = canal.named_steps["modelo"]
    identificador = item["id"]
    datos = {clave: item[clave] for clave in ("id", "nombre", "sha256")}
    datos.update(medias=escalador.mean_.tolist(), escalas=escalador.scale_.tolist())
    if identificador == "regresion_logistica":
        datos.update(coeficientes=modelo.coef_[0].tolist(), sesgo=float(modelo.intercept_[0]))
    elif identificador == "arbol_decision":
        datos["arboles"] = [arbol(modelo)]
    elif identificador == "random_forest":
        datos["arboles"] = [arbol(estimador) for estimador in modelo.estimators_]
    elif identificador == "svm":
        datos.update(svm(modelo, escalador))
    return datos


def informes(info):
    resumen = json.loads((RAIZ / "modelos_ia" / "experimentos.json").read_text(encoding="utf-8"))
    if resumen["protocolo_sha256"] != info["protocolo"]["sha256"]:
        raise ValueError("Las métricas agregadas corresponden a otro protocolo.")
    for experimento in resumen["cohortes"]:
        identificador = experimento["id"]
        cohorte = experimento["cohorte"]
        particion = "prueba" if identificador == "londres" else "oof_desarrollo"
        yield {
            "nombre": COHORTES[identificador],
            "evaluacion": experimento["protocolo"]["tipo_evaluacion"],
            "fuente": cohorte.get("fuente"),
            "limitaciones": cohorte["limitaciones"],
            "modelos": [
                {"nombre": item["nombre"], **{clave: item[particion][clave] for clave in METRICAS}}
                for item in experimento["modelos"]
            ],
        }


def main():
    # Limita la configuración al manifiesto y los artefactos. No carga settings.py ni SQLite.
    settings.configure(BASE_DIR=RAIZ)
    info = leer_manifiesto()
    if info["esquema"] != ESQUEMA_V2:
        raise ValueError("La ficha estática requiere las seis entradas de Londres v2.")
    caracteristicas = []
    for metadatos, (_, _, _, captura_min, captura_max) in zip(info["caracteristicas"], CARACTERISTICAS_V2):
        campo = {clave: metadatos[clave] for clave in ("clave", "etiqueta", "minimo", "maximo")}
        caracteristicas.append(dict(campo, capturaMin=captura_min, capturaMax=captura_max))
    datos = {
        "version": info["version"], "entrenadoEn": info["entrenado_en"],
        "caracteristicas": caracteristicas,
        "modelos": [exportar_modelo(item, info) for item in info["modelos"]],
        "cohortes": list(informes(info)),
    }
    contenido = json.dumps(datos, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    temporal = DESTINO.with_suffix(".tmp")
    temporal.write_text(f"// Generado con python -m scripts.exportar_pages.\nconst MaternaDatos = {contenido};\n", encoding="utf-8", newline="\n")
    temporal.replace(DESTINO)
    print(f"Inferencia y métricas exportadas a {DESTINO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
