# Pasar Materna 1.8 a otra PC

La guía para quien recibe la entrega es [LEEME_PRIMERO.md](../LEEME_PRIMERO.md).

## Paquete sin registros

1. Ejecutar preparar_traslado.bat en origen.
2. Copiar el ZIP de entregables.
3. Instalar Python 3.12 de 64 bits en Windows x64.
4. Extraer todo el ZIP en su ubicación definitiva.
5. Ejecutar configurar.bat una vez e iniciar.bat cada vez que se use.

El ZIP lleva código, migraciones, guías, Bootstrap, dependencias locales y los cuatro modelos activos. No lleva fuentes originales, notebooks, fichas, usuarios anteriores, secretos, QA ni .venv. Se crea una base sin fichas y dos cuentas de prueba: investigador y revisor, ambas con Materna2026!. No se entrena al instalar.

Crear cuenta permite añadir accesos propios del equipo y Mi cuenta gestionar nombre/contraseña. Las cuentas se guardan en la base de cada PC; las nuevas también comparten todas sus fichas. Los campos de etnia/mediciones generales/parto anteriores se conservan como historial de lectura, sin recogerlos en el formulario nuevo.

Los wheels científicos son específicos de Python 3.12 Windows x64. Otras versiones o sistemas requieren preparar y verificar dependencias aparte. No se necesita Internet para configurar el paquete después de instalar Python.

## Paquete con registros

```powershell
.\.venv\Scripts\python.exe scripts\empaquetar.py --con-registros
```

Incluye una copia coherente de SQLite mediante su API de respaldo, con fichas y usuarios administrativos si existen. En destino se conserva esa base y se aplican migraciones pendientes. No reemplazar una base de destino con datos que se quieran conservar sin respaldarla antes.

Las migraciones 0004, 0005 y 0006 agregan campos sin reinterpretar fichas. Los resultados de IA guardados conservan versión y huellas; no se actualizan al consultar o cambiar de modelo, sino al editar y guardar.

## Copia manual

Preferir el ZIP. Si se copia manualmente, conservar aprendizaje/, modelos_ia/ completo, gestantes/, materna/, scripts/, templates/, static/, wheelhouse/, docs/, los .bat, los .md, manage.py y requirements.txt. Excluir .venv, secretos, cachés, fuentes originales y QA.

Si se copia db.sqlite3 manualmente, detener antes su servidor. El empaquetador evita una copia incoherente.

## Reentrenamiento

No hace falta para utilizar los cuatro modelos entregados. Para reproducir el experimento multifuente v2 se requieren por separado las tres cohortes originales en la ruta documentada y ejecutar `entrenar_modelos.bat`, o los dos comandos de `PLAN_MODELOS_IA.md` (reentrenamiento y auditoría de calidad). No se importan esas filas a la base de gestantes. El ZIP incluye cuatro joblib activos de Londres y métricas agregadas de las tres cohortes; los ocho artefactos experimentales de las otras dos se conservan localmente en `experimentos_ia/` y no se aplican a fichas.

No cargar joblib de terceros ni ejecutar notebooks descargados automáticamente. Los artefactos de esta entrega están vinculados a versiones y huellas del manifiesto.

## Verificar el destino

- Configuración completa sin descargas, con entorno nuevo.
- Inicio, formulario, recursos locales y Modelos de IA cargan.
- Antes de entrar, las pantallas protegidas llevan al login. Ambas cuentas de prueba entran y el botón Cerrar sesión termina el acceso.
- Base inicialmente vacía si se usó el ZIP normal.
- Guardar un caso ficticio completo muestra cuatro clasificaciones académicas y la comparación de laboratorio por separado.
- Los datos faltantes generan una explicación, no una clase negativa.
- Editar recalcula; consultar conserva la evaluación guardada.
- Detener y volver a iniciar conserva las fichas.

Cada PC usa su propia base; no se sincronizan automáticamente.
