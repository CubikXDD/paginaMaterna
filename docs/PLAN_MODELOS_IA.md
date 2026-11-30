# Modelos de Materna · versión 1.7.1

Actualización: 8 de noviembre de 2026. El usuario autorizó corregir el atajo por ausencias hallado en el segundo Excel. Esta guía es técnica; los resultados numéricos se generan en [../modelos_ia/INFORME.md](../modelos_ia/INFORME.md).

## Qué se entrena

Regresión logística, árbol de decisión, SVM y Random Forest. Son **cuatro algoritmos**, ajustados por separado en tres cohortes: doce artefactos, sin contarlos como doce algoritmos distintos. Los tres algoritmos adicionales del final siguen pendientes. Bagging es una técnica de ensamble que ya utiliza Random Forest; sus árboles no cuentan como modelos adicionales para la comparación.

El bosque de Londres v2 usa 200 árboles y `bootstrap=True`. Cada árbol recibe una muestra distinta con reemplazo desde desarrollo. La clasificación usa el promedio de las salidas de sus árboles. `python -m scripts.verificar_bagging` carga el artefacto activo, comprueba el muestreo y reproduce su clase y puntaje en dos fichas ficticias. [Configuración del entrenamiento](../aprendizaje/reentrenar.py), [comprobaciones](../evidencias/README.md), [documentación de RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html).

## Uso de todos los materiales

| Archivo | Tratamiento |
| --- | --- |
| GDM Dataset.xlsx | 23.490 filas, todas elegibles para el experimento; seis predictores. Cuatro modelos activos en las fichas. |
| Gestational Diabetic Dat Set.xlsx | 3.525 filas elegibles; perfil corregido de siete entradas completas. Se reentrena y evalúa OOF con 2.820 de desarrollo, manteniendo 705 de la reserva ya consultada apartadas sin reevaluar. Cuatro modelos experimentales separados. |
| visceral_fat.csv | 133 filas; 131 elegibles y 17 positivas tras excluir diabetes previa y una medición posterior a 20 semanas completas. Ocho predictores; cuatro modelos experimentales. La copia en datos/ tiene la misma huella y no se duplica. |
| Hyperglycaemia in pregnancy … Indicator Table Export.xlsx | Prevalencias agregadas y proyecciones; contexto, sin fabricar pacientes a partir de porcentajes. |
| Dos notebooks WiDS | Copias idénticas del mismo trabajo de diabetes mellitus en UCI; leídos como referencia de técnicas, sin ejecutarlos ni reutilizar sus etiquetas/modelos. Sus CSV de entrenamiento no fueron suministrados. |
| ANZICS-APD-Data-Dictionary.pdf | Diccionario de UCI consultado; no es una cohorte individual de gestantes. |

Se inspeccionan todos los archivos y se entrena con las tres tablas individuales pertinentes, sin concatenar etiquetas con definiciones diferentes. Originales intactos, sin importar filas a SQLite. SHA-256, columnas incluidas/excluidas y razones, ausentes/inválidos y exclusiones están en `modelos_ia/experimentos.json`. Los Word originales conservan su función de requisitos/contexto y no son ejemplos etiquetados para entrenamiento.

Procedencia: [Londres, depósito](https://doi.org/10.6084/m9.figshare.21806472) y [estudio](https://doi.org/10.1186/s12889-023-17261-8); [segundo Excel, depósito](https://www.kaggle.com/datasets/sumathisanthosh/gestational-diabetes-mellitus-gdm-data-set) y [publicación de origen](https://doi.org/10.32604/cmc.2021.017612); [PhysioNet](https://physionet.org/content/maternal-visceral-adipose/1.0.0/).

## Predictores y limpieza

- Londres: edad registrada al inicio, IMC del primer control, número de embarazos, partos previos, cesáreas previas y semanas del primer control. Se conserva el mapeo de las cuatro entradas v1, con las limitaciones de sus definiciones de origen. No se presupone igualdad entre IMC pregestacional y del primer control. Los códigos de etnia británicos no se convierten por suposición a la clasificación binaria de la web; la privación territorial británica y textos sin diccionario tampoco se incorporan por asumir equivalencia local.
- Segundo Excel corregido: edad, número de embarazos, antecedente familiar, PCOS, diastólica, hemoglobina y sedentarismo. IMC, HDL y sistólica se retiran completamente del perfil por el patrón de ausencia asociado a etiqueta: desactivar indicadores conservando la mediana todavía podría revelar faltantes. Las siete entradas de desarrollo están completas; `ExigirEntradasCompletas` rechaza NaN/inf y dimensiones incorrectas en fit y predict. No se imputa ni se añaden máscaras. Los otros campos ambiguos/diagnósticos siguen excluidos. Se conserva clasificación retrospectiva, sin afirmar predicción temprana.
- PhysioNet: edad, etnia codificada de origen, presiones, grasa visceral, embarazos, IMC pregestacional y gestación al medir. El formato semanas,días se convierte a días, por ejemplo 12,1 = 85 días.

No se usan ID, glucosas/TTGO, diagnóstico objetivo ni desenlaces del parto como predictores. Los valores imposibles se marcan ausentes en la matriz, sin modificar originales. Londres/PhysioNet aprenden imputación e indicadores dentro de cada fit. India corregida exige siete entradas completas: si una nueva fuente introduce ausencias en desarrollo, el entrenamiento falla explícitamente, sin imputar ni eliminar filas silenciosamente. Los indicadores pueden ser informativos según la [documentación de scikit-learn](https://scikit-learn.org/stable/modules/impute.html); en esta fuente ese patrón constituía un atajo incompatible con interpretar el resultado como aprendizaje de valores clínicos.

## Evaluación

El protocolo y las grillas se congelan con huellas de fuentes/código antes del primer ajuste. Semilla 42. Se aplican los mismos pliegues para comparar los cuatro algoritmos.

1. Londres conserva exactamente los 4.634 registros de la reserva v1. Ya se consultaron sus métricas: se informa como seguimiento histórico, sin presentarla como nueva prueba independiente. Desarrollo incluye 18.856 filas; no se usa la reserva para ajustar ni elegir parámetros.
2. El segundo Excel mantiene las mismas 705 filas de la antigua reserva apartadas. Ya fue consultada: no se vuelve a evaluar ni se renombra como prueba nueva. Los cuatro modelos corregidos se ajustan y evalúan OOF anidado solo con las 2.820 de desarrollo, ahora agrupadas por las siete entradas usadas (2.450 perfiles). Es una evaluación interna exploratoria después de auditoría; falta otra cohorte independiente para comprobar transferencia.
3. PhysioNet usa las 131 filas elegibles en validación cruzada anidada; sin una reserva diminuta adicional. Las métricas son OOF de la evaluación externa. Los artefactos finales ajustados con toda esa cohorte no se evalúan por resustitución.

En desarrollo se realiza validación anidada 3×3 StratifiedGroupKFold: tres pliegues externos y búsqueda en tres internos. Los perfiles idénticos se mantienen juntos. Londres agrupa por las cuatro entradas originales para conservar su reserva; las otras cohortes por todos los predictores. No hay identificador estable de madre que garantice independencia entre personas/embarazos diferentes.

Búsqueda por average precision: C en 0,1/1/10 para regresión y SVM; profundidad 3/6 y hojas mínimas 10/30 para árbol; profundidad 6/sin límite y hojas 5/20 para Random Forest de 200 árboles. Pesos de clase balanced, o balanced_subsample en bosque. Umbrales predeterminados, sin elegirlos por prueba ni OOF externo; sin SMOTE. Imputación y escalado dentro del pipeline. Referencia mayoritaria y métricas de sensibilidad, especificidad, precisión, F1, AUC ROC, AP y matrices.

Los intervalos de evaluación usan 300 bootstrap por grupos de las predicciones; expresan incertidumbre interna condicional, sin validación externa ni clínica. No se elige un ganador por prueba ni se mezclan resultados de las tres poblaciones en una sola cifra.

## Integración a la web

Los cuatro modelos activos son los de Londres v2; las otras dos cohortes se muestran como experimentos separados en `/modelos/`, sin aplicar automáticamente sus artefactos a fichas con variables distintas. La web solicita seis entradas y diabetes previa No; si faltan datos se explica, sin una clasificación negativa. La imputación del experimento no autoriza completar silenciosamente fichas de usuarios.

Migración 0006: `cesareas_previas` y `semanas_primer_control` nulos, sin recalcular fichas. Validación de cesáreas ≤ partos previos y primer control ≤ gestación actual. Los valores deben estar dentro de lo observado en desarrollo.

`ia_detalle` y `ia_evaluada_en` mantienen clases, puntajes internos, versión, entradas y huellas aparte de criterios OMS/INMP, legado y diagnóstico clínico. La clase se obtiene de `predict`. Regresión logística y SVM guardan `decision_function`. El árbol y el bosque guardan la diferencia entre los valores ponderados de las clases 1 y 0 que devuelve `predict_proba`. Los cuatro puntajes se leen respecto de cero en la escala propia de cada algoritmo, sin probabilidades personales. La tabla de la ficha explica esta lectura y enlaza a las métricas agregadas en `/modelos/`.

Guardado y edición son transaccionales. La consulta lee el resultado guardado, incluidas fichas de v1 o sin `puntaje`. Todos los resultados son demostrativos y carecen de validación clínica.

## Reproducir y trasladar

```powershell
.\.venv\Scripts\python.exe -m aprendizaje.reentrenar
.\.venv\Scripts\python.exe -m aprendizaje.auditar_calidad
```

También `entrenar_modelos.bat`. Python 3.12 de 64 bits, Windows x64, dependencias fijadas; se requieren las tres cohortes originales para reproducir, pero no para utilizar los modelos entregados. Un solo proceso/hilo científico, sin servidores ni entrenamiento por HTTP.

El segundo comando reproduce la auditoría del perfil histórico de diez entradas: sus indicadores alcanzaban AUC ROC 0,981 en desarrollo. En el perfil vigente las siete columnas están completas y todas las máscaras son iguales (referencia constante AUC = 0,500). Se elimina el atajo conocido de las entradas, sin declarar resueltos otros posibles sesgos ni afirmar fabricación de datos. Las métricas casi perfectas anteriores se retiran de la comparación vigente; el antecedente permanece archivado.

Para actualizar solo India desde v1.7, sin repetir Londres/PhysioNet: `.venv\\Scripts\\python.exe -m aprendizaje.corregir_india` y luego el comando de auditoría. Se conserva exactamente el manifiesto y los cuatro joblib activos de las fichas. El comando es idempotente si ya está aplicada la corrección. Su protocolo, siete entradas, grillas, versiones, reserva y huellas se congelan antes de fit en `experimentos_ia/correccion-india-v3-.../`; admite `--reanudar <carpeta>` si se interrumpe antes de publicar.

Una ejecución completa conserva protocolo, resultados y doce artefactos en `experimentos_ia/<ejecución>/`. Para retomar una interrupción: `--reanudar <carpeta>`; exige las mismas fuentes, código y protocolo. No modificar protocolo para perseguir resultados vistos y describirlo como evaluación nueva.

`modelos_ia/manifiesto.json` publica atómicamente los cuatro artefactos web cuando terminan las tres cohortes. `experimentos.json` conserva resultados agregados. `INFORME.md` es el resumen técnico generado. Solo cargar joblib de este entrenamiento local; no subir modelos externos. El módulo `aprendizaje.entrenar` reproduce el experimento histórico v1, no el procedimiento vigente.

El ZIP incluye solo cuatro joblib activos, métricas, documentación técnica, código y wheels. Excluye originales, `experimentos_ia/`, QA, secretos, entorno y fichas salvo opción explícita. Las pruebas de software emplean datos sintéticos; las cohortes reales solo se leen para los experimentos autorizados.
