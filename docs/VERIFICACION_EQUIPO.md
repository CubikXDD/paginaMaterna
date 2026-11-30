# Verificación de este equipo

Comprobación realizada durante la preparación del proyecto el 18 de octubre de 2026.

| Componente | Resultado observado |
| --- | --- |
| Sistema | Windows 10, compilación 19045, arquitectura AMD64. |
| Python del usuario | 3.12.7, instalado y ejecutable. |
| pip | Disponible; se usó para preparar `.venv`. |
| venv | Disponible; entorno creado correctamente. |
| SQLite de Python | 3.45.3; base y migraciones ejecutadas. |
| RAM detectada | Aproximadamente 15.9 GiB. |
| Espacio libre en D | Aproximadamente 293.8 GiB durante la comprobación. |
| Django | 5.2.18 instalado únicamente en el entorno del proyecto. |
| Bootstrap | 5.3.8 descargado dentro de `static/vendor/bootstrap/`. |

El equipo puede ejecutar esta aplicación local. No requiere instalar SQLite, MySQL, XAMPP ni Node.js. Se comprobó la ejecución real de Python, el entorno virtual y las migraciones; las cifras de espacio libre cambian con el uso.

El alias de Microsoft Store no se pudo ejecutar desde el entorno restringido de automatización. Se comprobó fuera de esa restricción que el Python normal del usuario funciona y se utilizó para crear el entorno. Esto no impide abrir los accesos `.bat` manualmente.

Para repetir la comprobación, ejecutar `verificar_equipo.bat` o:

```powershell
.\.venv\Scripts\python.exe scripts\verificar_equipo.py --json
```
