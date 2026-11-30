# Comparación educativa de laboratorio

Revisión de fuentes: 19 de octubre de 2026. Versión implementada: `oms2013-inmp2023-v1`.

Desde el 7 de noviembre de 2026 Materna incorpora además una sección independiente de cuatro modelos académicos, descrita en `PLAN_MODELOS_IA.md`. Este documento y sus cuatro estados siguen describiendo exclusivamente la comparación de laboratorio. Las etiquetas del conjunto de entrenamiento no se recalculan con estos umbrales ni se presentan como el mismo protocolo.

## Alcance y decisión

El usuario pidió relacionar datos para obtener un resultado más razonable sin entrenar ML. Se investigaron el conjunto de referencia y guías oficiales. Una frecuencia en una muestra o similitud entre pacientes no equivale a una probabilidad individual validada. Por eso no se implementaron porcentajes ni un clasificador por vecinos. La aplicación compara cifras de laboratorio con criterios de referencia explícitos; no se ha validado como herramienta clínica.

La salida conserva «Resultado demostrativo», su explicación y sus fuentes. No confirma ni descarta una enfermedad en una persona. No se usa para tratamiento ni sustituye la interpretación profesional. El número de ficha ya no interviene.

## Fuentes consultadas

1. [OMS, evaluación durante el embarazo](https://www.who.int/tools/elena/interventions/assessment-methods-pregnancy): reproduce los criterios de hiperglucemia de 2013; diferencia diabetes gestacional de diabetes en el embarazo.
2. [INMP Perú, guías aprobadas mediante RD 230-2023](https://www.inmp.gob.pe/uploads/RD_N%C2%B0_230-2023-DG-INMP-MINSA.pdf): capítulo de diabetes en el embarazo, páginas impresas 248–249. Recoge glucosa en ayunas y TTGO de 75 g entre semanas 24–28; señala límites de HbA1c para este fin.
3. [NIDDK, pruebas y diagnóstico](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/gestational/tests-diagnosis): contexto de laboratorio y diferencias entre pruebas. Su recorrido de dos pasos no se mezcla con el de 75 g de esta aplicación.
4. [PhysioNet, Visceral adipose tissue measurements during pregnancy v1.0.0](https://physionet.org/content/maternal-visceral-adipose/1.0.0/), DOI 10.13026/p729-7p53: cohorte brasileña final de 133 gestantes, con desenlaces registrados hasta el parto. Describe sesgos potenciales de medición y de clasificación del desenlace. No demuestra que las semejanzas entre sus filas den probabilidades válidas para las usuarias de Materna. No se descargaron ni importaron filas al sistema.
5. [OMS, anuncio de actualización de criterios, 25/09/2026](https://www.who.int/japan/news/detail-global/25-09-2026-who-to-update-the-recommendations-on-criteria-and-diagnosis-of-hyperglycaemia-in-pregnancy): el anuncio no sustituye por sí mismo los criterios publicados. La implementación tiene versión fija; no presume que sea el único protocolo ni una aprobación de la OMS a la aplicación.

Los criterios difieren entre guías y países. Esta implementación utiliza la referencia identificada arriba y no mezcla umbrales de NICE, pruebas de 50/100 g, objetivos de tratamiento o pruebas de personas no embarazadas.

## Entradas y condiciones

- Resultados de laboratorio de plasma venoso, ayuno de al menos ocho horas, tomados durante este embarazo.
- Tipo de prueba y semana gestacional de la muestra, que puede diferir de la semana actual.
- Para TTGO, las tres cifras pertenecen a la misma prueba de 75 g. No usar lecturas de glucómetro doméstico o pruebas de otras cargas.
- Diabetes previa debe informarse; un antecedente desconocido no se supone negativo. Si es positiva, se solicita revisión y no se clasifica como un caso nuevo de diabetes gestacional.
- El recorrido de TTGO se limita a semanas 24–28. Fuera de ese intervalo se indica revisión; no se aplica automáticamente un negativo.

## Reglas implementadas

| Medición | Criterio de referencia que produce positivo orientativo | Estado de revisión diferenciado |
| --- | --- | --- |
| Ayunas | Desde 92 y por debajo de 126 mg/dL | Desde 126 mg/dL |
| Una hora tras 75 g | Desde 180 mg/dL | No se inventa otro umbral para esta muestra |
| Dos horas tras 75 g | Desde 153 y por debajo de 200 mg/dL | Desde 200 mg/dL |

Se necesita un solo valor que alcance un criterio para una salida positiva orientativa. Antes se verifica el contexto y se separan los valores de revisión. No se presenta como diagnóstico automático de diabetes gestacional un valor que requiere valorar diabetes en el embarazo.

El negativo de esta comparación exige TTGO completa en el intervalo admitido, con las tres cifras por debajo de los umbrales. Es negativo respecto de la prueba ingresada, no una garantía de ausencia de enfermedad ni una revocación de diagnósticos registrados.

Una glucosa en ayunas baja aislada no descarta diabetes gestacional: se muestra información insuficiente y la explicación correspondiente. Los datos faltantes no se rellenan con ceros ni se convierten en negativos. Siempre hay una salida explicada después de un guardado válido; no se mantiene el ambiguo estado pendiente.

No se utilizan edad, etnia, presión, grasa visceral, IMC, HbA1c o hemoglobina para fabricar una probabilidad o puntuación. Los desenlaces del parto y el diagnóstico confirmado tampoco son predictores; utilizarlos filtraría al supuesto test información posterior o su propia respuesta.

## Persistencia e historia

`evaluacion_estado`, `evaluacion_detalle` y `evaluado_en` guardan la salida, explicación, versión y momento de cálculo. Al editar se recalculan con los nuevos datos. No se modifica `diabetes_gestacional_confirmada`.

`resultado_simulado` conserva ejemplos anteriores asignados por número. No se borran ni se convierten en comparaciones actuales. La migración 0004 agrega campos vacíos o nulos sin asumir la procedencia de las mediciones antiguas. Las migraciones históricas 0001–0003 permanecen para reproducir la evolución de la base; su antigua alternancia no se ejecuta al guardar en el flujo actual.

## Datos ficticios para probar el recorrido

Usar fecha de nacimiento 15/06/2000, gestación actual 26 semanas y 0 días, diabetes previa «No», tipo «Tolerancia oral a la glucosa de 75 g», semana de la prueba 26 y condiciones «Confirmadas». Solo confirmar esas condiciones en pruebas ficticias o cuando estén respaldadas por el informe real.

| Ejemplo ficticio | Ayunas | Una hora | Dos horas | Salida esperada |
| --- | --- | --- | --- | --- |
| Prueba completa bajo los umbrales | 85 | 140 | 120 | Negativo en la prueba ingresada |
| Un criterio alcanzado | 95 | 140 | 120 | Positivo en los criterios evaluados |
| Valor que requiere otra valoración | 126 | 140 | 120 | Requiere evaluación médica |
| Falta muestra a dos horas | 85 | 140 | Vacío | Información insuficiente |

Todas las cifras son mg/dL. Las demás mediciones pueden quedar vacías. El resultado se conserva al consultar y se actualiza al editar; no depende del número generado.
