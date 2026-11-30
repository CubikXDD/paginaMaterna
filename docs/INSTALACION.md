# Instalación y ejecución de Materna 1.8

## Entorno verificado

La entrega con IA está preparada para Windows x64 y Python 3.12 de 64 bits, con pip y venv. Se comprobó con 3.12.7. El [instalador de Python 3.12.10](https://www.python.org/downloads/release/python-31210/) ofrece la opción Windows installer (64-bit). No se afirma que esa revisión sea la última de seguridad.

Django por sí solo acepta otras versiones; los wheels científicos de este paquete son para CPython 3.12 Windows x64. Instalar 3.13/3.14 no convierte los wheels de 3.12 en compatibles. Otras plataformas requieren preparar y verificar sus propios paquetes y no forman parte de este ZIP comprobado.

Se recomienda 1 GB libre como margen para ZIP, extracción y entorno. SQLite viene con Python; no requiere MySQL, XAMPP ni Node.js.

## Doble clic en Windows

Desde v1.8 se pueden crear cuentas propias del equipo en Crear cuenta. Mi cuenta permite nombre y contraseña; todas comparten las fichas. Alta/cambio usan los formularios y validación de Django, sin correo externo. No cambia la instalación ni requiere migraciones adicionales.

1. Extraer toda la carpeta Materna en su ubicación definitiva.
2. Abrir verificar_equipo.bat si se quiere comprobar Python y SQLite.
3. Abrir configurar.bat una vez; también al actualizar desde una versión anterior.
4. Abrir iniciar.bat cada vez que se use.

Configurar e iniciar crean investigador y revisor con la contraseña de prueba Materna2026!, si no existen. En el login hay botones para completar esos datos. No se crean fichas ni se restablecen contraseñas existentes. Las dos cuentas tienen los mismos accesos y no son administradores.

`configurar.bat` utiliza `scripts/python_compatible.bat` para buscar Python 3.12 en el entorno existente, las instalaciones habituales, PATH y el lanzador. Usa rutas relativas a la ubicación del proyecto y configura el entorno local. Tras preparar la base, comprueba la coherencia de dependencias con `pip check`, ejecuta `manage.py check` y verifica la carga de los cuatro artefactos de IA.

No hace falta activar el entorno ni cambiar ExecutionPolicy. Los comandos de verificación usan directamente su intérprete:

Si una copia anterior tiene un entorno de Python 3.13/3.14, preparar esta versión en una carpeta limpia con Python 3.12, conservando las fichas mediante el procedimiento de respaldo de la guía de traslado. No reutilizar ese entorno incompatible.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

La configuración y verificación en Windows deben pasar por scripts/python_compatible.bat, sin depender solo del alias genérico de Microsoft Store.

## Configuración sin Internet

wheelhouse contiene las 13 dependencias fijadas en requirements.txt, incluidos NumPy, SciPy, scikit-learn, joblib y openpyxl. El configurador usa --no-index. Bootstrap, CSS, JavaScript e iconos también son locales. El instalador de Python no está incluido.

modelos_ia contiene los cuatro modelos ajustados, el manifiesto de versiones y huellas y el informe. No se entrena al instalar ni se requieren los datasets originales para utilizarlo. Conservar esa carpeta completa.

## Iniciar y detener

iniciar.bat llama a scripts/iniciar.py, aplica migraciones y busca un puerto libre en localhost sin detener otros servicios. Abre el navegador cuando la página responde como Materna. Conserva la terminal abierta y usa Ctrl+C para detenerla.

```powershell
.\.venv\Scripts\python.exe scripts\iniciar.py --puerto 8765
.\.venv\Scripts\python.exe scripts\iniciar.py --sin-navegador
```

No asumir que el puerto 8000 pertenece a este proyecto. Si aparece otra página o 404, utiliza la dirección del iniciador. Para ver cambios de Python, reinicia la terminal de Materna y recarga con Ctrl+F5.

## Actualización de una copia con fichas

Crear un respaldo de db.sqlite3 antes de copiar una versión nueva. Conservar la base y ejecutar configurar.bat. La migración 0005 añade entradas de IA y resultados separados sin completar valores ni recalcular fichas. No copiar .venv de otra carpeta o equipo.

## Problemas habituales

| Problema | Acción |
| --- | --- |
| No encuentra Python compatible | Instalar Python 3.12 de 64 bits y revisar verificar_equipo.bat. |
| Falta un paquete | Ejecutar configurar.bat y conservar todos los wheels. |
| Modelos no disponibles | Revisar modelos_ia completo y versiones de requirements.txt; no sustituir joblib con modelos descargados. |
| No existe tabla o columna | Ejecutar configurar.bat para aplicar migraciones. |
| No aparecen estilos | Conservar static completo y recargar con Ctrl+F5. |
| Entorno movido o roto | Configurar una copia limpia en su ubicación definitiva, conservando la base mediante respaldo. |
| Otra arquitectura o sistema | Preparar dependencias compatibles por separado; no está cubierto por la instalación sin Internet de este paquete. |

La aplicación funciona localmente con login del equipo, sin cuentas de pacientes ni despliegue público. El panel /admin/ es opcional y no se concede acceso administrativo a las cuentas de prueba.
