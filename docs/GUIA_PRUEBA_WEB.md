# Probar la página con dos fichas ficticias

Guía del 8 de noviembre de 2026. Ejemplos comprobados con los modelos activos `materna-ia-v2-adae6a5c-s42`. Son datos inventados para aprender el recorrido; no corresponden a pacientes ni establecen diagnósticos. En registros reales se copian los datos disponibles sin modificarlos para buscar una respuesta.

## Abrir y entrar

El asistente inició la página el 8 de noviembre en `http://127.0.0.1:8000/`, después de comprobar que podía usar ese puerto. Para otro inicio usar `iniciar.bat` y la dirección que imprima; no asumir que siempre será 8000. La página queda activa a petición del usuario.

Entrar con usuario `investigador`, contraseña de prueba `Materna2026!`, y pulsar Registrar gestante. También existe revisor con la misma contraseña de prueba. No son cuentas de pacientes.

## Datos a ingresar

Fechas expresadas en día/mes/año; edades coherentes durante noviembre de 2026.

| Campo | Ejemplo ficticio negativo | Ejemplo ficticio positivo |
| --- | --- | --- |
| Fecha de nacimiento | 15/06/2000 | 15/06/1981 |
| Semanas de gestación actuales | 26 | 26 |
| Días adicionales | 0 | 0 |
| Diabetes previa | No | No |
| Número de embarazos | 2 | 5 |
| Tipo de prueba de glucosa | Tolerancia oral a la glucosa de 75 g | Tolerancia oral a la glucosa de 75 g |
| Semana de la prueba de glucosa | 26 | 26 |
| Condiciones de la prueba | Confirmadas, para esta simulación | Confirmadas, para esta simulación |
| Glucosa en ayunas, mg/dL | 85 | 95 |
| Glucosa a la hora, mg/dL | 140 | 140 |
| Glucosa a las dos horas, mg/dL | 120 | 120 |
| Edad al inicio del embarazo | 26 | 45 |
| IMC del primer control, kg/m² | 24 | 40 |
| Partos previos | 0 | 3 |
| Cesáreas previas | 0 | 1 |
| Semanas del primer control | 10 | 10 |
| Comparación de laboratorio esperada | Negativo en la prueba de 75 g ingresada | Positivo en los criterios evaluados |
| IA esperada de esta versión | Los cuatro modelos: clase 0, etiqueta sin GDM del estudio | Los cuatro modelos: clase 1, etiqueta GDM del estudio |

Desde v1.8 el formulario está organizado en Datos de la gestante, Antecedentes y primer control · IA y Prueba de glucosa · Laboratorio. En el desplegable opcional Diagnóstico médico conocido, dejar Diabetes gestacional diagnosticada en No registrado; es una referencia conocida por separado, no un selector del resultado. Se retiraron etnia, mediciones generales y datos del parto. Condiciones Confirmadas significa, en registros reales, plasma venoso, ayuno de al menos ocho horas y muestras de la misma TTGO de 75 g durante el embarazo; no se confirma si se desconoce ese contexto.

La comparación de laboratorio usa la [referencia OMS](https://www.who.int/tools/elena/interventions/assessment-methods-pregnancy) implementada y documentada en `CRITERIOS_Y_FUENTES.md`. La aplicación reserva el negativo de TTGO completa para semanas 24–28 y antecedente de diabetes previa No. Un faltante o una glucosa aislada baja no se transforma en negativo. Los modelos de IA usan otro protocolo y no utilizan estas glucosas como entradas.

## Qué mirar al guardar

Pulsar Guardar y ver resultado. En la ficha aparecen dos bloques separados: orientación por criterios de laboratorio y Clasificación experimental de los cuatro modelos. GDM es la sigla inglesa de DMG. Una coincidencia en estos ejemplos no implica que ambos mecanismos siempre coincidan; con otros datos los modelos pueden discrepar.

Primero probar la columna negativa. Luego registrar otra ficha con la columna positiva. También se puede editar una ficha ficticia y guardar para recalcular; consultar o recargar conserva la evaluación guardada. No usar los resultados como confirmación o descarte clínico de una enfermedad.

## Verificación realizada

Los dos formularios se validaron sin guardarlos (`save(commit=False)`). Se ejecutaron comparación de laboratorio y los cuatro artefactos reales: negativo con [0,0,0,0] y positivo con [1,1,1,1]. No se crearon fichas, no se importaron cohortes y no se reentrenó. El iniciador comprobó HTTP 200 y abrió el navegador predeterminado. Se deja únicamente la aplicación en ejecución para el recorrido del usuario; puede pedir al asistente detenerla al terminar.
