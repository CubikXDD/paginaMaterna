# Estado del proyecto

## Código de entrega y evidencias de bagging, 30 de noviembre de 2026

La entrega reúne las ediciones de Django y Pages, el código de entrenamiento multifuente, los modelos de Londres y las métricas agregadas. `scripts.verificar_bagging` identifica los 200 árboles del Random Forest activo, comprueba sus muestras con reemplazo y compara sus salidas agregadas con el resultado de la ficha en dos perfiles ficticios. Las capturas y el cuaderno se encuentran en [evidencias](../evidencias/README.md). El inventario de [fuentes](../datos/README.md) indica los archivos originales y sus huellas.

Pasaron `manage.py check` y las 86 pruebas de Django en una copia limpia de la entrega. En Chrome se verificaron el formulario estático, la edición, la impresión, el descarte de la ficha al recargar y los informes de los tres experimentos.

## Edición de GitHub Pages, 30 de noviembre de 2026

La edición estática está publicada desde la raíz de `main` en `CubikXDD/paginaMaterna`. Se comprobó HTTP 200 y coincidencia de las huellas del HTML y sus siete recursos con el sitio probado. [Materna en GitHub Pages](https://cubikxdd.github.io/paginaMaterna/).

En Chrome pasaron el formulario con datos ficticios, la edición, la impresión, el descarte al recargar, los informes de las tres cohortes, la vista móvil y la apertura directa del HTML. La comparación con Django coincidió en 1.350 estados de laboratorio y 9.616 clases correspondientes a 2.404 perfiles sintéticos de IA. También pasaron `manage.py check` y las 86 pruebas de Django.

## Paquete para actualizar PythonAnywhere, 10 de noviembre de 2026

Se preparó el perfil `materna.settings_web` para la demo existente del equipo. Requiere dominio exacto, una clave privada y la ruta de SQLite. Usa cookies seguras y el HTTPS del proveedor. Conserva cuentas individuales y desactiva el alta y la clave compartida del entorno local. `scripts/empaquetar.py --para-web` exporta los cuatro modelos activos y el código, sin base ni wheels de Windows. Guía de actualización y respaldo en `PYTHONANYWHERE.md`.

Pasaron 86 pruebas. Una copia extraída se probó localmente migrando una SQLite sintética de v1.4. Conservó la ficha y la cuenta antiguas, recopiló los estilos y guardó un caso ficticio con cuatro puntajes. Falta comprobar la instalación y aplicar el corte en el sitio existente.

## Tabla de predicciones en la ficha, 9 de noviembre de 2026

La ficha compara clase, puntaje frente a cero y método de cálculo de los cuatro modelos de Londres. Muestra cuántos devolvieron cada etiqueta y permite desplegar las entradas y las huellas de los artefactos. Las métricas agregadas siguen en Modelos de IA. Los puntajes nuevos se guardan dentro de `ia_detalle`, sin migración. Las fichas históricas muestran las clases que ya tenían.

Verificación con 85 pruebas sintéticas, `manage.py check` y `makemigrations --check --dry-run`. Un POST con CSRF sobre SQLite en memoria comprobó con los cuatro artefactos activos un ejemplo ficticio con dos clases de cada tipo. La consulta posterior recuperó el resultado sin cargar modelos. Datos para reproducirlo en `COMPROBAR_PREDICCION.md`.

## Versión 1.8: cuentas propias y ficha simplificada, 8 de noviembre de 2026

El usuario autorizó completar el acceso, retirar etnia y resolver campos sin uso en las predicciones actuales. Se incorporan Crear cuenta (usuario/nombre/contraseña/confirmación), alta con sesión iniciada, Mi cuenta para el nombre y cambio de contraseña confirmando la actual. Formularios/hash/validadores de Django; cuentas normales, sin aceptar privilegios por POST. El nombre se actualiza solo sobre la cuenta autenticada. Se conservan investigador/revisor y el acceso compartido a las fichas. No hay cuentas de pacientes, correo externo ni despliegue público. Login y alta son públicos; resto protegido, logout POST con CSRF.

La ficha ahora solicita datos generales, antecedentes/primer control para los seis predictores activos, y contexto/glucosas para laboratorio. Diagnóstico médico conocido permanece opcional y separado. Etnia, presiones, grasa visceral, IMC pregestacional, hemoglobina/HbA1c y datos del parto se retiran de la captura y de los campos aceptados por POST. Las columnas y valores anteriores se preservan y se muestran solo como historial de lectura cuando existen. Sin migración ni reentrenamiento.

Verificación: **83 pruebas sintéticas correctas**, check sin problemas y sin cambios de migraciones. Incluyen alta/hash/sesión, duplicados sin distinguir mayúsculas, contraseñas débiles/confirmación, CSRF, privilegios, edición solo del usuario actual, cambio de clave/sesión y conservación de campos excluidos incluso ante POST manipulado. Se actualizan pruebas anteriores que suponían captura de mediciones/parto. No se usan cohortes originales en tests.

Se verificaron visualmente en el navegador acceso/alta, login existente, Mi cuenta, pantalla de cambio de contraseña y formulario nuevo. No se cambiaron claves ni crearon cuentas/fichas desde el navegador. Se detectó caché de estilos y se añadió versión `?v=1.8`; se reinició el iniciador para cargar las plantillas bajo `--noreload`. Captura del formulario actualizado en `.qa/registro_simplificado_v18.jpg`.

Comparación exacta de las diez fichas previas: todos los campos/snapshots intactos. Las dos cuentas previas conservan nombres, hashes y permisos; solo puede actualizarse el último acceso al comprobar login. El manifiesto de modelos mantiene la huella original. Respaldo en `.qa/antes_cuentas_formulario/`. La página queda activa en 127.0.0.1:8000 para el usuario; ningún entrenamiento está ejecutándose. Rutas y continuidad: `ACCESO_Y_CAMPOS.md`.

Se extrajo y verificó el ZIP en `.qa/paquete_v18/Materna`, con base nueva y el intérprete del entorno ya verificado; no se instaló otro entorno ni se descargaron paquetes. Se aplicaron migraciones y crearon dos cuentas iniciales. Con CSRF real activado en el cliente Django, una cuenta ficticia pudo darse de alta, iniciar sesión, guardar una ficha ficticia con cuatro predicciones reales y laboratorio negativo, consultar sin recalcular, editar nombre, cambiar clave, cerrar sesión y entrar con la nueva. Los POST a campos retirados se ignoraron. Todo el QA se revirtió: base de la copia sin fichas y solo dos cuentas iniciales. Sin servidores adicionales. El ZIP excluye originales, base, secretos, entorno, QA y experimentos, e incluye cuatro joblib activos y los nuevos formularios de acceso. Se regenera con esta nota; el código/plantillas/artefactos son los de la copia verificada.

## Página iniciada para uso guiado, 8 de noviembre de 2026

A petición del usuario se ejecutó `scripts/iniciar.py`, con el Python del entorno y apertura del navegador predeterminado. No había migraciones pendientes; se conservaron las dos cuentas existentes. Materna quedó lista en `http://127.0.0.1:8000/`; GET con redirección al acceso devolvió HTTP 200. Se deja activa para el usuario, sin entrenamientos ni servidores adicionales de QA.

Se comprobaron sin guardar dos formularios ficticios con contexto de TTGO de 75 g: el primero produjo laboratorio negativo y cuatro clases IA 0; el segundo laboratorio positivo y cuatro clases IA 1. Se verificaron las credenciales de investigador sin cambiarlas. No se crearon fichas. Tabla y pasos en `GUIA_PRUEBA_WEB.md`. El usuario puede pedir detener la página cuando termine; esta petición de inicio sustituye para esta sesión la instrucción anterior de mantener los procesos cerrados.

## Comprobación de inferencia desde el formulario, 8 de noviembre de 2026

Ante la pregunta de cómo confirmar la predicción web, se verificó el código y el flujo de guardado existente sin alterar modelos ni integración. Dos POST con datos ficticios, sesión y CSRF ejecutaron cada uno cuatro llamadas reales a `Pipeline.predict`, con las seis entradas exactas. Sus clases coincidieron con ejecutar directamente los artefactos y con el snapshot de la ficha. El perfil [26,24,2,0,0,10] produjo cuatro clases 0; [45,40,5,3,1,10] produjo cuatro clases 1. No se forzaron esas salidas. Las consultas conservaron resultado/fecha. Se revirtieron todas las escrituras de prueba y las ocho fichas originales permanecen idénticas. No se abrió servidor. Guía: `COMPROBAR_PREDICCION.md`. Los cuatro modelos de Londres ya están conectados; India corregida y PhysioNet siguen como experimentos separados.

## Versión 1.7.1: corrección del atajo de ausencias, 8 de noviembre de 2026

El usuario pidió resolver el hallazgo del segundo Excel. Se retiraron IMC, HDL y sistólica del perfil, manteniendo las siete variables de desarrollo completas: edad, embarazos, antecedente familiar, PCOS, diastólica, hemoglobina y sedentarismo. No se rellenan esas columnas ni se añaden indicadores. El nuevo validador rechaza NaN/inf y dimensiones incorrectas, tanto en entrenamiento como en predicción. Modificar las tres columnas retiradas no cambia las entradas del perfil corregido.

Cuatro modelos reentrenados solo con 2.820 filas de desarrollo. Sus perfiles se reagrupan por las siete entradas (2.450 grupos), para que los que ahora son idénticos permanezcan juntos. Las 705 filas de la reserva v2 ya consultada se mantienen apartadas **sin reevaluar**. Se congela antes de fit el protocolo `7eb5585c6938952806944e6c9c956e2f4f70c8cb2e274758ccc9732100bdff1f`; ejecución `experimentos_ia/correccion-india-v3-20261108212024/`. Búsqueda AP y validación anidada 3×3; métricas OOF de desarrollo, exploratorias después de auditoría.

| Modelo corregido | AUC ROC OOF | Sensibilidad | Especificidad | Precisión | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regresión logística | 0,961 | 0,864 | 0,919 | 0,872 | 0,868 |
| Árbol de decisión | 0,983 | 0,966 | 0,962 | 0,941 | 0,954 |
| SVM | 0,986 | 0,965 | 0,965 | 0,946 | 0,956 |
| Random Forest | 0,994 | 0,990 | 0,957 | 0,936 | 0,962 |

Las métricas antiguas casi perfectas se retiran de la comparación vigente y se archivan en `antecedente_india_retirado.json` de la ejecución. No comparar directamente sus cifras de reserva con este OOF de desarrollo. En el perfil corregido la máscara de ausencia es constante (referencia AUC 0,500); se elimina el atajo conocido, sin demostrar ausencia de otros sesgos. Para comprobar transferencia falta otra cohorte independiente. La auditoría conserva el resultado histórico 0,981 con una etiqueta explícita de perfil retirado y explica la corrección vigente.

Se actualizan automáticamente `modelos_ia/experimentos.json`, `INFORME.md` y la página de modelos. Londres y PhysioNet conservan sus resultados; el manifiesto y los cuatro joblib activos de las fichas permanecen idénticos, así como las ocho fichas y todos sus snapshots. Originales intactos. Respaldo previo en `.qa/antes_corregir_ausencias/`.

Verificación: **76 pruebas sintéticas correctas**, incluidas invariancia ante columnas retiradas, grupos reducidos, rechazo de faltantes en los cuatro algoritmos y reserva que contiene NaN en el test sintético para demostrar que no se toca ni se predice. No se usaron cohortes originales como tests. Código de entrenamiento coincide con las huellas del protocolo congelado. El procedimiento completo `aprendizaje.reentrenar` también usa el perfil corregido, evitando restaurar la versión afectada al entrenar de nuevo.

## Versión 1.7: reentrenamiento multifuente, 8 de noviembre de 2026

Autorizado expresamente por el usuario. Se revisaron los siete archivos, sin modificar originales ni ejecutar notebooks. Se entrenaron regresión logística, árbol, SVM y Random Forest por separado en Londres (23.490 filas), segundo Excel de India (3.525) y PhysioNet (131 elegibles de 133). Total: 27.146 filas elegibles en tres experimentos; doce artefactos de cuatro algoritmos. PDF/diccionario UCI, notebooks duplicados y tabla agregada se consultan como contexto, sin tratarlos como pacientes etiquetados.

Protocolo congelado: `b2bb335a19c1e68024d31669daa118474169fc2e2f93b1b468ed4e2265a3f0c0`. Ejecución: `experimentos_ia/multifuente-v2-20261108183654/`. Validación anidada 3×3 por grupos y búsqueda por AP; imputación con indicadores y escalado en cada fit; pesos de clase, umbrales predeterminados. Reserva histórica de Londres conservada sin reutilizarla para ajuste (4.634); reserva nueva de India (705); OOF anidado en PhysioNet. No se mezclan cohortes ni se presenta la reserva de Londres ya consultada como prueba independiente nueva.

| Algoritmo | AUC Londres, seguimiento histórico | AUC segundo Excel, reserva nueva | AUC PhysioNet, OOF anidado |
| --- | ---: | ---: | ---: |
| Regresión logística | 0,659 | 0,999 | 0,701 |
| Árbol de decisión | 0,634 | 0,997 | 0,774 |
| SVM | 0,662 | 0,998 | 0,661 |
| Random Forest | 0,657 | 0,999 | 0,744 |

Las poblaciones y evaluaciones difieren: no son una clasificación de qué conjunto es mejor. Londres conserva rendimiento modesto (precisión positiva 0,112–0,126). PhysioNet tiene solo 17 positivos e incertidumbre amplia. Auditoría descriptiva posterior exclusivamente en desarrollo del segundo Excel: **solo los indicadores de ausencias alcanzan AUC 0,981**, sin valores clínicos. Los resultados casi perfectos pueden reflejar el proceso de registro/construcción; no demuestran capacidad clínica transferible. La auditoría no modifica los doce modelos ni usa su reserva para decisiones. Se muestra ese límite en la web y en `modelos_ia/INFORME.md`; proporciones por clase en `experimentos.json`.

Los cuatro de Londres v2 clasifican fichas con seis entradas: las cuatro anteriores más cesáreas previas y semanas del primer control. Las otras cohortes se muestran en Modelos de IA como experimentos separados, sin aplicarlas automáticamente a fichas incompatibles. Migración 0006 nula, validación de coherencia, lectura v1 compatible, sin reclasificar al consultar. `ia_detalle` sigue separado de criterios, legado y diagnóstico.

### Verificación de la versión 1.7

- `manage.py check` sin problemas; `makemigrations --check --dry-run` sin cambios pendientes; `pip check` sin dependencias rotas.
- **71 pruebas** con datos sintéticos. Cubren contratos v1/v2, nuevas entradas, sesiones, persistencia, reserva fuera del imputador, pliegues agrupados, OOF y auditoría de ausencias sin modificar artefactos. No se utilizan cohortes originales en tests.
- Carga de los cuatro joblib v2 reales con sus seis entradas y caso ficticio: cuatro clases, sin probabilidades personales. Render Django de Modelos de IA con las tres cohortes y hallazgo de calidad; formulario con dos entradas nuevas; consultas de las ocho fichas existentes.
- Comparación exacta de todas las columnas previas de las ocho fichas antes/después: sin cambios. Los dos campos nuevos permanecen nulos. Hashes de las siete fuentes y cinco módulos de entrenamiento coinciden con el protocolo congelado. Respaldo: `.qa/antes_reentrenamiento_v2/`.
- No se abrieron servidores para entrenar o comprobar esta versión. La comprobación funcional no incluye nueva inspección visual en navegador.
- Se extrajo el ZIP en `.qa/paquete_limpio_v17/Materna` y el configurador real creó otro entorno, instaló los 13 paquetes desde wheels con `--no-index` y aplicó todas las migraciones, sin fuentes originales. Base inicialmente sin fichas y dos cuentas de prueba. Ambas entraron, abrieron modelos de las tres cohortes, guardaron una ficha ficticia v2 con cuatro salidas, consultaron sin recalcular y cerraron sesión por POST con CSRF; se rechazó logout sin token. Las fichas de QA se revirtieron mediante transacción. El ZIP contiene solo cuatro joblib activos y métricas, sin originales, base, secretos, entornos ni experimentos locales. Se regeneró con los últimos ajustes exclusivamente documentales; código/plantillas/artefactos son los verificados en la copia limpia.
- Al terminar se comprobó que no quedaban procesos Python activos. Los entrenamientos, auditorías, tests e instalación de QA ya finalizaron.

Comandos vigentes y continuación: `PLAN_MODELOS_IA.md`, `RETOMAR_TRABAJO.md`. `entrenar_modelos.bat` ejecuta reentrenamiento y auditoría; `aprendizaje.entrenar` se conserva como experimento histórico v1. El empaquetador incluye cuatro joblib activos y métricas agregadas; excluye `experimentos_ia/`, originales, QA, secretos, entorno y base por defecto.

## Versión 1.6: login local del equipo, 7 de noviembre de 2026

Login con Django y dos cuentas predefinidas: investigador y revisor, ambas con Materna2026!. Los botones del acceso completan los datos para probar. Inicio, formulario, fichas, listado y modelos requieren sesión. Se muestra el usuario en la barra superior y Cerrar sesión envía un POST con CSRF.

Configurar e iniciar crean las cuentas si faltan, sin privilegios administrativos y sin cambiar contraseñas o estados existentes. No se agregan cuentas de pacientes ni un registro público. No se modifican los modelos, diagnósticos o fichas por este cambio. El usuario aclaró que su encargo es la página; las nuevas notas se limitan a continuidad e instrucciones técnicas.

Pasan 53 pruebas: se comprobaron ambas cuentas, acceso directo protegido, credenciales erróneas, redirección local segura, logout solo POST, CSRF e idempotencia. `manage.py check` no reportó problemas y no hay migraciones pendientes. Respaldo previo en `.qa/respaldo_antes_login.sqlite3`.

## Versión 1.5: modelos académicos, 7 de noviembre de 2026

Se entrenaron e integraron regresión logística, árbol de decisión, SVM y Random Forest. Los tres adicionales del final siguen pendientes. La comparación OMS/INMP conserva sus reglas y sus campos. Las clasificaciones de IA se guardan aparte y se recalculan al editar; consultar fichas antiguas no las completa ni reclasifica.

La cohorte elegida tiene 23.490 embarazos; se utilizaron 23.166 tras excluir 324 filas por rangos o conteos incoherentes. Entradas: edad al inicio del embarazo, IMC del primer control, número de embarazos y partos previos. No se mezclaron fuentes ni se usaron glucosas/TTGO o datos del parto. Desarrollo: 18.532 registros. Prueba reservada: 4.634, con 366 etiquetas positivas. Se agruparon perfiles idénticos y se realizó validación cruzada de cuatro particiones solo en desarrollo.

Los AUC ROC de prueba van de 0,630 a 0,646 y la precisión positiva ronda 0,12. El rendimiento es modesto y no constituye validación clínica. Las métricas completas, matrices y parámetros están en `../modelos_ia/INFORME.md` y `/modelos/`. Se muestra la referencia mayoritaria; no se eligió ganador usando la prueba.

La migración 0005 agrega tres entradas opcionales y dos campos de IA sin recalcular fichas. La instalación con bibliotecas científicas pasa a Python 3.12 de 64 bits en Windows x64, con dependencias fijadas y wheels locales. No se ejecutaron los notebooks WiDS; tratan otra población y otro objetivo. Véase `PLAN_MODELOS_IA.md`.

### Verificación de la versión 1.5

- `manage.py check` sin problemas, `makemigrations --check --dry-run` sin cambios pendientes y `pip check` sin dependencias rotas.
- Pasan 43 pruebas, incluidas carga de cuatro artefactos, huellas, rutas restringidas, entradas faltantes/fuera de rango, separación del diagnóstico, persistencia, recálculo al editar y entrenamiento reproducible con un Excel sintético. Los tests no utilizan cohortes reales.
- Se compararon los hashes de todos los originales y los valores de todas las columnas previas de SQLite: los ocho registros originales permanecen idénticos. Los campos de IA de fichas antiguas siguen vacíos, sin recalcularlas.
- ZIP comprobado con cuatro artefactos y 13 wheels, sin datos originales, notebooks, secreto, base ni entorno. Se extrajo en `.qa/instalacion_limpia_ia_v15/Materna` y el configurador real creó un entorno nuevo e instaló todo con `--no-index`, sin descargas. Las cinco migraciones de la aplicación quedaron aplicadas y la base empezó sin fichas ni usuarios.
- El iniciador de la copia usó 8765. Rutas y recursos locales respondieron HTTP 200. Un POST HTTP con CSRF creó una única ficha ficticia con las cuatro clasificaciones y criterios de laboratorio negativos; un segundo POST editó esa misma ficha, recalculó IA con el nuevo IMC y los criterios a positivo, conservando el diagnóstico clínico registrado. Un GET no modificó la evaluación y un POST sin CSRF devolvió 403. Se detuvo únicamente el servidor de esa copia.
- La herramienta del navegador no pudo completar la conexión de control ni devolver capturas; la inspección visual de escritorio/móvil quedó pendiente. No se presenta como verificada. El recorrido funcional sí se comprobó por HTTP real y pruebas de Django.

Los detalles de QA y el respaldo previo permanecen en `.qa/`, excluidos del paquete. El ZIP final se regenera con esta documentación; el código y la instalación son los que se probaron en la copia independiente.

## Versión 1.4 del 19 de octubre de 2026

Aplicación local de registro de gestantes con Django, Bootstrap local y SQLite. La identidad azul marino y ciruela se conserva.

## Comportamiento vigente

- Cada guardado válido termina con una comparación educativa de laboratorio y su justificación.
- Estados: positivo en criterios, negativo en TTGO completa, revisión médica e información insuficiente. Nunca se interpreta un dato faltante como negativo.
- Referencia OMS/INMP, sin modelo, porcentajes personales, similitudes de pacientes ni asignación por número de ficha.
- Se añadió contexto de laboratorio y glucosa a una/dos horas para la prueba de 75 g.
- La ficha conserva «Resultado demostrativo», explica que la aplicación no está validada clínicamente y enlaza las fuentes. El diagnóstico registrado permanece separado.
- La comparación se guarda en SQLite, se actualiza al editar y se conserva al recargar.
- El botón de alta dice «Guardar y ver resultado».
- No hay selector A/B, campos ocultos de resultado, precarga por URL ni sección de preparación de presentaciones.
- La migración 0004 agrega campos sin recalificar fichas antiguas ni modificar sus datos. Sus ejemplos por número se identifican como históricos.
- Guardado de ficha y evaluación en una transacción: un error revierte ambos.
- No se precargan fichas en instalaciones nuevas.

## Verificaciones

`manage.py check`: sin problemas. `manage.py makemigrations --check --dry-run`: sin cambios pendientes. Las 30 pruebas pasan: valores límite exactos y decimales, muestras incompletas, condiciones de laboratorio, semanas, diabetes previa, persistencia, independencia del identificador y del desenlace clínico, POST manipulado, reversión de errores, migración sin pérdida de datos, validaciones e iniciador.

Se aplicó la migración en la base local después de crear un respaldo en `.qa/`. Se compararon todos los campos anteriores y se conservaron exactamente las seis fichas existentes, incluidas mediciones, fechas y diagnósticos. No se asumió el contexto de sus pruebas ni se reinterpretaron sus ejemplos. Los Word y el CSV no se modificaron ni importaron.

Se reinició Materna con `iniciar.bat --sin-navegador` en 8080. En una pestaña de prueba se creó una ficha ficticia con TTGO 85/140/120 y apareció negativo en la prueba. Al editar la misma ficha a 95/140/120 apareció positivo en criterios, con justificación y fuentes; se comprobó que el identificador permanecía igual. Se guardó una captura de verificación en `.qa/resultado_por_criterios.png`.

Dos POST HTTP adicionales, con CSRF y redirección, comprobaron información insuficiente y revisión con glucosa en ayunas 126. Se verificaron su persistencia, versión y separación del diagnóstico. Se retiraron únicamente las tres fichas ficticias de QA; las seis fichas del usuario se conservaron sin cambios en sus datos anteriores. Materna quedó funcionando en 8080.

## Corrección del iniciador conservada

`scripts/iniciar.py` aplica migraciones y elige un puerto disponible antes de abrir el navegador. El 8000 está ocupado por otro servicio Python/Uvicorn; Materna utiliza 8080 en esta sesión. No se detienen servicios ajenos.

## Historial de alcance

Se eliminaron los controles A/B. Tras una etapa de evaluación pendiente y otra de ejemplos automáticos por número de ficha, el usuario pidió relacionar datos sin entrenar ML. Esta versión implementa comparación con criterios oficiales explícitos. La revisión de fuentes y los datos ficticios de comprobación están en `CRITERIOS_Y_FUENTES.md`.

## Fuera de alcance

Probabilidades individuales o fiabilidad clínica no validadas, diagnósticos clínicos reales, importación automática de cohortes a las fichas, autenticación de pacientes y despliegue público. La autorización posterior de noviembre incluye los cuatro modelos académicos de la versión 1.5.

## Paquete para otra PC: 19 de octubre de 2026

Se añadió `LEEME_PRIMERO.md` en la raíz, con los pasos de instalación y apertura en Windows, enlace oficial a Python compatible y datos ficticios para comprobar ambos resultados. El ZIP normal comienza sin registros, usuarios, entorno virtual, secretos ni fuentes originales; incluye los cuatro paquetes de instalación y todos los recursos visuales.

La prueba de traslado detectó accesos de Python inaccesibles de Microsoft Store. Se corrigieron `configurar.bat` y `verificar_equipo.bat` para usar `scripts/python_compatible.bat`, que busca y comprueba un Python compatible antes de ejecutarlo. No se modificaron instalaciones de Python, PATH, registro de Windows ni permisos del sistema.

Se extrajo el paquete en una carpeta independiente de `.qa/`, sin `.venv`, secreto ni base. El configurador real creó un entorno nuevo con Python 3.12.7 e instaló exclusivamente desde `wheelhouse/` mediante `--no-index`. Las cuatro migraciones de la aplicación quedaron aplicadas, con cero fichas y cero usuarios iniciales. `manage.py check` no reportó problemas.

El iniciador real de esa copia abrió el servicio en 8765. Inicio, formulario, CSS, Bootstrap y JavaScript respondieron HTTP 200. Dos POST con CSRF comprobaron negativo (85/140/120) y positivo (95/140/120), persistidos y separados del diagnóstico. Se detuvo únicamente ese servicio de ensayo; la aplicación original continuó disponible en 8080 y sus datos no se incluyeron ni modificaron.

## Selección de modelos: 7 de noviembre de 2026

Se seleccionaron inicialmente regresión logística, árbol de decisión, SVM y Random Forest para el avance académico; los tres adicionales del final siguen por definir. El término transmitido como «baying» podría ser bagging, pero falta confirmar tanto el término como si se pidió aplicarlo o evitarlo. No se ha implementado ni entrenado ningún modelo.

Se inspeccionó el CSV original en modo de solo lectura: 133 registros, 18 etiquetas positivas y 115 negativas, con faltantes y una fila que declara diabetes previa. La planificación, fuentes candidatas, requisitos de datos y límites de evaluación están en `PLAN_MODELOS_IA.md`. Esta revisión no modifica los Word, CSV ni la base de fichas y no regenera el ZIP de octubre.
