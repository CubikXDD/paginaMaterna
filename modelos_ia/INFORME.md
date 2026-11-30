# Reentrenamiento multifuente · continuidad técnica

Ejecución: `multifuente-v2-20261108183654`. 2026-11-08T18:36:54.639026+00:00.

Se entrenaron los mismos cuatro algoritmos en tres cohortes independientes: 12 artefactos. Se publican para las fichas los cuatro de Londres con seis entradas. Las otras cohortes se muestran en Modelos de IA como experimentos separados; sus columnas y etiquetas no se tratan como equivalentes.

## Fuentes revisadas

| Archivo | Uso |
| --- | --- |
| ANZICS-APD-Data-Dictionary.pdf | Diccionario ANZICS-APD de UCI, consultado; no contiene cohorte de gestantes para entrenar. |
| GDM Dataset.xlsx | Cohorte GDM independiente; ver auditoría y columnas incluidas/excluidas. |
| Gestational Diabetic Dat Set.xlsx | Cohorte GDM independiente; ver auditoría y columnas incluidas/excluidas. |
| Hyperglycaemia in pregnancy (HIP) (20-49 y) - Prevalence of gestational diabetes mellitus (GDM), % Indicator Table Export.xlsx | Tabla agregada de prevalencia/proyecciones; contexto, sin registros individuales etiquetados. |
| visceral_fat.csv | Cohorte GDM independiente; ver auditoría y columnas incluidas/excluidas. |
| wids-datathon-2021-diabetes-detection (1).ipynb | Referencia de técnicas; objetivo UCI diabetes_mellitus diferente. No ejecutado ni usado como cohorte. |
| wids-datathon-2021-diabetes-detection.ipynb | Referencia de técnicas; objetivo UCI diabetes_mellitus diferente. No ejecutado ni usado como cohorte. Duplicado de wids-datathon-2021-diabetes-detection (1).ipynb. |

## Procedimiento

Se congelaron protocolo, grillas y SHA-256 de fuentes antes del primer ajuste. Validación anidada 3×3 por grupos; búsqueda por average precision. Londres/PhysioNet: imputación mediana con indicadores; India corregida: siete entradas completas sin imputación ni indicadores. Escalado dentro del pipeline de cada partición. Pesos de clase; umbrales predeterminados, sin elegir por la prueba. Ningún identificador, diagnóstico, TTGO ni desenlace del parto se usa como predictor.

Londres mantiene la reserva v1 ya consultada: seguimiento histórico, no una prueba nueva independiente. India corregida aparta la reserva v2 ya consultada y usa OOF anidado solo en desarrollo. PhysioNet usa evaluación OOF anidada por su muestra pequeña. Los intervalos bootstrap por grupos son incertidumbre interna condicional, no validación externa.

## londres

23490 de 23490 filas elegibles; 1854 positivas. Desarrollo 18856; reserva 4634. Seguimiento de reserva histórica v1 (ya consultada).

Exclusiones: `{}`. Ausentes/inválidos tras validar: `{'edad_inicio_embarazo': 0, 'imc_primer_control': 0, 'numero_embarazos': 69, 'partos_previos': 255, 'cesareas_previas': 594, 'semanas_primer_control': 2167}`.

Entradas: Edad al inicio del embarazo; IMC del primer control; Número de embarazos; Partos previos; Cesáreas previas; Semanas del primer control.

| Modelo | Sensibilidad | Especificidad | Precisión | F1 | AUC ROC (IC interno 95%) | AP |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Regresión logística | 0.620 | 0.610 | 0.120 | 0.201 | 0.659 (0.635–0.688) | 0.132 |
| Árbol de decisión | 0.658 | 0.552 | 0.112 | 0.191 | 0.634 (0.608–0.664) | 0.123 |
| SVM | 0.612 | 0.617 | 0.120 | 0.201 | 0.662 (0.636–0.693) | 0.135 |
| Random Forest | 0.579 | 0.654 | 0.126 | 0.206 | 0.657 (0.633–0.686) | 0.134 |

La AP de la referencia mayoritaria es 0.079.

- Cohorte de Londres; no validación externa ni clínica de Materna.
- La reserva v1 ya fue consultada: se informa como seguimiento histórico, no como prueba independiente nueva.
- UID identifica episodios, no madres entre embarazos; la agrupación no garantiza independencia por persona.
- No se puede reconstruir diabetes previa con certeza en toda la cohorte.
- Etiqueta del estudio y criterios OMS/INMP de la página son protocolos distintos.

Fuente: https://doi.org/10.6084/m9.figshare.21806472 · Estudio/datos: https://doi.org/10.1186/s12889-023-17261-8.

## india

3525 de 3525 filas elegibles; 1372 positivas. Desarrollo 2820; reserva 0. Validación cruzada anidada OOF en desarrollo; reserva histórica apartada sin reevaluar.

Exclusiones: `{}`. Ausentes/inválidos tras validar: `{'edad': 0, 'embarazos': 0, 'antecedente_familiar': 0, 'sop': 0, 'diastolica': 0, 'hemoglobina': 0, 'sedentarismo': 0}`.

Entradas: Edad registrada; Número de embarazos; Antecedente familiar; Síndrome de ovario poliquístico; Presión diastólica; Hemoglobina; Sedentarismo.

| Modelo | Sensibilidad | Especificidad | Precisión | F1 | AUC ROC (IC interno 95%) | AP |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Regresión logística | 0.864 | 0.919 | 0.872 | 0.868 | 0.961 (0.953–0.967) | 0.926 |
| Árbol de decisión | 0.966 | 0.962 | 0.941 | 0.954 | 0.983 (0.978–0.987) | 0.960 |
| SVM | 0.965 | 0.965 | 0.946 | 0.956 | 0.986 (0.982–0.990) | 0.970 |
| Random Forest | 0.990 | 0.957 | 0.936 | 0.962 | 0.994 (0.991–0.996) | 0.986 |

La AP de la referencia mayoritaria es 0.389.

Reserva histórica apartada sin reevaluar: 705 filas. Las métricas anteriores casi perfectas se retiran de la comparación vigente por el atajo de ausencia detectado. No comparar directamente aquellas cifras de reserva con este OOF de desarrollo.

Control del perfil corregido: Las siete entradas de desarrollo están completas; todas las máscaras de ausencia son idénticas. El pipeline rechaza NaN/inf en fit y predict. Con una máscara constante, AUC ROC = 0,500. Se elimina el atajo conocido, sin declarar resueltos otros posibles sesgos del conjunto.

- Cohorte publicada de 3.525 filas; no se combina con Londres ni PhysioNet.
- No hay identificador estable de persona; se agrupan perfiles completos iguales.
- Tiempos de laboratorio y selección de participantes no verificables en el archivo: clasificación retrospectiva, sin afirmar predicción temprana.
- Se retiraron IMC, HDL y sistólica para eliminar el atajo conocido de sus patrones de ausencia; los archivos originales permanecen intactos.
- La reserva v2 de 705 filas ya fue consultada y queda apartada: no se vuelve a evaluar ni usar para elegir esta corrección.
- Evaluación OOF anidada en desarrollo tras una auditoría previa: interna y exploratoria, no una nueva prueba independiente.
- Eliminar este atajo no demuestra ausencia de otros sesgos de selección, construcción o disponibilidad temporal; se requiere otra cohorte independiente para comprobar transferencia.

Fuente: https://www.kaggle.com/datasets/sumathisanthosh/gestational-diabetes-mellitus-gdm-data-set · Estudio/datos: https://doi.org/10.32604/cmc.2021.017612.

## physionet

131 de 133 filas elegibles; 17 positivas. Desarrollo 131; reserva 0. Validación cruzada anidada OOF (sin prueba separada).

Exclusiones: `{'gestacion_fuera_del_intervalo_basal': 1, 'diabetes_previa_o_desconocida': 1}`. Ausentes/inválidos tras validar: `{'edad': 0, 'etnia': 1, 'diastolica': 0, 'sistolica': 0, 'grasa_visceral': 0, 'embarazos': 5, 'imc': 1, 'gestacion_medicion_dias': 0}`.

Entradas: Edad registrada; Etnia codificada en la fuente; Presión diastólica; Presión sistólica; Grasa visceral Armellini; Número de embarazos; IMC pregestacional; Gestación al medir (días).

| Modelo | Sensibilidad | Especificidad | Precisión | F1 | AUC ROC (IC interno 95%) | AP |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Regresión logística | 0.706 | 0.763 | 0.308 | 0.429 | 0.701 (0.540–0.838) | 0.328 |
| Árbol de decisión | 0.588 | 0.825 | 0.333 | 0.426 | 0.774 (0.649–0.890) | 0.294 |
| SVM | 0.471 | 0.763 | 0.229 | 0.308 | 0.661 (0.501–0.823) | 0.295 |
| Random Forest | 0.529 | 0.789 | 0.273 | 0.360 | 0.744 (0.638–0.858) | 0.330 |

La AP de la referencia mayoritaria es 0.130.

- Muestra pequeña con pocos positivos: solo validación cruzada interna anidada; alta incertidumbre.
- Etiqueta registrada en atención habitual, sin armonizar con las otras cohortes.
- Se excluyen diabetes previa y mediciones posteriores a 20 semanas completas.
- La copia del CSV de la carpeta datos tiene el mismo SHA-256: no se duplica la muestra.

Fuente: https://physionet.org/content/maternal-visceral-adipose/1.0.0/ · Estudio/datos: https://doi.org/10.13026/p729-7p53.

## Reproducir y continuar

```powershell
.\.venv\Scripts\python.exe -m aprendizaje.reentrenar
```

Requiere las tres fuentes originales y dependencias fijadas. No cambia los originales ni lee/escribe SQLite. El protocolo y los resultados completos, razones de exclusión por columna, parámetros de cada pliegue, matrices y huellas están en `modelos_ia/experimentos.json`. Los otros ocho artefactos quedan en `experimentos_ia/<ejecución>/`; no se cargan por HTTP. Una interrupción puede retomarse con `--reanudar <carpeta>` si fuentes y protocolo coinciden. `aprendizaje.entrenar` conserva el experimento v1.

La web solicita dos entradas nuevas: cesáreas previas y semanas del primer control. Las fichas previas no se reclasifican al consultar. Resultados demostrativos, sin probabilidades personales ni cambios al diagnóstico clínico. No se afirma aptitud clínica ni calidad de publicación a partir de estas métricas.

## Auditoría posterior de calidad del segundo Excel

Auditoría posterior, perfil histórico retirado: solo sus indicadores de ausencia alcanzaban AUC ROC 0.981 en desarrollo. El perfil vigente excluye IMC, HDL y sistólica, usa siete variables completas y rechaza faltantes, sin imputación ni indicadores. Sus máscaras son constantes (AUC 0,500); el atajo conocido queda eliminado de las entradas. Persisten límites de procedencia y otros sesgos posibles.

Auditoría descriptiva posterior a los resultados; sin usar la reserva ni modificar selección, umbrales o artefactos.

Reproducir: `.\.venv\Scripts\python.exe -m aprendizaje.auditar_calidad`. Detalle agregado en `experimentos.json`, campo `calidad_datos` de India. Esta auditoría no cambia artefactos ni métricas; la corrección se realiza por el comando independiente `aprendizaje.corregir_india`.
