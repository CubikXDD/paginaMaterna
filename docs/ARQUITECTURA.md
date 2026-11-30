# Arquitectura y datos

## Edición estática de GitHub Pages

`github-pages/index.html` reúne Inicio, Evaluar caso y Modelos de IA. Los enlaces y recursos relativos funcionan desde el subdirectorio del repositorio. La evaluación y la ficha actual viven en el navegador. El formulario descarta sus valores al recargar, cerrar o comenzar otro caso. La política de contenido bloquea el envío del formulario y las conexiones de JavaScript.

`github-pages/assets/evaluacion.js` aplica la versión `oms2013-inmp2023-v1`. `modelos.js` calcula los puntajes y clases de Londres para las seis entradas completas. `datos-modelos.js` contiene los parámetros de inferencia y las métricas agregadas. Si cambian los modelos activos, regenera este último archivo desde el entorno local con `.\.venv\Scripts\python.exe -m scripts.exportar_pages` y compara las clases y puntajes con la edición de Django usando datos ficticios. El exportador lee los artefactos existentes y las métricas. GitHub Pages sirve la salida estática directamente.

`CubikXDD/paginaMaterna` contiene ambas ediciones y las evidencias. El flujo `.github/workflows/pages.yml` entrega a Pages solo el contenido de `github-pages/`. La base SQLite, las cuentas y los archivos originales pertenecen al entorno local.

## Organización de la edición local con Django

```text
manage.py                   Entrada a los comandos Django
materna/                    Configuración y rutas generales
gestantes/models.py         Registro persistente
gestantes/forms.py          Campos y validaciones del formulario
gestantes/views.py          Inicio, registro, ficha y listado
gestantes/evaluacion.py     Comparación educativa versionada de laboratorio
gestantes/ia.py             Inferencia de cuatro modelos y clasificaciones guardadas
aprendizaje/                Contrato, lectura de fuente y entrenamiento reproducible
modelos_ia/                 Manifiesto, informe y cuatro artefactos activos
gestantes/migrations/       Estructura versionada de SQLite
gestantes/tests.py          Pruebas del flujo y validación
templates/                  Pantallas HTML renderizadas por Django
static/vendor/bootstrap/    Bootstrap 5.3.8 y licencia
static/css/app.css          Diseño y adaptación de tamaños
static/js/app.js            Edad calculada e impresión
scripts/iniciar.py          Puerto disponible, migraciones y apertura del navegador
scripts/python_compatible.bat Selección de Python ejecutable en Windows
scripts/                    Configuración, comprobación y ZIP
wheelhouse/                 Dependencias Python para instalar sin Internet
docs/                       Contexto, instrucciones y verificaciones
db.sqlite3                  Base local creada por migraciones
.django-secret              Secreto generado localmente, no portable
.venv/                      Entorno exclusivo de cada computadora
```

## Rutas

| Ruta | Función |
| --- | --- |
| `/acceso/` | Login público con AuthenticationForm y sesión de Django. |
| `/crear-cuenta/` | Alta pública local de cuentas del equipo, sin privilegios, con UserCreationForm. |
| `/cuenta/` | Nombre de la cuenta autenticada, sin edición de otros usuarios. |
| `/cuenta/contrasena/` | Cambio de contraseña con PasswordChangeForm y contraseña actual. |
| `/salir/` | Logout mediante POST con CSRF. |
| `/` | Inicio y recuentos de fichas y comparaciones por criterios guardadas. |
| `/registro/` | Nueva ficha con datos y contexto de la prueba de glucosa. |
| `/registros/` | Consulta y búsqueda por código de paciente. |
| `/registros/<id>/` | Comparación de laboratorio y tabla de los cuatro modelos con salidas guardadas. Distingue resultados históricos. |
| `/registros/<id>/editar/` | Modificación del mismo registro mediante POST con CSRF. |
| `/modelos/` | Evaluación agregada, matrices de confusión, fuentes y límites de IA. |
| `/admin/` | Panel opcional de Django, sin cuenta predeterminada. |

## Datos

Una tabla de aplicación, `gestantes_registrogestante`, conserva una ficha de embarazo. Se elige una estructura sencilla para este alcance, sin expediente de múltiples embarazos por persona.

La tabla conserva los conceptos originales para no perder datos. Desde v1.8 el ModelForm usa una lista explícita de entradas: datos generales, seis entradas del perfil Londres, contexto/glucosas de laboratorio y diagnóstico médico opcional. Etnia, presiones, grasa visceral, IMC pregestacional, hemoglobina/HbA1c y parto/peso neonatal quedan fuera de la captura/POST y se presentan solo como historial de lectura si existían. No se eliminan columnas ni se modifica el entrenamiento. Detalles: `ACCESO_Y_CAMPOS.md`.

El número de paciente se deriva del identificador autoincremental (`MAT-0001`). Las edades gestacionales se almacenan en dos enteros: semanas y días. La edad materna se conserva respecto de la fecha original de la ficha.

`resultado_simulado` y `referencia_demo` se conservan como historial de ejemplos antiguos. Ya no se asignan al crear fichas. La migración 0004 agrega tipo y contexto de la prueba, glucosas a una/dos horas y campos de evaluación; no reinterpreta los resultados antiguos ni modifica otros datos.

`evaluacion_estado` guarda positivo, negativo, revisión o información insuficiente. `evaluacion_detalle` es JSON con título, explicación, hallazgos, faltantes, versión de reglas y fuentes. `evaluado_en` registra la fecha de cálculo. El formulario excluye los resultados y metadatos; solo recibe datos de entrada. La instalación no precarga fichas.

## Validaciones

- Fecha de nacimiento obligatoria y no posterior a la fecha de registro.
- Semanas actuales obligatorias, rango de captura 1–45; días entre 0 y 6.
- Mediciones opcionales, positivas y con precisión decimal.
- Número de embarazos mayor que cero; partos previos menores que embarazos y cesáreas previas no mayores que partos previos.
- Datos retirados ignorados por POST y conservados al editar; no se aplican validaciones nuevas a valores históricos desconocidos.
- La semana de la prueba no puede ser posterior a la gestación actual.
- Las glucosas a una/dos horas requieren seleccionar TTGO de 75 g; no se mezclan con glucosa aislada ni pruebas de otra carga.

El límite de semanas es un rango de captura para la demo; no significa elegibilidad para el estudio. Ninguna validación establece diagnóstico.

## Datos desconocidos

Los números y booleanos desconocidos se almacenan como `NULL`. Los textos opcionales pueden quedar vacíos. La ficha muestra «No registrado». El diagnóstico registrado dispone de tres estados: desconocido, sí y no.

## Persistencia y evaluación

POST → validación → guardado y evaluación educativa en una transacción de SQLite → ficha. `evaluar_registro()` es una función sin escritura que compara laboratorio y contexto con la versión documentada OMS/INMP. `actualizar_evaluacion()` persiste su estado, detalle y fecha. Si falla, se revierte también el guardado de la ficha.

La comparación no usa identificadores, estadísticas de pacientes, mediciones sin criterio validado, diagnóstico confirmado ni datos del parto. No estima probabilidades. El negativo exige una TTGO completa con contexto admitido; los faltantes y los valores de revisión tienen salidas diferentes. Reglas, umbrales y fuentes: `CRITERIOS_Y_FUENTES.md`.

La edición actualiza la comparación, conservando el ejemplo histórico y el diagnóstico clínico. Recargar no recalcula ni modifica datos. La ficha identifica el resultado como demostrativo, orientativo y sin validación clínica de la aplicación. Los ejemplos por paridad de versiones anteriores se muestran como históricos, nunca como la evaluación actual.

La precarga por `?caso=...` ya no existe; esos parámetros no modifican datos del formulario. No hay sección, ruta ni comandos de preparación de presentaciones. Se retiraron `cargar_demo`, `demo.py` y el módulo de asignación por paridad `resultados.py`.

La versión 1.5 incorpora entrenamiento por comando local (`python -m aprendizaje.entrenar`) e inferencia de cuatro modelos al guardar/editar. No hay entrenamiento ni carga de modelos por HTTP. La migración 0005 agrega edad al inicio del embarazo, IMC del primer control, partos previos, `ia_detalle` e `ia_evaluada_en`, sin completar valores ni clasificar registros antiguos.

`ia_detalle` guarda estado, entradas utilizadas, cuatro clases, sus puntajes internos, versión, fecha de entrenamiento y huella de cada modelo. La ficha consulta ese resultado guardado y admite resultados anteriores sin el campo `puntaje`. Faltantes, diabetes previa, datos fuera de entrenamiento y artefactos no disponibles tienen salidas explicadas. La transacción incluye ficha, criterios e IA. Consultar no escribe ni carga modelos.

Desde la versión 1.7, los cuatro modelos activos usan el contrato v2 de seis entradas: las cuatro anteriores, cesáreas previas y semanas del primer control. La migración 0006 añade ambos campos nulos, sin recalcular. Se conserva lectura de artefactos v1 para compatibilidad; los snapshots históricos mantienen su versión. El manifiesto comprueba orden, bibliotecas, ruta, SHA-256 y dimensión. Solo se cargan joblib del entrenamiento local de confianza. El reemplazo atómico del manifiesto publica un conjunto coherente.

`python -m aprendizaje.reentrenar` lee las tres cohortes sin modificar originales ni acceder a SQLite. `fuentes.py` valida datos y documenta inclusiones/exclusiones; `reentrenar.py` congela protocolo y grillas antes de ajustar. Búsqueda por AP y validación anidada 3×3 por grupos; imputación y escalado dentro del pipeline. Se conserva la reserva histórica de Londres, se aparta una reserva nueva en India y se usa OOF anidado en PhysioNet. No se usan diagnósticos, glucosas/TTGO, ID ni datos del parto como predictores. La web lee métricas agregadas de `modelos_ia/experimentos.json`; solo los cuatro modelos de Londres clasifican fichas. Los otros ocho joblib y checkpoints quedan en `experimentos_ia/`, excluido del ZIP. Contrato y límites: `PLAN_MODELOS_IA.md`; resultados: `../modelos_ia/INFORME.md`. El módulo `aprendizaje.entrenar` conserva el experimento histórico v1.

## Límites de esta configuración

La revisión 1.7.1 elimina el atajo de ausencias del segundo Excel: `fuentes.india_corregida()` conserva las siete entradas completas y reagrupa perfiles por ellas. Reconstruye la reserva v2 y la aparta sin reevaluar. `transformaciones.ExigirEntradasCompletas` impide NaN/inf y dimensiones incorrectas; India no usa imputador ni indicadores. `corregir_india.py` reentrena solo cuatro artefactos experimentales, publica métricas OOF de desarrollo y archiva el antecedente. No modifica el manifiesto/joblib de Londres ni SQLite. `auditar_calidad.py` distingue el hallazgo histórico de la mitigación vigente. La ubicación de los cuatro artefactos corregidos queda en el resumen, campo `ubicacion_artefactos` de India.

Servidor de desarrollo enlazado a `127.0.0.1`. LoginRequiredMiddleware protege por defecto las pantallas de la aplicación. LoginView valida credenciales y destinos locales; LogoutView cierra mediante POST. Django mantiene sesión, guarda contraseñas como hashes y valida CSRF. `crear_cuentas_prueba` crea investigador y revisor sin privilegios administrativos; configurar e iniciar lo invocan sin restablecer usuarios existentes. Las cuentas compartidas son para la prueba local; no habilitan uso público ni cuentas de pacientes. Cada equipo genera su secreto local.

## Dependencias

`requirements.txt` fija las versiones verificadas y `wheelhouse/` conserva sus archivos instalables. Bootstrap utiliza su licencia MIT incluida. Fuentes de las tecnologías:

- https://docs.djangoproject.com/en/5.2/
- https://getbootstrap.com/docs/5.3/

## Inicio tolerante a puertos ocupados

`iniciar.bat` invoca `scripts/iniciar.py`. El ayudante aplica migraciones y busca un puerto local disponible sin detener servicios ajenos. Ejecuta Django con el puerto elegido y espera HTTP 200 con la identificación de Materna antes de abrir el navegador. Al recibir Ctrl+C detiene únicamente el proceso de Django que creó.
