# Comprobar la predicción en la web

Verificación del 8 de noviembre de 2026. No se cambió la integración ni se reentrenó.

## Conexión actual

Las fichas ya consultan los cuatro modelos de Londres v2. Al guardar o editar:

1. Django valida el formulario en `gestantes/views.py`.
2. `actualizar_ia()` prepara las seis entradas en el orden declarado en el manifiesto.
3. `gestantes/ia.py` carga los cuatro archivos joblib locales, comprueba contrato, versiones, ubicación y SHA-256, y ejecuta `model.predict([vector])`.
4. Guarda entradas, clases, puntajes internos, versión, huellas y fecha en `ia_detalle`/`ia_evaluada_en`.
5. La sección «Clasificación experimental» muestra una fila por modelo con la clase, el puntaje frente al corte cero y cómo se calculó. «Entradas utilizadas y huellas de los modelos» permite consultar el vector y las huellas SHA-256. Para evaluaciones anteriores al cambio, se muestran las clases guardadas.

Consultar una ficha recupera su resultado guardado; editar y guardar vuelve a ejecutar los modelos. La comparación de laboratorio es otra sección basada en criterios publicados. La tabla de métricas de Modelos de IA describe evaluación del entrenamiento; la salida para una ficha se encuentra en la propia ficha.

## Recorrido manual

Abrir `iniciar.bat`, iniciar sesión y pulsar Registrar gestante. Para un ejemplo ficticio durante noviembre de 2026: nacimiento 15/06/2000, gestación actual 26 semanas y 0 días, diabetes previa No, número de embarazos 2, edad inicial 26, IMC del primer control 24, partos previos 0, cesáreas previas 0 y semanas del primer control 10. Guardar y buscar la sección de IA, con cuatro modelos, versión y fecha. No hace falta inventar un diagnóstico ni completar glucosas para ejecutar estos modelos. Si se repite en otra fecha, mantener coherentes nacimiento y edad.

Para ver un desacuerdo, usar nacimiento 01/01/1996, edad inicial 30, IMC 26 y un parto previo con el resto de los datos del ejemplo. Con Londres v2, regresión logística y SVM devuelven la etiqueta sin GDM con puntajes −0,0668 y −0,2313. Árbol y Random Forest devuelven la etiqueta GDM con 0,0176 y 0,0314. Se comprobó por POST con CSRF en SQLite en memoria y se cotejaron las salidas guardadas con la ejecución directa de los cuatro artefactos. Las cifras son internas a cada modelo.

La evidencia de ejecución es que las entradas llegan a los estimadores entrenados y sus salidas coinciden con las guardadas. Un cambio de dato no necesariamente cambia la clase; puede conservarse dentro de la misma región de decisión.

## Comprobación funcional realizada

Se enviaron dos formularios ficticios mediante el cliente de pruebas de Django, con sesión y CSRF, utilizando los cuatro artefactos reales. Se observaron las llamadas a `predict()` sin sustituir su cálculo. En cada formulario se verificó una llamada por algoritmo con el vector exacto, igualdad con una ejecución directa del modelo, huellas/versión guardadas y consulta posterior sin recalcular.

Orden del vector: edad inicial, IMC del primer control, embarazos, partos previos, cesáreas previas y semanas del primer control.

| Vector ficticio | Regresión logística | Árbol | SVM | Random Forest |
| --- | ---: | ---: | ---: | ---: |
| [26, 24, 2, 0, 0, 10] | 0 | 0 | 0 | 0 |
| [45, 40, 5, 3, 1, 10] | 1 | 1 | 1 | 1 |

Son las clases aprendidas del estudio (0 sin etiqueta GDM, 1 con etiqueta GDM), observadas en `materna-ia-v2-adae6a5c-s42`; no se impusieron para el ejemplo. Otra versión podría dar otras salidas. Las fichas ficticias se revirtieron mediante transacción: las ocho originales permanecen idénticas. No se inició servidor ni navegador para esta comprobación automatizada.

Esto comprueba la integración de inferencia. Medir aciertos para una población nueva requiere contrastar predicciones con etiquetas conocidas de una cohorte independiente; ejecutar predict no demuestra por sí solo rendimiento clínico.

## Modelos corregidos del segundo Excel

Sus cuatro artefactos se muestran todavía como experimento separado, con siete entradas. Para aplicarlos también a fichas se deben añadir antecedente familiar, PCOS y sedentarismo, verificar el significado y momento de las otras entradas y conectar un perfil identificado de siete variables al guardar. No se deben enviar a ese perfil los seis valores de Londres ni sustituir sus entradas por ceros. Las cohortes y sus salidas deben seguir identificadas por separado.
