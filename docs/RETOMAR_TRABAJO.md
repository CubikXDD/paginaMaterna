# Retomar o entregar Materna

Actualizado el 8 de noviembre de 2026. Versión 1.8.

## Estado funcional

Actualización v1.8: acceso con Crear cuenta (usuario/nombre/contraseña/confirmación) y Mi cuenta para nombre/cambio de clave. Las cuentas nuevas son del equipo y comparten fichas, sin permisos de administrador. Se retiraron de la captura etnia, mediciones generales y datos del parto; los valores previos permanecen como historial de lectura y se ignoran si llegan por POST. Se mantienen primer control, glucosas y diagnóstico médico opcional separado. [ACCESO_Y_CAMPOS.md](ACCESO_Y_CAMPOS.md) explica rutas, propósito de campos y conservación. No se requiere migración ni reentrenamiento.

Web local Django, Bootstrap y SQLite con login del equipo, registro, búsqueda, edición e impresión. Comparación educativa OMS/INMP separada de IA, diagnóstico clínico y ejemplos históricos. Las fichas/modelos exigen sesión; cierre de sesión por POST con CSRF.

Los mismos cuatro algoritmos se reentrenaron por separado en tres cohortes: Londres, segundo Excel de India y PhysioNet. Son doce artefactos, no doce algoritmos diferentes. Solo los cuatro de Londres v2 clasifican fichas; las métricas de los otros ocho se muestran como experimentos separados en Modelos de IA. Los tres algoritmos adicionales del final siguen pendientes.

Resultados y procedimiento exactos: [../modelos_ia/INFORME.md](../modelos_ia/INFORME.md), [PLAN_MODELOS_IA.md](PLAN_MODELOS_IA.md) y `modelos_ia/experimentos.json`. No repetir la afirmación antigua de que solo se utilizó una cohorte: eso describe v1, no el reentrenamiento del 8 de noviembre.

Corrección vigente de India: siete variables completas; IMC, HDL y sistólica quedan fuera de sus entradas. Se rechazan faltantes, sin imputación ni indicadores. Sus 705 filas de reserva anterior están apartadas sin reevaluar; las métricas actuales son OOF anidado de 2.820 filas de desarrollo. El atajo conocido por ausencia se elimina del perfil; no se considera probada la ausencia de otros sesgos. No restaurar como vigentes los AUC casi perfectos de la versión anterior. El historial se conserva en `experimentos_ia/correccion-india-v3-20261108212024/antecedente_india_retirado.json`.

## Abrir y probar

Tabla completa para ingresar dos ejemplos ficticios, uno negativo y otro positivo en laboratorio e IA: [GUIA_PRUEBA_WEB.md](GUIA_PRUEBA_WEB.md). El 8 de noviembre el usuario pidió dejar la página ejecutándose para practicar; se inició en 127.0.0.1:8000 y permanece activa hasta que solicite detenerla. Para próximos inicios usar la dirección del iniciador.

Para comprobar que el formulario ejecuta modelos entrenados: [COMPROBAR_PREDICCION.md](COMPROBAR_PREDICCION.md). Incluye recorrido manual, conexión a predict y una comprobación funcional con dos perfiles ficticios, llamadas reales verificadas y rollback. Las fichas actuales usan Londres; los modelos corregidos de India siguen como experimento separado.

Desde `D:\Capstone Franco`, abrir `iniciar.bat`. La dirección válida es la que imprime; no asumir que 8000 pertenece a Materna ni detener procesos ajenos. El iniciador aplica migraciones y crea investigador/revisor, ambos con `Materna2026!`, sin privilegios administrativos ni restablecer cuentas existentes. No dejar servidores de QA o entrenamiento ejecutándose tras terminar el trabajo.

En otra PC o al actualizar una copia anterior, ejecutar `configurar.bat`. Requiere Python 3.12 de 64 bits, Windows x64; instalación con wheels locales. No trasladar `.venv`, ni reemplazar `db.sqlite3` si se quieren conservar fichas.

Ejemplo ficticio para noviembre de 2026: nacimiento 15/06/2000, gestación 26 semanas y 0 días, diabetes previa No, número de embarazos 2, edad inicial 26, IMC del primer control 24, partos previos 0, **cesáreas previas 0 y semanas del primer control 10**. Guardar muestra las cuatro clasificaciones. Ajustar fechas/edad en años posteriores. Los ejemplos de laboratorio siguen en `CRITERIOS_Y_FUENTES.md`.

## Código y archivos importantes

- `aprendizaje/contrato.py`: contratos v1 de cuatro entradas y v2 de seis; cuatro algoritmos.
- `aprendizaje/fuentes.py`: lectura/validación de las tres cohortes, columnas permitidas y excluidas, auditoría de siete archivos.
- `aprendizaje/reentrenar.py`: protocolo congelado, búsqueda interna y validación anidada por grupos; publicación al completar las tres cohortes.
- `aprendizaje/corregir_india.py`: actualización aislada del experimento afectado, sin tocar los modelos web. `transformaciones.py` impide imputación y faltantes en el perfil corregido. La ubicación de sus cuatro artefactos está en `ubicacion_artefactos` de India.
- `gestantes/ia.py`: carga local de confianza, verificación de ruta/huella/versión/dimensión y clasificación al guardar/editar. No recibe modelos externos.
- `modelos_ia/manifiesto.json`: cuatro artefactos activos; conservar su subcarpeta completa.
- `modelos_ia/experimentos.json`: métricas y auditorías agregadas de las tres cohortes; incluido en el ZIP.
- `experimentos_ia/<ejecución>/`: doce artefactos, protocolo, checkpoints y resultados completos locales; excluido del ZIP.
- Migración `0006_entradas_ia_ampliadas`: añade `cesareas_previas` y `semanas_primer_control` nulos. No rellena ni reclasifica fichas anteriores.

Las seis entradas se requieren para clasificar fichas v2. `ia_detalle` y `ia_evaluada_en` conservan snapshots separados del diagnóstico. GET no escribe; editar/guardar recalcula usando la versión activa. Se puede guardar con datos faltantes, diabetes previa o modelos ausentes: esos estados no son negativos.

## Reproducir el entrenamiento vigente

```powershell
.\.venv\Scripts\python.exe -m aprendizaje.reentrenar
.\.venv\Scripts\python.exe -m aprendizaje.auditar_calidad
```

También `entrenar_modelos.bat`. Requiere las tres cohortes originales, pero no es necesario entrenar para usar los artefactos entregados. Para una interrupción usar `--reanudar <carpeta>` con idéntico código/protocolo/fuentes. `aprendizaje.entrenar` conserva el experimento histórico v1 y no es el comando vigente.

No mezclar cohortes por tener nombres parecidos. No usar glucosas/TTGO, diagnóstico, ID ni desenlaces futuros como predictores. La reserva de Londres ya fue consultada y se informa como histórica; no se puede inventar una prueba nueva independiente cambiando la semilla. La nueva reserva del segundo Excel tampoco debe reutilizarse para elegir parámetros en futuras iteraciones. PhysioNet es pequeño: evaluación OOF anidada, sin confundir ajuste final con evaluación externa.

Los siete materiales originales siguen intactos. PDF, tabla agregada y notebooks no son cohortes etiquetadas de gestantes; se consultaron como referencia, sin ejecutar notebooks ni duplicar el CSV. Los Word originales son contexto del proyecto. Ninguno se importa automáticamente a la base de fichas.

## Verificar y entregar

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe scripts\empaquetar.py
```

Pasaron las pruebas con datos sintéticos, incluyendo contratos v1/v2, persistencia, sesión, auditoría y transformaciones sin utilizar la reserva. Estado detallado y comprobaciones finales: [ESTADO.md](ESTADO.md). Los originales no se usan para tests. Respaldos y logs locales en `.qa/`, excluidos de la entrega.

Última verificación: 76 pruebas correctas, modelos web y ocho fichas conservados. La configuración real de una copia limpia sin descargas se verificó en v1.7; esta corrección mantiene las dependencias y la instalación. Las comprobaciones nuevas figuran en ESTADO.md. Para abrir la página ejecutar `iniciar.bat`; no dejar procesos de QA o entrenamiento abiertos.

La inspección visual de escritorio/móvil de las versiones anteriores quedó pendiente porque la herramienta de navegador no completó conexión. No confundir pruebas funcionales con revisión visual ni evaluación académica interna con validación clínica. Mantener «Resultado demostrativo», sin probabilidades personales. El usuario encargó la página y continuidad técnica, no un informe académico nuevo.
