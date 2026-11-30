# Materna

**Edición pública para GitHub Pages.** La carpeta [`github-pages/`](github-pages/) contiene el sitio estático. El formulario calcula la comparación de laboratorio y los cuatro modelos de Londres con datos ficticios, permite editar e imprimir la ficha actual y descarta los datos al recargar o cerrar. La versión de Pages funciona sin cuentas, SQLite ni servidor Python. [Abrir Materna](https://cubikxdd.github.io/paginaMaterna/).

## Código y evidencias

- Sistema web original en Django, incluidos el formulario, las plantillas, SQLite local y las pruebas. [Código web](gestantes/), [configuración](materna/), [plantillas](templates/).
- Regresión logística, árbol de decisión, SVM y Random Forest. El bosque activo usa 200 árboles con `bootstrap=True` y promedia sus salidas. [Entrenamiento multifuente](aprendizaje/reentrenar.py), [modelos y métricas](modelos_ia/), [fuentes de datos](datos/README.md).
- Prueba reproducible con el artefacto de Londres y capturas de la ficha y suite web. [Evidencias de pruebas](evidencias/README.md), [cuaderno en Colab](https://colab.research.google.com/github/CubikXDD/paginaMaterna/blob/main/evidencias/verificar_bagging.ipynb).

## Edición local con Django

Aplicación web local para registrar gestantes, consultar y editar fichas con Django, Bootstrap y SQLite. La versión 1.8 permite crear cuentas propias del equipo y gestionar nombre/contraseña. El registro se concentra en los datos usados por las predicciones y el laboratorio, conservando los valores anteriores como historial. Los cuatro modelos de Londres siguen integrados a las fichas; India corregida y PhysioNet son experimentos separados. Procedimiento y límites: [docs/PLAN_MODELOS_IA.md](docs/PLAN_MODELOS_IA.md). Cambios de acceso y campos: [docs/ACCESO_Y_CAMPOS.md](docs/ACCESO_Y_CAMPOS.md).

Desde una copia de GitHub en Windows, usa Python 3.12 de 64 bits y ejecuta `configurar.bat` e `iniciar.bat`. La configuración descarga las dependencias de `requirements.txt` y crea una base local vacía. Para comprobar bagging con los modelos incluidos, usa `.\.venv\Scripts\python.exe -m scripts.verificar_bagging`.

**Para instalar el ZIP en otra PC, comienza por [LEEME_PRIMERO.md](LEEME_PRIMERO.md).** Incluye los pasos de instalación, apertura y datos ficticios para comprobar ambos resultados.

## Abrir en esta PC

Haz doble clic en **`iniciar.bat`**. El iniciador abre el navegador cuando la página está lista y muestra su dirección en la terminal. Intenta usar el puerto 8000; si está ocupado o bloqueado, utiliza otro disponible, por ejemplo **http://127.0.0.1:8080/**. Conserva la terminal abierta. Para detenerlo, presiona `Ctrl+C`.

Si ya estaba abierta una versión anterior, detén su terminal y vuelve a ejecutar `iniciar.bat` para cargar los cambios de Python. Recarga el navegador con `Ctrl+F5`.

El iniciador aplica también las migraciones pendientes antes de arrancar. Si es una instalación nueva, ejecuta primero **`configurar.bat`**. Este prepara el entorno y aplica las migraciones sin crear fichas de ejemplo. No hace falta activar manualmente el entorno ni cambiar la política de PowerShell.

## Recorrido

Primero inicia sesión o pulsa **Crear cuenta** para elegir tu usuario, nombre y contraseña. Al crearla entras directamente al espacio compartido del equipo. En **Mi cuenta**, arriba a la derecha, puedes actualizar el nombre y cambiar la contraseña confirmando la actual.

También se conservan estas cuentas locales de prueba, disponibles en el desplegable Cuentas de prueba:

| Usuario | Contraseña de prueba |
| --- | --- |
| investigador | Materna2026! |
| revisor | Materna2026! |

Las cuentas de prueba y las nuevas cuentas acceden a las mismas herramientas y fichas, sin privilegios de administrador. El botón «Cerrar sesión» está en la barra superior. Las fichas y los modelos requieren una sesión iniciada. Las cuentas nuevas quedan guardadas en la base local de esta PC.

El comando `manage.py crear_cuentas_prueba` es idempotente: no restablece contraseñas ni reactiva cuentas existentes. Estas credenciales compartidas corresponden a la prueba local; no se habilita un despliegue público.

1. Pulsa «Registrar gestante».
2. Completa datos generales, antecedentes/primer control y los datos disponibles de la prueba de glucosa.
3. Pulsa «Guardar y ver resultado».
4. Consulta la comparación orientativa y la explicación de los criterios evaluados.
5. Abre Registros para buscar, editar o imprimir fichas.

No se elige un resultado ni se utiliza el número de ficha para asignarlo. La comparación de laboratorio utiliza criterios documentados OMS/INMP. La sección de IA presenta una tabla con la clase, el puntaje interno y el corte de cada modelo. Puedes desplegar las entradas compartidas y las huellas de los cuatro archivos que se usaron al guardar. Las fichas anteriores conservan las clases y muestran el puntaje solo si se guardó. Ambas salidas llevan «Resultado demostrativo» y el diagnóstico médico se registra por separado.

Para consultar los cuatro modelos, completa número de embarazos, diabetes previa «No» y la sección «Primer control · Modelos de IA»: edad al inicio del embarazo, IMC del primer control, partos previos, cesáreas previas y semanas del primer control. Se puede guardar sin ellos; la ficha explicará qué falta. No se deducen de otras mediciones ni se completan fichas antiguas. El menú «Modelos de IA» presenta las métricas de las tres cohortes, matrices, procedencia y límites. No hay validación clínica de Materna.

Para una comparación negativa de TTGO de 75 g deben estar sus tres valores, las condiciones confirmadas, la semana de la prueba entre 24 y 28 y el antecedente de diabetes previa informado como no. Una glucosa en ayunas baja aislada no se presenta como negativo. Los campos clínicos siguen siendo opcionales para guardar: si faltan datos, la ficha explica que son insuficientes.

Las fichas antiguas conservan sus ejemplos por número como «Resultado demostrativo anterior». Al editar se recalculan las evaluaciones con las entradas actualizadas. El diagnóstico clínico conocido se guarda en «Diagnóstico médico conocido», opcional y separado. Etnia, mediciones generales y datos del parto se retiraron de la captura porque no se utilizan en las predicciones actuales de las fichas. Los valores previos se conservan en «Información conservada de versiones anteriores» y no se reescriben al editar.

## Tecnologías

- Python 3.12.7, comprobado en esta PC.
- La instalación sin Internet con IA requiere Python 3.12 de 64 bits y Windows x64; incluye wheels específicos para esa combinación.
- Django 5.2.18 y dependencias fijadas en `requirements.txt`.
- SQLite incluido en Python, sin instalación separada.
- Bootstrap 5.3.8 local, con licencia MIT.
- HTML, CSS y JavaScript sin Node.js ni servicios externos.
- scikit-learn 1.9.1, NumPy, SciPy y joblib para los modelos; openpyxl para leer fuentes de entrenamiento.

## Documentación

| Archivo | Contenido |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Instrucciones para continuar el trabajo. |
| [LEEME_PRIMERO.md](LEEME_PRIMERO.md) | Guía breve para instalar y abrir el paquete en otra PC. |
| [docs/CONTEXTO.md](docs/CONTEXTO.md) | Alcance y decisiones vigentes. |
| [docs/RETOMAR_TRABAJO.md](docs/RETOMAR_TRABAJO.md) | Guía para retomar el desarrollo o entregar a compañeros. |
| [docs/INSTALACION.md](docs/INSTALACION.md) | Configuración y problemas habituales. |
| [docs/TRASLADAR_A_OTRA_PC.md](docs/TRASLADAR_A_OTRA_PC.md) | Copia del proyecto con o sin registros. |
| [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md) | Código, datos y validaciones. |
| [docs/CRITERIOS_Y_FUENTES.md](docs/CRITERIOS_Y_FUENTES.md) | Referencias, límites, reglas y datos ficticios para comprobarlas. |
| [docs/PLAN_MODELOS_IA.md](docs/PLAN_MODELOS_IA.md) | Cuatro modelos entrenados, revisión de fuentes e integración. |
| [modelos_ia/INFORME.md](modelos_ia/INFORME.md) | Métricas reales, parámetros, limitaciones y reproducción. |
| [docs/ESTADO.md](docs/ESTADO.md) | Cambios y verificaciones. |
| [docs/VERIFICACION_EQUIPO.md](docs/VERIFICACION_EQUIPO.md) | Revisión inicial de esta computadora. |

## Comandos en PowerShell

Desde la carpeta del proyecto:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe scripts\iniciar.py
```

## Crear un ZIP

Ejecuta `preparar_traslado.bat`. Incluye código, migraciones, guías, Bootstrap y paquetes para instalar sin Internet. Excluye el entorno virtual, secretos, fuentes originales y registros. En la PC de destino se crea una base vacía.

Para llevar también los registros existentes:

```powershell
.\.venv\Scripts\python.exe scripts\empaquetar.py --con-registros
```

La configuración local funciona en localhost. La actualización de la demo alojada para el equipo usa un paquete separado y un perfil para datos ficticios. Consulta [docs/PYTHONANYWHERE.md](docs/PYTHONANYWHERE.md).

## Entrenamiento académico

Los modelos entregados funcionan sin reentrenar. Para reproducir el experimento local:

```powershell
.\.venv\Scripts\python.exe -m aprendizaje.reentrenar
.\.venv\Scripts\python.exe -m aprendizaje.auditar_calidad
```

También existe `entrenar_modelos.bat`, que ejecuta ambos pasos con el perfil corregido de India. Lee las tres cohortes de `datos/dataset y cosas utiles/` sin modificarlas ni importar filas a SQLite. Para aplicar únicamente la corrección a una copia v1.7: `python -m aprendizaje.corregir_india`, seguido de `python -m aprendizaje.auditar_calidad`, usando el Python del entorno. La auditoría conserva el hallazgo histórico y explica el control vigente; no cambia modelos. Las fuentes originales no se incluyen en el ZIP. El empaquetador lleva cuatro modelos activos, manifiesto, resumen y métricas agregadas. Los doce artefactos vigentes están en `experimentos_ia/`, con los cuatro corregidos en la subcarpeta indicada por `ubicacion_artefactos` de India; los anteriores quedan archivados. Reentrenar no recalcula fichas existentes.
