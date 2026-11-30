# Guía del proyecto Materna

## Leer primero
- `README.md`: ejecución y mapa de documentación.
- `docs/CONTEXTO.md`: alcance acordado y decisiones.
- `docs/ARQUITECTURA.md`: organización técnica y datos.
- `docs/ESTADO.md`: verificación y pendientes.
- `docs/CRITERIOS_Y_FUENTES.md`: protocolo de comparación educativa y límites.
- `docs/PLAN_MODELOS_IA.md`: selección inicial de modelos y requisitos de datos de la ampliación del 7 de noviembre de 2026.

## Reglas de trabajo
- El 30 de noviembre de 2026, el usuario autorizó subir el código Django y de aprendizaje a `CubikXDD/paginaMaterna`, junto con los modelos de Londres, las métricas agregadas, fuentes de las cohortes y evidencias de bagging. GitHub Actions publica únicamente `github-pages/` como sitio, con formulario demostrativo para datos ficticios, cálculo local OMS/INMP y Londres v2, edición e impresión de la ficha actual. El navegador descarta los datos al recargar o cerrar. La edición de Django se ejecuta localmente. Excluir SQLite, secretos, fuentes originales, cachés, entornos y checkpoints del repositorio público.
- Aplicación local de demostración académica con Django, Bootstrap y SQLite.
- Desde la versión 1.8, por ampliación expresa del 8 de noviembre, el equipo puede crear cuentas propias en `/crear-cuenta/` (usuario, nombre, contraseña y confirmación), editar su nombre en `/cuenta/` y cambiar su contraseña confirmando la actual. Usar formularios y hash de Django, sin permitir privilegios administrativos por POST. Todas las cuentas son del equipo y comparten las fichas; no son cuentas de pacientes ni autorización de despliegue público. Login y alta son públicos; fichas/modelos/cuenta requieren sesión; logout solo POST con CSRF. Se conservan investigador/revisor, sembrados idempotentemente mediante `crear_cuentas_prueba`, sin restablecer claves ni cuentas existentes. No hay correo ni recuperación por email.
- El usuario retiró etnia y campos sin uso en la inferencia activa. El formulario admite solo datos generales, seis entradas de Londres, contexto/glucosas de laboratorio y diagnóstico médico opcional separado. Etnia, presiones, grasa visceral, IMC pregestacional, hemoglobina/HbA1c y datos del parto permanecen en SQLite para preservar fichas anteriores, pero no se aceptan por POST. Usar una lista explícita de campos en el ModelForm; nunca borrar/poner en blanco históricos al editar. La ficha muestra esos valores solo como historial de lectura. No volver a pedirlos porque existan en cohortes experimentales separadas.
- El usuario aclaró que su encargo es la página; limitar nuevas anotaciones Markdown a instrucciones técnicas y continuidad, sin preparar informes académicos adicionales.
- No implementar ni entrenar machine learning salvo instrucción expresa del usuario.
- El 7 de noviembre de 2026 el usuario autorizó entrenar los cuatro modelos seleccionados e integrarlos a la web con las fuentes de `datos/dataset y cosas utiles/`. Están implementados regresión logística, árbol de decisión, SVM y Random Forest. Leer `docs/PLAN_MODELOS_IA.md` y `modelos_ia/INFORME.md`. Los tres adicionales del final siguen pendientes.
- El 8 de noviembre autorizó reentrenamiento con todas las fuentes pertinentes. Comando vigente: `python -m aprendizaje.reentrenar` o `entrenar_modelos.bat`. Cuatro algoritmos por tres cohortes independientes, sin concatenarlas; doce artefactos no equivalen a doce algoritmos. Solo Londres v2 con seis entradas clasifica fichas; las otras cohortes se presentan como experimentos separados. Mantener reserva histórica de Londres, nueva reserva de India y CV anidada OOF de PhysioNet. Protocolo congelado antes de fit, búsqueda solo interna, transformación dentro de cada partición. `aprendizaje.entrenar` es el experimento histórico v1. `experimentos_ia/` se excluye del ZIP; métricas agregadas en `modelos_ia/experimentos.json`.
- Corrección posterior del 8 de noviembre autorizada por el usuario: India usa `india_corregida`, siete variables completas, sin IMC/HDL/sistólica ni imputación/indicadores. La reserva de 705 ya fue consultada: mantenerla apartada sin reevaluar; CV anidada OOF solo en las 2.820 de desarrollo, agrupadas por las siete entradas. `ExigirEntradasCompletas` rechaza faltantes en fit/predict. `india()` conserva el perfil de diez entradas exclusivamente para reconstrucción/auditoría histórica, no para nuevos ajustes. `python -m aprendizaje.corregir_india` actualiza solo ese experimento y preserva artefactos web/fichas; el reentrenamiento completo también usa el perfil corregido. No restaurar métricas históricas casi perfectas como resultados vigentes ni afirmar que se eliminaron todos los posibles sesgos del conjunto.
- La clasificación de IA se guarda en `ia_detalle` y `ia_evaluada_en`, separada de los criterios OMS/INMP, del legado y del diagnóstico clínico. No recalcular fichas antiguas al consultar. No exponer salidas como probabilidades personales, ni convertir faltantes, modelos ausentes o valores fuera del entrenamiento en clases negativas.
- Entrenar solo por comando local explícito, sin ejecutar notebooks de terceros ni entrenar en peticiones web. Separar perfiles idénticos entre particiones y ajustar transformaciones solo con desarrollo. No seleccionar modelos o umbrales por la prueba reservada. Usar datos sintéticos en tests; las cohortes originales son para experimentos de entrenamiento/evaluación autorizados.
- La instalación con IA y su wheelhouse se verifican con Python 3.12 de 64 bits en Windows x64. No prometer instalación sin Internet en otras versiones o plataformas con esos mismos wheels.
- Por ampliación expresa del usuario el 19 de octubre de 2026, se permite comparar datos de laboratorio con criterios publicados, sin ML. Leer `docs/CRITERIOS_Y_FUENTES.md`. Se retiró la asignación por número par/impar del flujo activo.
- Todo resultado se identifica como «Resultado demostrativo» y comparación educativa sin validación clínica de la aplicación. No afirmar que confirma o descarta una enfermedad ni estimar una probabilidad personal a partir de similitudes o porcentajes inventados.
- El flujo admite positivo en criterios, negativo solo con TTGO completa de 75 g en el intervalo especificado, información insuficiente y revisión médica. Nunca convertir datos faltantes en un negativo. Recalcular la comparación al editar, guardando justificación, versión y fecha.
- Se eliminaron los controles A/B y la preparación de presentaciones. No volver a añadirlos ni ocultarlos mediante campos o parámetros.
- Mantener separado `resultado_simulado` de `diabetes_gestacional_confirmada`.
- `resultado_simulado` es legado histórico. La nueva comparación se guarda en `evaluacion_estado` y `evaluacion_detalle`; nunca modifica el diagnóstico clínico. No reescribir fichas antiguas ni asumir condiciones de laboratorio desconocidas.
- Conservar los Word y CSV de `datos/` sin modificarlos ni importarlos automáticamente.
- Bootstrap y los recursos visuales deben funcionar sin Internet.
- Iniciar mediante `iniciar.bat` o `scripts/iniciar.py`, que seleccionan un puerto disponible. No asumir que el 8000 pertenece a Materna ni detener procesos ajenos para liberarlo.
- En Windows, la configuración y verificación usan `scripts/python_compatible.bat`; no depender solo de `py -3` o de alias de Microsoft Store. Comprobar una copia limpia del paquete cuando cambie la instalación.
- No añadir cuentas de pacientes, servicios externos ni despliegue público sin ampliar el alcance con el usuario.
- No copiar `.venv`, secretos, cachés o datos originales en el ZIP para otra PC. Recrear el entorno en destino.
- Actualizar los documentos `.md` cuando cambien el alcance, los comandos o la estructura.

## Comprobaciones
Usar el Python del entorno virtual, sin requerir activación:
` .venv\Scripts\python.exe manage.py check `
` .venv\Scripts\python.exe manage.py test `

Las pruebas relevantes cubren límites publicados, muestras y contexto faltantes, diabetes previa, independencia del identificador y datos del parto, persistencia, validación, separación del diagnóstico clínico y conservación de datos previos. No usar datos de personas reales para pruebas.
