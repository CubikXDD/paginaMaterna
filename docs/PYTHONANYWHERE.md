# Actualizar la demo de Materna en PythonAnywhere

La copia web usa `materna.settings_web` y conserva el mismo dominio. Está pensada para el equipo y para fichas ficticias. Las cuentas existentes con clave individual pueden entrar. En el servidor se bloquean el alta pública y la clave compartida de prueba. Si hace falta añadir usuarios, hacerlo desde la administración de Django con una cuenta autorizada. Las sesiones anteriores pueden requerir iniciar sesión de nuevo.

## Preparar el paquete

```powershell
.\.venv\Scripts\python.exe scripts\empaquetar.py --para-web
```

El archivo `Materna-web-*.zip` lleva código, Bootstrap, dependencias declaradas en `requirements.txt`, el manifiesto y los cuatro artefactos activos. La base y las claves del servidor permanecen allí. El entorno se crea en PythonAnywhere con Python 3.12 y las dependencias para Linux.

## Actualizar el sitio existente

1. Anotar en **Web** el dominio, **Source code**, **Virtualenv**, el archivo **WSGI** y el mapeo de `/static/`. Confirmar que el entorno usa Python 3.12 y comprobar el espacio disponible antes de instalar otro entorno.
2. Subir el ZIP desde **Files** y extraerlo en una carpeta nueva. Conservar el código anterior y la configuración de Web y WSGI para poder volver a la versión previa.
3. Confirmar desde la configuración anterior el motor y la ruta de la base. Este perfil requiere SQLite. Hacer un respaldo consistente en el servidor mediante `sqlite3.Connection.backup()` y preparar una copia separada para migrar. Coordinar una pausa de escritura durante el corte, para que la copia corresponda al último estado.
4. En la consola Bash y en el archivo WSGI, cargar la misma configuración privada antes de importar Django. Usar `DJANGO_SETTINGS_MODULE=materna.settings_web`, `MATERNA_WEB_HOST` con el dominio exacto, `MATERNA_DB_PATH` con la ruta absoluta de la copia SQLite y `DJANGO_SECRET_KEY` con una clave privada del servidor.
5. En el entorno de Python 3.12, ejecutar `python -m pip install --no-cache-dir -r requirements.txt`, `python -m pip check`, `python manage.py check`, `python manage.py migrate --plan`, `python manage.py migrate` y `python manage.py collectstatic --noinput`. En una consola Django, `gestantes.ia.informe_para_web()` debe indicar `disponible=True`.
6. Apuntar **Source code** y el WSGI a la carpeta nueva, seleccionar el entorno verificado y mapear `/static/` a su directorio `staticfiles`. Activar **Force HTTPS** en la pestaña Web y recargar la aplicación. Comprobar el acceso, los estilos, la presencia de las fichas anteriores y la tabla con un caso ficticio. Mantener disponible el respaldo anterior.

Guías del proveedor. [Proyecto Django existente](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/) · [Estáticos](https://help.pythonanywhere.com/pages/DjangoStaticFiles/) · [HTTPS](https://help.pythonanywhere.com/pages/ForcingHTTPS/)
