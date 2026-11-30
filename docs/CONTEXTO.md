# Contexto y decisiones vigentes

## Encargo

Ampliación del 30 de noviembre de 2026. El usuario pidió publicar Materna en GitHub Pages sin servidor Python ni guardado de fichas. La edición pública de `github-pages/` usa datos ficticios, calcula laboratorio e IA en el navegador y deja corregir o imprimir el resultado actual. Las cuentas y el historial compartido corresponden a la edición local de Django. El repositorio público recibe el sitio estático y sus parámetros de inferencia y métricas agregadas.

Ampliación del 8 de noviembre de 2026, v1.8: el usuario pidió completar el acceso para crear cuentas propias y retirar etnia/campos sin uso en la inferencia activa. Se permite alta local de miembros del equipo, edición del nombre y cambio de contraseña. Se conserva el acceso compartido a fichas, sin cuentas de pacientes ni despliegue público. El registro se centra en primer control y glucosas; diagnóstico médico conocido opcional. Los campos retirados se conservan solo como historial de las fichas anteriores y no se aceptan por POST. Ver `ACCESO_Y_CAMPOS.md`.

Proyecto universitario Materna. El usuario encargó inicialmente la página web con Django, Bootstrap y SQLite, con el modelo a cargo de sus compañeros. También pidió comprobar el equipo, facilitar el traslado y mantener documentación Markdown. El 7 de noviembre de 2026 amplió el trabajo y autorizó entrenar los cuatro modelos seleccionados e integrarlos a la página con las fuentes recopiladas en `datos/dataset y cosas utiles/`; ver `PLAN_MODELOS_IA.md`.

## Decisión del 19 de octubre de 2026

Tras probar una versión con casos A/B, el usuario pidió retirar esos controles del formulario. Después aclaró que tampoco quiere una sección aparte de preparación de presentaciones: pidió eliminarla.

Se eliminaron el selector de resultado, la sección de casos de Inicio, la precarga por URL y el comando que creaba ejemplos. No se añadió una ruta de preparación ni campos ocultos. El registro es un formulario normal de datos de la gestante.

Después de probar el formulario sin controles, el usuario aclaró que debía recibir un resultado. Se implementaron temporalmente ejemplos por número de ficha. Más tarde pidió una funcionalidad que relacionara datos reales, sin entrenar ML. Esa ampliación reemplaza la alternancia en el flujo activo por una comparación educativa de laboratorio con criterios publicados OMS/INMP.

Se investigó el conjunto original de PhysioNet y sus limitaciones, además de fuentes médicas oficiales. No se infiere una probabilidad personal a partir de una cohorte pequeña ni se promete fiabilidad clínica. Se utiliza una regla explícita de referencia, con justificación visible y sin porcentajes. La ficha mantiene «Resultado demostrativo» y explica que la aplicación no está validada clínicamente.

Se añadieron tipo de prueba, confirmación de condiciones, semana de la muestra y glucosas a una/dos horas. No se presupone ese contexto a partir de la «primera glucosa en ayunas» original. Una TTGO incompleta o fuera del protocolo no recibe un negativo. El detalle está en `CRITERIOS_Y_FUENTES.md`.

La migración 0004 agrega campos sin recalificar fichas existentes. Los ejemplos anteriores quedan identificados como históricos. Cada guardado válido genera una comparación en `evaluacion_estado` y `evaluacion_detalle`, con versión y fecha; editar los datos vuelve a evaluarlos. Consultar una ficha no escribe en SQLite.

## Reglas de datos

- Mantener separados el diagnóstico clínico conocido, el ejemplo histórico y la comparación educativa actual.
- El formulario público no permite elegir ni modificar resultados, tampoco mediante un POST manipulado.
- No asignar resultados por número de ficha ni fabricar probabilidades personales. La comparación de laboratorio aplica la referencia documentada y admite información insuficiente. La sección de IA muestra por separado cuatro clasificaciones académicas según `PLAN_MODELOS_IA.md`, con datos, versión y fecha propios; no sustituye la comparación ni el diagnóstico clínico.
- No borrar fichas existentes al retirar funcionalidades de presentación.
- No exigir datos del parto para guardar el registro inicial.
- Los faltantes numéricos o booleanos son nulos, no ceros.
- La edad gestacional usa semanas y días. La edad materna se refiere a la fecha original de la ficha.

## Interfaz y tecnología

Inicio, formulario, ficha y listado con búsqueda. Paleta azul marino y ciruela. Bootstrap y recursos locales para trabajar sin Internet después de instalar Python y configurar el proyecto. La versión 1.6 añade login para el equipo con investigador y revisor, ambos con clave de prueba Materna2026! y los mismos accesos. No hay cuentas de pacientes ni despliegue público. El usuario pidió concentrarse en la página; mantener documentación técnica breve, sin nuevos informes académicos.

## Fuentes conservadas

Los dos Word y `visceral_fat.csv` de `datos/` no se modifican ni importan automáticamente. El CSV contiene 133 registros y 15 columnas; fecha de nacimiento, hemoglobina y HbA1c fueron solicitudes adicionales. La documentación científica menciona campos que no están disponibles y criterios de inclusión que discrepan de algunos registros; su tratamiento corresponde al equipo del modelo.

Fuente original: https://physionet.org/content/maternal-visceral-adipose/1.0.0/ .

## Historial breve

- 18 de octubre: primera versión con dos escenarios ficticios y documentación de instalación/traslado.
- 18 de octubre: identidad azul marino y ciruela; simplificación de avisos repetidos.
- 19 de octubre: eliminación de los controles A/B y de la preparación de presentaciones; registro normal con evaluación pendiente.
- 19 de octubre, aclaración posterior: al terminar el test se muestra siempre un resultado demostrativo positivo o negativo. Se mantiene el formulario sin controles A/B; se corrige la interpretación anterior de que retirar los controles implicaba retirar también el resultado.
- 19 de octubre, ampliación posterior: comparación orientativa por criterios publicados de laboratorio. Se retira la paridad como mecanismo activo; no se implementa ML ni se inventan probabilidades.
- 7 de noviembre: el usuario informa un requisito de cuatro modelos para el avance y siete para el final. Selección inicial: regresión logística, árbol de decisión, SVM y Random Forest. Se documentan datos disponibles y candidatos; el término oído como «baying» sigue por confirmar. No se realiza entrenamiento ni se cambia el flujo de la aplicación.
- 7 de noviembre, autorización posterior: se entrenan esos cuatro modelos con la cohorte de Londres y se integran al guardado/edición. Se incorporan entradas específicas del primer control y una página de evaluación. Bagging se documenta como técnica incorporada por Random Forest. Se conservan las ocho fichas y todos los originales; no se ejecutan los notebooks de terceros.
- 8 de noviembre: el usuario solicita reentrenamiento completo con todas las fuentes pertinentes. Se entrenan los mismos cuatro algoritmos por separado en Londres, India y PhysioNet, sin mezclar etiquetas ni convertir tablas agregadas en pacientes. Se amplían las entradas web a seis y se incorpora búsqueda de parámetros con validación anidada. El PDF y notebooks se consultan sin ejecutar código de terceros. Detalles y resultados en PLAN_MODELOS_IA.md y modelos_ia/INFORME.md.

## Incidencia de inicio del 19 de octubre de 2026

El 8 de noviembre, tras revisar el reentrenamiento, el usuario pidió solucionar el atajo hallado en el segundo Excel. Se autorizó corregir ese experimento: siete variables completas, sin imputación ni indicadores de ausencia, retirada de las métricas anteriores de la comparación vigente y nueva evaluación OOF solo en desarrollo. La reserva ya consultada permanece apartada; los modelos web de Londres y las fichas se conservan. No se considera reparada por ello toda la procedencia/calidad de la fuente.

El usuario recibió «You don't have permission to access that port». Se comprobó que 127.0.0.1:8000 estaba ocupado por un proceso Python con Uvicorn, módulo `app.main:app`, que respondía HTTP 404 en `/`. No se detuvo ese servicio. Se añadió selección automática de puerto al iniciador y apertura del navegador tras comprobar disponibilidad. Materna arrancó mediante el mismo `iniciar.bat` en 8080 y sus rutas principales y CSS respondieron HTTP 200.
