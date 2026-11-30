"""Informe legible derivado del mismo manifiesto que usa la web."""
import json
from pathlib import Path


def escribir_informe(info, destino):
    cohort, protocol = info["cohorte"], info["protocolo"]
    precisiones = [m["prueba"]["precision"] for m in info["modelos"]]
    lines = ["# Materna: evaluación de cuatro modelos de IA", "",
             f"Versión: `{info['version']}`. Entrenamiento: {info['entrenado_en']}.", "",
             "## Resultado y alcance", "", info["aviso"], "",
             "Los cuatro modelos ya están entrenados e integrados al guardado y edición de fichas. "
             f"La precisión positiva de esta evaluación va de {min(precisiones):.3f} a {max(precisiones):.3f}. "
             "Debe interpretarse junto con la sensibilidad, especificidad y matrices de confusión. "
             "No se presenta ninguno como herramienta diagnóstica ni se elige un ganador por el conjunto de prueba.", "",
             "## Datos utilizados", "",
             f"Archivo: `{cohort['archivo']}`. SHA-256: `{cohort['sha256']}`.", "",
             f"Fuente: {cohort['fuente']} . Estudio: {cohort['estudio']} .", "",
             f"De {cohort['filas_originales']} embarazos se utilizaron {cohort['filas_utilizadas']}. "
             f"Etiquetas utilizadas: {cohort['etiquetas_utilizadas']}. Exclusiones: {cohort['exclusiones']}.", "",
             "Las exclusiones se basan en las cuatro entradas, su rango de captura y la coherencia "
             "de los conteos, sin corregir ni sobrescribir la fuente. Un parto previo debe ser menor "
             "que el total de embarazos incluido el actual. Los rangos de captura no son umbrales diagnósticos.", "",
             "| Entrada | Columna de origen | Mínimo de desarrollo | Máximo de desarrollo |",
             "| --- | --- | ---: | ---: |"]
    for feature in info["caracteristicas"]:
        lines.append(f"| {feature['etiqueta']} | {feature['columna_fuente']} | {feature['minimo']:.2f} | {feature['maximo']:.2f} |")
    lines += ["", "No se usan identificadores, glucosas, TTGO, diagnóstico como entrada ni variables "
              "del parto. Tampoco se supone que el IMC pregestacional sea el del primer control, ni "
              "que la edad al registro sea la edad al inicio del embarazo.", "",
              "## Protocolo", "",
              f"Semilla: {protocol['semilla']}. Desarrollo: {protocol['desarrollo']} registros "
              f"({protocol['positivos_desarrollo']} positivos). Prueba reservada: "
              f"{protocol['prueba_reservada']} ({protocol['positivos_prueba']} positivos).", "",
              "Se reservaron grupos completos de perfiles idénticos con StratifiedGroupKFold. En "
              "desarrollo se realizaron cuatro particiones de validación cruzada con la misma agrupación. "
              "El escalado se ajusta dentro de cada partición. Parámetros prefijados, sin optimización, "
              "SMOTE ni selección de umbral o ganador por la prueba. Los artefactos se ajustaron "
              "solo sobre desarrollo; no se reentrenaron con la prueba.", "",
              f"Huella de la partición: `{protocol['huella_particion']}`.", "",
              "## Prueba reservada", "",
              "| Modelo | Sensibilidad | Especificidad | Precisión | F1 | AUC ROC | AP | Exactitud |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for model in [*info["modelos"], info["referencia"]]:
        m = model["prueba"]
        values = " | ".join(f"{m[k]:.3f}" for k in ("sensibilidad", "especificidad", "precision", "f1", "roc_auc", "pr_auc_ap", "exactitud"))
        lines.append(f"| {model['nombre']} | {values} |")
    lines += ["", "Las métricas están entre 0 y 1. La clase positiva es la etiqueta GDM del estudio. "
              "AP es average precision, un resumen de la curva precisión-recall; no es una probabilidad "
              "de enfermedad. La exactitud alta de la referencia mayoritaria oculta que no detecta "
              "ninguna etiqueta positiva.", "", "## Validación cruzada y matrices de confusión", ""]
    for model in info["modelos"]:
        cv, matrix = model["validacion_cruzada"]["roc_auc"], model["prueba"]["matriz_confusion"]
        lines += [f"### {model['nombre']}", "",
                  f"AUC ROC de validación: {cv['media']:.3f} ± {cv['desviacion']:.3f}. "
                  "La dispersión es la desviación de cuatro particiones, no un intervalo de confianza.", "",
                  "Matriz de prueba (filas: etiqueta real 0/1; columnas: predicción 0/1): "
                  f"`{matrix}`.", "", f"Parámetros: `{json.dumps(model['parametros'], ensure_ascii=False, sort_keys=True)}`.", ""]
    lines += ["## Limitaciones", ""] + [f"- {x}" for x in cohort["limitaciones"]]
    lines += ["", "La condición de diabetes previa requiere revisión en la aplicación; si es desconocida "
              "se solicita completar información. No se reconstruye a partir de textos ambiguos de la "
              "cohorte. Las etiquetas del estudio y las reglas OMS/INMP son protocolos diferentes.", "",
              "## Reproducir y usar", "", "En Windows con Python 3.12 de 64 bits:", "",
              "```powershell", ".\\.venv\\Scripts\\python.exe -m aprendizaje.entrenar", "```", "",
              "Requiere la fuente local original, que no se incluye en el ZIP. Para usar los modelos "
              "entregados no es necesario volver a entrenar. `modelos_ia/manifiesto.json` contiene las "
              "versiones de bibliotecas, las huellas de artefactos y las métricas completas. No cargar "
              "archivos joblib de terceros: el servicio solo admite artefactos locales del entrenamiento.", ""]
    Path(destino).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent / "modelos_ia"
    escribir_informe(json.loads((root / "manifiesto.json").read_text(encoding="utf-8")), root / "INFORME.md")
