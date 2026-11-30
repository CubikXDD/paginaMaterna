# Materna 1.8: instalar y abrir en otra PC

Incluye la web, login, cuatro modelos de IA ya entrenados, comparación educativa de laboratorio y dependencias locales. El ZIP normal comienza sin fichas ni usuarios anteriores. El configurador crea dos cuentas nuevas de prueba. No necesitas Jupyter, Google Colab ni reentrenar para usarlo.

La descarga de GitHub y el ZIP de evidencias incluyen `requirements.txt`. En esas copias, `configurar.bat` descarga los paquetes por Internet. La instalación sin Internet descrita abajo requiere el paquete local con `wheelhouse/`.

## 1. Requisitos de esta entrega

Windows x64 y **Python 3.12 de 64 bits**, con pip y venv. Las bibliotecas científicas incluidas son específicas de esa combinación. Si ya tienes otra versión, instala 3.12 en paralelo; no hace falta desinstalarla.

El [instalador oficial de Python 3.12.10](https://www.python.org/downloads/release/python-31210/) ofrece «Windows installer (64-bit)». Conserva pip y marca «Add python.exe to PATH» si utilizas el instalador tradicional. La entrega se verificó con Python 3.12.7; no se afirma que 3.12.10 sea la última actualización de seguridad.

SQLite viene con Python. No necesitas MySQL, XAMPP, Node.js ni instalar Django por separado. Prepara el instalador de Python antes de ir a una PC sin Internet.

Reserva aproximadamente 1 GB para extraer y configurar con margen. El ZIP con IA es más grande que los de octubre porque lleva NumPy, SciPy y scikit-learn.

## 2. Instalar, una sola vez

1. Extrae TODO el ZIP con «Extraer todo».
2. Deja la carpeta Materna donde quieras usarla, por ejemplo en Documentos. Los archivos de inicio resuelven las rutas desde esa carpeta, incluso si su nombre o el de una carpeta superior contiene espacios.
3. Opcionalmente abre verificar_equipo.bat.
4. Abre configurar.bat y espera a que termine. Busca un Python compatible, crea un entorno en esa carpeta, instala desde wheelhouse sin Internet y comprueba las dependencias, Django y los cuatro modelos. También prepara la base de datos local.
5. Si actualizas una copia anterior, respalda primero db.sqlite3 y ejecuta configurar.bat. No reemplaces una base que quieras conservar.

No ejecutes archivos dentro del ZIP ni copies el entorno .venv desde otra PC.

## 3. Abrir cada vez

Abre **iniciar.bat**. Elige un puerto libre y abre automáticamente el navegador. Usa la dirección que muestra su terminal; no tiene por qué ser 8000. Conserva la terminal abierta; Ctrl+C detiene ese servidor.

Los registros permanecen en db.sqlite3. Al cambiar de PC no se sincronizan automáticamente.

### Entrar o crear una cuenta del equipo

En la pantalla de acceso puedes pulsar **Crear cuenta**, elegir usuario/nombre/contraseña y entrar directamente. Desde **Mi cuenta**, arriba a la derecha, se cambia el nombre o la contraseña confirmando la actual. Las cuentas del equipo comparten las fichas de esta PC. También siguen disponibles las dos cuentas de prueba del desplegable:

| Usuario | Contraseña |
| --- | --- |
| investigador | Materna2026! |
| revisor | Materna2026! |

Puedes desplegar Cuentas de prueba y pulsar Investigador o Revisor para completar los datos y luego Entrar. Todas las cuentas del equipo tienen acceso a las mismas pantallas; no son administradores ni cuentas de pacientes. Para salir, pulsa Cerrar sesión. Reiniciar el programa no cambia contraseñas existentes.

## 4. Comprobar los cuatro modelos con datos ficticios

En Registrar gestante, usa fecha de nacimiento 15/06/2000, gestación actual 26 semanas y 0 días, diabetes previa No y número de embarazos 2. En «Primer control · Modelos de IA», para una comprobación durante noviembre de 2026, ingresa edad al inicio 26, IMC del primer control 24, partos previos 0, cesáreas previas 0 y semanas del primer control 10. En años posteriores ajusta nacimiento y edad para que sean coherentes.

Pulsa Guardar y ver resultado. La tabla «Clasificación experimental» muestra la clase de cada algoritmo, su puntaje interno frente al corte y cómo se calculó. Puedes desplegar las entradas y huellas de los modelos usados. Para ver un caso donde discrepan, consulta [el ejemplo ficticio](docs/COMPROBAR_PREDICCION.md). El menú Modelos de IA muestra métricas de evaluación, matrices de confusión y límites.

Si faltan entradas, hay diabetes previa o valores fuera del rango aprendido, se explica sin generar una clase negativa. El IMC del primer control no se supone igual al pregestacional; la edad inicial tampoco se deduce de la actual.

Todo aparece como **Resultado demostrativo**, sin validación clínica ni probabilidades personales. El menú presenta también los experimentos separados con las otras dos cohortes; los cuatro modelos de las fichas son los de Londres con seis entradas.

## 5. Comprobar la comparación de laboratorio

Para ejemplos inventados, usa tipo «Tolerancia oral a la glucosa de 75 g», semana de prueba 26 y condiciones Confirmadas. Solo confirmar esas condiciones si son ficticias o están respaldadas por el informe real.

| Ejemplo ficticio | Ayunas | Una hora | Dos horas | Comparación de laboratorio |
| --- | ---: | ---: | ---: | --- |
| Prueba completa bajo umbrales | 85 | 140 | 120 | Negativo en la prueba ingresada |
| Un criterio alcanzado | 95 | 140 | 120 | Positivo en criterios |

Valores en mg/dL. Los cuatro modelos de IA no utilizan estas glucosas y sus salidas pueden diferir. El diagnóstico clínico conocido se registra por separado en Diagnóstico médico conocido. Etnia, mediciones generales y datos del parto se retiraron del formulario; sus valores anteriores se conservan como historial de lectura.

## 6. Problemas habituales

| Situación | Qué hacer |
| --- | --- |
| Python no compatible | Instala Python 3.12 de 64 bits y vuelve a abrir configurar.bat. |
| Falta Django o scikit-learn | Ejecuta configurar.bat y conserva completa la carpeta wheelhouse. |
| Modelos no disponibles | Conserva modelos_ia completo, incluido manifiesto, informe y subcarpeta de artefactos; ejecuta configurar.bat. |
| El puerto 8000 no muestra Materna | Usa la dirección que imprime iniciar.bat. |
| Aparece una versión anterior | Reinicia la terminal de Materna y recarga con Ctrl+F5. |
| Se movió la carpeta después de configurar | Extrae una copia nueva en el destino definitivo y configura su entorno. Consulta antes la guía de traslado para conservar fichas. |

## 7. Retomar o compartir

- README.md: abrir, verificar y entrenar.
- docs/RETOMAR_TRABAJO.md: estado, archivos y siguientes pasos.
- docs/PLAN_MODELOS_IA.md: datos utilizados, metodología e integración.
- modelos_ia/INFORME.md: métricas reales y parámetros.
- docs/TRASLADAR_A_OTRA_PC.md: traslado con o sin fichas.

Los originales de datos no van en el ZIP. Para reproducir el entrenamiento se necesitan por separado; para usar los modelos entregados no hacen falta.
