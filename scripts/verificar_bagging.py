"""Verifica el bagging del bosque de Londres con los artefactos ya entrenados."""

from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from django.conf import settings
from sklearn.ensemble import RandomForestClassifier

from aprendizaje.reentrenar import candidatos
from gestantes.ia import cargar, evaluar_modelos, leer_manifiesto


PERFILES_FICTICIOS = ([26, 24, 2, 0, 0, 10], [45, 40, 5, 3, 1, 10])


def verificar_muestras(bosque, filas_desarrollo):
    if not isinstance(bosque, RandomForestClassifier) or not bosque.bootstrap:
        raise AssertionError("El artefacto activo no es un Random Forest con bootstrap.")

    muestras = bosque.estimators_samples_
    huellas = {sha256(indices.tobytes()).digest() for indices in muestras}
    repeticiones = [indices.size - np.unique(indices).size for indices in muestras]
    if len(muestras) != bosque.n_estimators or len(huellas) != len(muestras):
        raise AssertionError("Se esperaba una muestra distinta por cada árbol.")
    if any(indices.size != filas_desarrollo for indices in muestras) or min(repeticiones) < 1:
        raise AssertionError("Se esperaban muestras completas de desarrollo con repeticiones.")
    return min(repeticiones), max(repeticiones)


def verificar_perfil(canal, bosque, campos, perfil):
    muestra = [perfil]
    transformada = canal[:-1].transform(muestra)
    promedio = np.mean([arbol.predict_proba(transformada)[0] for arbol in bosque.estimators_], axis=0)
    np.testing.assert_allclose(canal.predict_proba(muestra)[0], promedio, rtol=1e-12, atol=1e-12)

    ficha = SimpleNamespace(diabetes_previa=False, semanas_actuales=26, **dict(zip(campos, perfil)))
    resultado = evaluar_modelos(ficha)
    if resultado["estado"] != "evaluado" or len(resultado["modelos"]) != 4:
        raise AssertionError("La ficha debe obtener las cuatro clasificaciones de Londres.")
    salida = next(item for item in resultado["modelos"] if item["id"] == "random_forest")
    clase = int(bosque.classes_[promedio.argmax()])
    if salida["clase"] != clase:
        raise AssertionError("La clase de la ficha difiere del promedio de los árboles.")
    np.testing.assert_allclose(salida["puntaje"], promedio[1] - promedio[0], rtol=1e-12, atol=1e-12)
    return resultado["modelos"]


def main():
    if not settings.configured:
        settings.configure(BASE_DIR=Path(__file__).resolve().parent.parent)
    info = leer_manifiesto()
    item = next(modelo for modelo in info["modelos"] if modelo["id"] == "random_forest")
    canal = cargar(item, info)
    bosque = canal.named_steps["modelo"]
    candidato = candidatos()["random_forest"].named_steps["modelo"]
    if (candidato.bootstrap, candidato.n_estimators, candidato.max_features) != (
        bosque.bootstrap, bosque.n_estimators, bosque.max_features
    ):
        raise AssertionError("El artefacto no coincide con la configuración de bagging del entrenamiento.")
    campos = [campo["clave"] for campo in info["caracteristicas"]]
    desarrollo = info["protocolo"]["desarrollo"]
    menor, mayor = verificar_muestras(bosque, desarrollo)

    print(f"Modelo de Londres en las fichas: {info['version']}")
    print(f"SHA-256 verificado: {item['sha256']}")
    print(f"Entrenamiento · candidatos()['random_forest']: bootstrap={candidato.bootstrap}, árboles={candidato.n_estimators}")
    print(f"RandomForestClassifier | bootstrap={bosque.bootstrap} | árboles={bosque.n_estimators}")
    print(f"Cada árbol recibió una muestra distinta con {desarrollo:,} extracciones con reemplazo.")
    print(f"Extracciones repetidas por árbol: entre {menor:,} y {mayor:,}.")
    print()
    for numero, perfil in enumerate(PERFILES_FICTICIOS, start=1):
        print(f"Perfil ficticio {numero}   {perfil}")
        for modelo in verificar_perfil(canal, bosque, campos, perfil):
            print(f"  {modelo['nombre']:<22} clase {modelo['clase']}   puntaje {modelo['puntaje']:+.6f}")
        print(f"  OK: el promedio de {bosque.n_estimators} árboles coincide con Random Forest en la ficha.")
        print()
    print("OK: bagging e inferencia de los cuatro modelos verificados con datos ficticios.")


if __name__ == "__main__":
    main()
